#!/usr/bin/env python3
"""Print the key country facts from a handbook country pack (handbook/countries/<cc>.json).

  python scripts/country_info.py ie
  python scripts/country_info.py de --topic radio
  python scripts/country_info.py --list
  python scripts/country_info.py pl --json

Anything the research marked UNVERIFIED is printed with a warning so you never mistake it for a checked fact.
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(HERE, "..", "handbook", "countries")

TOPICS = {
    "emergency": ["emergency.numbers", "emergency.short", "ref.emergency_numbers", "ref.emergency_text", "police.name", "ref.health_line", "ref.crisis_lines", "ref.child_line", "poisons.name", "poisons.number", "poisons.hours"],
    "alerts": ["ref.public_alerts", "ref.weather", "weather.service", "radio.national", "ref.broadcaster", "v09.alerts_note"],
    "utilities": ["power.op", "power.number", "ref.power", "gas.op", "gas.number", "ref.gas", "water.op", "water.number", "ref.water", "ref.heating", "ref.generator_rules", "ref.fuel_storage_law"],
    "health": ["health.gp", "health.ooh_doctor", "health.ooh_service", "ref.pharmacy_rules", "ref.firstaid_orgs", "ref.aed_apps", "firstaid.course_orgs"],
    "radio": ["ref.radio_rules", "v09.mesh_region", "radio.national"],
    "outdoors": ["ref.outdoor_rules", "ref.fishing_law", "ref.trapping_law", "ref.knife_law", "ref.shellfish"],
    "civil": ["ref.civil_protection", "ref.community", "v16.official_local", "ref.booklet_title", "ref.booklet_url", "ref.nuclear_policy", "ref.hazards"],
}


def load(cc):
    p = os.path.join(DIR, cc.lower() + ".json")
    if not os.path.isfile(p):
        sys.exit(f"No country pack for '{cc}'. Available: {', '.join(codes())}")
    return json.load(open(p, encoding="utf-8"))


def codes():
    return sorted(f[:-5] for f in os.listdir(DIR) if f.endswith(".json"))


def clean(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", str(s))).strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("code", nargs="?")
    ap.add_argument("--topic", choices=sorted(TOPICS), help="only this group of facts")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list or not a.code:
        for c in codes():
            m = load(c)["meta"]
            print(f"{c}  {m['name']}  (checked {m.get('checked', '?')})")
        return
    d = load(a.code)
    S = d["strings"]
    keys = TOPICS[a.topic] if a.topic else [k for t in TOPICS.values() for k in t]
    seen, out = set(), {}
    for k in keys:
        if k in S and k not in seen:
            seen.add(k)
            out[k] = clean(S[k])
    if a.json:
        print(json.dumps({"meta": d["meta"], "facts": out}, ensure_ascii=False, indent=2))
        return
    m = d["meta"]
    print(f"{m['name']}  (pack checked {m.get('checked', '?')})\n{m.get('language_note', '')}\n")
    for k, v in out.items():
        flag = "  [CONTAINS UNVERIFIED CLAIMS: confirm locally]" if "UNVERIFIED" in v else ""
        print(f"- {k}{flag}\n    {v}")
    print("\nThis is general guidance, not official advice. In an emergency call your national emergency number.")


if __name__ == "__main__":
    main()
