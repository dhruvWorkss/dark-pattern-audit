import pytest

from darkpat import fetch
from darkpat.cli import audit_source

ROBOTS_BLOCK = "User-agent: *\nDisallow: /checkout\n"
ROBOTS_OPEN = "User-agent: *\nDisallow:\n"


def test_robots_disallow_is_respected():
    assert not fetch.allowed("https://shop.example/checkout/pay", lambda u: ROBOTS_BLOCK)
    assert fetch.allowed("https://shop.example/product/1", lambda u: ROBOTS_BLOCK)


def test_unreadable_robots_means_do_not_fetch():
    def boom(u):
        raise OSError("down")
    assert not fetch.allowed("https://shop.example/x", boom)


def test_get_refuses_disallowed_pages():
    with pytest.raises(PermissionError):
        fetch.get("https://shop.example/checkout", fetch_robots=lambda u: ROBOTS_BLOCK, opener=lambda r: b"x")


def test_get_rate_limits_per_host_and_identifies_generically():
    fetch._last.clear()
    sleeps, seen, clock = [], [], [100.0]
    opener = lambda r: seen.append(r.get_header("User-agent")) or b"<p>hi</p>"
    for _ in range(2):
        fetch.get("https://shop.example/a", lambda u: ROBOTS_OPEN, sleep=sleeps.append, now=lambda: clock[0], opener=opener)
    assert sleeps == [fetch.MIN_GAP_S] and seen == [fetch.UA, fetch.UA] and "@" not in fetch.UA


def test_cli_audits_a_local_file_and_reports_errors_instead_of_crashing(tmp_path):
    f = tmp_path / "p.html"
    f.write_text('<input type="checkbox" checked id="i"><label for="i">Add insurance</label>', encoding="utf-8")
    assert audit_source(str(f))["findings"][0]["rule"] == "basket-sneaking"
    assert "error" in audit_source(str(tmp_path / "missing.html"))
