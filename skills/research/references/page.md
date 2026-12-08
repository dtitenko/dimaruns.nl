# Research page: layout

The starter with all CSS is `templates/page.html`. Copy it, change the content, leave the style alone.
The style matches dimaruns.nl: warm paper, Barlow Condensed headings, Source Serif body, orange accent.
Keep the `/*fonts*/` line in the CSS: `scripts/passport.py` embeds the site fonts there as base64.

## Top of the page (always the same order)

1. `<h1>`: the title, without "Research:" or dates.
2. **Passport**: grey block placed by `scripts/passport.py`, never drawn by hand. Each item on its own line:
   Written by · Checked by · Verified N of N · Cost · Created · Updated · Version.
3. `<p class="meta">`: date and who it is for / what it is about, one line.
4. **"The gist in a minute"** (`.tldr`): the first line is a direct verdict (take / don't take / on what
   conditions), then 5–7 points, each with a number, the last one what to do. Someone reading on a phone
   has the answer in 60 seconds.
5. **Contents** (`nav.toc`): numbered plan 1, 2, 2.1, 2.2 with the same numbers in the headings.
   Not a list of link pills. `scripts/toc.py page.html` builds it from `h2/h3`.

## Body

- At least **3 visual blocks**: a banner with 3–4 key numbers (`.kpis`), comparison bars (`.bars`),
  steps/scale (`.steps`), a table only where nothing else works. The reader should "see" the conclusion
  before the text.
- 3–7 paragraphs or points per section, the strongest numbers. One point, once.
- Details, methodology, raw lists go under `<details class="fold">`.
- **Sources folded**: `<details class="fold"><summary>Sources <span class="cnt">— 42 links</span></summary>`.
- Shopping lists (gear, cars, housing, gifts): **every item a card with a photo** (`.cards`).
  Check every image URL with `curl -o /dev/null -w '%{http_code}'` = 200, add `onerror` to `<img>`.
- "What I could not find": a short separate section if something was out of reach. Honest beats smooth.

## Technical

- Light only (the site's paper colour, white when printed), no `prefers-color-scheme: dark`: pages get forwarded and printed.
- Full `<!doctype html>` wrapper, `charset`, `viewport`, CSS and JS inline: one file, works offline.
- noindex meta block right after `viewport` (in the starter).
- "⬇ Save" button in the top right corner (in the starter): saves the page as a file.
- Body size up to ~60 KB, not counting the ~145 KB of embedded fonts. Over 100 KB: a separate pass "cut in half, lose nothing important".
- Check at 375 px width: no horizontal scroll, tables scroll inside themselves.
