# Palace API 遷移指南 (v1.4.2 → v2.0.0)

本文檔說明如何將現有的 Palace 程式碼從 gplugins 1.4.2 遷移到 2.0.0。

## 主要變更

### 靜電模擬 API

| 變更類型 | v1.4.2 | v2.0.0 |
|---------|--------|--------|
| Element Order | `element_order=1` | `solver_config={"Order": 1}` |
| Solver 參數 | `simulator_params={...}` | `solver_config={"Linear": {...}}` |

### 散射參數模擬 API

✅ **無變更** - 保持原有 API

## 快速遷移

### 1. 僅使用預設值

```python
# 舊版
results = run_capacitive_simulation_palace(component)

# 新版 - 無需改動
results = run_capacitive_simulation_palace(component)
```

### 2. 自定義 Order

```python
# 舊版
results = run_capacitive_simulation_palace(
    component,
    element_order=2,
)

# 新版
results = run_capacitive_simulation_palace(
    component,
    solver_config={"Order": 2},
)
```

### 3. 自定義 Solver 參數

```python
# 舊版
results = run_capacitive_simulation_palace(
    component,
    element_order=1,
    simulator_params={
        "Type": "BoomerAMG",
        "Tol": 1e-10,
    },
)

# 新版
results = run_capacitive_simulation_palace(
    component,
    solver_config={
        "Order": 1,
        "Linear": {
            "Type": "BoomerAMG",
            "Tol": 1e-10,
        },
    },
)
```

## 完整對照範例

### 舊版 (v1.4.2)

```python
from gplugins.palace import run_capacitive_simulation_palace

results = run_capacitive_simulation_palace(
    component,
    element_order=2,
    n_processes=4,
    layer_stack=layer_stack,
    material_spec=material_spec,
    mesh_parameters=mesh_params,
    simulator_params={
        "Type": "BoomerAMG",
        "KSPType": "CG",
        "Tol": 1e-8,
        "MaxIts": 100,
    },
)
```

### 新版 (v2.0.0)

```python
from gplugins.palace import run_capacitive_simulation_palace

results = run_capacitive_simulation_palace(
    component,
    n_processes=4,
    layer_stack=layer_stack,
    material_spec=material_spec,
    mesh_parameters=mesh_params,
    solver_config={
        "Order": 2,
        "Electrostatic": {
            "Save": 2,
        },
        "Linear": {
            "Type": "BoomerAMG",
            "KSPType": "CG",
            "Tol": 1e-8,
            "MaxIts": 100,
        },
    },
)
```

## 遷移檢查清單

- [ ] 將 `element_order=X` 改為 `solver_config={"Order": X}`
- [ ] 將 `simulator_params` 內容移至 `solver_config["Linear"]`
- [ ] 確認其他參數（`layer_stack`, `material_spec` 等）保持不變
- [ ] 測試更新後的程式碼
- [ ] 散射參數模擬無需修改

## 為什麼改變？

新的 `solver_config` 參數提供：
1. **更靈活的配置** - 直接對應 Palace 配置文件結構
2. **更完整的選項** - 可使用 Palace 的所有求解器功能
3. **更好的可維護性** - 統一的配置方式

## 需要幫助？

- 參考 [Palace Tutorial](./palace_tutorial.md)
- 查看 [範例程式碼](./palace_examples.py)
- 訪問 [gplugins GitHub](https://github.com/gdsfactory/gplugins/issues)
