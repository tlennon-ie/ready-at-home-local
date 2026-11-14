import json, sys, os, re
sys.path.insert(0, os.path.dirname(__file__))
from schema_desc import D, REF

REPO = "/home/claude/rah-repo"
p = json.load(open(f"{REPO}/handbook/countries/ie.json", encoding="utf-8"))
BRIEF = {"1": "Basics", "2": "Emergency numbers", "3": "Utilities", "4": "Warnings & alerts",
         "5": "National preparedness", "6": "Health", "7": "Laws", "8": "Broadcast", "9": "Nuclear & other hazards",
         "10": "Maps", "11": "Community", "12": "Nation/region differences", "E": "Editorial (not in the brief)"}


def cell(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def ex(v, n=150):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    s = cell(s)
    return "`" + (s if len(s) <= n else s[:n].rstrip() + " …") + "`" if s else "*(empty)*"


missing = [k for k in p["strings"] if not k.startswith("ref.") and k not in D]
extra = [k for k in D if k not in p["strings"]]
assert not missing and not extra, (missing, extra)
for k, v in p["strings"].items():
    if k in D:
        assert len(v) <= D[k][3], (k, len(v), D[k][3])

out = []
w = out.append
w(open(os.path.join(os.path.dirname(__file__), "schema_head.md"), encoding="utf-8").read().rstrip() + "\n")

groups = [("Emergency and national services", ["emergency.", "power.", "gas.", "water.", "poisons.", "crisis.",
                                               "police.", "weather.", "radio."]),
          ("Local, health and everyday words", ["local.", "trades.", "health.", "address.", "id.", "shop.",
                                                "currency.", "brand.", "back.", "home."]),
          ("Volume text", ["v0", "v1", "firstaid.", "maps."])]
done = set()
w("\n## 3. `strings`\n")
w("One line per key. **Brief** = section of RESEARCH-BRIEF.md the fact comes from (E = editorial). **Max** = "
  "characters (plain text, tags not counted) that still keep the Irish layout; the Irish length is shown for scale.\n")
for title, prefixes in groups:
    w(f"\n### {title}\n")
    w("| Key | Brief | Used in | Meaning / guidance | Max (IE) | Ireland |")
    w("|---|---|---|---|---|---|")
    for k, v in p["strings"].items():
        if k in done or k.startswith("ref.") or not any(k.startswith(x) for x in prefixes):
            continue
        done.add(k)
        b, where, meaning, mx = D[k]
        ln = len(re.sub(r"<[^>]+>", "", v))
        esc = lambda t: cell(t).replace("<", "&lt;").replace(">", "&gt;")
        w(f"| `{k}` | {b} | {esc(where)} | {esc(meaning) or '&nbsp;'} | {mx} ({ln}) | {ex(v)} |")
left = [k for k in p["strings"] if not k.startswith("ref.") and k not in done]
assert not left, left

w("\n### Reference facts (`ref.*`)\n")
w("Not printed yet: a terse fact sheet per country that the app's country page and reviewers use, and that the "
  "converter uses to check the printed strings agree. One line each, ≤ 250 characters, sources stay in the "
  "research notes. Write `UNVERIFIED: ...` where the research could not confirm a fact; leave `\"\"` only for "
  "`ref.booklet_pdf` when there is no PDF.\n")
w("| Key | Brief | Ireland |")
w("|---|---|---|")
for k, v in p["strings"].items():
    if k.startswith("ref."):
        w(f"| `{k}` | {REF[k]} | {ex(v, 220)} |")

w(open(os.path.join(os.path.dirname(__file__), "schema_tail.md"), encoding="utf-8").read().rstrip() + "\n")

# reverse index brief -> keys
w("\n## 8. Research brief → keys\n")
w("Where each section of a `docs/countries/<cc>.md` note ends up. Rows/blocks are listed with the sections they draw on.\n")
idx = {s: [] for s in BRIEF}
for k, (b, *_r) in D.items():
    for s in re.split(r",\s*", b):
        idx[s].append(f"`{k}`")
for k, s in REF.items():
    idx[s].append(f"`{k}`")
RB = {"emergency_rows": "2, 3, 4", "household_card": "2, 3", "risk_matrix": "9", "warning_levels": "4",
      "shutoff_heating_rows": "3", "info_sources": "3, 4, 8", "support_lines": "2", "official_sources": "4, 5, 8, 9",
      "v00.training": "6", "v02.fuel_storage": "7", "v03.water_notices": "3", "v04.heating_system": "3",
      "v09.radio_rules": "7", "v12.fire_law": "7", "v15.nuclear": "9",
      "back.after_numbers": "12", "v00.after_risks": "9, 12", "v10.after_adult": "7", "v12.after_foraging": "7"}
for k, ss in RB.items():
    sec = "rows" if k in p["rows"] else "blocks" if k in p["blocks"] else "extras"
    for s in re.split(r",\s*", ss):
        idx[s].append(f"{sec}.`{k}`")
w("| Brief section | Keys |")
w("|---|---|")
for s, ks in idx.items():
    w(f"| {s}. {BRIEF[s]} | {', '.join(ks) or '—'} |")
w("| 13. Sources / 14. Open questions | Not in the pack. Keep them in the research note; put `UNVERIFIED` in the matching `ref.*` line and soften the printed wording. |")
w("")
open(f"{REPO}/docs/countries/SCHEMA.md", "w", encoding="utf-8").write("\n".join(out))
print("ok", len(out))
