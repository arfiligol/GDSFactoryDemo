# GDSFactory+ Palace 模擬完整教學 (gplugins 2.0.0+)

> **版本**: 適用於 gplugins 2.0.0+  
> **最後更新**: 2025-12-18  
> **作者**: GDSFactory Learning Project

## 📋 目錄

1. [Palace 簡介](#palace-簡介)
2. [安裝需求](#安裝需求)
3. [API 重大變更](#api-重大變更-v200)
4. [靜電模擬](#靜電模擬)
5. [散射參數模擬](#散射參數模擬)
6. [實際範例](#實際範例)
7. [最佳實踐](#最佳實踐)
8. [故障排除](#故障排除)

---

## Palace 簡介

**Palace** 是由 AWS Labs 開發的開源有限元素電磁模擬器。在 GDSFactory+ 中，`gplugins.palace` 提供兩種主要模擬功能：

- **靜電模擬** - 計算電容矩陣
- **全波散射參數模擬** - 計算 S 參數 (頻率掃描)

📚 **參考**: [Palace GitHub](https://github.com/awslabs/palace) | [Palace 文檔](https://awslabs.github.io/palace/)

---

## 安裝需求

### 1. 安裝 Palace

```bash
# Palace 必須在 PATH 中
# 安裝方法請參考: https://awslabs.github.io/palace/stable/install/
```

驗證安裝：
```bash
palace --version
```

### 2. 安裝 Python 套件

```bash
# 使用 uv (推薦)
uv pip install "gplugins>=2.0.0"

# 或使用 pip
pip install "gplugins>=2.0.0"
```

---

## API 重大變更 (v2.0.0)

> ⚠️ **重要**: gplugins 2.0.0 改變了靜電模擬的 API

### 靜電模擬 API 變更

**移除的參數**:
- ❌ `element_order` → ✅ 使用 `solver_config={"Order": 1}`
- ❌ `simulator_params` → ✅ 使用 `solver_config={"Linear": {...}}`

**遷移範例**:

```python
# ❌ 舊 API (v1.4.2)
results = run_capacitive_simulation_palace(
    component,
    element_order=2,
    simulator_params={"Tol": 1e-10},
)

# ✅ 新 API (v2.0.0+)
results = run_capacitive_simulation_palace(
    component,
    solver_config={
        "Order": 2,
        "Linear": {"Tol": 1e-10},
    },
)
```

### 散射參數模擬

✅ **無變更** - 仍使用 `element_order` 和 `simulator_params`

---

## 靜電模擬

### 基本用法

```python
from gplugins.palace import run_capacitive_simulation_palace
import gdsfactory as gf

# 創建元件
component = gf.components.interdigital_capacitor()

# 執行模擬
results = run_capacitive_simulation_palace(
    component,
    # 使用預設參數或自定義 solver_config
)

# 查看結果
for (port_i, port_j), C in results.capacitance_matrix.items():
    print(f"C[{port_i},{port_j}] = {C:.2e} F")
```

### 主要參數

| 參數 | 類型 | 說明 |
|------|------|------|
| `component` | `gf.Component` | GDSFactory 元件 |
| `n_processes` | `int` | 平行處理數 (預設: 1) |
| `layer_stack` | `LayerStack \| None` | 層疊定義 |
| `material_spec` | `RFMaterialSpec \| None` | 材料特性 |
| `simulation_folder` | `Path \| str \| None` | 儲存目錄 |
| `solver_config` | `Mapping \| None` | **Solver 配置** (新) |
| `mesh_parameters` | `dict \| None` | 網格參數 |
| `mesh_file` | `Path \| str \| None` | 重複使用的網格 |

### solver_config 配置

```python
solver_config = {
    "Order": 1,  # 基函數階數 (1-3)
    "Electrostatic": {
        "Save": 2,  # 儲存場解
    },
    "Linear": {
        "Type": "BoomerAMG",  # 求解器類型
        "KSPType": "CG",       # Krylov 方法
        "Tol": 1e-8,           # 收斂容差
        "MaxIts": 100,         # 最大迭代次數
    },
}
```

### LayerStack 定義

```python
from gdsfactory.technology import LayerStack, LayerLevel
from gdsfactory.generic_tech import LAYER

layer_stack = LayerStack(
    layers=dict(
        substrate=LayerLevel(
            layer=LAYER.WAFER,
            thickness=500,     # μm
            zmin=0,
            material="Si",
            mesh_order=99,
        ),
        metal=LayerLevel(
            layer=LAYER.WG,
            thickness=0.2,
            zmin=500,
            material="Nb",
            mesh_order=2,
        ),
    )
)
```

### 材料特性定義

```python
from math import inf

material_spec = {
    "Si": {
        "relative_permittivity": 11.45,
        "relative_permeability": 1,
    },
    "Nb": {
        "relative_permittivity": inf,  # 完美導體
        "relative_permeability": 1,
    },
    "vacuum": {
        "relative_permittivity": 1,
        "relative_permeability": 1,
    },
}
```

---

## 散射參數模擬

### 基本用法

```python
from gplugins.palace import run_scattering_simulation_palace

results = run_scattering_simulation_palace(
    component,
    element_order=1,  # ✅ 仍然支援
    driven_settings={
        "MinFreq": 1.0,    # GHz
        "MaxFreq": 10.0,
        "FreqStep": 0.1,
    },
)
```

### Driven Settings

```python
driven_settings = {
    "MinFreq": 1.0,       # 最小頻率 (GHz)
    "MaxFreq": 10.0,      # 最大頻率 (GHz)
    "FreqStep": 0.1,      # 頻率步進
    "SaveStep": 40,       # 儲存間隔
    "AdaptiveTol": 1e-3,  # 自適應容差
}
```

---

## 實際範例

### 範例 1: 基本靜電模擬

```python
import gdsfactory as gf
from gdsfactory.technology import LayerStack, LayerLevel
from gdsfactory.generic_tech import LAYER
from gplugins.palace import run_capacitive_simulation_palace
from math import inf

# 創建元件
component = gf.components.interdigital_capacitor()
c = gf.Component()
cap = c << component
c.add_ports(cap.ports)
substrate = gf.components.bbox(c, layer=LAYER.WAFER)
c << substrate

# 定義層疊
layer_stack = LayerStack(
    layers=dict(
        substrate=LayerLevel(
            layer=LAYER.WAFER,
            thickness=500,
            zmin=0,
            material="Si",
            mesh_order=99,
        ),
        metal=LayerLevel(
            layer=LAYER.WG,
            thickness=0.2,
            zmin=500,
            material="Nb",
            mesh_order=2,
        ),
    )
)

# 定義材料
material_spec = {
    "Si": {"relative_permittivity": 11.45, "relative_permeability": 1},
    "Nb": {"relative_permittivity": inf, "relative_permeability": 1},
    "vacuum": {"relative_permittivity": 1, "relative_permeability": 1},
}

# 執行模擬
results = run_capacitive_simulation_palace(
    c,
    layer_stack=layer_stack,
    material_spec=material_spec,
    solver_config={"Order": 1},  # ✅ 新 API
)

# 查看結果
print("電容矩陣:")
for (port_i, port_j), capacitance in results.capacitance_matrix.items():
    print(f"  C[{port_i},{port_j}] = {capacitance:.4e} F")
```

### 範例 2: 自定義 Solver

```python
# 高精度配置
results = run_capacitive_simulation_palace(
    component,
    layer_stack=layer_stack,
    material_spec=material_spec,
    solver_config={
        "Order": 2,  # 二階基函數
        "Electrostatic": {"Save": 2},
        "Linear": {
            "Type": "BoomerAMG",
            "KSPType": "CG",
            "Tol": 1e-10,  # 嚴格容差
            "MaxIts": 200,
        },
    },
    n_processes=4,
)
```

### 範例 3: 網格重複使用

```python
# 第一次模擬
results_1 = run_capacitive_simulation_palace(
    component,
    simulation_folder="./sim1",
)

# 重複使用網格（更快）
results_2 = run_capacitive_simulation_palace(
    component,
    mesh_file=results_1.mesh_location,
    simulation_folder="./sim2",
)
```

---

## 最佳實踐

### 1. 從簡單開始

```python
# ✅ 先用粗網格和低階數測試
solver_config = {"Order": 1}
mesh_parameters = {"default_characteristic_length": 50}
```

### 2. 逐步細化

```python
# 確認無誤後再提高精度
solver_config = {"Order": 2}
mesh_parameters = {"default_characteristic_length": 5}
```

### 3. 儲存重要結果

```python
# 使用明確的資料夾名稱
results = run_capacitive_simulation_palace(
    component,
    simulation_folder="./results/capacitor_final_v3",
)
```

### 4. 平行化

```python
# 使用多核心加速（不要超過實際核心數）
results = run_capacitive_simulation_palace(
    component,
    n_processes=4,  # 根據你的 CPU
)
```

---

## 故障排除

### ❌ 錯誤: `palace: command not found`

**原因**: Palace 未安裝或不在 PATH 中

**解決**:
```bash
which palace  # 檢查 Palace 路徑
# 如果沒有結果，請安裝 Palace
```

### ❌ 錯誤: `unexpected keyword argument 'element_order'`

**原因**: 使用舊 API 但 gplugins 版本是 2.0.0+

**解決**: 改用 `solver_config`
```python
# ❌ 舊
run_capacitive_simulation_palace(component, element_order=1)

# ✅ 新
run_capacitive_simulation_palace(component, solver_config={"Order": 1})
```

### ❌ 錯誤: `ModuleNotFoundError: No module named 'meshwell.prism'`

**原因**: gplugins 版本過舊

**解決**:
```bash
uv pip install --upgrade "gplugins>=2.0.0"
```

### ⚠️ 模擬很慢

**可能原因**:
- Order 太高
- 網格太細
- 沒有使用多核心

**解決**:
```python
# 1. 降低 Order
solver_config={"Order": 1}

# 2. 增大網格尺寸
mesh_parameters={"default_characteristic_length": 20}

# 3. 啟用平行處理
n_processes=4
```

### ⚠️ 記憶體不足

**解決**:
- 降低 `Order`
- 簡化幾何
- 增大網格尺寸

---

## 參考資源

### 官方資源
- [Palace GitHub](https://github.com/awslabs/palace)
- [Palace 文檔](https://awslabs.github.io/palace/)
- [Palace Solver 配置](https://awslabs.github.io/palace/stable/config/solver/)

### GDSFactory 資源
- [GDSFactory 文檔](https://gdsfactory.github.io/gdsfactory/)
- [gplugins 文檔](https://gdsfactory.github.io/gplugins/)
- [gplugins GitHub](https://github.com/gdsfactory/gplugins)

### 本地資源
- [API 遷移指南](./palace_api_migration.md)
- [範例程式碼](./palace_examples.py)

---

## 附錄: 常用配置模板

### 快速測試配置

```python
solver_config = {"Order": 1}
mesh_parameters = {"default_characteristic_length": 50}
n_processes = 1
```

### 生產環境配置

```python
solver_config = {
    "Order": 2,
    "Linear": {
        "Type": "BoomerAMG",
        "KSPType": "CG",
        "Tol": 1e-10,
        "MaxIts": 200,
    },
}
mesh_parameters = {"default_characteristic_length": 5}
n_processes = 4
```

### 高精度配置

```python
solver_config = {
    "Order": 3,
    "Linear": {
        "Type": "BoomerAMG",
        "KSPType": "GMRES",
        "Tol": 1e-12,
        "MaxIts": 500,
    },
}
mesh_parameters = {"default_characteristic_length": 2}
n_processes = 8
```

---

**祝學習順利！** 🚀

如有問題，請參考 [Palace 官方文檔](https://awslabs.github.io/palace/) 或 [gplugins GitHub Issues](https://github.com/gdsfactory/gplugins/issues)
