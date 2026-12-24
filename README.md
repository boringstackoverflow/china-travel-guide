# China Travel Guide

A static first-trip guide for visitors to mainland China, with a Simplified Chinese 回国 section for people returning to the mainland. It runs from the repository root on GitHub Pages, with no build step, framework, remote fonts, trackers, ads or API keys.

## Local preview

Run `python3 -m http.server 8000` and open [the homepage](http://localhost:8000/). Compare [day](http://localhost:8000/?theme=light) and [night](http://localhost:8000/?theme=dark). Use the theme switch in the footer to change the palette. The browser remembers your choice on this device.

All articles, citations, navigation, FAQs and task labels are in HTML. JavaScript enhances them with search, a mobile menu, section highlighting, theme switching and a printable checklist. Search runs locally. Only the theme preference and checked task IDs are stored in the browser. Clearing site data removes both.

## Editing

- Keep existing filenames and heading IDs stable. Other pages and search results link to them.
- Edit guide text, source links and checked dates together. Keep unresolved claims marked as unverified. Update the matching JSON-LD when changing the heading, description, review date or citations.
- Search entries live in `assets/search.js`. Press / or Ctrl/Cmd+K to test. Check direct links to 240-hour transit, Alipay fees, Amex, eSIMs and train tickets.
- The homepage gallery opens on Pudong, Shanghai. Use the previous and next buttons, arrow keys with a control focused, or swipe horizontally to change scenes. The first image loads without JavaScript. For later slides, use `data-srcset` on each source and `data-src` on its image so `assets/gallery.js` can load it on demand.
- Checklist boxes have stable IDs. Keep task counts in sync on the checklist and in the metadata if steps change. Change the storage version for incompatible changes.
- Credit local images on `credits.html`. The Pudong and Li River illustrations, Shanghai social preview and four guide covers are AI-generated. The 42 Wikimedia Commons photographs retain the licenses listed on the credits page. Newsreader and Inter are bundled with their SIL Open Font License (OFL) files in `assets/fonts/`.
- The 回国 pages live under `zh/`. English pages link there from the header and footer. Keep unsourced returnee claims marked 未核实. `docs/sources.yml` is an internal source register and is not a site page.
- City guides live under `cities/`. This slice publishes Beijing, Shanghai, Guangzhou and Shenzhen plus a Cities hub. National visa, payment, app and connectivity rules stay on the English pages; city pages link to them.
- `changelog.html` is the public “What changed” page, linked from the footer.
- `docs/product-specs/` is internal product writing. It is not a public site section.
- `_config.yml` excludes internal notes, verification scripts and this README from the GitHub Pages build. Exclusion does not make a public repository private.

## Verify and publish

Run `./scripts/verify.sh` (Bash and Python 3) before publishing. The script runs the redesign SEO checks and the source-register and Chinese-page checks. Also run `node --check` on the JavaScript files if Node is available. Test navigation, the manual image carousel, search and checklist persistence on desktop and phone. Recheck registered sources locally with `python3 scripts/recheck-sources.py`.

Canonical, social and structured URLs use [the GitHub Pages project address](https://boringstackoverflow.github.io/china-travel-guide/). Update them together with `sitemap.xml` and the topic links in `llms.txt` and the verifier’s SITE value if the site moves. The sitemap lists every live public page: the seven English pages, the six `zh/` pages, `changelog.html`, and the five `cities/` pages (`cities/index.html`, `cities/beijing.html`, `cities/shanghai.html`, `cities/guangzhou.html`, `cities/shenzhen.html`). The Cities hub canonical URL is the explicit `cities/index.html` file, not a directory URL. Crawler access settings belong to the host root. A robots file in this project subdirectory cannot manage crawling for the host.

After release, submit the sitemap in Search Console. Compare clicks, impressions and CTR by landing page and query over comparable time periods. This measures search clicks. Measuring the share of homepage visitors who open a guide would require separate analytics, which this project does not include.
