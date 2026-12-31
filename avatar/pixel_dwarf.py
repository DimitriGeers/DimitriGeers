"""Draws dimitri-dwarf-pixel.svg and .png on a 48x48 grid. Run: python3 pixel_dwarf.py"""
from pathlib import Path
from PIL import Image

N, SCALE = 48, 20
HERE = Path(__file__).parent
C = dict(
    bg="#02001C", ink="#0A0418", white="#FFFFFF", cream="#FBE6C8",
    skin="#F6B088", blush="#EE8A68", rose="#B4535A", violet="#5E56B4", plum="#3B2A62",
    hair="#E25F1E", light="#F58A3C", mid="#BF4316", warm="#EE7430", dark="#8F2B12",
    steel="#A9B4CC", steel2="#7480A3", steel3="#474C86",
    gold="#FFC95C", gold2="#E09A2C", gold3="#9A5A1C", rune="#8FD3E8", navy="#2B2D5E", red="#E2543A",
)
g = [["bg"] * N for _ in range(N)]


def px(x, y, c):
    if 0 <= x < N and 0 <= y < N:
        g[y][x] = c


def row(y, x0, x1, c):
    for x in range(x0, x1 + 1):
        px(x, y, c)


def ell(cx, cy, rx, ry, c, only=None):
    for y in range(N):
        for x in range(N):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and (only is None or g[y][x] in only):
                g[y][x] = c


def sprite(x, y, art, key):
    for j, line in enumerate(art):
        for i, ch in enumerate(line):
            if ch in key:
                px(x + i, y + j, key[ch])


M = 23.5  # the mirror line
# pauldrons
ell(8, 47, 7.4, 9.4, "cream"); ell(8.8, 47.8, 7.4, 9.4, "steel"); ell(10.2, 49, 6, 8, "steel2")
ell(39, 47, 7.4, 9.4, "violet"); ell(38.2, 47.8, 7.4, 9.4, "steel3")
# ears
ell(8, 23, 3.3, 3.4, "skin"); ell(8.5, 23.2, 1.6, 1.9, "rose")
ell(39, 23, 3.3, 3.4, "violet"); ell(38.5, 23.2, 1.6, 1.9, "plum")
# beard ball, lit from the left, then the face on top
ell(M, 30.5, 17.6, 14.4, "mid")
ell(M - 1.2, 29, 16.6, 13.2, "hair", {"mid"})
for x, y in ((9, 36), (13, 39), (18, 41), (29, 41), (34, 39), (38, 35)):
    for d in range(3):
        px(x + d, y - (d == 1), "mid")
for x, y in ((6, 30), (6, 29), (7, 27), (7, 28), (7, 31), (7, 32)):
    px(x, y, "light")
ell(M, 22.5, 13.2, 9, "skin")
for y, x0 in ((18, 31), (19, 33), (20, 34), (21, 35)):
    row(y, x0, 36, "violet")
# cheeks
for x in (12, 32):
    row(25, x, x + 3, "blush"); row(26, x, x + 3, "blush")
# brows and eyes
def brows():
    for bx in (15, 28):
        row(19, bx + 1, bx + 3, "mid"); row(20, bx, bx + 4, "mid")


for ex in (16, 29):
    for y in range(22, 26):
        row(y, ex, ex + 2, "ink")
    px(ex, 22, "white")
# mouth
for y, w in ((31, 5), (32, 5), (33, 5), (34, 4), (35, 3)):
    row(y, 23 - w, 24 + w, "ink")
row(31, 20, 27, "white"); row(32, 20, 27, "white")
row(34, 21, 26, "red"); row(35, 21, 26, "red")
# moustache
left = ["......#####", "#...#######", "###########", "##########.", ".#######...", "...###....."]
for j, line in enumerate(left):
    for i, ch in enumerate(line):
        if ch == "#":
            px(13 + i, 27 + j, "light"); px(34 - i, 27 + j, "mid" if j > 3 else "warm")
px(13, 28, "cream"); px(14, 29, "cream")
row(30, 23, 24, "hair")
# potato nose
ell(M, 25.8, 3.6, 2.9, "rose"); ell(M - .4, 25.3, 3.2, 2.4, "blush"); row(24, 22, 23, "cream")
# braids with gold rings, on a shaded beard so they stand out
for y in range(38, 46):
    for x in range(N):
        if g[y][x] == "hair":
            px(x, y, "mid")
for x0, hue, ring in ((13, "hair", "gold"), (30, "hair", "gold2")):
    for y, a, b in ((39, 1, 3), (40, 0, 4), (41, 0, 4), (44, 1, 3), (45, 1, 3), (46, 2, 2)):
        row(y, x0 + a, x0 + b, hue)
    row(40, x0 + 2, x0 + 3, "dark")
    row(42, x0, x0 + 4, ring); row(43, x0, x0 + 4, ring)
for y, a, b in ((38, 21, 26), (39, 20, 27), (40, 20, 27), (41, 20, 27), (44, 21, 26), (45, 21, 26), (46, 22, 25), (47, 23, 24)):
    row(y, a, b, "hair")
row(39, 22, 24, "dark"); row(41, 23, 25, "dark")
row(42, 19, 28, "gold"); row(43, 19, 28, "gold2")
row(42, 23, 24, "gold3"); row(43, 23, 24, "gold3")
# helmet dome
for y in range(3, 14):
    for x in range(N):
        if ((x - M) / 14) ** 2 + ((y - 14) / 11.3) ** 2 <= 1:
            inner = ((x - M - 1) / 13.6) ** 2 + ((y - 15) / 11.3) ** 2 <= 1
            px(x, y, "cream" if not inner and x < 22 else "steel" if x < 18 else "steel2" if x < 31 else "steel3")
for y in range(3, 14):
    row(y, 22, 24, "gold"); px(25, y, "gold2")
# quiff
sprite(27, 10, [
    "............c..",
    "............ch.",
    "............chh",
    "............chh",
    "............hhh",
    "...........hhhh",
    "hhhhhhhhhhhhhhd",
    "hhhhhhhhhhhhhhd",
    "....ddddddddd..",
], dict(h="hair", d="dark", c="cream"))
row(16, 9, 26, "hair"); row(17, 9, 15, "hair"); row(18, 9, 11, "hair"); row(19, 9, 10, "hair")
for y in range(17, 22):  # close the gaps between hair and ears
    for x in (*range(9, 13), *range(35, 38)):
        if g[y][x] == "bg":
            px(x, y, "hair" if x < 24 else "dark")
brows()
# band, rivets, rune
for y, c in ((13, "cream"), (14, "gold"), (15, "gold2")):
    row(y, 8, 39, c)
for y in (13, 14, 15):
    row(y, 31, 39, "gold2" if y < 15 else "gold3")
for x in (11, 17, 30, 36):
    px(x, 14, "gold3")
for y, w in ((10, 0), (11, 1), (12, 2), (13, 3), (14, 3), (15, 2), (16, 1), (17, 0)):
    row(y, 23 - w, 24 + w, "gold")
    if w:
        row(y, 24 - w, 23 + w, "navy")
for x, y in ((22, 12), (25, 12), (23, 13), (24, 13), (23, 14), (24, 14), (22, 15), (25, 15)):
    px(x, y, "rune")

rects = []
for y in range(N):
    x = 0
    while x < N:
        s = x
        while x < N and g[y][x] == g[y][s]:
            x += 1
        if g[y][s] != "bg":
            rects.append(f'<path fill="{C[g[y][s]]}" d="M{s} {y}h{x - s}v1H{s}z"/>')
(HERE / "dimitri-dwarf-pixel.svg").write_text(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {N} {N}" shape-rendering="crispEdges" role="img" '
    f'aria-label="Dimitri as a round pixel-art dwarf with a helmet, a quiff and a braided beard">\n'
    f'<rect width="{N}" height="{N}" fill="{C["bg"]}"/>\n' + "\n".join(rects) + "\n</svg>\n")
im = Image.new("RGB", (N, N))
im.putdata([tuple(int(C[c][i:i + 2], 16) for i in (1, 3, 5)) for r in g for c in r])
im.resize((N * SCALE, N * SCALE), Image.NEAREST).save(HERE / "dimitri-dwarf-pixel.png", optimize=True)
