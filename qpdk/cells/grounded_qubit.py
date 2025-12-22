"""Grounded LC Oscillator / Qubit component."""

from __future__ import annotations

import gdsfactory as gf
from gdsfactory.component import Component
from gdsfactory.typings import LayerSpec

from qpdk.tech import LAYER

__all__ = ["grounded_capacitor"]


@gf.cell
def grounded_capacitor(
    pad_size: tuple[float, float] = (400.0, 400.0),
    gap_width: float = 30.0,
    layer_metal: LayerSpec = LAYER.M1_DRAW,
    layer_etch: LayerSpec = LAYER.M1_ETCH,
) -> Component:
    """Creates a grounded capacitor pad in a ground plane gap.

    This represents a grounded LC oscillator where the pad is one side
    of the capacitor and the surrounding ground plane is the other.

    Args:
        pad_size: (width, height) of the capacitor pad in μm.
        gap_width: Width of the etched gap around the pad in μm.
        layer_metal: Layer for the metal pad.
        layer_etch: Layer for the etched region (gap).

    Returns:
        Component: A gdsfactory component with the grounded capacitor geometry.
    """
    c = Component()

    # 1. Create the metal pad
    pad = gf.components.rectangle(size=pad_size, layer=layer_metal, centered=True)
    c.add_ref(pad)

    # 2. Create the etch area (gap)
    # The gap surrounds the pad. The outer boundary size is pad_size + 2*gap_width.
    etch_outer_size = (pad_size[0] + 2 * gap_width, pad_size[1] + 2 * gap_width)
    etch_background = gf.components.rectangle(
        size=etch_outer_size, layer=layer_etch, centered=True
    )

    # 3. Use boolean operation to subtract the pad area from the etch area
    # This creates the "gap" in the ground plane.
    # Note: Even though they are on different layers, we subtract B from A
    # to define the final geometry of the etch layer.
    gap = gf.boolean(A=etch_background, B=pad, operation="-", layer=layer_etch)
    c.add_ref(gap)

    # 4. Add a SIM_AREA box (required by this PDK's LayerStack for 3D/Simulation)
    # It should be at least as large as the etch area to define the simulation domain.
    c.add_polygon(
        [
            (-etch_outer_size[0] / 2, -etch_outer_size[1] / 2),
            (etch_outer_size[0] / 2, -etch_outer_size[1] / 2),
            (etch_outer_size[0] / 2, etch_outer_size[1] / 2),
            (-etch_outer_size[0] / 2, etch_outer_size[1] / 2),
        ],
        layer=LAYER.SIM_AREA,
    )

    # Add a port for coupling to the pad
    c.add_port(
        name="pad", center=(0, 0), width=pad_size[0], orientation=90, layer=layer_metal
    )

    # Add metadata
    c.info["pad_size"] = pad_size
    c.info["gap_width"] = gap_width

    return c


if __name__ == "__main__":
    c = grounded_capacitor()
    c.show()
