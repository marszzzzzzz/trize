# Trize Company website (MVP)

Current state, open items and how to work on it: **[HANDOFF.md](HANDOFF.md)**.

Static, dependency-free site for Trize Company (Hong Kong brand incubator) and its flagship launch, Wellscare IASO.

- `site/` is what gets deployed (Vercel serves it as-is).
  - `index.html`: light brand page and dark IASO page (`#iaso`), EN / 繁中, kit chooser, cart drawer (HKD / USD).
  - `intro.html`, `intro-zh.html`: scroll-driven 3D globe intro. Opt-in: `/?intro=1` (add `&lang=zh` for 繁中).
- `src/index.src.html`: page source. Sizes written as `<n>_u` are pixels of the 1752-px reference designs;
  run `python3 tools/build_site.py` to produce `site/index.html`.
- `intro/`: globe-intro configs, built with the `globe-story-intro` skill (`python3 intro/build.py`).
- `tests/`: Playwright loop tests (`run.py`, 358 checks), hero carousel screenshots (`shot_incub.py`), reference overlay (`compare.py`) and text-position measurement (`measure.py`).

## Settings to change before launch
All in the `CONFIG` block near the top of the script in `src/index.src.html`:
`salesMode` (IN_STOCK / PRE_ORDER / KICKSTARTER), `kickstarterUrl`, `partnerEmail` (placeholder), `partnerEndpoint`
(empty = copy-and-email fallback), shipping thresholds and prices (`SKU`). Checkout is not connected yet.

Wellscare IASO and IASO ULTRA are general wellness devices; keep the safety text on the IASO page.
