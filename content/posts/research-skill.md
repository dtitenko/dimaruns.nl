---
title: I type "research", Claude does the rest
date: 2026-12-08
slug: claude-research-skill
summary: A Claude Code skill that turns one word into a fact-checked web page and a Telegram post. Every claim has a source, and two independent checkers verify each one before anything is published.
tags: [it, ai, running]
---

Ask an AI to research something and you usually get a wall of text in the chat. It sounds confident, half the numbers have no source, and a week later you can't find it. I wanted something different: one word from me, and a page I can open on my phone, forward to a friend and trust.

So I built a [research skill](https://github.com/dtitenko/dimaruns.nl/tree/main/skills/research) for Claude Code. I type "research", and Claude does the rest in the same turn, without asking me anything.

## An example: Saucony for a marathon

Say I want new race shoes for the next marathon. I type:

> research Saucony for marathon race

The result is [this page](https://r.dimaruns.nl/jfw8ydrlxsh50cks3b6jz96w/): "Saucony plated shoes for the marathon". It compares the three Endorphins you could race 42.2 km in, with US prices from December 2026.

It starts with "The gist in a minute", the verdict first:

> Race the marathon in the Elite 3 if you like a soft, bouncy shoe; take the Pro 5 if you want a steadier ride for $50 less. The Speed 6 is the training partner, not the race shoe.

Then the numbers: Elite 3 at $290 and 210 g, Pro 5 at $240 and 215 g, Speed 6 at $175 and 230 g with a nylon plate, all three with an 8 mm drop. There's even a tip I wouldn't have searched for: the previous Elite 2 is on clearance from $119.88, if your size is still there. The last point is an action: run 25–30 km with marathon-pace blocks in the Elite 3 before race day, and race the Pro 5 if it feels unstable late in the run.

Below that: a section per shoe with a product card, a "How to choose" section, one table with all the specs, 14 sources, and a section I like most: "What I could not find". No lab test measures energy return across all three shoes, and prices are US-only. An honest "I don't know" beats a confident guess.

## Facts only, with evidence

The core rule: no source, no claim. Every number, price, date or spec is a line in an evidence file with a URL and a verbatim quote from that page. "About" and "according to some sources" don't count. If a site blocks the request, Claude tries another route; if nothing works, the claim goes to "What I could not find".

## Two checkers, not one

A model doesn't see the mistakes it just wrote. So the author never checks its own text. Two independent Claude subagents verify every claim, and neither sees the other's result. Each one opens every URL itself and reads what is there now, instead of trusting the stored quote. A claim stays on the page only when both checkers say it's supported. Everything else is removed, and the check runs again until nothing is left to remove.

At the top of every page is a passport. For the Saucony page it says: written by Claude Opus 5.5, checked by Claude Opus ×2, verified 30 of 30 claims, cost ≈ $10.

The passport is honest about the weak spot too: both checkers are from the same model family as the author, so they can share its blind spots. It's a much better check than none, but it isn't a human editor.

## A link, not a file

A report in a folder on disk isn't a result. The result is a link and a message:

1. **The page** goes to a private GitHub repo, and CI deploys it to `r.dimaruns.nl` at 24 random characters. Nobody can guess the address, search engines are told to stay away on three levels, and the link still works when I forward it.
2. **Claude looks at the page first** in its own browser: images, the table of contents, a 375 px phone screen. Only then does it open the page in mine, exactly once.
3. **A Telegram post** lands in my private chat: the verdict, key points with numbers, what to do, the check line and the cost, with the page's HTML attached as a reply.

So I read the summary on my phone and open the full page only if I want to dig in.

## Try it

The skill is plain Markdown plus a few Python scripts using only the standard library. It's in the [dimaruns.nl repo](https://github.com/dtitenko/dimaruns.nl/tree/main/skills/research), with setup steps for the site, the subdomain and the Telegram bot. Take it, change the domain, and make "research" mean something you can trust.
