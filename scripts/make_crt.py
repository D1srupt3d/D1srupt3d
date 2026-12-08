"""Generate the amber-CRT README visuals, matching d1srupt3d.dev.

Usage: python3 scripts/make_crt.py [assets_dir]   (defaults to the repo's assets/)
Writes crt-hero.svg, crt-projects.svg, crt-strata.svg, crt-homelab.svg, crt-statusbar.svg.
Everything animates with CSS + SMIL only, because GitHub strips scripts from README images.

Gotcha: browsers cache README images by URL, so when an image changes visibly in a way
visitors may already have cached, give it a new filename (GitHub's /raw/ redirect strips ?v=).
"""

import math
import random
import sys
from pathlib import Path
from xml.sax.saxutils import escape

# d1srupt3d.dev palette (tailwind.config.ts / globals.css)
AMBER, HOT, DIM = "#ffb000", "#ff7a00", "#a36d00"
BG, BORDER = "#0a0805", "#3a2a10"
TERM_BG = "#050402"
TEXT, MUTED, FAINT = "#e4e4e7", "#a1a1aa", "#71717a"
OK_BRIGHT, BAD = "#ffd27a", "#ff5f2e"

MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
CW13, CW14 = 7.85, 8.45  # approx glyph advance for 13px / 14px monospace

# Hero areas the background node network must stay out of: (x0, y0, x1, y1).
HERO_TEXT_BOXES = [(30, 40, 580, 340), (630, 40, 1150, 380)]


def style(extra=""):
    return f"""<style>
    text {{ font-family: {MONO}; white-space: pre; }}
    .flicker {{ animation: flicker 4s ease-in-out infinite; }}
    .cur {{ fill: {AMBER}; animation: blink 1.1s steps(1) infinite; }}
    .live {{ animation: blink 2.2s steps(1) infinite; }}
    @keyframes flicker {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.97; }} }}
    @keyframes blink {{ 0% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
    {extra}
    @media (prefers-reduced-motion: reduce) {{
      .flicker, .cur, .live, .glitch, .glitch-a, .glitch-b, .pulse, .crt-on {{ animation: none !important; }}
      .l {{ opacity: 1 !important; }}
      .typed {{ clip-path: none !important; }}
    }}
  </style>"""


def defs(w, h, loop, extra=""):
    return f"""<defs>
    <rect width="0" height="0"><animate id="loop" attributeName="x" values="0;0" begin="0s;loop.end" dur="{loop}s"/></rect>
    <pattern id="scan" width="4" height="3" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="{AMBER}" fill-opacity="0.05"/>
    </pattern>
    <radialGradient id="vig" cx="0.5" cy="0.5" r="0.75">
      <stop offset="0.6" stop-color="#000" stop-opacity="0"/>
      <stop offset="1" stop-color="#000" stop-opacity="0.35"/>
    </radialGradient>
    <filter id="glow" x="-5%" y="-30%" width="110%" height="160%">
      <feGaussianBlur in="SourceGraphic" stdDeviation="1.6" result="b"/>
      <feComponentTransfer in="b" result="soft"><feFuncA type="linear" slope="0.5"/></feComponentTransfer>
      <feMerge><feMergeNode in="soft"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath>
    {extra}
  </defs>"""


def overlay(w, h):
    """Scanlines + vignette over the whole image, like body::after / body::before on the site."""
    return (
        f'<rect width="{w}" height="{h}" fill="url(#scan)" pointer-events="none" clip-path="url(#frame)"/>'
        f'<rect width="{w}" height="{h}" fill="url(#vig)" pointer-events="none" clip-path="url(#frame)"/>'
    )


def window(x, y, w, h, title):
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{TERM_BG}" stroke="{BORDER}"/>'
        f'<path d="M{x} {y + 30} H{x + w}" stroke="{BORDER}"/>'
        f'<circle cx="{x + 18}" cy="{y + 15}" r="5" fill="#ff5f57"/>'
        f'<circle cx="{x + 34}" cy="{y + 15}" r="5" fill="#febc2e"/>'
        f'<circle cx="{x + 50}" cy="{y + 15}" r="5" fill="#28c840"/>'
        f'<text x="{x + 68}" y="{y + 19}" font-size="11.5" fill="{FAINT}">{escape(title)}</text>'
    )


class Timeline:
    """Lines that appear at given times inside a looping SMIL clock."""

    def __init__(self, loop):
        self.loop = loop
        self.clips = []
        self.n = 0

    def show(self, t):
        return f'<set attributeName="opacity" to="1" begin="loop.begin+{t}s" dur="{self.loop - t:.2f}s"/>'

    def line(self, x, y, segs, t, size=13):
        body = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for c, s in segs)
        return f'<g class="l" opacity="0">{self.show(t)}<text x="{x}" y="{y}" font-size="{size}">{body}</text></g>'

    def command(self, x, y, cmd, t, size=13, prompt=True):
        """The site's prompt: 'd1srupt3d main ❯ cmd', typed out."""
        cw = CW13 if size == 13 else CW14
        pre = [(AMBER, "d1srupt3d"), (DIM, " main"), (AMBER, " ❯ ")] if prompt else [(AMBER, "❯ ")]
        plen = sum(len(s) for _, s in pre)
        full = (plen + len(cmd) + 1) * cw + 6
        self.n += 1
        cid = f"type{self.n}"
        self.clips.append(
            f'<clipPath id="{cid}"><rect x="{x}" y="{y - size - 4}" height="{size + 10}" width="{full:.0f}">'
            f'<animate attributeName="width" values="{plen * cw:.0f};{full:.0f}" begin="loop.begin+{t}s" '
            f'dur="{max(0.35, len(cmd) * 0.035):.2f}s" fill="freeze"/></rect></clipPath>'
        )
        body = "".join(f'<tspan fill="{c}">{escape(s)}</tspan>' for c, s in pre)
        body += f'<tspan fill="{TEXT}">{escape(cmd)}</tspan>'
        return (
            f'<g class="l" opacity="0">{self.show(t)}<text class="typed" clip-path="url(#{cid})" '
            f'x="{x}" y="{y}" font-size="{size}">{body}</text></g>'
        )

    def cursor(self, x, y, t, size=13):
        return (
            f'<g class="l" opacity="0">{self.show(t)}'
            f'<rect class="cur" x="{x}" y="{y - size + 1}" width="8" height="{size + 2}" rx="1"/></g>'
        )


def svg(w, h, label, body, loop, extra_css="", extra_defs=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n  {style(extra_css)}\n  '
        f'{defs(w, h, loop, extra_defs)}\n  <g class="flicker">\n{body}\n  {overlay(w, h)}\n  </g>\n</svg>\n'
    )


def in_any_box(x, y, boxes, pad_x=0, pad_y=0):
    return any(x0 - pad_x <= x <= x1 + pad_x and y0 - pad_y <= y <= y1 + pad_y for x0, y0, x1, y1 in boxes)


def network(seed=7, count=40):
    """Background node network for the hero: nodes and edges that stay clear of the text areas."""
    rnd = random.Random(seed)
    nodes = []
    while len(nodes) < count:
        x, y = rnd.uniform(20, 1180), rnd.uniform(20, 400)
        if not in_any_box(x, y, HERO_TEXT_BOXES):
            nodes.append((x, y))
    edges = []
    for i, (ax, ay) in enumerate(nodes):
        near = sorted((math.dist((ax, ay), b), j) for j, b in enumerate(nodes) if j != i)[:2]
        for d, j in near:
            mx, my = (ax + nodes[j][0]) / 2, (ay + nodes[j][1]) / 2
            if d < 190 and (j, i) not in edges and not in_any_box(mx, my, HERO_TEXT_BOXES, 20, 10):
                edges.append((i, j))
    return nodes, edges


# ---------------------------------------------------------------- hero
def hero():
    W, H, LOOP = 1200, 440, 14
    tl = Timeline(LOOP)
    nodes, edges = network()
    net = [f'<g stroke="{AMBER}" stroke-opacity="0.12" stroke-width="1">']
    net += [f'<path d="M{nodes[i][0]:.0f} {nodes[i][1]:.0f} L{nodes[j][0]:.0f} {nodes[j][1]:.0f}"/>' for i, j in edges]
    net.append(f'</g><g fill="{AMBER}">')
    for k, (x, y) in enumerate(nodes):
        cls = ' class="pulse"' if k % 5 == 0 else ""
        delay = f' style="animation-delay:-{(k * 0.37) % 3:.2f}s"' if cls else ""
        net.append(
            f'<circle{cls}{delay} cx="{x:.0f}" cy="{y:.0f}" r="{2.2 if cls else 1.6}" '
            f'fill-opacity="{0.9 if cls else 0.45}"/>'
        )
    net.append("</g>")

    chip_text = "> ENGINEER --all-of-it"
    chip_w = len(chip_text) * 9.2 + 30
    headline = 'x="62" y="166" font-size="68" font-weight="700"'
    left = [
        (
            f'<rect x="64" y="62" width="{chip_w:.0f}" height="30" rx="15" fill="{AMBER}" fill-opacity="0.06" '
            f'stroke="{BORDER}"/>'
        ),
        f'<text x="79" y="82" font-size="12" letter-spacing="2" fill="{AMBER}">{chip_text}</text>',
        # glitching headline: two offset copies flash briefly, like .glitch-hover on the site
        f'<g class="glitch"><text class="glitch-a" {headline} fill="{HOT}" opacity="0">D1srupt3d</text>',
        f'<text class="glitch-b" {headline} fill="{AMBER}" opacity="0">D1srupt3d</text>',
        f'<text {headline} fill="#f4f4f5" filter="url(#glow)">D1srupt3d</text></g>',
        f'<text x="64" y="208" font-size="19" fill="{MUTED}">Infrastructure, written like software.</text>',
        tl.command(64, 262, "cat stack.conf", 0.8, size=14),
    ]
    conf = [
        ("lang", "Go · Python · Bash"),
        ("iac", "OpenTofu · Ansible · Packer"),
        ("k8s", "K3s · Talos · Argo CD · Cilium"),
        ("os", "Arch Linux, btw · macOS"),
    ]
    for i, (k, v) in enumerate(conf):
        left.append(tl.line(64, 290 + i * 24, [(DIM, f"{k:<7}"), (TEXT, v)], 1.5 + i * 0.12, size=14))
    left.append(tl.cursor(64 + 0 * CW14, 290 + 4 * 24 + 2, 2.2, size=14))

    wx, wy, ww, wh = 640, 52, 500, 318
    boot = [
        (FAINT, "D1SRUPT3D BIOS v3.6 - Phosphor(R) Amber Core", 0.1),
        (FAINT, "Copyright (C) 1985-2026, Gamache Heavy Industries", 0.25),
        (AMBER, "Memory Test: 640K OK (should be enough for anybody)", 0.7),
        (AMBER, "Detecting drives... [OK] /dev/homelab", 1.1),
        (AMBER, "Starting services:", 1.4),
        (AMBER, "  [OK] opnsense.service", 1.6),
        (AMBER, "  [OK] step-ca.service", 1.8),
        (AMBER, "  [OK] pocket-id.service", 2.0),
        (AMBER, "  [OK] argocd.service", 2.2),
        (AMBER, "  [OK] cilium.service", 2.4),
        (AMBER, "d1srupt3d login: visitor", 2.9),
    ]
    right = [window(wx, wy, ww, wh, "zsh - d1srupt3d.dev"), '<g class="crt-on" filter="url(#glow)">']
    for i, (c, s, t) in enumerate(boot):
        if s.startswith("  [OK]"):
            segs = [(TEXT, "  ["), (AMBER, "OK"), (TEXT, "] "), (AMBER, s[7:])]
        else:
            segs = [(c, s)]
        right.append(tl.line(wx + 18, wy + 56 + i * 22, segs, t))
    right.append(tl.cursor(wx + 18 + len("d1srupt3d login: visitor ") * CW13, wy + 56 + 10 * 22, 3.0))
    right.append("</g>")

    by = H - 30
    bar = [
        f'<rect x="0" y="{by}" width="{W}" height="30" fill="#0e0a04" clip-path="url(#frame)"/>',
        f'<path d="M0 {by} H{W}" stroke="{BORDER}"/>',
        f'<rect x="14" y="{by + 7}" width="88" height="17" fill="{AMBER}"/>',
        f'<text x="20" y="{by + 20}" font-size="12.5" font-weight="700" fill="{BG}">d1srupt3d</text>',
        (
            f'<text x="116" y="{by + 20}" font-size="12.5"><tspan fill="{AMBER}" filter="url(#glow)">0:home*</tspan>'
            f'<tspan fill="#52525b">  1:strata  2:skyledger  3:homelab</tspan></text>'
        ),
        f'<circle class="live" cx="{W - 92}" cy="{by + 15}" r="4" fill="{AMBER}"/>',
        f'<text x="{W - 80}" y="{by + 20}" font-size="12.5" fill="{FAINT}">online</text>',
    ]
    extra_css = f"""
    .pulse {{ animation: pulse 3s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    .glitch {{ animation: jitter 5s steps(1) infinite; }}
    .glitch-a {{ animation: ga 5s steps(1) infinite; }}
    .glitch-b {{ animation: gb 5s steps(1) infinite; }}
    @keyframes jitter {{ 0%, 90%, 94% {{ transform: none; }} 91% {{ transform: translateX(2px); }} 92.5% {{ transform: translateX(-2px); }} }}
    @keyframes ga {{ 0%, 90%, 94% {{ opacity: 0; transform: none; }} 91% {{ opacity: 0.9; transform: translateX(-3px); }} 92.5% {{ opacity: 0.9; transform: translateX(3px); }} }}
    @keyframes gb {{ 0%, 90%, 94% {{ opacity: 0; transform: none; }} 91% {{ opacity: 0.9; transform: translateX(3px); }} 92.5% {{ opacity: 0.9; transform: translateX(-3px); }} }}
    .crt-on {{ transform-box: fill-box; transform-origin: 50% 50%; animation: crt-on {LOOP}s cubic-bezier(0.22, 1, 0.36, 1) infinite; }}
    @keyframes crt-on {{ 0% {{ transform: scaleY(0.01); }} 3% {{ transform: scaleY(1); }} 100% {{ transform: none; }} }}
    """
    body = "\n".join(
        [
            f'<g clip-path="url(#frame)"><rect width="{W}" height="{H}" fill="{BG}"/>',
            *net,
            "</g>",
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{BORDER}"/>',
            *left,
            *right,
            *bar,
        ]
    )
    label = (
        "D1srupt3d: Infrastructure, written like software. A terminal boots the homelab: "
        "opnsense, step-ca, pocket-id, argocd and cilium services start OK."
    )
    return svg(W, H, label, body, LOOP, extra_css, "".join(tl.clips))


# ---------------------------------------------------------------- section header
def projects_header():
    W, H, LOOP = 1000, 74, 10
    tl = Timeline(LOOP)
    items = ["strata/", "skyledger/", "strata-dots/", "dotfiles-arch/"]
    body = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{BG}" stroke="{BORDER}"/>',
        tl.command(22, 30, "ls ~/projects", 0.3, size=14),
    ]
    segs = []
    for it in items:
        segs += [(AMBER, it), (TEXT, "   ")]
    body.append(f'<g filter="url(#glow)">{tl.line(22, 56, segs, 1.0, size=14)}</g>')
    body.append(tl.cursor(22 + (len("".join(s for _, s in segs))) * CW14, 56, 1.1, size=14))
    label = "ls ~/projects: strata, skyledger, strata-dots, dotfiles-arch"
    return svg(W, H, label, "\n".join(body), LOOP, "", "".join(tl.clips))


# ---------------------------------------------------------------- strata session
# Output copied from a real run of strata (main @ d3ba017) on the strata-dots template in a
# throwaway sandbox. Two hook echo lines after the last apply are left out; one hint line is wrapped.
STRATA_ROWS = [
    ("out", [(FAINT, "# ~/.zshrc was edited here, and the repo changed it too")], 0.3),
    ("cmd", "strata status", 1.0),
    ("out", [(AMBER, "update  "), (TEXT, "  .config/shell/aliases.sh")], 1.9),
    ("out", [(BAD, "conflict"), (TEXT, "  .zshrc")], 1.9),
    ("cmd", "strata apply", 3.0),
    ("out", [(BAD, "error:"), (TEXT, " refusing to overwrite local changes:")], 3.9),
    ("out", [(TEXT, "  "), (BAD, "conflict"), (TEXT, "  .zshrc")], 3.9),
    ("out", [(FAINT, "keep your version with 'strata add <file>', or")], 3.9),
    ("out", [(FAINT, "overwrite with 'strata apply --force'")], 3.9),
    ("cmd", "strata add .zshrc", 6.0),
    ("out", [(OK_BRIGHT, "added"), (TEXT, " .zshrc → base/.zshrc")], 6.9),
    ("cmd", "strata apply", 8.0),
    ("out", [(OK_BRIGHT, "wrote"), (TEXT, " .config/shell/aliases.sh")], 8.9),
    ("cmd", "strata status", 10.0),
    ("out", [(OK_BRIGHT, "clean:"), (TEXT, " 7 files up to date")], 10.9),
]


def strata():
    W, LOOP = 540, 17
    tl = Timeline(LOOP)
    x, y0, step = 20, 62, 22
    H = y0 + step * len(STRATA_ROWS) + 20
    body = [window(0.5, 0.5, W - 1, H - 1, "zsh - ~/dotfiles"), '<g filter="url(#glow)">']
    for i, (kind, data, t) in enumerate(STRATA_ROWS):
        y = y0 + step * i
        body.append(tl.command(x, y, data, t, prompt=False) if kind == "cmd" else tl.line(x, y, data, t))
    body.append(tl.line(x, y0 + step * len(STRATA_ROWS), [(AMBER, "❯ ")], 11.8))
    body.append(tl.cursor(x + 2 * CW13, y0 + step * len(STRATA_ROWS), 11.8))
    body.append("</g>")
    label = "strata demo: apply refuses to overwrite a locally edited .zshrc, strata add keeps the edit, then apply finishes cleanly."
    return svg(W, H, label, "\n".join(body), LOOP, "", "".join(tl.clips))


# ---------------------------------------------------------------- homelab
HOMELAB_BLOCKS = [
    (
        "cat ~/homelab/rules.conf",
        0.4,
        [
            ("deploys", "only from a GPG-signed approval commit; Argo CD and Semaphore fail closed"),
            ("secrets", "1Password only, delivered at runtime by External Secrets; gitleaks on every commit"),
            ("network", "default deny, with an explicit Cilium policy for every app"),
            ("backups", "each guest's tier is a tag in OpenTofu; restore drills in progress"),
        ],
    ),
    (
        "cat ~/homelab/clusters.conf",
        4.2,
        [
            ("cygnus", "K3s            runs today's apps"),
            ("lyra", "Talos + Omni   five self-healing nodes for new apps"),
            ("vega", "Talos          management: Omni and Argo CD, no apps"),
        ],
    ),
    (
        "cat ~/.plan",
        7.6,
        [
            ("now", "moving workloads onto lyra · breaking things on purpose in restore drills"),
            ("next", "learning Rust, slowly"),
        ],
    ),
]


def homelab():
    W, LOOP = 1000, 16
    tl = Timeline(LOOP)
    x, step = 22, 24
    body = []
    y = 64
    for cmd, t, rows in HOMELAB_BLOCKS:
        body.append(tl.command(x, y, cmd, t, size=14))
        y += step
        for i, (k, v) in enumerate(rows):
            body.append(tl.line(x, y, [(DIM, f"{k:<10}"), (TEXT, v)], t + 0.8 + i * 0.15, size=14))
            y += step
        y += 10
    body.append(tl.command(x, y, "", 9.6, size=14))
    cx = x + len("d1srupt3d main ❯ ") * CW14
    body.append(tl.cursor(cx, y, 9.6, size=14))
    H = y + 26
    label = (
        "Homelab rules: deploys only from a GPG-signed commit; secrets only in 1Password; default-deny "
        "network with per-app Cilium policies; backup tiers set in OpenTofu. Clusters: cygnus (K3s, apps), "
        "lyra (Talos + Omni, five self-healing nodes), vega (management). Plan: moving workloads onto lyra, "
        "restore drills, learning Rust."
    )
    content = "\n".join([window(0.5, 0.5, W - 1, H - 1, "zsh - homelab"), '<g filter="url(#glow)">', *body, "</g>"])
    return svg(W, H, label, content, LOOP, "", "".join(tl.clips))


# ---------------------------------------------------------------- footer status bar
def statusbar():
    W, H = 1000, 30
    body = "\n".join(
        [
            f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="6" fill="#0e0a04" stroke="{BORDER}"/>',
            f'<rect x="8" y="7" width="88" height="17" fill="{AMBER}"/>',
            f'<text x="14" y="20" font-size="12.5" font-weight="700" fill="{BG}">d1srupt3d</text>',
            (
                f'<text x="110" y="20" font-size="12.5"><tspan fill="#52525b">0:home  1:strata  2:skyledger  </tspan>'
                f'<tspan fill="{AMBER}" filter="url(#glow)">3:homelab*</tspan></text>'
            ),
            (
                f'<text x="{W - 14}" y="20" font-size="12.5" text-anchor="end"><tspan fill="{FAINT}">say hi ↗ </tspan>'
                f'<tspan fill="{AMBER}">d1srupt3d.dev</tspan></text>'
            ),
            f'<circle class="live" cx="{W - 196}" cy="15" r="4" fill="{AMBER}"/>',
        ]
    )
    return svg(W, H, "tmux status bar: d1srupt3d. Say hi at d1srupt3d.dev", body, 10)


BUILDERS = {
    "crt-hero.svg": hero,
    "crt-projects.svg": projects_header,
    "crt-strata.svg": strata,
    "crt-homelab.svg": homelab,
    "crt-statusbar.svg": statusbar,
}


def build_all():
    """Return {filename: svg text} for every visual."""
    return {name: build() for name, build in BUILDERS.items()}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    out = Path(argv[0]) if argv else Path(__file__).resolve().parent.parent / "assets"
    out.mkdir(parents=True, exist_ok=True)
    for name, content in build_all().items():
        (out / name).write_text(content, encoding="utf-8")
        print(f"wrote {name} ({len(content)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
