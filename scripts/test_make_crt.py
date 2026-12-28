"""Behavior tests for scripts/make_crt.py.

Run: uv run --with pytest --with pytest-cov pytest scripts --cov=make_crt --cov-report=term-missing
"""

import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import make_crt
import pytest

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SVG_NS = "{http://www.w3.org/2000/svg}"


@pytest.fixture(scope="module")
def built():
    return make_crt.build_all()


def test_committed_assets_match_the_generator(built):
    # Fails if someone edits an SVG by hand or changes the generator without regenerating.
    for name, content in built.items():
        assert (ASSETS / name).read_text(encoding="utf-8") == content, f"{name} is out of date: rerun make_crt.py"


def test_every_svg_is_well_formed_with_alt_text(built):
    assert set(built) == {
        "astra-hero.svg",
        "crt-projects.svg",
        "crt-strata.svg",
        "astra-homelab.svg",
        "crt-statusbar.svg",
    }
    for name, content in built.items():
        root = ET.fromstring(content)
        assert root.tag == f"{SVG_NS}svg", name
        assert root.get("role") == "img", name
        assert len(root.get("aria-label", "")) > 20, f"{name} needs a real description for screen readers"


def test_no_scripts_and_reduced_motion_respected(built):
    for name, content in built.items():
        assert "<script" not in content, name  # GitHub strips scripts; the animation must not depend on one
        assert "@media (prefers-reduced-motion: reduce)" in content, name
        assert ".l { opacity: 1 !important; }" in content, name


def test_no_em_or_en_dashes(built):
    for name, content in built.items():
        assert "\N{EM DASH}" not in content and "\N{EN DASH}" not in content, name


def test_every_line_appears_inside_its_loop_and_stays_until_it_ends(built):
    for name, content in built.items():
        loop = float(re.search(r'id="loop"[^>]*dur="([\d.]+)s"', content).group(1))
        sets = re.findall(
            r'<set attributeName="opacity" to="1" begin="loop\.begin\+([\d.]+)s" dur="([\d.]+)s"/>', content
        )
        for begin, dur in sets:
            begin, dur = float(begin), float(dur)
            assert 0 <= begin < loop, f"{name}: a line appears after the loop restarts"
            assert begin + dur == pytest.approx(loop, abs=0.01), f"{name}: a line vanishes before the loop ends"


def test_network_is_deterministic_and_stays_off_the_text():
    nodes, edges = make_crt.network()
    assert (nodes, edges) == make_crt.network(), "same seed must give the same picture, or every run rewrites the hero"
    assert len(nodes) == 40 and edges
    for x, y in nodes:
        assert not make_crt.in_any_box(x, y, make_crt.HERO_TEXT_BOXES)
    for i, j in edges:
        mx, my = (nodes[i][0] + nodes[j][0]) / 2, (nodes[i][1] + nodes[j][1]) / 2
        assert not make_crt.in_any_box(mx, my, make_crt.HERO_TEXT_BOXES, 20, 10)
        assert (j, i) not in edges, "each edge is drawn once"


def test_in_any_box_honours_padding():
    boxes = [(10, 10, 20, 20)]
    assert make_crt.in_any_box(15, 15, boxes)
    assert not make_crt.in_any_box(25, 15, boxes)
    assert make_crt.in_any_box(25, 15, boxes, pad_x=5)
    assert not make_crt.in_any_box(15, 25, boxes, pad_x=5)
    assert make_crt.in_any_box(15, 25, boxes, pad_y=5)


def test_typed_command_reveals_from_the_prompt_to_the_whole_line():
    tl = make_crt.Timeline(10)
    out = tl.command(0, 20, "ls ~/projects", 1.5, size=14)
    assert "ls ~/projects" in out and "d1srupt3d" in out and "❯" in out
    start, end = map(float, re.search(r'values="([\d.]+);([\d.]+)"', tl.clips[0]).groups())
    assert 0 < start < end, "typing starts after the prompt and grows to the full command"
    assert 'begin="loop.begin+1.5s"' in tl.clips[0]
    short = tl.command(0, 40, "x", 2, prompt=False)
    assert "d1srupt3d" not in short and len(tl.clips) == 2 and 'id="type2"' in tl.clips[1]


def test_text_is_escaped():
    assert "a&lt;b&gt;&amp;c" in make_crt.window(0, 0, 10, 10, "a<b>&c")
    tl = make_crt.Timeline(5)
    assert "&lt;file&gt;" in tl.line(0, 0, [("#fff", "<file>")], 1)


def test_hero_has_the_chip_boot_log_and_current_services(built):
    hero = built["astra-hero.svg"]
    assert "> ENGINEER --all-of-it" in "".join(ET.fromstring(hero).itertext())
    for service in ("opnsense", "step-ca", "pocket-id", "argocd", "cilium"):
        assert f"{service}.service" in hero
    assert "authentik" not in hero, "Authentik was retired for Pocket ID"


def test_chart_leaves_room_for_every_homelab_line(built):
    root = ET.fromstring(built["astra-homelab.svg"])
    chart = next(g for g in root.iter(f"{SVG_NS}g") if "CLUSTER MAP" in "".join(g.itertext()) and g.get("transform"))
    left = int(re.search(r"translate\((\d+)", chart.get("transform")).group(1))
    labels = {node.text for node in chart.iter(f"{SVG_NS}text")}
    assert {"cygnus", "lyra", "vega"} <= labels
    for node in root.iter(f"{SVG_NS}text"):
        if node.get("font-size") == "14":
            end = int(node.get("x")) + len("".join(node.itertext())) * make_crt.CW14
            assert end + 12 < left


def test_astra_artwork_references_resolve(built):
    for name in ("astra-hero.svg", "astra-homelab.svg"):
        root = ET.fromstring(built[name])
        ids = [node.get("id") for node in root.iter() if node.get("id")]
        assert len(ids) == len(set(ids))
        assert set(re.findall(r"url\(#([^)]+)\)", built[name])) <= set(ids)


def test_strata_session_keeps_the_real_order_of_events(built):
    text = "".join(ET.fromstring(built["crt-strata.svg"]).itertext())
    order = [
        "strata status",
        "conflict",
        "strata apply",
        "refusing to overwrite local changes",
        "strata add .zshrc",
        "added .zshrc → base/.zshrc",
        "clean: 7 files up to date",
    ]
    positions = [text.index(step) for step in order]
    assert positions == sorted(positions)


def test_main_writes_every_file(tmp_path, built, monkeypatch, capsys):
    assert make_crt.main([str(tmp_path / "out")]) == 0
    for name, content in built.items():
        assert (tmp_path / "out" / name).read_text(encoding="utf-8") == content
    assert "wrote astra-hero.svg" in capsys.readouterr().out

    monkeypatch.setattr(sys, "argv", ["make_crt.py", str(tmp_path / "from-argv")])
    assert make_crt.main() == 0
    assert sorted(p.name for p in (tmp_path / "from-argv").iterdir()) == sorted(built)
