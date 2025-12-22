"""Palace 模擬範例 (gplugins 2.0.0+)

基於 gplugins 官方測試範例修正，展示正確的 Palace 靜電模擬設置。

需求:
- gplugins >= 2.0.0
- Palace 已安裝並在 PATH 中
"""

from math import inf

import gdsfactory as gf
from gdsfactory.components.analog.interdigital_capacitor import interdigital_capacitor
from gdsfactory.generic_tech import LAYER
from gdsfactory.technology import LayerLevel, LayerStack
from gplugins.palace import run_capacitive_simulation_palace
from meshwell.resolution import ConstantInField, ThresholdField

# 層疊定義 - 使用 "bw" 作為金屬層名稱 (與官方測試一致)
layer_stack = LayerStack(
    layers=dict(
        substrate=LayerLevel(
            name="substrate",
            layer=LAYER.WAFER,
            thickness=500,
            zmin=0,
            material="Si",
            mesh_order=99,
        ),
        bw=LayerLevel(
            name="bw",
            layer=LAYER.WG,
            thickness=200e-3,  # 200 nm
            zmin=500,
            material="Nb",
            mesh_order=2,
        ),
    )
)

# 材料特性
material_spec = {
    "Si": {"relative_permittivity": 11.45, "relative_permeability": 1},
    "Nb": {"relative_permittivity": inf, "relative_permeability": 1},
    "vacuum": {"relative_permittivity": 1, "relative_permeability": 1},
}


@gf.cell
def create_capacitor_geometry():
    """創建帶有正確邊界條件的電容器幾何"""
    c = gf.Component()
    cap = c << interdigital_capacitor()

    # 關鍵: Port 命名需要加上層前綴 "bw_"
    for port in cap.ports:
        c.add_port(name=f"bw_{port.name}", port=port)

    # 關鍵: 添加基板邊界層 (比元件大 50um)
    c.kdb_cell.shapes(LAYER.WAFER).insert(c.bbox().enlarged(50, 50))

    return c


def get_mesh_parameters(c):
    """網格參數 - 基於官方測試"""
    return dict(
        default_characteristic_length=50,
        resolution_specs={
            "bw": [ConstantInField(resolution=10, apply_to="surfaces")],
            "substrate": [
                ConstantInField(resolution=20, apply_to="curves"),
                ConstantInField(resolution=15, apply_to="surfaces"),
                ConstantInField(resolution=30, apply_to="volumes"),
            ],
            "vacuum": [ConstantInField(resolution=20, apply_to="surfaces")],
            **{
                f"bw@{port.name}___substrate": [
                    ThresholdField(
                        sizemin=2, distmin=4, distmax=30, sizemax=10, apply_to="curves"
                    )
                ]
                for port in c.ports
            },
        },
    )


def main():
    """執行 Palace 靜電模擬"""

    # 1. 創建正確的幾何
    print("創建電容器幾何...")
    component = create_capacitor_geometry()
    print(f"  元件: {component.name}")
    print(f"  Ports: {[p.name for p in component.ports]}")

    # 2. 執行模擬
    print("\n執行 Palace 靜電模擬...")
    results = run_capacitive_simulation_palace(
        component,
        layer_stack=layer_stack,
        material_spec=material_spec,
        mesh_parameters=get_mesh_parameters(component),
        solver_config={"Order": 1},
        n_processes=4,
    )

    # 3. 顯示結果
    print("\n電容矩陣:")
    for (port_i, port_j), C in results.capacitance_matrix.items():
        print(f"  C[{port_i},{port_j}] = {C:.4e} F")

    print("\n模擬完成!")


if __name__ == "__main__":
    main()
