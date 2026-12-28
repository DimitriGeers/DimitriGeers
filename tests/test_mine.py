import copy
import random
import unittest

from generators.mine import dig, world

NEW = {"seed": "test", "levels": [[]], "limits": {}}


def fresh():
    return copy.deepcopy(NEW)


def dig_to(state, target, actor="miner"):
    """Dig a straight way to a tile, one digger a day so nobody runs into the limit."""
    while True:
        opened = dig.open_tiles(state, len(state["levels"]))
        if target in opened:
            return None
        nearest = min(dig.reachable(opened), key=lambda t: abs(t[0] - target[0]) + abs(t[1] - target[1]))
        strike = dig.dig(state, nearest, actor, now=dig.total(state) * dig.DAY)
        if nearest == target:
            return strike


class World(unittest.TestCase):
    def test_same_seed_same_level(self):
        first = world.level("a", 3)
        world.level.cache_clear()
        self.assertEqual(first, world.level("a", 3))
        self.assertNotEqual(first.contents, world.level("b", 3).contents)

    def test_levels_hold_what_they_should(self):
        for seed in range(150):
            for number in (1, 2, 3):
                here = world.level(str(seed), number)
                kinds = list(here.contents.values())
                for kind, amount in world.RICHES.items():
                    self.assertEqual(kinds.count(kind), amount)
                self.assertEqual(kinds.count(world.STAIRS), 1)
                self.assertFalse(set(here.start) & set(here.contents))
                self.assertEqual(tuple(map(len, here.caverns)), world.CAVERNS)
                if number > 1:
                    self.assertEqual(here.start[0][0], world.level(str(seed), number - 1).stairs[0])


class Requests(unittest.TestCase):
    def test_readable(self):
        for title, tile in {"dig: C4": (2, 3), "DIG:p10": (15, 9), "  dig : a 1 ": (0, 0)}.items():
            self.assertEqual(dig.parse(title), tile)

    def test_refused(self):
        for title in (None, "", "dig:", "dig: Q1", "dig: A0", "dig: A11", "dig: A1; rm -rf /", "dig: $(id)", "dig: A1\nstatus=ok",
                      "dig: \u01311", "dig: A\u0661", "please dig: A1", "dig: ../A1"):
            with self.subTest(title=title), self.assertRaises(dig.Refusal):
                dig.parse(title)


class Digging(unittest.TestCase):
    def test_only_next_to_an_open_tile(self):
        state = fresh()
        for tile in ((0, 9), (world.FIRST_COLUMN, 0)):
            before = copy.deepcopy(state)
            with self.assertRaises(dig.Refusal):
                dig.dig(state, tile, "miner", 0)
            self.assertEqual(state, before)
        dig.dig(state, (world.FIRST_COLUMN, 2), "miner", 0)
        self.assertIn((world.FIRST_COLUMN, 2), dig.open_tiles(state, 1))

    def test_cavern_opens_as_a_whole(self):
        state = fresh()
        cave = world.level("test", 1).caverns[0]
        strike = dig_to(state, sorted(cave)[0])
        self.assertTrue(cave <= dig.open_tiles(state, 1))
        if strike:
            self.assertEqual(strike.opened, len(cave))

    def test_stairs_open_the_next_level(self):
        state = fresh()
        strike = dig_to(state, world.level("test", 1).stairs)
        self.assertEqual(strike.kind, world.STAIRS)
        self.assertEqual(state["levels"][1], [])
        self.assertEqual(dig.current(state).number, 2)
        self.assertIn("Fungus", dig.describe(state, strike))

    def test_daily_limit(self):
        state = fresh()
        for _ in range(dig.DIGS_PER_DAY):
            dig.dig(state, next(t for t in dig.sites(state) if t != dig.current(state).stairs), "miner", 1000)
        before = copy.deepcopy(state)
        with self.assertRaises(dig.Refusal):
            dig.dig(state, dig.sites(state)[0], "miner", 2000)
        self.assertEqual(state, before)
        dig.dig(state, dig.sites(state)[0], "someone-else", 2000)
        dig.dig(state, dig.sites(state)[0], "miner", 1000 + dig.DAY)

    def test_random_play(self):
        """Hundreds of random digs: the sites always work and every find has a description."""
        for seed in range(8):
            rng, state = random.Random(seed), {**fresh(), "seed": f"play-{seed}"}
            for turn in range(400):
                options = dig.sites(state)
                self.assertTrue(1 <= len(options) <= dig.SITES)
                self.assertEqual(len(options), len(set(options)))
                strike = dig.dig(state, rng.choice(options), "miner", turn * dig.DAY)
                self.assertTrue(dig.describe(state, strike))
            self.assertGreater(len(state["levels"]), 1)
            self.assertEqual(dig.total(state), 400)


if __name__ == "__main__":
    unittest.main()
