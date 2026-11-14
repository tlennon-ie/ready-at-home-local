#!/usr/bin/env python3
"""Turn a household profile into a printable readiness plan, using only figures printed in the handbooks.

  python scripts/plan.py --init                  # writes profile.local.json (private, git-ignored) to edit
  python scripts/plan.py                         # reads profile.local.json, prints the plan
  python scripts/plan.py --people 4 --dogs-kg 20 --level 2 --country ie
  python scripts/plan.py --write                 # also saves plans/household-plan.md (git-ignored)

Figures used (all from the handbooks, nothing invented):
  Water   3 L per person per day, drinking and cooking (Vol 3); Level 1 = 9 L per person (Vol 0)
  Dogs    about 50 ml per kg of dog per day (Vol 3, Vol 10)
  Sphere  15 L per person per day for drinking, cooking and basic washing (Vol 16)
  Butane  1 cartridge per person per 3-4 days, plus spares (Vol 11)
  Rain    litres = roof area m2 x rainfall mm x 0.8 (Vol 16)
It is a planning aid, not official advice.
"""
import argparse, json, math, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PROFILE = os.path.join(ROOT, "profile.local.json")

LEVELS = {
    1: ("72 hours", 3, ["Torch + spare batteries per person", "Power bank charged", "3 days of no-cook food",
                         "Battery or wind-up radio", "First-aid kit", "Cash in small notes", "Household plan filled in"]),
    2: ("1 week", 7, ["Camping stove + fuel", "One warm room plan", "Power station or big power banks",
                       "7 days of meals", "Grab bags packed", "Agree a medicines buffer with your doctor or pharmacist"]),
    3: ("2 weeks +", 14, ["Water filter + rain collection", "Dehydrated meal stock", "30-day pantry rotation",
                           "Solar charging", "Off-grid comms (Vol 9)", "First-aid course done",
                           "Offline library and maps (Vol 14)", "Neighbour network"]),
    4: ("3 months + (optional)", 90, ["Rain tank + filter you can renew", "90 days of staples, rotated", "A season of fuel",
                                       "Solar + battery", "Medicine buffer, toilet plan", "Garden, neighbours (Vol 16)"]),
}
VOL = {1: "Vol 0", 2: "Vols 0, 1, 2, 4, 11", 3: "Vols 0, 9, 14, 16", 4: "Vol 16"}

EXAMPLE = {
    "name": "My household",
    "country": "ie",
    "people": 4,
    "children_under_5": 0,
    "dogs_kg": [],
    "cats": 0,
    "target_level": 2,
    "heating": "",
    "has_well_or_septic": False,
    "roof_area_m2": 0,
    "annual_rainfall_mm": 0,
    "medical_needs_note": "",
    "notes": ""
}


def n(x):
    return f"{x:,.0f}"


def build(p):
    people, lvl = max(1, int(p.get("people", 1))), int(p.get("target_level", 2))
    dogs = [float(x) for x in p.get("dogs_kg", [])]
    L = []
    L.append(f"# Readiness plan: {p.get('name', 'My household')}")
    L.append(f"\nCountry edition: **{p.get('country', 'ie').upper()}** · People: **{people}** · Target: **Level {lvl}** ({LEVELS[lvl][0]})\n")
    L.append("Figures come from the Ready at Home handbooks. General guidance, not official advice. In an emergency call your national emergency number.\n")
    L.append("## Water (drinking and cooking)\n")
    L.append("| Level | Days | Per person | For your household | Dogs |\n|---|---|---|---|---|")
    dog_l_day = sum(kg * 0.05 for kg in dogs)
    for k in range(1, lvl + 1):
        name, days, _ = LEVELS[k]
        per = 9 if k == 1 else 3 * days
        L.append(f"| {k} ({name}) | {days} | {n(per)} L | **{n(per * people)} L** | {n(dog_l_day * days)} L |")
    if lvl >= 3:
        d = LEVELS[lvl][1]
        L.append(f"\nFor basic washing as well, the Sphere humanitarian figure is 15 L per person per day: {n(15 * people * d)} L over {d} days. "
                 "Few households can store that, which is why Level 3-4 rely on a filter and rain collection (Vol 3, Vol 16).")
    if dogs:
        L.append(f"\nDogs: about 50 ml per kg per day, so {dog_l_day:.1f} L a day for {len(dogs)} dog(s).")
    if p.get("cats"):
        L.append(f"\nCats ({p['cats']}): the handbooks give no water figure; ask your vet and add it to the pet bag (Vol 10).")
    if int(p.get("children_under_5", 0)):
        L.append(f"\n{p['children_under_5']} child(ren) under 5: see Vol 10 for the baby/child grab-bag list and Vol 13 for keeping children calm.")
    L.append("\n## Cooking fuel\n")
    for k in range(1, lvl + 1):
        name, days, _ = LEVELS[k]
        if k >= 2:
            L.append(f"- Level {k}: butane at 1 cartridge per person per 3-4 days = **{math.ceil(people * days / 4)}-{math.ceil(people * days / 3)} cartridges** for {days} days, plus spares (Vol 11). "
                     "Never use camping stoves or barbecues indoors (Vol 4).")
    L.append("\n## What to have, by level\n")
    for k in range(1, lvl + 1):
        name, days, items = LEVELS[k]
        L.append(f"### Level {k}: {name}  ({VOL[k]})")
        base = ["Water as above"] if k == 1 else []
        for it in base + items:
            L.append(f"- [ ] {it}")
        L.append("")
    roof, rain = float(p.get("roof_area_m2", 0) or 0), float(p.get("annual_rainfall_mm", 0) or 0)
    if roof and rain:
        yr = roof * rain * 0.8
        L.append("## Rainwater (Vol 16)\n")
        L.append(f"{n(roof)} m2 roof x {n(rain)} mm x 0.8 = **{n(yr)} litres a year**, about {n(yr / 365)} litres a day on average. "
                 f"At 15 L per person that is {n(15 * people)} L/day needed. Always filter and treat rainwater before drinking (Vol 3).\n")
    if p.get("has_well_or_septic"):
        L.append("## Well or septic tank\n\nA private well or septic tank changes your plan: no power can mean no pump. See Vol 3 (water) and Vol 16 (well testing, septic).\n")
    if p.get("medical_needs_note"):
        L.append("## Medical needs (yours to keep private)\n\nPlan a medicines buffer with your doctor or pharmacist (Vol 6, Vol 16). Keep a printed list of medicines and doses in each grab bag.\n")
    L.append("## Next steps\n\n1. Print the household plan card and workbook from `site/pdf/<country>/`.\n2. Do the first-weekend 10 jobs (Vol 0).\n3. Download the offline library for your device: `python scripts/library.py plan`.\n4. Review every six months.\n")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--init", action="store_true", help="create profile.local.json from the example")
    ap.add_argument("--profile", default=PROFILE)
    ap.add_argument("--people", type=int)
    ap.add_argument("--level", type=int, choices=[1, 2, 3, 4])
    ap.add_argument("--country")
    ap.add_argument("--dogs-kg", type=float, nargs="*")
    ap.add_argument("--write", action="store_true", help="save to plans/household-plan.md")
    a = ap.parse_args()
    if a.init:
        if os.path.exists(PROFILE):
            sys.exit("profile.local.json already exists; not overwriting.")
        json.dump(EXAMPLE, open(PROFILE, "w"), indent=2)
        print("Wrote profile.local.json (private: it is in .gitignore). Edit it, then run this again.")
        return
    p = dict(EXAMPLE)
    if os.path.exists(a.profile):
        p.update(json.load(open(a.profile)))
    for key, val in (("people", a.people), ("target_level", a.level), ("country", a.country), ("dogs_kg", a.dogs_kg)):
        if val is not None:
            p[key] = val
    out = build(p)
    print(out)
    if a.write:
        os.makedirs(os.path.join(ROOT, "plans"), exist_ok=True)
        path = os.path.join(ROOT, "plans", "household-plan.md")
        open(path, "w", encoding="utf-8").write(out)
        print(f"\nSaved {os.path.relpath(path, ROOT)} (private, git-ignored).")


if __name__ == "__main__":
    main()
