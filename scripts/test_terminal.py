import json
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from io import BytesIO

import terminal


def test_public_refresh_orders_days_and_preserves_partial_week(monkeypatch, tmp_path):
    start = date(2025, 12, 28)
    page = "".join(
        f'<td data-date="{start + timedelta(days=i)}" data-level="{i % 5}">'
        for i in reversed(range(359))
    )

    def request(url, timeout):
        if url.endswith("/contributions"):
            return BytesIO(page.encode())
        repo = url.split("/")[-3]
        return BytesIO(json.dumps({"tag_name": f"{repo}&1"}).encode())

    monkeypatch.setattr(terminal, "urlopen", request)
    monkeypatch.setattr(terminal, "ASSETS", tmp_path)
    monkeypatch.setattr(terminal, "DATA", tmp_path / "activity.json")
    terminal.build(refresh=True)
    data = json.loads(terminal.DATA.read_text())
    assert data["through"] == "2026-12-21"
    assert data["levels"] == "01234" * 71 + "0123"
    for path in tmp_path.glob("*.svg"):
        root = ET.parse(path)
        cells = root.findall(".//{*}rect[@rx='1.5']")
        assert len(cells) == (289 if "phone" in path.name else 359)
        assert cells[-1].get("fill") == terminal.LEVELS[3]
        assert "strata&1" in "".join(root.getroot().itertext())


def test_readme_variants_are_current_and_accessible(tmp_path, monkeypatch):
    original = terminal.ASSETS
    readme = (original.parent / "README.md").read_text()
    monkeypatch.setattr(terminal, "ASSETS", tmp_path)
    terminal.build()
    assert len(list(tmp_path.glob("*.svg"))) == 4
    for path in tmp_path.glob("*.svg"):
        assert f"assets/{path.name}" in readme
        assert path.read_bytes() == (original / path.name).read_bytes()
        root = ET.parse(path).getroot()
        assert root.get("role") == "img" and root.get("aria-label")
        assert root.find(".//{*}script") is None
        assert ("@keyframes" in root.findtext("{*}style")) == ("still" not in path.name)
        width, height = map(int, root.get("viewBox").split()[2:])
        bar = root.find("./{*}g[last()]")
        assert bar.get("transform") == f"translate(0 {height - 34})"
        assert "d1srupt3d.dev" in "".join(bar.itertext())
        for label in bar.findall("{*}text"):
            end = (
                int(label.get("x"))
                + len(label.text) * int(label.get("font-size")) * 0.61
            )
            assert end <= width
        text = "".join(root.itertext())
        assert all(name in text for name in ("cygnus", "lyra", "vega", "skyledger"))
