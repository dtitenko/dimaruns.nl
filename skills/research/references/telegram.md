# Telegram post

Telegram understands only an HTML subset: `<b> <i> <u> <s> <a href> <code> <pre> <blockquote> <tg-spoiler>`.
Markdown (`**`, `#`, `- `, `[text](url)`) breaks the post, so there is none.

## Skeleton (1,200–4,096 characters)

```
🔎 <a href="https://r.dimaruns.nl/k3m9x2qa7fw2n0cdq8zt1mxe/"><b>Which MacBook to get for Claude Code</b></a>

One or two sentences: the verdict first, with a number.

📌 <b>Key points</b>
1️⃣ Point with a number.
2️⃣ Point with a number.
3️⃣ Point with a number.

⚖️ <b>Options</b>
• Option A: price, who it is for.
• Option B: price, who it is for.

✅ <b>What to do</b>
One concrete action.

<tg-spoiler>One surprising detail, exactly one spoiler.</tg-spoiler>

✍️ Claude Opus 5.5 · 🔍 checked by Claude Opus ×2 · ✅ 33/33
💵 ≈ $4.20 (Virtual) · 🔢 Version 1 of 12.11.26 19:00
<i>The page is hidden from search and opens only by link. HTML is attached below.</i>
```

## Rules

1. **The link is in the title**, no bare URL in the text. Preview is off (`disable_web_page_preview`).
2. At least **three sections** with an emoji and a bold heading. Lists use `1️⃣2️⃣3️⃣` or `•`.
3. Sentences up to ~12 words, the point first, a number instead of an adjective ("40 % cheaper", not
   "much cheaper").
4. One spoiler, an italic note at the bottom.
5. The check line and **the same cost** as on the page. "Version N of dd.mm.yy hh:mm".
6. The post goes as **text** and the page's HTML file as a **reply to it** (`reply_to`): Telegram allows
   only 1,024 characters in a file caption. The file lets it open offline and be forwarded.
7. Every `message_id` (post and file) goes to the `DR_LEDGER` ledger. Without the ids the post can't be
   edited or deleted.
8. A second version of the same page is a new post with "— 2" at the end of the title ("— 3" for the third).
