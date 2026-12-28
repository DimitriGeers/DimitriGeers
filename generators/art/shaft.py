"""The shaft between two sections: a strip of rock with the depth on a sign and a bucket on its way down.

On top of the strip a piece of the floor above sticks out. The ladder of the banner comes down into it on the left, and
a hallway leads to the shaft in the middle, which goes further down. The image is see-through where the rest would be.
At -400 m the ladder comes from the seam, so there it is on the right and the piece above the strip is mirrored.
At most depths the top right has crumbled away. The depths in SHAPES have an outline of their own and a longer hallway.
At -600 m the lift of the last image takes over from the ladder and the bucket.
"""

from __future__ import annotations

import random
from typing import NamedTuple

from generators import stone
from generators.art import gate, lift, map as mine_map
from generators.mine import world
from generators.stone import Grid

HEIGHT, TILE = 52, 10
STRIP = 30  # where the full-width strip starts, below the piece that sticks out
ROOF, FLOOR = 10, 24  # of the hallway in that piece
LEFT, RIGHT = gate.SHAFT  # the same columns as in the banner, so the two line up
MIDDLE = (106, 134)  # the shaft that goes on down from the hallway, with room for a ladder and a bucket
FAR_RIGHT = (222, 235)  # where the ladder from the seam comes down
MIRRORED = 400  # the depth below the seam
EXTRA = 12  # a strip with its own shape can be this much higher and lower than the others


class Shape(NamedTuple):
    top: tuple  # from this column on, the rock starts at this height
    bottom: tuple  # and ends at this one
    crumbs: tuple  # loose blocks: the place, the size, and how many blocks are stuck to it
    ore: tuple
    reach: int  # where the hallway ends


SHAPES = {
    # The left side sticks up and the right side hangs down.
    120: Shape(
        ((0, -12), (56, -8), (70, -4), (92, 0), (150, 3), (212, 5)),
        ((0, 35), (16, 40), (42, 45), (68, 51), (90, 57), (102, 64), (218, 60), (230, 54)),
        ((67, -12, 3, 0), (80, -10, 3, 1), (103, -6, 4, 1), (163, -3, 2, 1), (222, -1, 3, 1), (4, 39, 4, 2), (29, 46, 2, 0), (49, 50, 4, 1),
         (80, 57, 3, 1), (235, 59, 3, 0)),
        ((8, 29, gate.GOLD), (50, 36, gate.GEM), (82, 44, gate.GOLD), (96, 30, gate.COAL), (148, 54, gate.GEM), (153, 56, gate.GEM),
         (196, 50, gate.GOLD), (207, 34, gate.COAL), (226, 44, gate.GEM), (44, -6, gate.GOLD), (120, 3, gate.COAL)), 226),
    # A chimney around the ladder, a dome over the cave on the right, and both lower corners gone.
    250: Shape(
        ((0, 9), (8, 2), (19, -12), (52, -5), (60, 3), (98, 5), (136, 0), (143, -7), (152, -12), (198, -7), (207, 1), (218, 8)),
        ((0, 29), (11, 38), (37, 33), (64, 46), (89, 41), (98, 64), (171, 59), (193, 50), (206, 37), (222, 30)),
        ((9, -7, 4, 1), (64, -8, 3, 0), (77, -4, 5, 2), (112, -3, 3, 1), (127, -9, 4, 0), (219, -4, 5, 1), (7, 47, 6, 2), (32, 41, 3, 1), (47, 54, 4, 0),
         (73, 52, 5, 1), (201, 56, 4, 1), (220, 42, 6, 2)),
        ((14, 30, gate.GEM), (71, 38, gate.GOLD), (78, 33, gate.COAL), (146, 53, gate.GOLD), (194, 41, gate.GEM), (47, -4, gate.COAL),
         (9, 49, gate.GOLD), (222, 45, gate.GEM)), 214),
    # A tower around the wheel of the lift, a deep notch beside the shaft, and a right side that thins out to nothing.
    600: Shape(
        ((0, 15), (9, 5), (21, -12), (49, -5), (58, 3), (81, -12), (159, -6), (167, 1), (190, 5), (201, 14), (211, 22), (225, 27), (231, 31)),
        ((0, 37), (7, 49), (18, 58), (39, 62), (50, 52), (59, 41), (77, 55), (84, 64), (156, 59), (174, 52), (205, 44), (215, 37), (229, 31)),
        ((6, -4, 4, 1), (66, -7, 3, 1), (177, -7, 4, 2), (196, -3, 3, 0), (214, 8, 5, 1), (229, 15, 3, 0), (3, 56, 3, 0), (60, 51, 4, 2),
         (69, 47, 2, 0), (187, 58, 3, 1), (214, 48, 5, 2), (229, 40, 4, 0)),
        ((9, 33, gate.GOLD), (24, 50, gate.GEM), (36, 38, gate.COAL), (54, 32, gate.GOLD), (74, 44, gate.GEM), (12, 11, gate.GEM),
         (72, 5, gate.COAL), (163, 52, gate.GOLD), (208, 34, gate.GEM), (180, 29, gate.COAL)), 198),
}
DUEL = 54  # where the dwarf is attacked at -250 m
# At -400 m he comes from the right, picks up the gems and stops for the bat. The times are percentages of his trip.
GEMS, BAT = (182, 162, 144, 136), (151, ROOF + 1)
RAID = 165  # where he stops, with the bat within reach of his sword
RAID_WALKS = ((17, 37), (54, 73))  # from the ladder to the bat, and on to the next ladder
BLOWS = ((40, 42), (45, 47), (50, 52.5))  # when the sword comes down; the last one finishes the bat
CAVE = (140, 208)  # the columns of the dome at -250 m
# The mushroom in it: the width of its cap, row by row.
CAP = (8, 14, 20, 24, 28, 30, 30, 26)

WALK = (22, 68)  # when he is in the hallway, in percent of a trip without a stop
LIFT = 600  # the depth where he takes the lift
CHEST = 66  # in that hallway
WINCH_ROOM = -8  # its roof, above the shaft
CAGE_TOP = 1  # of the lift when it waits at the hallway
IN_CAGE = 116  # where he stands in it
BOARD = (12, 50)  # when he is in the hallway there
UP, DOWN = (24, 38), (52, 70)  # when the lift comes up empty, and when it takes him down; see also lift.ARRIVES
AJAR = ".YYYYYY. YyyyyyyY GGGGGGGG .GGGGGG. WWWYYWWW WwwYYwwW WwwwwwwW .wwwwww.".split()
OPEN = ".YYYYYY. YyyyyyyY YddddddY YdgGgddY YgGgGTtY WWWYYWWW WwwYYwwW WwwwwwwW .wwwwww.".split()
CHEST_COLOURS = dict(Y=stone.GOLD, y=stone.GOLD_DARK, W=stone.WOOD_LIGHT, w=stone.WOOD, d=stone.WOOD_DARK, G=stone.GOLD_LIGHT, g=stone.GOLD,
                     T=stone.TEAL_LIGHT, t=stone.TEAL)
# What jumps out of it: where it lands, how high it flies, and whether it is a gem.
# He picks up what lands ahead of him, and what lands behind him stays on the floor.
LOOT = ((57, 6, False), (61, 8, True), (77, 8, False), (86, 7, False), (95, 5, True))

# He guards the gold, and you no take his candle.
KOBOLD = ("....c..... ....c..... .k..c..k.. .kkkkkkk.. .kKkkkKk.. kkekkekkk. nkkkkkkk.. .kwwkkk... ..vvvvv..k "
          ".kvvvvvkk. ..vVVVv... ..kk.kk...").split()
KOBOLD_COLOURS = dict(c="#FFF7D6", k="#A9784F", K="#7A5236", e=stone.GOLD_LIGHT, n="#3B2618", w="#FFFFFF", v="#4F6B4A", V="#354A33")

# A crawler of living rock, with crystals on its back. Every dwarf knows what to do: rock and stone!
CRAWLER = """
....c....c...
.c.cC..c.cC..
cC.cCTcCTcCT.
.LLLLLLLLLLk.
LkkkkKkkkkkkK
keekkKKkkKkkK
keekkkkkkKKkK
kkKKkkKkkkkK.
.KKK.KKK.KKK.
.KK..KK..KK..
""".split()
CRAWLER_COLOURS = dict(k=stone.STEEL_DARK, K=stone.STONE_LIGHT, L=stone.STEEL, e=stone.LAVA, c=stone.TEAL_LIGHT, C=stone.TEAL, T=stone.TEAL_DARK)


def loose(seen: Grid, x: int, y: int, size: int, more: int) -> None:
    """A loose square block, with up to two others stuck to it: one on the right and one below."""
    seen.rect(x, y, size, size, "seen")
    if more:
        seen.rect(x + size, y + 1, size, size, "seen")
    if more > 1:
        seen.rect(x + 1, y + size, size, size, "seen")


def outline(rng: random.Random, depth: int) -> Grid:
    """What can be seen: the whole strip, and on top of it blocks with a ragged right side and a few loose ones."""
    seen = Grid().rect(0, STRIP, stone.WIDTH, HEIGHT - STRIP, "seen")
    for row, end in enumerate((144, 154, 164)):
        y, end = row * TILE, end + rng.randrange(-4, 5)
        seen.rect(0, y, end, TILE, "seen")
        seen.rect(end, y + rng.randrange(1, 4), rng.randrange(2, 5), 5, "seen")
        size = rng.randrange(2, 5)
        loose(seen, end + rng.randrange(8, 14), y + rng.randrange(1, 6), size, (2, depth // 10 % 2, 1)[row])
    right, bottom = stone.WIDTH - 1, HEIGHT - 1
    for x, y in ((0, 0), (1, 0), (0, 1)):  # the same corners as the other images
        del seen.pixels[(x, y)], seen.pixels[(x, bottom - y)], seen.pixels[(right - x, STRIP + y)], seen.pixels[(right - x, bottom - y)]
    if depth == MIRRORED:
        seen.pixels = {(right - x, y): colour for (x, y), colour in seen.pixels.items()}
    return seen


def own_outline(shape: Shape) -> Grid:
    """What can be seen of a strip with its own shape, counted from the top of the image."""
    seen = Grid()
    for x in range(stone.WIDTH):
        top, bottom = (next(y for start, y in reversed(edge) if x >= start) for edge in (shape.top, shape.bottom))
        seen.rect(x, top + EXTRA, 1, bottom - top, "seen")
    # Stubs that still hold on where the rock broke off.
    for i, (edge, corner) in enumerate(((edge, corner) for edge in (shape.top, shape.bottom) for corner in zip(edge, edge[1:]))):
        (_, before), (x, after) = corner
        w, high, low = 2 + i % 3, min(before, after), max(before, after)
        left = x - w if edge is shape.bottom and after > before else x
        seen.rect(left, high + EXTRA + (edge is shape.top), w, low - high - 1, "seen")
    for x, y, size, more in shape.crumbs:
        loose(seen, x, y + EXTRA, size, more)
    return seen


def glimpse(g: Grid, depth: int) -> str:
    """What stands in the hallway at this depth. Gives the parts that move or shine."""
    def put(kind: str, x: int) -> None:
        rows, colours = mine_map.SPRITES[kind]
        g.sprite(x, FLOOR - len(rows), rows, colours)

    if depth == 40:  # supplies, and a full cart
        for x, y in ((56, 17), (64, 17), (60, 10)):
            g.rect(x, y, 7, 7, stone.WOOD_LIGHT).rect(x, y + 3, 7, 1, stone.WOOD_DARK).rect(x + 3, y, 1, 7, stone.WOOD_DARK)
        g.rect(74, FLOOR - 1, 31, 1, stone.STEEL_DARK)
        for (x, y), colour in gate.draw_cart().pixels.items():
            g.put(80 + x, FLOOR - 14 + y, colour)
        return stone.lantern(49, ROOF, chain=2)
    if depth == 120:  # a colleague on the way to work
        put(world.COAL, 58)
        put(world.IRON, 70)
        # Past the shaft: timber, and a heap of gold that nobody has fetched yet.
        for x in (146, 190):
            g.rect(x, ROOF, 3, FLOOR - ROOF, stone.WOOD).rect(x + 2, ROOF, 1, FLOOR - ROOF, stone.WOOD_DARK)
        g.rect(142, ROOF, 55, 2, stone.WOOD_LIGHT)
        for x, y in ((174, 21), (179, 21), (184, 21), (176, 18), (181, 18)):
            g.nugget(x, y, 5, 3, gate.GOLD)
        worker = Grid().sprite(91, FLOOR - 10, stone.SMALL_DWARF, stone.DWARF_COLOURS)
        return stone.lantern(49, ROOF, chain=2) + stone.lantern(83, ROOF, chain=2) + stone.lantern(161, ROOF + 2, chain=1) + worker.svg("bob") + stone.twinkle(178, 19, 1.2)
    if depth == 250:  # damp and overgrown, with a mushroom that has had all the time to grow
        small = (49, 98, 148, 197)
        for x in small:
            g.sprite(x - 4, FLOOR - len(mine_map.MUSHROOMS), mine_map.MUSHROOMS, mine_map.MUSHROOM_COLOURS)
        put("snail", 158)
        g.rect(172, 6, 6, 18, "#D8DEE9").rect(176, 6, 2, 18, stone.STEEL).rect(171, 22, 8, 2, "#D8DEE9").rect(177, 22, 2, 2, stone.STEEL)
        for i, w in enumerate(CAP):
            g.rect(175 - w // 2, i, w, 1, stone.TEAL if i < 6 else stone.TEAL_DARK)
        for x, y, w, h in ((169, 1, 4, 2), (177, 3, 5, 2), (164, 4, 3, 1), (186, 4, 2, 1), (173, 5, 2, 1)):
            g.rect(x, y, w, h, stone.TEAL_LIGHT)
        spores = "".join(stone.twinkle(x, y, delay, stone.TEAL_LIGHT) for x, y, delay in ((162, 12, .4), (189, 13, 1.7), (183, 18, 2.8), (154, 5, 2.2)))
        return (stone.glow(175, 6, (24, .07), (17, .09), colour=stone.TEAL)
                + "".join(stone.glow(x, FLOOR - 4, (11, .10), (6, .12), colour=stone.TEAL) for x in small) + spores + ambush())
    if depth == 400:  # a gem cave with its guard
        return raid()
    # The deepest hallway: a chest, see treasure(), and somebody in the dark who keeps an eye on it.
    eyes = Grid().rect(180, 16, 2, 2, stone.HOT).rect(185, 16, 2, 2, stone.HOT)
    return stone.glow(CHEST + 4, FLOOR - 3, (11, .10), (6, .12)) + eyes.svg("flicker")


def kobold(x: int) -> str:
    """A kobold with a burning candle on its head."""
    top = FLOOR - len(KOBOLD)
    flames = (Grid().put(x + 4, top - 1, stone.HOT).put(x + 4, top - 2, stone.LAVA).svg("first")
              + Grid().put(x + 4, top - 1, stone.HOT).put(x + 5, top - 2, stone.LAVA).svg("second"))
    return stone.glow(x + 4, top, (12, .10), (7, .16)) + Grid().sprite(x, top, KOBOLD, KOBOLD_COLOURS).svg() + flames


def swordsman(x: int) -> tuple[Grid, Grid]:
    """The dwarf with his sword lifted, and with the sword down on whatever stands to the right of him."""
    y, skin, sleeve = FLOOR - 10, stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    lifted = Grid().sprite(x, y, stone.SMALL_DWARF, stone.DWARF_COLOURS)
    lifted.rect(x + 7, y + 4, 1, 3, sleeve).rect(x + 8, y + 4, 3, 2, skin)
    lifted.rect(x + 9, y + 3, 4, 1, stone.GOLD).rect(x + 10, y - 4, 1, 7, stone.STEEL_LIGHT).rect(x + 11, y - 3, 1, 6, stone.STEEL)
    strike = Grid().sprite(x + 1, y, stone.SMALL_DWARF, stone.DWARF_COLOURS)
    strike.rect(x + 8, y + 5, 3, 2, skin).rect(x + 11, y + 4, 1, 4, stone.GOLD)
    strike.rect(x + 12, y + 5, 9, 1, stone.STEEL_LIGHT).rect(x + 12, y + 6, 8, 1, stone.STEEL)
    return lifted, strike


def ambush() -> str:
    """The dwarf from the ladder meets a crawler: it drops from the roof, he lifts his sword and strikes until it is gone."""
    x, y, bug = DUEL, FLOOR - 10, FLOOR - len(CRAWLER)
    lifted, strike = Grid().sprite(x + 18, bug, CRAWLER, CRAWLER_COLOURS), Grid().sprite(x + 19, bug, CRAWLER, CRAWLER_COLOURS)
    for g, dwarf in zip((lifted, strike), swordsman(x)):
        g.pixels.update(dwarf.pixels)
    for dx, dy in ((21, 1), (19, 2), (17, 0), (18, 8), (23, -1)):
        strike.put(x + dx, y + dy, stone.HOT)
    light = stone.glow(x + 25, bug + 3, (10, .08), (6, .12), colour=stone.TEAL)
    burst = Grid()
    for dx, dy, size in ((20, 5, 2), (24, 1, 3), (27, 6, 3), (31, 2, 2), (33, 7, 2), (22, 9, 1), (29, -1, 1), (36, 4, 1)):
        burst.rect(x + dx, y + dy, size, size, {1: stone.TEAL_LIGHT, 2: stone.TEAL, 3: stone.STEEL_DARK}[size])
    dropping = Grid().sprite(x + 18, bug, CRAWLER, CRAWLER_COLOURS).svg("drop")
    return (f'<clipPath id="hall"><path d="M{RIGHT + 1} {ROOF}H{MIDDLE[0]}V{FLOOR}H{RIGHT + 1}z"/></clipPath><g clip-path="url(#hall)">{dropping}</g>'
            + stone.group(light + lifted.svg("first") + strike.svg("second"), "duel") + burst.svg("burst"))


def ambush_css(walk: int, top: int, bottom: int) -> str:
    """The same trip as in the other strips, with a stop for the fight. The blows take 1.2 seconds, so the fight lasts three of them."""
    here = DUEL - LEFT - 3
    return (f".trip{{animation:trip 16s infinite}}@keyframes trip{{0%{{transform:translate(0,{top}px);animation-timing-function:steps(18)}}"
            f"17%{{transform:translate(0,{FLOOR}px);animation-timing-function:steps({here // 2})}}"
            f"30%,52.5%{{transform:translate({here}px,{FLOOR}px);animation-timing-function:steps({(walk - here) // 2})}}"
            f"82%{{transform:translate({walk}px,{FLOOR}px);animation-timing-function:steps({(bottom + 10 - FLOOR) // 2})}}"
            f"100%{{transform:translate({walk}px,{bottom + 10}px)}}}}"
            ".back{animation:back 16s steps(1) infinite}@keyframes back{0%,82%{opacity:1}17%{opacity:0}}"
            ".front{opacity:0;animation:front 16s steps(1) infinite}@keyframes front{0%,30%,82%{opacity:0}17%,52.5%{opacity:1}}"
            ".drop{opacity:0;animation:drop 16s infinite}@keyframes drop{0%,24%{opacity:1;transform:translate(0,-16px);animation-timing-function:steps(8)}"
            "27%{opacity:1;transform:none;animation-timing-function:steps(1)}30%,100%{opacity:0;transform:none}}"
            ".duel{animation:duel 16s steps(1) infinite}@keyframes duel{0%,52.5%{opacity:0}30%{opacity:1}}"
            ".burst{opacity:0;animation:burst 16s steps(1) infinite}@keyframes burst{0%,55%{opacity:0}52.5%{opacity:1}}")


def shown(name: str, *spans: tuple, still: int = 0, seconds: int = 16) -> str:
    """The style of something that is only visible in these parts of the trip. Still: whether it shows without animation."""
    frames = "".join(f"{start:g}%{{opacity:1}}" + (f"{end:g}%{{opacity:0}}" if end < 100 else "") for start, end in spans)
    before = "0%{opacity:0}" if spans[0][0] else ""
    return f".{name}{{opacity:{still};animation:{name} {seconds}s steps(1) infinite}}@keyframes {name}{{{before}{frames}}}"


def plus_one(i: int, x: int, when: float, colour: str = stone.TEAL_LIGHT) -> tuple[str, str]:
    """The +1 that floats up when he picks something up, and its style."""
    g = Grid().rect(x, 6, 3, 1, colour).rect(x + 1, 5, 1, 3, colour)
    g.rect(x + 5, 4, 1, 5, colour).put(x + 4, 5, colour).rect(x + 4, 8, 3, 1, colour)
    return g.svg(f"plus{i}"), (
        f".plus{i}{{opacity:0;animation:plus{i} 16s steps(1) infinite}}@keyframes plus{i}{{0%{{opacity:0}}"
        + "".join(f"{when + step * .8:.1f}%{{opacity:1;transform:translate(0,{2 - step}px)}}" for step in range(5))
        + f"{when + 5:.1f}%,100%{{opacity:0}}}}")


def treasure() -> tuple[str, str]:
    """The chest at -600 m and its styles. It opens when the dwarf gets there, and stays open. He passes behind it, so it covers him."""
    start_x = LEFT + 3

    def reaches(x: int) -> float:
        """When he gets to this column."""
        return round(BOARD[0] + (x - start_x) / (IN_CAGE - start_x) * (BOARD[1] - BOARD[0]), 1)

    opens = reaches(CHEST - 9)
    wide = opens + 1
    rows, colours = mine_map.SPRITES[world.RELIC]
    closed = Grid().sprite(CHEST, FLOOR - len(rows), rows, colours).svg() + stone.twinkle(CHEST + 5, FLOOR - 6, .8)
    ajar, opened = (Grid().sprite(CHEST, FLOOR - len(rows), rows, CHEST_COLOURS).svg() for rows in (AJAR, OPEN))
    light = stone.glow(CHEST + 4, FLOOR - 5, (16, .10), (9, .14))
    sparkles = stone.twinkle(CHEST + 2, FLOOR - 5, .2) + stone.twinkle(CHEST + 5, FLOOR - 6, 1.4)
    content = stone.group(closed, "closed") + stone.group(ajar, "ajar") + stone.group(light + opened + sparkles, "open")
    css = shown("closed", (0, opens)) + shown("ajar", (opens, wide)) + shown("open", (wide, 100), still=1)
    for i, (x, height, gem) in enumerate(LOOT):
        light, body = (stone.TEAL_LIGHT, stone.TEAL) if gem else (stone.GOLD_LIGHT, stone.GOLD)
        content += Grid().rect(x, FLOOR - 2, 2, 2, body).put(x, FLOOR - 2, light).svg(f"loot{i}")
        path, steps = "0%{opacity:0}", 8
        for step in range(steps + 1):  # from the chest in an arc to the floor
            done = step / steps
            away = round((CHEST + 3 - x) * (1 - done))
            up = round(4 * (1 - done) + height * 4 * done * (1 - done) * .8)
            path += f"{wide + i * .3 + step * .5:.1f}%{{opacity:1;transform:translate({away}px,{-up}px)}}"
        if x > CHEST:
            when = reaches(x - 6)  # his feet touch it
            path += f"{when:g}%,100%{{opacity:0;transform:none}}"
            plus, plus_css = plus_one(i, x - 2, when, light)
            content, css = content + plus, css + plus_css
        else:
            path += "100%{opacity:1;transform:none}"
        css += f".loot{i}{{animation:loot{i} 16s steps(1) infinite}}@keyframes loot{i}{{{path}}}"
    return content, css


def draw_wheel(y: int) -> tuple[Grid, Grid, Grid]:
    """The wheel that the lift hangs from, and its spokes in two positions."""
    wheel = Grid().rect(117, y, 6, 8, stone.STEEL).rect(116, y + 1, 8, 6, stone.STEEL)
    wheel.rect(118, y + 1, 4, 6, stone.STEEL_DARK).rect(117, y + 2, 6, 4, stone.STEEL_DARK)
    upright = Grid().rect(119, y + 1, 2, 6, stone.STEEL_LIGHT).rect(117, y + 3, 6, 2, stone.STEEL_LIGHT)
    turned = Grid().rect(119, y + 3, 2, 2, stone.STEEL_LIGHT)
    for dx, dy in ((118, 2), (121, 2), (118, 5), (121, 5)):
        turned.put(dx, y + dy, stone.STEEL_LIGHT)
    return wheel, upright, turned


def ride(bottom: int) -> tuple[str, str]:
    """The lift at -600 m and its styles: it comes up empty, waits for him and takes him down, while he waves like in the last image.

    Without animation he stands in the lift.
    """
    (left, right), y = lift.SHAFT, FLOOR - 10
    down = bottom - CAGE_TOP + 1  # until the cage is out of sight
    skin, sleeve = stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    rider = Grid().sprite(IN_CAGE, y, stone.SMALL_DWARF, stone.DWARF_COLOURS).svg()
    rider += Grid().rect(IN_CAGE + 8, y + 4, 1, 3, sleeve).rect(IN_CAGE + 8, y + 2, 2, 2, skin).svg("first")
    rider += Grid().rect(IN_CAGE + 8, y + 5, 1, 2, sleeve).rect(IN_CAGE + 9, y + 3, 2, 2, skin).svg("second")
    cage = stone.group(lift.draw_cage(CAGE_TOP, FLOOR, down + 10).svg() + stone.group(rider, "rider"), "ride")
    wheel, upright, turned = draw_wheel(WINCH_ROOM)
    spokes = stone.group(upright.svg(), "parked") + stone.group(upright.svg("first") + turned.svg("second"), "turning")
    content = (f'<clipPath id="lift"><path d="M{left} {WINCH_ROOM + 4}H{right}V{bottom}H{left}z"/></clipPath>'
               f'<g clip-path="url(#lift)">{cage}</g>' + wheel.svg() + spokes)
    css = (f".ride{{animation:ride 16s infinite}}@keyframes ride{{0%,{UP[0]}%{{transform:translate(0,{down}px);animation-timing-function:steps({down})}}"
           f"{UP[1]}%,{DOWN[0]}%{{transform:none;animation-timing-function:steps({down})}}{DOWN[1]}%,100%{{transform:translate(0,{down}px)}}}}")
    css += shown("rider", (BOARD[1], 100), still=1) + shown("turning", UP, DOWN) + shown("parked", (0, UP[0]), (UP[1], DOWN[0]), (DOWN[1], 100), still=1)
    return content, css


def raid() -> str:
    """The gem cave at -400 m: gems that he picks up on his way, and the bat that he has to beat in between."""
    gems = ""
    rows, colours = mine_map.SPRITES[world.GEM]
    for i, x in enumerate(GEMS):
        gem = Grid().sprite(x, FLOOR - len(rows), rows, colours).svg() + stone.twinkle(x + 3, FLOOR - 4, .3 + i * .8)
        gems += stone.group(gem, f"gem{i}") + plus_one(i, x, 0)[0]
    rows, colours = mine_map.SPRITES["bat"]
    bat = Grid().sprite(*BAT, rows, colours).svg("bob") + Grid().sprite(*BAT, rows, dict.fromkeys(colours, "#FFFFFF")).svg("hit")
    lifted, strike = swordsman(RAID)
    for g in (lifted, strike):  # he comes from the right, so he looks to the left
        g.pixels = {(2 * RAID + 7 - x, y): colour for (x, y), colour in g.pixels.items()}
    for dx, dy in ((-1, 4), (3, 3), (5, 10), (-2, 9)):
        strike.put(BAT[0] + dx, BAT[1] + dy, stone.HOT)
    burst = Grid()
    for dx, dy, size in ((-6, 4, 2), (-2, 1, 3), (1, 7, 3), (4, 3, 2), (-5, 9, 2), (6, 9, 1), (3, 0, 1), (-8, 7, 1)):
        burst.rect(BAT[0] + dx, BAT[1] + dy, size, size, {1: stone.GOLD_LIGHT, 2: "#8E7CC3", 3: "#5B4B8A"}[size])
    return gems + stone.group(bat, "bat") + lifted.svg("lifted") + strike.svg("strike") + burst.svg("burst")


def raid_css(start_x: int, end_x: int, bottom: int) -> str:
    """His trip through the gem cave. Without animation he stands in front of the bat, with the first two gems in his bag."""
    (leave, meet), (go_on, arrive) = RAID_WALKS
    first, second = start_x - RAID, RAID - end_x

    css = (f".trip{{animation:trip 16s infinite}}@keyframes trip{{0%{{transform:none;animation-timing-function:steps({FLOOR // 2})}}"
           f"{leave}%{{transform:translate(0,{FLOOR}px);animation-timing-function:steps({first // 2})}}"
           f"{meet}%,{go_on}%{{transform:translate({-first}px,{FLOOR}px);animation-timing-function:steps({second // 2})}}"
           f"{arrive}%{{transform:translate({end_x - start_x}px,{FLOOR}px);animation-timing-function:steps({(bottom + 10 - FLOOR) // 2})}}"
           f"100%{{transform:translate({end_x - start_x}px,{bottom + 10}px)}}}}")
    done = BLOWS[-1][1]
    css += shown("back", (0, leave), (arrive, 100), still=1) + shown("front", (leave, meet), (done, arrive))
    # The sword is up between the blows.
    css += shown("lifted", *zip((meet, *(end for _, end in BLOWS)), (start for start, _ in BLOWS)), still=1) + shown("strike", *BLOWS)
    css += shown("hit", *((start, start + .8) for start, _ in BLOWS)) + shown("burst", (BLOWS[-1][0] + .8, done + 1))
    # The bat dives at him before each blow, and is thrown back by it.
    path = "0%{opacity:1;transform:none}"
    for i, (start, _) in enumerate(BLOWS):
        x, y = (-6, 1) if i else (0, 0)
        path += "".join(f"{start - 2 + step * .5:g}%{{transform:translate({round(x * (1 - step / 4))}px,{round(y + (5 - y) * step / 4)}px)}}" for step in range(1, 5))
        if i < len(BLOWS) - 1:
            path += f"{start + .8:g}%{{transform:translate(-3px,3px)}}{start + 1.4:g}%{{transform:translate(-6px,1px)}}"
    css += f".bat{{animation:bat 16s steps(1) infinite}}@keyframes bat{{{path}{BLOWS[-1][0] + .8:g}%,100%{{opacity:0;transform:translate(0,5px)}}}}"
    for i, x in enumerate(GEMS):
        at = x + 5  # his feet touch the gem
        when = leave + (start_x - at) / first * (meet - leave) if at >= RAID else go_on + (RAID - at) / second * (arrive - go_on)
        css += shown(f"gem{i}", (0, round(when, 1)), still=int(at < RAID))
        css += plus_one(i, x, when)[1]
    return css


def strip(depth: int) -> Grid:
    """The full-width strip, with the middle shaft, the sign and the ore."""
    height, (left, right) = HEIGHT - STRIP + (EXTRA if depth in SHAPES else 0), lift.SHAFT if depth == LIFT else MIDDLE
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, height, random.Random(f"shaft/{depth}"), TILE)
    g.rect(left, 0, right - left, height, stone.HOLE).rect(left - 1, 0, 1, height, stone.EDGE).rect(right, 0, 1, height, stone.EDGE)
    g.rect(right + 6, 5, 46, 12, stone.WOOD_DARK).rect(right + 7, 6, 44, 10, stone.WOOD).rect(right + 1, 10, 5, 2, stone.WOOD_DARK)
    g.text(right + 29, 8, f"-{depth} m", stone.TEXT, 1, "middle")
    if depth in SHAPES:
        return g
    rng = random.Random(f"ore/{depth}")
    for _ in range(5):
        g.nugget(rng.choice((rng.randrange(4, 96), rng.randrange(192, 232))), rng.randrange(2, 17), 4, 3, rng.choice((gate.GOLD, gate.GEM)))
    return g


def draw(depth: int) -> str:
    rng = random.Random(f"piece/{depth}")
    shape = SHAPES.get(depth)
    extra = EXTRA if shape else 0
    top_edge, bottom_edge, reach = -extra, HEIGHT + extra, shape.reach if shape else 180  # reach: how far the hallway goes on
    seen = own_outline(shape) if shape else outline(rng, depth)
    mirrored, by_lift = depth == MIRRORED, depth == LIFT
    entry, entry_end = (stone.WIDTH - FAR_RIGHT[1], stone.WIDTH - FAR_RIGHT[0]) if mirrored else (LEFT, RIGHT)  # as if it were on the left
    rock = stone.bricks(Grid(), stone.WIDTH - reach if mirrored else 0, top_edge, stone.WIDTH if shape else reach, STRIP + extra, rng, TILE)
    g = Grid()
    for (x, y), colour in strip(depth).pixels.items():
        rock.put(x, STRIP + y, colour)
    # The ladder from above, the hallway, and the opening of the middle shaft in its floor.
    left, right = lift.SHAFT if by_lift else MIDDLE
    g.rect(entry, top_edge, entry_end - entry, FLOOR + extra, stone.HOLE).rect(entry - 1, top_edge, 1, FLOOR + extra, stone.EDGE)
    g.rect(entry_end, top_edge, 1, ROOF + extra, stone.EDGE)
    for x in range(entry_end, reach):
        roof = ROOF - (x // 7 % 3 == 0)
        if depth == 250 and CAVE[0] < x < CAVE[1]:
            roof -= min(x - CAVE[0], CAVE[1] - x, 13)
        if by_lift and left <= x < right:
            roof = WINCH_ROOM
        g.rect(x, roof, 1, FLOOR - roof, stone.HOLE).put(x, roof - 1, stone.EDGE)
    g.rect(entry - 1, FLOOR, reach + 1 - entry, 1, stone.STONE_LIGHT)
    g.rect(left, FLOOR, right - left, STRIP - FLOOR, stone.HOLE)
    g.rect(left - 1, FLOOR + 1, 1, STRIP - FLOOR - 1, stone.EDGE).rect(right, FLOOR + 1, 1, STRIP - FLOOR - 1, stone.EDGE)
    if by_lift:  # the walls of the winch room, and planks to the lift
        for x in (left - 1, right):
            g.rect(x, WINCH_ROOM - 1, 1, ROOF - WINCH_ROOM, stone.EDGE)
        g.rect(left, FLOOR, lift.CAGE[0] - left, 1, stone.WOOD_LIGHT).rect(left, FLOOR + 1, lift.CAGE[0] - left, 1, stone.WOOD_DARK)
    for (x, y), colour in g.pixels.items():  # the middle shaft is in the exact middle, so it stays where it is
        rock.put(stone.WIDTH - 1 - x if mirrored else x, y, colour)
    g = rock
    gate.ladder(g, top_edge, FLOOR, top_edge + 1, (FAR_RIGHT[0] if mirrored else LEFT) + 2)
    top = FLOOR - 6  # the second ladder sticks out above the floor
    if not by_lift:
        g.rect(108, top, 1, bottom_edge - top, stone.WOOD).rect(114, top, 1, bottom_edge - top, stone.WOOD)
        for y in range(top + 2, bottom_edge, 4):
            g.rect(109, y, 5, 1, stone.WOOD_LIGHT)
    if shape:
        g.rect(reach, ROOF - 1, 1, FLOOR - ROOF + 2, stone.EDGE)  # the hallway ends here
        for x, y, ore in shape.ore:
            g.nugget(x, y, 4, 3, ore)
    if mirrored:  # planks to the ladder, because he comes from the other side here
        g.rect(115, FLOOR, right - 115, 1, stone.WOOD_LIGHT).rect(115, FLOOR + 1, right - 115, 1, stone.WOOD_DARK)
        g.nugget(206, 3, 4, 3, gate.GEM)
    for y in () if shape or mirrored else (5, 18):
        g.nugget(rng.randrange(4, 22), y, 4, 3, rng.choice((gate.GOLD, gate.GEM, gate.COAL)))
    lively = glimpse(g, depth)
    dark = kobold(207) if depth == 120 else ""
    if mirrored:
        dark = "".join(f'<path fill="{stone.NIGHT}" opacity=".25" d="M{stone.WIDTH - reach} 0h{w}v{STRIP}h-{w}z"/>' for w in (42, 32))
    elif not shape:
        dark = "".join(f'<path fill="{stone.NIGHT}" opacity=".25" d="M{x} 0h{180 - x}v{STRIP}h-{180 - x}z"/>' for x in (138, 148))
    # The bucket hangs from a winch under the roof.
    winch = Grid().rect(119, ROOF, 11, 1, stone.WOOD_LIGHT).rect(122, ROOF + 1, 5, 3, stone.STEEL).rect(123, ROOF + 2, 3, 1, stone.STEEL_DARK)
    bucket = Grid().rect(124, -40 - extra, 1, 40 + extra, stone.STEEL_DARK).rect(120, 0, 9, 1, stone.STEEL_LIGHT).rect(121, 1, 7, 6, stone.STEEL)
    bucket.rect(121, 3, 7, 1, stone.STEEL_DARK)
    below = f'<clipPath id="below"><path d="M{left} {ROOF + 4}H{right}V{bottom_edge}H{left}z"/></clipPath>'
    # A dwarf climbs down on one side, walks through the hallway and climbs down in the middle. On a ladder you see his back.
    start_x = FAR_RIGHT[0] + 3 if mirrored else LEFT + 3
    back = Grid().sprite(start_x, -10, stone.SMALL_DWARF, {**stone.DWARF_COLOURS, **dict.fromkeys("SWEN", stone.EMBER)})
    front = Grid().sprite(start_x, -10, stone.SMALL_DWARF, stone.DWARF_COLOURS, flip=mirrored)
    walk = (IN_CAGE if by_lift else 107) - start_x
    start = f"translate(0,{top_edge}px)" if shape else "none"
    css = (f".bucket{{transform:translate(0,{STRIP}px);animation:bucket 8s steps(38) infinite}}@keyframes bucket{{"
           f"0%{{transform:translate(0,{ROOF + 4}px)}}100%{{transform:translate(0,{bottom_edge}px)}}}}")
    if depth == 250:
        css += ambush_css(walk, top_edge, bottom_edge)
    elif mirrored:
        css = raid_css(start_x, start_x + walk, bottom_edge)  # no bucket here
    elif by_lift:  # nor here: once he is in the lift, ride() takes over
        css = (f".trip{{animation:trip 16s infinite}}@keyframes trip{{0%{{transform:{start};animation-timing-function:steps({FLOOR // 2})}}"
               f"{BOARD[0]}%{{transform:translate(0,{FLOOR}px);animation-timing-function:steps({walk // 2})}}"
               f"{BOARD[1]}%,100%{{transform:translate({walk}px,{FLOOR}px)}}}}" + shown("back", (0, BOARD[0])) + shown("front", BOARD))
    else:
        css += (f".trip{{animation:trip 16s infinite}}@keyframes trip{{0%{{transform:{start};animation-timing-function:steps({FLOOR // 2})}}"
                f"{WALK[0]}%{{transform:translate(0,{FLOOR}px);animation-timing-function:steps({abs(walk) // 2})}}"
                f"{WALK[1]}%{{transform:translate({walk}px,{FLOOR}px);animation-timing-function:steps({(bottom_edge + 10 - FLOOR) // 2})}}"
                f"100%{{transform:translate({walk}px,{bottom_edge + 10}px)}}}}"
                ".back{animation:back 16s steps(1) infinite}@keyframes back{0%,68%{opacity:1}22%{opacity:0}}"
                ".front{opacity:0;animation:front 16s steps(1) infinite}@keyframes front{0%,68%{opacity:0}22%{opacity:1}}")
    hoist = f'<g clip-path="url(#below)">{bucket.svg("bucket")}</g>' + winch.svg()
    if mirrored:  # the planks are in the way of a bucket
        below = hoist = ""
    if by_lift:
        below, (hoist, ride_css) = "", ride(bottom_edge)
        css += ride_css
    content = (below + g.svg() + lively + dark + hoist
               + stone.group(back.svg("back") + front.svg("front"), "trip"))
    if by_lift:
        chest, chest_css = treasure()
        content, css = content + chest, css + chest_css
    if shape:  # the part above the usual top edge has negative rows
        content = f'<g transform="translate(0 {extra})">{content}</g>'
    return stone.picture(
        stone.WIDTH, HEIGHT + 2 * extra, content,
        f"A ladder comes down into a hallway, and from there {'a lift' if by_lift else 'the shaft'} goes down to {depth} metres", css, seen)
