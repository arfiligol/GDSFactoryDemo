from kqcircuits.pya_resolver import pya
from kqcircuits.util.label import LabelOrigin
from kqcircuits.util.label_polygons import get_text_polygon

from kqcircuits.elements.chip_frame import ChipFrame


class MarkerlessChipFrame(ChipFrame):
    def _produce_markers(self):
        # do nothing
        return

    def _produce_labels(self):
        # 1) chip bounds and center
        x_min, x_max, y_min, y_max = self._box_points()
        x_center = (x_min + x_max) / 2

        # 2) determine label size and layers
        size = 350 * min(1, self.box.width() / 7000, self.box.height() / 7000)
        margin = self.text_margin
        # face = self.face()
        # layers = [face["base_metal_gap_wo_grid"], face["base_metal_gap_for_EBL"]]
        # prot = face["ground_grid_avoidance"]
        # origin_offset = self.dice_width

        def center_and_draw(text, y, origin):
            # build the polygon at the correct scale
            poly = get_text_polygon(text, size / 350 * 500)
            bbox = poly.bbox().to_dtype(self.layout.dbu)
            text_w = bbox.p2.x - bbox.p1.x

            # subtract half width from x_center
            x0 = x_center - text_w / 2

            # now drop it in
            self._produce_label(
                text, pya.DPoint(x0, y), origin, size=size, margin=margin
            )

        # top: mask name, use TOPLEFT but we already shifted x
        center_and_draw(self.name_mask, y_max, LabelOrigin.TOPLEFT)

        # bottom: chip name
        if self.name_chip:
            center_and_draw(self.name_chip, y_min, LabelOrigin.BOTTOMLEFT)
