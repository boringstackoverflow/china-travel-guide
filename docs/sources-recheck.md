# Local source recheck

This note is an internal maintenance procedure. It is not a public guide page.

`docs/sources.yml` lists the official and platform URLs cited by the English guide and the Simplified Chinese 回国 pages. There is no GitHub Action for this check.

## Weekly recheck

From the repository root:

```bash
python3 scripts/recheck-sources.py
```

The script fetches each `url` and compares only the `key_sentence` and/or `content_hash` fields that are set on that entry. It prints one status per entry:

- `ok` — every field that is set still matches
- `changed` — a set `key_sentence` is missing, or a set `content_hash` differs
- `unreachable` — the fetch failed
- `superseded` — the entry is already marked superseded

The script does not edit public HTML and does not update `last_checked`. If a source changed or became unreachable, a person reviews the citing page before any public edit. Update `last_checked` only after a person confirms the cited claim still holds.

To recheck one entry:

```bash
python3 scripts/recheck-sources.py --id nia-unilateral-qa
```

## Hash method

`sha256-normalized-visible-text-v1`:

1. Fetch the URL.
2. If the body is gzip-compressed, decompress it.
3. If the body is a PDF, extract text with `pypdf`.
4. Otherwise decode HTML as UTF-8, then GB18030, then Latin-1.
5. Drop `script`, `style`, `noscript`, and `svg` contents.
6. Unescape entities and collapse whitespace.
7. If that visible text is almost empty, fall back to decoded HTML with tags removed, then to the raw decoded HTML. This covers JavaScript shells such as the MFA visa portal.
8. Hash the normalised text with SHA-256 and store it as `sha256:` plus the hex digest.

Some help-centre hosts currently answer scripted fetches with HTTP 403 or a similar block. Those entries are reported as `unreachable` until a person opens the URL in a browser.

## After a change

If a published returnee claim is later found wrong, mark it 未核实 or correct it on a new branch, update the page checked date and the register `last_checked`, and do not silently edit history.
