"""The heart at the end of the page: a gem from the mine, cut like the ones on the map, and the chest that it comes out of."""

from __future__ import annotations

import random

from generators import stone
from generators.art import map as mine_map, shaft
from generators.mine import world
from generators.stone import Grid

HEART = """
.aaa.aab.
aabbabbbc
abbbbbbcc
abbbbbbcc
.abbbbcc.
..abbcc..
...bcc...
....c....
""".split()

WIDTH, HEIGHT, ROOF, FLOOR = 124, 30, 3, 26  # on the page as wide as the line of text below it
END = WIDTH - 8  # of the tunnel
CHEST, STAND = 55, 43  # the chest, and where the dwarf stands to open it
RIM = FLOOR - 6  # the heart comes up from behind this edge
UP = 5  # the top of the heart when it is out
# The chest at -600 m, but wide enough for the heart.
SHUT = """
.YYYYYYYYYYY.
YyyyyyyyyyyyY
YyyyyyyyyyyyY
WWWWWYYYWWWWW
WWWWWYGYWWWWW
wwwwwYYYwwwww
wwwwwwwwwwwww
wwwwwwwwwwwww
.wwwwwwwwwww.
""".split()
OPEN = """
.YYYYYYYYYYY.
YyyyyyyyyyyyY
YdddddddddddY
YdddddddddddY
YgGgGTtGgGtTY
WWWWWYYYWWWWW
WWWWWYGYWWWWW
wwwwwYYYwwwww
wwwwwwwwwwwww
wwwwwwwwwwwww
.wwwwwwwwwww.
""".split()
# You should know better than to pick up a duck in a dungeon. He does it anyway.
DUCK = """
..LYY....
.LYYYy...
.YEYYy...
OOYYYy..y
..YYy..Yy
.LYYYYYYy
.YYYyyYYy
..yyyyyy.
""".split()
DUCK_COLOURS = dict(Y="#FFD93B", L=stone.GOLD_LIGHT, y="#D99A1C", E="#1B1B2F", O=stone.LAVA, o="#B54404")
DUCK_AT, LIFTED = 95, 5  # its place, and how high he holds it
CURSED = "#FF5A4A"
# One round, in percent of ROUND seconds. He arrives, the lid opens, the heart rises and sinks again, and the lid shuts.
ROUND = 20
ARRIVES, OPENS, RISES, SINKS, SHUTS = 14, 16, (18, 26), (44, 49), 51
# Then he walks to the duck and picks it up. The lantern goes out, the floor opens, he falls, and all is quiet again.
LEAVES, REACHES, PICKS, CURSE, TRAP, FALLS, QUIET = 52, 64, 66, 71, 79, (81, 84), 90


def shown(name: str, *spans: tuple, still: int = 0) -> str:
    return shaft.shown(name, *spans, still=still, seconds=ROUND)


def gem(x: int = 0, y: int = 0) -> Grid:
    return Grid().sprite(x, y, HEART, mine_map.SPRITES[world.GEM][1])


def draw() -> str:
    """The heart by itself, small enough for a line of text."""
    heart = gem()
    return stone.picture(9, 8, heart.svg() + stone.twinkle(2, 2, .6), "A gem in the shape of a heart", seen=heart)


def dwarf() -> tuple[str, str]:
    """He comes in from the left, cheers while the heart is out, picks up the duck and loses two levels."""
    y, skin, sleeve = FLOOR - 10, stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    arms = Grid()
    for x in (STAND - 1, STAND + 8):
        arms.rect(x, y + 3, 1, 5, sleeve).rect(x, y + 1, 1, 2, skin)
    holding = Grid().rect(STAND + 7, y + 5, 3, 1, sleeve).rect(STAND + 10, y + 5, 4, 1, skin)
    him = Grid().sprite(STAND, y, stone.SMALL_DWARF, stone.DWARF_COLOURS).svg()
    content = stone.group(him + arms.svg("arms") + holding.svg("holding"), "walk")
    away, on = STAND + 10, DUCK_AT - 10 - STAND
    css = (f".walk{{animation:walk {ROUND}s infinite}}@keyframes walk{{0%{{transform:translate(-{away}px,0);animation-timing-function:steps({away // 2})}}"
           f"{ARRIVES}%,{LEAVES}%{{transform:none;animation-timing-function:steps({on // 2})}}"
           f"{REACHES}%,{FALLS[0]}%{{transform:translate({on}px,0);animation-timing-function:steps(8)}}"
           f"{FALLS[1]}%,100%{{transform:translate({on}px,16px)}}}}")
    return content, css + shown("arms", (RISES[1], SINKS[0]), (FALLS[0], 100), still=1) + shown("holding", (PICKS, FALLS[0]))


def duck() -> tuple[str, str]:
    """The duck, the darkness and the hole in the floor that come with it."""
    top = FLOOR - len(DUCK)
    bird = Grid().sprite(DUCK_AT, top, DUCK, DUCK_COLOURS).svg() + Grid().put(DUCK_AT + 2, top + 2, CURSED).svg("eye")
    words = Grid().text(DUCK_AT - 7, 6, "-2 levels", CURSED, anchor="end")
    trap = Grid().rect(DUCK_AT - 11, FLOOR, 10, HEIGHT - FLOOR, stone.HOLE)
    content = trap.svg("trap") + words.svg("curse") + stone.group(bird, "duck")
    css = (f".duck{{animation:duck {ROUND}s steps(1) infinite}}@keyframes duck{{0%,{FALLS[0]}%{{transform:none}}{PICKS}%{{transform:translate(0,-{LIFTED}px)}}}}")
    return content, css + shown("eye", (CURSE, QUIET)) + shown("curse", (CURSE, QUIET)) + shown("trap", (TRAP, QUIET))


def scene() -> str:
    """The dwarf opens a chest and the heart rises out of it. Then he finds the duck. Without animation the heart is already out."""
    g = stone.bricks(Grid(), 0, 0, WIDTH, HEIGHT, random.Random("heart"))
    g.rect(0, ROOF, END, FLOOR - ROOF, stone.HOLE)
    g.rect(0, ROOF - 1, END + 1, 1, stone.EDGE).rect(END, ROOF, 1, FLOOR - ROOF, stone.EDGE).rect(0, FLOOR, END + 1, 1, stone.EDGE)
    for x, y, ore in ((119, 7, stone.GOLD), (120, 19, stone.TEAL), (10, 28, stone.TEAL), (47, 28, stone.GOLD), (72, 28, stone.TEAL), (108, 28, stone.GOLD)):
        light, dark = {stone.GOLD: (stone.GOLD_LIGHT, stone.GOLD_DARK), stone.TEAL: (stone.TEAL_LIGHT, stone.TEAL_DARK)}[ore]
        g.nugget(x, y, 3, 2, (light, ore, dark))


    shut = Grid().sprite(CHEST, FLOOR - len(SHUT), SHUT, shaft.CHEST_COLOURS)
    opened = Grid().sprite(CHEST, FLOOR - len(OPEN), OPEN, shaft.CHEST_COLOURS)
    x, steps = CHEST + 2, RIM - UP
    light = stone.glow(x + 4, UP + 4, (13, .10), (9, .16), colour=stone.TEAL)
    heart = stone.group(stone.group(gem(x, UP).svg() + stone.twinkle(x + 2, UP + 2, .6), "bob"), "heart")
    him, css = dwarf()
    trouble, trouble_css = duck()
    content = (g.svg() + stone.lantern(24, ROOF, chain=2) + stone.group(stone.lantern(99, ROOF, chain=2), "lit") + stone.group(stone.lantern(99, ROOF, lit=False, chain=2), "out") + stone.group(shut.svg(), "shut") + stone.group(opened.svg(), "open")
               + stone.group(light, "light") + f'<clipPath id="rim"><path d="M0 0H{WIDTH}V{RIM}H0z"/></clipPath><g clip-path="url(#rim)">{heart}</g>' + trouble + him)
    hidden = f"transform:translate(0,{steps}px)"
    css += trouble_css + shown("lit", (0, CURSE), (QUIET, 100), still=1) + shown("out", (CURSE, QUIET))
    css += (shown("shut", (0, OPENS), (SHUTS, 100)) + shown("open", (OPENS, SHUTS), still=1) + shown("light", (RISES[1], SINKS[0]), still=1)
            + f".heart{{animation:heart {ROUND}s infinite}}@keyframes heart{{0%,{RISES[0]}%{{{hidden};animation-timing-function:steps({steps})}}"
            f"{RISES[1]}%,{SINKS[0]}%{{transform:none;animation-timing-function:steps({steps})}}{SINKS[1]}%,100%{{{hidden}}}}}")
    return stone.picture(WIDTH, HEIGHT, content, "A dwarf opens a treasure chest and a gem in the shape of a heart rises out of it. Then he picks up a rubber duck and loses two levels", css)
