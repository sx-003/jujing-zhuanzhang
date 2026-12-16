"""探路成功但很慢（>8s）时也要收手：否则剩余 13 个地址照样把整轮拖回 200 秒。"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import sources  # noqa: E402


class _Book:
    cex = {f"0x{i}": f"Ex{i}" for i in range(8)}

    def lookup(self, addr):
        return ""


class _Result:
    def __init__(self, ok, payload=None, error_type="", error=""):
        self.ok, self._payload, self.error_type, self.error = ok, payload, error_type, error

    def json(self):
        return self._payload


def test_slow_probe_skips_rest(monkeypatch):
    calls = {"addr": 0}

    def fake_fetch_json(url, **kwargs):
        if "/tokens/" in url:
            return _Result(True, {"items": []})
        calls["addr"] += 1
        time.sleep(0.4)                      # 每个地址 0.4s；3 个探路共 >0.4s
        return _Result(True, {"items": []})

    monkeypatch.setattr(sources.http, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(sources.chains, "ETH_TOKENS", {"USDT": "0x1"})
    monkeypatch.setenv("MONITOR_BLOCKSCOUT_PROBE_BUDGET", "0.3")

    report = sources.fetch_blockscout(_Book(), {}, per_round=8)
    assert calls["addr"] == 3, f"探路慢时应该收手，实际扫了 {calls['addr']} 个地址"
    assert any("addr_probe_slow" in e for e in report.detail["errors"])
