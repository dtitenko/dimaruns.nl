---
title: I type "research", Claude does the rest
date: 2026-12-08
slug: claude-research-skill
summary: A Claude Code skill that turns one word into a fact-checked web page and a Telegram post. Every claim carries a source and a verbatim quote, two independent subagents verify each one, and a script refuses to publish until they agree.
tags: [it, ai]
image: /assets/research-pipeline.png
imageAlt: "Pipeline diagram. The user types research. The Author agent collects facts and quotes and writes the page, then two checker subagents open every source. The script passport.py compares both verdicts: claims that are not supported go back to the Author, and when all are supported, the page and a Telegram post go out and the user gets a private link."
---

Ask an AI to research something and you usually get a wall of text in the chat. It sounds confident, half the numbers have no source, and a week later you can't find it. I wanted one word from me and a result I can open on my phone, forward and trust.

So I built a [research skill](https://github.com/dtitenko/dimaruns.nl/tree/main/skills/research) for Claude Code. I type "research", and Claude runs a fixed pipeline in the same turn, without asking me anything. Research isn't done until every step is done, and the result is never a file on disk: it's a link and a post.

## An example

> research Saucony for marathon race

The result is [this page](https://r.dimaruns.nl/jfw8ydrlxsh50cks3b6jz96w/): a comparison of three racing shoes with prices, weights and specs. It opens with "The gist in a minute", a one-line verdict and points with numbers, followed by numbered contents, key-number tiles, bar charts, product cards, a specs table and 14 folded sources. It ends with "What I could not find": an honest "I don't know" beats a confident guess.

## The pipeline

Seven steps, none optional:

| # | Step | Done when |
|---|---|---|
| 1 | Collect facts | every claim has a URL and a verbatim quote |
| 2 | Write the page | the template is filled, with at least 3 visual blocks |
| 3 | Independent check | two checker verdicts, every claim SUPPORTED |
| 4 | Passport | `passport.py` added author, checker, N of N, cost, version |
| 5 | Publish | git push, CI deploy, the URL returns 200 |
| 6 | Look, then show | layout checked, then opened once in my browser |
| 7 | Telegram post | `tg_post.py` returned the message ids |

The "done when" column matters more than the steps. Each condition is something a script or a `curl` can check, so the agent can't declare victory early.

## Evidence first, text second

Every number, price, date or spec is a line in an evidence file before it appears in the text:

```json
{
  "id": "elite3-price",
  "text": "Endorphin Elite 3 costs $289.95",
  "url": "https://…",
  "snippet": "<verbatim quote from the page>"
}
```

No verbatim snippet, no claim. In the HTML, each claim is wrapped in an element with `data-claim="elite3-price"`, so every sentence with a fact points back to its evidence. If a site returns 403 or a captcha, Claude tries another route: a cache, a mirror, another outlet. If nothing works, the claim moves to "What I could not find".

## Two checkers, and a script that says no

A model doesn't see the mistakes it just wrote, so the author never checks its own text. Two checker subagents run independently, and neither sees the other's result. The checker prompt is blunt: the stored snippet was written by the author and may be invented, so open every URL yourself and judge only what is on the page now. Each claim gets SUPPORTED, NOT_SUPPORTED or CONTRADICTED, with the URL and a verbatim quote. The prompt names the classic traps: per day vs per month, GB vs TB, with or without VAT, a link that leads to the neighbouring listing.

Then `passport.py` does the bookkeeping. It collects every `data-claim` id on the page and matches it against both verdict files. One missing verdict, one claim that isn't SUPPORTED in both, or one SUPPORTED without a quote, and it exits with code 1 and writes nothing. The agent removes the claim from the text and runs the check again until the script is happy.

Only then does the passport go under the title: written by, checked by, verified N of N, cost, created, updated, version. For the Saucony page it says 30 of 30 claims, about $10 in tokens. The cost is never $0: it shows how much work went in. The passport is honest about the weak spot too: both checkers come from the same model family as the author, so they can share its blind spots.

## Private by default

Research pages don't live in this public repo. `new_page.py` copies the page into a private repo under 24 random characters from Python's `secrets` module, and a push to `main` deploys it with GitHub Actions to an assets-only Cloudflare Worker on `r.dimaruns.nl`. Nobody can guess the address, and the link still works when I forward it.

Search engines are kept out on three levels: `noindex` meta tags in the page, an `X-Robots-Tag` header and a `robots.txt` that disallows everything. Commit messages never mention the topic, just `page: research-<N>`.

Every page is one self-contained HTML file: CSS inline, the blog's fonts embedded as base64. It looks like the rest of the site, and it works offline, as a saved file or a Telegram attachment.

## The Telegram post

The last step posts a summary to my private Telegram chat. Here is the post for the Saucony page:

![Telegram post for the Saucony research: the title links to the page, then a verdict, key points with numbers, options, what to do, a hidden spoiler, and a footer with the author, the checker, 30/30 verified claims, the cost and the version.](/assets/research-telegram.png)

`tg_post.py` validates the post before sending it. It refuses a post that is shorter than 1,200 or longer than 4,096 characters, doesn't start with a title linking to the page, has fewer than three bold sections, has no cost or version, or contains Markdown, because Telegram only speaks a small HTML subset. Then it sends the post, sends the page's HTML file as a reply, and writes both message ids to a ledger. Without the ids, a post can't be edited or deleted later. When a page is updated, it gets a new post with "— 2" in the title.

## The skill

The whole thing is plain Markdown and Python scripts that use only the standard library:

```text
skills/research/
├── SKILL.md            pipeline and rules
├── .env.example        repo, domain, bot, chat
├── references/
│   ├── checker-prompt.md
│   ├── page.md         layout rules
│   ├── setup.md        one-time setup
│   └── telegram.md     post format
├── scripts/
│   ├── dr_env.py       loads the .env
│   ├── new_page.py     random address, noindex
│   ├── passport.py     verdicts, passport, fonts
│   ├── tg_post.py      validates and sends the post
│   └── toc.py          numbered contents
├── templates/
│   └── page.html       starter page with all CSS
└── fonts/              the blog's fonts
```

It's all in the [dimaruns.nl repo](https://github.com/dtitenko/dimaruns.nl/tree/main/skills/research). Take it, change the domain and the chat, and make "research" mean something you can trust.
