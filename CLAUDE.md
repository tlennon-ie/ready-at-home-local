# Ready at Home (local edition): guidance for Claude

This repo is a free household emergency handbook (17 volumes, 10 country editions), an offline web app, and tools for
running it yourself. It is general guidance for ordinary households. It is **not** official advice and **not** medical
or legal advice.

## Rules that always apply

1. **Safety first.** For anything involving a life-threatening situation, say "call your emergency number now" before
   anything else. Never suggest delaying 112/999/911 to read the handbook.
2. **Quote the handbook, don't improvise.** Answer from `handbook/*.py` text, `site/data/<cc>/vol/NN.json` and
   `handbook/countries/<cc>.json`. Give the volume and section you used. If the handbook doesn't cover it, say so.
3. **Country facts come from the country pack.** Use `python scripts/country_info.py <cc>`. Any value containing
   `UNVERIFIED` has not been checked against an official source: say so and tell the person to confirm locally.
   Never state a law, licence rule, fishing or trapping rule, or phone number from memory.
4. **Privacy.** The user's household details live only in `profile.local.json`, `plans/` and `library/`. They are
   git-ignored. Never commit, print into issues, or upload them. Don't put personal data in examples.
5. **No invented numbers.** Quantities (water, fuel, food) must come from figures printed in the handbooks.
   `scripts/plan.py` lists them.
6. **Be honest about the app and AI.** The handbook is a *guide* to running local AI (PocketPal AI, Google AI Edge
   Gallery, Ollama, LM Studio). It is not an AI itself. Local AI can be confidently wrong; it must never replace
   first-aid steps or the emergency services.
7. **Traps, snares, fishing, foraging, radio licensing:** always repeat "know the law where you are first".

## Where things are

| What | Where |
|---|---|
| Handbook source (Python/ReportLab) | `handbook/vol00.py` … `vol16.py`, `series.py` |
| Country packs | `handbook/countries/<cc>.json` (schema: `docs/countries/SCHEMA.md`) |
| Built web data | `site/data/<cc>/vol/NN.json`, `site/data/catalog.json` (offline library) |
| Ready-made PDFs | `site/pdf/<cc>/` |
| Tools | `scripts/` (`serve.py`, `plan.py`, `library.py`, `country_info.py`, `check.py`, `gen_credits.py`) |
| Skills | `.claude/skills/` |

## Rebuilding

```
pip install -r handbook/requirements.txt
cd handbook && python build_all.py --country ie 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 cards forms
python merge.py --country ie && python export_web.py ../site
python ../scripts/check.py
```

`export_web.py` bumps the service-worker version; run it after every content change.
