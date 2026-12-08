#!/usr/bin/env python3
"""Numbers h2/h3 (1, 2, 2.1…) and builds <nav class="toc"> after the .tldr block (or after p.meta).
  python3 toc.py page.html     — edits in place; safe to rerun.
h2 with class="no-toc" are skipped.
"""
import re, sys

path = sys.argv[1]
h = open(path, encoding="utf-8").read()
h = re.sub(r'<nav class="toc">.*?</nav>\n?', "", h, flags=re.S)
h = re.sub(r'(<h[23][^>]*>)<span class="num">[^<]*</span>', r"\1", h)
items, n2, n3, used = [], 0, 0, set()


def slug(text):
    s = re.sub(r"<[^>]+>", "", text).strip().lower()
    s = re.sub(r"[^\w]+", "-", s, flags=re.U).strip("-")[:40] or "s"
    base, i = s, 2
    while s in used:
        s, i = f"{base}-{i}", i + 1
    used.add(s)
    return s


def repl(m):
    global n2, n3
    tag, attrs, body = m.group(1), m.group(2), m.group(3)
    if "no-toc" in attrs or 'id="tldr"' in attrs:
        return m.group(0)
    idm = re.search(r'id="([^"]+)"', attrs)
    hid = idm.group(1) if idm else slug(body)
    if not idm:
        attrs += f' id="{hid}"'
    if tag == "h2":
        n2, n3 = n2 + 1, 0
        num = f"{n2}."
        items.append([num, hid, body, []])
    else:
        if not items:
            return m.group(0)
        n3 += 1
        num = f"{n2}.{n3}"
        items[-1][3].append((num, hid, body))
    return f'<{tag}{attrs}><span class="num">{num}</span>{body}</{tag}>'


h = re.sub(r"<(h2|h3)([^>]*)>(.*?)</\1>", repl, h, flags=re.S)
li = []
for num, hid, body, subs in items:
    sub = "".join(f'<li><a href="#{s[1]}"><span class="num">{s[0]}</span>{re.sub("<[^>]+>", "", s[2])}</a></li>' for s in subs)
    li.append(f'<li><a href="#{hid}"><span class="num">{num}</span>{re.sub("<[^>]+>", "", body)}</a>' + (f"<ol>{sub}</ol>" if sub else "") + "</li>")
nav = '<nav class="toc"><p class="toc-t">Contents</p><ol>' + "".join(li) + "</ol></nav>\n"
def tldr_end(s):
    start = s.find('<div class="tldr">')
    if start < 0:
        return None
    depth, i = 0, start
    for t in re.finditer(r"<(/?)div\b[^>]*>", s[start:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            end = start + t.end()
            return end + len(re.match(r"\s*", s[end:]).group())
    return None


end = tldr_end(h)
if end is None:
    m = re.search(r'<p class="meta">.*?</p>\s*', h, re.S)
    if not m:
        sys.exit("❌ nowhere to put the contents: needs .tldr or p.meta")
    end = m.end()
h = h[:end] + nav + h[end:]
open(path, "w", encoding="utf-8").write(h)
print(f"contents: {len(items)} sections, {sum(len(i[3]) for i in items)} subsections")
