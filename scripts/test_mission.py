"""Run: uv run --with pytest --with pytest-cov pytest scripts --cov=mission"""

import re
import xml.etree.ElementTree as ET

import mission


def test_readme_uses_fresh_assets(tmp_path):
    mission.build(tmp_path)
    readme = (mission.ASSETS.parent / "README.md").read_text()
    images = re.findall(r'<img src="assets/([^"]+)"[^>]+alt="([^"]+)"', readme)
    assert len(images) == readme.count("<img") == 5
    assert {name for name, _ in images} == {p.name for p in tmp_path.iterdir()}
    for name, alt in images:
        assert len(alt) > 20
        assert (mission.ASSETS / name).read_bytes() == (tmp_path / name).read_bytes()
    for target in re.findall(r"assets/([\w.-]+)", readme):
        assert (mission.ASSETS / target).is_file()


def test_graphics_are_accessible_and_self_contained():
    for path in mission.ASSETS.glob("*.svg"):
        root = ET.parse(path).getroot()
        assert root.get("role") == "img"
        assert len(root.attrib["aria-label"]) > 20
        assert root.find(".//{*}script") is None
        assert root.find(".//{*}image") is None
        css = root.findtext("{*}style")
        assert "prefers-reduced-motion: reduce" in css
        assert "animation: none !important" in css


def test_strata_saves_edits_before_retrying():
    root = ET.fromstring(mission.strata())
    lines = [node.text for node in root.findall("{*}text")]
    assert [line for line in lines if line.startswith("$")] == [
        "$ strata apply",
        "$ strata add .zshrc",
        "$ strata apply",
        "$ strata status",
    ]
    assert "refusing to overwrite" in lines[1]
    assert "clean: 7 files up to date" in lines


def test_cluster_roles():
    root = ET.fromstring(mission.clusters())
    cards = {
        tuple(node.text for node in group.findall("{*}text"))
        for group in root.findall("{*}g")
        if group.find("{*}text") is not None
    }
    assert cards == {
        ("Cygnus", "K3s", "Applications"),
        ("Lyra", "Talos", "Five nodes"),
        ("Vega", "Management", "Omni + Argo CD"),
    }
