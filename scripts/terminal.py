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
INK, GREEN, BLUE, GOLD, DIM = "#f1eaff", "#71f4d3", "#b4a1ff", "#ffbd88", "#b7afce"
PINK, NIGHT = "#ff87bb", "#110f20"
LEVELS = ("#28233c", "#594598", "#a077eb", "#fc81b4", "#ffd093")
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


def dusk(width):
    # Draw on a common canvas so the antenna and the sun stay aligned on phones.
    stars = "".join(
        f'<path d="M{x} {y}h6m-3 -3v6" stroke="{INK}" class="star" style="animation-delay:-{i * 0.7}s"/>'
        for i, (x, y) in enumerate(
            [
                (185, 22),
                (352, 17),
                (497, 46),
                (545, 20),
                (601, 75),
                (749, 19),
                (796, 51),
            ]
        )
    )
    buildings = []
    for i, h in enumerate(
        (24, 18, 32, 46, 31, 43, 56, 29, 38, 26, 15, 34, 28, 52, 39, 64, 32, 46, 71)
    ):
        left = 460 + i * 20
        buildings.append(f'<path d="M{left} 186v-{h}h20v{h}" fill="{NIGHT}"/>')
        for j in range(h // 9 - 1):
            if (i + j) % 3:
                buildings.append(
                    f'<path d="M{left + 4 + j % 2 * 8} {192 - h + j * 8}h4" stroke="{GOLD if i % 3 else PINK}" stroke-width="3"/>'
                )
    return f"""<defs>
<linearGradient id="sky" x2="0" y2="1">
 <stop stop-color="#191530"/><stop offset=".48" stop-color="#633785"/>
 <stop offset=".78" stop-color="#dc609a"/><stop offset="1" stop-color="#ffbc88"/>
</linearGradient>
<linearGradient id="fade">
 <stop stop-color="{NIGHT}"/><stop offset=".45" stop-color="{NIGHT}" stop-opacity=".94"/>
 <stop offset=".78" stop-color="{NIGHT}" stop-opacity="0"/>
</linearGradient>
<linearGradient id="horizon" x2="0" y2="1">
 <stop stop-color="{NIGHT}" stop-opacity="0"/><stop offset="1" stop-color="{NIGHT}"/>
</linearGradient>
<linearGradient id="sun" x2="0" y2="1">
 <stop stop-color="#fff3b4"/><stop offset="1" stop-color="#ff668d"/>
</linearGradient>
<clipPath id="disc"><circle cx="679" cy="102" r="59"/></clipPath>
</defs>
<g transform="translate(0 38) scale({width / 820})">
 <rect width="820" height="186" fill="url(#sky)"/>
 <circle cx="679" cy="102" r="78" fill="#ffb07c" opacity=".12"/>
 <path clip-path="url(#disc)" fill="url(#sun)" d="M620 43h118v55H620zM620 100h118v9H620zM620 112h118v8H620zM620 124h118v7H620zM620 136h118v6H620zM620 148h118v5H620z"/>
 <path fill="#683f83" d="M450 186v-65l67 -40 25 23 17 -8 54 33 26 -14 38 27 42 -22 22 8 79 -53v111Z"/>
 <path fill="#392953" d="M460 186v-62l84 -20 70 41 22 -8 45 22 66 -51 18 5 55 -24v97Z"/>
 {"".join(buildings)}
 <path d="M577 136l12 -66 12 66M582 110h14l-11 -17h8l-14 35h20L586 99" stroke="{NIGHT}" stroke-width="3" fill="none"/>
 <circle class="star" cx="589" cy="69" r="4" fill="{PINK}"/>
 <g class="flight" fill="{INK}"><path d="M515 59l24 -9 -11 -8 5 -2 17 6 12 -3q8 0 2 4l-14 5 -11 14 -5 1 5 -12 -22 6 -6 -5 3 -1z"/>
 <path d="M509 60l-135 40" stroke="{INK}" stroke-dasharray="3 5" opacity=".65"/></g>
 <rect width="820" height="186" fill="url(#fade)"/>
 <rect y="136" width="820" height="50" fill="url(#horizon)"/>
 {stars}
</g>"""


def status(width, y):
    return f"""<g transform="translate(0 {y})">
 <path fill="#27213f" d="M0 0h{width}v21q0 13 -13 13H13Q0 34 0 21Z"/>
 <path fill="{BLUE}" d="M0 0h97l13 17 -13 17H13Q0 34 0 21Z"/>
 {text(16, 22, "homelab", NIGHT, 15, 'font-weight="bold"')}
 {text(123, 22, "1:zsh*", GREEN, 15)}
 {text(197, 22, "2:logs", DIM, 15)}
 <path fill="{PINK}" d="M{width - 148} 0h148v21q0 13 -13 13h-135l-13 -17Z"/>
 {text(width - 136, 22, "d1srupt3d.dev", NIGHT, 15, 'font-weight="bold"')}
</g>"""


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
        rows.append(
            f'<path d="M{x} {y - 17}h27l9 12 -9 12h-27Z" fill="{BLUE}"/>'
            + text(x + 8, y, "~", NIGHT)
            + text(x + 37, y, "❯", PINK)
        )
        if command:
            rows.append(
                f'<g class="type" style="animation-delay:{delay}s;animation-timing-function:steps({len(command)})">'
                + text(x + 57, y, command)
                + "</g>"
            )
        else:
            rows.append(
                f'<rect class="cursor" x="{x + 57}" y="{y - 15}" width="10" height="19" fill="{GREEN}"/>'
            )
        rows.append("</g>")
        y += 29

    def line(value, color=INK):
        nonlocal y
        rows.append(text(x, y, value, color, 16))
        y += 24

    rows.append(dusk(width))
    if phone:
        y = 61
    prompt("whoami", 0)
    rows.append('<g class="output" style="animation-delay:.55s">')
    y = 80 if phone else 109
    if phone:
        rows.append('<g transform="translate(4 0) scale(.83 1)">')
    for part, shade in zip(
        LOGO.splitlines(),
        ("#fff3ba", GOLD, "#ff9b98", PINK, "#da94ff", BLUE),
        strict=True,
    ):
        rows.append(
            text(
                x,
                y,
                part,
                shade,
                10 if phone else 16,
                'xml:space="preserve" font-weight="bold"',
            )
        )
        y += 10 if phone else 17
    if phone:
        rows.append("</g>")
    y = 164 if phone else 249
    line("Liam Gamache · Infrastructure Engineer", INK)
    line("Commonwealth Fusion Systems", DIM)
    y += 15
    rows.append("</g>")
    prompt("gh activity --graph", 0.7)
    rows.append('<g class="output" style="animation-delay:1.25s">')
    rows.append(calendar(data["levels"], y - 6, phone))
    y += 78 if phone else 115
    rows.append(text(x, y, f"{42 if phone else 52} weeks · {data['through']}", DIM, 14))
    for i, color in enumerate(LEVELS):
        rows.append(
            f'<rect x="{width - x - 80 + i * 17}" y="{y - 11}" width="12" height="12" rx="2" fill="{color}"/>'
        )
    y += 24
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
            text(x, y, repo, GREEN) + text(x + 125, y, data["tags"][repo], GOLD, 16)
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
        rows.append(
            text(x, y, "├─ " if cluster != "vega" else "└─ ", BLUE, 16)
            + text(x + 32, y, cluster, PINK, 16)
            + text(x + 132, y, role, DIM, 16)
        )
        y += 24
    y += 15
    prompt("", 0)
    rows.append("</g>")
    rows.append(status(width, y))
    height = y + 34
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}"
 role="img" aria-label="D1srupt3d: Liam Gamache's projects, GitHub activity and homelab">
<style>
text {{font-family:Menlo,Consolas,monospace;white-space:pre}}
@media (prefers-reduced-motion: no-preference) {{
 .type {{transform-box:fill-box;animation:type .5s backwards}}
 .output {{animation:show .12s backwards}}
 .cursor {{animation:blink 1.1s steps(1) infinite}}
 .star {{animation:twinkle 3s ease-in-out infinite}}
 .flight {{animation:glide 14s ease-in-out infinite alternate}}
}}
@keyframes twinkle {{50% {{opacity:.25}}}}
@keyframes glide {{to {{transform:translate(75px,-22px)}}}}
@keyframes type {{from {{clip-path:inset(0 100% 0 0) fill-box}} to {{clip-path:inset(0) fill-box}}}}
@keyframes show {{from {{opacity:0}}}}
@keyframes blink {{50% {{opacity:0}}}}
</style>
<rect width="{width}" height="{height}" rx="13" fill="{NIGHT}"/>
<path d="M0 38V13Q0 0 13 0H{width - 13}Q{width} 0 {width} 13V38Z" fill="#27213f"/>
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
