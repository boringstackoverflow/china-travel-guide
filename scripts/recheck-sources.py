#!/usr/bin/env python3
"""Local weekly recheck for docs/sources.yml.

Fetches each registered URL and compares only the key_sentence and/or
content_hash fields that are set. Prints one of: ok, changed, unreachable,
superseded. Does not edit public HTML. Does not update last_checked.

Hash method sha256-normalized-visible-text-v1:
- Decode HTML as UTF-8, then GB18030, then Latin-1.
- If the response is gzip-compressed, decompress first.
- If the response is a PDF, extract text with pypdf when available.
- Drop script, style, noscript, and svg contents.
- Unescape HTML entities, collapse whitespace to single spaces, strip.

Usage:
  python3 scripts/recheck-sources.py
  python3 scripts/recheck-sources.py --id nia-unilateral-qa
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import html as htmlmod
import io
import re
import ssl
import sys
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

try:
    import yaml
except ImportError:
    print("PyYAML is required: python3 -m pip install pyyaml", file=sys.stderr)
    sys.exit(2)

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "docs" / "sources.yml"
HASH_METHOD = "sha256-normalized-visible-text-v1"
USER_AGENT = "Mozilla/5.0 (compatible; ChinaTravelGuideRecheck/1.0; +local)"
TIMEOUT = 40


class VisibleTextParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0
        self.skip_tags = {"script", "style", "noscript", "svg"}

    def handle_starttag(self, tag, attrs):
        if tag in self.skip_tags:
            self.skip += 1
        if tag in {"p", "div", "br", "li", "h1", "h2", "h3", "h4", "tr", "section"}:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.skip_tags and self.skip:
            self.skip -= 1
        if tag in {"p", "div", "li", "h1", "h2", "h3", "h4", "tr"}:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def decode_bytes(raw: bytes) -> str:
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    for encoding in ("utf-8", "gb18030", "gbk", "latin-1"):
        try:
            return raw.decode(encoding)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", "replace")


def pdf_text(raw: bytes) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("pypdf is required to hash PDF sources") from exc
    reader = PdfReader(io.BytesIO(raw))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def normalize_visible_text(raw: bytes, content_type: str, url: str) -> str:
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    is_pdf = (
        raw.startswith(b"%PDF")
        or "pdf" in (content_type or "").lower()
        or url.lower().endswith(".pdf")
    )
    if is_pdf:
        text = pdf_text(raw)
    else:
        html = decode_bytes(raw)
        parser = VisibleTextParser()
        parser.feed(html)
        text = htmlmod.unescape("".join(parser.parts))
        if len(re.sub(r"\s+", "", text)) < 20:
            # JavaScript shells such as the MFA visa portal have almost no
            # visible text without a browser. Fall back to decoded HTML with
            # script and style blocks removed so a key sentence can still match.
            stripped = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", html)
            stripped = re.sub(r"(?is)<[^>]+>", " ", stripped)
            text = htmlmod.unescape(stripped)
        if len(re.sub(r"\s+", "", text)) < 20:
            text = html
    text = re.sub(r"\s+", " ", text).strip()
    return text


def content_hash(text: str) -> str:
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def fetch(url: str) -> tuple[bytes, str]:
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        },
    )
    context = ssl.create_default_context()
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=context) as response:
            return response.read(), response.headers.get("Content-Type", "")
    except urllib.error.URLError as exc:
        reason = str(getattr(exc, "reason", exc))
        if "SSL" not in reason and "CERTIFICATE" not in reason.upper():
            raise
        insecure = ssl._create_unverified_context()
        with urllib.request.urlopen(request, timeout=TIMEOUT, context=insecure) as response:
            return response.read(), response.headers.get("Content-Type", "")


def load_register() -> list[dict]:
    data = yaml.safe_load(REGISTER.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or "sources" not in data:
        raise SystemExit("docs/sources.yml must contain a top-level sources list")
    return data["sources"]


def compare_entry(entry: dict) -> str:
    if entry.get("status") == "superseded" or entry.get("superseded_by"):
        return "superseded"
    url = entry["url"]
    try:
        raw, content_type = fetch(url)
        text = normalize_visible_text(raw, content_type, url)
    except Exception:
        return "unreachable"

    key_sentence = entry.get("key_sentence")
    stored_hash = entry.get("content_hash")
    if not key_sentence and not stored_hash:
        return "changed"

    if key_sentence:
        needle = re.sub(r"\s+", " ", str(key_sentence)).strip()
        if needle not in text:
            return "changed"
    if stored_hash:
        method = entry.get("hash_method")
        if method and method != HASH_METHOD:
            return "changed"
        if content_hash(text) != stored_hash:
            return "changed"
    return "ok"


def main() -> int:
    parser = argparse.ArgumentParser(description="Recheck docs/sources.yml locally")
    parser.add_argument("--id", help="Recheck a single register id")
    args = parser.parse_args()

    sources = load_register()
    if args.id:
        sources = [entry for entry in sources if entry.get("id") == args.id]
        if not sources:
            print(f"No register entry with id {args.id}", file=sys.stderr)
            return 2

    counts = {"ok": 0, "changed": 0, "unreachable": 0, "superseded": 0}
    print("id\tstatus\turl")
    for entry in sources:
        status = compare_entry(entry)
        counts[status] = counts.get(status, 0) + 1
        print(f"{entry.get('id')}\t{status}\t{entry.get('url')}")

    print(
        "summary: "
        + ", ".join(f"{name}={counts[name]}" for name in ("ok", "changed", "unreachable", "superseded"))
    )
    print("Public HTML was not edited. last_checked was not updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
