#!/usr/bin/env python3
"""Puts a page into the site repo at an unguessable address /<24 a-z0-9>/ and adds noindex if missing.

  python3 new_page.py index.html [--site ~/dev/dima-research] [--domain r.dimaruns.nl]
  → prints URL=…  DIR=…  N=… ; put evidence.json, images and PDFs next to it in DIR.
An update of an existing page does NOT go here: write to the same folder, the address stays.
"""
import argparse, datetime, json, os, re, secrets, string, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr_env

NOINDEX = """<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex, nocache, notranslate">
<meta name="googlebot" content="noindex, nofollow, noarchive, nosnippet, noimageindex">
<meta name="bingbot" content="noindex, nofollow, noarchive, nosnippet">
<meta name="ai-bots" content="noai, noimageai, noml, noindex">
<meta name="referrer" content="no-referrer">"""

ALPHABET = string.ascii_lowercase + string.digits


def main():
    dr_env.load_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--site", default=dr_env.get("DR_SITE_REPO"))
    ap.add_argument("--domain", default=dr_env.get("DR_DOMAIN", "r.dimaruns.nl"))
    a = ap.parse_args()
    if not a.site:
        sys.exit("❌ --site or DR_SITE_REPO in .env is required")
    html = open(a.html, encoding="utf-8").read()
    if not re.search(r'<meta[^>]+name="robots"[^>]*noindex', html, re.I):
        html, n = re.subn(r'(<meta name="viewport"[^>]*>)', r"\1\n" + NOINDEX, html, count=1)
        if not n:
            sys.exit('❌ the page has no <meta name="viewport">: start from templates/page.html')
    site = os.path.expanduser(a.site)
    while True:
        folder = "".join(secrets.choice(ALPHABET) for _ in range(24))
        d = os.path.join(site, "site", folder)
        if not os.path.exists(d):
            break
    os.makedirs(d)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(html)
    title = (re.search(r"<title>(.*?)</title>", html, re.S) or [None, ""])[1].strip()
    url = f"https://{a.domain.strip('/')}/{folder}/"
    idx = os.path.join(site, "pages.json")
    pages = json.load(open(idx, encoding="utf-8")) if os.path.exists(idx) else []
    pages.append({"url": url, "folder": folder, "title": title,
                  "created": datetime.date.today().strftime("%d.%m.%y")})
    json.dump(pages, open(idx, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"URL={url}\nDIR={d}\nN={len(pages)}")


if __name__ == "__main__":
    main()
