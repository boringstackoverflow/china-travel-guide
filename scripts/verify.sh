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
    "credits.html",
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

image_dir = root / "images"
if not image_dir.is_dir():
    print("Missing images/ directory")
    sys.exit(1)

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_viewport = False
        self.has_title = False
        self.has_lang = False
        self.links = []
        self.images = []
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
        if tag == "img":
            self.images.append(attrs)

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
    "credits.html",
]

credits_text = (root / "credits.html").read_text(encoding="utf-8")
used_images = set()
guide_pages = html_files[:-1]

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
    if name != "credits.html" and "credits.html" not in text:
        errors.append(f"{name}: missing link to image credits")
    if name in guide_pages and "Checked 20 December 2026" not in text and "checked 20 December 2026" not in text:
        errors.append(f"{name}: missing checked date")
    for href in parser.links:
        if href.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = href.split("#", 1)[0]
        if not target:
            continue
        resolved = (path.parent / target).resolve()
        if not resolved.exists():
            errors.append(f"{name}: broken internal link {href}")
    if name in guide_pages and not parser.images:
        errors.append(f"{name}: expected local photographs")
    for img in parser.images:
        src = img.get("src", "")
        if not src:
            errors.append(f"{name}: img missing src")
            continue
        if src.startswith(("http://", "https://", "//")):
            errors.append(f"{name}: hotlinked image {src}")
            continue
        resolved = (path.parent / src).resolve()
        if not resolved.is_file():
            errors.append(f"{name}: missing image file {src}")
        if not img.get("alt"):
            errors.append(f"{name}: img {src} missing alt text")
        if not img.get("width") or not img.get("height"):
            errors.append(f"{name}: img {src} missing width or height")
        used_images.add(Path(src).name)
        if Path(src).name not in credits_text:
            errors.append(f"{name}: image {src} is not listed on credits.html")

disk_images = {p.name for p in image_dir.iterdir() if p.is_file()}
unused = sorted(disk_images - used_images)
if unused:
    errors.append("images on disk but unused: " + ", ".join(unused))
for filename in sorted(disk_images):
    if filename not in credits_text:
        errors.append(f"credits.html does not mention {filename}")
    block_ok = ("Author:" in credits_text and "License:" in credits_text and "Source:" in credits_text)
    if not block_ok:
        errors.append("credits.html is missing author, license, or source labels")
        break

if errors:
    print("Verification failed:")
    for err in errors:
        print(" -", err)
    sys.exit(1)

print(f"verify.sh: pages, links, {len(disk_images)} local images, and credits look good.")
PY
