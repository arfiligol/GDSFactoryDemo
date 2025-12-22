"""Write GDS with sample errors."""

from __future__ import annotations

import gdsfactory as gf
import numpy as np
from gdsfactory.component import Component
from gdsfactory.typings import Layer

from qpdk import LAYER

layer = LAYER.M1_DRAW
layer2 = LAYER.M2_DRAW


@gf.cell
def width_min(width=0.01) -> Component:
    size = (width, width)
    return gf.components.rectangle(size=size, layer=layer)


@gf.cell
def area_min(width=0.01) -> Component:
    size = (width, width)
    return gf.components.rectangle(size=size, layer=layer)


@gf.cell
def gap_min(gap: float = 0.1) -> Component:
    c = gf.Component()
    r1 = c << gf.components.rectangle(size=(1, 1), layer=layer)
    r2 = c << gf.components.rectangle(size=(1, 1), layer=layer)
    r1.xmax = 0
    r2.xmin = gap
    return c


@gf.cell
def separation(
    gap: float = 0.1, layer1: Layer = layer, layer2: Layer = layer2
) -> Component:
    c = gf.Component()
    r1 = c << gf.components.rectangle(size=(1, 1), layer=layer1)
    r2 = c << gf.components.rectangle(size=(1, 1), layer=layer2)
    r1.xmax = 0
    r2.xmin = gap
    return c


@gf.cell
def enclosing(
    enclosing: float = 0.1, layer1: Layer = layer, layer2: Layer = layer2
) -> Component:
    """Layer1 must be enclosed by layer2 by value.

    checks if layer1 encloses (is bigger than) layer2 by value
    """
    w1 = 1
    w2 = w1 + enclosing
    c = gf.Component()
    _ = c << gf.components.rectangle(size=(w1, w1), layer=layer1, centered=True)
    r2 = c << gf.components.rectangle(size=(w2, w2), layer=layer2, centered=True)
    r2.movex(0.5)
    return c


@gf.cell
def sample_drc_errors() -> Component:
    components = [separation(), enclosing()]
    components += [width_min(width=0.01)] * 100

    for gap in np.linspace(0.010, 0.100, 5):
        components.append(gap_min(gap=gap))

    c = gf.Component()
    _ = c << gf.pack(components, spacing=1)[0]

    return c
