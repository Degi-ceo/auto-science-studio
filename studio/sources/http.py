"""One polite HTTP session for all source fetchers."""
import email.utils
import random
import time

import requests

from studio import config

_session = requests.Session()
_session.headers["User-Agent"] = config.USER_AGENT
_last_call = 0.0
MAX_RETRY_WAIT = 60
ATTEMPTS = 4
RETRY_STATUS = {429, 500, 502, 503, 504}
BACKOFF_S = 2.0        # first wait when the server gives no Retry-After; doubles on each attempt


class FetchError(Exception):
    pass


def retry_after(value: str | None, default: float = 10.0) -> float:
    """Seconds to wait from a Retry-After header, which may be a number or an HTTP date."""
    if not value:
        return default
    try:
        return max(0.0, float(value))
    except ValueError:
        pass
    try:
        when = email.utils.parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return default
    return max(0.0, when.timestamp() - time.time())


def backoff(attempt: int, base: float = BACKOFF_S) -> float:
    """Exponential wait with full jitter for retry `attempt` (1, 2, ...): uniform in [base*2^(n-1)/2, base*2^(n-1)],
    so clients that failed together do not come back together."""
    top = base * 2 ** (attempt - 1)
    return random.uniform(top / 2, top)


def get(url: str, *, params: dict | None = None, timeout: int = 60, min_interval: float = 2.0,
        headers: dict | None = None, ok: tuple[int, ...] = (200,)) -> requests.Response:
    """GET with a gap of `min_interval` seconds between calls. Timeouts, connection errors, HTTP 429 and HTTP 5xx
    are retried up to ATTEMPTS times: after the server's Retry-After when it sends one, otherwise after an
    exponential backoff with jitter. A Retry-After longer than MAX_RETRY_WAIT is an error, not a long sleep.

    `headers` are added to this request only (an API key goes here, never into params, so it is not in any URL
    an error message shows); `ok` are the statuses that count as success (206 for a Range request)."""
    global _last_call
    problem = ""
    for attempt in range(1, ATTEMPTS + 1):
        wait = min_interval - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            resp = _session.get(url, params=params, timeout=timeout, headers=headers)
        except (requests.Timeout, requests.ConnectionError) as e:
            problem = str(e)
            if attempt < ATTEMPTS:
                time.sleep(backoff(attempt))
            continue
        except requests.RequestException as e:
            raise FetchError(f"{url}: {e}") from e
        if resp.status_code in RETRY_STATUS:
            header = resp.headers.get("Retry-After")
            wait = retry_after(header, default=backoff(attempt))
            problem = f"HTTP {resp.status_code}"
            if wait > MAX_RETRY_WAIT:
                raise FetchError(f"{resp.url}: {problem}, server asks to wait {wait:.0f}s")
            if attempt < ATTEMPTS:
                time.sleep(wait)
            continue
        if resp.status_code not in ok:
            raise FetchError(f"{resp.url}: HTTP {resp.status_code}")
        return resp
    raise FetchError(f"{url}: gave up after {ATTEMPTS} attempts ({problem})")


def get_json(url: str, **kwargs) -> dict:
    """GET and parse JSON; a body that is not JSON (an error page, a cut-off reply) is a FetchError."""
    resp = get(url, **kwargs)
    try:
        return resp.json()
    except ValueError as e:
        raise FetchError(f"{resp.url}: reply is not JSON ({resp.text[:80]!r})") from e
