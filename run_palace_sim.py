# %%
import shutil
from pathlib import Path

import gdsfactory as gf
from gdsfactory.generic_tech import LAYER, get_generic_pdk
from gdsfactory.technology import LayerLevel, LayerStack, LayerViews
from gplugins.palace import run_capacitive_simulation_palace

# 激活 PDK
pdk = get_generic_pdk()
pdk.activate()

# --- 視覺化設定：自定義 LayerViews (顏色與透明度) ---
views = LayerViews()  # type: ignore
views.add_layer_view(
    name="WAFER", layer=LAYER.WAFER, color="lightgrey", transparent=True
)  # type: ignore
views.add_layer_view(name="M1", layer=LAYER.M1, color="gold", transparent=False)  # type: ignore
views.add_layer_view(
    name="VACUUM", layer=LAYER.VACUUM, color="white", transparent=True, alpha=0.1
)  # type: ignore

# %% [markdown]
# ## 2. Draw Layout
# 繪製 2D 幾何形狀。為了讓 3D 看得更清楚，我們讓基板比金屬大一點。
#
# I'm going to try a double pad capacitor on a substrate.

# %%
c = gf.Component("my_design")

# Define the atomic components
# pad = gf.Component("rectangular_pad")
# pad << gf.components.rectangle(size=(4, 10), layer=LAYER.M1)

# 1. 繪製金屬層 (M1)
pad1_ref = c << gf.components.rectangle(size=(4, 10), layer=LAYER.M1)
pad2_ref = c << gf.components.rectangle(size=(4, 10), layer=LAYER.M1)

# Separate the pads
pad1_ref.move((2.5, 0))
pad2_ref.move((-2.5, 0))
# This form a 1.0 um gap between the pads


# 2. 繪製基板層 (WAFER)
c << gf.components.bbox(c, layer=LAYER.WAFER, top=2, bottom=2, left=2, right=2)

# 3. 繪製真空層 (VACUUM)
c << gf.components.bbox(c, layer=LAYER.VACUUM, top=10, bottom=10, left=10, right=10)

# %% [markdown]
# ## 2-1. Show in KLayout or Plot in Notebook
# 查看 2D 佈局。現在你應該能看到金色金屬疊在灰色的基板上。

# %%
# 我們傳入自定義的 views 來顯示顏色
c.show()
c.write_gds(
    "/Users/arfiligol/Codes/Python/GDSFactoryDemo/my_design.gds", with_metadata=False
)
# %%
c.add_port(
    name="o1",
    center=pad1_ref.center,
    width=4,
    orientation=90,  # 方向其實不重要，主要是位置和層
    layer=LAYER.M1,
)
c.add_port(name="o2", center=pad2_ref.center, width=4, orientation=90, layer=LAYER.M1)


# %% [markdown]
# ## 3. Convert to 3D & Show it in Notebook
# 結合 LayerStack（物理厚度）與 LayerViews（顏色）產生 3D 模型。

# %%
# 定義物理層疊 (LayerStack)
my_layer_stack = LayerStack(
    layers=dict(
        vacuum=LayerLevel(
            name="vacuum",
            layer=LAYER.VACUUM,
            thickness=20.0,
            zmin=-10.0,
            material="vacuum",
            mesh_order=3,
        ),
        substrate=LayerLevel(
            name="substrate",
            layer=LAYER.WAFER,
            thickness=1.0,
            zmin=-1.0,
            material="Si",
            mesh_order=2,
        ),
        metal=LayerLevel(
            name="metal",
            layer=LAYER.M1,
            thickness=0.1,
            zmin=0.0,
            material="Al",
            mesh_order=1,
        ),
    )
)

print("Generating 3D Visualization...")
# 傳入 layer_views=views，3D 引擎就會照我們設定的顏色渲染
scene = c.to_3d(layer_stack=my_layer_stack, layer_views=views)
# scene.show()

# %% [markdown]
# ## 4. Mesh with Meshwell
# 使用 `meshwell` 生成有限元素模擬用的網格 (Mesh)。

# %%
import matplotlib.pyplot as plt
from gplugins.meshwell.get_meshwell_3D import get_meshwell_prisms
from meshwell.cad import cad
from meshwell.mesh import mesh
from meshwell.resolution import ConstantInField, ExponentialField, ThresholdField
from meshwell.visualization import plot2D

plt.style.use("default")

# %%
# 定義每個層/材料的網格解析度 (單位: um)
# 數值越小，網格越細，模擬越準但越慢
# 定義金屬的解析度設定
# The reason we need to specify "metal@o1" and "metal@o2" is that gplugins will cut the layer and rename it to "metal@o1" and "metal@o2".
metal_res = [
    ThresholdField(
        apply_to="surfaces",  # 從哪裡開始算距離？
        distmin=0.1,  # 距離表面 0 ~ 0.1 um 的範圍內
        sizemin=0.05,  # 網格大小維持在 0.1 um (超細)
        distmax=2.0,  # 距離表面 > 2.0 um 的地方
        sizemax=2.0,  # 網格大小放寬到 2.0 um (變粗)
    ),
    ConstantInField(resolution=0.05, apply_to="surfaces"),
]

resolutions = {
    "substrate": [ConstantInField(resolution=0.25, apply_to="surfaces")],
    "metal": metal_res,
    # 手動補上這兩行，讓 gplugins 在切層後也能對 Pad 應用細網格
    "metal@o1": metal_res,
    "metal@o2": metal_res,
}

print("Generating Prisms...")
# 1. 將 Component 轉換為 meshwell 的幾何實體 (Prisms)
# 注意：layer_stack 中的 layer 名稱需與 resolutions 中的 key 對應
prisms = get_meshwell_prisms(
    component=c,
    layer_stack=my_layer_stack,
)

print("Generating .xao file...")
# 2. 輸出幾何檔 (.xao)
cad(
    entities_list=prisms,
    output_file=Path("mesh.xao"),
)

print("Meshing...")
# 3. 生成網格 (.msh)
# 注意：需確保 GMSH 已安裝並在 PATH 中
print("Mesh generated: mesh.msh")

# %%
# for default_characteristic_length in [10]:
#     output_mesh = mesh(
#         3,
#         input_file=Path("mesh.xao"),
#         output_file=Path(
#             "/Users/arfiligol/Codes/Python/GDSFactoryDemo/mesh_threshold.msh"
#         ),
#         resolution_specs=resolutions,
#         default_characteristic_length=default_characteristic_length,
#         verbosity=5,
#         n_threads=4,
#     )

#     # I agree that it is better to view with gmsh directly.
#     # # Visualize with meshwell plot2D
#     # plot2D(
#     #     output_mesh,
#     #     title=f"default_characteristic_length = {default_characteristic_length}",
#     #     wireframe=True,
#     #     ignore_lines=True,
#     # )


# %% [markdown]
# ### Run Palace Simulation with gPlugins

# %%
# 補上缺少的材料定義
# Palace 需要知道每個材料的物理性質 (最重要的是 relative_permittivity)
my_material_spec = {
    "Si": {"relative_permittivity": 11.9},
    "SiO2": {"relative_permittivity": 3.9},
    "Au": {
        "relative_permittivity": 1.0
    },  # 金屬在靜電模擬中主要是邊界條件，介電係數設 1 即可
    "Al": {"relative_permittivity": 1.0},  # 以防萬一你也用了 Al
    "vacuum": {"relative_permittivity": 1.0},
}


# %% [markdown]
# ### Perform Convergence Study

# %%
import os

# --- Simulation Parameters ---
# 1. Define a range of mesh refinements to test.
# Smaller 'default_characteristic_length' means a finer mesh.
refinement_levels = [5.0, 2.5, 1.0, 0.5]

# 2. Set the number of cores for the simulation.
# We use all available cores on the M4 Pro.
try:
    num_cores = os.cpu_count()
    print(f"--- Using {num_cores} cores for simulation. ---")
except Exception:
    num_cores = 4  # Fallback
    print(f"--- Could not detect CPU count, defaulting to {num_cores} cores. ---")


# 3. Store results here
convergence_results = []

# --- Start Simulation Loop ---
for i, resolution in enumerate(refinement_levels):
    print("\n" + "=" * 80)
    print(
        f"Starting Run {i + 1}/{len(refinement_levels)} with Default Characteristic Length = {resolution}"
    )
    print("=" * 80)

    # Use a unique folder for each simulation run
    sim_folder = Path(f"palace_sim_run_{resolution}").resolve()
    if sim_folder.exists():
        print(f"Clearing old directory: {sim_folder}")
        shutil.rmtree(sim_folder)

    try:
        results = run_capacitive_simulation_palace(
            component=c,
            layer_stack=my_layer_stack,
            material_spec=my_material_spec,
            n_processes=num_cores,  # Pass the number of cores
            simulation_folder=sim_folder,
            mesh_parameters=dict(
                resolution_specs=resolutions,
                default_characteristic_length=resolution,  # Use the value for this run
                verbosity=5,
            ),
        )
    except Exception as e:
        print(f"\n❌ Simulation Failed for resolution {resolution}: {e}")
        convergence_results.append((resolution, "Failed"))
    else:
        print(f"\n✅ Simulation Successful for resolution {resolution}")
        c_mutual = results.capacitance_matrix.get(("o1", "o2"))
        if c_mutual:
            capacitance_fF = abs(c_mutual) * 1e15
            print(f"  > Mutual Capacitance: {capacitance_fF:.4f} fF")
            convergence_results.append((resolution, capacitance_fF))
        else:
            print("  > Could not find mutual capacitance in results.")
            convergence_results.append((resolution, "Not Found"))

# --- Final Summary ---
print("\n" + "=" * 80)
print("Convergence Study Summary")
print("=" * 80)
print("Mesh Fineness (Default Char. Length) | Capacitance (fF)")
print("--------------------------------------|-----------------")
for res, cap in convergence_results:
    # Format the output to align the columns
    res_str = f"{res:.4f}"
    if isinstance(cap, float):
        cap_str = f"{cap:.4f}"
    else:
        cap_str = str(cap)
    print(f"{res_str:<37} | {cap_str}")

print("=" * 80)
print("Note: Smaller 'Default Char. Length' means a finer (better) mesh.")


# %%
