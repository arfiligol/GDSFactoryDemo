from math import pi

from kqcircuits.elements.ili_development.a_s_launcher import ASLauncher
from kqcircuits.elements.meander import Meander
from kqcircuits.elements.waveguide_composite import Node, WaveguideComposite
from kqcircuits.pya_resolver import pya
from kqcircuits.scq_layout.qubits.floating_qubit import FloatingQubit
from kqcircuits.scq_ncu_layout.elements.cpw_round_cap import CpwRoundCap
from kqcircuits.scq_ncu_layout.nculib import NCUlib
from kqcircuits.util.parameters import Param, pdt


class SimpleAllInOneChip(NCUlib):
    """
    This chip only contains a feedline, a resonator and a floating quibt.
    """

    # The Parameters for this chip
    # Chip Frame
    chip_width = Param(
        pdt.TypeDouble,
        "Chip width (µm)",
        9900,
        unit="µm",
        docstring="Total chip width measured along x; the frame box extends ±width/2 from origin.",
    )
    chip_height = Param(
        pdt.TypeDouble,
        "Chip height (µm)",
        9900,
        unit="µm",
        docstring="Total chip height measured along y; the frame box extends ±height/2 from origin.",
    )
    # Readout Resonator
    readout_sep = Param(
        pdt.TypeDouble,
        "Ground gap between readout resonator and RTL (µm)",
        13,
        unit="µm",
    )
    readout_coupling_length = Param(
        pdt.TypeDouble,
        "The length of the coupling part (straight part before the bend) of the readout resonator (µm)",
        250,
        unit="µm",
    )
    resonator_length = Param(
        pdt.TypeDouble,
        "The length of the readout resonator (µm)",
        9000,
        unit="µm",
    )

    def build(self):
        self._produce_frame()
        # self.insert_cell(
        #     FloatingQubit,
        #     pya.Trans(float(self.chip_width / 2), float(self.chip_height / 2) + 2500)
        #     * pya.DTrans.R90,
        #     "Q0",
        # )
        self._produce_readout_resonator(
            pya.DPoint(4848, 7230),
        )
        self._produce_RTL()
        pass

    def _produce_frame(self):
        chip_width = float(self.chip_width)
        chip_height = float(self.chip_height)
        box = pya.DBox(0, 0, chip_width, chip_height)
        region = pya.Region(box.to_itype(self.layout.dbu))
        self.cell.shapes(self.get_layer("ground_grid_avoidance")).insert(region)

        # Launchers
        self.insert_cell(  # Left Top
            ASLauncher,
            pya.DTrans(0 + 650, chip_height / 2) * pya.Trans.R180,
            inst_name="Launcher1",
        )
        # self.insert_cell(  # Top Left
        #     ASLauncher,
        #     pya.DTrans(0 + 1600, chip_height - 650) * pya.Trans.R90,
        #     inst_name="Launcher2",
        # )
        # self.insert_cell(  # Top Right
        #     ASLauncher,
        #     pya.DTrans(chip_width - 1600, chip_height - 650) * pya.Trans.R90,
        #     inst_name="Launcher3",
        # )
        self.insert_cell(  # Right Top
            ASLauncher,
            pya.DTrans(chip_width - 650, chip_height / 2),
            inst_name="Launcher4",
        )
        # self.insert_cell(  # Right Bottom
        #     ASLauncher,
        #     pya.DTrans(chip_width - 650, 0 + 1600),
        #     inst_name="Launcher5",
        # )
        # self.insert_cell(  # Bottom Right
        #     ASLauncher,
        #     pya.DTrans(chip_width - 1600, 0 + 650) * pya.Trans.R270,
        #     inst_name="Launcher6",
        # )
        # self.insert_cell(  # Bottom Left
        #     ASLauncher,
        #     pya.DTrans(0 + 1600, 0 + 650) * pya.Trans.R270,
        #     inst_name="Launcher7",
        # )
        # self.insert_cell(  # Left Bottom
        #     ASLauncher,
        #     pya.DTrans(0 + 650, 0 + 1600) * pya.Trans.R180,
        #     inst_name="Launcher8",
        # )

    def _produce_RTL(self):
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["Launcher1_base"]),
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_Resonator_port_a"].x,
                        float(self.chip_height / 2),
                    ),
                    n_bridges=10,
                ),
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_Resonator_port_a"].x
                        + 3 * self.readout_coupling_length,
                        float(self.chip_height / 2),
                    ),
                ),
                Node(self.refpoints["Launcher4_base"], n_bridges=10)
            ]
        )
    
    def _produce_readout_resonator(self, qport):
        h = 300
        r = 200
        Pts = [None] * 3
        Pts[0] = pya.DPoint(
            qport.x - (self.readout_coupling_length + r),
            float(self.chip_height / 2) + self.readout_sep + 2 * self.b + self.a,
        )
        Pts[1] = pya.DPoint(
            qport.x,
            float(self.chip_height / 2) + self.readout_sep + 2 * self.b + self.a,
        )
        Pts[2] = pya.DPoint(
            qport.x,
            float(self.chip_height / 2)
            + (h + r)
            + self.readout_sep
            + 2 * self.b
            + self.a,
        )
        self.insert_cell(
            WaveguideComposite,
            nodes=[Node(pt) for pt in Pts],
            r=r,
            inst_name="Q0_Resonator",
        )

        length = self.resonator_length - (
            self.readout_coupling_length + h + pi * r / 2 + 185
        )  # Substract the length of waveguide
        self.insert_cell(
            Meander,
            start_point=pya.DPoint(
                qport.x,
                float(self.chip_height / 2)
                + (h + r)
                + self.readout_sep
                + 2 * self.b
                + self.a,
            ),
            end_point=pya.DPoint(qport.x, qport.y),
            length=length,
            meanders=6,
            n_bridges=5,
        )

        # Add rounded CPW cap at the resonator end for smoother coupling
        self.insert_cell(
            CpwRoundCap,
            pya.DTrans(qport.x, qport.y),
            direction="up",
            a=self.a,
            b=self.b,
        )
