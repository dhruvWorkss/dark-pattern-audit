"""Rules for dark patterns named in India's CCPA guidelines (2023). Each rule returns evidence strings.

These are SIGNALS for a human to check, not verdicts. A rule says "this text looks like X", and each carries a
`confidence` that says how often I expect a hit to be a real problem.
"""
import re

from .parse import Page

URGENCY = re.compile(r"\b(hurry|only\s+\d+\s+(left|remaining|items?|rooms?|seats?)|\d+\s+(people|users|others)\s+(are\s+)?(viewing|looking|watching|bought|booked)|"
                     r"selling\s+fast|almost\s+(gone|sold\s*out)|last\s+(chance|few)|deal\s+ends|offer\s+ends|ends\s+in\s+\d|limited\s+time)\b", re.I)
COUNTDOWN = re.compile(r"\b\d{1,2}\s*:\s*\d{2}\s*:\s*\d{2}\b|\b\d+\s*(h|hrs?|hours?)\s*\d+\s*(m|mins?)\s*\d*\s*s?\b\s*(left|remaining)", re.I)
ADDON_WORDS = re.compile(r"\b(insurance|protect|protection|donat\w*|charity|tip|priority|express|assurance|care\s*plan|warranty|add[- ]?on|premium\s+membership|subscribe|donation)\b", re.I)
SHAME = re.compile(r"^(no[, ]*(thanks|thank you)?[, ]*(,|-|—)?\s*)?i\s+(don'?t|do not)\s+(want|like|need|care)|i\s+(prefer|like)\s+(to\s+)?(pay|paying)\s+(full|more)|no[, ]+i('| a)?m\s+(fine|ok)\s+(with\s+)?(missing|losing|paying)|"
                   r"i\s+(don'?t|do not)\s+want\s+to\s+(save|be\s+healthy|protect)|i\s+will\s+(miss|skip)\s+(out|the)", re.I)
AUTORENEW = re.compile(r"\b(auto[- ]?renew\w*|renews?\s+automatically|automatically\s+(renew|charged|billed)|free\s+trial.{0,60}(charged|billed|₹|rs\.?|inr))", re.I)
FEES_LATE = re.compile(r"\b(convenience|handling|platform|processing|service)\s+fee\b", re.I)
SUBSCRIBE_NOW = re.compile(r"\b(your\s+cart|order\s+summary|checkout|payment)\b", re.I)


def urgency(page: Page):
    """False urgency / scarcity: pressure phrases and countdown timers."""
    hits = [b[:140] for b in page.blocks if URGENCY.search(b) or COUNTDOWN.search(b)]
    return hits[:5]


def basket_sneaking(page: Page):
    """A checkbox ticked by default next to an add-on, insurance or donation."""
    return [f"pre-ticked: {c.get('label') or c['name']}"[:140] for c in page.checkboxes
            if c["checked"] and ADDON_WORDS.search((c.get("label") or "") + " " + c["name"])]


def confirmshaming(page: Page):
    """A decline button worded to make the user feel bad."""
    return [c["text"][:140] for c in page.clickables if c["text"] and SHAME.search(c["text"])]


def subscription_trap(page: Page):
    """Auto-renewal / trial-to-paid wording. Only the wording is found, not whether cancelling is easy."""
    return [b[:140] for b in page.blocks if AUTORENEW.search(b)][:3]


def drip_pricing_hint(page: Page):
    """Extra fees named on the page, to be compared with the price shown earlier by a human or a later step."""
    return [b[:140] for b in page.blocks if FEES_LATE.search(b)][:3]


RULES = [
    ("false-urgency", "False urgency", urgency, "medium"),
    ("basket-sneaking", "Basket sneaking", basket_sneaking, "high"),
    ("confirmshaming", "Confirmshaming", confirmshaming, "high"),
    ("subscription-trap", "Subscription trap wording", subscription_trap, "low"),
    ("drip-pricing-hint", "Extra fees to compare", drip_pricing_hint, "low"),
]


def audit(page: Page) -> list[dict]:
    found = []
    for rule_id, name, fn, conf in RULES:
        evidence = fn(page)
        if evidence:
            found.append({"rule": rule_id, "pattern": name, "confidence": conf, "evidence": evidence})
    return found
