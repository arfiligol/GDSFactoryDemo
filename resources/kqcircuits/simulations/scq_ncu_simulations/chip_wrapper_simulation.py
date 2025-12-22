from __future__ import annotations

from typing import Type, Any

from kqcircuits.pya_resolver import pya
from kqcircuits.simulations.simulation import Simulation
from kqcircuits.simulations.port import InternalPort


class ChipWrapperSimulation(Simulation):
    """
    Generic Simulation that reuses an existing Chip PCell.

    Subclasses must set class attribute `CHIP_CLASS` to an Element/PCell subclass (e.g. a Chip).

    Parameters taken by the chip are forwarded automatically using pcell_params_by_name.
    Ports can be specified via `port_refpoints`, which maps to refpoints exposed by the chip instance.
    """

    CHIP_CLASS: Type[Any] | None = None

    # Name used when instantiating the chip (prefix for exposed refpoints)
    chip_inst_name: str = "Chip"

    # Optional: list of dicts defining ports built from refpoints exposed by the chip
    # Example: [{"number": 1, "signal": "Launcher1_end", "ground": "Launcher1_back_ground"}, ...]
    port_refpoints: list[dict[str, Any]] = []

    def chip_class(self) -> Type[Any]:  # to allow overriding instead of class attribute, if desired
        if self.CHIP_CLASS is None:
            raise ValueError("CHIP_CLASS not set for ChipWrapperSimulation subclass")
        return self.CHIP_CLASS

    def build(self):
        # Insert the chip as a subcell. Forward only parameters that the chip supports.
        chip_cls = self.chip_class()
        params = self.pcell_params_by_name(chip_cls)
        _, _ = self.insert_cell(chip_cls, pya.DTrans(), inst_name=self.chip_inst_name, **params)

        # Optionally adjust simulation box from chip parameters if present
        try:
            # If chip exposes width/height, set simulation box accordingly (origin at 0,0)
            w = float(getattr(self, "chip_width", 0.0))
            h = float(getattr(self, "chip_height", 0.0))
            if w > 0.0 and h > 0.0:
                self.box = pya.DBox(0, 0, w, h)
        except Exception:
            pass

        # Create ports based on refpoint names
        for pd in self.port_refpoints:
            try:
                n = int(pd["number"])
                sig = pd["signal"]
                gnd = pd["ground"]
            except Exception as e:
                raise ValueError(f"Invalid port_refpoints entry: {pd}") from e

            # Chip refpoints are exposed with prefix '<inst_name>_'
            sname = f"{self.chip_inst_name}_{sig}" if f"{self.chip_inst_name}_{sig}" in self.refpoints else sig
            gname = f"{self.chip_inst_name}_{gnd}" if f"{self.chip_inst_name}_{gnd}" in self.refpoints else gnd

            sp = self.refpoints[sname]
            gp = self.refpoints[gname]

            self.ports.append(
                InternalPort(
                    n,
                    sp,
                    gp,
                    resistance=50,
                    reactance=0,
                    inductance=0,
                    capacitance=0,
                    junction=False,
                    etch_width=None,
                    floating=False,
                )
            )

