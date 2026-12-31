"""By night: the forge, with a dwarf at the anvil and a hungry chest on the night shift.

The ladder from the shaft above comes down in the middle, and the next one leaves through the floor on the left.
"""

import random

from generators import stone
from generators.art import gate, shaft
from generators.stone import Grid

HEIGHT, ROOF, FLOOR = 74, 10, 64
LEFT, RIGHT = gate.SHAFT  # the way down
OPENING = shaft.MIDDLE  # the way in
FURNACE, SMITH, ANVIL = 138, 184, 202  # their left sides
LABEL = ("A forge deep in the mountain, with a ladder coming in and another going down. A dwarf hammers at an anvil beside the furnace, "
         "under two banners. On the other side a small treasure chest with teeth sits on a belt and eats the crates")
# A mimic: never trust a chest in a cave.
MIMIC_OPEN = """
..llllllllll..
.lGwwwwwwwwGl.
wwGwwwwwwwwGww
wwGwwwwwwwwGww
ddGddddddddGdd
.WMWMWMMWMWMW.
.MMYEMMMMYEMM.
.MMYEMMMMYEMM.
.MWMMTTTTMMWM.
llGllTTTtllGll
wwGwwTTTtwwGww
wwGwwTTTtwwGww
wwGwwwTTwwwGww
ddGddddddddGdd
""".split()
MIMIC_SHUT = """
..llllllllll..
.lGwwwwwwwwGl.
wwGwwwwwwwwGww
wwGwwwwwwwwGww
ddGddddddddGdd
WlGWlWllWlWGlW
wwGwwGGGGwwGww
wwGwwGEEGwwGww
wwGwwwGGwwwGww
ddGddddddddGdd
""".split()
MIMIC_COLOURS = dict(l=stone.WOOD_LIGHT, w=stone.WOOD, d=stone.WOOD_DARK, G=stone.GOLD, M="#5A1512", W="#FFFFFF", Y=stone.GOLD_LIGHT,
                     E=stone.NIGHT, T="#E0566B", t="#A83248")


def cave() -> Grid:
    """The rock, the hall with its timber, and both ladders."""
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, HEIGHT, random.Random("forge"))
    for x in range(4, 236):
        roof = ROOF - (x // 7 % 3 == 0)
        g.rect(x, roof, 1, FLOOR - roof, stone.HOLE).put(x, roof - 1, stone.EDGE)
    g.rect(4, FLOOR, 232, 1, stone.STONE_LIGHT)
    left, right = OPENING
    g.rect(left, 0, right - left, ROOF, stone.HOLE).rect(left - 1, 0, 1, ROOF, stone.EDGE).rect(right, 0, 1, ROOF, stone.EDGE)
    g.rect(LEFT, FLOOR, RIGHT - LEFT, HEIGHT - FLOOR, stone.HOLE)
    g.rect(LEFT - 1, FLOOR + 1, 1, HEIGHT - FLOOR - 1, stone.EDGE).rect(RIGHT, FLOOR + 1, 1, HEIGHT - FLOOR - 1, stone.EDGE)
    for x, start, end in ((101, 4, 105), (134, 134, 236)):
        g.rect(x, ROOF, 3, FLOOR - ROOF, stone.WOOD).rect(x + 2, ROOF, 1, FLOOR - ROOF, stone.WOOD_DARK)
        g.rect(start, ROOF, end - start, 2, stone.WOOD_LIGHT)
    g.rect(108, 0, 1, FLOOR, stone.WOOD).rect(114, 0, 1, FLOOR, stone.WOOD)
    for y in range(2, FLOOR, 4):
        g.rect(109, y, 5, 1, stone.WOOD_LIGHT)
    gate.ladder(g, FLOOR - 6, HEIGHT, FLOOR - 4)
    for x, y, ore in ((14, 3, gate.GEM), (72, 2, gate.GOLD), (190, 3, gate.COAL), (12, 68, gate.COAL), (70, 68, gate.GOLD),
                      (124, 68, gate.GEM), (176, 68, gate.COAL), (222, 68, gate.GOLD)):
        g.nugget(x, y, 4, 3, ore)
    return g


def furnace(g: Grid) -> str:
    """The furnace with its chimney. Gives the fire."""
    x = FURNACE
    g.rect(x + 12, ROOF - 2, 18, 12, stone.STONE_DARK).rect(x, 18, 42, 46, stone.STONE).rect(x, 18, 42, 2, stone.STONE_LIGHT)
    for y in range(26, FLOOR, 7):
        g.rect(x, y, 42, 1, stone.STONE_DARK)
    g.rect(x + 7, 34, 28, 30, stone.HOLE).rect(x + 10, 32, 22, 2, stone.HOLE)
    flames = ""
    for css_class, heights in (("first", (9, 15, 21, 25, 19, 23, 14, 8)), ("second", (12, 19, 16, 21, 25, 17, 18, 11))):
        f = Grid()
        for i, h in enumerate(heights):
            left = x + 9 + 3 * i
            f.rect(left, 64 - h, 3, h, stone.EMBER).rect(left, 64 - h * 2 // 3, 3, h * 2 // 3, stone.GLOW)
            f.rect(left, 64 - h // 3, 3, h // 3, stone.GOLD_LIGHT)
        flames += f.svg(css_class)
    return flames + stone.glow(x + 21, 52, (44, .06), (32, .08), (20, .10), colour=stone.LAVA)


def anvil(g: Grid) -> str:
    """Two banners, and the smith at his anvil with a glowing bar on it. Gives the parts that move."""
    for x, colour, light in ((185, "#2F6690", "#7FB2D6"), (211, stone.GOLD, stone.GOLD_LIGHT)):
        g.rect(x, 13, 21, 13, stone.STEEL).rect(x + 1, 14, 19, 12, colour)
        for i in range(1, 7):
            g.rect(x + i, 25 + i, 21 - 2 * i, 1, stone.STEEL).rect(x + 1 + i, 25 + i, 19 - 2 * i, 1, colour)
        g.rect(x + 1, 14, 19, 1, light).rect(x + 4, 12, 1, 1, stone.STEEL_DARK).rect(x + 16, 12, 1, 1, stone.STEEL_DARK)
    x = ANVIL
    g.rect(x + 4, 56, 16, 8, stone.WOOD).rect(x + 4, 58, 16, 1, stone.WOOD_DARK).rect(x + 7, 52, 10, 4, stone.STEEL_DARK)
    g.rect(x, 48, 24, 4, stone.STEEL).rect(x, 48, 24, 1, stone.STEEL_LIGHT).rect(x + 6, 46, 14, 2, stone.LAVA).rect(x + 10, 46, 6, 1, stone.GOLD_LIGHT)
    x, skin = SMITH, stone.DWARF_COLOURS["S"]
    smith = Grid().dwarf(x, 45, H=stone.WOOD, I=stone.WOOD_LIGHT, h=stone.WOOD_DARK, T="#8A3B12", t="#5E260A")
    del smith.pixels[(x + 14, 58)]  # the hand that hangs down in the usual pose
    up = Grid().rect(x + 14, 53, 3, 3, skin).rect(x + 16, 38, 2, 15, stone.WOOD_LIGHT)
    up.rect(x + 13, 34, 9, 5, stone.STEEL).rect(x + 13, 34, 9, 1, stone.STEEL_LIGHT)
    # The blow: his arm comes up, the handle goes into the middle of the head and the face of the hammer is on the bar.
    down = Grid().rect(x + 14, 48, 2, 6, "#8A3B12")
    for i in range(12):
        down.rect(x + 16 + i, 46 - i // 2, 1, 2, stone.WOOD_LIGHT)
    down.rect(x + 14, 45, 3, 3, skin).rect(x + 33, 41, 1, 2, stone.WOOD_LIGHT)
    down.rect(x + 28, 37, 5, 9, stone.STEEL).rect(x + 28, 37, 1, 9, stone.STEEL_LIGHT).rect(x + 28, 45, 5, 1, stone.STEEL_DARK)
    for dx, y in ((25, 45), (22, 46), (35, 44), (37, 41), (40, 43), (36, 37), (42, 39)):
        down.put(x + dx, y, stone.GOLD_LIGHT)
    return smith.svg("bob") + up.svg("first") + down.svg("second")


def night_shift(g: Grid) -> str:
    """Crates that ride along a belt into a hungry chest, and supplies in the corner. Gives the parts that move."""
    g.rect(35, 17, 64, 12, stone.WOOD_DARK).rect(36, 18, 62, 10, stone.WOOD).text(67, 20, "Night shift", stone.TEXT, 1, "middle")
    g.rect(41, 12, 1, 5, stone.STEEL_DARK).rect(92, 12, 1, 5, stone.STEEL_DARK)
    # A barrel of water to cool the iron, and coal for the fire.
    g.rect(7, 54, 9, 10, stone.WOOD).rect(7, 54, 9, 1, stone.RUNE).rect(7, 56, 9, 1, stone.STEEL_DARK).rect(7, 61, 9, 1, stone.STEEL_DARK)
    for x, y in ((18, 61), (22, 61), (20, 58)):
        g.nugget(x, y, 4, 3, gate.COAL)
    g.rect(52, 57, 40, 3, stone.STEEL_DARK).rect(52, 57, 40, 1, stone.STEEL)
    for x in (58, 72, 84):
        g.rect(x, 60, 3, 4, stone.STONE_LIGHT)
    marks, crates = Grid(), Grid()
    for x in range(44, 92, 8):
        marks.rect(x, 58, 3, 1, stone.STEEL_LIGHT)
    for x in (43, 67):
        crates.rect(x, 48, 9, 9, stone.WOOD_LIGHT).rect(x, 52, 9, 1, stone.WOOD_DARK).rect(x + 4, 48, 1, 9, stone.WOOD_DARK)
    hatches = Grid()
    for x, w in ((46, 7), (89, 12)):
        hatches.rect(x, 42, w, 22, stone.STONE).rect(x, 42, w, 1, stone.STONE_LIGHT).rect(x, 42, 1, 22, stone.STONE_LIGHT)
    mimic = "".join(Grid().sprite(75, 57 - len(rows), rows, MIMIC_COLOURS).svg(css_class)
                    for rows, css_class in ((MIMIC_OPEN, "open"), (MIMIC_SHUT, "shut")))
    # Belt marks run on to the hatch, but no crate gets past the chest.
    clip = ('<clipPath id="belt"><path d="M52 40H90V60H52z"/></clipPath><clipPath id="food"><path d="M52 40H82V60H52z"/></clipPath>')
    return clip + f'<g clip-path="url(#belt)">{marks.svg("belt")}</g><g clip-path="url(#food)">{crates.svg("crates")}</g>' + mimic + hatches.svg()


def draw() -> str:
    g = cave()
    fire = furnace(g)
    smith, belt = anvil(g), night_shift(g)
    css = (".belt{animation:belt 2.4s steps(8) infinite}@keyframes belt{to{transform:translate(8px)}}"
           ".crates{animation:crates 7.2s steps(24) infinite}@keyframes crates{to{transform:translate(24px)}}"
           # He bites when a crate has arrived, and chews once more.
           ".open{animation:open 7.2s steps(1) infinite}@keyframes open{0%,46%,58%{opacity:1}36%,50%{opacity:0}}"
           ".shut{opacity:0;animation:shut 7.2s steps(1) infinite}@keyframes shut{0%,46%,58%{opacity:0}36%,50%{opacity:1}}")
    return stone.picture(stone.WIDTH, HEIGHT, g.svg() + fire + stone.lantern(20, ROOF + 2) + belt + smith, LABEL, css)
