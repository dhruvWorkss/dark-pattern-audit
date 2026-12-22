# Dark-pattern checker for Indian apps and websites

**Problem.** In 2023 India's consumer authority (CCPA) named 13 "dark patterns": tricks like fake urgency ("only 2 left!"), items quietly added to your basket, and buttons that guilt you into saying yes. Shoppers see these daily, but there is no easy way to check a page against that list.

**Solution.** A small checker that reads a page's HTML and points to the exact text that looks like a named pattern, with evidence you can verify. It runs from the command line (`python -m darkpat.cli page.html`) or in a browser page where you paste HTML and nothing leaves your machine.

**Tech stack (simple words).** Python standard library only (HTML parser + rules), pytest, a single static HTML page with the same rules in JavaScript.

## What it looks for (5 of the 13 patterns)

| Pattern | Signal | Expected reliability |
|---|---|---|
| False urgency | "Only 2 left", "14 people viewing", countdown clocks | medium |
| Basket sneaking | a checkbox ticked by default next to insurance, donation, add-on | high |
| Confirmshaming | decline button such as "No, I don't want to save" | high |
| Subscription trap | auto-renew or trial-to-paid wording | low (wording only, cannot judge how hard cancelling is) |
| Extra fees | convenience/handling fee text, to compare with the earlier price | low |

## Run it

```bash
python -m venv .venv && .venv/Scripts/pip install pytest
.venv/Scripts/python -m pytest -q                      # 11 tests
.venv/Scripts/python -m darkpat.cli tests/fixtures/dirty.html
```

Fetching a live page (`python -m darkpat.cli https://...`) obeys `robots.txt`, refuses if it cannot read it, identifies as a generic research client with no personal details, and waits 3 seconds between requests to one site.

## What I tested

11 tests on hand-written fixtures: a clean page gives no findings; a dirty page triggers every rule with the right evidence; "Remember me" and unticked boxes are not flagged; script text is ignored; robots rules and rate limiting work.

## Honest limits

- **It has not been run on any real shopping app or site yet**, so there are no findings about real companies and I make no claims about any. The fixtures are written by me and share my assumptions, so real pages will produce misses and false alarms.
- Most Indian apps are native mobile apps or render pages with JavaScript after loading. This tool reads HTML, so it cannot see what an app shows on a phone. Checking apps needs screenshots or accessibility dumps reviewed by a person.
- Only 5 of 13 patterns are covered. Several (nagging, interface interference, disguised ads) need visual judgement.
- A "finding" is a lead for a human. A real audit would record a screenshot, the date and a second reviewer.
- Not legal advice; the CCPA guideline text should be read directly.

## Next

Run it, politely and at low volume, on a small set of public pages with a second human check of each hit, then publish only confirmed examples with screenshots.
