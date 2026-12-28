"""What lies hidden in the mountain. The same seed always gives the same levels."""

from __future__ import annotations

import random
from dataclasses import dataclass
from functools import lru_cache
from typing import Tuple

COLUMNS, ROWS = 16, 10
FIRST_COLUMN = 7  # the shaft from the gate comes down in column H

ROCK, COAL, IRON, GOLD, GEM, RELIC, CREATURE, CAVERN, STAIRS = (
    "rock", "coal", "iron", "gold", "gem", "relic", "creature", "cavern", "stairs")
# How many tiles of each kind a level holds. Whatever is left over is plain rock.
RICHES = {COAL: 20, IRON: 16, GOLD: 12, GEM: 8, RELIC: 4, CREATURE: 5}
CAVERNS = (6, 5, 4)
STAIRS_FROM_ROW = 7

NAMES = ("The Old Cellars", "The Fungus Halls", "The Crystal Reach", "The Ember Deeps")

Tile = Tuple[int, int]  # column, row, both from 0


@dataclass(frozen=True)
class Level:
    number: int
    name: str
    start: tuple[Tile, ...]
    stairs: Tile
    contents: dict[Tile, str]
    caverns: tuple[frozenset[Tile], ...]

    def kind(self, tile: Tile) -> str:
        return self.contents.get(tile, ROCK)

    def opened_by(self, tile: Tile) -> frozenset[Tile]:
        """Digging into a cavern opens all of it."""
        return next((c for c in self.caverns if tile in c), frozenset({tile}))


def label(tile: Tile) -> str:
    return f"{chr(65 + tile[0])}{tile[1] + 1}"


def neighbours(tile: Tile) -> list[Tile]:
    x, y = tile
    around = ((x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1))
    return [(a, b) for a, b in around if 0 <= a < COLUMNS and 0 <= b < ROWS]


def level_name(number: int) -> str:
    lap, index = divmod(number - 1, len(NAMES))
    return NAMES[index] + (f" {lap + 1}" if lap else "")


@lru_cache(maxsize=None)
def level(seed: str, number: int) -> Level:
    rng = random.Random(f"{seed}/{number}")
    column = FIRST_COLUMN if number == 1 else level(seed, number - 1).stairs[0]
    start = ((column, 0), (column, 1))
    free = [(x, y) for y in range(ROWS) for x in range(COLUMNS) if (x, y) not in start]

    stairs = rng.choice([(x, y) for x, y in free if y >= STAIRS_FROM_ROW and abs(x - column) >= 3])
    free.remove(stairs)
    contents = {stairs: STAIRS}

    caverns: list[frozenset[Tile]] = []
    for size in CAVERNS:
        # Caverns keep away from the shaft, the stairs and each other, so opening one gives nothing else away.
        taken = {*start, stairs}.union(*caverns)
        room = {t for t in free if t not in taken and not taken.intersection(neighbours(t))}
        cave: set[Tile] = set()
        while len(cave) < size:
            edge = sorted({n for t in cave for n in neighbours(t)} & room - cave)
            # Nowhere left to grow, or not started yet: begin somewhere else.
            cave = cave | {rng.choice(edge)} if edge else {rng.choice(sorted(room))}
        caverns.append(frozenset(cave))
        contents.update(dict.fromkeys(cave, CAVERN))

    rest = [t for t in free if t not in contents]
    rng.shuffle(rest)
    for kind, amount in RICHES.items():
        for _ in range(amount):
            contents[rest.pop()] = kind
    return Level(number, level_name(number), start, stairs, contents, tuple(caverns))
