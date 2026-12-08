---
name: research
description: >-
  Turnkey research in the Dima Runs pipeline: facts only with evidence, every claim checked by
  independent checker subagents, a clean HTML page on r.dimaruns.nl at an unguessable address hidden
  from search, a layout check, one browser opening, and a full post in the private Telegram chat
  (link in the title, sections, HTML file as a reply, message ids in the ledger). Use ALWAYS when
  asked for research, a report, an overview, a shortlist or a fact sheet. Triggers: "research",
  "do a research", "look into…", "collect everything about…", "what is known about", "compare",
  "find options", "how much does it cost", "find listings", "post the research".
---

# Dima Runs Research

The user says "research" and can relax. The agent does everything else in the same turn, without
asking "can I open the site?", "merge?" or "where do I post?". Research is not done until every step
below is done. A report in a folder on disk is not a result. **The result is a link and a post.**

Everything is private: the page lives in a private repo, is served at a random address hidden from
search, and the post goes only to the private Telegram chat.

One-time setup: `references/setup.md` (site repo, subdomain, bot, chat, `.env`).
Scripts are in `scripts/`, standard library only, Python 3.9+ (`python` instead of `python3` on Windows).

## Pipeline: 7 steps, none optional

| # | Step | Done when |
|---|---|---|
| 1 | Collect facts with evidence | every claim has a URL and a verbatim quote in `evidence/*.jsonl` |
| 2 | Page from the template | `templates/page.html`, ≥ 3 visual blocks, "The gist in a minute", numbered contents |
| 3 | **Independent check** | two checker verdict files, everything SUPPORTED, the rest removed from the text |
| 4 | Passport at the top | `scripts/passport.py` added author, checker, N of N, cost, dates, version |
| 5 | Publish | git push → CI → `https://r.dimaruns.nl/<24 chars>/`, `curl` = 200, noindex on three levels |
| 6 | Look, then show | layout checked in your own browser, then opened **exactly once** in the user's browser |
| 7 | Telegram post | `scripts/tg_post.py` returned the `message_id` of the post and the file, ledger row written |

Updating a page means steps 3–7 again with version +1 and a new post with "— 2" in the title.

`<ROOT>` is the research working folder inside the private site repo, outside `site/` so it is never deployed:
`$DR_SITE_REPO/work/<yymmdd-hhmm>/`, no topic in the name. `work/` is git-ignored: it never reaches GitHub.

## 1. Facts only with evidence

- Every claim with a number, date, price, law, spec or "this link leads to this listing" is a line in
  `<ROOT>/evidence/<section>.jsonl`:
  `{"id":"m6-price","text":"MacBook M6 32 GB costs $2,399","url":"https://…","snippet":"<verbatim from the page>"}`
- No verbatim snippet, no claim. Not "about", not "according to some sources": it goes.
- Take price and area from the listing page itself, not from the card in a list.
- Open sources yourself, without asking: WebSearch, WebFetch, curl, the built-in browser. 403 or a
  captcha means another route (cache, mirror, another outlet); if nothing works, it goes into
  "What I could not find".
- Large research (wider than one search session): 6–12 independent sections, each a separate subagent
  writing to its own file, state in `manifest.json`; rerun only unfinished ones. Each subagent writes to
  its own subfolder, otherwise they overwrite each other's files.

## 2. A page people want to read

Full rules: `references/page.md`, starter: `templates/page.html`. In short:
dimaruns.nl style, light only · `<h1>` → passport → "The gist in a minute" (verdict + 5–7 points with numbers, the
last one an action) → numbered contents 1, 2, 2.1 · at least **3 visual blocks** (key numbers banner,
bars, scale, steps) · sources folded under `<details>` · shopping lists as cards with photos ·
"⬇ Save" button · noindex meta tags · body up to ~60 KB: bigger is not better. Every factual claim is
marked `data-claim="<id>"` matching `evidence`. Page and post language is `DR_LANG` (default English),
whatever language the conversation is in.

## 3. Independent check: no publishing without it

The model that wrote the text does not see its own additions. Two independent checker subagents
verify every claim, neither sees the other's result:

```
Agent(subagent_type: "general-purpose", model: "opus",
      prompt: <references/checker-prompt.md with <ROOT> and <HEAD> = a, then b>)
```

Each writes `<ROOT>/checker/<HEAD>.json`. A claim counts only when **both** say SUPPORTED with a URL and
a verbatim quote. The checker **opens every URL itself** and looks at what is there now, it does not
trust the stored snippet. Everything that is not SUPPORTED is removed from the text and the check runs
again until there are zero problems. Disagreement is not hidden: a separate line "the check disagrees".

**Judgements without a URL** (categorise, rate, group) are checked blind: a checker does the same work
on the same input without seeing the author's labels; the match rate goes into the passport, and
differences are either resolved by a third checker or both opinions are shown. "Not checked" does not exist.

Same model family on both sides is a weaker check, so the passport says so honestly:
`--checker "Claude Opus ×2 (independent subagents, same model family)"`. For money and law, say this
limitation in the gist too.

## 4. Passport at the top of the page

```bash
python3 scripts/passport.py <ROOT>/index.html --verdicts <ROOT>/checker/a.json <ROOT>/checker/b.json \
  --author "Claude Opus 5.5" --checker "Claude Opus ×2 (independent subagents, same model family)" \
  --cost '≈ $4.20 (Virtual)' --version 1
```
The script exits with code 1 if any claim is not SUPPORTED in every verdict file or a `data-claim` has
no verdict. Otherwise it puts a grey passport under `<h1>` (each item on its own line: written by ·
checked by · verified N of N · cost · created · updated · version) and writes `evidence.json` next to it.
Version comes from the previous passport +1; a recheck before the first publish is `--version 1` explicitly.
A page without facts (a how-to, a landing) uses `--no-facts` instead of `--verdicts`.
**Cost is always a number.** `(Virtual)` is a subscription (Claude Code), `(API)` is real money from a
key. `$0` is forbidden: it hides the scale of the work. Count author and checker tokens.

## 5. Publishing: only through git

```bash
python3 scripts/new_page.py <ROOT>/index.html
# → URL=https://r.dimaruns.nl/<24 a-z0-9>/  DIR=<site repo>/site/<24>/
cd "$DR_SITE_REPO" && git add -A && git commit -m "page: research-<N>" && git push
curl -s -o /dev/null -w '%{http_code}\n' "$URL"      # wait for 200 (404 for the first seconds)
```
- The address is 24 random characters, no words: it can't be guessed, and the link can be forwarded.
- Commit messages never contain the topic: `page: research-<N>` where N comes from `pages.json`.
- Hidden from search on **three levels**: meta tags in the HTML, `X-Robots-Tag` in `_headers`,
  `robots.txt`. Check: `curl -sI "$URL" | grep -i x-robots`.
- No manual deploys to production (`wrangler deploy`): only a push to `main`, then CI.
- Updating a page: write to the same folder (`DIR`), the address does not change.

## 6. Look with your own eyes, then show

1. **Check in your own (built-in) browser**, not the user's: images load, nothing is misaligned,
   contents links work, `details` open, readable on a phone (375 px). Sound in the built-in browser is
   always off. If something is wrong, fix and redeploy before giving the link.
2. **Show once** in the user's default browser (`start "" "$URL"` on Windows, `open "$URL"` on macOS).
   Never open the same page a second time.

## 7. Telegram post: complete, not "here's a link"

```bash
python3 scripts/tg_post.py --post post.html --file "$DIR/index.html" --url "$URL" --title "Research title"
```
The script checks the post and refuses if: shorter than 1,200 or longer than 4,096 characters; the
first line is not a title linking to `--url`; fewer than three bold sections; no cost or "Version N";
markdown (`**`, `#`, `- `); unclosed tags. Then it sends the post as text to `DR_CHAT`, **the HTML file
as a reply to it**, and writes both `message_id`s to the `DR_LEDGER` ledger: without the ids the post
can't be edited or deleted. Post format: `references/telegram.md`.

Updated the page: a **new post** to the same chat with "— 2" at the end of the title and the line
"🔢 Version 2". An update without a post means the reader doesn't know they are reading the old one.

## Don't

- 🚫 post without a passport saying "Verified N of N", even "just to show quickly"
- 🚫 let the author verify its own text
- 🚫 ask "can I open the site?", "merge?", "where do I post?": that is decided here
- 🚫 hand over a local file instead of a link; open the page twice; do intermediate work in the user's browser
- 🚫 a bare URL in the post, a post without the file, a post without `message_id` in the ledger
- 🚫 the research topic in commit messages, branch names or file names in the site repo
- 🚫 `$0` cost, a dark theme, contents as unnumbered link pills, 50 sources as an open list
