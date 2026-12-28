"""The map of a level: what has been dug, what turned up, and where to dig next."""

import random

from generators import stone
from generators.mine import dig, world
from generators.stone import Grid

TILE, LEFT, TOP = 14, 8, 25
HEIGHT = TOP + world.ROWS * TILE + 18

# Rock and rim colours of each level.
LOOKS = (
    ("#141A38", "#192148", "#0F142C", "#34407A"),
    ("#10282B", "#153437", "#0B1D20", "#2D6B66"),
    ("#241A3F", "#2D2150", "#1A1230", "#6A4FA8"),
    ("#321A1C", "#3F2123", "#241113", "#8A3F2A"),
)
ORE = "...aa... ..abbc.. .abbbcaa abbbbcbc bbbbccbc".split()
SPRITES = {
    world.COAL: (ORE, dict(a="#A9B2CC", b="#626B88", c="#3F4660")),
    world.IRON: (ORE, dict(a="#F0C3A4", b="#B9785A", c="#7A4A36")),
    world.GOLD: (ORE, dict(a=stone.GOLD_LIGHT, b=stone.GOLD, c=stone.GOLD_DARK)),
    world.GEM: ("..aaaa.. .aabbbc. aabbbbcc .abbbcc. ..abcc.. ...bc...".split(), dict(a=stone.TEAL_LIGHT, b=stone.TEAL, c=stone.TEAL_DARK)),
    world.RELIC: (".YYYYYY. YyyyyyyY WWWYYWWW WwwYYwwW WwwwwwwW .wwwwww.".split(),
                  dict(Y=stone.GOLD, y=stone.GOLD_DARK, W=stone.WOOD_LIGHT, w=stone.WOOD)),
    world.STAIRS: ("aaaaaaaa abbbbbbb aabbbbbb acabbbbb accabbbb acccabbb accccabb acccccab".split(),
                   dict(a=stone.STEEL_LIGHT, b=stone.HOLE, c=stone.STONE_LIGHT)),
    "mole": ("..GGGG.. .GGGGGG. .mEmmEm. mmmNNmmm mmmmmmmm .CC..CC.".split(),
             dict(G=stone.GOLD, m="#8C6A5D", E="#120D18", N="#F2A7A0", C="#F2C9A0")),
    "bat": ("b......b bb.bb.bb bbbbbbbb .bEbbEb. ...bb...".split(), dict(b="#8E7CC3", E=stone.GOLD_LIGHT)),
    "snail": ("...ccc.. ..cdddc. g.cdcdc. ggcccccg .ggggggg".split(), dict(c="#D08770", d="#8F4F3C", g="#A3BE8C")),
}
MUSHROOMS = "..aa.... .aaaa... aawaaa.. ..ss..aa ..ss.aaa ..ss..s.".split()
MUSHROOM_COLOURS = dict(a=stone.TEAL, w=stone.TEAL_LIGHT, s="#D8DEE9")
LEGEND = ((world.COAL, "coal"), (world.IRON, "iron"), (world.GOLD, "gold"), (world.GEM, "gems"), (world.RELIC, "relics"), (world.CREATURE, "locals"))
PRECIOUS = {world.GOLD, world.GEM, world.RELIC}


def corner(tile: world.Tile) -> tuple:
    return LEFT + tile[0] * TILE, TOP + tile[1] * TILE


def found(state: dict, number: int) -> dict:
    here = world.level(state["seed"], number)
    kinds = [here.kind(tile) for tile in dig.dug(state, number)]
    return {kind: kinds.count(kind) for kind in world.RICHES}


def label(state: dict, number: int) -> str:
    here, opened = world.level(state["seed"], number), dig.open_tiles(state, number)
    finds = ", ".join(f"{amount} {name}" for (kind, name) in LEGEND if (amount := found(state, number)[kind]))
    return (f"Map of level {number}, {here.name}: {len(opened)} of {world.COLUMNS * world.ROWS} tiles are open. "
            + (f"Found so far: {finds}. " if finds else "Nothing found yet. ")
            + (f"Numbered dig sites: {', '.join(map(world.label, dig.sites(state)))}." if number == len(state["levels"]) else "This level is finished."))


def draw(state: dict, number: int) -> str:
    here = world.level(state["seed"], number)
    opened, digs = dig.open_tiles(state, number), dig.dug(state, number)
    active = number == len(state["levels"])
    rng = random.Random(f"rock/{number}")
    rock, light, dark, rim = LOOKS[(number - 1) % len(LOOKS)]
    g = Grid().rect(0, 0, stone.WIDTH, HEIGHT, dark)

    # Name plate and coordinates.
    g.rect(0, 0, 240, 13, stone.STONE_DARK).rect(0, 12, 240, 1, stone.STONE_LIGHT)
    g.text(8, 3, f"Level {number}", stone.GOLD).text(8 + stone.text_width(f"Level {number}") + 7, 3, here.name, stone.TEXT)
    g.text(232, 3, f"{len(opened)}/{world.COLUMNS * world.ROWS}", stone.MUTED, 1, "end")
    for x in range(world.COLUMNS):
        g.text(LEFT + x * TILE + 7, 16, chr(65 + x), stone.MUTED, 1, "middle")
    for y in range(world.ROWS):
        # Ten needs both margins of the narrow gutter, so it drops the space between its digits.
        if y == 9:
            g.text(0, TOP + 4, " ", dark)
            g.rect(1, TOP + y * TILE + 4, 1, 7, stone.MUTED).rect(3, TOP + y * TILE + 4, 4, 7, stone.MUTED).rect(4, TOP + y * TILE + 5, 2, 5, dark)
        else:
            g.text(4, TOP + y * TILE + 4, str(y + 1), stone.MUTED, 1, "middle")

    for y in range(world.ROWS):
        for x in range(world.COLUMNS):
            left, top = corner((x, y))
            if (x, y) in opened:
                g.rect(left, top, TILE, TILE, stone.HOLE)
                if rng.random() < .6:
                    g.rect(left + rng.randrange(8), top + rng.randrange(1, 8), 4, 2, stone.WALL)
                continue
            g.rect(left, top, TILE, TILE, (rock, light)[(x * 7 + y * 3 + x * y) % 2])
            g.rect(left, top, 1, TILE, dark).rect(left, top + TILE - 1, TILE, 1, dark)
            for _ in range(4):
                g.rect(left + rng.randrange(2, 11), top + rng.randrange(1, 12), rng.choice((1, 2)), 1, dark)
    for x, y in sorted(opened):  # the rim where a tunnel meets rock
        left, top = corner((x, y))
        for (dx, dy), box in {(0, -1): (left, top, TILE, 1), (0, 1): (left, top + TILE - 1, TILE, 1), (-1, 0): (left, top, 1, TILE),
                              (1, 0): (left + TILE - 1, top, 1, TILE)}.items():
            if (x + dx, y + dy) not in opened and not (y + dy < 0 and (x, y) == here.start[0]):
                g.rect(*box, rim)
    for x, y in sorted(opened):  # ladders where a tunnel goes down
        if (x, y + 1) in opened and (x, y) not in here.contents.keys() - set(digs) or (x, y) == here.start[0]:
            left, top = corner((x, y))
            g.rect(left + 1, top + 2, 1, TILE + 6, stone.WOOD).rect(left + 5, top + 2, 1, TILE + 6, stone.WOOD)
            for rung in range(top + 4, top + TILE + 7, 3):
                g.rect(left + 2, rung, 3, 1, stone.WOOD_LIGHT)

    sparkles, last = "", digs[-1] if digs else here.start[1]
    for tile in sorted(opened):
        left, top = corner(tile)
        kind = here.kind(tile)
        if kind == world.ROCK:
            if tile not in here.start:
                g.rect(left + 8, top + 12, 3, 1, light).put(left + 9, top + 11, light)
            continue
        if kind == world.CAVERN:
            if (tile[0], tile[1] + 1) not in opened:
                g.sprite(left + 4, top + 7, MUSHROOMS, MUSHROOM_COLOURS)
            if (tile[0], tile[1] - 1) not in opened:
                g.rect(left + 4, top + 1, 2, 4, rim).rect(left + 9, top + 1, 1, 3, rim)
            continue
        rows, colours = SPRITES[dig.creature(state, number, tile) if kind == world.CREATURE else kind]
        g.sprite(left + 5, top + TILE - 1 - len(rows), rows, colours)
        if kind in PRECIOUS:
            sparkles += stone.twinkle(left + 9, top + 8, (tile[0] * 5 + tile[1] * 3) % 11 * .3)

    overlay, signs = "", Grid()
    if active:
        sites = dig.sites(state)
        for tile in dig.reachable(opened):  # something glitters behind the wall
            if here.kind(tile) in PRECIOUS:
                left, top = corner(tile)
                sparkles += stone.twinkle(left + 11, top + 2, (tile[0] * 3 + tile[1]) % 9 * .4, stone.GOLD_LIGHT)
        for i, tile in enumerate(sites, 1):
            left, top = corner(tile)
            signs.rect(left + 2, top + 1, 10, 11, stone.WOOD_DARK).rect(left + 2, top + 1, 10, 10, stone.EMBER).rect(left + 2, top + 1, 10, 1, stone.HOT)
            signs.text(left + 7, top + 3, str(i), "#FFFFFF", 1, "middle")
        left, top = corner(last)
        overlay = stone.glow(left + 4, top + 7, (24, .08), (15, .12)) + Grid().sprite(
            left - 1, top + TILE - 11, stone.SMALL_DWARF, stone.DWARF_COLOURS).svg("bob")

    # What turned up on this level.
    base = TOP + world.ROWS * TILE + 4
    g.rect(0, base - 2, 240, 16, stone.STONE_DARK).rect(0, base - 2, 240, 1, stone.STONE_LIGHT)
    for i, (kind, _) in enumerate(LEGEND):
        rows, colours = SPRITES["mole" if kind == world.CREATURE else kind]
        x = 14 + i * 38
        g.sprite(x, base + 9 - len(rows), rows, colours).text(x + 12, base + 2, str(found(state, number)[kind]), stone.TEXT)
    return stone.picture(stone.WIDTH, HEIGHT, g.svg() + sparkles + signs.svg("sites") + overlay, label(state, number))
