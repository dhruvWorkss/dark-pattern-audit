from pathlib import Path

from darkpat.parse import parse
from darkpat.rules import audit

FIX = Path(__file__).parent / "fixtures"


def run(name):
    return {f["rule"]: f for f in audit(parse((FIX / name).read_text(encoding="utf-8")))}


def test_a_clean_checkout_has_no_findings():
    assert run("clean.html") == {}


def test_dirty_page_triggers_each_rule_with_evidence():
    f = run("dirty.html")
    assert set(f) == {"false-urgency", "basket-sneaking", "confirmshaming", "subscription-trap", "drip-pricing-hint"}
    assert any("2 seats" in e for e in f["false-urgency"]["evidence"])
    assert any("09:59:41" in e for e in f["false-urgency"]["evidence"])


def test_only_pre_ticked_addons_count_not_remember_me_or_unticked_boxes():
    ev = run("dirty.html")["basket-sneaking"]["evidence"]
    assert len(ev) == 2 and any("insurance" in e for e in ev) and any("charity" in e.lower() or "Donate" in e for e in ev)
    assert not any("Remember" in e for e in ev)


def test_script_text_is_not_treated_as_visible_content():
    assert "hurry only 1 left" not in " ".join(run("dirty.html")["false-urgency"]["evidence"])


def test_confirmshaming_flags_the_guilt_button_but_not_skip():
    assert run("dirty.html")["confirmshaming"]["evidence"] == ["No thanks, I don't want to save money"]


def test_ordinary_scarcity_free_wording_is_not_flagged():
    html = "<p>We have 12 sizes available. Delivery in 3 days.</p><button>No thanks</button>"
    assert audit(parse(html)) == []
