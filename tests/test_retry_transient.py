"""瞬时故障要重试：空响应、429 限流；真 404 不重试。"""
import sys
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import http  # noqa: E402


def test_empty_body_is_retried(monkeypatch):
    calls = {"n": 0}

    class Resp:
        status = 200
        headers = {}

        def read(self, *a):
            return b""

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    class Opener:
        def open(self, req, timeout=None):
            calls["n"] += 1
            if calls["n"] == 1:
                return Resp()          # 第一次空响应
            class OK(Resp):
                def read(self, *a):
                    return b"<html>data</html>"
            return OK()

    monkeypatch.setattr(http.urllib.request, "build_opener", lambda *a, **k: Opener())
    monkeypatch.setattr(http.time, "sleep", lambda s: None)
    result = http.fetch("https://example.com/x", retries=1)
    assert result.ok and calls["n"] == 2


def test_404_not_retried(monkeypatch):
    calls = {"n": 0}

    class Opener:
        def open(self, req, timeout=None):
            calls["n"] += 1
            raise urllib.error.HTTPError(req.full_url, 404, "Not Found", {}, None)

    monkeypatch.setattr(http.urllib.request, "build_opener", lambda *a, **k: Opener())
    monkeypatch.setattr(http.time, "sleep", lambda s: None)
    result = http.fetch("https://example.com/missing", retries=2)
    assert not result.ok and result.error_type == "missing"
    assert calls["n"] == 1
