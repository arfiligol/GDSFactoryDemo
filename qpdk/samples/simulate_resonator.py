import gdsfactory as gf

from qpdk.cells.airbridge import cpw_with_airbridges
from qpdk.cells.launcher import launcher
from qpdk.cells.resonator import resonator_coupled
from qpdk.tech import LAYER, route_bundle_sbend_cpw


@gf.cell
def resonator_simulation(coupling_gap: float = 12.0) -> gf.Component:
    """Create a resonator simulation layout with launchers and CPW routes."""
    c = gf.Component()

    res_ref = c << resonator_coupled(
        open_start=True, coupling_straight_length=300, coupling_gap=coupling_gap
    )
    res_ref.movex(-res_ref.size_info.width / 4)

    launcher_left = c << launcher()
    launcher_right = c << launcher()
    launcher_right.mirror()

    width_offset = res_ref.size_info.width + 700
    launcher_left.move((-width_offset, 0))
    launcher_right.move((width_offset, 0))

    route_bundle_sbend_cpw(
        c,
        [launcher_left["o1"], launcher_right["o1"]],
        [res_ref["coupling_o1"], res_ref["coupling_o2"]],
        cross_section=cpw_with_airbridges(
            airbridge_spacing=250.0, airbridge_padding=20.0
        ),
    )

    c.kdb_cell.shapes(LAYER.SIM_AREA).insert(c.bbox().enlarged(0, 100))

    c.add_ports(launcher_left.ports, prefix="left_")
    c.add_ports(launcher_right.ports, prefix="right_")

    return c
