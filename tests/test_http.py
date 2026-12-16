import email.utils
import time

import pytest
import requests

from studio.sources import http
from studio.sources.http import FetchError


class FakeResp:
    def __init__(self, status=200, headers=None, body="{}"):
        self.status_code, self.headers, self.text, self.url = status, headers or {}, body, "https://x"

    def json(self):
        import json
        return json.loads(self.text)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(http.time, "sleep", lambda s: None)


sent: list = []


def feed(monkeypatch, replies):
    calls = []
    sent.clear()

    def fake_get(url, params=None, timeout=None, headers=None):
        calls.append(url)
        sent.append(headers)
        r = replies.pop(0)
        if isinstance(r, Exception):
            raise r
        return r
    monkeypatch.setattr(http._session, "get", fake_get)
    return calls


def test_retry_after_number_and_date():
    assert http.retry_after("7") == 7
    assert http.retry_after(None, default=3) == 3
    future = email.utils.formatdate(time.time() + 30, usegmt=True)
    assert 25 <= http.retry_after(future) <= 31
    assert http.retry_after("garbage", default=4) == 4


def test_timeout_is_retried(monkeypatch):
    calls = feed(monkeypatch, [requests.Timeout("slow"), FakeResp()])
    assert http.get("https://x", min_interval=0).status_code == 200
    assert len(calls) == 2


def test_429_with_http_date_is_retried(monkeypatch):
    soon = email.utils.formatdate(time.time() + 2, usegmt=True)
    feed(monkeypatch, [FakeResp(429, {"Retry-After": soon}), FakeResp()])
    assert http.get("https://x", min_interval=0).status_code == 200


def test_gives_up_after_all_attempts(monkeypatch):
    feed(monkeypatch, [FakeResp(503)] * http.ATTEMPTS)
    with pytest.raises(http.FetchError, match=f"{http.ATTEMPTS} attempts"):
        http.get("https://x", min_interval=0)


def test_long_retry_after_is_an_error(monkeypatch):
    feed(monkeypatch, [FakeResp(429, {"Retry-After": "600"})])
    with pytest.raises(http.FetchError, match="600"):
        http.get("https://x", min_interval=0)


def test_non_json_body_is_fetch_error(monkeypatch):
    feed(monkeypatch, [FakeResp(body="<html>busy</html>")])
    with pytest.raises(http.FetchError, match="not JSON"):
        http.get_json("https://x", min_interval=0)


def sleeps(monkeypatch):
    out = []
    monkeypatch.setattr(http.time, "sleep", out.append)
    return out


def test_429_waits_as_long_as_retry_after_says(monkeypatch):
    slept = sleeps(monkeypatch)
    calls = feed(monkeypatch, [FakeResp(429, {"Retry-After": "7"}), FakeResp(429, {"Retry-After": "3"}), FakeResp()])
    assert http.get("https://x", min_interval=0).status_code == 200
    assert len(calls) == 3 and slept == [7, 3]


def test_503_without_retry_after_backs_off_exponentially_with_jitter(monkeypatch):
    slept = sleeps(monkeypatch)
    feed(monkeypatch, [FakeResp(503), FakeResp(503), FakeResp(503), FakeResp()])
    assert http.get("https://x", min_interval=0).status_code == 200
    assert len(slept) == 3
    for n, s in enumerate(slept, start=1):
        top = http.BACKOFF_S * 2 ** (n - 1)
        assert top / 2 <= s <= top


def test_backoff_is_jittered():
    waits = {round(http.backoff(3), 6) for _ in range(20)}
    assert len(waits) > 1 and all(4.0 <= w <= 8.0 for w in waits)


def test_no_sleep_after_the_last_attempt(monkeypatch):
    slept = sleeps(monkeypatch)
    feed(monkeypatch, [FakeResp(503)] * http.ATTEMPTS)
    with pytest.raises(http.FetchError):
        http.get("https://x", min_interval=0)
    assert len(slept) == http.ATTEMPTS - 1


def test_user_agent_names_the_bot_the_contact_and_the_library():
    from studio import config
    ua = config.user_agent("ops@example.org")
    assert ua.startswith("AutoScienceStudioBot/") and "(ops@example.org)" in ua and "python-requests/" in ua
    assert "()" not in config.user_agent("")


def test_headers_go_with_one_request_and_206_can_count_as_success(monkeypatch):
    feed(monkeypatch, [FakeResp(206, body="x")])
    http.get("https://images.example/a.jpg", headers={"Range": "bytes=0-9"}, ok=(200, 206), min_interval=0)
    assert sent == [{"Range": "bytes=0-9"}] and "Range" not in http._session.headers
    feed(monkeypatch, [FakeResp(206, body="x")])
    with pytest.raises(FetchError):
        http.get("https://images.example/a.jpg", min_interval=0)        # 206 is not success by default
