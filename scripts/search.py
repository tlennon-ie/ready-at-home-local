#!/usr/bin/env python3
"""Search the handbooks from the command line (works fully offline).

  python scripts/search.py "burst pipe"                 # Irish edition by default
  python scripts/search.py "carbon monoxide" --country de
  python scripts/search.py "water per person" --top 8 --vol 3

Prints volume, section, the sentence(s) that matched and the in-app link. It searches the same text the app shows.
"""
import argparse, glob, html, json, os, re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def text(h):
    h = re.sub(r"<svg.*?</svg>", " ", h, flags=re.S)
    h = re.sub(r"<(script|style).*?</\1>", " ", h, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


def sections(h):
    parts = re.split(r'(?=<h[12] id="[^"]+">)', h)
    for p in parts:
        m = re.match(r'<h[12] id="([^"]+)">(.*?)</h[12]>', p, flags=re.S)
        if m:
            yield m.group(1), text(m.group(2)), text(p[m.end():])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("--country", default="ie")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--vol", type=int)
    a = ap.parse_args()
    terms = [t for t in re.findall(r"\w+", a.query.lower()) if len(t) > 2]
    base = os.path.join(ROOT, "site", "data", a.country.lower(), "vol")
    if not os.path.isdir(base):
        base = os.path.join(ROOT, "site", "data", "vol")
    hits = []
    for f in sorted(glob.glob(os.path.join(base, "*.json"))):
        d = json.load(open(f, encoding="utf-8"))
        if a.vol is not None and d["num"] != a.vol:
            continue
        for sid, title, body in sections(d["html"]):
            low = (title + " " + body).lower()
            score = sum(low.count(t) for t in terms) + 5 * sum(t in title.lower() for t in terms)
            if score and all(t in low for t in terms[:2]):
                sents = [s for s in re.split(r"(?<=[.!?])\s+", body) if any(t in s.lower() for t in terms)][:2]
                hits.append((score, d["num"], d["title"], sid, title, " ".join(sents)[:420]))
    if not hits:
        print("No match. Try other words, or another volume with --vol.")
        return
    for score, num, vt, sid, title, snip in sorted(hits, reverse=True)[:a.top]:
        print(f"Vol {num} {vt} > {title}\n  {snip}\n  app: /app/#/read/{num}/{sid}\n")


if __name__ == "__main__":
    main()
