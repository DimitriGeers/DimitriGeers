"""The way out: a dwarf waves from the lift."""

import random

from generators import stone
from generators.stone import Grid

HEIGHT = 58
LABEL = "A dwarf waves goodbye from a lift that hangs in a lantern-lit shaft"


def draw() -> str:
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, random.Random("lift"))
    g.rect(90, 0, 60, 54, stone.HOLE).rect(89, 0, 1, 54, stone.EDGE).rect(150, 0, 1, 54, stone.EDGE).rect(20, 24, 200, 30, stone.HOLE)
    g.rect(20, 23, 69, 1, stone.EDGE).rect(151, 23, 69, 1, stone.EDGE).rect(0, 54, 240, 1, stone.STONE_LIGHT)
    for x in (28, 70, 166, 208):
        g.rect(x, 24, 3, 30, stone.WOOD).rect(x + 2, 24, 1, 30, stone.WOOD_DARK)
    g.rect(24, 24, 64, 2, stone.WOOD).rect(152, 24, 64, 2, stone.WOOD)
    for x, y, w in ((40, 50, 6), (45, 47, 5), (49, 50, 6), (184, 50, 6), (189, 48, 5)):
        g.nugget(x, y, w, 54 - y)
    lift = Grid().rect(119, -20, 2, 29, stone.STEEL_DARK).rect(103, 9, 34, 2, stone.STEEL).rect(103, 42, 34, 3, stone.WOOD_LIGHT)
    lift.rect(103, 11, 1, 31, stone.STEEL_DARK).rect(136, 11, 1, 31, stone.STEEL_DARK).rect(103, 44, 34, 1, stone.WOOD_DARK)
    lift.dwarf(111, 23)
    skin, sleeve = stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    lift.rect(125, 35, 2, 3, stone.HOLE)
    one = Grid().rect(126, 29, 2, 6, sleeve).rect(126, 26, 3, 3, skin)
    two = Grid().rect(126, 31, 2, 4, sleeve).rect(128, 29, 2, 3, sleeve).rect(130, 26, 3, 3, skin)
    css = ".ride{animation:ride 8s steps(8) infinite alternate}@keyframes ride{to{transform:translate(0,8px)}}"
    ride = lift.svg() + one.svg("first") + two.svg("second")
    return stone.picture(240, HEIGHT, g.svg() + stone.lantern(56, 26) + stone.lantern(184, 26) + stone.group(ride, "ride")
                         + stone.twinkle(47, 48, .5) + stone.twinkle(191, 49, 1.9), LABEL, css)
