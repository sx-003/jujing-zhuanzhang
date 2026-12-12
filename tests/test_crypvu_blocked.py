"""crypvu 返回 200 但正文为空时，不能每轮把 exit 拉成 1。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import sources  # noqa: E402


class _Result:
    ok = False
    error_type = "missing"
    error = "响应体为空"
    data = b""

    def text(self, encoding="utf-8"):
        return ""


def test_empty_body_is_not_a_failure(monkeypatch):
    monkeypatch.setattr(sources.http, "fetch", lambda *a, **k: _Result())
    report = sources.fetch_crypvu()
    assert report.ok is True
    assert report.status == "empty_blocked"
    assert "限流" in str(report.detail)
