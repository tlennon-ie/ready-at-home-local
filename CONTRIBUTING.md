# Contributing

Thank you. The most useful help is **fact-checking**, not new features.

1. **Report a mistake:** open an issue with the volume, section and what's wrong. Include an official source if you have one.
2. **Fix an `UNVERIFIED` item:** find it with `grep -rn UNVERIFIED handbook/countries/`, follow the steps in
   [`.claude/skills/rah-contribute-country/SKILL.md`](.claude/skills/rah-contribute-country/SKILL.md) (you can run it with Claude Code), and
   link the official page in your pull request.
3. **Add a country:** copy `handbook/countries/ie.json`, fill every key from official sources, write notes in
   `docs/countries/<cc>.md`, and open a PR. A new country stays "not ready" until an in-country reader has checked it.
4. **Before you push:** `python scripts/check.py` must pass.

## Ground rules

- General guidance only. No instructions that could replace professional medical, gas, electrical or legal advice.
- Laws (radio, traps, fishing, fuel storage): summarise in plain words, link the source, and say "check the current law".
- No personal data, keys or private URLs in the repo.
- By contributing text you agree it is licensed CC BY-NC 4.0; code is MIT.
