"""One polite HTTP session for all source fetchers."""
import time

import requests

from studio import config

_session = requests.Session()
_session.headers["User-Agent"] = config.USER_AGENT
_last_call = 0.0
MAX_RETRY_WAIT = 60


class FetchError(Exception):
    pass


def get(url: str, *, params: dict | None = None, timeout: int = 60, min_interval: float = 2.0) -> requests.Response:
    """GET with a one-second gap between calls and a single retry on HTTP 429."""
    global _last_call
    for attempt in (1, 2):
        wait = min_interval - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            resp = _session.get(url, params=params, timeout=timeout)
        except requests.RequestException as e:
            raise FetchError(f"{url}: {e}") from e
        if resp.status_code == 429:
            wait = float(resp.headers.get("Retry-After", 10))
            if attempt == 1 and wait <= MAX_RETRY_WAIT:
                time.sleep(wait)
                continue
            raise FetchError(f"{resp.url}: rate-limited (HTTP 429, retry after {wait:.0f}s)")
        if resp.status_code != 200:
            raise FetchError(f"{resp.url}: HTTP {resp.status_code}")
        return resp
    raise FetchError(f"{url}: still rate-limited after one retry")
