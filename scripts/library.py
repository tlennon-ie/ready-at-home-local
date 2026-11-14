#!/usr/bin/env python3
"""Plan and track your offline library (maps, medical, faith, books, local AI) from site/data/catalog.json.

  python scripts/library.py list                       # everything, with sizes and licences
  python scripts/library.py list --category faith
  python scripts/library.py plan --storage-gb 64       # a sensible starter set that fits your storage
  python scripts/library.py plan --storage-gb 500 --device computer
  python scripts/library.py plan --storage-gb 32 --categories medical maps ai --write
  python scripts/library.py show organic-maps          # links and install steps
  python scripts/library.py done organic-maps          # tick it off (kept in library/state.json, git-ignored)
  python scripts/library.py status

This script never downloads anything. It lists official sources; you download from them directly,
ideally on Wi-Fi, then copy big files to an SD card or USB drive. Test everything in airplane mode.
"""
import argparse, json, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CAT = os.path.join(ROOT, "site", "data", "catalog.json")
STATE = os.path.join(ROOT, "library", "state.json")
# Start with these: they cover the first things you would need with no signal.
PRIORITY = ["ready-at-home", "ifrc-first-aid", "organic-maps", "kiwix", "pocketpal", "wikipedia-top"]


def load():
    d = json.load(open(CAT, encoding="utf-8"))
    items = []
    for c in d["categories"]:
        for it in c["items"]:
            it = dict(it, category=c["id"], category_title=c.get("title", c["id"]))
            items.append(it)
    return d, items


def state():
    try:
        return json.load(open(STATE))
    except (OSError, ValueError):
        return {}


def mb(it, high=False):
    r = it.get("sizeMB") or [0, 0]
    return r[-1] if high else r[0]


def fmt(m):
    return f"{m / 1000:.1f} GB" if m >= 1000 else f"{m:.0f} MB"


def line(it, st):
    mark = "x" if st.get(it["id"]) else " "
    return f"[{mark}] {it['id']:<22} {it['name'][:44]:<44} {it.get('size', ''):<28} {it.get('licence', '')[:40]}"


def cmd_list(a, d, items):
    st = state()
    for it in items:
        if a.category and it["category"] != a.category:
            continue
        print(line(it, st))


def cmd_plan(a, d, items):
    budget = a.storage_gb * 1000 * 0.8          # keep 20% spare, as the catalogue advises
    chosen, used = [], 0
    pool = [i for i in items if (not a.categories or i["category"] in a.categories or i["id"] in PRIORITY)]
    if a.device == "phone":     # keep items that say they run on a phone or on any device
        pool = [i for i in pool if any(w in i.get("requirements", {}).get("devices", "Any").lower() for w in ("android", "iphone", "any", "phone"))]
    pool.sort(key=lambda i: (PRIORITY.index(i["id"]) if i["id"] in PRIORITY else 99, mb(i)))
    for it in pool:
        cost = mb(it)
        if cost and used + cost <= budget:
            chosen.append(it)
            used += cost
    out = [f"# Offline library plan ({a.storage_gb} GB free, 20% kept spare)\n",
           f"Planned: about **{fmt(used)}** (minimum sizes shown in the catalogue; real sizes change with each release).\n"]
    for it in chosen:
        out.append(f"- [ ] **{it['name']}** (`{it['id']}`, {it['category']}): {it.get('size', '')}. {it.get('what', '')[:140]}")
    out.append("\nNot included because they would not fit: " + (", ".join(i["id"] for i in pool if i not in chosen) or "nothing") + ".")
    out.append("\nRun `python scripts/library.py show <id>` for official links and install steps. Test in airplane mode.")
    text = "\n".join(out)
    print(text)
    if a.write:
        os.makedirs(os.path.join(ROOT, "library"), exist_ok=True)
        open(os.path.join(ROOT, "library", "PLAN.md"), "w", encoding="utf-8").write(text + "\n")
        print("\nSaved library/PLAN.md (git-ignored).")


def cmd_show(a, d, items):
    it = next((i for i in items if i["id"] == a.id), None)
    if not it:
        sys.exit(f"Unknown id '{a.id}'. Try: python scripts/library.py list")
    print(f"{it['name']}  ({it['category']})\n{it.get('what', '')}\n")
    for k in ("format", "licence", "size"):
        print(f"{k.capitalize():<9}{it.get(k, '')}")
    r = it.get("requirements", {})
    if r:
        print("Needs:   ", "; ".join(f"{k}: {v}" for k, v in r.items()))
    for l in it.get("links", []):
        print(f"  -> {l.get('label')}: {l.get('url')}")
    for i, s in enumerate(it.get("install", []), 1):
        print(f"  {i}. {s}")


def cmd_done(a, d, items):
    ids = {i["id"] for i in items}
    if a.id not in ids:
        sys.exit(f"Unknown id '{a.id}'.")
    st = state()
    st[a.id] = not a.undo
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(st, open(STATE, "w"), indent=2)
    print(("Unmarked " if a.undo else "Marked done: ") + a.id)


def cmd_status(a, d, items):
    st = state()
    got = [i for i in items if st.get(i["id"])]
    print(f"{len(got)} of {len(items)} items ticked, about {fmt(sum(mb(i) for i in got))} (minimum sizes).")
    for it in got:
        print("  ", it["name"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("list"); s.add_argument("--category")
    s = sp.add_parser("plan"); s.add_argument("--storage-gb", type=float, default=32); s.add_argument("--categories", nargs="*"); s.add_argument("--device", choices=["phone", "computer"], default="phone"); s.add_argument("--write", action="store_true")
    s = sp.add_parser("show"); s.add_argument("id")
    s = sp.add_parser("done"); s.add_argument("id"); s.add_argument("--undo", action="store_true")
    sp.add_parser("status")
    a = ap.parse_args()
    d, items = load()
    {"list": cmd_list, "plan": cmd_plan, "show": cmd_show, "done": cmd_done, "status": cmd_status}[a.cmd](a, d, items)


if __name__ == "__main__":
    main()
