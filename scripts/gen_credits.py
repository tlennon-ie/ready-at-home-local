#!/usr/bin/env python3
"""Rebuild the 'Offline library and tools' table in CREDITS.md from site/data/catalog.json.

  python scripts/gen_credits.py          # rewrites the block between the AUTO markers in CREDITS.md
  python scripts/gen_credits.py --check  # exit 1 if CREDITS.md is out of date (for CI)
"""
import json, os, sys, urllib.parse

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
START, END = "<!-- AUTO:library:start -->", "<!-- AUTO:library:end -->"


def build():
    d = json.load(open(os.path.join(ROOT, "site", "data", "catalog.json"), encoding="utf-8"))
    rows = []
    for c in d["categories"]:
        rows.append(f"\n### {c.get('title', c['id'])}\n\n| Project | Licence | Source |\n|---|---|---|")
        for it in c["items"]:
            if it["id"] == "ready-at-home":
                continue
            links = []
            for l in it.get("links", [])[:3]:
                u = l.get("url", "")
                host = urllib.parse.urlparse(u).netloc.replace("www.", "")
                links.append(f"[{l.get('label', host)}]({u})")
            lic = it.get("licence", "").replace("|", "/")
            rows.append(f"| {it['name'].replace('|', '/')} | {lic} | {' · '.join(links)} |")
    return "\n".join(rows) + "\n"


def main():
    path = os.path.join(ROOT, "CREDITS.md")
    s = open(path, encoding="utf-8").read()
    a, b = s.index(START) + len(START), s.index(END)
    new = s[:a] + "\n" + build() + s[b:]
    if "--check" in sys.argv:
        sys.exit(0 if new == s else 1)
    open(path, "w", encoding="utf-8").write(new)
    print("CREDITS.md updated")


if __name__ == "__main__":
    main()
