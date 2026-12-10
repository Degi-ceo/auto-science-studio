"""One polite HTTP session for all source fetchers."""
import email.utils
import time

import requests

from studio import config

_session = requests.Session()
_session.headers["User-Agent"] = config.USER_AGENT
_last_call = 0.0
MAX_RETRY_WAIT = 60
ATTEMPTS = 3
RETRY_STATUS = {429, 500, 502, 503, 504}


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


def get(url: str, *, params: dict | None = None, timeout: int = 60, min_interval: float = 2.0) -> requests.Response:
    """GET with a gap of `min_interval` seconds between calls and up to two retries on timeouts,
    connection errors, HTTP 429 and HTTP 5xx."""
    global _last_call
    problem = ""
    for attempt in range(1, ATTEMPTS + 1):
        wait = min_interval - (time.monotonic() - _last_call)
        if wait > 0:
            time.sleep(wait)
        _last_call = time.monotonic()
        try:
            resp = _session.get(url, params=params, timeout=timeout)
        except (requests.Timeout, requests.ConnectionError) as e:
            problem = str(e)
            time.sleep(2 * attempt)
            continue
        except requests.RequestException as e:
            raise FetchError(f"{url}: {e}") from e
        if resp.status_code in RETRY_STATUS:
            wait = retry_after(resp.headers.get("Retry-After"), default=5.0 * attempt)
            problem = f"HTTP {resp.status_code}"
            if wait > MAX_RETRY_WAIT:
                raise FetchError(f"{resp.url}: {problem}, server asks to wait {wait:.0f}s")
            time.sleep(wait)
            continue
        if resp.status_code != 200:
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
