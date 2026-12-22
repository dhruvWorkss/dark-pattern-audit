"""Polite fetching of PUBLIC pages: obeys robots.txt, identifies itself generically, one request per site per few seconds."""
import time
import urllib.parse
import urllib.request
import urllib.robotparser

UA = "dark-pattern-research-client/0.1"
MIN_GAP_S = 3.0
_last: dict[str, float] = {}


def allowed(url: str, fetch_robots=None) -> bool:
    parts = urllib.parse.urlsplit(url)
    robots = f"{parts.scheme}://{parts.netloc}/robots.txt"
    rp = urllib.robotparser.RobotFileParser()
    try:
        text = fetch_robots(robots) if fetch_robots else urllib.request.urlopen(urllib.request.Request(robots, headers={"User-Agent": UA}), timeout=15).read().decode("utf-8", "replace")
    except Exception:
        return False                    # cannot read robots.txt: do not fetch
    rp.parse(text.splitlines())
    return rp.can_fetch(UA, url)


def get(url: str, fetch_robots=None, sleep=time.sleep, now=time.monotonic, opener=None) -> str:
    """Return page HTML, or raise PermissionError if robots.txt does not allow it."""
    if not allowed(url, fetch_robots):
        raise PermissionError(f"robots.txt does not allow fetching {url}")
    host = urllib.parse.urlsplit(url).netloc
    wait = _last.get(host, -1e9) + MIN_GAP_S - now()
    if wait > 0:
        sleep(wait)
    _last[host] = now()
    open_ = opener or (lambda r: urllib.request.urlopen(r, timeout=20).read())
    return open_(urllib.request.Request(url, headers={"User-Agent": UA})).decode("utf-8", "replace")
