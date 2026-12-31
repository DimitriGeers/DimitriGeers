"""The mead hall: the people Dimitri builds with, below the banners of his organizations.

The ladder from the seam comes down on the right and goes on to the strip at -400 m, so the hall fits in between.
To give somebody a seat, add their colours to GUESTS. To hang up another banner, add it to BANNERS.
"""

from __future__ import annotations

import random

from generators import stone
from generators.art import gate, heart, shaft
from generators.stone import Grid

HEIGHT, ROOF, FLOOR = 88, 24, 80
DOWN, FACE = shaft.FAR_RIGHT  # the ladder shaft on the right
POST = 215  # the timber between the hall and the ladder
TABLE = (66, 188, FLOOR - 13)  # left, right and top
HOST = 72  # where Dimitri stands behind the table
BENCH = 8  # everybody behind the table stands on something this high, or a dwarf cannot look over it
SEATS = (100, 126, 152)  # the chairs beside him
GUESTS: tuple = ()  # colours per guest, on top of stone.DWARF_COLOURS, from the left. A chair without a guest stays empty
BARD, STAGE = 36, 3  # where Marie-Lynne plays, and how high her stage is

# No beard and no helmet: long wavy hair that gets lighter at the ends, and a black top. She is as tall as a dwarf with his helmet.
BARD_SPRITE = """
.....HHHHHH.....
...HHIIHHHHHH...
..HHIIHHHHHHHH..
..HHIHHHHHIHHH..
.HHHHSSSSSSHHHH.
.HHHSSSSSSSSHHH.
.HHSbbSSSSbbSHH.
.HHSWESSSSWESHH.
.HHSEESSSSEESHH.
.HHSSSSNNSSSSHH.
.HHSCSSSSSSCSHH.
.IHHSSSMMSSSHHI.
.IIHHSSSSSSHHII.
.LIIHHSSSSHHIIL.
.LLIKKKSSKKKILL.
..LLKKKKKKKKLL..
.KKKKKKKKKKKKKK.
.KKKKKKKKKKKKKK.
.SSKKKKKKKKKKSS.
...GGGGGGGGGG...
...PPPPPPPPPP...
..PPPPpPPpPPPP..
..PPPPpPPpPPPP..
...BBBB..BBBB...
...BBBB..BBBB...
""".split()
BARD_COLOURS = dict(H="#6B3F2A", I="#96603C", L="#D9A066", S="#F6C7A4", b="#5A3524", W="#FFFFFF", E="#1B1B2F", N="#E09A80", C="#EE9C8C", M="#B8434A",
                    K="#23243A", G=stone.TEAL, P="#5B3F8F", p="#46307A", B="#3B2618")
LUTE = """
...........w
..........wd
.........w..
........w...
.ooo...w....
ooooo.w.....
oodooo......
ooddoo......
.ooooo......
..ooo.......
""".split()
LUTE_COLOURS = dict(o="#D08A45", d="#55331A", w=stone.WOOD)
NOTE = "..## ..#. ..#. ###. ###.".split()
NOTES = ((57, 58, 0), (61, 52, 1.6), (54, 47, 3.2))  # where a note starts, and its delay

# The emblems of the organizations.
CHICK = """
.....yyyy.....
...yyYYYYyy...
..yYYYYYYYYy..
.yYeeYYYYeeYy.
.yYewYooYweYy.
.oYeeYooYeeYo.
.oYYYYYYYYYYo.
oooYYYYYYYYooo
poooYYYYYYooop
pooooYYYYoooop
.pooooooooooop
..pppppppppp..
...oo....oo...
""".split()
ARROWS = """
..vv..........tt..
.vv....b.......tt.
.vv...bb.......tt.
vv...bbbbbbb....tt
bb..bbbbbbbbb...tt
bb...bbbbbbbbb..tt
bb....bb...bbb..tt
bb.....b....bb..tt
bb..rr....r.....cc
bb..rrr...rr....cc
bb..rrrrrrrrr...cc
bb...rrrrrrrrr..cc
bb....rrrrrrr...cc
.bb.......rr...cc.
.bb.......r....cc.
..bb..........cc..
""".split()
# Per banner: its left side, the cloth, the trim, the emblem and the colours of the emblem.
BANNERS = (
    (97, "#35185C", "#E0418E", CHICK, dict(Y="#FFD84A", y="#FFB03A", o="#FF7A4D", p="#D83A86", e="#1B1B2F", w="#FFFFFF")),  # ByteBuddies
    (145, "#323846", "#4A9FD8", ARROWS, dict(v="#7B2D83", b="#4A9FD8", r="#F04A50", t="#8ED3DC", c="#2F8FC4")),  # Switchfully
)
BANNER_WIDTH = 24
FLAMES = (((4, 3), (6, 4), (9, 6), (10, 8), (12, 10), (12, 12), (12, 12)), ((7, 2), (6, 3), (5, 6), (8, 8), (10, 10), (12, 12), (12, 12)))
LABEL = ("A mead hall in the mine, with a ladder beside it. Marie-Lynne plays the lute on a small stage, and Dimitri raises his mug to her from behind "
         "a long table. The chairs beside him are still free. On the wall hang the banners of ByteBuddies, a bright chick, and Switchfully, two arrows that trade places")


def room() -> Grid:
    """The rock, the timbered hall with its plank wall, and the ladder shaft on the right."""
    g = stone.bricks(Grid(), 0, 0, stone.WIDTH, HEIGHT, random.Random("hall"))
    g.rect(DOWN, 0, FACE - DOWN, HEIGHT, stone.HOLE).rect(DOWN - 1, 0, 1, HEIGHT, stone.EDGE).rect(FACE, 0, 1, HEIGHT, stone.EDGE)
    for x in range(4, DOWN):
        g.rect(x, ROOF, 1, FLOOR - ROOF, stone.ROCK_DARK if x % 9 == 0 else stone.WALL).put(x, ROOF - 1, stone.EDGE)
    g.rect(3, ROOF, 1, FLOOR - ROOF, stone.EDGE).rect(POST + 3, ROOF + 2, DOWN - POST - 3, FLOOR - ROOF - 2, stone.HOLE)
    g.rect(4, FLOOR, DOWN - 4, 1, stone.STONE_LIGHT)
    for x in (4, 62, 189, POST):
        g.rect(x, ROOF, 3, FLOOR - ROOF, stone.WOOD).rect(x + 2, ROOF, 1, FLOOR - ROOF, stone.WOOD_DARK)
    for i in range(8):  # braces below the beam
        for x in (7 + i, 61 - i, 65 + i, 188 - i, 192 + i, POST - 1 - i):
            g.rect(x, ROOF + 2, 1, 8 - i, stone.WOOD_DARK if i == 7 else stone.WOOD)
    g.rect(4, ROOF, DOWN - 4, 2, stone.WOOD_LIGHT)
    gate.ladder(g, 0, HEIGHT, 1, DOWN + 2)
    stone.sign(g, 99, 5, 66, "Mead hall", ROOF)
    for x, y, ore in ((12, 7, gate.GEM), (31, 14, gate.GOLD), (68, 6, gate.COAL), (82, 15, gate.GEM), (183, 8, gate.GOLD), (204, 15, gate.GEM),
                      (20, 83, gate.GOLD), (88, 83, gate.GEM), (142, 83, gate.COAL), (196, 83, gate.GOLD)):
        g.nugget(x, y, 4, 3, ore)
    return g


def banner(g: Grid, x: int, cloth: str, trim: str, emblem: list, colours: dict) -> None:
    """A banner with two tails, on a rod below the beam."""
    top, height = ROOF + 3, 20
    g.rect(x - 1, top, BANNER_WIDTH + 2, 1, stone.GOLD).put(x - 2, top, stone.GOLD_LIGHT).put(x + BANNER_WIDTH + 1, top, stone.GOLD_DARK)
    for i in range(BANNER_WIDTH):
        tail = height + 4 - min(i, BANNER_WIDTH - 1 - i) // 3
        side = i in (0, BANNER_WIDTH - 1)
        g.rect(x + i, top + 1, 1, tail, trim if side else cloth).rect(x + i, top + tail, 1, 1, trim)
    g.rect(x, top + 1, BANNER_WIDTH, 1, trim)
    g.sprite(x + (BANNER_WIDTH - len(emblem[0])) // 2, top + 2 + (18 - len(emblem)) // 2, emblem, colours)


def trophies(g: Grid) -> None:
    """A shield on two crossed axes above Dimitri, and the horns of something that was a lot bigger than he is."""
    x, y = 80, 36  # the middle of the shield
    for i in range(-9, 10):
        g.put(x + i, y + i, stone.WOOD_LIGHT).put(x - i, y + i, stone.WOOD_LIGHT)
    for side in (-1, 1):
        for dx, dy, h in ((6, -8, 4), (7, -9, 6), (8, -9, 6), (9, -9, 5)):
            g.rect(x + side * dx, y + dy, 1, h, stone.STEEL_LIGHT if dx > 7 else stone.STEEL)
    gate.disc(g, x, y, 6, stone.STEEL_DARK)
    gate.disc(g, x, y, 5, "#8E2F2F")
    g.rect(x, y - 5, 1, 11, stone.GOLD).rect(x - 5, y, 11, 1, stone.GOLD)
    gate.disc(g, x, y, 1, stone.GOLD_LIGHT)
    x, y, bone = 179, 40, "#E9D3A8"
    g.rect(x - 3, y - 2, 7, 6, stone.WOOD).rect(x - 2, y + 4, 5, 1, stone.WOOD).rect(x - 3, y - 2, 7, 1, stone.WOOD_LIGHT)
    for side in (-1, 1):
        for dx, dy, h in ((1, -1, 2), (2, -1, 2), (3, -2, 2), (4, -3, 2), (5, -4, 2), (6, -7, 4), (7, -9, 3), (4, -6, 3), (3, -8, 2)):
            g.rect(x + side * dx, y + dy, 1, h, bone)


def barrels(g: Grid) -> None:
    """Enough mead for everybody, with a tap in the front one."""
    for x, y in ((9, FLOOR - 14), (22, FLOOR - 14), (15, FLOOR - 28)):
        g.rect(x + 1, y, 10, 14, stone.WOOD).rect(x, y + 2, 12, 10, stone.WOOD).rect(x + 3, y + 1, 2, 12, stone.WOOD_LIGHT).rect(x + 10, y + 2, 2, 10, stone.WOOD_DARK)
        g.rect(x, y + 3, 12, 1, stone.STEEL).rect(x, y + 10, 12, 1, stone.STEEL).rect(x + 11, y + 3, 1, 1, stone.STEEL_DARK).rect(x + 11, y + 10, 1, 1, stone.STEEL_DARK)
    g.rect(27, FLOOR - 8, 2, 1, stone.GOLD_LIGHT).rect(27, FLOOR - 7, 1, 2, stone.GOLD)


def hearth(g: Grid) -> str:
    """The fire at the end of the hall. Gives the parts that move."""
    x, y = 194, FLOOR - 24
    g.rect(x + 3, ROOF + 2, 14, y - ROOF - 2, stone.STONE_DARK).rect(x, y, 20, 24, stone.STONE).rect(x - 1, y, 22, 3, stone.STONE_LIGHT)
    for row in range(y + 6, FLOOR, 6):
        g.rect(x, row, 20, 1, stone.STONE_DARK)
    g.rect(x + 3, y + 7, 14, 17, stone.NIGHT).rect(x + 4, FLOOR - 2, 12, 2, stone.WOOD_DARK)
    fires = ""
    for css_class, rows in zip(("first", "second"), FLAMES):
        fire = Grid()
        for shrink, colour in ((0, stone.EMBER), (4, stone.HOT), (8, stone.GOLD_LIGHT)):
            for i, (middle, width) in enumerate(rows):
                if width > shrink:
                    fire.rect(x + 4 + max(0, min(12 - width, middle - width // 2)) + shrink // 2, FLOOR - 16 + 2 * i, width - shrink, 2, colour)
        fires += fire.svg(css_class)
    return stone.glow(x + 10, FLOOR - 8, (26, .06), (18, .08)) + fires


def chandelier() -> str:
    """A cart wheel with candles, between the two banners."""
    x, y = 132, ROOF + 13
    g = Grid().rect(x, ROOF + 2, 1, y - ROOF - 2, stone.STEEL_DARK)
    for i in range(1, 7):
        g.put(x - i, y - 6 + i, stone.STEEL_DARK).put(x + i, y - 6 + i, stone.STEEL_DARK)
    g.rect(x - 9, y, 19, 2, stone.WOOD_LIGHT).rect(x - 9, y + 2, 19, 1, stone.WOOD_DARK)
    flames = ""
    for css_class, dx in (("first", 0), ("second", 1)):
        fire = Grid()
        for candle in (x - 8, x, x + 8):
            fire.put(candle, y - 4, stone.HOT).put(candle + dx * (candle < x) - dx * (candle > x), y - 5, stone.LAVA)
        flames += fire.svg(css_class)
    for candle in (x - 8, x, x + 8):
        g.rect(candle, y - 3, 1, 3, "#FFF7D6")
    return stone.glow(x, y - 2, (18, .08), (11, .12)) + g.svg() + flames


def mug(g: Grid, x: int, y: int) -> Grid:
    return g.rect(x, y + 1, 4, 4, stone.GOLD).rect(x, y, 4, 1, "#FFFFFF").rect(x + 4, y + 2, 1, 2, stone.GOLD_DARK)


def table() -> str:
    """The long table with Dimitri behind it, and a chair for everybody who may join him."""
    left, right, top = TABLE
    back = Grid()
    for x in SEATS:  # an open back with two slats, and gold on the posts
        for post in (x, x + 14):
            back.rect(post, FLOOR - 24, 2, 24, stone.WOOD).put(post, FLOOR - 24, stone.WOOD_LIGHT).rect(post, FLOOR - 25, 2, 1, stone.GOLD)
        back.rect(x + 2, FLOOR - 23, 12, 3, stone.WOOD_LIGHT).rect(x + 2, FLOOR - 21, 12, 1, stone.WOOD_DARK).rect(x + 2, FLOOR - 18, 12, 2, stone.WOOD)
        back.rect(x, FLOOR - BENCH, 16, 2, stone.WOOD)
    back.rect(HOST - 2, FLOOR - BENCH, 20, 2, stone.WOOD).rect(HOST, FLOOR - BENCH + 2, 2, BENCH - 2, stone.WOOD_DARK)
    back.rect(HOST + 14, FLOOR - BENCH + 2, 2, BENCH - 2, stone.WOOD_DARK)
    y = FLOOR - BENCH - 19  # 19 as for the dwarf in the hold
    for x, colours in zip(SEATS, GUESTS):
        back.dwarf(x, y, **colours)
    skin, sleeve = stone.DWARF_COLOURS["S"], stone.DWARF_COLOURS["T"]
    host = Grid().dwarf(HOST, y, flip=True)
    for i in (HOST, HOST + 1, HOST + 2):  # his left arm goes up, so it is not beside him
        for j in range(y + 11, y + 15):
            host.pixels.pop((i, j), None)
    toast = ""
    for css_class, dy in (("first", 0), ("second", -2)):
        arm = Grid().rect(HOST - 1, y + 7 + dy, 2, 4 - dy, sleeve).rect(HOST - 2, y + 4 + dy, 3, 3, skin)
        toast += mug(arm, HOST - 3, y - 1 + dy).svg(css_class)
    front = Grid().rect(left, top, right - left, 3, stone.WOOD_LIGHT).rect(left, top + 2, right - left, 1, stone.WOOD_DARK)
    for x in range(left + 13, right - 4, 24):
        front.rect(x, top, 1, 2, stone.WOOD)
    for x in (left + 4, (left + right) // 2 - 2, right - 8):
        front.rect(x, top + 3, 4, 10, stone.WOOD).rect(x + 3, top + 3, 1, 10, stone.WOOD_DARK)
    front.rect(left + 8, top + 7, right - left - 16, 2, stone.WOOD)
    for x in SEATS:
        mug(front, x + 6, top - 5)
    # Bread, and a roast that nobody has touched yet.
    front.rect(119, top - 3, 6, 3, "#D08A45").rect(120, top - 4, 4, 1, "#E9B872")
    front.rect(143, top - 1, 10, 1, stone.STEEL_LIGHT).rect(145, top - 4, 6, 3, "#9A4F2C").rect(145, top - 4, 5, 1, "#C97B45").rect(151, top - 3, 2, 1, "#FFFFFF")
    return back.svg() + host.svg() + toast + front.svg()


def bard() -> tuple[str, str]:
    """Marie-Lynne with her lute. The last thing that floats up is a heart. Gives the parts that move, and their styles."""
    top = FLOOR - STAGE - len(BARD_SPRITE)
    stage = Grid().rect(BARD - 2, FLOOR - STAGE, 24, STAGE, stone.WOOD).rect(BARD - 2, FLOOR - STAGE, 24, 1, stone.WOOD_LIGHT)
    her = Grid().sprite(BARD, top, BARD_SPRITE, BARD_COLOURS).sprite(BARD + 4, top + 12, LUTE, LUTE_COLOURS)
    skin = BARD_COLOURS["S"]
    her.rect(BARD + 12, top + 15, 2, 2, skin)  # the hand on the neck of the lute
    strum = "".join(Grid().rect(BARD + 6, top + y, 3, 2, skin).svg(css_class) for css_class, y in (("first", 17), ("second", 19)))
    content = stage.svg() + stone.group(her.svg() + strum)
    css = "@keyframes float{0%{opacity:0;transform:translate(0,4px)}10%,60%{opacity:1}100%{opacity:0;transform:translate(3px,-14px)}}"
    for i, (x, y, delay) in enumerate(NOTES):
        note = heart.gem(x - 3, y - 2) if i == len(NOTES) - 1 else Grid().sprite(x, y, NOTE, {"#": stone.TEAL_LIGHT if i else stone.HOT})
        content += note.svg(f"note{i}")
        css += f".note{i}{{animation:float 4.8s {delay - 4.8:.1f}s steps(12) infinite}}"
    return content, css


def draw() -> str:
    g = room()
    barrels(g)
    for one in BANNERS:
        banner(g, *one)
    trophies(g)
    fire = hearth(g)
    player, css = bard()
    return stone.picture(stone.WIDTH, HEIGHT, g.svg() + stone.lantern(22, ROOF + 2, chain=2) + fire + chandelier() + table() + player, LABEL, css)
