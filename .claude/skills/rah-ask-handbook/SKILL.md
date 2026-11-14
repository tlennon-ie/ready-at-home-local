---
name: rah-ask-handbook
description: Answer a how-to or what-if question (first aid, power cut, burst pipe, cooking without mains, water, fishing and traps, etc.) strictly from the handbook text with volume and section references. Use for any practical emergency question.
---

# Ask the handbook

## Steps

1. **Is someone in danger right now?** If the question describes a person who is unconscious, not breathing, bleeding heavily, choking, having a stroke or heart attack signs, a fire, gas smell or similar: first line of the answer is "Call your emergency number now" (use `python scripts/country_info.py <cc> --topic emergency` to get the right number), then give the handbook's first steps.
2. Search: `python scripts/search.py "<question words>" --country <cc> --top 5`. Add `--vol N` to narrow it. Read the full section in `site/data/<cc>/vol/NN.json` (the `html` field) or the source in `handbook/volNN.py` if the snippet isn't enough.
3. Answer using the handbook's own steps and numbers. Quote sparingly, keep the order of steps, and cite: "Vol 7, section 2: Leaks & burst pipes".
4. If nothing matches, say the handbook doesn't cover it. Do not fill the gap from general knowledge for medical, legal, gas, electrical or fire questions. Say what *is* covered nearby and suggest a qualified person.
5. Close with the in-app link (`/app/#/read/<vol>/<section-id>`) and the PDF (`site/pdf/<cc>/RAH-NN-*.pdf`).

## Hard limits

- **First aid** is guidance, not training. Encourage a first-aid course (Vol 5, `firstaid.course_orgs` in the country pack).
- **Gas, mains electricity, generators, chimneys, carbon monoxide:** repeat the handbook's warnings and "get a registered professional" lines. Never help someone bypass a safety device.
- **Fishing, trapping, foraging, fire in the countryside:** begin with "know the law where you are first" and read the country pack's rules (`rah-country-guide`).
- **Local AI:** if the user asks you (or any AI) to diagnose, say AI can be confidently wrong and the handbook's guidance plus a professional take priority.
