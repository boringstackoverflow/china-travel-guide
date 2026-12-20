#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"

python3 - <<'PY'
from html.parser import HTMLParser
from pathlib import Path
import sys

root = Path(".").resolve()
required = [
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
    "css/styles.css",
    "docs/monetization.md",
    "README.md",
]
missing = [p for p in required if not (root / p).is_file()]
if missing:
    print("Missing files:", ", ".join(missing))
    sys.exit(1)

if (root / ".github" / "workflows").exists():
    print("GitHub Actions workflows are not allowed for this task.")
    sys.exit(1)

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_viewport = False
        self.has_title = False
        self.has_lang = False
        self.links = []
        self.in_title = False
        self.title_text = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html" and attrs.get("lang"):
            self.has_lang = True
        if tag == "meta" and attrs.get("name", "").lower() == "viewport":
            self.has_viewport = True
        if tag == "title":
            self.in_title = True
        if tag == "a" and "href" in attrs:
            self.links.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "stylesheet" and "href" in attrs:
            self.links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
            if self.title_text.strip():
                self.has_title = True

    def handle_data(self, data):
        if self.in_title:
            self.title_text += data

errors = []
html_files = [
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
]

for name in html_files:
    path = root / name
    parser = PageParser()
    text = path.read_text(encoding="utf-8")
    parser.feed(text)
    if not parser.has_viewport:
        errors.append(f"{name}: missing viewport meta")
    if not parser.has_title:
        errors.append(f"{name}: missing title")
    if not parser.has_lang:
        errors.append(f"{name}: missing html lang")
    if "docs/monetization.md" in text:
        errors.append(f"{name}: monetization plan should not be linked from the site")
    for href in parser.links:
        if href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = href.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{name}: broken internal link {href}")

if errors:
    print("Verification failed:")
    for err in errors:
        print(" -", err)
    sys.exit(1)

print("verify.sh: required files, viewport, titles, and internal links look good.")
PY
