"""The banner: the gate in the mountain and the mine below it. More lanterns burn as more tiles are dug."""

import math
import random

from generators import stone
from generators.stone import Grid

WIDTH, HEIGHT = stone.WIDTH, 150
SNOWLINE, FLOOR, DEEP = 88, 100, 141  # where the snow starts, where the rock starts, the floor of the mine
SHAFT = (30, 43)  # left and right side; the shafts further down the page use the same columns
# Place of each lantern and the digs it needs: first the path to the gate, then down into the mine.
LANTERNS = {(84, 70): 1, (155, 70): 5, (58, 70): 10, (181, 70): 25, (62, 119): 50, (104, 119): 100, (146, 119): 200, (188, 119): 400}
CARVED = "#2B3564"
CARVINGS = {key: rows.split("/") for key, rows in {
    "U": "..#../.###./#.#.#/..#../..#..", "D": "..#../..#../#.#.#/.###./..#..", "L": "..#../.#.../#####/.#.../..#..",
    "R": "..#../...#./#####/...#./..#..", "B": "####./#...#/####./#...#/####.", "A": ".###./#...#/#####/#...#/#...#"}.items()}
PAPER_HAT = "l...l...l lb.lbb.bb lb.lbb.bb lbbbbbbbb lbbbbbbbb lbbbbbbbb ddddddddd".split()
PICK_HEAD = "....llllll.... ..llssssssll.. .lss.dssd.ssl. ls...dssd...sl l............l".split()
MINER = 197  # his left side; the pixels of his pick are counted from there
UP_HANDLE = ((8, 134), (7, 133), (7, 132), (7, 131), (6, 130), (6, 129), (6, 128), (5, 127), (5, 126))
UP_HEAD = ((9, 126), (8, 125), (7, 124), (6, 124), (5, 124), (4, 125), (5, 125), (6, 125), (3, 125), (2, 126), (1, 127), (1, 128))
DOWN_HANDLE = ((9, 138), (10, 137), (10, 136), (11, 135), (11, 134), (12, 133), (12, 132))
DOWN_HEAD = ((9, 132), (10, 131), (11, 130), (12, 130), (13, 130), (11, 131), (12, 131), (13, 131), (14, 131), (15, 132), (16, 133))
SKY = ("#070B22", "#0B1130", "#11183F", "#19204E", "#242A5E", "#33356C", "#484177")
IRON = ("#E0A184", "#B5654A", "#7A3E30")
GEM = (stone.TEAL_LIGHT, stone.TEAL, stone.TEAL_DARK)
COAL = ("#8088A0", "#3E4358", "#23263A")
GOLD = (stone.GOLD_LIGHT, stone.GOLD, stone.GOLD_DARK)
LABEL = ("A dwarf at a glowing gate in a snowy mountain at night. Below the snow the mine lies open, "
         "with a ladder, a cart on rails and a miner at work")


def disc(g: Grid, cx: int, cy: int, r: int, colour: str) -> None:
    for x in range(cx - r, cx + r + 1):
        for y in range(cy - r, cy + r + 1):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + r * .6:
                g.put(x, y, colour)


def draw_sky(rng: random.Random) -> Grid:
    g, band = Grid(), 11
    for i, colour in enumerate(SKY):
        g.rect(0, i * band, WIDTH, band if i < len(SKY) - 1 else SNOWLINE - i * band + 4, colour)
        if i:
            for x in range(0, WIDTH, 2):
                g.put(x, i * band - 1, colour)
    for _ in range(80):
        g.put(rng.randrange(WIDTH), rng.randrange(44), rng.choice(("#5866A8", "#8A97C8", "#FFFFFF")))
    disc(g, 204, 17, 9, "#F4EBD0")
    for x, y, r in ((201, 14, 2), (207, 20, 2), (200, 21, 1)):
        disc(g, x, y, r, "#D9CDB4")
    return g


def mountain(g: Grid, rng: random.Random, px: int, py: int, slope: float, snow: int, colours: tuple) -> None:
    """One peak, lit from the left, with a ragged cap of snow."""
    rock, shade, bright, dull = colours
    jag = 0
    for x in range(WIDTH):
        jag = max(-1, min(1, jag + rng.choice((-1, 0, 0, 1))))
        top = int(py + abs(x - px) * slope) + (jag if x != px else 0)
        cap = snow - (top - py) // 3 + x % 3
        for y in range(top, SNOWLINE + 4):
            right = x > px + (y - py) // 5
            g.put(x, y, (dull if right else bright) if y - top < cap else shade if right else rock)


def draw_gate() -> Grid:
    g, cx, spring = Grid(), 120, 65

    def arch(r: int, colour: str) -> None:
        for x in range(cx - r, cx + r):
            top = spring - int(math.sqrt(r * r - (x - cx + .5) ** 2))
            g.rect(x, top, 1, SNOWLINE + 1 - top, colour)

    arch(27, "#5A6594")
    arch(26, "#3E4870")
    for k in range(8):  # joints between the stones
        for r in range(20, 26):
            a = math.pi * k / 7
            g.put(int(cx - .5 + math.cos(a) * r), int(spring - math.sin(a) * r), stone.STONE_DARK)
    for y in (72, 79, 86):
        g.rect(cx - 26, y, 6, 1, stone.STONE_DARK).rect(cx + 20, y, 6, 1, stone.STONE_DARK)
    for r, colour in ((20, "#1A0E1C"), (17, "#3A1810"), (14, "#6B2A08"), (11, "#A9420A"), (8, stone.EMBER), (5, stone.GLOW), (3, "#FFE3A6")):
        arch(r, colour)
    # Six studs around the arch: the answer to everything, in binary.
    for i, bit in enumerate(f"{42:b}"):
        a = math.pi * (6.5 - i) / 7
        x, y = round(cx - 1 + math.cos(a) * 23), round(spring - 1 - math.sin(a) * 23)
        g.rect(x, y, 2, 2, stone.RUNE if bit == "1" else stone.STONE_DARK)
    return g


def draw_ground(rng: random.Random) -> Grid:
    g = Grid()
    for x in range(WIDTH):
        top = SNOWLINE + (0 if 90 <= x < 150 else round(math.sin(x / 15) * 1.2))
        g.rect(x, top, 1, FLOOR - top, "#8E9AC8").put(x, top, "#D5DDF5")
    for y in range(SNOWLINE + 1, FLOOR):
        half = 19 + (y - SNOWLINE) * 2
        g.rect(120 - half, y, 2 * half, 1, "#B08A98").rect(120 - half // 3, y, 2 * (half // 3), 1, "#D9A27A")
    for _ in range(40):
        g.put(rng.randrange(WIDTH), rng.randrange(SNOWLINE + 3, FLOOR), "#AEB9E0")
    return g


def pine(g: Grid, cx: int, base: int, h: int) -> None:
    g.rect(cx - 1, base - 3, 2, 3, stone.WOOD_DARK)
    for i in range(h):
        half, y = 1 + i % 6 + i // 4, base - 3 - h + i
        g.rect(cx - half, y, half, 1, "#1F4A55").rect(cx, y, half, 1, "#12303F")
        if i % 6 == 0 or i < 2:
            g.rect(cx - half, y, half + 1, 1, "#D5DDF5")


def ladder(g: Grid, top: int, bottom: int, first_rung: int, x: int = SHAFT[0] + 2) -> None:
    g.rect(x, top, 1, bottom - top, stone.WOOD_LIGHT).rect(x + 8, top, 1, bottom - top, stone.WOOD)
    for y in range(first_rung, bottom, 4):
        g.rect(x + 1, y, 7, 1, stone.WOOD_LIGHT)


def draw_mine(rng: random.Random) -> Grid:
    g = stone.bricks(Grid(), 0, FLOOR, WIDTH, HEIGHT - FLOOR, rng)
    for x in range(WIDTH):  # snow and frozen earth on top of the rock
        g.rect(x, FLOOR, 1, 2 + (x * 7 % 5 > 2), "#4A5490")
    # The gallery with its ragged roof, and the shaft that leads down to it.
    for x in range(22, 214):
        roof = 118 + (x // 3 * 5 % 4 == 0) - (x // 7 % 3 == 0)
        g.rect(x, roof, 1, DEEP - roof, stone.HOLE).put(x, roof - 1, stone.EDGE)
    g.rect(30, SNOWLINE + 6, 13, 30, stone.HOLE).rect(29, FLOOR, 1, 17, stone.EDGE).rect(43, FLOOR, 1, 17, stone.EDGE)
    g.rect(28, SNOWLINE + 5, 17, 2, stone.WOOD_LIGHT).rect(28, SNOWLINE + 7, 2, 5, stone.WOOD).rect(43, SNOWLINE + 7, 2, 5, stone.WOOD_DARK)
    # Timber, floor and rails.
    for x in (50, 92, 134, 176):
        g.rect(x, 120, 3, DEEP - 120, stone.WOOD).rect(x + 2, 120, 1, DEEP - 120, stone.WOOD_DARK).rect(x - 4, 118, 11, 2, stone.WOOD_LIGHT)
    g.rect(22, DEEP, 192, 1, stone.STONE_LIGHT)
    # The shaft goes on through the floor, to the rest of the page.
    g.rect(30, DEEP, 13, HEIGHT - DEEP, stone.HOLE).rect(29, DEEP, 1, HEIGHT - DEEP, stone.EDGE).rect(43, DEEP, 1, HEIGHT - DEEP, stone.EDGE)
    ladder(g, SNOWLINE + 1, HEIGHT, SNOWLINE + 3)
    for x in range(56, 176, 6):
        g.rect(x, DEEP - 1, 3, 1, stone.WOOD)
    g.rect(54, DEEP - 2, 122, 1, stone.STEEL_DARK)
    # Riches in the rock.
    for x, y, w, ore in ((10, 108, 5, GOLD), (14, 111, 4, GOLD), (8, 128, 4, GEM), (12, 131, 3, GEM), (62, 107, 4, COAL), (67, 109, 5, COAL),
                         (88, 110, 3, GEM), (112, 108, 5, GOLD), (118, 110, 4, GOLD), (116, 105, 3, GOLD), (152, 107, 4, COAL),
                         (157, 110, 4, COAL), (222, 107, 4, GEM), (226, 110, 5, GEM), (221, 143, 5, GOLD), (227, 141, 4, GOLD)):
        g.nugget(x, y, w, 3, ore)
    for x, y, w in ((212, 122, 6), (210, 126, 8), (213, 130, 7), (211, 134, 6), (208, 138, 8)):  # the vein being mined
        g.nugget(x, y, w, 3, IRON)
    # A very old cheat code, scratched into the rock.
    for i, sign in enumerate("UUDDLRLRBA"):
        g.sprite(64 + i * 11, 144, CARVINGS[sign], {"#": CARVED})
    # Somebody dropped a paper hat behind the ladder. Do not ask what it is worth.
    return g.sprite(21, DEEP - 7, PAPER_HAT, dict(l="#9CC8FF", b="#3F86F0", d="#2459B8"))


def draw_cart() -> Grid:
    g = Grid()
    for x, y, ore in ((3, 0, GOLD), (8, 1, COAL), (12, 0, GEM), (1, 2, COAL), (6, 2, GOLD), (11, 2, GOLD), (15, 2, COAL)):
        g.nugget(x, y, 4, 3, ore)
    for i, inset in enumerate((0, 0, 1, 1, 2, 2)):
        g.rect(inset, 5 + i, 20 - 2 * inset, 1, stone.STEEL if i == 0 else stone.STEEL_DARK)
    for x in (4, 13):
        g.rect(x, 11, 3, 3, stone.STEEL).put(x + 1, 12, stone.ROCK_DARK)
    return g


def draw(digs: int) -> str:
    rng = random.Random("gate")
    far, near = Grid(), Grid()
    for px, py, slope in ((18, 38, .7), (228, 36, .7), (64, 30, .65), (176, 31, .62)):
        mountain(far, rng, px, py, slope, 7, ("#343767", "#2A2D58", "#A9AFD8", "#8189BC"))
    for px, py, slope in ((80, 38, .75), (162, 36, .75), (120, 9, .72)):
        mountain(near, rng, px, py, slope, 13, ("#242A52", "#181D3D", "#EEF2FF", "#B7C2E2"))
    trees = Grid()
    for x, base, h in ((22, 91, 24), (8, 96, 34), (214, 92, 22), (232, 97, 36), (199, 95, 15)):
        pine(trees, x, base, h)

    posts = Grid()
    for x, y in LANTERNS:
        if y < SNOWLINE:  # out in the snow a lantern hangs from a post
            posts.rect(x + 4, y - 1, 1, SNOWLINE + 3 - y, stone.WOOD).rect(x, y - 1, 5, 1, stone.WOOD_LIGHT)
    above = "".join(stone.lantern(x, y, digs >= need) for (x, y), need in LANTERNS.items() if y < SNOWLINE)
    below = "".join(stone.lantern(x, y, digs >= need) for (x, y), need in LANTERNS.items() if y > SNOWLINE)

    # The dwarf leans on his pick: a curved head, a sturdy handle and a hand around it.
    skin, sleeve = stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    dwarf = Grid().dwarf(98, 78)
    del dwarf.pixels[(112, 91)]  # the hand that hangs down in the usual pose
    dwarf.rect(118, 77, 1, 19, stone.WOOD_LIGHT).rect(119, 77, 1, 19, stone.WOOD_DARK)
    dwarf.sprite(112, 74, PICK_HEAD, dict(l=stone.STEEL_LIGHT, s=stone.STEEL, d=stone.STEEL_DARK))
    dwarf.rect(112, 87, 5, 3, sleeve).rect(112, 90, 1, 1, stone.DWARF_COLOURS["t"]).rect(117, 87, 4, 3, skin)
    # The miner at the vein: pick over his shoulder, then its point in the rock.
    up, down = Grid(), Grid()
    for g, handle, head in ((up, UP_HANDLE, UP_HEAD), (down, DOWN_HANDLE, DOWN_HEAD)):
        for x, y in handle:
            g.put(MINER + x, y, stone.WOOD_LIGHT)
        for x, y in head:
            g.put(MINER + x, y, stone.STEEL_LIGHT)
        g.sprite(MINER, DEEP - 10, stone.SMALL_DWARF, stone.DWARF_COLOURS)
    up.rect(MINER + 7, 135, 1, 2, sleeve).rect(MINER + 7, 133, 2, 2, skin)
    down.rect(MINER + 7, 136, 2, 2, sleeve).rect(MINER + 9, 136, 2, 2, skin)
    down.put(MINER + 17, 131, stone.HOT).put(MINER + 15, 129, stone.GOLD_LIGHT).put(MINER + 16, 135, stone.HOT)
    # What a rock of iron is worth to a miner who counts.
    reward = Grid().text(200, 109, "+35 XP", stone.NIGHT, 1, "middle").text(199, 108, "+35 XP", stone.GOLD_LIGHT, 1, "middle")

    snow = "".join(
        Grid().put(rng.randrange(WIDTH), -2, "#FFFFFF").svg("snow", f"animation-delay:-{rng.random() * 14:.1f}s") for _ in range(30))
    css = (".snow{animation:snow 14s linear infinite}@keyframes snow{0%{transform:none;opacity:.9}100%{transform:translate(-14px,98px);opacity:.3}}"
           ".cart{animation:cart 16s steps(74) infinite alternate}@keyframes cart{0%,8%{transform:translate(58px,126px)}92%,100%{transform:translate(152px,126px)}}"
           ".reward{opacity:0;animation:reward 12s steps(1) infinite}@keyframes reward{0%,64%,100%{opacity:0;transform:none}"
           "50%{opacity:1;transform:none}53%{opacity:1;transform:translate(0,-1px)}56%{opacity:1;transform:translate(0,-2px)}"
           "60%{opacity:.5;transform:translate(0,-3px)}}")
    fire = stone.glow(120, 80, (34, .07), (24, .08), (14, .10), colour=stone.LAVA)
    return stone.picture(
        WIDTH, HEIGHT, draw_sky(rng).svg() + far.svg() + near.svg() + draw_gate().svg() + draw_ground(rng).svg() + fire + trees.svg()
        + posts.svg() + above + dwarf.svg() + snow + draw_mine(rng).svg() + below
        + stone.group(draw_cart().svg(), "cart", "transform:translate(108px,126px)") + up.svg("first") + down.svg("second")
        + stone.twinkle(12, 109, .4) + stone.twinkle(114, 109, 2.1) + stone.twinkle(228, 111, 1.3) + reward.svg("reward"), LABEL, css)
