"""回归：Exa 抛错且没有可用兜底时，run_cloud 不能因 hits 未赋值而崩。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import cloud  # noqa: E402


def test_all_search_layers_fail_without_unboundlocal(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("simulated provider failure")

    monkeypatch.setattr(cloud, "exa_search", boom)
    monkeypatch.setattr(cloud, "searxng_search", boom)
    monkeypatch.setattr(cloud, "_anysearch_keys", lambda: [])
    report = cloud.run_cloud({}, max_queries=1)
    assert report.hits == []
    assert report.errors, "三层全失败时应记录错误，而不是抛 UnboundLocalError"
