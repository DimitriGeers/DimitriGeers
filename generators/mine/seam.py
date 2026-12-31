"""Dimitri's finds on GitHub: one number per month, and only the months that have one.

    python -m generators.mine.seam      fetch them again (needs the gh command line tool)
"""

from __future__ import annotations

import json
import subprocess
from collections import Counter
from pathlib import Path

OWNER = "DimitriGeers"
HISTORY_FILE = Path(__file__).with_name("history.json")
YEARS = "query($login: String!) { user(login: $login) { contributionsCollection { contributionYears } } }"
YEAR = """y%d: contributionsCollection(from: "%d-01-01T00:00:00Z", to: "%d-12-31T23:59:59Z") {
  contributionCalendar { weeks { contributionDays { date contributionCount } } } }"""


def load_history() -> list[dict]:
    return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))


def ask(query: str) -> dict:
    answer = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}", "-f", f"login={OWNER}"],
                            check=True, capture_output=True, text=True).stdout
    return json.loads(answer)["data"]["user"]


def by_month(days: list[dict]) -> list[dict]:
    """Add the days up per month. Months without contributions are left out."""
    months: Counter = Counter()
    for day in days:
        months[day["date"][:7]] += day["contributionCount"]
    return [{"month": month, "count": count} for month, count in sorted(months.items()) if count]


def refresh_history() -> None:
    years = ask(YEARS)["contributionsCollection"]["contributionYears"]
    parts = "\n".join(YEAR % (year, year, year) for year in years)
    answer = ask("query($login: String!) { user(login: $login) { %s } }" % parts)
    rows = by_month([day for year in answer.values() for week in year["contributionCalendar"]["weeks"]
                     for day in week["contributionDays"]])
    lines = ",\n".join(f" {json.dumps(row)}" for row in rows)
    HISTORY_FILE.write_text(f"[\n{lines}\n]\n", encoding="utf-8")


def summary(history: list[dict]) -> str:
    if not history:
        return "Nothing found yet"
    return f"{sum(row['count'] for row in history)} contributions since {history[0]['month'][:4]}"


if __name__ == "__main__":
    refresh_history()
    print(summary(load_history()))
