# Trize website: handoff

Snapshot of 14 Dec 2026, the commit on `main` that added this file. To mark it, tag that commit `v2.6-handoff` on GitHub (Releases → Draft a new release → Choose a tag → type `v2.6-handoff`, target `main`). Read this first; `README.md` has the short version.

## Where things are

| What | Where |
|---|---|
| Live site (Vercel production) | https://trize-sepia.vercel.app |
| Globe intro | https://trize-sepia.vercel.app/intro.html and `/intro-zh.html` (opt-in from the homepage: `/?intro=1`, add `&lang=zh` for 繁中) |
| Code | GitHub `marszzzzzzz/trize`, branch `main` |
| Hosting | Vercel team "trizemars' projects", project `trize`. Every push to `main` deploys to production. There is no preview branch yet. |
| Claude preview | Artifact "Trize website MVP" (private to Mars). Its page title shows "Trize website MVP"; the repo keeps the real site title. |

## What is built

- **`site/index.html`**: one static page with two views.
  - Light brand page (default): hero, "Now incubating" brand carousel, ecosystem cards, featured launch card, incubation process, Hong Kong hub, partner form, footer.
  - Dark IASO product page at `#iaso` (also `#devices`, `#specs`, `#zones`, `#compare`): devices, specs, comparison, kit chooser, cart drawer in HKD or USD.
  - EN and 繁中 everywhere. Language is set by the toggle or `?lang=zh|en` and remembered on the device.
- **`site/intro.html`, `site/intro-zh.html`**: scroll-driven 3D globe story with five chapters (hero, origins, routes, hub, offer), styled in the site's light silver look.
- No framework, no build step on Vercel, no backend.

## Recent changes (this round)

1. Intro restyled to the site's look: frosted pill nav with the chrome logo, misty silver background, hairline grid, "01 / 04" chapter numbers, glass cards, white pill buttons.
2. Homepage hero: "Now incubating / 正在孕育品牌" carousel under the two buttons.
   - Daydaynew logo → https://daydaynew.trize.shop
   - 伴你學 logo → https://wa.me/85298614004 (WhatsApp)
   - Charlotte Jewellery (grey bold text, no logo yet) → https://www.instagram.com/charlottejewelleryhk/
   - Logos are grey and turn to full colour on hover; phones have no hover, so they stay grey there. The loop pauses on hover and stands still for visitors who turn motion off.
3. Featured launch card parked as "COMING SOON / 即將推出". It's no longer a link. The IASO page still opens from the menu ("IASO 系統") and at `#iaso`. The original card is kept in a comment beside it in `src/index.src.html` for when it goes back.

## How to change things

**Homepage** (`site/index.html`)

- Edit `src/index.src.html`, never `site/index.html`.
- Sizes written as `<n>_u` are pixels of the 1752-px reference designs.
- Run `python3 tools/build_site.py` to write `site/index.html`.
- Settings live in the `CONFIG` block in the script:
  - `salesMode`: IN_STOCK, PRE_ORDER or KICKSTARTER
  - `kickstarterUrl`
  - `partnerEmail`, `partnerEndpoint`
  - free-shipping thresholds
  - SKU prices: IASO HK$1,899, ULTRA HK$5,999
- All text is in the `T` dictionary, with `en` and `zh` side by side. Keep both languages in step.
- Phones and tablets (up to 1023px) use their own layout block. `_u` sizes shrink to 1–5px at phone width, so any spacing a reader can see there is set in px, on a 4px scale. Add a px rule there for any new `_u` gap or padding.

**Brand carousel**

- The markup is under the hero buttons, in four identical lists.
  - The first list is the one screen readers hear.
  - The other three only fill the loop. Their links have `tabindex="-1"` and their images have empty `alt`.
- Change a brand in all four lists.
- To add the Charlotte Jewellery logo:
  1. Save a transparent, trimmed image at `site/img/brands/charlotte.webp`, about 160 px tall.
  2. In each list, swap the text for `<img src="img/brands/charlotte.webp" alt="Charlotte Jewellery" width=".." height="..">`.
- `tools/make_brand_logos.py <daydaynew.png> <bannixue.png>` rebuilds the two current logos from the originals Mars sent.

**Intro**

- Edit `intro/intro.en.json` and `intro/intro.zh.json`, then run `python3 intro/build.py`.
- The build needs Mars's `globe-story-intro` Claude skill. Set `GLOBE_SKILL` to its folder if it isn't the default.
- `intro/build.py` also adds the Trize look on top of the skill's template: CSS, logo, grid, chapter numbers, same-tab links.

**Intro on phones** (26 Dec 2026)

- The globe is sized from its canvas, not the window, so it stays round while Safari's address bar moves. All pages declare `color-scheme: only light`, so dark-mode tools leave them alone.
- Both fixes are in the 26 Dec version of the `globe-story-intro` skill. Rebuilding the intros with the older version brings the oval globe back.
- The intro globe is Earth. A Mars version was tried and dropped; its branch `mars-intro` is not used.

**Homepage hero** (26 Dec 2026: Mars replaced the man)

- `site/img/hero-room.webp` is the empty studio; `site/img/hero-mars.webp` is a silver planet Mars with a transparent background. They are two CSS backgrounds on `.hero-b`, so the planet can be moved or resized without touching the photo. On phones and tablets its size is `--mars`, and the text starts at its lower edge.
- `python3 tools/make_hero_mars.py <light-hero.png> <mars-2048.webp>` rebuilds both. `light-hero.png` comes from `tools/make_plates.py`. The Mars map is `textures/mars-2048.webp` from github.com/johnmorrisdotca/wakusei-planets (NASA / JPL / USGS Viking mosaic, public domain).
- `site/img/share-mars.jpg` is the link-preview picture: a 1200×630 screenshot of the homepage. Images are cached for 7 days, so give a changed picture a new file name.

**Background images** (`site/img/*.webp`)

- `tools/make_plates.py` made these from the two reference designs.
- The references aren't in the repo, and neither is the AI-generated photography. Replace both with real product and brand photos before launch.

## Tests

```
npm i axe-core@4.10.2          # once, in the repo folder
pip install playwright && playwright install chromium
python3 tests/run.py           # 358 checks; add --shots to save screenshots to shots/
```

- Optional environment variables:
  - `CHROME`: a Chrome binary to use instead of Playwright's Chromium
  - `TRIZE_SITE`: the folder to test (default `site/`)
  - `AXE_JS`
- `run.py` covers:
  - 10 screen widths from 360 to 1752 px: layout, overlap, horizontal overflow, nav fit
  - accessibility (axe) and fonts
  - cart, kit chooser and currency
  - language and routing
  - the partner form
  - all three sales modes
  - reduced motion
- `tests/collide.py` checks both views in both languages at 360, 370, 390, 834 and 1024 px for:
  - text overlapping pictures or other text
  - pictures closer than 12px to the heading under them
  - short phrases split across lines
  - stacked blocks in cards closer than 8px
  - sideways scrolling

  The only hits it should report are the process-card titles sitting 4–5px above their own subtitles, which is deliberate.
- `tests/shot_incub.py` screenshots the hero carousel at five sizes.
- `tests/compare.py` and `tests/measure.py` overlay the render on the reference designs. They need those images, which aren't in the repo.
- Intro checks run with the skill's `scripts/check_intro.py site/ --page intro.html` (and `intro-zh.html`).

**Results at handoff**

- Site: 358/358.
- Intro: 41/41 for each language (last run after the restyle; nothing in the intro has changed since).
- impeccable (15 Dec 2026), rendered pages scanned at 1280×800 and 390×844:
  - Homepage, brand and IASO views, EN and 繁中: one finding, the brand carousel (`marquee`). It's kept because Mars asked for a carousel. It pauses on hover and stays still for visitors who turn motion off.
  - Intro 繁中: clean.
  - Intro EN: one finding, `content-hidden-at-rest`. It's the scroll story by design: chapters fade in as you reach them, and the intro test checks each one.
  - The intros need their CDN libraries (three.js, GSAP, Lenis) to render. Where the CDN is blocked, scan a copy that points at the same versions installed from npm.
  - Source-only flags left by choice: the IASO green LED glow (from the design spec) and "next-generation" in the hero copy (from the reference design).
- Lighthouse desktop: 100 / 100 / 100 / 100.
- Lighthouse mobile: 92 performance (LCP 3.3 s). That was measured before the hero preload fix and hasn't been re-measured.

## Before launch (open items)

- [ ] **Checkout** isn't connected. The cart is saved on the visitor's device only.
- [ ] **Partner email**: `partners@trize.hk` is a placeholder from the blueprint. Confirm it, or set `partnerEndpoint` to a form service.
- [ ] **Kickstarter URL** is empty. It's needed only if `salesMode` becomes KICKSTARTER.
- [ ] **Photos**: hero, product and card images are AI-generated stand-ins.
- [ ] **Charlotte Jewellery logo** not received yet.
- [ ] **Daydaynew logo**: the small print under "DAY-DAY NEW" has AI spelling errors ("SHOITS"). It's unreadable at carousel size but should be fixed before the logo is used elsewhere.
- [ ] **Daydaynew link** goes to https://daydaynew.trize.shop, which still serves the old shop. The new shop is on a login-only Vercel preview.
- [ ] **IASO launch card**: switch back from "coming soon" when ready (see above).
- [ ] **IASO safety and specs**: keep the safety text on the IASO page. Published specs: IASO is Class 3R, max 5 mW; ULTRA is Class 3B, max 20 mW.

## Decisions waiting on Mars

- **Custom domain:** which `trize.shop` subdomain should point at this site? DNS is managed on Wix. Nothing has been changed.
- **Intro:** should it become the default landing page? Right now it's opt-in (`/?intro=1`), and `/` opens the homepage.
- **Previews:** should there be a preview branch, so changes can be checked before they reach production? At the moment every push to `main` goes live.

## File map

```
site/                 deployed as-is (vercel.json: outputDirectory "site", long cache on fonts and images)
  index.html          built from src/index.src.html; do not edit by hand
  intro.html, intro-zh.html   built by intro/build.py
  fonts/, fonts.css, fonts-zh.css   self-hosted Inter Tight and Noto Serif Display; 繁中 adds Noto Sans/Serif TC from Google Fonts
  img/                background plates, icons, product crops; img/brands/ carousel logos
src/index.src.html    homepage source
intro/                intro configs and build script
tools/                build_site.py, make_plates.py, make_brand_logos.py
tests/                run.py, shot_incub.py, compare.py, measure.py
HANDOFF.md            this file
```
