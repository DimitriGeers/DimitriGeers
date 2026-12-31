"""The rules of the dig: reading a request, opening tiles, keeping the state."""

from __future__ import annotations

import json
import random
import re
from dataclasses import dataclass
from pathlib import Path

from generators.mine import world
from generators.mine.world import Level, Tile, label

STATE_FILE = Path(__file__).with_name("state.json")
SITES = 6
DIGS_PER_DAY = 10
DAY = 24 * 3600

REQUEST = re.compile(r"\s*dig\s*:\s*([A-P])\s*(10|[1-9])\s*", re.IGNORECASE | re.ASCII)

RELICS = (
    "a clay tablet that reads \"works on my mountain\"",
    "a repair ticket from the year 412, still open",
    "a duck carved from granite, worn smooth by many questions",
    "a map of this very mine, drawn upside down",
    "one boot, left, enormous",
    "a stone wheel labelled \"version 2, final, really final\"",
    "a mug for a pint and a half, handle on the wrong side",
    "a rulebook with only one rule: check the ceiling",
)
CREATURES = {
    "mole": "a mole in a very small helmet. It was here first",
    "bat": "a bat, hanging about between two shifts",
    "snail": "a rock. No, wait, a snail. It has been on its way out since spring",
}


class Refusal(Exception):
    """The request cannot be carried out. The message is meant for the visitor."""


@dataclass(frozen=True)
class Strike:
    tile: Tile
    kind: str
    level: Level
    opened: int

    @property
    def coordinate(self) -> str:
        return label(self.tile)


def load_state() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    STATE_FILE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def parse(title: str) -> Tile:
    match = REQUEST.fullmatch(title or "")
    if not match:
        raise Refusal("I can't read that sign. A dig is a letter from A to P and a number from 1 to 10, like `dig: C4`.")
    return ord(match[1].upper()) - 65, int(match[2]) - 1


def current(state: dict) -> Level:
    return world.level(state["seed"], len(state["levels"]))


def dug(state: dict, number: int) -> list[Tile]:
    """The tiles visitors picked on a level, oldest first."""
    return [parse(f"dig: {coordinate}") for coordinate, _ in state["levels"][number - 1]]


def open_tiles(state: dict, number: int) -> set[Tile]:
    here = world.level(state["seed"], number)
    return set(here.start).union(*(here.opened_by(tile) for tile in dug(state, number)))


def reachable(opened: set[Tile]) -> list[Tile]:
    return sorted({n for tile in opened for n in world.neighbours(tile)} - opened, key=lambda t: (t[1], t[0]))


def sites(state: dict) -> list[Tile]:
    """The numbered dig sites: always the deepest reachable tile, the others spread over the level."""
    number = len(state["levels"])
    options = reachable(open_tiles(state, number))
    rng = random.Random(f"{state['seed']}/{number}/{len(state['levels'][-1])}")
    rng.shuffle(options)
    chosen = [max(options, key=lambda t: t[1])] if options else []
    while options and len(chosen) < min(SITES, len(options)):
        left = [t for t in options if t not in chosen]
        chosen.append(max(left, key=lambda t: min(abs(t[0] - c[0]) + abs(t[1] - c[1]) for c in chosen)))
    return sorted(chosen, key=lambda t: (t[1], t[0]))


def total(state: dict) -> int:
    return sum(len(digs) for digs in state["levels"])


def recent(state: dict, amount: int = 5) -> list[tuple[int, str, str]]:
    """The latest digs, newest first: level number, coordinate, who."""
    every = [(n, c, who) for n, digs in enumerate(state["levels"], 1) for c, who in digs]
    return every[::-1][:amount]


def creature(state: dict, number: int, tile: Tile) -> str:
    return random.Random(f"{state['seed']}/{number}/{label(tile)}").choice(sorted(CREATURES))


def relic(state: dict, number: int, tile: Tile) -> str:
    # Each level hands out its relics in an order of its own, so none turns up twice on one level.
    here = world.level(state["seed"], number)
    order = random.Random(f"{state['seed']}/{number}/relics").sample(RELICS, len(RELICS))
    return order[sorted(t for t, kind in here.contents.items() if kind == world.RELIC).index(tile)]


def _count_dig(state: dict, actor: str, now: float) -> None:
    limits = {who: kept for who, times in state["limits"].items() if (kept := [t for t in times if now - t < DAY])}
    mine = limits.get(actor, [])
    if len(mine) >= DIGS_PER_DAY:
        raise Refusal(f"that was {DIGS_PER_DAY} digs in one day. Even dwarves put the pick down sometimes. Come back tomorrow!")
    state["limits"] = {**limits, actor: [*mine, int(now)]}


def dig(state: dict, tile: Tile, actor: str, now: float) -> Strike:
    """Open a tile for a visitor. Changes the state, or raises Refusal and leaves it alone."""
    here = current(state)
    opened = open_tiles(state, here.number)
    if tile in opened:
        raise Refusal(f"{label(tile)} is already open. Somebody was faster with the pick. Try one of the numbered sites.")
    if tile not in reachable(opened):
        raise Refusal(f"{label(tile)} is still solid rock on every side. Dig next to an open tunnel, or try one of the numbered sites.")
    _count_dig(state, actor, now)
    state["levels"][-1].append([label(tile), actor])
    if tile == here.stairs:
        state["levels"].append([])
    return Strike(tile, here.kind(tile), here, len(here.opened_by(tile)))


def describe(state: dict, strike: Strike) -> str:
    number, tile = strike.level.number, strike.tile
    return {
        world.ROCK: "solid, honest rock. Somebody had to move it",
        world.COAL: "coal. The forge says thanks",
        world.IRON: "iron. That will make a fine pick, or forty nails",
        world.GOLD: "**gold!** Act natural",
        world.GEM: "**a gem!** Nobody on this level is working any more, they are all looking at it",
        world.CAVERN: f"**a cavern.** The wall gave way and {strike.opened} tiles opened at once",
        world.STAIRS: f"**the stairway down!** The next level is open: *{world.level_name(number + 1)}*",
        world.RELIC: f"**a relic:** {relic(state, number, tile) if strike.kind == world.RELIC else ''}",
        world.CREATURE: CREATURES[creature(state, number, tile)],
    }[strike.kind]
