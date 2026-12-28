"""The way out: a dwarf waves from the lift, between the game room and the raven post."""

from __future__ import annotations

import random

from generators import stone
from generators.stone import Grid

HEIGHT = 58
SHAFT = (90, 150)  # the columns of the lift shaft; the strip at -600 m uses the same ones
CAGE = (103, 137)  # and those of the cage in it
ARRIVES = 10.2  # seconds: when the cage starts to leave the strip at -600 m, it comes in here. Both repeat every 16 seconds
LABEL = ("A dwarf waves goodbye from a lift in a lantern-lit shaft. On the left is a game room, where a small dwarf plays "
         "at an arcade cabinet beside a table with two mugs. On the right is the raven post, with a raven on a full letter box")
RAVEN = "..kkk... .kkwkyy. .kkkk... kkkkkk.. kKKkkk.. KKkkk... k..y.y..".split()
RAVEN_COLOURS = dict(k="#4A5078", K="#2F3454", w="#FFFFFF", y=stone.GOLD)
INVADER = "..#..#.. .######. ##.##.## ######## .#.##.#.".split()
PAPER = "#E9D3A8"


def draw_cage(top: int, floor: int, cable: int) -> Grid:
    """The empty cage on its cable. Whoever is in it stands on the floor."""
    left, right = CAGE
    g = Grid().rect(119, top - cable, 2, cable, stone.STEEL_DARK).rect(left, top, right - left, 2, stone.STEEL)
    g.rect(left, floor, right - left, 3, stone.WOOD_LIGHT).rect(left, floor + 2, right - left, 1, stone.WOOD_DARK)
    for x in (left, right - 1):
        g.rect(x, top + 2, 1, floor - top - 2, stone.STEEL_DARK)
    return g


def game_room(g: Grid) -> str:
    """An arcade cabinet with a player, and a table for two. Gives the parts that move."""
    g.rect(32, 30, 14, 24, stone.DWARF_COLOURS["T"]).rect(32, 30, 14, 1, "#7FB2D6").rect(32, 31, 1, 23, stone.DWARF_COLOURS["t"])
    g.rect(33, 31, 12, 2, stone.EMBER).rect(34, 34, 10, 9, stone.NIGHT)
    g.rect(32, 44, 16, 2, stone.STEEL_DARK).rect(44, 41, 1, 3, stone.STEEL_LIGHT).put(44, 40, stone.LAVA).rect(36, 48, 6, 4, stone.DWARF_COLOURS["t"])
    # The table, with a mug for Dimitri and one for a visitor.
    g.rect(58, 47, 11, 1, stone.WOOD_LIGHT).rect(59, 48, 1, 6, stone.WOOD).rect(67, 48, 1, 6, stone.WOOD)
    for x in (59, 64):
        g.rect(x, 43, 3, 4, stone.GOLD).rect(x, 42, 3, 1, "#FFFFFF").rect(x + 3, 44, 1, 2, stone.GOLD_DARK)
    screens = ""
    for css_class, dx, shot in (("first", 0, 40), ("second", 1, 39)):
        screen = Grid().sprite(34 + dx, 34, INVADER, {"#": stone.TEAL}).put(39, shot, stone.GOLD_LIGHT).rect(38 - dx, 42, 3, 1, stone.LAVA)
        screens += screen.svg(css_class)
    player = Grid().sprite(48, 44, stone.SMALL_DWARF, {**stone.DWARF_COLOURS, **dict.fromkeys("SWEN", stone.EMBER)})
    return stone.glow(39, 39, (12, .08), (8, .10), colour=stone.TEAL) + screens + player.svg("bob")


def raven_post(g: Grid) -> str:
    """A letter box with a raven on it, and parcels that wait for the lift. Gives the parts that move."""
    g.rect(171, 40, 12, 14, stone.EMBER).rect(171, 40, 12, 1, stone.HOT).rect(182, 41, 1, 13, "#B54404").rect(173, 43, 8, 1, stone.HOLE)
    for x, y, w, h in ((196, 45, 10, 9), (198, 39, 7, 6)):
        g.rect(x, y, w, h, stone.WOOD_LIGHT).rect(x, y + h - 1, w, 1, stone.WOOD_DARK).rect(x + w // 2, y, 1, h, stone.LAVA)
    for x, y in ((173, 46), (186, 49)):  # one letter on the front, and one that did not fit
        g.rect(x, y, 8, 5, PAPER)
        for i, dy in enumerate((0, 1, 2, 3, 3, 2, 1, 0)):
            g.put(x + i, y + dy, stone.WOOD_LIGHT)
    return Grid().sprite(173, 33, RAVEN, RAVEN_COLOURS).svg("bob")


def draw() -> str:
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, random.Random("lift"))
    g.rect(90, 0, 60, 54, stone.HOLE).rect(89, 0, 1, 54, stone.EDGE).rect(150, 0, 1, 54, stone.EDGE).rect(20, 24, 200, 30, stone.HOLE)
    g.rect(20, 23, 69, 1, stone.EDGE).rect(151, 23, 69, 1, stone.EDGE).rect(0, 54, 240, 1, stone.STONE_LIGHT)
    for x in (28, 70, 166, 208):
        g.rect(x, 24, 3, 30, stone.WOOD).rect(x + 2, 24, 1, 30, stone.WOOD_DARK)
    g.rect(24, 24, 64, 2, stone.WOOD).rect(152, 24, 64, 2, stone.WOOD)
    for x, y, w in ((74, 50, 6), (79, 47, 5), (83, 50, 6), (152, 50, 6), (157, 48, 5)):
        g.nugget(x, y, w, 54 - y)
    for x, w, words in ((22, 60, "Game room"), (158, 64, "Raven post")):
        stone.sign(g, x, 5, w, words, 24)
    for x, y, ore in ((6, 9, stone.TEAL), (10, 34, stone.GOLD), (5, 44, stone.TEAL), (230, 12, stone.GOLD), (226, 38, stone.TEAL)):
        light, dark = (stone.TEAL_LIGHT, stone.TEAL_DARK) if ore == stone.TEAL else (stone.GOLD_LIGHT, stone.GOLD_DARK)
        g.nugget(x, y, 4, 3, (light, ore, dark))
    rooms = game_room(g) + raven_post(g)
    lift = draw_cage(9, 42, 29)
    lift.dwarf(111, 23)
    skin, sleeve = stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    lift.rect(125, 35, 2, 3, stone.HOLE)
    one = Grid().rect(126, 29, 2, 6, sleeve).rect(126, 26, 3, 3, skin)
    two = Grid().rect(126, 31, 2, 4, sleeve).rect(128, 29, 2, 3, sleeve).rect(130, 26, 3, 3, skin)
    # The shaft is empty until he arrives. He stays to wave, and the lift is gone again before it comes up at -600 m.
    # Without animation he is there at once.
    above = 48  # high enough to be out of sight
    css = (f".ride{{animation:ride 16s {ARRIVES}s infinite backwards}}@keyframes ride{{"
           f"0%{{transform:translate(0,-{above}px);animation-timing-function:steps({above + 8})}}"
           f"16%{{transform:translate(0,8px);animation-timing-function:steps(8)}}"
           f"36%,48%{{transform:none;animation-timing-function:steps({above})}}60%,100%{{transform:translate(0,-{above}px)}}}}")
    ride = lift.svg() + one.svg("first") + two.svg("second")
    return stone.picture(240, HEIGHT, g.svg() + rooms + stone.lantern(56, 26) + stone.lantern(190, 26) + stone.group(ride, "ride")
                         + stone.twinkle(81, 48, .5) + stone.twinkle(159, 49, 1.9), LABEL, css)
