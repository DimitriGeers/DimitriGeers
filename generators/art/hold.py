"""By day: three halls in the hold, one for each of Dimitri's roles, and the same dwarf in all of them."""

import random

from generators import stone
from generators.stone import Grid

HEIGHT = 62
LABEL = ("Three dwarven halls. Delivery: a dwarf sends off a loaded cart. Analysis: the dwarf studies a plan on the wall. "
         "Product: the dwarf stands beside a stack of numbered stones, with number one on top")


def draw() -> str:
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, random.Random("hold"))
    for x, title in ((6, "Delivery"), (84, "Analysis"), (162, "Product")):
        g.rect(x, 16, 72, 40, stone.WALL).rect(x + 3, 14, 66, 2, stone.WALL).rect(x, 56, 72, 2, stone.STONE_LIGHT)
        for i in range(x + 4, x + 70, 12):
            g.rect(i, 22 + i % 5 * 5, 6, 3, stone.HOLE)
        g.rect(x + 8, 3, 56, 11, stone.STONE).rect(x + 8, 3, 56, 1, stone.STONE_LIGHT).text(x + 36, 5, title, stone.TEXT, 1, "middle")
    # Delivery: rails, a cart that leaves on time, a signal flag.
    g.rect(6, 54, 72, 1, stone.STEEL)
    for x in range(8, 78, 7):
        g.rect(x, 55, 4, 1, stone.WOOD_DARK)
    cart = Grid().rect(36, 43, 18, 6, stone.STEEL_DARK).rect(35, 42, 20, 1, stone.STEEL)
    cart.rect(39, 49, 5, 5, stone.ROCK_DARK).rect(47, 49, 5, 5, stone.ROCK_DARK).rect(40, 50, 3, 3, stone.STEEL).rect(48, 50, 3, 3, stone.STEEL)
    for x in (37, 45):
        cart.rect(x, 35, 7, 7, stone.WOOD_LIGHT).rect(x, 38, 7, 1, stone.WOOD_DARK).rect(x + 3, 35, 1, 7, stone.WOOD_DARK)
    delivery = Grid().dwarf(11, 35)
    flags = (Grid().rect(27, 30, 1, 19, stone.WOOD_LIGHT).rect(28, 30, 7, 5, stone.EMBER).rect(26, 48, 3, 2, stone.DWARF_COLOURS["S"]).svg("first")
             + Grid().rect(27, 30, 1, 19, stone.WOOD_LIGHT).rect(28, 31, 6, 5, stone.EMBER).rect(26, 48, 3, 2, stone.DWARF_COLOURS["S"]).svg("second"))
    # Analysis: from a tangle on the left of the plan to three tidy steps on the right.
    g.rect(108, 21, 44, 25, stone.WOOD).rect(110, 23, 40, 21, "#E9D3A8")
    for x, y, w, h in ((113, 26, 9, 1), (113, 26, 1, 8), (117, 24, 1, 12), (113, 33, 7, 1), (120, 28, 1, 9), (115, 36, 6, 1), (115, 30, 8, 1)):
        g.rect(x, y, w, h, "#9B4A1B")
    g.rect(125, 32, 5, 1, "#5A3A22").rect(128, 31, 1, 3, "#5A3A22")
    for y in (25, 31, 37):
        g.rect(134, y, 12, 4, "#2F6690").rect(135, y + 1, 10, 1, "#7FB2D6")
        if y < 37:
            g.rect(139, y + 4, 2, 2, "#5A3A22")
    analyst = Grid().dwarf(89, 37)
    pointers = _pointer(110, 40, "first") + _pointer(112, 36, "second")
    # Product: the backlog, most important stone on top.
    for i, (inset, colour) in enumerate(((9, stone.EMBER), (6, stone.STONE_LIGHT), (3, stone.STONE), (0, stone.STONE))):
        y = 20 + 9 * i
        g.rect(189 + inset, y, 40 - 2 * inset, 8, colour).rect(189 + inset, y + 7, 40 - 2 * inset, 1, stone.STONE_DARK)
        g.text(209, y, str(i + 1), "#FFFFFF" if i == 0 else stone.TEXT, 1, "middle")
    owner = Grid().dwarf(168, 37)
    return stone.picture(
        240, HEIGHT, g.svg() + stone.lantern(68, 16) + stone.lantern(95, 16) + stone.lantern(176, 16) + cart.svg("leave")
        + delivery.svg() + flags + analyst.svg("bob") + pointers + owner.svg("bob") + stone.twinkle(225, 22, 1.0) + stone.twinkle(200, 21, 2.4),
        LABEL, ".leave{animation:leave 7s steps(28) infinite}@keyframes leave{0%,35%{transform:none;opacity:1}85%{transform:translate(23px);opacity:1}"
               "86%,96%{transform:translate(23px);opacity:0}100%{transform:none;opacity:1}}")


def _pointer(x: int, y: int, css_class: str) -> str:
    """A stick from the dwarf's hand at 104, 51 to a point on the plan."""
    g, steps = Grid(), 51 - y
    for i in range(steps + 1):
        g.put(104 + round((x - 104) * i / steps), 51 - i, stone.WOOD_LIGHT)
    return g.svg(css_class)
