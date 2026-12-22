"""python -m darkpat.cli <file-or-url> [...]   -> JSON findings, one entry per page"""
import json
import sys
from pathlib import Path

from . import fetch
from .parse import parse
from .rules import audit


def audit_source(src: str) -> dict:
    try:
        html = fetch.get(src) if src.startswith(("http://", "https://")) else Path(src).read_text(encoding="utf-8")
    except Exception as e:
        return {"source": src, "error": str(e)}
    return {"source": src, "findings": audit(parse(html))}


if __name__ == "__main__":
    out = [audit_source(s) for s in sys.argv[1:]]
    print(json.dumps(out, indent=1, ensure_ascii=False))
