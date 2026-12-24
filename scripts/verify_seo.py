"""Offline checks for the static guide and its search metadata."""

from collections import Counter, defaultdict
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://boringstackoverflow.github.io/china-travel-guide/"
PAGES = (
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
    "credits.html",
    "changelog.html",
    "zh/index.html",
    "zh/entry.html",
    "zh/payments.html",
    "zh/apps.html",
    "zh/online.html",
    "zh/checklist.html",
    "cities/index.html",
    "cities/beijing.html",
    "cities/shanghai.html",
    "cities/guangzhou.html",
    "cities/shenzhen.html",
)
CANONICAL = {name: urljoin(SITE, "" if name == "index.html" else name) for name in PAGES}
ENGLISH_GUIDE_PAGES = {
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
}
SW20_ENGLISH_PAGES = {
    "cities/beijing.html",
    "cities/shanghai.html",
}
SW30_ENGLISH_PAGES = {
    "changelog.html",
    "cities/index.html",
    "cities/guangzhou.html",
    "cities/shenzhen.html",
}
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.text = text
        self.meta = defaultdict(list)
        self.ids = Counter()
        self.tags = Counter()
        self.links = []
        self.images = []
        self.image_urls = []
        self.titles = []
        self.canonicals = []
        self.json_ld = []
        self.capture = None
        self.in_head = False
        self.lang = ""
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = {key: value or "" for key, value in attrs}
        self.tags[tag] += 1
        if "id" in attrs:
            self.ids[attrs["id"]] += 1
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "head":
            self.in_head = True
        if tag == "title" and self.in_head:  # Ignore SVG <title> elements.
            self.capture = self.titles
            self.titles.append("")
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.capture = self.json_ld
            self.json_ld.append("")
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property", "")
            self.meta[key.lower()].append(attrs.get("content", "").strip())
        if tag == "link" and "canonical" in attrs.get("rel", "").lower().split():
            self.canonicals.append(attrs.get("href"))
        if tag == "img":
            self.images.append(attrs)
        for key in ("href", "poster"):
            if key in attrs:
                self.links.append(attrs[key])
        sources = [attrs[key] for key in ("src", "data-src") if key in attrs]
        for key in ("srcset", "data-srcset", "imagesrcset"):
            for item in attrs.get(key, "").split(","):
                if item.strip():
                    sources.append(item.split()[0])
        self.links.extend(sources)
        if tag in ("img", "source") or attrs.get("as") == "image":
            self.image_urls.extend(sources)

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False
        if tag in ("title", "script"):
            self.capture = None

    def handle_data(self, data):
        if self.capture is not None:
            self.capture[-1] += data


def check_link(name, href, pages, errors):
    """Resolve links against the project path, including cross-page anchors."""
    target = urlsplit(urljoin(urljoin(SITE, name), href))
    base = urlsplit(SITE)
    if target.scheme not in ("http", "https") or target.netloc != base.netloc:
        return
    path = unquote(target.path)
    if not path.startswith(base.path):
        errors.append(f"{name}: link leaves the project path: {href}")
        return
    file = path[len(base.path):] or "index.html"
    if not (ROOT / file).is_file():
        errors.append(f"{name}: broken internal link {href}")
    elif file in pages and target.fragment and unquote(target.fragment) not in pages[file].ids:
        errors.append(f"{name}: missing fragment in {href}")


def check_metadata(name, page, seen, errors, credits):
    canonical = CANONICAL[name]
    for label, values in (("title", page.titles), ("description", page.meta["description"])):
        if len(values) != 1 or not values[0].strip():
            errors.append(f"{name}: expected one nonempty {label}")
            continue
        key = (label, " ".join(values[0].casefold().split()))
        if key in seen:
            errors.append(f"{name}: same {label} as {seen[key]}")
        seen[key] = name

    if page.canonicals != [canonical] or page.meta["og:url"] != [canonical]:
        errors.append(f"{name}: canonical and og:url must both be {canonical}")
    images = page.meta["og:image"]
    if len(images) != 1 or not images[0].startswith(SITE):
        errors.append(f"{name}: expected one absolute og:image URL on this site")
    else:
        image = unquote(urlsplit(images[0][len(SITE):]).path)
        if not (ROOT / image).is_file():
            errors.append(f"{name}: missing og:image file {image}")
        if Path(image).name not in credits:
            errors.append(f"{name}: og:image {image} is not listed on credits.html")

    matched = False
    for block in page.json_ld:
        try:
            doc = json.loads(block)
        except ValueError as exc:
            errors.append(f"{name}: invalid JSON-LD: {exc}")
            continue
        if not isinstance(doc, dict) or doc.get("@context") not in ("https://schema.org", "https://schema.org/"):
            errors.append(f"{name}: expected schema.org JSON-LD context")
            continue
        graph = doc.get("@graph")
        if not isinstance(graph, list) or not all(isinstance(n, dict) and n.get("@type") for n in graph):
            errors.append(f"{name}: expected a JSON-LD @graph of typed nodes")
            continue
        matched |= any(node.get("url") == canonical for node in graph)
    if not matched:
        errors.append(f"{name}: missing JSON-LD node with url {canonical}")


def check_sitemap(errors):
    try:
        sitemap = ET.parse(ROOT / "sitemap.xml").getroot()
    except (OSError, ET.ParseError) as exc:
        errors.append(f"sitemap.xml: {exc}")
        return
    entries = sitemap.findall(SITEMAP_NS + "url")
    urls = [item.findtext(SITEMAP_NS + "loc") for item in entries]
    if sitemap.tag != SITEMAP_NS + "urlset" or Counter(urls) != Counter(CANONICAL.values()):
        errors.append("sitemap.xml: expected each canonical page URL exactly once")


def main():
    required = (*PAGES, "css/styles.css", "assets/search.js", "assets/gallery.js",
                "llms.txt", "docs/monetization.md", "README.md")
    missing = [p for p in required if not (ROOT / p).is_file()]
    if missing:
        sys.exit("Missing files: " + ", ".join(missing))
    if (ROOT / ".github" / "workflows").exists():
        sys.exit("GitHub Actions workflows are not allowed for this task.")
    image_dir = ROOT / "images"
    if not image_dir.is_dir():
        sys.exit("Missing images/ directory")

    errors = []
    pages = {name: Page((ROOT / name).read_text(encoding="utf-8")) for name in PAGES}
    credits = pages["credits.html"].text
    used_images = set()
    seen = {}
    for name, page in pages.items():
        if not page.meta["viewport"]:
            errors.append(f"{name}: missing viewport meta")
        if not page.lang:
            errors.append(f"{name}: missing html lang")
        if page.tags["h1"] != 1:
            errors.append(f"{name}: expected one h1")
        for ident, count in page.ids.items():
            if not ident or count > 1:
                errors.append(f"{name}: empty or duplicate id {ident!r}")
        if "docs/monetization.md" in page.text:
            errors.append(f"{name}: monetization plan should not be linked from the site")
        if name != "credits.html":
            if "credits.html" not in page.text:
                errors.append(f"{name}: missing link to image credits")
            if not page.images:
                errors.append(f"{name}: expected local photographs")
        if name in ENGLISH_GUIDE_PAGES:
            if "checked 20 december 2026" not in page.text.lower():
                errors.append(f"{name}: missing checked date")
        elif name in SW20_ENGLISH_PAGES:
            if "sources checked" not in page.text.lower():
                errors.append(f"{name}: missing Sources checked stamp")
            if "checked 22 december 2026" not in page.text.lower():
                errors.append(f"{name}: missing SW-20 checked date")
            if "stamp-note" not in page.text:
                errors.append(f"{name}: missing stamp-note caveat")
        elif name in SW30_ENGLISH_PAGES:
            if "sources checked" not in page.text.lower():
                errors.append(f"{name}: missing Sources checked stamp")
            if "checked 24 december 2026" not in page.text.lower():
                errors.append(f"{name}: missing SW-30 checked date")
            if "stamp-note" not in page.text:
                errors.append(f"{name}: missing stamp-note caveat")
        elif name.startswith("zh/"):
            if "来源核查日期" not in page.text or "2026年12月21日" not in page.text:
                errors.append(f"{name}: missing Chinese checked date")
        check_metadata(name, page, seen, errors, credits)
        for href in page.links:
            check_link(name, href, pages, errors)
        for img in page.images:
            src = img.get("src") or img.get("data-src")
            if not src:
                errors.append(f"{name}: img missing src or data-src")
                continue
            if not img.get("alt"):
                errors.append(f"{name}: img {src} missing alt text")
            if not img.get("width") or not img.get("height"):
                errors.append(f"{name}: img {src} missing width or height")
        for src in page.image_urls:
            if urlsplit(src).scheme or src.startswith("//"):
                errors.append(f"{name}: hotlinked image {src}")
            filename = Path(urlsplit(src).path).name
            used_images.add(filename)
            if filename not in credits:
                errors.append(f"{name}: image {src} is not listed on credits.html")

    disk_images = {p.name for p in image_dir.iterdir() if p.is_file()}
    unused = sorted(disk_images - used_images)
    if unused:
        errors.append("images on disk but unused: " + ", ".join(unused))
    for filename in sorted(disk_images):
        if filename not in credits:
            errors.append(f"credits.html does not mention {filename}")
    if not all(label in credits for label in ("Author:", "License:", "Source:")):
        errors.append("credits.html is missing author, license, or source labels")

    for path in (ROOT / "css").glob("*.css"):
        for url in re.findall(r"""url\(\s*['"]?([^'")]+)['"]?\s*\)""", path.read_text(encoding="utf-8")):
            check_link(path.relative_to(ROOT).as_posix(), url.strip(), pages, errors)
    # Topic destinations are local slugs, including cities/<name>, with an optional heading fragment.
    search = (ROOT / "assets/search.js").read_text(encoding="utf-8")
    topics = re.findall(r"\[\s*'([a-z]+(?:/[a-z]+)*)(#[a-z0-9-]+)?'\s*,", search)
    if not topics:
        errors.append("Could not find search destinations")
    quoted_guides = dict(re.findall(r"'([a-z]+(?:/[a-z]+)*)':\s*'([^']+)'", search))
    unquoted_guides = dict(re.findall(r"(?m)^\s*([a-z]+):\s*'([^']+)'", search))
    guides = {**unquoted_guides, **quoted_guides}
    city_slugs = {slug for slug, _fragment in topics if slug.startswith("cities/")}
    for needed in ("cities/index", "cities/beijing", "cities/shanghai", "cities/guangzhou", "cities/shenzhen"):
        if needed not in city_slugs:
            errors.append(f"assets/search.js: missing city destination {needed}")
        if needed not in guides:
            errors.append(f"assets/search.js: missing guides entry for {needed}")
    if not re.search(r"\(\?:zh\|cities\)|zh\|cities|cities\|zh", search):
        errors.append("assets/search.js: cities/ path prefix missing")
    if "guides[path.split('#')[0]] ||" not in search:
        errors.append("assets/search.js: find() must tolerate missing guides keys")
    if "guides[page] ||" not in search:
        errors.append("assets/search.js: show() must tolerate missing guides keys")
    for slug, fragment in topics:
        check_link("assets/search.js", SITE + slug + ".html" + fragment, pages, errors)
        # Resolve the same destination from a cities/ page (prefix ../).
        check_link("cities/beijing.html", "../" + slug + ".html" + fragment, pages, errors)
        check_link("cities/guangzhou.html", "../" + slug + ".html" + fragment, pages, errors)
        check_link("cities/shenzhen.html", "../" + slug + ".html" + fragment, pages, errors)
    index = (ROOT / "llms.txt").read_text(encoding="utf-8")
    for link in re.findall(r"\]\(([^)]+)\)", index):
        if not link.startswith(SITE):
            errors.append("Unexpected guide URL in llms.txt: " + link)
        check_link("llms.txt", link, pages, errors)
    check_sitemap(errors)
    if errors:
        print("Verification failed:")
        for error in errors:
            print(" -", error)
        sys.exit(1)
    print(f"Verified {len(pages)} pages, links, {len(disk_images)} local photos, credits, metadata and sitemap.")


if __name__ == "__main__":
    main()
