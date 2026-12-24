"""Checks for the source register, Chinese returnee pages, and shared site rules."""

from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit

try:
    import yaml
except ImportError:
    print("PyYAML is required: python3 -m pip install pyyaml")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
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
    "css/styles.css",
    "docs/monetization.md",
    "docs/sources.yml",
    "docs/sources-recheck.md",
    "scripts/recheck-sources.py",
    "README.md",
]
ENGLISH_FILES = [
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
    "credits.html",
    "changelog.html",
    "cities/index.html",
    "cities/beijing.html",
    "cities/shanghai.html",
    "cities/guangzhou.html",
    "cities/shenzhen.html",
]
ENGLISH_GUIDE_PAGES = [
    "index.html",
    "apps.html",
    "online.html",
    "visas.html",
    "payments.html",
    "checklist.html",
]
SW20_ENGLISH_PAGES = [
    "cities/beijing.html",
    "cities/shanghai.html",
]
SW30_ENGLISH_PAGES = [
    "changelog.html",
    "cities/index.html",
    "cities/guangzhou.html",
    "cities/shenzhen.html",
]
ZH_FILES = [
    "zh/index.html",
    "zh/entry.html",
    "zh/payments.html",
    "zh/apps.html",
    "zh/online.html",
    "zh/checklist.html",
]
HTML_FILES = ENGLISH_FILES + ZH_FILES
GUIDE_PAGES = ENGLISH_GUIDE_PAGES + SW20_ENGLISH_PAGES + SW30_ENGLISH_PAGES
SEED_URLS = [
    "https://english.beijing.gov.cn/latest/specials/essentialtipsfornewarrivals/paymentservices/202408/t20240830_3785647.html",
    "https://www.travelchina.org.cn/en/article/npJ3PCd4UDdU",
    "https://en.nia.gov.cn/n147418/n147463/c243408/content.html",
    "https://www.nia.gov.cn/n741440/n741577/c1829939/content.html",
    "https://cs.mfa.gov.cn/lh/lhqz_149493/cjwd/",
    "https://en.nia.gov.cn/n147418/n147463/c243290/content.html",
    "https://cs.mfa.gov.cn/lh/lhqz_149493/list/202607/t20260713_11981384.html",
    "https://en.nia.gov.cn/n147418/n147463/c183412/content.html",
    "https://en.nia.gov.cn/n147413/c217834/content.html",
    "https://en.nia.gov.cn/n147418/n147468/c187308/content.html",
    "https://www.nia.gov.cn/n741440/n741542/c1832135/content.html",
    "https://www.visaforchina.cn/MNL4_EN/tongzhigonggao/593655702300528640.html",
    "https://jm.china-embassy.gov.cn/eng/lsfw/in/202612/t20261218_12082191.htm",
    "https://en.nia.gov.cn/n147418/n147463/c180637/content.html",
    "https://cs.mfa.gov.cn/lh/lhqz_149493/qzxz/202608/t20260806_11999100.html",
    "https://consular.mfa.gov.cn/VISA/",
    "https://us.china-embassy.gov.cn/eng/lsfw/zj/notice/202509/t20250920_11712385.htm",
    "https://www.visaforchina.cn/",
    "https://www.gov.uk/foreign-travel-advice/china/entry-requirements",
    "https://en.nia.gov.cn/n147418/n147463/c237273/content.html",
    "https://english.shanghai.gov.cn/en-PaymentsInShanghai/20260920/f22b7e0f606c407e9da9d26b089eac48.html",
    "https://www.alipayplus.com/pay-in-the-chinese-mainland/",
    "https://us.china-embassy.gov.cn/eng/zytz/202607/P020260702100674512445.pdf",
    "https://cs.help.wechat.com/hc/en-us/articles/11975770896271-How-to-Set-Up-International-Cards-for-Weixin-Pay",
    "https://www.tencent.com/mobile-payment-solutions-for-your-china-journey-a-practical-guide/",
    "https://english.shanghai.gov.cn/en-Individuals-BankingandPayments-Payments/20260921/c2c94d06a0454c8fa05386b80d0ae865.html",
    "https://www.americanexpress.com/en-sg/business/merchant/explore-china-with-amex/",
    "https://idocs.alipay.com/intl-website/intl-website/en/american-express-and-alipay-to-enable-seamless-payments-for-international-travelers-in-china",
    "https://help.wechat.com/cgi-bin/micromsg-bin/oshelpcenter?id=2307257v3auq230725eifffi&opcode=2&pid=1003394&t=help_center%2Fw_topic_detail",
    "https://www.gov.uk/foreign-travel-advice/china/safety-and-security",
    "https://support.apple.com/en-us/123879",
    "https://tjca.miit.gov.cn/bsfw/bszn/art/2026/art_4cdc69ee883e409990033d44b49e0fab.html",
    "https://www.cac.gov.cn/1996-02/06/c_126468621.htm",
    "https://gaj.sanya.gov.cn/gajsite/fggwxx/202510/523147abfc9a4bafb069285b1289e29f.shtml",
    "https://english.shanghai.gov.cn/en-Individuals-MobileandInternet-Popularapps/20260826/7fbc0bbb51b341fcbb65c83986a6e32a.html",
    "https://www.apple.com/legal/privacy/data/en/apple-maps/",
    "https://english.shanghai.gov.cn/en-UsefulApps/20241211/5ff10b950a874fd3a54bd0584235f7a2.html",
    "https://play.google.com/store/apps/details?hl=en_US&id=com.sdu.didi.psnger",
    "https://english.beijing.gov.cn/travellinginbeijing/transportation/202006/t20200623_1931439.html",
    "https://www.enghunan.gov.cn/hneng/Services/Live/Transportation/UrbanTransport/202506/t20250605_33692321.html",
    "https://www.12306.cn/en/index.html",
    "https://www.12306.cn/en/register.html",
    "https://www.12306.cn/en/faq.html",
    "https://wb.beijing.gov.cn/home/index/wsjx/202401/t20240115_3535596.html",
]
MUST_VERIFY = [
    ("zh/index.html", "在外国出生"),
    ("zh/entry.html", "在外国出生"),
    ("zh/payments.html", "境外发行的银行卡"),
    ("zh/payments.html", "代付"),
    ("zh/apps.html", "持中国居民身份证"),
    ("zh/checklist.html", "海关"),
]


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_viewport = False
        self.has_title = False
        self.lang = ""
        self.links = []
        self.images = []
        self.image_urls = []
        self.in_title = False
        self.title_text = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html" and attrs.get("lang"):
            self.lang = attrs.get("lang")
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
        if tag in ("img", "source") or attrs.get("as") == "image":
            sources = [attrs[key] for key in ("src", "data-src") if key in attrs]
            for key in ("srcset", "data-srcset"):
                for item in attrs.get(key, "").split(","):
                    if item.strip():
                        sources.append(item.split()[0])
            self.image_urls.extend(sources)

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
            if self.title_text.strip():
                self.has_title = True

    def handle_data(self, data):
        if self.in_title:
            self.title_text += data


def image_name(src):
    return Path(unquote(urlsplit(src).path)).name


def main():
    missing = [p for p in REQUIRED if not (ROOT / p).is_file()]
    if missing:
        print("Missing files:", ", ".join(missing))
        sys.exit(1)

    if (ROOT / ".github" / "workflows").exists():
        print("GitHub Actions workflows are not allowed for this task.")
        sys.exit(1)

    if not (ROOT / "changelog.html").is_file():
        print("changelog.html is required")
        sys.exit(1)
    for banned in [
        "changed.html",
        "zh/changed.html",
        "zh/changelog.html",
    ]:
        if (ROOT / banned).exists():
            print(f"Public changelog file is not allowed: {banned}")
            sys.exit(1)

    image_dir = ROOT / "images"
    if not image_dir.is_dir():
        print("Missing images/ directory")
        sys.exit(1)

    errors = []
    cited_by_page = {name: set() for name in HTML_FILES}
    credits_text = (ROOT / "credits.html").read_text(encoding="utf-8")
    used_images = set()

    register = yaml.safe_load((ROOT / "docs" / "sources.yml").read_text(encoding="utf-8"))
    sources = register.get("sources") if isinstance(register, dict) else None
    if not isinstance(sources, list) or not sources:
        print("docs/sources.yml must contain a sources list")
        sys.exit(1)

    required_fields = ["id", "url", "title", "publisher", "pages", "last_checked"]
    register_by_url = {}
    for entry in sources:
        for field in required_fields:
            if not entry.get(field):
                errors.append(f"sources.yml entry missing {field}: {entry.get('id')}")
        if not entry.get("key_sentence") and not entry.get("content_hash"):
            errors.append(f"sources.yml entry needs key_sentence or content_hash: {entry.get('id')}")
        if entry.get("content_hash") and not entry.get("hash_method"):
            errors.append(f"sources.yml entry with content_hash needs hash_method: {entry.get('id')}")
        if entry.get("status") not in {"ok", "changed", "unreachable", "superseded"}:
            errors.append(f"sources.yml entry has invalid status: {entry.get('id')}")
        url = entry.get("url")
        if url in register_by_url:
            errors.append(f"duplicate register url: {url}")
        register_by_url[url] = entry

    for url in SEED_URLS:
        if url not in register_by_url:
            errors.append(f"seed URL missing from docs/sources.yml: {url}")

    for name in HTML_FILES:
        path = ROOT / name
        parser = PageParser()
        text = path.read_text(encoding="utf-8")
        parser.feed(text)
        if not parser.has_viewport:
            errors.append(f"{name}: missing viewport meta")
        if not parser.has_title:
            errors.append(f"{name}: missing title")
        if name in ZH_FILES:
            if parser.lang != "zh-Hans":
                errors.append(f"{name}: html lang must be zh-Hans")
            if "来源核查日期" not in text or "2026年12月21日" not in text:
                errors.append(f"{name}: missing Chinese checked date")
            if "credits.html" not in text:
                errors.append(f"{name}: missing link to image credits")
            if not parser.images:
                errors.append(f"{name}: expected local photographs")
        else:
            if not parser.lang:
                errors.append(f"{name}: missing html lang")
            if name != "credits.html" and "credits.html" not in text:
                errors.append(f"{name}: missing link to image credits")
            if name in ENGLISH_GUIDE_PAGES and "Checked 20 December 2026" not in text and "checked 20 December 2026" not in text:
                errors.append(f"{name}: missing checked date")
            if name in SW20_ENGLISH_PAGES:
                if "Sources checked" not in text:
                    errors.append(f"{name}: missing Sources checked stamp")
                if "Checked 22 December 2026" not in text and "checked 22 December 2026" not in text:
                    errors.append(f"{name}: missing SW-20 checked date")
                if "stamp-note" not in text:
                    errors.append(f"{name}: missing stamp-note caveat")
            if name in SW30_ENGLISH_PAGES:
                if "Sources checked" not in text:
                    errors.append(f"{name}: missing Sources checked stamp")
                if "Checked 24 December 2026" not in text and "checked 24 December 2026" not in text:
                    errors.append(f"{name}: missing SW-30 checked date")
                if "stamp-note" not in text:
                    errors.append(f"{name}: missing stamp-note caveat")
            if name.startswith("cities/"):
                expected = "../zh/index.html"
            else:
                expected = "zh/index.html"
            if f'href="{expected}"' not in text and f"href='{expected}'" not in text:
                errors.append(f"{name}: missing 回国 navigation link")
            if "回国" not in text:
                errors.append(f"{name}: missing 回国 label")
        changelog_href = "../changelog.html" if name.startswith(("zh/", "cities/")) else "changelog.html"
        if f'href="{changelog_href}"' not in text and f"href='{changelog_href}'" not in text:
            errors.append(f"{name}: missing changelog footer link")
        if "docs/monetization.md" in text:
            errors.append(f"{name}: monetization plan should not be linked from the site")
        if "docs/sources.yml" in text or "sources.yml" in text:
            errors.append(f"{name}: docs/sources.yml should not be linked from the site")
        for href in parser.links:
            if href.startswith(("http://", "https://", "mailto:", "#")):
                if href.startswith(("http://", "https://")):
                    clean = href.replace("&amp;", "&")
                    if name != "credits.html" and "wikimedia.org" not in clean and "creativecommons.org" not in clean:
                        cited_by_page[name].add(clean)
                        if clean not in register_by_url:
                            errors.append(f"{name}: cited URL missing from docs/sources.yml: {clean}")
                        else:
                            pages = register_by_url[clean].get("pages") or []
                            if name not in pages:
                                errors.append(f"{name}: docs/sources.yml pages list missing {name} for {clean}")
                continue
            target = href.split("#", 1)[0]
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                errors.append(f"{name}: broken internal link {href}")
        if name in GUIDE_PAGES and not parser.images:
            errors.append(f"{name}: expected local photographs")
        for img in parser.images:
            src = img.get("src") or img.get("data-src")
            if not src:
                errors.append(f"{name}: img missing src or data-src")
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
        for src in parser.image_urls:
            if urlsplit(src).scheme or src.startswith("//"):
                errors.append(f"{name}: hotlinked image {src}")
                continue
            filename = image_name(src)
            used_images.add(filename)
            if filename not in credits_text:
                errors.append(f"{name}: image {src} is not listed on credits.html")

    disk_images = {p.name for p in image_dir.iterdir() if p.is_file()}
    unused = sorted(disk_images - used_images)
    if unused:
        errors.append("images on disk but unused: " + ", ".join(unused))
    for filename in sorted(disk_images):
        if filename not in credits_text:
            errors.append(f"credits.html does not mention {filename}")
        block_ok = "Author:" in credits_text and "License:" in credits_text and "Source:" in credits_text
        if not block_ok:
            errors.append("credits.html is missing author, license, or source labels")
            break

    for entry in sources:
        url = entry.get("url")
        for page in entry.get("pages") or []:
            if page not in cited_by_page:
                errors.append(f"docs/sources.yml pages list names unknown file {page} for {entry.get('id')}")
            elif url not in cited_by_page[page]:
                errors.append(f"docs/sources.yml pages list includes {page}, but that file does not cite {url}")

    for name, needle in MUST_VERIFY:
        text = (ROOT / name).read_text(encoding="utf-8")
        if needle not in text:
            errors.append(f"{name}: expected carried-forward item mentioning {needle}")
            continue
        if "未核实" not in text:
            errors.append(f"{name}: carried-forward item is not marked 未核实")

    for name in ZH_FILES:
        text = (ROOT / name).read_text(encoding="utf-8")
        if "<sup>" not in text and "未核实" not in text:
            errors.append(f"{name}: expected citations or 未核实 markers")

    changelog_text = (ROOT / "changelog.html").read_text(encoding="utf-8")
    if "What changed" not in changelog_text:
        errors.append("changelog.html: expected What changed heading or title")
    for marker in (
        "20 December 2026",
        "21 December 2026",
        "22 December 2026",
        "24 December 2026",
        "cities/beijing.html",
        "cities/guangzhou.html",
        "cities/shenzhen.html",
        "zh/index.html",
    ):
        if marker not in changelog_text:
            errors.append(f"changelog.html: missing starting entry marker {marker}")

    if errors:
        print("Verification failed:")
        for err in errors:
            print(" -", err)
        sys.exit(1)

    print(
        f"verify_sw11.py: pages, links, {len(disk_images)} local images, credits, "
        f"Chinese pages, and {len(sources)} registered sources look good."
    )


if __name__ == "__main__":
    main()
