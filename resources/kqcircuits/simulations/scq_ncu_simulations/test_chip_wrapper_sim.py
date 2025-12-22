from kqcircuits.simulations.scq_ncu_simulations.chip_wrapper_simulation import ChipWrapperSimulation
from kqcircuits.scq_ncu_layout.chips.test_chip import TestChip
from kqcircuits.util.parameters import add_parameters_from


@add_parameters_from(TestChip)
class TestChipWrapperSimulation(ChipWrapperSimulation):
    """Simulation wrapper that reuses TestChip geometry and adds ports."""

    CHIP_CLASS = TestChip

    # Default port mapping; adjust if your chip refpoint names differ
    port_refpoints = [
        {"number": 1, "signal": "L1_end", "ground": "L1_back_ground"},
        {"number": 2, "signal": "L2_end", "ground": "L2_back_ground"},
    ]
