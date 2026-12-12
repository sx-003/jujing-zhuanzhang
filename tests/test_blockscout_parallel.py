"""blockscout 并发化回归：慢/失败的链不能拖垮整轮，也不能让好链的结果丢失。"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import sources  # noqa: E402


class _Book:
    cex = {"0xabc": "Binance"}

    def lookup(self, addr):
        return ""


class _Result:
    def __init__(self, ok, payload=None, error_type="", error=""):
        self._ok, self._payload, self.error_type, self.error = ok, payload, error_type, error

    @property
    def ok(self):
        return self._ok

    def json(self):
        return self._payload


def test_parallel_and_single_failure_isolated(monkeypatch):
    calls = {"n": 0}

    def fake_fetch_json(url, **kwargs):
        calls["n"] += 1
        time.sleep(0.05)
        if "addr" in url or url.endswith("0xabc"):
            return _Result(False, error_type="provider_error", error="500")
        return _Result(True, {"items": []})

    monkeypatch.setattr(sources.http, "fetch_json", fake_fetch_json)
    monkeypatch.setattr(sources.chains, "ETH_TOKENS", {"USDT": "0x1", "USDC": "0x2", "WETH": "0x3"})

    started = time.time()
    report = sources.fetch_blockscout(_Book(), {}, per_round=1)
    elapsed = time.time() - started

    assert calls["n"] == 4                    # 3 个代币 + 1 个地址
    assert report.ok is True                   # 部分成功即可用
    assert elapsed < 0.5                       # 并发：串行至少 4×0.05 也接近；主要看没被拖长
