"""Regenerate the profile: uv run scripts/mission.py"""

from html import escape
from pathlib import Path

CYAN = "#52f4ed"
AMBER = "#ffc26b"
WHITE = "#f0f8ff"
MUTED = "#aec8db"
ASSETS = Path(__file__).resolve().parents[1] / "assets"


def text(x, y, value, size=20, color=WHITE, attrs=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {attrs}>{escape(value)}</text>'


def panel(height, title, body):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}"
 role="img" aria-label="{escape(title)}">
<style>
text {{ font-family: Menlo, Consolas, monospace }}
.heading {{ font-family: Helvetica, Arial, sans-serif; font-weight: 700 }}
.sweep {{ transform-origin: 708px 150px; animation: spin 10s linear infinite }}
.light {{ animation: pulse 3s ease-in-out infinite }}
.flow {{ animation: travel 5s linear infinite }}
@keyframes spin {{ to {{ transform: rotate(360deg) }} }}
@keyframes pulse {{ 50% {{ opacity: .38 }} }}
@keyframes travel {{ to {{ stroke-dashoffset: -120 }} }}
@media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important }} }}
</style>
<defs>
 <linearGradient id="night" x2="1" y2=".4">
  <stop stop-color="#080f1c"/><stop offset="1" stop-color="#0c2536"/>
 </linearGradient>
 <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse">
  <path d="M30 0H0V30" fill="none" stroke="#70cde9" opacity=".13"/>
 </pattern>
</defs>
<rect width="900" height="{height}" rx="16" fill="url(#night)"/>
<rect width="900" height="{height}" rx="16" fill="url(#grid)"/>
{body}
</svg>
"""


def radar():
    ticks = "".join(
        f'<path transform="rotate({a})" d="M0 -137v{10 if a % 30 == 0 else 4}"/>'
        for a in range(0, 360, 5)
    )
    beam = "".join(
        f'<path d="M708 150h122" transform="rotate({a} 708 150)" opacity="{(a + 88) / 180:.3f}"/>'
        for a in range(-88, -40)
    )
    targets = "".join(
        f'<circle cx="{x}" cy="{y}" r="12" fill="none" stroke="{color}" opacity=".4"/>'
        f'<circle class="light" cx="{x}" cy="{y}" r="5" fill="{color}"/>'
        for x, y, color in [(750, 89, AMBER), (627, 125, CYAN), (736, 237, CYAN)]
    )
    return panel(
        300,
        "D1srupt3d | Infrastructure Engineer at Commonwealth Fusion Systems",
        f"""<g transform="translate(708 150)" stroke="#498697" fill="none">
 {ticks}
 <circle r="122"/><circle r="90"/><circle r="60"/><circle r="30"/>
 <path d="M-122 0H122M0 -122V122M-86 -86L86 86M-86 86L86 -86" opacity=".6"/>
</g>
<g class="sweep" stroke="{CYAN}" stroke-width="2.5">{beam}
 <path d="M708 150l93 -78"/>
</g>
<path d="M606 150l21 -25M719 74l31 15M770 211l-34 26" stroke="{MUTED}" stroke-dasharray="3 5"/>
{targets}
<circle cx="708" cy="150" r="4" fill="{WHITE}"/>
<path d="M42 49h40" stroke="{AMBER}" stroke-width="4"/>
{text(98, 55, "MISSION CONTROL", 18, CYAN, 'letter-spacing="4"')}
{text(38, 144, "D1srupt3d", 86, WHITE, 'class="heading" letter-spacing="-3"')}
{text(42, 191, "Infrastructure Engineer", 29, CYAN)}
{text(42, 226, "Commonwealth Fusion Systems", 24, MUTED)}
<circle class="light" cx="49" cy="262" r="5" fill="{AMBER}"/>
{text(66, 268, "SYSTEMS ONLINE", 16, MUTED, 'letter-spacing="2"')}""",
    )


def strata():
    # Abridged from the strata-dots sandbox run with strata d3ba017.
    rows = [
        ("$ strata apply", CYAN),
        ("error: refusing to overwrite local changes:", AMBER),
        ("  conflict  .zshrc", AMBER),
        ("$ strata add .zshrc", CYAN),
        ("added .zshrc → base/.zshrc", WHITE),
        ("$ strata apply", CYAN),
        ("$ strata status", CYAN),
        ("clean: 7 files up to date", WHITE),
    ]
    terminal = "".join(
        text(32, 43 + i * 31, line, 22, color, 'xml:space="preserve"')
        for i, (line, color) in enumerate(rows)
    )
    layers = "".join(
        f'<path d="M731 {y}l108 45 -108 45 -108 -45Z" fill="#0b2236" stroke="{color}" stroke-width="2"/>'
        + text(731, y + 52, name, 20, color, 'text-anchor="middle"')
        for y, name, color in [
            (154, "base/", MUTED),
            (100, "work/", CYAN),
            (46, "~/", AMBER),
        ]
    )
    return panel(
        296,
        "Strata saves a local edit before applying the remaining changes",
        terminal
        + f'<path class="light" stroke="{CYAN}" stroke-width="3" d="M370 265h14"/>'
        + layers,
    )


def flights():
    tracks = ""
    for x, y, angle, color, label in [
        (244, 82, 58, CYAN, "FL 340"),
        (504, 175, 140, AMBER, "FL 270"),
        (750, 83, -62, WHITE, "FL 380"),
    ]:
        tracks += f"""<g transform="translate({x} {y}) rotate({angle})" fill="{color}">
 <path d="M0 32V380" stroke="{color}" stroke-width="2" stroke-dasharray="4 8" class="flow"/>
 <path d="M0 -26Q4 -25 4 -6L24 6V11L4 5L3 17L10 22V25L0 23L-10 25V22L-3 17L-4 5L-24 11V6L-4 -6Q-4 -25 0 -26"/>
</g>"""
        tracks += text(x + 35, y - 17, label, 20, color)
    return panel(
        240,
        "Skyledger | Illustration of three aircraft at different flight levels",
        f"""<g transform="translate(375 320)" fill="none" stroke="#356173">
 <circle r="175"/><circle r="235"/><circle r="295"/>
</g>
{tracks}
{text(30, 39, "ADS-B / DEMO", 18, MUTED)}
{text(643, 214, "VIEW DASHBOARD ↗", 22, CYAN)}""",
    )


def clusters():
    body = text(
        450, 45, "KUBERNETES", 22, MUTED, 'text-anchor="middle" letter-spacing="4"'
    )
    trunk = "M450 60V110M160 110V82H740V110"
    body += f"""<g fill="none" stroke-width="3">
 <path d="{trunk}" stroke="#31596c"/>
 <path d="{trunk}" stroke="{CYAN}" stroke-dasharray="12 48" class="flow"/>
</g>"""
    for x, name, platform, role in [
        (160, "Cygnus", "K3s", "Applications"),
        (450, "Lyra", "Talos", "Five nodes"),
        (740, "Vega", "Management", "Omni + Argo CD"),
    ]:
        body += f"""<g transform="translate({x} 110)" text-anchor="middle">
 <rect x="-130" width="260" height="149" rx="10" fill="#0a1727" stroke="#407486"/>
 <circle r="6" fill="{AMBER}"/>
 {text(0, 51, name, 34, CYAN, 'class="heading"')}
 {text(0, 89, platform, 24)}
 {text(0, 121, role, 23, MUTED)}
</g>"""
    return panel(288, "Kubernetes clusters: Cygnus, Lyra and Vega", body)


def status():
    return panel(
        72,
        "All systems nominal | d1srupt3d.dev",
        f'<circle class="light" cx="36" cy="36" r="7" fill="{CYAN}"/>'
        + text(60, 44, "ALL SYSTEMS NOMINAL", 23, WHITE)
        + text(863, 44, "d1srupt3d.dev ↗", 23, CYAN, 'text-anchor="end"'),
    )


def build(directory=ASSETS):
    for render in (radar, strata, flights, clusters, status):
        (directory / f"{render.__name__}.svg").write_text(render(), encoding="utf-8")


if __name__ == "__main__":
    build()
