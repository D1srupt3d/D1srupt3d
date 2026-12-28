import json
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from io import BytesIO

import card


def test_refresh_orders_days_and_keeps_partial_week(monkeypatch, tmp_path):
    start = date(2025, 12, 28)
    page = "".join(f'<td data-date="{start + timedelta(days=i)}" data-level="{i % 5}">' for i in reversed(range(359)))

    def request(url, timeout):
        if url.endswith("/contributions"):
            return BytesIO(page.encode())
        repo = url.split("/")[-3]
        return BytesIO(json.dumps({"tag_name": f"{repo}&1"}).encode())

    monkeypatch.setattr(card, "urlopen", request)
    monkeypatch.setattr(card, "ASSETS", tmp_path)
    monkeypatch.setattr(card, "DATA", tmp_path / "activity.json")
    card.build(refresh=True)
    data = json.loads(card.DATA.read_text())
    assert data["through"] == "2026-12-21"
    assert data["levels"] == "01234" * 71 + "0123"
    for path in tmp_path.glob("*.svg"):
        root = ET.parse(path)
        cells = root.findall(".//{*}rect[@rx='1.5']")
        assert len(cells) == 359
        assert cells[-1].get("fill") == card.LEVELS[3]
        assert "strata&1" in "".join(root.getroot().itertext())


def test_card_variants_match_and_include_the_full_homelab(monkeypatch, tmp_path):
    original = card.ASSETS
    readme = (original.parent / "README.md").read_text()
    monkeypatch.setattr(card, "ASSETS", tmp_path)
    card.build()
    assert len(list(tmp_path.glob("*.svg"))) == 4
    for path in tmp_path.glob("*.svg"):
        assert f"assets/{path.name}" in readme
        assert path.read_bytes() == (original / path.name).read_bytes()
        root = ET.parse(path).getroot()
        assert root.get("role") == "img" and root.get("aria-label")
        assert root.find(".//{*}script") is None
        assert ("@keyframes" in root.findtext("{*}style")) == ("still" not in path.name)
        content = " ".join(root.itertext())
        for word in ("cygnus", "lyra", "vega", "GPG-signed", "1Password", "Cilium", "backups", "restores"):
            assert word in content
