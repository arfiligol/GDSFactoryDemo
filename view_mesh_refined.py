import sys

import gmsh

# Default filename
filename = (
    sys.argv[1]
    if len(sys.argv) > 1
    else "/Users/arfiligol/Codes/Python/GDSFactoryDemo/palace_sim_results/my_design$1_net_layers.msh"
)

gmsh.initialize()
gmsh.open(filename)

# --- Visualization Settings ---

# 1. Turn off the "messy" internal volume edges
# By default, GMSH shows edges of all tetrahedra. Turning this off cleans up the view significantly.
gmsh.option.setNumber("Mesh.VolumeEdges", 0)

# 2. Ensure Surface edges are visible (so we see the structure)
gmsh.option.setNumber("Mesh.SurfaceEdges", 1)

# 3. Enable transparency seems helpful to see inside
# But simply hiding volume edges is often enough.
# Let's set some nice defaults.
gmsh.option.setNumber("Mesh.SurfaceFaces", 1)
gmsh.option.setNumber(
    "Mesh.VolumeFaces", 1
)  # Needed for clipping to work well often, but edges=0 hides the lines

# 4. Hide geometry points (often cluttering)
gmsh.option.setNumber("Geometry.Points", 0)
gmsh.option.setNumber("Geometry.Curves", 0)  # Hide CAD curves, just show mesh

# 5. Optional: Color setup or Clipping
# We can open the Clipping Plane window automatically?
# Not easily via API, but we can set up the view.

# 6. Hide "vacuum" physical groups
# Iterate over all physical groups to find any named "vacuum" and hide them.
physical_groups = gmsh.model.getPhysicalGroups()
found_vacuum = False
for dim, tag in physical_groups:
    name = gmsh.model.getPhysicalName(dim, tag)
    if "vacuum" in name.lower():
        if not found_vacuum:
            # Print this header only once
            print("Found 'vacuum' physical groups. Hiding them...")
            found_vacuum = True

        print(f" - Hiding '{name}' (Dim: {dim}, Tag: {tag})")

        # Get the underlying geometric entities for the physical group.
        entities = gmsh.model.getEntitiesForPhysicalGroup(dim, tag)
        dim_tags = [(dim, entity_tag) for entity_tag in entities]

        # Set visibility to 0 (hidden) for these entities.
        gmsh.model.setVisibility(dim_tags, 0, recursive=True)

if not found_vacuum:
    print("Warning: No physical groups containing 'vacuum' were found.")

print(f"Opened {filename} with refined visualization settings.")
print("Tip: Double-click the bottom status bar to open 'Quick Options'.")
print(
    "Tip: Use Tools > Options > Mesh to toggle 'Volume edges' if you want to see them again."
)
print("Tip: Use Tools > Clipping to cut through the model.")

gmsh.fltk.run()
gmsh.finalize()
