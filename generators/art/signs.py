"""The wooden signs: six for the dig sites, three for the way out."""

from generators import stone
from generators.stone import Grid


def _board(g: Grid, w: int, h: int) -> None:
    g.rect(0, 0, w, h, stone.WOOD_DARK).rect(1, 1, w - 2, h - 2, stone.WOOD).rect(1, 1, w - 2, 1, stone.WOOD_LIGHT)
    for y in range(6, h - 2, 5):
        g.rect(3 + y % 4, y, w - 12, 1, stone.WOOD_DARK)
    for x, y in ((2, 3), (w - 3, 3), (2, h - 4), (w - 3, h - 4)):
        g.put(x, y, stone.STEEL_LIGHT)


def dig_site(number: int, coordinate: str) -> str:
    g = Grid()
    _board(g, 36, 17)
    g.rect(5, 3, 10, 11, stone.EMBER).rect(5, 3, 10, 1, stone.HOT).text(10, 5, str(number), "#FFFFFF", 1, "middle")
    g.rect(16, 3, 17, 11, stone.WOOD_DARK).text(25, 5, coordinate, stone.TEXT, 1, "middle")
    return stone.picture(36, 17, g.svg(), f"Dig site {number}: {coordinate}")


def way_out(name: str) -> str:
    g, w = Grid(), 64
    _board(g, w, 17)
    g.rect(6, 3, w - 12, 11, stone.WOOD_DARK).text(w // 2, 5, name, stone.TEXT, 1, "middle")
    return stone.picture(w, 17, g.svg(), name)
