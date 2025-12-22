import re
import sys
from pathlib import Path

import pyvista as pv

# Default path to results
results_dir = Path("palace_sim_results/postpro/paraview/electrostatic")

if not results_dir.exists():
    print(f"Error: Directory not found: {results_dir}")
    print("Please check if the simulation ran successfully.")
    sys.exit(1)

# Strategy 1: Try finding the .pvd file
pvd_file = results_dir / "electrostatic.pvd"
target_file = None

if pvd_file.exists():
    print(f"Found PVD file: {pvd_file}")
    # PyVista might allow reading pvd, but robust fallback is manual cycle selection
    try:
        # Check if we can just read the last referenced file or if pvd reading works well
        # Let's try to find the latest Cycle folder manually, it is safer.
        pass
    except Exception:
        pass

# Strategy 2: Find the latest Cycle folder
# Folders like Cycle000001, Cycle000002...
cycle_folders = sorted(list(results_dir.glob("Cycle*")))

if not cycle_folders:
    # Only PVD? Try reading PVD
    if pvd_file.exists():
        target_file = pvd_file
    else:
        print(f"No Cycle folders or PVD file found in {results_dir}")
        sys.exit(1)
else:
    # Get the last one
    last_cycle = cycle_folders[-1]
    # In parallel simulations, we look for .pvtu
    pvtu_file = last_cycle / "data.pvtu"
    if pvtu_file.exists():
        target_file = pvtu_file
    else:
        # Maybe serial run, looking for .vtu?
        vtu_files = list(last_cycle.glob("*.vtu"))
        if vtu_files:
            target_file = vtu_files[0]

if not target_file:
    print("Could not identify a valid mesh file (.pvtu or .vtu) in the latest cycle.")
    sys.exit(1)

print(f"Opening: {target_file}")

# Read the mesh
try:
    mesh = pv.read(target_file)
except Exception as e:
    print(f"Failed to read file: {e}")
    sys.exit(1)

print("Available Arrays:", mesh.array_names)

# Create a plotter
plotter = pv.Plotter()

# Add the mesh to the scene
if "V" in mesh.array_names:
    print("Visualizing Electric Potential (V)...")
    # Show scalar field
    plotter.add_mesh(mesh, scalars="V", cmap="viridis", show_edges=False, opacity=0.8)
    plotter.add_scalar_bar(title="Electric Potential (V)")

    # Add axes
    plotter.add_axes()

    # Add a clip plane widget to see inside (interactive)
    print("Added Clip Plane Widget. Drag the arrow to cut through the volume.")
    plotter.add_mesh_clip_plane(mesh, scalars="V", cmap="viridis")

else:
    print(
        f"Warning: 'V' scalar not found. Showing default mesh. Available: {mesh.array_names}"
    )
    plotter.add_mesh(mesh, show_edges=True, opacity=0.5, color="lightgrey")
    plotter.add_axes()

plotter.show_grid()
plotter.show(title="Palace Simulation Result: Electric Potential")
