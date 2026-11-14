"""Build the handbooks for one country.

usage: python build_all.py [--country cc] 0 1 2 ... 16 [cards] [forms]
  --country cc   country pack handbook/countries/<cc>.json (default ie); output goes to $RAH_OUT/<cc>/
                 ($RAH_OUT defaults to ./out). The pack must be complete: missing keys are listed and the build stops.
  cards          the four one-page cards (cards.py)
  forms          the household workbook (forms.py), if present
"""
import sys, os, importlib, subprocess
import series as S

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("RAH_OUT", os.path.join(HERE, "out"))
args = sys.argv[1:]
cc = "ie"
if "--country" in args:
    i = args.index("--country")
    cc = args[i + 1].lower()
    del args[i:i + 2]
S.set_country(cc)
miss = S.missing_from(cc) if cc != "ie" else set()
if miss:
    raise S.PackError(f"Country pack '{cc}' is incomplete ({len(miss)} key(s) missing or TODO):\n  " +
                      "\n  ".join(sorted(miss)) + "\nSee docs/countries/SCHEMA.md.")
OUT = os.path.join(BASE, cc)
os.makedirs(OUT, exist_ok=True)
os.environ["RAH_OUT"] = OUT          # vol01.py reads it
os.environ["RAH_COUNTRY"] = cc

want_cards = "cards" in args
want_forms = "forms" in args
vols = [a for a in args if a not in ("cards", "forms")]
mods = {}
for v in vols:                       # import every volume first so all missing keys are reported together
    if int(v) != 1:
        mods[int(v)] = importlib.import_module(f"vol{int(v):02d}")
S.check_missing(" (volume content)")
for v in vols:
    if int(v) == 1:
        import runpy
        runpy.run_path(os.path.join(HERE, "vol01.py"))
        continue
    m = mods[int(v)]
    fn = S.build_volume(m.VOL, m.content, OUT)
    print("built", fn)
if want_cards:
    import cards
    cards.OUT = OUT
    cards.build_all()
if want_forms:
    fp = os.path.join(HERE, "forms.py")
    if os.path.exists(fp):
        # same convention as `python cards.py --country cc`: forms.py writes to $RAH_OUT/<cc>/
        subprocess.run([sys.executable, fp, "--country", cc], check=True, cwd=HERE,
                       env=dict(os.environ, RAH_OUT=BASE, RAH_COUNTRY=cc))
    else:
        print("forms.py not found; skipped")
S.check_missing(" (build)")
if S.MISSING:
    print("MISSING IMAGES:", " ".join(sorted(S.MISSING)))
