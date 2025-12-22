from functools import partial
from pathlib import Path

import gdsfactory as gf
from gdsfactory.read import from_yaml

from qpdk import tech
from qpdk.cells.chip import chip_edge
from qpdk.cells.helpers import apply_additive_metals, fill_magnetic_vortices
from qpdk.helper import layerenum_to_tuple


@gf.cell
def filled_qubit_test_chip(
    yaml_path: str | Path = Path(__file__).parent / "qubit_test_chip.pic.yml",
):
    """Returns a qubit test chip filled with magnetic vortex trapping rectangles.

    Rouhly corresponds to the sample in :cite:`tuokkolaMethodsAchieveNearmillisecond2025`.
    """
    c = gf.Component()
    test_chip = from_yaml(
        yaml_path,
        routing_strategies=tech.routing_strategies,
    )
    c << fill_magnetic_vortices(
        component=test_chip,
        rectangle_size=(15.0, 15.0),
        gap=70.0,
        stagger=2,
    )
    # Add chip edge component
    chip_edge_ref = c << chip_edge(
        size=(test_chip.xsize + 230, test_chip.ysize + 200),
        width=100.0,
        layer=tech.LAYER.M1_ETCH,
    )
    # Position chip edge to align with test chip bounds
    chip_edge_ref.move((test_chip.xmin - 100, test_chip.ymin - 100))
    # Flip-chip
    if any(
        layerenum_to_tuple(layer_enum) in c.layers
        for layer_enum in (tech.LAYER.M2_DRAW, tech.LAYER.M2_ETCH)
    ):
        chip_edge_ref = c << chip_edge(
            size=(test_chip.xsize + 230, test_chip.ysize + 200),
            width=100.0,
            layer=tech.LAYER.M2_ETCH,
        )
        # Position chip edge to align with test chip bounds
        chip_edge_ref.move((test_chip.xmin - 100, test_chip.ymin - 100))
        c << fill_magnetic_vortices(
            component=test_chip,
            rectangle_size=(15.0, 15.0),
            gap=70.0,
            stagger=2,
            exclude_layers=[
                (tech.LAYER.M2_ETCH, 80),
                (tech.LAYER.M2_DRAW, 80),
            ],
            fill_layer=tech.LAYER.M2_ETCH,
        )

    # Get final 'negative' layout
    return apply_additive_metals(c)


filled_flipmon_test_chip = partial(
    filled_qubit_test_chip, Path(__file__).parent / "flipmon_test_chip.pic.yml"
)
