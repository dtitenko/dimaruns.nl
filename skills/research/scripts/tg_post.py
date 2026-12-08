#!/usr/bin/env python3
"""Full research post to the private Telegram chat: validate → text → HTML file as a reply → ledger.

  python3 tg_post.py --post post.html --file index.html --url https://r.dimaruns.nl/<24>/ --title "Title"
  python3 tg_post.py --check --post post.html --url …      # validate only, send nothing
  python3 tg_post.py --selftest                            # token works, bot sees the chat
"""
import argparse, datetime, html as HTML, json, os, re, sys, uuid, urllib.error, urllib.request
from html.parser import HTMLParser
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr_env

ALLOWED = {"b", "strong", "i", "em", "u", "ins", "s", "strike", "del", "a", "code", "pre",
           "blockquote", "tg-spoiler", "span"}


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack, self.errors = [], []

    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED:
            self.errors.append(f"Telegram does not understand <{tag}>")
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"unclosed or extra </{tag}>")
        else:
            self.stack.pop()


def visible(text):
    return HTML.unescape(re.sub(r"<[^>]+>", "", text))


def validate(post, url):
    errs = []
    n = len(visible(post))
    if not 1200 <= n <= 4096:
        errs.append(f"length {n} characters, needs 1,200–4,096 (a full post, not 'here's a link')")
    first = post.strip().splitlines()[0] if post.strip() else ""
    if not url or (f'<a href="{url}"' not in first and f'<a href="{HTML.escape(url)}"' not in first) or "<b>" not in first:
        errs.append('the first line must be a title link: 🔎 <a href="URL"><b>Title</b></a>')
    body = re.sub(r'<a href="[^"]*">', "", post)
    if re.search(r"(?<![\"'=])https?://\S+", visible(body)):
        errs.append("bare URL in the text: links only as words")
    sections = [l for l in post.splitlines()[1:] if re.match(r"^\s*\S{1,3}\s*<b>[^<]+</b>\s*$", l)]
    if len(sections) < 3:
        errs.append(f"sections with an emoji and a bold heading: {len(sections)}, needs ≥ 3")
    if not re.search(r"\$\s*\d.*\((Virtual|API)\)", visible(post)):
        errs.append("no cost like '$4.20 (Virtual)'")
    if not re.search(r"Version\s+\d+", post):
        errs.append("no 'Version N'")
    if re.search(r"\*\*|__|^#{1,6}\s|^\s*-\s|\[[^\]]+\]\(https?://", post, re.M):
        errs.append("markdown (**, #, - , [text](url)): Telegram does not understand it")
    p = Tags()
    p.feed(post)
    errs += p.errors + [f"unclosed <{t}>" for t in p.stack]
    return errs


def api(method, data=None, files=None):
    token = dr_env.get("DR_TG_TOKEN", required=True)
    url = f"https://api.telegram.org/bot{token}/{method}"
    if files:
        boundary = uuid.uuid4().hex
        body = b""
        for k, v in (data or {}).items():
            body += f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, (name, content, mime) in files.items():
            body += (f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\n'
                     f"Content-Type: {mime}\r\n\r\n").encode() + content + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        req = urllib.request.Request(url, body, {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        req = urllib.request.Request(url, json.dumps(data or {}).encode(), {"Content-Type": "application/json"})
    try:
        res = json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        res = json.load(e)
    if not res.get("ok"):
        sys.exit(f"❌ Telegram {method}: {res.get('description')}")
    return res["result"]


def ledger(row):
    path = dr_env.get("DR_LEDGER", "~/.config/dima-research/posts-ledger.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return path


def selftest():
    me = api("getMe")
    c = api("getChat", {"chat_id": dr_env.get("DR_CHAT", required=True)})
    print(f"✅ bot @{me['username']} sees chat {c.get('title') or c.get('username') or c.get('first_name')}")


def main():
    dr_env.load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("--post")
    ap.add_argument("--file")
    ap.add_argument("--url")
    ap.add_argument("--title")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.post:
        sys.exit("❌ --post is required (a file with the full post in Telegram HTML)")
    post = open(a.post, encoding="utf-8").read().strip()

    errs = validate(post, a.url)
    if errs:
        print("❌ the post won't go:", *[f"  • {e}" for e in errs], sep="\n", file=sys.stderr)
        sys.exit(1)
    if a.check:
        return print("✅ post is ready")
    if not a.file or not os.path.exists(a.file):
        sys.exit("❌ --file is required: the page HTML goes as a reply to the post")
    if not a.title:
        sys.exit("❌ --title is required (for the ledger)")

    chat = dr_env.get("DR_CHAT", required=True)
    msg = api("sendMessage", {"chat_id": chat, "text": post, "parse_mode": "HTML",
                              "disable_web_page_preview": True})
    name = (re.sub(r"[^\w-]+", "-", a.title.lower(), flags=re.U).strip("-")[:60] or "research") + ".html"
    doc = api("sendDocument", {"chat_id": chat, "reply_to_message_id": msg["message_id"],
                               "caption": "📎 The page as a file: opens offline, can be forwarded"},
              files={"document": (name, open(a.file, "rb").read(), "text/html")})
    path = ledger({"ts": datetime.datetime.now().strftime("%d.%m.%y %H:%M"), "chat_id": chat,
                   "message_id": msg["message_id"], "file_message_id": doc["message_id"],
                   "title": a.title, "url": a.url})
    print(f"✅ post {msg['message_id']} + file {doc['message_id']} · ledger: {path}")


if __name__ == "__main__":
    main()
