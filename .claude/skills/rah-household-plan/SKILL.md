---
name: rah-household-plan
description: Build a personalised readiness plan (water, fuel, kit checklists, rainwater estimate) from the user's profile, using only figures printed in the handbooks, and point to the right volumes and printable cards.
---

# Household plan

## Steps

1. Make sure a profile exists (`profile.local.json`). If not, run the `rah-setup-profile` skill first.
2. Run `python scripts/plan.py --write` (add `--level N`, `--people N`, `--dogs-kg ...` to try variations). It prints and saves `plans/household-plan.md` (private).
3. Read the result back to the user in plain language:
   - the water totals per level and for pets,
   - cooking fuel (butane cartridges),
   - the by-level checklist,
   - the rainwater estimate if roof area and rainfall were given.
4. Personalise only from the handbooks. For each item, find where it is explained: `python scripts/search.py "<topic>" --country <cc>` and cite volume and section. Examples: stoves and indoor safety (Vol 4), grab bags and pets (Vol 10), pantry and stockpile (Vol 11), communications (Vol 9), offline knowledge (Vol 14), the long haul (Vol 16).
5. Point to the printable PDFs in `site/pdf/<cc>/`: `RAH-Card-Household-Plan.pdf`, `RAH-Workbook.pdf`, and the volume PDFs.
6. Suggest a first weekend: the "10 jobs" in Vol 0, then Level 1 before anything else. Remind them Level 1 is meant to be doable in a weekend for about 100 euro (or local equivalent).

## Rules

- Do not invent quantities. If the user asks for something the handbook has no figure for (e.g. water for cats, calories for an athlete), say so and suggest asking a vet or doctor.
- Medicines: never advise stopping, doubling or substituting prescriptions. Say: agree a medicines buffer with your doctor or pharmacist (Vol 6, Vol 16).
- If a household includes babies, older people or anyone with medical equipment that needs power, tell them to ask their electricity supplier about any priority-register scheme (the pack key `v02.priority_register` has the local wording) and to plan a power source for that equipment first.
