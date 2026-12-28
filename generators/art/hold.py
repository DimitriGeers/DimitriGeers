"""By day: three halls in the hold, one for each of Dimitri's roles, with Dimitri at work in the first.

The ladder from the shaft above comes down in the middle, and the next one leaves through the floor on the left, where
the shaft below the hold goes on.
"""

import random

from generators import stone
from generators.art import gate, shaft
from generators.stone import Grid

HEIGHT, ROOF, FLOOR = 72, 24, 64
LEFT, RIGHT = gate.SHAFT  # the way down
OPENING = shaft.MIDDLE  # the way in
CART = 48  # where the cart waits
PLAN = 137
# The map on the plan: rock, tunnels, and a cross where they lead.
TUNNELS = "##.###### #...#...# #.#.#.#.# #.#...#.# #.###.#.# #...#.#.. ###.#.### #...#...# #.#####.# #...x##.# #########".split()
LABEL = ("Three dwarven halls in a timbered gallery, with a ladder coming in and another going down. Delivery: a dwarf sends off "
         "a loaded cart. Analysis: a plan turns a maze of tunnels into three tidy steps. Product: a rack with four numbered shelves, "
         "with gems on the first, then gold, iron and coal")


def gallery() -> Grid:
    """The rock, the halls with their timber and signs, and both ladders."""
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, HEIGHT, random.Random("hold"))
    for x in range(4, 236):
        roof = ROOF - (x // 7 % 3 == 0)
        g.rect(x, roof, 1, FLOOR - roof, stone.HOLE).put(x, roof - 1, stone.EDGE)
    g.rect(4, FLOOR, 232, 1, stone.STONE_LIGHT)
    left, right = OPENING
    g.rect(left, 0, right - left, ROOF, stone.HOLE).rect(left - 1, 0, 1, ROOF, stone.EDGE).rect(right, 0, 1, ROOF, stone.EDGE)
    g.rect(LEFT, FLOOR, RIGHT - LEFT, HEIGHT - FLOOR, stone.HOLE)
    g.rect(LEFT - 1, FLOOR + 1, 1, HEIGHT - FLOOR - 1, stone.EDGE).rect(RIGHT, FLOOR + 1, 1, HEIGHT - FLOOR - 1, stone.EDGE)
    for x, start, end in ((101, 4, 105), (134, 134, 236), (175, 134, 236)):
        g.rect(x, ROOF, 3, FLOOR - ROOF, stone.WOOD).rect(x + 2, ROOF, 1, FLOOR - ROOF, stone.WOOD_DARK)
        g.rect(start, ROOF, end - start, 2, stone.WOOD_LIGHT)
    for x, w, words in ((27, 54, "Delivery"), (137, 51, "Analysis"), (191, 47, "Product")):
        stone.sign(g, x, 5, w, words, ROOF)
    g.rect(108, 0, 1, FLOOR, stone.WOOD).rect(114, 0, 1, FLOOR, stone.WOOD)
    for y in range(2, FLOOR, 4):
        g.rect(109, y, 5, 1, stone.WOOD_LIGHT)
    gate.ladder(g, FLOOR - 6, HEIGHT, FLOOR - 4)
    for x, y, ore in ((8, 6, gate.GEM), (13, 14, gate.GOLD), (91, 7, gate.GOLD), (87, 15, gate.COAL), (12, 67, gate.GOLD),
                      (78, 67, gate.GEM), (128, 67, gate.COAL), (168, 67, gate.GOLD), (220, 67, gate.GEM)):
        g.nugget(x, y, 4, 3, ore)
    return g


def delivery(g: Grid) -> str:
    """A cart that leaves on time. Gives the parts that move."""
    for x in range(CART, 100, 6):
        g.rect(x, FLOOR - 1, 3, 1, stone.WOOD)
    g.rect(CART - 2, FLOOR - 2, 55, 1, stone.STEEL_DARK)
    cart = Grid()
    for x in (CART + 2, CART + 11):
        y = FLOOR - 18
        cart.rect(x, y, 7, 7, stone.WOOD_LIGHT).rect(x, y + 3, 7, 1, stone.WOOD_DARK).rect(x + 3, y, 1, 7, stone.WOOD_DARK)
    for (x, y), colour in gate.draw_cart().pixels.items():
        if y >= 5:  # the same cart as in the mine, with crates in place of the ore
            cart.put(CART + x, FLOOR - 16 + y, colour)
    flags = ""
    for css_class, dy, w in (("first", 0, 7), ("second", 1, 6)):
        flag = Grid().rect(24, 40, 1, 19, stone.WOOD_LIGHT).rect(25, 40 + dy, w, 5, stone.EMBER)
        flags += flag.rect(23, 58, 3, 2, stone.DWARF_COLOURS["S"]).svg(css_class)
    return cart.svg("leave") + Grid().dwarf(8, FLOOR - 19).svg() + flags


def analysis(g: Grid) -> None:
    """From a maze of tunnels on the left of the plan to three tidy steps on the right, with more plans rolled up below."""
    g.rect(PLAN, 28, 38, 28, stone.WOOD).rect(PLAN + 1, 29, 36, 26, "#E9D3A8")
    for j, row in enumerate(TUNNELS):
        for i, tile in enumerate(row):
            g.rect(PLAN + 2 + 2 * i, 31 + 2 * j, 2, 2, {"#": "#6B4226", ".": "#FFF3D0", "x": stone.EMBER}[tile])
    for i in range(4):  # a solid triangle: with a stem it looks like a cross at this size
        g.rect(PLAN + 22 + i, 38 + i, 1, 7 - 2 * i, "#5A3A22")
    for y in (33, 40, 47):
        g.rect(PLAN + 27, y, 9, 5, "#2F6690").rect(PLAN + 28, y + 1, 7, 1, "#7FB2D6")
        if y < 47:
            g.rect(PLAN + 31, y + 5, 1, 2, "#5A3A22")
    for x, y in ((142, FLOOR - 3), (155, FLOOR - 3), (148, FLOOR - 6)):
        g.rect(x, y, 12, 3, "#E9D3A8").rect(x, y + 2, 12, 1, stone.WOOD_LIGHT).rect(x + 5, y, 2, 3, stone.EMBER)


def product(g: Grid) -> str:
    """The backlog: a rack with the most valuable finds on top, and a crate that still has to be sorted. Gives the parts that shine."""
    for x, y, ore in ((182, 53, gate.GEM), (187, 53, gate.COAL), (180, 55, gate.GOLD), (184, 55, gate.IRON), (188, 55, gate.GOLD)):
        g.nugget(x, y, 4, 3, ore)
    g.rect(179, 57, 14, 7, stone.WOOD_LIGHT).rect(179, 60, 14, 1, stone.WOOD_DARK).rect(179, 57, 1, 7, stone.WOOD).rect(192, 57, 1, 7, stone.WOOD_DARK)
    g.rect(196, 27, 38, FLOOR - 27, stone.WALL)
    for i, ore in enumerate((gate.GEM, gate.GOLD, gate.IRON, gate.COAL)):
        y = 28 + 9 * i
        g.rect(196, y + 7, 38, 1, stone.WOOD_LIGHT).rect(196, y + 8, 38, 1, stone.WOOD_DARK)
        g.text(202, y, str(i + 1), stone.HOT if i == 0 else stone.TEXT, 1, "middle")
        for x, dy in ((209, 4), (215, 4), (221, 4), (212, 1), (218, 1)):
            g.nugget(x, y + dy, 6, 3, ore)
    g.rect(195, 27, 2, FLOOR - 27, stone.WOOD).rect(233, 27, 2, FLOOR - 27, stone.WOOD)
    return stone.twinkle(214, 30, 1.0) + stone.twinkle(225, 33, 2.4)


def draw() -> str:
    g = gallery()
    analysis(g)
    scenes = delivery(g) + product(g)
    lanterns = "".join(stone.lantern(x, ROOF + 2, chain=2) for x in (42, 94, 187))
    return stone.picture(
        stone.WIDTH, HEIGHT, g.svg() + lanterns + scenes,
        LABEL, ".leave{animation:leave 7s steps(28) infinite}@keyframes leave{0%,35%{transform:none;opacity:1}85%{transform:translate(32px);opacity:1}"
               "86%,96%{transform:translate(32px);opacity:0}100%{transform:none;opacity:1}}")
