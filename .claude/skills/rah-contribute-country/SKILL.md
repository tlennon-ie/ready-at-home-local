---
name: rah-contribute-country
description: Help a contributor add or fact-check a country edition (new country pack, replace UNVERIFIED items with official sources, rebuild and validate). Use for translating or localising the handbooks.
---

# Contribute a country edition

Country packs are JSON files, one per country: `handbook/countries/<cc>.json`. The handbook text is shared; everything local (numbers, organisations, laws, brands, heating, prices) comes from the pack. `ie.json` is the reference: a pack is complete when it has every key in it.

## Steps

1. Read `docs/countries/SCHEMA.md` (every key explained) and `docs/countries/RESEARCH-BRIEF.md` (how the existing packs were researched).
2. **New country:** copy `ie.json` to `<cc>.json`, then fill each key from official sources only: the national civil-protection agency, health service, utilities regulator, meteorological office, transport/fuel authority. Record each source in `docs/countries/<cc>.md`.
3. **Fact-check an existing pack:** `grep -n UNVERIFIED handbook/countries/<cc>.json`. For each, find the official page, quote the source in `docs/countries/<cc>-review.md`, and then replace the text. Remove the word `UNVERIFIED` only when an official source supports it.
4. Rules for evidence:
   - Official government, agency or regulator pages beat news, blogs and forums.
   - Dates and numbers must be copied exactly. Include the URL and the date you checked.
   - Laws (radio, trapping, fishing, knives, fuel storage) are summarised in plain words and must say "check the current law".
   - Never copy long passages. Summarise and link.
5. Validate and rebuild:
   ```
   python scripts/check.py
   cd handbook && python build_all.py --country <cc> 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 cards forms
   python merge.py --country <cc> && python export_web.py ../site
   ```
   The build stops with a list of missing keys. Add the country to `site/data/countries.json` with `"ready": false` until a native-language or in-country reviewer has checked it, then set `true`.
6. Open a pull request with the sources listed. Say which items are still unverified.

## Don't

- Don't state a law or phone number from memory.
- Don't put personal data, keys or private URLs in a pack.
