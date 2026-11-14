---
name: rah-country-guide
description: Give country-specific emergency facts (emergency and poison numbers, alert systems, utilities, radio and Baofeng rules, fishing and trapping law) from the handbook's country packs, flagging anything unverified.
---

# Country guide

Use for questions like "what number do I call in Germany?", "how will I get warnings in Poland?", "can I use a Baofeng here?", "are snares legal in Spain?".

## Steps

1. Work out the country from the user's question or `profile.local.json` (`country`). Use the 2-letter code: `ie gb fr de pl at ch nl es pt`. If their country isn't there, say so plainly and point to `docs/countries/RESEARCH-BRIEF.md` / the `rah-contribute-country` skill. Do not borrow another country's facts.
2. Run the matching command and read the output, don't paraphrase from memory:
   - Everything: `python scripts/country_info.py <cc>`
   - By topic: `python scripts/country_info.py <cc> --topic emergency|alerts|utilities|health|radio|outdoors|civil`
   - Review notes and sources: `docs/countries/<cc>.md` and `<cc>-review.md` (not present for Ireland).
3. Answer in plain words, give the source key (e.g. `ref.radio_rules`) and the pack's "checked" date.
4. **Anything marked `UNVERIFIED` must be passed on as unverified.** Say: "the handbook's research couldn't confirm this against an official source; check with <the named authority> before relying on it." This matters most for radio licensing, trapping, fishing, knives, generators and fuel storage.
5. End with: this is general guidance, not legal or official advice; in an emergency call the national emergency number.

## Safety rules

- Emergency numbers: give them first when the question is about an emergency happening now.
- Never encourage anything that could be an offence (illegal traps or snares, unlicensed transmission on regulated frequencies, fuel storage beyond legal limits). Say "know the law where you are first".
- For Baofeng-type radios, start with the country pack's `ref.radio_rules`. Many countries restrict transmitting on those bands without a licence or type-approved equipment. PMR446 radios are the licence-free route in most of Europe, but check the pack because some entries are unverified.
