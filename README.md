# China Travel Guide

Free China travel guide for foreign visitors: apps, connectivity, visas, and paying with foreign cards.

This repository is a static site. It uses plain HTML and CSS. There are no GitHub Actions, no analytics scripts, and no payment or ad code.

## Site structure

| Path | What it is |
| --- | --- |
| `index.html` | Home page |
| `apps.html` | Apps to install before arrival |
| `online.html` | eSIM, local SIM, roaming, hotel Wi-Fi, VPN caveats |
| `visas.html` | Entry and visa basics, with official sources |
| `payments.html` | Alipay, WeChat Pay, foreign cards, cash |
| `checklist.html` | Before-you-go checklist |
| `credits.html` | Photo sources, authors, and licenses |
| `zh/` | Simplified Chinese 回国 pages for people returning to mainland China |
| `css/styles.css` | Shared styles |
| `images/` | Local copies of openly licensed photographs |
| `docs/monetization.md` | Internal monetization plan, not a site page |
| `docs/sources.yml` | Internal source register, not a site page |
| `scripts/verify.sh` | Local HTML, link, image, and credit checks |
| `scripts/recheck-sources.py` | Local weekly source recheck |

Factual claims about visas, card linking, fees, and app requirements cite a source and a checked date. Points that could not be verified are marked on the page.

## How the site would be served

GitHub Pages can host this branch later, without a workflow:

1. In the repository settings, enable Pages from a branch.
2. Choose the default branch and either the repository root or `/docs`.

The current files are meant to be served from the **repository root**, because `index.html` sits at the top level. If Pages is later set to `/docs`, the HTML, CSS, and script files would need to move into `docs/` first. `docs/monetization.md` is a planning note and should stay unpublished as a guide page.

This README does **not** enable GitHub Pages.

## Local preview

From the repository root:

```bash
python3 -m http.server 8000
```

Then open `http://127.0.0.1:8000/`.

## Checks

```bash
./scripts/verify.sh
```

The script checks that required files exist, that each HTML page has a viewport tag and a title, that internal links resolve, that every image file is stored locally with alt text and dimensions, and that every photograph is listed on `credits.html`. It also checks the Simplified Chinese pages, the internal source register, and that `docs/sources.yml` is not linked from public HTML.

Local source recheck:

```bash
python3 scripts/recheck-sources.py
```
