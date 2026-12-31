import json
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest import mock

from generators import play, stone
from generators.art import hall
from generators.mine import dig, seam, world
from tests.test_mine import dig_to, fresh


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.state, cls.history = dig.load_state(), seam.load_history()
        cls.drawn = play.pictures(cls.state, cls.history)
        cls.readme = play.README.read_text(encoding="utf-8")

    def test_committed_files_are_current(self):
        """Fails after a change to a generator until `python -m generators.play` has run."""
        self.assertEqual(self.readme, play.page(self.readme, self.state, self.history, self.drawn))
        for name, svg in self.drawn.items():
            self.assertEqual((stone.ASSETS / name).read_text(encoding="utf-8"), svg, name)

    def test_every_image_is_used_and_exists(self):
        self.assertEqual(set(re.findall(r"\./assets/([\w-]+\.svg)", self.readme)), set(self.drawn))

    def test_local_links_exist(self):
        for path in re.findall(r"\]\((generators/[^)]+)\)", self.readme):
            self.assertTrue((stone.ROOT / path).exists(), path)

    def test_svgs_are_valid_small_and_self_contained(self):
        state = fresh()
        dig_to(state, world.level("test", 1).stairs)
        for name, svg in {**self.drawn, **play.pictures(state, self.history)}.items():
            ET.fromstring(svg)
            self.assertLess(len(svg.encode()), 150_000, name)
            self.assertNotIn("<script", svg)
            self.assertNotIn("href", svg)

    def test_seam_only_counts_active_months(self):
        days = [{"date": "2024-01-31", "contributionCount": 2}, {"date": "2024-02-01", "contributionCount": 0},
                {"date": "2025-03-01", "contributionCount": 1}, {"date": "2024-01-02", "contributionCount": 3}]
        found = seam.by_month(days)
        self.assertEqual(found, [{"month": "2024-01", "count": 5}, {"month": "2025-03", "count": 1}])
        self.assertEqual(seam.summary(found), "6 contributions since 2024")
        for history in ([], found[:1], found):
            ET.fromstring(play.seam_art.draw(history))

    def test_mead_hall_has_a_chair_for_every_guest(self):
        self.assertLessEqual(len(hall.GUESTS), len(hall.SEATS))
        empty = hall.draw()
        with mock.patch.object(hall, "GUESTS", ({"B": "#123456"},) * len(hall.SEATS)):
            full = hall.draw()
        ET.fromstring(full)
        self.assertNotIn("#123456", empty)
        self.assertIn("#123456", full)

    def test_level_names_fit_on_the_map(self):
        for number in range(1, 100):
            title = stone.text_width(f"Level {number}") + 7 + stone.text_width(world.level_name(number))
            self.assertLess(8 + title + 6, 232 - stone.text_width("160/160"), number)


class Requests(unittest.TestCase):
    """Whole requests, on a copy of the page in a temporary folder."""

    def run_issue(self, title, actor="visitor"):
        with tempfile.TemporaryDirectory() as folder:
            here = Path(folder)
            (here / "README.md").write_text(play.README.read_text(encoding="utf-8"), encoding="utf-8")
            (here / "state.json").write_text(json.dumps(fresh()))
            (here / "event.json").write_text(json.dumps({"issue": {"title": title, "user": {"login": actor}}}))
            with mock.patch.object(play, "README", here / "README.md"), mock.patch.object(stone, "ASSETS", here / "assets"), \
                    mock.patch.object(dig, "STATE_FILE", here / "state.json"), \
                    mock.patch.dict("os.environ", {"GITHUB_OUTPUT": str(here / "output")}), \
                    mock.patch("sys.argv", ["play", "--event", str(here / "event.json"), "--answer", str(here / "answer.md")]), \
                    mock.patch("builtins.print"):
                self.assertEqual(play.main(), 0)
                return (json.loads((here / "state.json").read_text()), (here / "answer.md").read_text(encoding="utf-8"),
                        (here / "output").read_text(), (here / "README.md").read_text(encoding="utf-8"))

    def test_dig(self):
        state, answer, output, readme = self.run_issue("dig: H3")
        self.assertEqual(state["levels"], [[["H3", "visitor"]]])
        self.assertIn("@visitor dug **H3**", answer)
        self.assertEqual(output, "changed=yes\nwhat=dig H3 for @visitor\n")
        self.assertIn("@visitor</a> dug H3 on level 1", readme)

    def test_refusals_change_nothing(self):
        before = play.README.read_text(encoding="utf-8")
        for title in ("dig: A10", "dig: H1", "dig: H3\nchanged=yes", "dig: `id`"):
            with self.subTest(title=title):
                state, answer, output, readme = self.run_issue(title)
                self.assertEqual((state, output, readme), (fresh(), "changed=no\n", before))
                self.assertNotIn("`id`", answer)


if __name__ == "__main__":
    unittest.main()
