"""The shaft between two sections, with the depth on a sign and a bucket on its way down."""

import random

from generators import stone
from generators.stone import Grid

HEIGHT = 22


def draw(depth: int) -> str:
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, random.Random(f"shaft/{depth}"))
    g.rect(106, 0, 28, HEIGHT, stone.HOLE).rect(105, 0, 1, HEIGHT, stone.EDGE).rect(134, 0, 1, HEIGHT, stone.EDGE)
    g.rect(108, 0, 1, HEIGHT, stone.WOOD).rect(114, 0, 1, HEIGHT, stone.WOOD)
    for y in range(2, HEIGHT, 4):
        g.rect(109, y, 5, 1, stone.WOOD_LIGHT)
    g.rect(140, 5, 46, 12, stone.WOOD_DARK).rect(141, 6, 44, 10, stone.WOOD).rect(135, 10, 5, 2, stone.WOOD_DARK)
    g.text(163, 8, f"-{depth} m", stone.TEXT, 1, "middle")
    rng = random.Random(f"ore/{depth}")
    for _ in range(5):
        g.nugget(rng.choice((rng.randrange(4, 96), rng.randrange(192, 232))), rng.randrange(2, 17), 4, 3,
                 rng.choice(((stone.GOLD_LIGHT, stone.GOLD, stone.GOLD_DARK), (stone.TEAL_LIGHT, stone.TEAL, stone.TEAL_DARK))))
    bucket = Grid().rect(124, -40, 1, 40, stone.STEEL_DARK).rect(120, 0, 9, 1, stone.STEEL_LIGHT).rect(121, 1, 7, 6, stone.STEEL)
    bucket.rect(121, 3, 7, 1, stone.STEEL_DARK)
    css = ".bucket{animation:bucket 6s steps(30) infinite}@keyframes bucket{0%{transform:translate(0,-8px)}100%{transform:translate(0,30px)}}"
    return stone.picture(240, HEIGHT, g.svg() + bucket.svg("bucket"), f"The shaft goes down to {depth} metres", css)
