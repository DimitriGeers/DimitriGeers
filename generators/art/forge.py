"""By night: the forge, with a dwarf at the anvil and a small machine doing the carrying."""

import random

from generators import stone
from generators.stone import Grid

HEIGHT = 74
LABEL = ("A forge deep in the mountain. A dwarf hammers at an anvil beside the furnace, under two shields marked PY and JS. "
         "A small clockwork machine carries crates along a belt by itself")
MACHINE = """
....GG....
....SS....
.SSSSSSSS.
.SWCSSWCS.
.SSSSSSSS.
..SDDDDS..
.SSSSSSSS.
SSSGSSGSSS
S.SSSSSS.S
..SSSSSS..
..DD..DD..
..DD..DD..
""".split()


def draw() -> str:
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, random.Random("forge"))
    g.rect(6, 8, 228, 56, stone.WALL).rect(12, 6, 216, 2, stone.WALL).rect(0, 64, 240, 2, stone.STONE_LIGHT)
    for i in range(10, 230, 17):
        g.rect(i, 14 + i % 7 * 6, 8, 3, stone.HOLE)
    # Furnace with its chimney.
    g.rect(26, 6, 18, 14, stone.STONE_DARK).rect(14, 18, 42, 46, stone.STONE).rect(14, 18, 42, 2, stone.STONE_LIGHT)
    for y in range(26, 64, 7):
        g.rect(14, y, 42, 1, stone.STONE_DARK)
    g.rect(21, 34, 28, 30, stone.HOLE).rect(24, 32, 22, 2, stone.HOLE)
    flames = ""
    for css_class, heights in (("first", (9, 15, 21, 25, 19, 23, 14, 8)), ("second", (12, 19, 16, 21, 25, 17, 18, 11))):
        f = Grid()
        for i, h in enumerate(heights):
            f.rect(23 + 3 * i, 64 - h, 3, h, stone.EMBER).rect(23 + 3 * i, 64 - h * 2 // 3, 3, h * 2 // 3, stone.GLOW)
            f.rect(23 + 3 * i, 64 - h // 3, 3, h // 3, stone.GOLD_LIGHT)
        flames += f.svg(css_class)
    # Two shields: the languages he likes best.
    for x, letters, colour, ink in ((99, "PY", "#2F6690", stone.GOLD_LIGHT), (128, "JS", stone.GOLD, "#1B1B2F")):
        g.rect(x, 12, 21, 13, stone.STEEL).rect(x + 1, 13, 19, 12, colour)
        for i in range(1, 7):
            g.rect(x + i, 24 + i, 21 - 2 * i, 1, stone.STEEL).rect(x + 1 + i, 24 + i, 19 - 2 * i, 1, colour)
        g.text(x + 11, 15, letters, ink, 1, "middle")
    # Anvil on a block, a glowing bar on top.
    g.rect(96, 56, 16, 8, stone.WOOD).rect(96, 58, 16, 1, stone.WOOD_DARK).rect(99, 52, 10, 4, stone.STEEL_DARK)
    g.rect(92, 48, 24, 4, stone.STEEL).rect(92, 48, 24, 1, stone.STEEL_LIGHT).rect(98, 46, 14, 2, stone.LAVA).rect(102, 46, 6, 1, stone.GOLD_LIGHT)
    smith = Grid().dwarf(74, 45, H=stone.WOOD, I=stone.WOOD_LIGHT, h=stone.WOOD_DARK, T="#8A3B12", t="#5E260A")
    skin = stone.DWARF_COLOURS["S"]
    up = Grid().rect(88, 53, 3, 3, skin).rect(90, 38, 2, 15, stone.WOOD_LIGHT).rect(87, 34, 9, 5, stone.STEEL).rect(87, 34, 9, 1, stone.STEEL_LIGHT)
    down = Grid().rect(88, 52, 3, 3, skin)
    for i in range(12):
        down.rect(90 + i, 52 - i // 2, 1, 2, stone.WOOD_LIGHT)
    down.rect(101, 39, 6, 7, stone.STEEL).rect(101, 39, 1, 7, stone.STEEL_LIGHT)
    for x, y in ((96, 43), (94, 39), (99, 36), (110, 42), (113, 38), (108, 35), (117, 44)):
        down.put(x, y, stone.GOLD_LIGHT)
    # Belt and machine.
    g.rect(142, 57, 88, 3, stone.STEEL_DARK).rect(142, 57, 88, 1, stone.STEEL)
    for x in range(146, 230, 20):
        g.rect(x, 60, 3, 4, stone.STONE_LIGHT)
    marks = Grid()
    for x in range(130, 230, 8):
        marks.rect(x, 58, 3, 1, stone.STEEL_LIGHT)
    crates = Grid()
    for x in (148, 172, 196):
        crates.rect(x, 48, 9, 9, stone.WOOD_LIGHT).rect(x, 52, 9, 1, stone.WOOD_DARK).rect(x + 4, 48, 1, 9, stone.WOOD_DARK)
    machine = Grid().sprite(207, 45, MACHINE, dict(S=stone.STEEL, D=stone.STEEL_DARK, G=stone.GOLD, W=stone.TEAL_LIGHT, C=stone.TEAL))
    hatch = Grid().rect(222, 38, 18, 26, stone.STONE).rect(222, 38, 18, 1, stone.STONE_LIGHT).rect(222, 38, 1, 26, stone.STONE_LIGHT)
    g.rect(155, 13, 64, 13, stone.WOOD).rect(155, 13, 64, 1, stone.WOOD_LIGHT).text(187, 16, "Night shift", stone.TEXT, 1, "middle")
    g.rect(162, 8, 1, 5, stone.STEEL_DARK).rect(211, 8, 1, 5, stone.STEEL_DARK)
    clip = '<clipPath id="belt"><path d="M142 40H230V60H142z"/></clipPath>'
    css = (".belt{animation:belt 2.4s steps(8) infinite}@keyframes belt{to{transform:translate(8px)}}"
           ".crates{animation:crates 7.2s steps(24) infinite}@keyframes crates{to{transform:translate(24px)}}")
    moving = marks.svg("belt") + crates.svg("crates")
    return stone.picture(
        240, HEIGHT, clip + g.svg() + flames + stone.glow(35, 52, (44, .06), (32, .08), (20, .10), colour=stone.LAVA)
        + stone.lantern(227, 8) + f'<g clip-path="url(#belt)">{moving}</g>' + machine.svg("bob") + hatch.svg()
        + smith.svg("bob") + up.svg("first") + down.svg("second"), LABEL, css)
