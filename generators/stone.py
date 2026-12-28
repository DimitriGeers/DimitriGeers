"""Shared stonework: colours, letters, sprites and the pixel grid that becomes an SVG.

Everything is drawn in art pixels. One art pixel is SCALE pixels wide in the image.
There is one theme, dark, on every page.
"""

from __future__ import annotations

import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCALE = 4
WIDTH = 240  # art pixels in a full-width image

NIGHT, HOLE, WALL = "#03071E", "#070A1C", "#0D1330"
ROCK, ROCK_LIGHT, ROCK_DARK, EDGE = "#141A38", "#182045", "#10152E", "#2F3A70"
STONE, STONE_LIGHT, STONE_DARK = "#2C3354", "#3E4870", "#1E2440"
EMBER, LAVA, HOT, GLOW = "#E75D05", "#FF6A13", "#FFC46B", "#FFB347"
GOLD, GOLD_LIGHT, GOLD_DARK = "#F2B134", "#FFF0A8", "#B8741A"
STEEL, STEEL_LIGHT, STEEL_DARK = "#8D99AE", "#C9D3E0", "#5C677D"
WOOD, WOOD_LIGHT, WOOD_DARK = "#7A4B26", "#A86F3D", "#55331A"
TEAL, TEAL_LIGHT, TEAL_DARK = "#3FC1B0", "#B8FFF4", "#1F7A74"
TEXT, MUTED, RUNE = "#F7D6B6", "#A3AED0", "#8FD3E8"

# Classic 5x7 letters, one hexadecimal byte per column, lowest bit on top.
FONT = {k: bytes.fromhex(v) for k, v in {
    "A": "7E1111117E", "B": "7F49494936", "C": "3E41414122", "D": "7F4141221C", "E": "7F49494941", "F": "7F09090901",
    "G": "3E4149497A", "H": "7F0808087F", "I": "417F41", "J": "2040413F01", "K": "7F08142241", "L": "7F40404040",
    "M": "7F020C027F", "N": "7F0408107F", "O": "3E4141413E", "P": "7F09090906", "Q": "3E4151215E", "R": "7F09192946",
    "S": "4649494931", "T": "01017F0101", "U": "3F4040403F", "V": "1F2040201F", "W": "3F4038403F", "X": "6314081463",
    "Y": "0708700807", "Z": "6151494543", "0": "3E5149453E", "1": "427F40", "2": "4261514946", "3": "2141454B31",
    "4": "1814127F10", "5": "2745454539", "6": "3C4A494930", "7": "0171090503", "8": "3649494936", "9": "064949291E",
    ":": "3636", ".": "6060", "-": "080808", "+": "08083E0808", "/": "2010080402", "'": "0503", " ": "000000"}.items()}
# Slightly smaller letters, 6 high, for the signs in the hold. Only the letters that those need.
SMALL_FONT = {k: v.split("/") for k, v in {
    "A": ".##./#..#/#..#/####/#..#/#..#", "C": ".###/#.../#.../#.../#.../.###", "D": "###./#..#/#..#/#..#/#..#/###.",
    "E": "####/#.../###./#.../#.../####", "I": "###/.#./.#./.#./.#./###", "L": "#.../#.../#.../#.../#.../####",
    "N": "#..#/##.#/##.#/#.##/#.##/#..#", "O": ".##./#..#/#..#/#..#/#..#/.##.", "P": "###./#..#/#..#/###./#.../#...",
    "R": "###./#..#/#..#/###./#.#./#..#", "S": ".###/#.../.##./...#/...#/###.", "T": "#####/..#../..#../..#../..#../..#..",
    "U": "#..#/#..#/#..#/#..#/#..#/.##.", "V": "#...#/#...#/#...#/.#.#./.#.#./..#..", "Y": "#...#/#...#/.#.#./..#../..#../..#.."}.items()}
RUNES = {k: v.split("/") for k, v in {
    "D": "1000001/1100011/1010101/1001001/1010101/1100011/1000001", "I": "1/1/1/1/1/1/1",
    "M": "1000001/1100011/1010101/1001001/1010101/1000001/1000001", "T": "00100/01110/10101/00100/00100/00100/00100",
    "R": "1110/1001/1001/1110/1100/1010/1001"}.items()}

DWARF = """
......GGGG......
....HHIGgHhh....
...HIIHGgHHhh...
..HIIHHGgHHHhh..
..HIHHHGgHHHhh..
..GGGGGRRGGGGg..
.GGgGGGRRGGgGGg.
..BSSSSSSSSSSb..
..BSeeSSSSeeSb..
..BSWESSSSWESb..
..BSEESNNSEESb..
..BSSMMNNMMSSb..
..BMMMMMMMMMMb..
..MMBBmmmmBBMM..
.PBBBBBrrBBBBbp.
PPPBBbBBBBbBBppp
PPpBBBbBBbBBbppp
TTtBBBBbbBBBbtTT
TTTGGBBBBBBGGtTT
.STBBTGGGGTBBtS.
..LLLLBBBBLLLL..
..TTTTbBBbTTTT..
..ttTT.bb.TTtt..
..KKKK....KKKK..
..KKKKK...KKKKK.
""".split()
HELMET_RISE = 6  # rows of the helmet that stick out above the y a dwarf is placed at
DWARF_COLOURS = dict(H=STEEL, I=STEEL_LIGHT, h=STEEL_DARK, G=GOLD, S="#F0B48A", N="#D9705A", W="#FFFFFF", E="#1B1B2F", B=EMBER,
                     b="#B54404", T="#2F6690", t="#1F4A6B", L="#5A3A22", K="#3B2618", g=GOLD_DARK, R=RUNE, M="#FF8A3D", e="#B54404", m="#5A1512", r="#C8452F", P=STEEL, p=STEEL_DARK)
SMALL_DWARF = "..HHHH.. .HIHHHH. .GGGGGG. .SSWESE. .BSSSSN. .BBBBBB. TBBBBBBT TTBBBBTT .TtBBtT. .KK..KK.".split()



class Grid:
    """A sheet of art pixels. Later pixels cover earlier ones."""

    def __init__(self) -> None:
        self.pixels: dict[tuple[int, int], str] = {}

    def put(self, x: int, y: int, colour: str) -> "Grid":
        self.pixels[(x, y)] = colour
        return self

    def rect(self, x: int, y: int, w: int, h: int, colour: str) -> "Grid":
        for i in range(x, x + w):
            for j in range(y, y + h):
                self.pixels[(i, j)] = colour
        return self

    def sprite(self, x: int, y: int, rows: list[str], colours: dict[str, str], flip: bool = False) -> "Grid":
        for j, row in enumerate(rows):
            for i, key in enumerate(row[::-1] if flip else row):
                if key != ".":
                    self.put(x + i, y + j, colours[key])
        return self

    def nugget(self, x: int, y: int, w: int, h: int, colours: tuple[str, str, str] = (GOLD_LIGHT, GOLD, GOLD_DARK)) -> "Grid":
        light, body, dark = colours
        self.rect(x, y, w, h, body).rect(x, y, w - 1, 1, light)
        return self.rect(x + 1, y + h - 1, w - 1, 1, dark) if h > 1 else self

    def text(self, x: int, y: int, words: str, colour: str, size: int = 1, anchor: str = "start") -> "Grid":
        x -= {"start": 0, "middle": text_width(words, size) // 2, "end": text_width(words, size)}[anchor]
        for letter in words.upper():
            for i, column in enumerate(FONT[letter]):
                for j in range(7):
                    if column >> j & 1:
                        self.rect(x + i * size, y + j * size, size, size, colour)
            x += (len(FONT[letter]) + 1) * size
        return self

    def dwarf(self, x: int, y: int, flip: bool = False, **colours: str) -> "Grid":
        return self.sprite(x, y - HELMET_RISE, DWARF, {**DWARF_COLOURS, **colours}, flip)

    def rects(self) -> dict[str, list]:
        """The pixels as few rectangles per colour: runs along a row, stacked when they line up."""
        runs = []
        for (x, y), colour in sorted(self.pixels.items(), key=lambda item: (item[0][1], item[0][0])):
            if runs and runs[-1][0] == colour and runs[-1][2] == y and runs[-1][1] + runs[-1][3] == x:
                runs[-1][3] += 1
            else:
                runs.append([colour, x, y, 1])
        found: dict[str, list] = {}
        standing: dict[tuple, list] = {}
        for colour, x, y, w in runs:
            above = standing.get((colour, x, w))
            if above and above[1] + above[3] == y:
                above[3] += 1
            else:
                standing[(colour, x, w)] = box = [x, y, w, 1]
                found.setdefault(colour, []).append(box)
        return found

    def svg(self, css_class: str = "", style: str = "") -> str:
        paths = "".join(
            f'<path fill="{colour}" d="{outline(boxes)}"/>'
            for colour, boxes in self.rects().items())
        return group(paths, css_class, style)


def outline(boxes: list) -> str:
    return "".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in boxes)


def group(content: str, css_class: str = "", style: str = "") -> str:
    attributes = (f' class="{css_class}"' if css_class else "") + (f' style="{style}"' if style else "")
    return f"<g{attributes}>{content}</g>" if attributes else content


def text_width(words: str, size: int = 1) -> int:
    return (sum(len(FONT[letter]) + 1 for letter in words.upper()) - 1) * size


def glow(x: int, y: int, *rings: tuple[int, float], colour: str = GLOW, css_class: str = "flicker", style: str = "") -> str:
    """Light in steps: discs of whole pixels on top of each other."""
    discs = ""
    for radius, opacity in rings:
        boxes = []
        for row in range(y - radius, y + radius):
            half = round(math.sqrt(max(0, radius ** 2 - (row + .5 - y) ** 2)))
            if boxes and boxes[-1][0] == half:
                boxes[-1][2] += 1
            elif half:
                boxes.append([half, row, 1])
        d = "".join(f"M{x - w} {top}h{2 * w}v{h}h-{2 * w}z" for w, top, h in boxes)
        discs += f'<path fill="{colour}" opacity="{opacity}" d="{d}"/>'
    return group(discs, css_class, style)


def lantern(x: int, y: int, lit: bool = True, chain: int = 3) -> str:
    """A lantern whose chain starts at x, y."""
    g = Grid().rect(x, y, 1, chain, STEEL_DARK)
    top = y + chain
    g.rect(x - 2, top, 5, 1, STEEL_DARK).rect(x - 2, top + 1, 5, 5, "#FFD166" if lit else STONE_DARK)
    g.rect(x, top + 2, 1, 3, "#FFF7D6" if lit else STONE).rect(x - 2, top + 6, 5, 1, STEEL_DARK)
    light = glow(x, top + 4, (13, .10), (8, .14), style=f"animation-delay:-{x % 7 * .3:.1f}s") if lit else ""
    return light + g.svg()


def sign(g: Grid, x: int, y: int, w: int, words: str, roof: int) -> Grid:
    """A wooden sign for a room, on two chains that reach down to the roof of that room."""
    g.rect(x, y, w, 12, WOOD_DARK).rect(x + 1, y + 1, w - 2, 10, WOOD).text(x + w // 2, y + 3, words, TEXT, 1, "middle")
    return g.rect(x + 6, y + 12, 1, roof - y - 13, STEEL_DARK).rect(x + w - 7, y + 12, 1, roof - y - 13, STEEL_DARK)


def small_sign(g: Grid, x: int, y: int, words: str, roof: int) -> Grid:
    """The same sign in a smaller size. The board is as wide as its words need."""
    letters = [SMALL_FONT[letter] for letter in words.upper()]
    w = sum(len(rows[0]) + 1 for rows in letters) + 5
    g.rect(x, y, w, 10, WOOD_DARK).rect(x + 1, y + 1, w - 2, 8, WOOD)
    at = x + 3
    for rows in letters:
        g.sprite(at, y + 2, rows, {"#": TEXT})
        at += len(rows[0]) + 1
    return g.rect(x + 6, y + 10, 1, roof - y - 11, STEEL_DARK).rect(x + w - 7, y + 10, 1, roof - y - 11, STEEL_DARK)


def twinkle(x: int, y: int, delay: float, colour: str = "#FFFFFF") -> str:
    return Grid().rect(x, y - 1, 1, 3, colour).rect(x - 1, y, 3, 1, colour).svg("twinkle", f"animation-delay:{delay:.1f}s")


def bricks(g: Grid, x: int, y: int, w: int, h: int, rng, tile: int = 10) -> Grid:
    """Rough rock in blocks."""
    for i in range(x, x + w):
        for j in range(y, y + h):
            joint = i % tile == 0 or j % tile == tile - 1
            g.put(i, j, ROCK_DARK if joint or rng.random() < .03 else (ROCK, ROCK_LIGHT)[(i // tile * 7 + j // tile * 3) % 2])
    return g


CSS = """svg{shape-rendering:crispEdges}
.flicker{animation:flicker 1.9s steps(1) infinite}@keyframes flicker{0%,45%{opacity:1}30%{opacity:.75}70%{opacity:.88}}
.twinkle{opacity:0;animation:twinkle 3.6s steps(1) infinite}@keyframes twinkle{0%,16%{opacity:0}4%{opacity:1}}
.first{animation:first 1.2s steps(1) infinite}@keyframes first{0%{opacity:1}60%{opacity:0}}
.second{opacity:0;animation:second 1.2s steps(1) infinite}@keyframes second{0%{opacity:0}60%{opacity:1}}
.bob{animation:bob 1.2s steps(1) infinite}@keyframes bob{0%{transform:none}60%{transform:translate(0,1px)}}
"""
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def picture(width: int, height: int, content: str, label: str, css: str = "", seen: Grid | None = None) -> str:
    """The finished image. Only the shared styles that it uses are included.

    With seen, only the pixels in that grid show and the rest of the image is see-through.
    """
    shape = (outline([box for boxes in seen.rects().values() for box in boxes]) if seen else
             f"M2 0H{width - 2}V1H{width - 1}V2H{width}V{height - 2}H{width - 1}V{height - 1}H{width - 2}V{height}"
             f"H2V{height - 1}H1V{height - 2}H0V2H1V1H2z")
    shared = "".join(line for line in CSS.splitlines()
                     if not line.startswith(".") or f'class="{line[1:line.index("{")]}"' in content)
    safe = html.escape(label, quote=True)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width * SCALE}" height="{height * SCALE}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{safe}"><title>{safe}</title><style>{shared}{css}{STILL}</style>'
        f'<clipPath id="corners"><path d="{shape}"/></clipPath><g clip-path="url(#corners)">'
        f'<path fill="{NIGHT}" d="M0 0h{width}v{height}h-{width}z"/>{content}</g></svg>\n')
