"""The shaft between two sections: a strip of rock with the depth on a sign and a bucket on its way down.

On top of the strip a piece of the floor above sticks out. The ladder of the banner comes down into it on the left, and
a hallway leads to the shaft in the middle, which goes further down. The image is see-through where the rest would be.
"""

import random

from generators import stone
from generators.art import gate, map as mine_map
from generators.mine import world
from generators.stone import Grid

HEIGHT, TILE = 52, 10
STRIP = 30  # where the full-width strip starts, below the piece that sticks out
ROOF, FLOOR = 10, 24  # of the hallway in that piece
LEFT, RIGHT = gate.SHAFT  # the same columns as in the banner, so the two line up
MIDDLE = (106, 134)  # the shaft that goes on down from the hallway, with room for a ladder and a bucket


def outline(rng: random.Random) -> Grid:
    """What can be seen: the whole strip, and on top of it blocks with a ragged right side and a few loose ones."""
    seen = Grid().rect(0, STRIP, stone.WIDTH, HEIGHT - STRIP, "seen")
    for row, end in enumerate((144, 154, 164)):
        y, end = row * TILE, end + rng.randrange(-4, 5)
        seen.rect(0, y, end, TILE, "seen")
        seen.rect(end, y + rng.randrange(1, 4), rng.randrange(2, 5), 5, "seen")
        size = rng.randrange(2, 5)
        seen.rect(end + rng.randrange(8, 14), y + rng.randrange(1, 6), size, size, "seen")
    right, bottom = stone.WIDTH - 1, HEIGHT - 1
    for x, y in ((0, 0), (1, 0), (0, 1)):  # the same corners as the other images
        del seen.pixels[(x, y)], seen.pixels[(x, bottom - y)], seen.pixels[(right - x, STRIP + y)], seen.pixels[(right - x, bottom - y)]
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
        worker = Grid().sprite(91, FLOOR - 10, stone.SMALL_DWARF, stone.DWARF_COLOURS)
        return stone.lantern(49, ROOF, chain=2) + stone.lantern(83, ROOF, chain=2) + worker.svg("bob")
    if depth == 250:  # damp and overgrown
        for x in (50, 74, 94):
            g.sprite(x, FLOOR - len(mine_map.MUSHROOMS), mine_map.MUSHROOMS, mine_map.MUSHROOM_COLOURS)
        put("snail", 62)
        return "".join(stone.glow(x, FLOOR - 4, (11, .10), (6, .12), colour=stone.TEAL) for x in (54, 78, 98))
    if depth == 400:  # a gem cave with its guard
        for x in (50, 70, 88, 96):
            put(world.GEM, x)
        rows, colours = mine_map.SPRITES["bat"]
        return (Grid().sprite(79, ROOF + 1, rows, colours).svg("bob") + stone.twinkle(53, FLOOR - 4, .3)
                + stone.twinkle(73, FLOOR - 4, 1.5) + stone.twinkle(91, FLOOR - 4, 2.6))
    # The deepest hallway: a relic, and somebody in the dark who keeps an eye on it.
    put(world.RELIC, 66)
    eyes = Grid().rect(140, 16, 2, 2, stone.HOT).rect(145, 16, 2, 2, stone.HOT)
    return stone.glow(70, FLOOR - 3, (11, .10), (6, .12)) + stone.twinkle(71, FLOOR - 6, .8) + eyes.svg("flicker")


def strip(depth: int) -> Grid:
    """The full-width strip, with the middle shaft, the sign and the ore."""
    height, (left, right) = HEIGHT - STRIP, MIDDLE
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, height, random.Random(f"shaft/{depth}"), TILE)
    g.rect(left, 0, right - left, height, stone.HOLE).rect(left - 1, 0, 1, height, stone.EDGE).rect(right, 0, 1, height, stone.EDGE)
    g.rect(140, 5, 46, 12, stone.WOOD_DARK).rect(141, 6, 44, 10, stone.WOOD).rect(135, 10, 5, 2, stone.WOOD_DARK)
    g.text(163, 8, f"-{depth} m", stone.TEXT, 1, "middle")
    rng = random.Random(f"ore/{depth}")
    for _ in range(5):
        g.nugget(rng.choice((rng.randrange(4, 96), rng.randrange(192, 232))), rng.randrange(2, 17), 4, 3, rng.choice((gate.GOLD, gate.GEM)))
    return g


def draw(depth: int) -> str:
    rng = random.Random(f"piece/{depth}")
    seen = outline(rng)
    g = stone.bricks(Grid(), 0, 0, 180, STRIP, rng, TILE)
    for (x, y), colour in strip(depth).pixels.items():
        g.put(x, STRIP + y, colour)
    # The ladder from above, the hallway, and the opening of the middle shaft in its floor.
    left, right = MIDDLE
    g.rect(LEFT, 0, RIGHT - LEFT, FLOOR, stone.HOLE).rect(LEFT - 1, 0, 1, FLOOR, stone.EDGE).rect(RIGHT, 0, 1, ROOF, stone.EDGE)
    for x in range(RIGHT, 180):
        roof = ROOF - (x // 7 % 3 == 0)
        g.rect(x, roof, 1, FLOOR - roof, stone.HOLE).put(x, roof - 1, stone.EDGE)
    g.rect(LEFT - 1, FLOOR, 181 - LEFT, 1, stone.STONE_LIGHT)
    g.rect(left, FLOOR, right - left, STRIP - FLOOR, stone.HOLE)
    g.rect(left - 1, FLOOR + 1, 1, STRIP - FLOOR - 1, stone.EDGE).rect(right, FLOOR + 1, 1, STRIP - FLOOR - 1, stone.EDGE)
    gate.ladder(g, 0, FLOOR, 1)
    top = FLOOR - 6  # the second ladder sticks out above the floor
    g.rect(108, top, 1, HEIGHT - top, stone.WOOD).rect(114, top, 1, HEIGHT - top, stone.WOOD)
    for y in range(top + 2, HEIGHT, 4):
        g.rect(109, y, 5, 1, stone.WOOD_LIGHT)
    for y in (5, 18):
        g.nugget(rng.randrange(4, 22), y, 4, 3, rng.choice((gate.GOLD, gate.GEM, gate.COAL)))
    lively = glimpse(g, depth)
    dark = "".join(f'<path fill="{stone.NIGHT}" opacity=".25" d="M{x} 0h{180 - x}v{STRIP}h-{180 - x}z"/>' for x in (138, 148))
    # The bucket hangs from a winch under the roof.
    winch = Grid().rect(119, ROOF, 11, 1, stone.WOOD_LIGHT).rect(122, ROOF + 1, 5, 3, stone.STEEL).rect(123, ROOF + 2, 3, 1, stone.STEEL_DARK)
    bucket = Grid().rect(124, -40, 1, 40, stone.STEEL_DARK).rect(120, 0, 9, 1, stone.STEEL_LIGHT).rect(121, 1, 7, 6, stone.STEEL)
    bucket.rect(121, 3, 7, 1, stone.STEEL_DARK)
    below = f'<clipPath id="below"><path d="M{left} {ROOF + 4}H{right}V{HEIGHT}H{left}z"/></clipPath>'
    # A dwarf climbs down on the left, walks through the hallway and climbs down in the middle. On a ladder you see his back.
    back = Grid().sprite(LEFT + 3, -10, stone.SMALL_DWARF, {**stone.DWARF_COLOURS, **dict.fromkeys("SWEN", stone.EMBER)})
    front = Grid().sprite(LEFT + 3, -10, stone.SMALL_DWARF, stone.DWARF_COLOURS)
    walk = 107 - LEFT - 3
    css = (f".bucket{{transform:translate(0,{STRIP}px);animation:bucket 8s steps(38) infinite}}@keyframes bucket{{"
           f"0%{{transform:translate(0,{ROOF + 4}px)}}100%{{transform:translate(0,{HEIGHT}px)}}}}"
           f".trip{{animation:trip 16s infinite}}@keyframes trip{{0%{{transform:none;animation-timing-function:steps({FLOOR // 2})}}"
           f"22%{{transform:translate(0,{FLOOR}px);animation-timing-function:steps({walk // 2})}}"
           f"68%{{transform:translate({walk}px,{FLOOR}px);animation-timing-function:steps({(HEIGHT + 10 - FLOOR) // 2})}}"
           f"100%{{transform:translate({walk}px,{HEIGHT + 10}px)}}}}"
           ".back{animation:back 16s steps(1) infinite}@keyframes back{0%,68%{opacity:1}22%{opacity:0}}"
           ".front{opacity:0;animation:front 16s steps(1) infinite}@keyframes front{0%,68%{opacity:0}22%{opacity:1}}")
    return stone.picture(
        stone.WIDTH, HEIGHT, below + g.svg() + lively + dark + f'<g clip-path="url(#below)">{bucket.svg("bucket")}</g>' + winch.svg()
        + stone.group(back.svg("back") + front.svg("front"), "trip"),
        f"A ladder comes down into a hallway, and from there the shaft goes down to {depth} metres", css, seen)
