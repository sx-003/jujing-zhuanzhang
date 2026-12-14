"""地址扫描要先探 3 个：全失败就本轮收手，别把整轮拖成几百秒。"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import sources  # noqa: E402


class _Book:
    cex = {f"0x{i}": f"Ex{i}" for i in range(10)}

    def lookup(self, addr):
        return ""


class _Result:
    def __init__(self, ok, payload=None, error_type="", error=""):
        self.ok, self._payload, self.error_type, self.error = ok, payload, error_type, error

    def json(self):
        return self._payload


def test_skips_rest_when_probe_fails(monkeypatch):
    calls = []

    def fake_fetch_json(url, **kwargs):
        calls.append(url)
        if "/tokens/" in url:
            return _Result(True, {"items": []})     # 代币流正常
        return _Result(False, error_type="provider_error", error="503")

    monkeypatch.setattr(sources.http, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(sources.chains, "ETH_TOKENS", {"USDT": "0x1", "USDC": "0x2"})
    report = sources.fetch_blockscout(_Book(), {}, per_round=10)

    addr_calls = [u for u in calls if "addresses" in u]
    assert len(addr_calls) == 3, f"探路失败后不该继续扫，实际扫了 {len(addr_calls)} 个"
    assert any("addr_probe_failed" in e for e in report.detail["errors"])
    assert report.ok is True                      # 代币流成功，源整体仍可用


def test_scans_all_when_probe_ok(monkeypatch):
    calls = []

    def fake_fetch_json(url, **kwargs):
        calls.append(url)
        return _Result(True, {"items": []})

    monkeypatch.setattr(sources.http, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(sources.chains, "ETH_TOKENS", {"USDT": "0x1"})
    sources.fetch_blockscout(_Book(), {}, per_round=5)
    assert len([u for u in calls if "addresses" in u]) == 5
