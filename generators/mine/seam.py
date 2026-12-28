"""Dimitri's last year on GitHub, one number per week.

    python -m generators.mine.seam      fetch it again (needs the gh command line tool)
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

OWNER = "DimitriGeers"
HISTORY_FILE = Path(__file__).with_name("history.json")
QUERY = """query($login: String!) { user(login: $login) { contributionsCollection { contributionCalendar {
  weeks { firstDay contributionDays { contributionCount } } } } } }"""


def load_history() -> list[dict]:
    return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))


def refresh_history() -> None:
    answer = subprocess.run(["gh", "api", "graphql", "-f", f"query={QUERY}", "-f", f"login={OWNER}"],
                            check=True, capture_output=True, text=True).stdout
    weeks = json.loads(answer)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    rows = [{"week": w["firstDay"], "count": sum(d["contributionCount"] for d in w["contributionDays"])} for w in weeks]
    lines = ",\n".join(f" {json.dumps(row)}" for row in rows[-52:])
    HISTORY_FILE.write_text(f"[\n{lines}\n]\n", encoding="utf-8")


def summary(history: list[dict]) -> str:
    busy = [row["count"] for row in history if row["count"]]
    return f"{sum(busy)} contributions in {len(busy)} of the last {len(history)} weeks"


if __name__ == "__main__":
    refresh_history()
    print(summary(load_history()))
