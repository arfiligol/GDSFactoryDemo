from kqcircuits.pya_resolver import pya
from kqcircuits.util.parameters import add_parameters_from

from kqcircuits.elements.launcher import Launcher


@add_parameters_from(
    Launcher,
    face_ids=["1t1"],
    s=150.0,
    l=160.0,
    a_launcher=150.0,
    b_launcher=85.0,
    launcher_frame_gap=85.0,
)
class ASLauncher(Launcher):
    """Launcher subclass with fixed geometry parameters."""

    def build(self):
        super().build()
        # self.refpoints["end"] = pya.DPoint(self.l + self.s, 0)
        self.refpoints["end"] = pya.DPoint(self.l + self.s, 0)
        self.refpoints["back_ground"] = pya.DPoint(
            self.l + self.s + self.launcher_frame_gap, 0
        )

    pass
