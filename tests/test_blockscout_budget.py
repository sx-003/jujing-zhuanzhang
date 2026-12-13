"""blockscout 的时间预算：并发够高、地址扫描不重试，保证源站慢时不拖长整轮。"""
import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from monitor import sources  # noqa: E402


def test_address_scan_does_not_retry():
    src = inspect.getsource(sources._blockscout_address_task)
    assert "retries=0" in src, "地址扫描有 24 个请求，重试会叠乘超时"


def test_pool_uses_enough_workers():
    src = inspect.getsource(sources.fetch_blockscout)
    assert "max_workers=10" in src, "并发不够，源站慢响应时单轮会拖到 200 秒"


def test_token_scan_keeps_one_retry():
    src = inspect.getsource(sources._blockscout_token_task)
    assert "retries=1" in src, "代币源是主要条目来源，应保留一次重试"
