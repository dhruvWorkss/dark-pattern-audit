"""Turn HTML into plain facts a rule can look at. Standard library only."""
import re
from html.parser import HTMLParser

VOID = {"input", "br", "img", "meta", "link", "hr"}


class Page(HTMLParser):
    """Collects visible text blocks, checkboxes, buttons/links and inline hints."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.checkboxes, self.clickables = [], [], []
        self._stack, self._skip, self._buf = [], 0, []
        self._label_for, self.labels = None, {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript"):
            self._skip += 1
        if tag == "input" and (a.get("type") or "").lower() == "checkbox":
            self.checkboxes.append({"checked": "checked" in a, "id": a.get("id"), "name": a.get("name", ""), "hidden": a.get("type") == "hidden"})
            self._last_checkbox = self.checkboxes[-1]
        if tag == "label":
            self._label_for = a.get("for")
        if tag in ("a", "button"):
            self._flush()
            self._open_click = {"tag": tag, "text": "", "class": a.get("class", ""), "style": a.get("style", "")}
        if tag not in VOID:
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self._skip:
            self._skip -= 1
        if tag in ("a", "button") and getattr(self, "_open_click", None):
            self._open_click["text"] = " ".join("".join(self._buf).split())
            self.clickables.append(self._open_click)
            self._open_click = None
        if tag in ("p", "div", "li", "label", "span", "td", "h1", "h2", "h3", "button", "a", "section"):
            self._flush()
        if tag == "label":
            self._label_for = None
        if self._stack and tag in self._stack:
            while self._stack and self._stack.pop() != tag:
                pass

    def handle_data(self, data):
        if not self._skip and data.strip():
            self._buf.append(data)
            if self._label_for:
                self.labels[self._label_for] = self.labels.get(self._label_for, "") + " " + data.strip()
            if getattr(self, "_last_checkbox", None) is not None and "label" in self._stack:
                self._last_checkbox["label"] = (self._last_checkbox.get("label", "") + " " + data.strip()).strip()

    def _flush(self):
        text = " ".join("".join(self._buf).split())
        if text:
            self.blocks.append(text)
        self._buf = []

    def close(self):
        super().close()
        self._flush()
        for cb in self.checkboxes:                       # attach <label for=id> text
            cb["label"] = (cb.get("label") or self.labels.get(cb["id"], "")).strip()


def parse(html: str) -> Page:
    p = Page()
    p.feed(html)
    p.close()
    return p
