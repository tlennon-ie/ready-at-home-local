"""Export the handbook content to the website/app, per country.

usage: python export_web.py ../site [cc ...]      (default: every country in series.COUNTRIES)

For each country cc with a complete pack (handbook/countries/<cc>.json, see docs/countries/SCHEMA.md):
  site/data/<cc>/volumes.json     - series index
  site/data/<cc>/vol/NN.json      - one volume: {num,title,sub,color,sections:[{id,title}],html}
  site/data/<cc>/numbers.json     - the pack's emergency_rows (tags stripped, header dropped)
  site/pdf/<cc>/*.pdf             - copied from $RAH_OUT/<cc>/ (build them first: build_all.py --country cc ...)
Shared:
  site/data/countries.json        - [{code, name, nations?, ready}] for every country in series.COUNTRIES
  site/img/*.jpg                  - illustrations
Legacy Irish paths (kept until the app reads site/data/<cc>/): site/data/volumes.json, site/data/vol/NN.json,
site/data/numbers.json and site/pdf/*.pdf, written from the ie export. The landing-page volume cards in
site/index.html, data/precache.json and the sw.js VERSION are also built from the legacy (ie) files only.
A country with no pack, an incomplete pack or missing PDFs is reported and marked ready:false.
Vector figures are converted to inline SVG.
"""
import sys, os, json, re, html, shutil, importlib, subprocess, glob

HERE = os.path.dirname(os.path.abspath(__file__))
_args = sys.argv[1:]
ONE = None                          # internal: "--one cc" exports a single country in a fresh process
if "--one" in _args:
    i = _args.index("--one")
    ONE = _args[i + 1].lower()
    os.environ["RAH_COUNTRY"] = ONE  # series selects the pack at import
    del _args[i:i + 2]
OUT = _args[0] if _args else "../site"
WANT = [c.lower() for c in _args[1:]]
PDF_BASE = os.environ.get("RAH_OUT", os.path.join(HERE, "out"))

import series as S
from reportlab.graphics import renderSVG


_svgn = [0]


# wide figure on tablets/desktop, the narrow (phone) version below 560px. Loaded as a data: stylesheet rather than
# a <style> element so the reader's search highlighter (which rewrites text nodes) can't touch it.
FIG_CSS = ""  # phone/desktop diagram switching lives in site/assets/app.css


def svg(drawing, cls="fig-svg"):
    s = renderSVG.drawToString(drawing)
    _svgn[0] += 1
    uid = "f%d" % _svgn[0]
    # every ReportLab SVG uses id="clip"; inline on one page they collide and crop each other
    s = re.sub(r'id="([^"]+)"', lambda m: f'id="{uid}-{m.group(1)}"', s)
    s = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{uid}-{m.group(1)})', s)
    s = re.sub(r'(xlink:)?href="#([^"]+)"', lambda m: f'{m.group(1) or ""}href="#{uid}-{m.group(2)}"', s)
    s = s[s.index("<svg"):]
    s = re.sub(r'<svg width="[^"]+" height="[^"]+"', f'<svg class="{cls}"', s, count=1)
    s = s.replace('preserveAspectRatio="xMinYMin meet"', 'preserveAspectRatio="xMidYMid meet"')
    stack = "Verdana, 'DejaVu Sans', 'Segoe UI', sans-serif"
    s = s.replace("font-family: DejaVu-Bold", f"font-family: {stack}; font-weight: 700")
    s = s.replace("font-family: DejaVu", f"font-family: {stack}")
    return s


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")


def img(name, cls="pic", alt=""):
    if os.path.exists(os.path.join(S.IMG_DIR, name + ".jpg")):
        return f'<img class="{cls}" src="/img/{name}.jpg" alt="{html.escape(alt)}" loading="lazy">'
    return ""


def table(rows, header=True):
    out = ['<div class="tbl"><table>']
    for i, r in enumerate(rows):
        tag = "th" if header and i == 0 else "td"
        out.append("<tr>" + "".join(f"<{tag}>{c if isinstance(c, str) else ''}</{tag}>" for c in r) + "</tr>")
    out.append("</table></div>")
    return "".join(out)


def render(content, sections):
    o = []
    for item in content:
        k = item[0]
        if k == "h1":
            i = slug(item[1]); sections.append({"id": i, "title": re.sub(r"<[^>]+>", "", item[1])})
            o.append(f'<h2 id="{i}">{item[1]}</h2>')
        elif k == "h2":
            o.append(f"<h3>{item[1]}</h3>")
        elif k == "h3":
            o.append(f"<h4>{item[1]}</h4>")
        elif k == "p":
            o.append(f"<p>{item[1]}</p>")
        elif k == "small":
            o.append(f'<p class="small">{item[1]}</p>')
        elif k == "bullets":
            o.append("<ul>" + "".join(f"<li>{x}</li>" for x in item[1]) + "</ul>")
        elif k == "steps":
            o.append('<ol class="steps">' + "".join(f"<li>{x}</li>" for x in item[1]) + "</ol>")
        elif k == "table":
            o.append(table(item[1]))
        elif k == "callout":
            _, t, body, kind = item
            b = "<ul>" + "".join(f"<li>{x}</li>" for x in body) + "</ul>" if isinstance(body, list) else f"<p>{body}</p>"
            o.append(f'<aside class="callout {kind}">' + (f"<strong>{t}</strong>" if t else "") + b + "</aside>")
        elif k == "fig" and item[1].__dict__.get("pdf_only"):
            pass  # print-only figure (e.g. a blank grid to draw on)
        elif k == "fig":
            cap = item[2] if len(item) > 2 and item[2] else ""
            # diag2 attaches a one-column, larger-text version of most figures for phones (see diag2.NW)
            nar = item[1].__dict__.get("narrow")
            body = svg(item[1]) if nar is None else (FIG_CSS + svg(item[1], "fig-svg fig-w") + svg(nar, "fig-svg fig-n"))
            o.append(f'<figure class="vec">{body}' + (f"<figcaption>{cap}</figcaption>" if cap else "") +
                     "</figure>")
        elif k == "img":
            cap = item[2] or ""
            o.append(f'<figure class="one">{img(item[1], alt=cap)}' + (f"<figcaption>{cap}</figcaption>" if cap else "")
                     + "</figure>")
        elif k == "imgrow":
            o.append('<div class="imgrow">' + "".join(f"<figure>{img(n, alt=l)}<figcaption>{l}</figcaption></figure>"
                                                     for n, l in item[1]) + "</div>")
            if len(item) > 2 and item[2]:
                o.append(f'<p class="caption">{item[2]}</p>')
        elif k == "cards":
            numbered = item[3] if len(item) > 3 else True
            o.append('<div class="cards">')
            for i, (n, t, txt) in enumerate(item[1], 1):
                o.append('<div class="card">' + (img(n, alt=t) if n else "") +
                         f'<h5>{(str(i) + ". ") if numbered else ""}{t}</h5><p>{txt}</p></div>')
            o.append("</div>")
        elif k == "side":
            inner = render(item[2], [])
            o.append(f'<div class="side">{img(item[1])}<div>{inner}</div></div>')
        elif k == "checklist":
            o.append('<ul class="check">' + "".join(f"<li>{x}</li>" for x in item[1]) + "</ul>")
        elif k == "form":
            o.append(table([item[1]] + [[""] * len(item[1]) for _ in range(min(item[2], 3))]))
        elif k == "kv":
            o.append('<ul class="kv">' + "".join(f"<li>{x}</li>" for x in item[1]) + "</ul>"
                     '<p class="small"><a href="#/plan">Fill these in on the Plan page</a>: saved on this device only.</p>')
        elif k == "keep":
            o.append(render(item[1], sections))
        # page-break items are ignored on the web
    return "".join(o)


THUMBS = {0: "ht-warmroom", 1: "fd-dehydrator", 2: "pw-station", 3: "wt-barrels", 4: "ht-stove", 5: "fa-kit",
          6: "sy-thermo", 7: "hs-stopcock", 8: "fs-extinguisher", 9: "cm-radio", 10: "gb-gymbag", 11: "st-shelf",
          12: "of-firekit", 13: "kd-fort", 14: "ok-server", 15: "hz-radio", 16: "wt-rainbutt"}
def export_country(cc):
    """Render every volume with pack cc; write site/data/<cc>/ (and the legacy paths for ie). Returns a summary."""
    index, docs = [], {}
    for num, title, sub, col, icon in S.SERIES:
        if num == 1:
            import tempfile
            os.environ["RAH_OUT"] = tempfile.mkdtemp()          # vol01 builds its PDF on import; keep that out of the way
            m = importlib.import_module("vol01")
            import web_vol1
            h, secs = web_vol1.convert(m.story, svg)
            entry = dict(num=num, title=title, sub=sub, color=col)
            doc = dict(entry, sections=secs, html=h)
            pdf = "RAH-01-Just-Add-Water.pdf"
        else:
            m = importlib.import_module(f"vol{num:02d}")
            secs = []
            h = render(m.content, secs)
            pdf = m.VOL["file"]
            entry = dict(num=num, title=title, sub=sub, color=col, cover=m.VOL.get("cover_lines", []))
            doc = dict(entry, sections=secs, html=h)
        entry["pdf"] = pdf
        doc["pdf"] = pdf
        entry["thumb"] = doc["thumb"] = "/img/%s.jpg" % THUMBS[num]
        index.append(entry)
        docs[num] = doc
    S.check_missing(" (web export)")
    numbers = [[re.sub(r"<[^>]+>", "", c) for c in r] for r in S.CROWS("emergency_rows")[1:]]

    targets = [os.path.join(OUT, "data", cc)] + ([os.path.join(OUT, "data")] if cc == "ie" else [])
    for t in targets:
        os.makedirs(os.path.join(t, "vol"), exist_ok=True)
        for num, doc in docs.items():
            with open(os.path.join(t, "vol", f"{num:02d}.json"), "w", encoding="utf-8") as f:
                json.dump(doc, f, ensure_ascii=False)
        with open(os.path.join(t, "volumes.json"), "w", encoding="utf-8") as f:
            json.dump(index, f, ensure_ascii=False, indent=1)
        with open(os.path.join(t, "numbers.json"), "w", encoding="utf-8") as f:
            json.dump(numbers, f, ensure_ascii=False, indent=1)
    for num, doc in docs.items():
        print(f"  {cc} vol", num, len(doc["html"]) // 1024, "KB")

    # PDFs built by build_all.py --country cc (and merge.py) into $RAH_OUT/<cc>/
    src = os.path.join(PDF_BASE, cc)
    have = set(os.listdir(src)) if os.path.isdir(src) else set()
    missing = [e["pdf"] for e in index if e["pdf"] not in have]
    n = 0
    if not missing:
        dests = [os.path.join(OUT, "pdf", cc)] + ([os.path.join(OUT, "pdf")] if cc == "ie" else [])
        for d in dests:
            os.makedirs(d, exist_ok=True)
            for fn in sorted(have):
                if fn.endswith(".pdf"):
                    shutil.copy(os.path.join(src, fn), os.path.join(d, fn))
        n = sum(1 for fn in have if fn.endswith(".pdf"))
    meta = S.PACK["meta"]
    return dict(code=cc, name=meta.get("name") or S.COUNTRY_NAMES.get(cc, cc),
                nations=meta.get("nations") or [], pdfs=n, missing_pdfs=missing)


if ONE:
    res = export_country(ONE)
    print("RESULT " + json.dumps(res, ensure_ascii=False))
    sys.exit(0)

# ---- driver: one fresh process per country (volume modules read the pack when imported) ----
os.makedirs(os.path.join(OUT, "data"), exist_ok=True)
countries, report = [], []
for cc in S.COUNTRIES:
    name = S.COUNTRY_NAMES.get(cc, cc)
    nations = S.COUNTRY_NATIONS.get(cc, [])
    ready, why = False, ""
    if WANT and cc not in WANT:
        why = "not requested this run (left as not ready)"
    elif not os.path.exists(os.path.join(S.COUNTRY_DIR, f"{cc}.json")):
        why = "no pack"
    else:
        miss = S.missing_from(cc) if cc != "ie" else set()
        if miss:
            why = f"incomplete pack ({len(miss)} key(s) missing or TODO, e.g. {', '.join(sorted(miss)[:4])})"
        else:
            p = subprocess.run([sys.executable, os.path.abspath(__file__), OUT, "--one", cc], cwd=HERE,
                               capture_output=True, text=True)
            res = [ln[7:] for ln in p.stdout.splitlines() if ln.startswith("RESULT ")]
            if p.returncode or not res:
                why = "export failed: " + (p.stderr.strip() or p.stdout.strip())[-600:]
            else:
                r = json.loads(res[0])
                name, nations = r["name"], r["nations"] or nations
                if r["missing_pdfs"]:
                    why = (f"data exported, but PDFs missing in {os.path.join(PDF_BASE, cc)} "
                           f"({len(r['missing_pdfs'])}, e.g. {r['missing_pdfs'][0]}); run build_all.py --country {cc}")
                else:
                    ready = True
                    why = f"exported, {r['pdfs']} PDFs"
    e = dict(code=cc, name=name)
    if nations:
        e["nations"] = nations
    e["ready"] = ready
    countries.append(e)
    report.append(f"  {cc}: {'READY  ' if ready else 'skipped'} {why}")
with open(os.path.join(OUT, "data", "countries.json"), "w", encoding="utf-8") as f:
    json.dump(countries, f, ensure_ascii=False, indent=1)
print("countries:\n" + "\n".join(report))

os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
for fn in os.listdir(S.IMG_DIR):
    shutil.copy(os.path.join(S.IMG_DIR, fn), os.path.join(OUT, "img", fn))
print("images", len(os.listdir(S.IMG_DIR)))
legacy = os.path.join(OUT, "data", "volumes.json")
index = json.load(open(legacy, encoding="utf-8")) if os.path.exists(legacy) else []


# ---- volume cards on the landing page ----
ip = os.path.join(OUT, "index.html")
if os.path.exists(ip):
    cards = []
    for e in index:
        read = f'/app/#/pdf/{e["num"]}' if e.get("pdfOnly") else f'/app/#/read/{e["num"]}'
        cards.append(f'<article class="vol"><div class="bar" style="background:{e["color"]}"></div><img class="thumb" src="{e["thumb"]}" alt="" loading="lazy"><div class="in">'
                     f'<small>Volume {e["num"]}</small><h3>{html.escape(e["title"])}</h3><p>{html.escape(e["sub"])}</p>'
                     f'<div class="a"><a class="btn small" href="{read}">Read</a>'
                     f'<a class="btn small ghost" href="/pdf/{e["pdf"]}" download>PDF</a></div></div></article>')
    page = open(ip, encoding="utf-8").read()
    page = re.sub(r"<!--VOLS-->.*?<!--/VOLS-->", "<!--VOLS-->" + "".join(cards) + "<!--/VOLS-->", page, flags=re.S)
    open(ip, "w", encoding="utf-8").write(page)

# ---- service-worker precache list + version ----
import hashlib
files, h = [], hashlib.sha1()
for root, _, fns in os.walk(OUT):
    rel = os.path.relpath(root, OUT).replace(os.sep, "/")
    if rel.split("/")[0] in ("pdf",) or (rel != "." and rel.startswith(".")):
        continue
    if rel.startswith("data/") and rel.split("/")[1] in S.COUNTRIES:
        continue                    # per-country data: not precached until the app reads it
    for fn in sorted(fns):
        if fn in ("sw.js", "precache.json") or fn.startswith(".") or fn.endswith(".mp4"):
            continue                # guide videos are cached the first time they are played (see sw.js)
        if rel == "data" and fn == "countries.json":
            continue                # likewise, until the app has a country picker
        path = "/" + (fn if rel == "." else rel + "/" + fn)
        if path == "/index.html":
            path = "/"
        elif path == "/app/index.html":
            path = "/app/"
        files.append(path)
        with open(os.path.join(root, fn), "rb") as fh:
            h.update(fh.read())
files.sort()
with open(os.path.join(OUT, "data", "precache.json"), "w") as f:
    json.dump(files, f, indent=0)
swp = os.path.join(OUT, "sw.js")
if os.path.exists(swp):
    sw = open(swp, encoding="utf-8").read()
    sw = re.sub(r'const VERSION = "[^"]*";', f'const VERSION = "{h.hexdigest()[:10]}";', sw)
    open(swp, "w", encoding="utf-8").write(sw)
print("precache", len(files), "files, version", h.hexdigest()[:10])
