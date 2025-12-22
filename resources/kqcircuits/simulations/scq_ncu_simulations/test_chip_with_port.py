from math import pi

from kqcircuits.pya_resolver import pya
from kqcircuits.util.parameters import Param, pdt

from kqcircuits.elements.meander import Meander
from kqcircuits.elements.waveguide_composite import WaveguideComposite, Node
from kqcircuits.elements.finger_capacitor_taper import FingerCapacitorTaper
from kqcircuits.elements.ili_development.a_s_launcher import ASLauncher
from kqcircuits.scq_layout.qubits.floating_qubit import FloatingQubit

from kqcircuits.simulations.simulation import Simulation
from kqcircuits.simulations.port import InternalPort


class TestChipWithPortSimulation(Simulation):
    """只針對讀出 + Purcell Filter 那條路徑做模擬的 Chip 級 Simulation。
    幾何配置等價於你的 Chip.build()，但移除了 frame/標記，並加入清楚的 ports。
    """

    """
    This chip is learned from AS yc's demo.
    """
    # Chip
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
    # Feedline (Readout Line)
    pf_length = Param(  # Purcell Filter Length
        pdt.TypeDouble,
        "Length of the Purcell filter (µm)",
        8000,
        unit="µm",
    )
    pf_input_capacitor_fingers = Param(  # Purcell Filter Input Capacitor Fingers
        pdt.TypeInt, "Number of fingers in the input capacitor of the Purcell filter", 8
    )
    pf_output_capacitor_fingers = Param(  # Purcell Filter Output Capacitor Fingers
        pdt.TypeInt,
        "Number of fingers in the output capacitor of the Purcell filter",
        22,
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
        4922,
        unit="µm",
    )
    num_airbridge = Param(
        pdt.TypeInt,
        "The number of airbridges for waveguide",
        -1,
    )

    def build(self):
        self._produce_frame()
        self.insert_cell(
            FloatingQubit,
            pya.Trans(float(self.chip_width / 2), float(self.chip_height / 2) + 2500)
            * pya.DTrans.R90,
            "Q0",
        )
        # # self._produce_flux_line()
        # # self._produce_xy_line()
        self._produce_readout_resonator(
            self.refpoints["Q0_port_coupler"],
        )
        self._produce_RTL()  # Readout Transmission Line # CPW
        self._produce_ports()

    def _produce_frame(self):
        chip_width = float(self.chip_width)
        chip_height = float(self.chip_height)
        box = pya.DBox(0, 0, chip_width, chip_height)
        region = pya.Region(box.to_itype(self.layout.dbu))
        self.cell.shapes(self.get_layer("ground_grid_avoidance")).insert(region)

        # Launchers
        self.insert_cell(  # Left Top
            ASLauncher,
            pya.DTrans(0 + 650, chip_height - 1600) * pya.Trans.R180,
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
            pya.DTrans(chip_width - 650, chip_height - 1600),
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
        x_twist_1, x_twist_2 = (
            float(self.chip_width / 2) - 3500,
            float(self.chip_width / 2) + 3500,
        )
        h = (
            self.chip_height / 2
            + (
                self.pf_length
                - (x_twist_2 - x_twist_1 - 2 * self.r)
                - 2 * 2 * self.r * pi / 4
            )
            / 2  # The part needs to be added in the y direction
            + self.r
        )

        finger_width = 3.3
        finger_gap = 3.3
        finger_length = 100
        taper_length = 150
        # length_C = 2 * taper_length + finger_length + finger_gap

        # Two Capacitors
        self.insert_cell(
            FingerCapacitorTaper,
            pya.Trans(x_twist_1, h) * pya.Trans.R90,
            "C1",
            finger_number=self.pf_input_capacitor_fingers,
            finger_width=finger_width,
            finger_gap=finger_gap,
            finger_length=finger_length,
            taper_length=taper_length,
        )
        self.insert_cell(
            FingerCapacitorTaper,
            pya.Trans(x_twist_2, h) * pya.Trans.R90,
            "C2",
            finger_number=self.pf_output_capacitor_fingers,
            finger_width=finger_width,
            finger_gap=finger_gap,
            finger_length=finger_length,
            taper_length=taper_length,
        )

        # Transmission Lines
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["Launcher1_base"], n_bridges=self.num_airbridge),
                Node(
                    pya.DPoint(x_twist_1, self.refpoints["Launcher1_base"].y),
                    n_bridges=self.num_airbridge,
                ),
                # Node(pya.DPoint(x_twist_1, 0)),
                Node(self.refpoints["C1_port_b"], n_bridges=self.num_airbridge),
            ],
        )
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["C1_port_a"], n_bridges=self.num_airbridge),
                Node(pya.DPoint(x_twist_1, float(self.chip_height / 2)), n_bridges=self.num_airbridge),
                # Node for avoiding airbridge crossing readout resonator
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_Resonator_port_a"].x,
                        float(self.chip_height / 2),
                    ),
                    n_bridges=self.num_airbridge,
                ),
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_Resonator_port_a"].x
                        + 3 * self.readout_coupling_length,
                        float(self.chip_height / 2),
                    ),
                ),
                Node(pya.DPoint(x_twist_2, float(self.chip_height / 2)), n_bridges=self.num_airbridge),
                Node(self.refpoints["C2_port_a"], n_bridges=self.num_airbridge),
            ],
        )
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["C2_port_b"], n_bridges=self.num_airbridge),
                # Node(pya.DPoint(x_twist_2, 0)),
                Node(
                    pya.DPoint(x_twist_2, self.refpoints["Launcher4_base"].y),
                    n_bridges=self.num_airbridge,
                ),
                Node(self.refpoints["Launcher4_base"], n_bridges=self.num_airbridge),
            ],
        )

    def _produce_flux_line(self):
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["Launcher3_base"]),
                Node(
                    pya.DPoint(
                        self.refpoints["Launcher3_base"].x,
                        self.refpoints["Launcher3_base"].y - 250,
                    )
                ),
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_port_fluxline"].x,
                        self.refpoints["Launcher3_base"].y - 250,
                    )
                ),
                Node(self.refpoints["Q0_port_fluxline"]),
            ],
        )

    def _produce_xy_line(self):
        self.insert_cell(
            WaveguideComposite,
            nodes=[
                Node(self.refpoints["Launcher2_base"]),
                Node(
                    pya.DPoint(
                        self.refpoints["Launcher2_base"].x,
                        self.refpoints["Launcher2_base"].y - 250,
                    )
                ),
                Node(
                    pya.DPoint(
                        self.refpoints["Q0_port_xyline"].x,
                        self.refpoints["Launcher2_base"].y - 250,
                    )
                ),
                Node(self.refpoints["Q0_port_xyline"]),
            ],
        )

    def _produce_readout_resonator(self, qport):
        h = 120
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

    def _produce_ports(self):
        self.ports.append(
            InternalPort(
                1,
                self.refpoints["Launcher1_end"],
                self.refpoints["Launcher1_back_ground"],
                resistance=50,
                reactance=0,
                inductance=0,
                capacitance=0,
                junction=False,
                etch_width=None,
                floating=False,
            )
        )
        self.ports.append(
            InternalPort(
                2,
                self.refpoints["Launcher4_end"],
                self.refpoints["Launcher4_back_ground"],
                resistance=50,
                reactance=0,
                inductance=0,
                capacitance=0,
                junction=False,
                etch_width=None,
                floating=False,
            )
        )
