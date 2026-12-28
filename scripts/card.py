"""uv run scripts/card.py [--refresh] builds the profile from saved or public GitHub data."""

import argparse
import json
import re
from datetime import date, timedelta
from html import escape
from pathlib import Path
from textwrap import wrap
from urllib.request import urlopen

from make_crt import AMBER, BG, BORDER, MONO, MUTED, OK_BRIGHT, TEXT, planet, sky_chart, starfield

DATA = Path(__file__).with_name("activity.json")
ASSETS = DATA.parents[1] / "assets"
LEVELS = ("#292014", "#724311", "#b8630c", AMBER, "#ffe5a6")


def public(url):
    with urlopen(url, timeout=15) as response:
        return response.read().decode()


def snapshot():
    page = public("https://github.com/users/D1srupt3d/contributions")
    days = dict(re.findall(r'data-date="([\d-]+)"[^>]*data-level="([0-4])"', page))
    end = date.fromisoformat(max(days))
    start = end - timedelta(days=(end.weekday() + 1) % 7 + 51 * 7)
    levels = "".join(days[str(start + timedelta(days=i))] for i in range((end - start).days + 1))
    tags = {}
    for repo in ("strata", "skyledger"):
        release = public(f"https://api.github.com/repos/D1srupt3d/{repo}/releases/latest")
        tags[repo] = json.loads(release)["tag_name"]
    return {"through": str(end), "levels": levels, "tags": tags}


def text(x, y, value, color=TEXT, size=18, attrs=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>{escape(value)}</text>'


def graph(levels, y, width):
    pitch = (width - 60) // 52
    left = (width - pitch * 52) // 2
    return "".join(
        f'<rect x="{left + i // 7 * pitch}" y="{y + i % 7 * pitch}" width="{pitch - 2}" height="{pitch - 2}" '
        f'rx="1.5" fill="{LEVELS[int(level)]}"/>'
        for i, level in enumerate(levels)
    )


MOTION = """
@media (prefers-reduced-motion: no-preference) {
 .type {animation: type .45s backwards}
 .cur {animation: blink 1.1s steps(1) infinite}
 .pulse, .beacon {animation: shimmer 2.8s ease-in-out infinite}
}
@keyframes blink {50% {opacity:0}}
@keyframes shimmer {50% {opacity:.22}}
@keyframes type {from {clip-path: inset(0 100% 0 0) fill-box} to {clip-path: inset(0) fill-box}}
"""


def render(data, phone=False, still=False):
    w, margin, font = (444, 19, 16) if phone else (840, 32, 18)
    header = 212 if phone else 270
    rows = [
        starfield(w, header, 150 if phone else 260),
        f'<path d="M0 0H{w}V40H0Z" fill="#21180c"/>',
        *[
            f'<circle cx="{20 + 19 * i}" cy="20" r="6" fill="{c}"/>'
            for i, c in enumerate(("#ff6059", AMBER, "#6cbe65"))
        ],
        text(w // 2, 26, "d1srupt3d@homelab : zsh", OK_BRIGHT, 15, 'text-anchor="middle"'),
        planet(363, 107, 0.77) if phone else planet(667, 148, 1.63),
        text(margin, 78 if phone else 89, "> ENGINEER --all-of-it", AMBER, font),
        text(margin - 2, 133 if phone else 168, "D1srupt3d", "#fff4dc", 45 if phone else 79, 'font-weight="bold"'),
        text(margin, 174 if phone else 209, "Liam Gamache · Infrastructure Engineer", OK_BRIGHT, font),
        text(margin, 199 if phone else 237, "Commonwealth Fusion Systems", TEXT, font),
    ]
    y = header
    delay = 0

    def prompt(command):
        nonlocal y, delay
        y += 18
        rows.append(f'<path d="M{margin} {y}H{w - margin}" stroke="{BORDER}"/>')
        y += 36
        rows.append(f'<path d="M{margin} {y - 18}h27l10 13 -10 13h-27Z" fill="{AMBER}"/>')
        rows.append(text(margin + 8, y, "~", BG, 18))
        attrs = f'class="type" style="animation-delay:{delay:.2f}s;animation-timing-function:steps({len(command)})"'
        rows.append(text(margin + 49, y, command, "#fff6e1", font + 1, attrs))
        delay += 0.5
        y += 34

    def field(key, value, cols=None):
        nonlocal y
        offset = 91 if phone else 127
        rows.append(text(margin, y, key, AMBER, font))
        for line in wrap(value, cols or (31 if phone else 58), break_on_hyphens=False):
            rows.append(text(margin + offset, y, line, TEXT, font))
            y += 23 if phone else 27
        if phone:
            y += 5

    prompt("cat stack.conf")
    field("lang", "Go · Python · Bash")
    field("infra", "OpenTofu · Ansible · Packer")
    field("k8s", "K3s · Talos · Argo CD · Cilium")
    field("data", "TrueNAS · CloudNativePG · TimescaleDB")
    field("observe", "Prometheus · Grafana · Loki")
    field("os", "Arch Linux, btw · macOS")
    prompt("gh activity --graph")
    rows.append(graph(data["levels"], y - 9, w))
    y += 7 * ((w - 60) // 52) + 14
    rows.append(text(margin, y, f"52 weeks · through {data['through']}", MUTED, font - 1))
    for i, color in enumerate(LEVELS):
        rows.append(f'<rect x="{w - margin - 80 + i * 17}" y="{y - 12}" width="12" height="12" rx="2" fill="{color}"/>')
    y += 15
    prompt("ls ~/projects")
    for repo, lines in (
        (
            "strata",
            (
                "Layer plain folders for macOS, Linux and Windows.",
                "Keep local edits safe when dotfiles change upstream.",
            ),
        ),
        (
            "skyledger",
            (
                "Turn live ADS-B traffic and receiver history into a",
                "flight log with Go, TimescaleDB, Grafana and Helm.",
            ),
        ),
    ):
        rows.append(text(margin, y, repo, AMBER, font + 2, 'font-weight="bold"'))
        rows.append(text(margin + 134, y, data["tags"][repo], OK_BRIGHT, font))
        y += 26
        for line in wrap(" ".join(lines), 41 if phone else 69):
            rows.append(text(margin, y, line, TEXT, font))
            y += 24
        y += 10
    prompt("cat ~/homelab/clusters.conf")
    if phone:
        rows.append(sky_chart(121, y - 10))
        y += 276
    else:
        rows.append(sky_chart(585, y - 21, 1.08))
    start = y
    cols = 30 if phone else 37
    field("hosts", "Proxmox · OPNsense · TrueNAS", cols)
    field("cygnus", "K3s runs my existing apps while I move them to Lyra.", cols)
    field("lyra", "Five self-healing Talos nodes managed by Omni.", cols)
    field("vega", "Runs Omni and Argo CD so I can rebuild app clusters separately.", cols)
    y = max(y, start + 255)
    prompt("cat ~/homelab/rules.conf")
    field("deploys", "Argo CD and Semaphore require GPG-signed approval.")
    field("secrets", "External Secrets pulls from 1Password at runtime.")
    field("checks", "Gitleaks scans every commit.")
    field("network", "Cilium denies traffic until an app policy allows it.")
    field("backups", "OpenTofu tags set backup tiers. I practice restores.")
    field("services", "OPNsense · step-ca · Pocket ID · Argo CD · Cilium")
    prompt("cat ~/.plan")
    field("home", "Photos, Minecraft and every plane my antenna hears.")
    field("now", "Move apps to Lyra and practice restores.")
    field("next", "Learn Rust, slowly.")
    rows.append(text(margin, y + 14, "❯", AMBER, 20))
    rows.append(f'<rect x="{margin + 22}" y="{y - 2}" width="10" height="19" class="cur" fill="{OK_BRIGHT}"/>')
    y += 37
    rows.extend(
        [
            f'<path d="M0 {y}h{w}v39H0Z" fill="#261b0b"/>',
            f'<path d="M0 {y}h105l14 19 -14 20H0Z" fill="{AMBER}"/>',
            text(15, y + 25, "homelab", BG, 17, 'font-weight="bold"'),
            text(136, y + 25, "1:zsh*" if phone else "1:zsh*   2:strata   3:skyledger   4:logs", OK_BRIGHT, 16),
            text(w - 17, y + 25, "d1srupt3d.dev", AMBER, 16, 'text-anchor="end"'),
        ]
    )
    height = y + 39
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {height}" role="img"
 aria-label="D1srupt3d | Stack, activity, projects and homelab">
<style>text {{font-family:{MONO};white-space:pre}}{"" if still else MOTION}</style>
<defs>
 <clipPath id="card"><rect width="{w}" height="{height}" rx="15"/></clipPath>
 <filter id="glow"><feGaussianBlur stdDeviation=".55"/></filter>
 <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
  <rect width="4" height="1" fill="{AMBER}" opacity=".04"/>
 </pattern>
</defs>
<g clip-path="url(#card)">
<rect width="{w}" height="{height}" fill="{BG}"/>
{chr(10).join(rows)}
<rect width="{w}" height="{height}" fill="url(#scan)"/>
</g>
</svg>
"""


def build(refresh=False):
    data = snapshot() if refresh else json.loads(DATA.read_text())
    if refresh:
        DATA.write_text(json.dumps(data, indent=2) + "\n")
    for phone in (False, True):
        for still in (False, True):
            name = "card" + ("-phone" if phone else "") + ("-still" if still else "")
            (ASSETS / f"{name}.svg").write_text(render(data, phone, still))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true")
    build(parser.parse_args().refresh)
