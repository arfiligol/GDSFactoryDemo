import gdsfactory as gf
from gdsfactory.generic_tech import LAYER
from gdsfactory.technology import LayerLevel, LayerStack
from gplugins.common.utils.get_component_with_net_layers import (
    get_component_with_net_layers,
)

# 1. Recreate Component
pad = gf.Component("pad_atom")
pad << gf.components.rectangle(size=(4, 10), layer=(1, 0))

c = gf.Component("split_system_for_sim")
ref1 = c << pad
ref2 = c << pad
ref1.xmax = -0.5
ref2.xmin = 0.5

# Ports need to be on the same layer as polygons for net extraction?
c.add_port(name="o1", center=ref1.center, width=4, orientation=90, layer=(1, 0))
c.add_port(name="o2", center=ref2.center, width=4, orientation=90, layer=(1, 0))

c << gf.components.bbox(component=c, layer=(999, 0), top=5, bottom=5, left=5, right=5)

# 2. LayerStack
my_layer_stack = LayerStack(
    layers=dict(
        substrate=LayerLevel(layer=(999, 0), thickness=1.0, zmin=-1.0, material="Si"),
        metal=LayerLevel(layer=(1, 0), thickness=0.1, zmin=0.0, material="Au"),
    )
)

# 3. Flatten and Check Ports
c_flat = c.dup()
c_flat.flatten()
print(f"Original Ports: {[p.name for p in c.ports]}")
print(f"Flattened Ports: {[p.name for p in c_flat.ports]}")

# 4. Run get_component_with_net_layers
print("\n--- Running get_component_with_net_layers ---")
c_split = get_component_with_net_layers(
    component=c_flat,
    layer_stack=my_layer_stack,  # It should update this in-place if mutable?
    port_names=["o1", "o2"],
    delimiter="@",
)

# 5. Check Results
print("\n--- Split Component Polygons ---")
# Check which layers have polygons now
# Check which layers have polygons now
print("Layers present in split component:", c_split.layers)
# Skipped get_polygons iteration due to API issues

print("\n--- LayerStack Check ---")
for name, layer in my_layer_stack.layers.items():
    print(f"Layer '{name}': {layer.layer}")

# Check if new layers like "metal@o1" exist in LayerStack
if "metal@o1" in my_layer_stack.layers:
    print("\n✅ SUCCESS: 'metal@o1' found in LayerStack!")
else:
    print("\n❌ FAILURE: 'metal@o1' NOT found in LayerStack.")
