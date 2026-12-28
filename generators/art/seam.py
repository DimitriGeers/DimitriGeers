"""Dimitri's year as a seam in the rock: a quiet week is plain rock, a busy one holds ore."""

import random
from datetime import date

from generators import stone
from generators.mine import seam
from generators.stone import Grid

HEIGHT, LEFT, STEP = 50, 16, 4
COAL = ("#8A93B0", "#4C5470", "#2B3046")
IRON = ("#F0C3A4", "#B9785A", "#7A4A36")
GEM = (stone.TEAL_LIGHT, stone.TEAL, stone.TEAL_DARK)
GOLD = (stone.GOLD_LIGHT, stone.GOLD, stone.GOLD_DARK)
GRADES = ((1, COAL, 1), (3, IRON, 2), (8, GOLD, 4), (16, GEM, 6))  # from this many contributions: ore, number of nuggets


def label(history: list) -> str:
    return f"A seam of ore through the rock, one step per week: {seam.summary(history)}"


def draw(history: list) -> str:
    rng = random.Random("seam")
    g = stone.bricks(Grid(), 0, 0, 240, HEIGHT, rng)
    middle, line = [], 21
    for _ in range(240):
        line = max(17, min(25, line + rng.choice((-1, 0, 0, 0, 0, 1))))
        middle.append(line)
        x = len(middle) - 1
        g.rect(x, line - 6, 1, 13, stone.WALL).put(x, line - 7, stone.EDGE).put(x, line + 7, stone.EDGE)
        if x % 9 == 4:
            g.rect(x, line + x % 5 - 3, 2, 1, stone.STONE)
    sparkles, month, last_text = "", None, -99
    for i, row in enumerate(history):
        x = LEFT + i * STEP
        grades = [(ore, amount) for least, ore, amount in GRADES if row["count"] >= least]
        if grades:
            ore, amount = grades[-1]
            for n in range(amount):
                y = middle[x] - 1 + (0, -4, 3, -2, 5, -6)[n]
                g.nugget(x + (n % 2) * 2 - 1, y, 4, 3, ore)
            if amount >= 4:
                sparkles += stone.twinkle(x + 1, middle[x] - 3, i % 7 * .5)
        day = date.fromisoformat(row["week"])
        if day.month != month:
            if month is not None and x - last_text >= 17:
                g.rect(x, 36, 1, 2, stone.MUTED).text(x, 40, day.strftime("%b"), stone.MUTED)
                last_text = x
            month = day.month
    return stone.picture(240, HEIGHT, g.svg() + sparkles, label(history))
