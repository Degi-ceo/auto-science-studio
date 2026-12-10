import email.utils
import time

import pytest
import requests

from studio.sources import http


class FakeResp:
    def __init__(self, status=200, headers=None, body="{}"):
        self.status_code, self.headers, self.text, self.url = status, headers or {}, body, "https://x"

    def json(self):
        import json
        return json.loads(self.text)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(http.time, "sleep", lambda s: None)


def feed(monkeypatch, replies):
    calls = []

    def fake_get(url, params=None, timeout=None):
        calls.append(url)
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


def test_gives_up_after_three_attempts(monkeypatch):
    feed(monkeypatch, [FakeResp(503)] * 3)
    with pytest.raises(http.FetchError, match="3 attempts"):
        http.get("https://x", min_interval=0)


def test_long_retry_after_is_an_error(monkeypatch):
    feed(monkeypatch, [FakeResp(429, {"Retry-After": "600"})])
    with pytest.raises(http.FetchError, match="600"):
        http.get("https://x", min_interval=0)


def test_non_json_body_is_fetch_error(monkeypatch):
    feed(monkeypatch, [FakeResp(body="<html>busy</html>")])
    with pytest.raises(http.FetchError, match="not JSON"):
        http.get_json("https://x", min_interval=0)
