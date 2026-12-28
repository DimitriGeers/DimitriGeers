"""Dimitri's finds as one long vein of ore: a lump per active month, with a dwarf at work where the newest one is."""

from __future__ import annotations

import random

from generators import stone
from generators.art import gate, shaft
from generators.mine import seam
from generators.stone import Grid

HEIGHT, LUMPS = 65, 25
HALL = (8, 22)  # roof and floor of the hallway that leads from the ladder to the right
ROOF, FLOOR, FACE = 30, 52, shaft.FAR_RIGHT[1]  # the tunnel with the vein: its top, its bottom and where the rock starts again
DOWN = shaft.FAR_RIGHT[0]  # the left side of the shaft from the hallway to the tunnel, and on to the next strip
LEFT, RIGHT, MINER = 8, 200, 210  # the vein, and the dwarf who hacks at its newest end
COAL = ("#8A93B0", "#4C5470", "#2B3046")
IRON = ("#F0C3A4", "#B9785A", "#7A4A36")
GEM = (stone.TEAL_LIGHT, stone.TEAL, stone.TEAL_DARK)
GOLD = (stone.GOLD_LIGHT, stone.GOLD, stone.GOLD_DARK)
GRADES = ((1, COAL, 2), (5, IRON, 3), (10, GOLD, 5), (20, GEM, 7))  # from this many contributions: ore, number of nuggets
PLACES = ((-2, 0), (1, 2), (0, -3), (-3, 4), (2, -5), (-3, -6), (1, 6))  # of the nuggets in a lump

# Tiny letters, 5 high, for the two ends of the vein.
TINY = {k: v.split("/") for k, v in {
    "0": "###/#.#/#.#/#.#/###", "1": ".#./##./.#./.#./###", "2": "###/..#/###/#../###", "3": "###/..#/.##/..#/###",
    "4": "#.#/#.#/###/..#/..#", "5": "###/#../###/..#/###", "6": "###/#../###/#.#/###", "7": "###/..#/..#/.#./.#.",
    "8": "###/#.#/###/#.#/###", "9": "###/#.#/###/..#/###", "N": "#..#/##.#/#.##/#..#/#..#", "O": "###/#.#/#.#/#.#/###",
    "W": "#...#/#...#/#.#.#/#.#.#/.#.#."}.items()}

# A natural 1 at the foot of the ladder that rolls down the hallway and ends up as a natural 20.
DIE = (  # on its flat side, and halfway to the next one
    ".....l..... ...lllrr... .lllrrrrrr. llrrrrrrrdd lrrrrrrrrrd lrrrrrrrrrd lrrrrrrrrrd ldrrrrrrrdd .ddrrrrrdd. ...ddddd...".split(),
    "..llllrrr.. .lllrrrrrr. llrrrrrrrrd lrrrrrrrrrd lrrrrrrrrrd lrrrrrrrrrd lrrrrrrrrrd lrrrrrrrrdd .drrrrrddd. ..ddddddd..".split())
DIE_COLOURS = dict(l="#B7A3EA", r="#7A5FC0", d="#46357A")
DIE_DIGITS = {k: v.split("/") for k, v in {  # 4 high, and only what the rolls below need
    "0": "###/#.#/#.#/###", "1": ".#/##/.#/.#", "2": "##./..#/.#./###", "4": "#.#/#.#/###/..#", "7": "###/..#/.#./.#."}.items()}
ROLLS = ("1", "12", "7", "14", "2", "17", "11", "4", "20")
DIE_FROM, DIE_TO = 119, 195  # where it starts and where it stops
DIE_START, DIE_STOP, DIE_STEPS = 12, 42, 24  # when, in percent of the 12 seconds, and in how many steps


def tiny(g: Grid, x: int, words: str) -> int:
    """Write below the tunnel from x on. Gives the x after the last letter."""
    for letter in words:
        g.sprite(x, FLOOR + 5, TINY[letter], {"#": stone.MUTED})
        x += len(TINY[letter][0]) + 1
    return x - 1


def label(history: list) -> str:
    return f"A ladder and a hallway lead to a tunnel where a dwarf digs along a long vein of coal, iron, gold and gems, everything Dimitri found on GitHub: {seam.summary(history)}"


def draw_miner() -> str:
    """The miner of the banner again, facing left: pick over his shoulder, then its point in the ore."""
    down_by, skin, sleeve = FLOOR - gate.DEEP, stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    up, down = Grid(), Grid()
    for g, handle, head in ((up, gate.UP_HANDLE, gate.UP_HEAD), (down, gate.DOWN_HANDLE, gate.DOWN_HEAD)):
        for points, colour in ((handle, stone.WOOD_LIGHT), (head, stone.STEEL_LIGHT)):
            for x, y in points:
                g.put(MINER + x, y + down_by, colour)
        g.sprite(MINER, FLOOR - 10, stone.SMALL_DWARF, stone.DWARF_COLOURS)
    up.rect(MINER + 7, 135 + down_by, 1, 2, sleeve).rect(MINER + 7, 133 + down_by, 2, 2, skin)
    down.rect(MINER + 7, 136 + down_by, 2, 2, sleeve).rect(MINER + 9, 136 + down_by, 2, 2, skin)
    down.put(MINER + 17, 131 + down_by, stone.HOT).put(MINER + 15, 129 + down_by, stone.GOLD_LIGHT)
    for g in (up, down):
        g.pixels = {(2 * MINER + 7 - x, y): colour for (x, y), colour in g.pixels.items()}
    return up.svg("first") + down.svg("second")


def draw_way_in(g: Grid) -> None:
    """The ladder from the strip above, the hallway to the right, and the ladder down to the vein and the next strip."""
    (left, right), (roof, floor) = shaft.MIDDLE, HALL
    g.rect(left, 0, right - left, floor, stone.HOLE).rect(left - 1, 0, 1, floor, stone.EDGE).rect(right, 0, 1, roof, stone.EDGE)
    for x in range(right, FACE):
        top = roof - (x // 7 % 3 == 0)
        g.rect(x, top, 1, floor - top, stone.HOLE).put(x, top - 1, stone.EDGE)
    g.rect(left - 1, floor, DOWN - left + 1, 1, stone.STONE_LIGHT)
    g.rect(DOWN, FLOOR, FACE - DOWN, HEIGHT - FLOOR, stone.HOLE).rect(DOWN - 1, FLOOR, 1, HEIGHT - FLOOR, stone.EDGE)
    g.rect(DOWN, floor, FACE - DOWN, ROOF + 2 - floor, stone.HOLE).rect(DOWN - 1, floor + 1, 1, ROOF - floor - 1, stone.EDGE)
    g.rect(FACE, roof - 1, 1, HEIGHT - roof + 1, stone.EDGE)
    g.rect(left + 2, 0, 1, floor, stone.WOOD).rect(left + 8, 0, 1, floor, stone.WOOD)
    for y in range(1, floor, 4):
        g.rect(left + 3, y, 5, 1, stone.WOOD_LIGHT)
    gate.ladder(g, floor - 6, HEIGHT, floor - 4, DOWN + 2)


def draw_die() -> tuple[str, str]:
    """The rolling die and its styles. Without animation it lies still on its 20."""
    faces, css, turn = "", "", (DIE_STOP - DIE_START) / (len(ROLLS) - 1)
    for i, number in enumerate(ROLLS):
        g, last = Grid(), i == len(ROLLS) - 1
        g.sprite(DIE_TO, HALL[1] - 10, DIE[i % 2], DIE_COLOURS)
        x = DIE_TO + (12 - sum(len(DIE_DIGITS[digit][0]) + 1 for digit in number)) // 2
        for digit in number:
            g.sprite(x, HALL[1] - 7, DIE_DIGITS[digit], {"#": "#FFFFFF"})
            x += len(DIE_DIGITS[digit][0]) + 1
        faces += g.svg(f"roll{i}")
        start, end = DIE_START + (i - 1) * turn, DIE_START + i * turn
        frames = ("0%{opacity:0}" if i else "") + f"{start if i else 0:g}%{{opacity:1}}" + ("" if last else f"{end:g}%,100%{{opacity:0}}")
        css += f".roll{i}{{opacity:{int(last)};animation:roll{i} 12s steps(1) infinite}}@keyframes roll{i}{{{frames}}}"
    path = f"0%{{transform:translate({DIE_FROM - DIE_TO}px,0)}}"
    for step in range(1, DIE_STEPS + 1):
        done = step / DIE_STEPS
        away = round((DIE_FROM - DIE_TO) * (1 - done) ** 2)  # slower and slower
        hop = round((0, 2, 1)[step % 3] * (1 - done))
        path += f"{DIE_START + (DIE_STOP - DIE_START) * done:g}%{{transform:translate({away}px,{-hop}px)}}"
    css += f".die{{animation:die 12s steps(1) infinite}}@keyframes die{{{path}97%,100%{{transform:none;opacity:0}}}}"
    css += f".crit{{opacity:0;animation:crit 12s steps(1) infinite}}@keyframes crit{{0%,{DIE_STOP + 6}%{{opacity:0}}{DIE_STOP}%{{opacity:1}}}}"
    sparks = Grid()
    for x, y in ((-3, 3), (12, 1), (13, 7), (5, -2)):
        sparks.put(DIE_TO + x, HALL[1] - 10 + y, stone.GOLD_LIGHT)
    return stone.group(faces, "die") + sparks.svg("crit"), css


def draw(history: list) -> str:
    rng = random.Random("seam")
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, HEIGHT, rng)
    roof = ROOF
    for x in range(FACE):
        roof = max(ROOF - 1, min(ROOF + 1, roof + rng.choice((-1, 0, 0, 0, 0, 1))))
        g.rect(x, roof, 1, FLOOR - roof, stone.WALL).put(x, roof - 1, stone.EDGE).put(x, FLOOR, stone.EDGE)
        if x % 9 == 4:
            g.rect(x, roof + 3 + x * 7 % 16, 2, 1, stone.STONE)
    draw_way_in(g)
    shown, sparkles, line = history[-LUMPS:], "", FLOOR - 11
    for i, row in enumerate(shown):
        x = LEFT + round((RIGHT - LEFT) * (i + .5) / len(shown))
        line = max(FLOOR - 13, min(FLOOR - 10, line + rng.choice((-1, 0, 1))))
        ore, amount = [(ore, amount) for least, ore, amount in GRADES if row["count"] >= least][-1]
        for dx, dy in PLACES[:amount]:
            g.nugget(x + dx - 1, line + dy - 1, 4, 3, ore)
        if ore in (GOLD, GEM):
            sparkles += stone.twinkle(x + 1, line - 3, i % 7 * .5)
    if shown:
        tiny(g, LEFT, shown[0]["month"][:4])
    tiny(g, DOWN - 4 - tiny(Grid(), 0, "NOW"), "NOW")
    die, css = draw_die()
    lanterns = stone.lantern(168, HALL[0], chain=1) + stone.lantern(217, ROOF, chain=1)
    return stone.picture(stone.WIDTH, HEIGHT, g.svg() + sparkles + lanterns + die + draw_miner(), label(history), css)
