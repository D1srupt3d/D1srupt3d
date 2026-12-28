"""uv run scripts/terminal.py [--refresh] to rebuild with saved or public data."""

import argparse
import json
import re
from datetime import date, timedelta
from html import escape
from pathlib import Path
from urllib.request import urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
DATA = Path(__file__).with_name("activity.json")
PROJECTS = ("strata", "skyledger")
INK, GREEN, BLUE, GOLD, DIM = "#dce5ef", "#76e5af", "#87bcff", "#ffca79", "#9baec4"
LEVELS = ("#202d3b", "#174b46", "#187960", "#34b384", GREEN)
LOGO = r"""
    ____ ___                      __ _____     __
   / __ <  /___________  ______  / /|__  /____/ /
  / / / / / ___/ ___/ / / / __ \/ __//_ </ __  /
 / /_/ / (__  ) /  / /_/ / /_/ / /____/ / /_/ /
/_____/_/____/_/   \__,_/ .___/\__/____/\__,_/
                       /_/
""".strip("\n")


def public(url):
    with urlopen(url, timeout=15) as response:
        return response.read().decode()


def snapshot():
    page = public("https://github.com/users/D1srupt3d/contributions")
    days = dict(re.findall(r'data-date="([\d-]+)"[^>]*data-level="([0-4])"', page))
    end = date.fromisoformat(max(days))
    start = end - timedelta(days=(end.weekday() + 1) % 7 + 51 * 7)
    levels = "".join(
        days[str(start + timedelta(days=i))] for i in range((end - start).days + 1)
    )
    tags = {}
    for repo in PROJECTS:
        release = public(
            f"https://api.github.com/repos/D1srupt3d/{repo}/releases/latest"
        )
        tags[repo] = json.loads(release)["tag_name"]
    return {"through": str(end), "levels": levels, "tags": tags}


def text(x, y, value, color=INK, size=17, attrs=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {attrs}>{escape(value)}</text>'


def calendar(levels, top, phone):
    pitch = 9 if phone else 14
    weeks = 42 if phone else 52
    # Drop whole weeks so Sundays always occupy the first row.
    visible = levels[(52 - weeks) * 7 :]
    left = (440 if phone else 820) // 2 - weeks * pitch // 2
    return "".join(
        f'<rect x="{left + i // 7 * pitch}" y="{top + i % 7 * pitch}" '
        f'width="{pitch - 2}" height="{pitch - 2}" rx="1.5" fill="{LEVELS[int(level)]}"/>'
        for i, level in enumerate(visible)
    )


def terminal(data, phone=False):
    width = 440 if phone else 820
    x = 20 if phone else 32
    y = 70
    dots = "".join(
        f'<circle cx="{20 + i * 19}" cy="19" r="6" fill="{color}"/>'
        for i, color in enumerate(("#ff655e", "#ffbf45", "#3acf67"))
    )
    rows = [
        dots,
        text(
            width // 2, 24, "d1srupt3d@homelab : zsh", DIM, 14, 'text-anchor="middle"'
        ),
    ]

    def prompt(command, delay):
        nonlocal y
        rows.append(f'<g class="output" style="animation-delay:{delay}s">')
        rows.append(text(x, y, "~", BLUE) + text(x + 21, y, "❯", GREEN))
        if command:
            rows.append(
                f'<g class="type" style="animation-delay:{delay}s;animation-timing-function:steps({len(command)})">'
                + text(x + 43, y, command)
                + "</g>"
            )
        else:
            rows.append(
                f'<rect class="cursor" x="{x + 43}" y="{y - 15}" width="10" height="19" fill="{GREEN}"/>'
            )
        rows.append("</g>")
        y += 29

    def line(value, color=INK):
        nonlocal y
        rows.append(text(x, y, value, color, 16))
        y += 24

    prompt("whoami", 0)
    rows.append('<g class="output" style="animation-delay:.55s">')
    for part in LOGO.splitlines():
        rows.append(
            text(x, y, part, GREEN, 13 if phone else 21, 'xml:space="preserve"')
        )
        y += 14 if phone else 21
    y += 9
    line("Liam Gamache · Infrastructure Engineer", GOLD)
    line("Commonwealth Fusion Systems", DIM)
    y += 15
    rows.append("</g>")
    prompt("gh activity --graph", 0.7)
    rows.append('<g class="output" style="animation-delay:1.25s">')
    rows.append(calendar(data["levels"], y - 6, phone))
    y += 78 if phone else 115
    line(f"{42 if phone else 52} weeks · through {data['through']}", DIM)
    y += 14
    rows.append("</g>")
    prompt("ls ~/projects", 1.4)
    rows.append('<g class="output" style="animation-delay:1.95s">')
    for repo, description in zip(
        PROJECTS,
        (
            "Layered dotfiles for Mac, Linux & Windows",
            "A flight log for my ADS-B antenna",
        ),
        strict=True,
    ):
        rows.append(
            text(x, y, repo, BLUE) + text(x + 125, y, data["tags"][repo], GOLD, 16)
        )
        if phone:
            y += 22
            rows.append(text(x, y, description, INK, 15))
        else:
            rows.append(text(x + 270, y, description, INK, 16))
        y += 30
    y += 9
    rows.append("</g>")
    prompt("ls ~/homelab/clusters", 2.1)
    rows.append('<g class="output" style="animation-delay:2.65s">')
    for cluster, role in (
        ("cygnus", "K3s · apps"),
        ("lyra", "Talos · five nodes"),
        ("vega", "Omni + Argo CD"),
    ):
        rows.append(text(x, y, cluster, BLUE, 16) + text(x + 110, y, role, DIM, 16))
        y += 24
    y += 15
    prompt("", 0)
    rows.append("</g>")
    height = y + 3
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"
 role="img" aria-label="D1srupt3d: Liam Gamache's projects, GitHub activity and homelab">
<style>
text {{font-family:Menlo,Consolas,monospace;white-space:pre}}
@media (prefers-reduced-motion: no-preference) {{
 .type {{transform-box:fill-box;animation:type .5s backwards}}
 .output {{animation:show .12s backwards}}
 .cursor {{animation:blink 1.1s steps(1) infinite}}
}}
@keyframes type {{from {{clip-path:inset(0 100% 0 0) fill-box}} to {{clip-path:inset(0) fill-box}}}}
@keyframes show {{from {{opacity:0}}}}
@keyframes blink {{50% {{opacity:0}}}}
</style>
<rect width="{width}" height="{height}" rx="13" fill="#0c111a"/>
<path d="M0 38V13Q0 0 13 0H{width - 13}Q{width} 0 {width} 13V38Z" fill="#1b2532"/>
{chr(10).join(rows)}
</svg>
"""


def build(refresh=False):
    data = snapshot() if refresh else json.loads(DATA.read_text())
    if refresh:
        DATA.write_text(json.dumps(data, indent=2) + "\n")
    for name, phone in (("terminal", False), ("terminal-phone", True)):
        svg = terminal(data, phone)
        (ASSETS / f"{name}.svg").write_text(svg)
        # Embedded SVGs do not always inherit the page's motion preference.
        still = svg[: svg.index("@media")] + svg[svg.index("</style>") :]
        (ASSETS / f"{name}-still.svg").write_text(still)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    build(parser.parse_args().refresh)
