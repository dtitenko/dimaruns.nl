# Setup (once, ~30 minutes)

## 1. Site: private repo on r.dimaruns.nl

The dimaruns.nl repo is public, so research pages live in the **private** repo `dtitenko/dima-research`,
deployed as its own Cloudflare Worker `dima-research` on `r.dimaruns.nl`:

```
site/<24 chars>/index.html    ← research pages, added by scripts/new_page.py
site/_headers                 ← noindex, no-referrer on every path
site/robots.txt               ← User-agent: *  Disallow: /
pages.json                    ← list of pages (not served)
wrangler.jsonc                ← assets-only Worker with the r.dimaruns.nl custom domain
.github/workflows/deploy.yml  ← wrangler deploy on every push to main
```

To do once:
1. Cloudflare API token with Account → Workers Scripts: Edit and Zone `dimaruns.nl` → Workers Routes: Edit.
   Repo secret `CLOUDFLARE_API_TOKEN`, repo variable `CLOUDFLARE_ACCOUNT_ID`.
2. In Cloudflare: Security → Bots → **Block AI Scrapers and Crawlers**.
3. Link the skill into your user skills so Claude finds it in any folder:
   `New-Item -ItemType Junction -Path "$HOME\.claude\skills\research" -Target "$HOME\dev\dimaruns.nl\skills\research"`

## 2. Telegram

1. @BotFather → `/newbot` → token.
2. Start a private chat with the bot and send it any message.
3. Chat id: `curl "https://api.telegram.org/bot<TOKEN>/getUpdates"` → `chat.id`.

## 3. `~/.config/dima-research/.env` (never committed or shared)

Template: `.env.example` next to SKILL.md.

```bash
DR_TG_TOKEN=123456:ABC…
DR_CHAT=123456789                          # your private chat with the bot
DR_DOMAIN=r.dimaruns.nl
DR_SITE_REPO=~/dev/dima-research
DR_LEDGER=~/.config/dima-research/posts-ledger.jsonl
DR_LANG=en
DR_TZ=Europe/Amsterdam
```

## 4. Check

```bash
python3 scripts/tg_post.py --selftest      # token works, bot sees the chat
```
