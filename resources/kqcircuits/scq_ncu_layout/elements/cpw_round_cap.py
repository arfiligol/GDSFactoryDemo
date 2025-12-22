"""NCU-specific CPW round cap element for carving a semicircular gap shell."""

import math

from kqcircuits.elements.element import Element
from kqcircuits.pya_resolver import pya
from kqcircuits.util.parameters import Param, pdt


class CpwRoundCap(Element):
    """Create a semicircular shell on the gap layer at the CPW end.

    The shell corresponds to the gap between the centre conductor and the ground, leaving
    a rounded termination when the gap is processed against `base_metal_addition`.
    """

    direction = Param(pdt.TypeString, "Direction of the cap ('up', 'down', 'left', 'right')", "up")

    def build(self):
        outer_r = float(self.a) / 2 + float(self.b)
        inner_r = float(self.a) / 2

        region = self._semiring_region(inner_r, outer_r)

        direction = (self.direction or "up").lower()
        if direction == "down":
            region.transform(pya.ICplxTrans(1, 180, False, 0, 0))
        elif direction == "left":
            region.transform(pya.ICplxTrans(1, 90, False, 0, 0))
        elif direction == "right":
            region.transform(pya.ICplxTrans(1, -90, False, 0, 0))

        self.cell.shapes(self.get_layer("base_metal_gap_wo_grid")).insert(region)

    def _semiring_region(self, inner_r: float, outer_r: float) -> pya.Region:
        steps = max(8, self.n)  # reuse element discretisation setting
        dbu = self.layout.dbu

        def arc_points(radius: float) -> list[pya.DPoint]:
            pts = []
            for i in range(steps + 1):
                angle = math.pi - i * math.pi / steps  # pi -> 0 (left to right)
                pts.append(pya.DPoint(radius * math.cos(angle), radius * math.sin(angle)))
            return pts

        outer_pts = arc_points(outer_r)
        outer_pts.extend([pya.DPoint(outer_r, 0), pya.DPoint(-outer_r, 0)])

        inner_pts = arc_points(inner_r)
        inner_pts.extend([pya.DPoint(-inner_r, 0), pya.DPoint(inner_r, 0)])

        outer_region = pya.Region(pya.DPolygon(outer_pts).to_itype(dbu))
        inner_region = pya.Region(pya.DPolygon(inner_pts).to_itype(dbu))

        return outer_region - inner_region
