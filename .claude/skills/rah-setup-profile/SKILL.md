---
name: rah-setup-profile
description: Interview the user about their household (country, people, pets, home, heating, medical or mobility needs, budget) and save a private profile.local.json. Use first, before building a plan or choosing a library.
---

# Set up my household profile

Goal: create `profile.local.json` so the other skills can personalise advice. The file is private and git-ignored. It never leaves the user's machine.

## Steps

1. Run `python scripts/plan.py --init` if `profile.local.json` doesn't exist. Read it if it does, and ask before changing anything.
2. Ask in small batches (3-4 questions at a time, plain words, no jargon):
   - **Country** and edition: list available ones with `python scripts/country_info.py --list`. UK users may want to say England, Scotland, Wales or Northern Ireland.
   - **Who lives there**: number of people, children under 5, anyone who is elderly or has mobility needs.
   - **Pets**: dogs (weight in kg each), cats, others.
   - **Home**: house, flat or farm; heating (oil, gas, electric, solid fuel, heat pump); own well or septic tank; roof area and local annual rainfall if they want a rainwater estimate.
   - **How ready**: target level 1-4 (explain: 72 hours, 1 week, 2 weeks+, 3 months+; most households aim for Level 2).
   - **Devices and storage** for the offline library: phone model type, free GB, a spare laptop or Raspberry Pi?
3. Medical needs are sensitive: only record what the person volunteers, and keep it to a short note such as "needs refrigerated medicine". Never ask for diagnoses, and never write anything about health into a shared place.
4. Write the answers into `profile.local.json` using the keys already in the file (`country`, `people`, `children_under_5`, `dogs_kg`, `cats`, `target_level`, `heating`, `has_well_or_septic`, `roof_area_m2`, `annual_rainfall_mm`, `medical_needs_note`, `notes`).
5. Confirm: read back the summary and tell the user the file is private. Offer the next step: the `rah-household-plan` skill.

## Don't

- Don't ask for names of other people, addresses, phone numbers or ID numbers. The handbook's wallet card and workbook are for that, on paper.
- Don't commit the profile. `scripts/check.py` fails if the ignore rules are missing.
