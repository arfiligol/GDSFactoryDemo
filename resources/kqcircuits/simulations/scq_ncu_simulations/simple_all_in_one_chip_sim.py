from kqcircuits.simulations.scq_ncu_simulations.chip_wrapper_simulation import ChipWrapperSimulation
from kqcircuits.scq_ncu_layout.chips.simple_all_in_one_chip import SimpleAllInOneChip
from kqcircuits.util.parameters import add_parameters_from


@add_parameters_from(SimpleAllInOneChip)
class SimpleAllInOneChipSimulation(ChipWrapperSimulation):
    """Simulation wrapper that reuses SimpleAllInOneChip geometry and adds ports."""

    CHIP_CLASS = SimpleAllInOneChip

    # Default port mapping matches ASLauncher-generated refpoints
    port_refpoints = [
        {"number": 1, "signal": "Launcher1_end", "ground": "Launcher1_back_ground"},
        {"number": 2, "signal": "Launcher4_end", "ground": "Launcher4_back_ground"},
    ]
