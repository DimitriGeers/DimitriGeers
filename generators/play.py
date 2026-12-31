"""Entry point of the mine: handles a dig and redraws the page.

    python -m generators.play                                  redraw everything
    python -m generators.play --refresh                        fetch Dimitri's finds first
    python -m generators.play --title "dig: C4" --actor me     dig, as a visitor would
    python -m generators.play --event "$GITHUB_EVENT_PATH"     dig, from a GitHub issue
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import time
from pathlib import Path
from urllib.parse import quote, urlencode

from generators import stone
from generators.art import forge, gate, hall, heart, hold, lift, map as mine_map, seam as seam_art, shaft, signs
from generators.mine import dig, seam, world

README = stone.ROOT / "README.md"
REPO = "DimitriGeers/DimitriGeers"
RAW = f"https://raw.githubusercontent.com/{REPO}/master/assets"
DEPTHS = (40, 120, 250, 400, 600)
WAYS_OUT = ("GitHub", "LinkedIn", "Email")
NAMES = {**{kind: kind for kind in world.RICHES}, world.ROCK: "rock", world.GEM: "a gem", world.RELIC: "a relic",
         world.CREATURE: "a local", world.CAVERN: "a cavern", world.STAIRS: "the stairway down"}


def pictures(state: dict, history: list) -> dict[str, str]:
    """Every image on the page, by file name."""
    now = len(state["levels"])
    drawn = {"gate.svg": gate.draw(dig.total(state)), "hold.svg": hold.draw(), "hall.svg": hall.draw(), "forge.svg": forge.draw(), "lift.svg": lift.draw(),
             "heart.svg": heart.draw(), "chest.svg": heart.scene(),
             "seam.svg": seam_art.draw(history), "map.svg": mine_map.draw(state, now)}
    drawn.update({f"shaft-{depth}.svg": shaft.draw(depth) for depth in DEPTHS})
    drawn.update({f"site-{i}.svg": signs.dig_site(i, world.label(tile)) for i, tile in enumerate(dig.sites(state), 1)})
    drawn.update({f"to-{name.lower()}.svg": signs.way_out(name) for name in WAYS_OUT})
    drawn.update({f"level-{number}.svg": mine_map.draw(state, number) for number in range(1, now)})
    return drawn


def dig_link(coordinate: str) -> str:
    body = "Press the green button below and a dwarf will dig here. The answer arrives in about a minute."
    return html.escape(f"https://github.com/{REPO}/issues/new?" + urlencode({"title": f"dig: {coordinate}", "body": body}, quote_via=quote))


def image(name: str, alt: str, width: str = "100%") -> str:
    return f'<img src="./assets/{name}" alt="{html.escape(alt, quote=True)}" width="{width}">'


def map_block(state: dict) -> str:
    boards = "\n".join(
        f'  <a href="{dig_link(world.label(tile))}">{image(f"site-{i}.svg", f"Dig site {i}: {world.label(tile)}", "15%")}</a>'
        for i, tile in enumerate(dig.sites(state), 1))
    return f'<p align="center">\n  {image("map.svg", mine_map.label(state, len(state["levels"])))}\n</p>\n\n<p align="center">\n{boards}\n</p>'


def log_block(state: dict) -> str:
    lines = [f"<strong>{dig.total(state)} {'dig' if dig.total(state) == 1 else 'digs'} so far</strong>"]
    for number, coordinate, who in dig.recent(state):
        kind = world.level(state["seed"], number).kind(dig.parse(f"dig: {coordinate}"))
        lines.append(f'<sub><a href="https://github.com/{who}">@{who}</a> dug {coordinate} on level {number} and found {NAMES[kind]}</sub>')
    if len(lines) == 1:
        lines.append("<sub>Nobody has picked up the pick yet. The first dig is yours.</sub>")
    return '<p align="center">\n  ' + "<br>\n  ".join(lines) + "\n</p>"


def finished_block(state: dict) -> str:
    done = range(1, len(state["levels"]))
    if not done:
        return ""
    maps = "\n".join("  " + image(f"level-{n}.svg", mine_map.label(state, n), "49%") for n in done)
    return f"<details>\n  <summary>Finished levels ({len(done)})</summary>\n  <br>\n\n{maps}\n</details>"


def fill(page: str, marker: str, content: str) -> str:
    pattern = re.compile(rf"(<!-- {marker}:START -->\n).*?(<!-- {marker}:END -->)", re.DOTALL)
    page, count = pattern.subn(lambda m: m[1] + (content + "\n" if content else "") + m[2], page)
    if count != 1:
        raise RuntimeError(f"README.md needs exactly one {marker} block, found {count}")
    return page


def page(current: str, state: dict, history: list, drawn: dict[str, str]) -> str:
    current = fill(current, "DIG:MAP", map_block(state))
    current = fill(current, "DIG:LOG", log_block(state))
    current = fill(current, "DIG:FINISHED", finished_block(state))
    current = fill(current, "SEAM:SUMMARY", f'<p align="center"><sub>{seam.summary(history)}</sub></p>')

    def version(match: re.Match) -> str:
        # A new address for a new image, so browsers do not show the old one.
        return f"./assets/{match[1]}?v={hashlib.sha256(drawn[match[1]].encode()).hexdigest()[:12]}"

    return re.sub(r"\./assets/([\w-]+\.svg)(?:\?v=\w+)?", version, current)


def render(state: dict) -> None:
    history = seam.load_history()
    drawn = pictures(state, history)
    text = page(README.read_text(encoding="utf-8"), state, history, drawn)
    stone.ASSETS.mkdir(exist_ok=True)
    for name, svg in drawn.items():
        (stone.ASSETS / name).write_text(svg, encoding="utf-8")
    README.write_text(text, encoding="utf-8")


def play(title: str, actor: str, now: float) -> tuple[str, str]:
    """Carry out one request. Gives the dug coordinate and the answer for the visitor."""
    state = dig.load_state()
    strike = dig.dig(state, dig.parse(title), actor, now)
    found = dig.describe(state, strike)
    render(state)  # save only once everything could be drawn
    dig.save_state(state)
    return strike.coordinate, (
        f"⛏️ @{actor} dug **{strike.coordinate}** and found {found}.\n\n![The mine after this dig]({RAW}/map.svg)\n\n"
        f"[Back to the mine](https://github.com/{REPO}#the-dig). GitHub can take about five minutes to show the new map there.")


def report(**values: str) -> None:
    """Hand results to the next steps of the workflow."""
    if path := os.environ.get("GITHUB_OUTPUT"):
        with open(path, "a", encoding="utf-8") as output:
            output.writelines(f"{name}={value}\n" for name, value in values.items())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--event")
    parser.add_argument("--title")
    parser.add_argument("--actor", default="local")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--answer", type=Path, help="file for the answer to the visitor")
    args = parser.parse_args()

    if args.refresh:
        seam.refresh_history()
    title, actor = args.title, args.actor
    if args.event:
        issue = json.loads(Path(args.event).read_text(encoding="utf-8"))["issue"]
        title, actor = issue["title"], issue["user"]["login"]
    if title is None:
        render(dig.load_state())
        report(changed="yes", what="refresh the page")
        return 0

    try:
        coordinate, answer = play(title, actor, time.time())
        report(changed="yes", what=f"dig {coordinate} for @{actor}")
    except dig.Refusal as refusal:
        answer = f"🪨 @{actor}, {refusal}\n\n[Back to the mine](https://github.com/{REPO}#the-dig)"
        report(changed="no")
    if args.answer:
        args.answer.write_text(answer + "\n", encoding="utf-8")
    print(answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())
