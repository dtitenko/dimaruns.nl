#!/usr/bin/env python3
"""Matches the page's data-claim ids against the checkers' verdicts, puts the passport under <h1>, embeds the site fonts
at /*fonts*/ in the CSS, writes evidence.json.

  python3 passport.py index.html --verdicts checker/a.json checker/b.json --author "Claude Opus 5.5" \
      --checker "Claude Opus ×2 (independent subagents, same model family)" --cost '≈ $4.20 (Virtual)' [--version 2]
  python3 passport.py index.html --no-facts --author … --cost …   # page without facts (how-to, landing)

A claim passes only when every verdict file marks it SUPPORTED with a URL and a quote.
Exit code 1 and nothing written otherwise.
"""
import argparse, base64, datetime, html as H, json, os, re, sys

ROW = '<span class="pp-row"><span class="pp-k">{k}</span><b>{v}</b></span>'
BOX = '<p class="verified" data-kind="passport">{rows}</p>'
FONTS = [("Barlow Condensed", "barlow-condensed-700-normal", 700, "normal"),
         ("Barlow", "barlow-500-normal", 500, "normal"), ("Barlow", "barlow-600-normal", 600, "normal"),
         ("Source Serif 4", "source-serif-4-400-normal", 400, "normal"),
         ("Source Serif 4", "source-serif-4-400-italic", 400, "italic")]


def embed_fonts(page):
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fonts")
    css = "".join(
        f'@font-face{{font-family:"{fam}";src:url(data:font/woff2;base64,'
        f'{base64.b64encode(open(os.path.join(d, f + ".woff2"), "rb").read()).decode()}) format("woff2");'
        f"font-weight:{w};font-style:{st};font-display:swap}}" for fam, f, w, st in FONTS)
    return re.sub(r"/\*fonts\*/(?:.*?/\*/fonts\*/)?", lambda m: "/*fonts*/" + css + "/*/fonts*/", page,
                  count=1, flags=re.S)


def now():
    try:
        from zoneinfo import ZoneInfo
        tz = ZoneInfo(os.environ.get("DR_TZ", "Europe/Amsterdam"))
    except Exception:
        tz = None
    return datetime.datetime.now(tz).strftime("%d.%m.%y %H:%M")


def old_field(page, label):
    m = re.search(re.escape(label) + r"</span><b>([^<]*)</b>", page)
    return m.group(1) if m else None


def load(path):
    raw = json.load(open(path, encoding="utf-8"))
    return {v["id"]: v for v in (raw if isinstance(raw, list) else raw.get("verdicts", []))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--verdicts", nargs="+")
    ap.add_argument("--no-facts", action="store_true")
    ap.add_argument("--author", required=True)
    ap.add_argument("--checker")
    ap.add_argument("--cost", required=True)
    ap.add_argument("--version", type=int)
    ap.add_argument("--created")
    ap.add_argument("--updated")
    a = ap.parse_args()

    num = re.search(r"\d[\d.,]*", a.cost)
    if not num or float(num.group().replace(",", ".").rstrip(".") or 0) == 0:
        sys.exit("❌ cost is always a number and never $0: count author and checker tokens")
    if not re.search(r"\((Virtual|API)\)", a.cost):
        sys.exit("❌ cost needs a (Virtual) or (API) label")

    page = open(a.page, encoding="utf-8").read()
    claims = sorted({c for grp in re.findall(r'data-claim="([^"]+)"', page) for c in grp.split()})
    rows = [("Written by", a.author)]
    evidence = None

    if a.no_facts:
        if claims:
            sys.exit(f"❌ --no-facts, but the page has {len(claims)} data-claim ids: they need a check")
        if a.checker:
            rows.append(("Checked by", a.checker))
    else:
        if not a.verdicts or not a.checker:
            sys.exit("❌ --verdicts and --checker are required (or --no-facts for a page without facts)")
        heads = {os.path.basename(p): load(p) for p in a.verdicts}
        bad = []
        for head, verdicts in heads.items():
            bad += [f"  {i} [{head}]: no verdict" for i in claims if i not in verdicts]
            for i in claims:
                v = verdicts.get(i)
                if not v:
                    continue
                if v.get("verdict") != "SUPPORTED":
                    bad.append(f"  {i} [{head}]: {v.get('verdict')} — {v.get('note', '')}")
                elif not (v.get("quote") and v.get("url")):
                    bad.append(f"  {i} [{head}]: SUPPORTED without a verbatim quote or URL")
            bad += [f"  {i} [{head}]: claim without data-claim — {v.get('note', '')}"
                    for i, v in verdicts.items() if i.startswith("UNMARKED")]
        if bad:
            print("❌ not verified: remove from the text and check again:", *bad, sep="\n", file=sys.stderr)
            sys.exit(1)
        if not claims:
            sys.exit("❌ the page has no data-claim: mark the claims or use --no-facts")
        first = next(iter(heads.values()))
        rows += [("Checked by", a.checker),
                 ("Verified", f"{len(claims)} of {len(claims)} claims, each with a source")]
        evidence = {"author": a.author, "verified_by": a.checker, "checked_at": now(),
                    "claims": [{"id": i, "url": first[i]["url"], "quote": first[i]["quote"],
                                "verdict": "SUPPORTED"} for i in claims]}

    created = a.created or old_field(page, "Created") or now()
    prev_ver = old_field(page, "Version")
    version = a.version or (int(prev_ver) + 1 if prev_ver and prev_ver.isdigit() else 1)
    rows += [("Cost", a.cost), ("Created", created),
             ("Updated", a.updated or now()), ("Version", str(version))]
    box = BOX.format(rows="".join(ROW.format(k=k, v=H.escape(v)) for k, v in rows))

    page = re.sub(r'<p class="verified" data-kind="passport".*?</p>\s*', "", page, flags=re.S)
    page, n = re.subn(r"(</h1>)", lambda m: m.group(1) + "\n" + box, page, count=1)
    if not n:
        sys.exit("❌ the page has no <h1>")
    page = embed_fonts(page)
    open(a.page, "w", encoding="utf-8").write(page)
    if evidence:
        json.dump(evidence, open(os.path.join(os.path.dirname(os.path.abspath(a.page)), "evidence.json"), "w",
                                 encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"✅ passport: version {version}" + (f", verified {len(claims)} of {len(claims)}" if evidence else ""))


if __name__ == "__main__":
    main()
