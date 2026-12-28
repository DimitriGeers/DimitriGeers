import unittest

from generators import stone
from generators.art import gate


class Lanterns(unittest.TestCase):
    def test_each_lantern_lights_at_its_own_number_of_digs(self):
        needed = sorted(gate.LANTERNS.values())
        self.assertEqual(len(needed), len(set(needed)))
        for (x, y), digs in gate.LANTERNS.items():
            lit = stone.lantern(x, y, True)
            self.assertNotIn(lit, gate.draw(digs - 1), digs)
            self.assertIn(lit, gate.draw(digs), digs)

    def test_the_path_lights_up_before_the_mine(self):
        path = [digs for (_, y), digs in gate.LANTERNS.items() if y < gate.SNOWLINE]
        mine = [digs for (_, y), digs in gate.LANTERNS.items() if y > gate.SNOWLINE]
        self.assertLess(max(path), min(mine))


if __name__ == "__main__":
    unittest.main()
