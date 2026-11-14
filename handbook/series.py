"""Shared framework for the READY AT HOME handbook series."""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate, CondPageBreak, Image, Flowable)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing

def _font_dir():
    cands = [os.environ.get("RAH_FONTS", ""), "/usr/share/fonts/truetype/dejavu/"]
    try:
        import matplotlib
        cands.append(os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf"))
    except Exception:
        pass
    for c in cands:
        if c and os.path.exists(os.path.join(c, "DejaVuSans.ttf")):
            return c + os.sep
    raise SystemExit("DejaVu fonts not found")


FD = _font_dir()
for n, f in [("DejaVu", "DejaVuSans.ttf"), ("DejaVu-Bold", "DejaVuSans-Bold.ttf"),
             ("DejaVu-Oblique", "DejaVuSans-Oblique.ttf"), ("DejaVu-BoldOblique", "DejaVuSans-BoldOblique.ttf")]:
    pdfmetrics.registerFont(TTFont(n, FD + f))
addMapping("DejaVu", 0, 0, "DejaVu"); addMapping("DejaVu", 1, 0, "DejaVu-Bold")
addMapping("DejaVu", 0, 1, "DejaVu-Oblique"); addMapping("DejaVu", 1, 1, "DejaVu-BoldOblique")

import diag2 as G

SERIES_NAME = "READY AT HOME"
SERIES = [
    (0, "Start Here", "Household plan & emergency numbers", "#3A3F44", "house"),
    (1, "Just Add Water", "Home-dehydrated emergency meals", "#2F5D46", "food"),
    (2, "Power Cuts & Storms", "Getting through long outages", "#1F4E79", "bulb"),
    (3, "Water & Sanitation", "Storing, treating, toilets", "#1C7C8C", "drop"),
    (4, "Cooking & Warmth", "Without mains power", "#A8462F", "pot"),
    (5, "First Aid", "Step-by-step emergency care", "#B3261E", "heart"),
    (6, "Symptoms & Home Care", "Red flags, minor illness, medicines", "#7B3A6B", "thermo"),
    (7, "Home Systems & Repairs", "Shut-offs, leaks, storm damage, floods", "#4D5A63", "wrench"),
    (8, "Fire Safety & Security", "Alarms, escape plans, extinguishers", "#C0561C", "fire_ext"),
    (9, "Communications", "Family plan, radios, signals", "#3D5A80", "radio"),
    (10, "Grab Bags & Kits", "72-hour, car, child & pet kits", "#6E7A1E", "bag"),
    (11, "Pantry & Stockpile", "A 30-day food store you rotate", "#8A6A2F", "tin"),
    (12, "Outdoor Skills", "Fire, shelter, knots, navigation", "#3F6B47", "compass"),
    (13, "Kids, Morale & Wellbeing", "Keeping people okay", "#A3456F", "smile"),
    (14, "Offline Knowledge & Media", "Libraries, maps & media without internet", "#365C72", "doc"),
    (15, "Other Emergencies", "Radiation, chemicals, heat, illness, cut off", "#5E4B7A", "shield"),
    (16, "The Long Haul", "3 months and beyond (optional Level 4)", "#5C2E3E", "star"),
]

IMG_DIR = os.environ.get("RAH_IMG", os.path.join(os.path.dirname(os.path.abspath(__file__)), "img"))
MISSING = set()


def img(name, w, maxh=None):
    """A figure image scaled to width w (points), capped at maxh. Placeholder if missing."""
    fn = os.path.join(IMG_DIR, name + ".jpg")
    if not os.path.exists(fn):
        MISSING.add(name)
        h = min(w, maxh or w) * 0.7
        t = Table([[Paragraph(f"[{name}]", ParagraphStyle("ph", fontName="DejaVu", fontSize=7,
                                                             textColor=GREY, alignment=TA_CENTER))]],
                  colWidths=[w], rowHeights=[h])
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF1EF")),
                               ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
        return t
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(fn).getSize()
    h = w * ih / iw
    if maxh and h > maxh:
        h = maxh; w = h * iw / ih
    im = Image(fn, width=w, height=h)
    im.hAlign = "CENTER"
    return im

EDITION = "Edition 2 · Nov 2026"
LICENCE = "Licensed CC BY-NC 4.0: free to copy and share, not to sell."
LICENCE_URL = "https://creativecommons.org/licenses/by-nc/4.0/"


# ------------------------------------------------------------------ country packs
# Everything country-specific (numbers, organisations, laws, prices, local examples) lives in
# handbook/countries/<cc>.json and is read through C() / CROWS() / CBLOCK() / CEXTRA() / money().
# docs/countries/SCHEMA.md documents every key. ie.json is the reference pack: its key set defines "complete".
import json
import re as _re

COUNTRY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "countries")
COUNTRIES = ["ie", "gb", "fr", "de", "pl", "at", "ch", "nl", "es", "pt"]   # display order; ie is the default
# fallback names (used for site/data/countries.json when a pack doesn't exist yet; a pack's meta wins)
COUNTRY_NAMES = {"ie": "Ireland", "gb": "Great Britain", "fr": "France", "de": "Germany", "pl": "Poland",
                 "at": "Austria", "ch": "Switzerland", "nl": "Netherlands", "es": "Spain", "pt": "Portugal"}
COUNTRY_NATIONS = {"gb": ["England", "Scotland", "Wales"]}
COUNTRY = None          # current country code
PACK = None             # current pack (dict)
MISSING_KEYS = set()    # keys asked for but absent from the current pack ("strings:x", "rows:y", "blocks:z")


class PackError(SystemExit):
    pass


def load_pack(cc):
    fn = os.path.join(COUNTRY_DIR, f"{cc}.json")
    if not os.path.exists(fn):
        raise PackError(f"No country pack for '{cc}' ({fn})")
    with open(fn, encoding="utf-8") as f:
        p = json.load(f)
    for sec in ("meta", "strings", "rows", "blocks", "extras"):
        p.setdefault(sec, {})
    return p


def pack_keys(p):
    """Every addressable key of a pack, as 'section:key' (meta is checked separately)."""
    return {f"{sec}:{k}" for sec in ("strings", "rows", "blocks") for k in p.get(sec, {})}


def missing_from(cc):
    """Keys the reference pack (ie) has that pack cc lacks (or leaves as TODO). Empty set = complete."""
    ref, p = load_pack("ie"), load_pack(cc)
    miss = pack_keys(ref) - pack_keys(p)
    for sec in ("strings", "rows", "blocks"):
        for k, v in p[sec].items():
            if v is None or (isinstance(v, str) and v.strip().upper().startswith("TODO")):
                miss.add(f"{sec}:{k}")
    for k in ("code", "name", "name_the", "adjective", "checked"):
        if not p["meta"].get(k):
            miss.add(f"meta:{k}")
    cur = p["meta"].get("currency") or {}
    for k in ("code", "single", "range", "thousands", "per_eur"):
        if cur.get(k) in (None, ""):
            miss.add(f"meta:currency.{k}")
    return miss


def set_country(cc="ie"):
    """Select the country pack used by every accessor. Call before importing the volume modules (or reload them)."""
    global COUNTRY, PACK, FOOTER, COVER_FOOTER2
    cc = (cc or "ie").lower()
    PACK = load_pack(cc)
    COUNTRY = cc
    MISSING_KEYS.clear()
    FOOTER = f"{EDITION} · Free at readyathome.info · Emergency: {C('emergency.numbers')} · {LICENCE}"
    COVER_FOOTER2 = f"Written for households in {PACK['meta'].get('name_the', cc)}"
    return PACK


_REF = _re.compile(r"\{([a-z0-9_]+(?:\.[a-z0-9_]+)+)\}")


def _interp(v, depth=0):
    """Strings may reference other string keys as {section.key}; resolved recursively."""
    if isinstance(v, str):
        if depth > 6:
            return v
        return _REF.sub(lambda m: _interp(C(m.group(1)), depth + 1), v)
    if isinstance(v, list):
        return [_interp(x, depth) for x in v]
    if isinstance(v, dict):
        return {k: _interp(x, depth) for k, x in v.items()}
    return v


def CNUM(op_key, num_key="power.number"):
    """Operator name plus its number. A dialled number follows after a space ('ESB Networks 1800 372 999');
    a descriptive phrase ('its fault line', 'the number on your bill') follows after a colon."""
    op, num = C(op_key), C(num_key)
    if not num:
        return op
    return f"{op} {num}" if (num[0].isdigit() or num[0] == "+") else f"{op}: {num}"


def C(key, default=None):
    """A country string, e.g. C('power.op'). Missing keys are recorded (see check_missing) and show as [[key]]."""
    if PACK is None:
        set_country(os.environ.get("RAH_COUNTRY", "ie"))
    if key in PACK["strings"] and PACK["strings"][key] is not None:
        return _interp(PACK["strings"][key])
    if key.startswith("country.") and PACK["meta"].get(key[8:]):   # country.name, country.name_the, ...
        return PACK["meta"][key[8:]]
    if default is not None:
        return default
    MISSING_KEYS.add("strings:" + key)
    return f"[[{key}]]"


def cap(s):
    """First letter upper-case (for a pack string used at the start of a label)."""
    return s[:1].upper() + s[1:] if s else s


def CROWS(key):
    """A country table (list of rows, each a list of cell strings). Interpolated like C()."""
    if PACK is None:
        set_country(os.environ.get("RAH_COUNTRY", "ie"))
    if key in PACK["rows"]:
        return _interp(PACK["rows"][key])
    MISSING_KEYS.add("rows:" + key)
    return [[f"[[{key}]]"]]


def _as_items(block):
    """JSON content items (lists) -> the tuples render() expects; nested item lists (side/keep) converted too."""
    out = []
    for it in block:
        it = list(it)
        if it[0] == "side":
            it[2] = _as_items(it[2])
        elif it[0] == "keep":
            it[1] = _as_items(it[1])
        out.append(tuple(it))
    return out


def CBLOCK(bid, default=None):
    """A whole country-specific section: a list of content items (h2/h3/p/small/bullets/steps/table/callout/
    checklist/side/img/imgrow/keep...). `default` (generic, non-Irish content) is used only when given and the
    pack has no such block; otherwise a missing block is recorded."""
    if PACK is None:
        set_country(os.environ.get("RAH_COUNTRY", "ie"))
    if bid in PACK["blocks"]:
        return _as_items(_interp(PACK["blocks"][bid]))
    if default is not None:
        return list(default)
    MISSING_KEYS.add("blocks:" + bid)
    return [("p", f"[[{bid}]]")]


def CEXTRA(slot):
    """Optional extra content items a pack may insert at a fixed slot (e.g. a UK nations note). [] if none."""
    if PACK is None:
        set_country(os.environ.get("RAH_COUNTRY", "ie"))
    return _as_items(_interp(PACK["extras"].get(slot, [])))


def _nice(x):
    """Round a converted price to a sensible shop figure."""
    if x < 10:
        return max(1, round(x))
    for lim, step in ((100, 5), (1000, 10), (5000, 50), (10 ** 9, 100)):
        if x < lim:
            return int(round(x / step) * step)


def money(lo, hi=None):
    """A price given in euro for Ireland, converted with the pack's currency.per_eur and formatted:
    money(5, 15) -> '€5-15' (ie), '£5-15'-ish (gb), '20-65 zł' (pl)."""
    cur = PACK["meta"].get("currency") if PACK else None
    if PACK is None or cur is None:
        set_country(os.environ.get("RAH_COUNTRY", "ie")) if PACK is None else None
        cur = PACK["meta"].get("currency")
        if cur is None:
            MISSING_KEYS.add("meta:currency")
            return f"[[money {lo}-{hi}]]"
    rate = cur.get("per_eur", 1)
    sep = cur.get("thousands", ",")

    def f(v):
        v = v if rate == 1 else _nice(v * rate)
        s = f"{v:,}" if isinstance(v, int) else f"{v:,}"
        return s.replace(",", sep)
    if hi is None:
        return cur["single"].replace("{n}", f(lo))
    return cur["range"].replace("{lo}", f(lo)).replace("{hi}", f(hi))


def check_missing(where=""):
    """Raise with every key the build asked for but the pack lacks."""
    if MISSING_KEYS:
        raise PackError(f"Country pack '{COUNTRY}' is missing {len(MISSING_KEYS)} key(s){where}:\n  " +
                        "\n  ".join(sorted(MISSING_KEYS)) + "\nSee docs/countries/SCHEMA.md.")


FOOTER = ""             # set by set_country(): edition, site, the pack's emergency numbers, licence
COVER_FOOTER2 = ""      # set by set_country(): "Written for households in <meta.name_the>"
LICENCE_LONG = ("<b>Licence.</b> Ready at Home is licensed under Creative Commons Attribution-NonCommercial 4.0 "
                "International (CC BY-NC 4.0). You are free to print, copy, share and adapt it for your household, "
                "community group, school or club, as long as you credit Ready at Home (readyathome.info) and do not "
                "sell it or use it for commercial purposes. Full licence: "
                f"<link href='{LICENCE_URL}' color='#1F4E79'>creativecommons.org/licenses/by-nc/4.0</link>.")


class FillLine(Flowable):
    """A blank write-in line that fills the available width (matches the 'kv' form fields)."""

    def __init__(self, height=14):
        super().__init__()
        self.h = height

    def wrap(self, aw, ah):
        self.w = aw
        return aw, self.h

    def draw(self):
        self.canv.setStrokeColor(colors.HexColor("#9AA5A0")); self.canv.setLineWidth(0.6)
        self.canv.line(0, 0, self.w, 0)


PW, PH = A4
M = 18 * mm
CW = PW - 2 * M
INK = colors.HexColor("#22302A"); GREY = colors.HexColor("#8A8F8C")
AMBER = colors.HexColor("#D9A441"); RED = colors.HexColor("#B3261E"); GREEN = colors.HexColor("#3E7D4F")


def make_styles(accent):
    ss = {}
    ss["body"] = ParagraphStyle("body", fontName="DejaVu", fontSize=9.4, leading=13.2, textColor=INK, spaceAfter=5)
    ss["small"] = ParagraphStyle("small", parent=ss["body"], fontSize=8, leading=10.5, spaceAfter=3,
                                 textColor=colors.HexColor("#4A524E"))
    ss["h1"] = ParagraphStyle("h1", fontName="DejaVu-Bold", fontSize=19, leading=23, textColor=accent, spaceAfter=8,
                              spaceBefore=2, keepWithNext=1)
    ss["h2"] = ParagraphStyle("h2", fontName="DejaVu-Bold", fontSize=12.5, leading=16, textColor=accent,
                              spaceBefore=10, spaceAfter=5, keepWithNext=1)
    ss["h3"] = ParagraphStyle("h3", fontName="DejaVu-Bold", fontSize=10.2, leading=13, textColor=INK, spaceBefore=6,
                              spaceAfter=3, keepWithNext=1)
    ss["bullet"] = ParagraphStyle("bullet", parent=ss["body"], leftIndent=12, bulletIndent=2, spaceAfter=2.5)
    ss["cell"] = ParagraphStyle("cell", fontName="DejaVu", fontSize=8.2, leading=10.4, textColor=INK)
    ss["cellw"] = ParagraphStyle("cellw", parent=ss["cell"], fontName="DejaVu-Bold", textColor=colors.white)
    ss["caption"] = ParagraphStyle("caption", parent=ss["small"], textColor=GREY, alignment=TA_CENTER, spaceAfter=8)
    ss["cardt"] = ParagraphStyle("cardt", parent=ss["cell"], fontSize=9, leading=11.5, spaceAfter=2)
    ss["cap2"] = ParagraphStyle("cap2", parent=ss["cell"], fontSize=7.8, leading=9.6, alignment=TA_CENTER,
                                textColor=colors.HexColor("#4A524E"))
    ss["toc1"] = ParagraphStyle("toc1", fontName="DejaVu-Bold", fontSize=10, leading=15, textColor=accent)
    ss["toc2"] = ParagraphStyle("toc2", fontName="DejaVu", fontSize=8.8, leading=12, leftIndent=14, textColor=INK)
    return ss


class H(Paragraph):
    def __init__(self, text, style, level):
        super().__init__(text, style)
        self.toc_level = level


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, H):
            self.notify("TOCEntry", (f.toc_level, f.text, self.page))


KINDS = {"info": ("#EEF4F9", "#5B8DB8"), "warn": ("#FFF6E0", "#D9A441"), "danger": ("#FBEAE8", "#B3261E"),
         "tip": ("#EEF5EF", "#3E7D4F")}


def render(content, ss, accent, width=None):
    W = width or CW
    out = []

    def grab():
        """pop trailing heading(s), and a single intro paragraph that follows a heading"""
        got = []
        if len(out) >= 2 and isinstance(out[-1], Paragraph) and out[-1].style.name in ("body", "small") \
                and isinstance(out[-2], Paragraph) and getattr(out[-2].style, "keepWithNext", 0):
            got.insert(0, out.pop())
        while out and isinstance(out[-1], Paragraph) and getattr(out[-1].style, "keepWithNext", 0):
            got.insert(0, out.pop())
        return got

    def keep(flows, rows=0):
        if rows <= 14:
            out.append(KeepTogether(grab() + flows))
        else:
            out.extend(flows)

    def P(t, s="body"):
        return Paragraph(t, ss[s])

    def table(rows, widths, header=True, head_bg=None, pad=3, fs=None):
        data = []
        for ri, r in enumerate(rows):
            data.append([Paragraph(c, ss["cellw"] if header and ri == 0 else ss["cell"]) if isinstance(c, str) else c
                         for c in r])
        ws = [w * W for w in widths]
        t = Table(data, colWidths=ws, repeatRows=1 if header else 0)
        st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3CD")), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), pad),
              ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
        if header:
            st.append(("BACKGROUND", (0, 0), (-1, 0), head_bg or accent))
            for i in range(2, len(data), 2):
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F7F6")))
        t.setStyle(TableStyle(st))
        return t

    for item in content:
        k = item[0]
        if k == "h1":
            out.append(H(item[1], ss["h1"], 0))
        elif k == "h2":
            out.append(H(item[1], ss["h2"], 1))
        elif k == "h3":
            out.append(P(item[1], "h3"))
        elif k == "p":
            out.append(P(item[1]))
        elif k == "small":
            out.append(P(item[1], "small"))
        elif k == "bullets":
            out += [Paragraph(i, ss["bullet"], bulletText="•") for i in item[1]]
        elif k == "steps":
            out += [Paragraph(i, ss["bullet"], bulletText=f"{n}.") for n, i in enumerate(item[1], 1)]
        elif k == "table":
            opts = item[3] if len(item) > 3 else {}
            keep([table(item[1], item[2], **opts), Spacer(1, 6)], len(item[1]))
        elif k == "callout":
            _, title, body, kind = item
            bg, bd = KINDS[kind]
            flows = [Paragraph(title, ParagraphStyle("ct", parent=ss["h3"], textColor=colors.HexColor(bd),
                                                     spaceBefore=0))] if title else []
            if isinstance(body, list):
                flows += [Paragraph(i, ss["bullet"], bulletText="•") for i in body]
            else:
                flows.append(P(body))
            t = Table([[flows]], colWidths=[W])
            t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                                   ("BOX", (0, 0), (-1, -1), 1, colors.HexColor(bd)),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                                   ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
            out.append(Spacer(1, 3)); out.append(t); out.append(Spacer(1, 6))
        elif k == "fig":
            fl = grab() + [Spacer(1, 3), item[1]]
            if len(item) > 2 and item[2]:
                fl.append(P(item[2], "caption"))
            else:
                fl.append(Spacer(1, 8))
            out.append(KeepTogether(fl))
        elif k == "img":
            # ("img", name, caption, width_frac=0.55, maxh_mm=85)
            name, cap = item[1], item[2]
            frac = item[3] if len(item) > 3 else 0.55
            mh = (item[4] if len(item) > 4 else 85) * mm
            fl = grab() + [Spacer(1, 3), img(name, W * frac, mh)]
            fl.append(P(cap, "caption") if cap else Spacer(1, 8))
            out.append(KeepTogether(fl))
        elif k == "imgrow":
            # ("imgrow", [(name, label), ...], caption)
            pics = item[1]
            n = len(pics)
            cw = W / n
            cells = [[img(nm, cw - 10, 62 * mm) for nm, _ in pics],
                     [Paragraph(lab, ss["cap2"]) for _, lab in pics]]
            t = Table(cells, colWidths=[cw] * n)
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, 0), "BOTTOM"), ("VALIGN", (0, 1), (-1, 1), "TOP"),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            fl = grab() + [Spacer(1, 3), t]
            cap = item[2] if len(item) > 2 else None
            fl.append(P(cap, "caption") if cap else Spacer(1, 8))
            out.append(KeepTogether(fl))
        elif k == "cards":
            # ("cards", [(img_or_None, title, text), ...], cols=3, numbered=True)
            cards = item[1]
            cols = item[2] if len(item) > 2 else 3
            numbered = item[3] if len(item) > 3 else True
            cw = W / cols
            hexc = "#" + accent.hexval()[2:]
            cells, row = [], []
            for i, (nm, title, text) in enumerate(cards, 1):
                c = []
                if nm:
                    c += [img(nm, cw - 14, (item[4] if len(item) > 4 else 46) * mm), Spacer(1, 3)]
                lab = f"<font color='{hexc}'><b>{i}.</b></font> <b>{title}</b>" if numbered else f"<b>{title}</b>"
                c += [Paragraph(lab, ss["cardt"]), Paragraph(text, ss["cell"])]
                row.append(c)
                if len(row) == cols:
                    cells.append(row); row = []
            if row:
                cells.append(row + [""] * (cols - len(row)))
            rows_t = []
            for r in cells:
                t = Table([r], colWidths=[cw] * cols)
                st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6),
                      ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 6),
                      ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]
                st += [("BOX", (cc, 0), (cc, 0), 0.5, colors.HexColor("#D5DDD8")) for cc in range(cols) if r[cc] != ""]
                t.setStyle(TableStyle(st))
                rows_t.append(t)
            out.append(KeepTogether(grab() + [Spacer(1, 3), rows_t[0]]))
            out.extend(rows_t[1:])
            out.append(Spacer(1, 8))
        elif k == "side":
            # ("side", name, [content items], img_frac=0.36, maxh_mm=80)
            name, sub = item[1], item[2]
            frac = item[3] if len(item) > 3 else 0.36
            mh = (item[4] if len(item) > 4 else 80) * mm
            iw = W * frac
            inner = render(sub, ss, accent, width=W - iw - 12)
            t = Table([[img(name, iw - 6, mh), inner]], colWidths=[iw, W - iw])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                   ("RIGHTPADDING", (0, 0), (0, 0), 10), ("RIGHTPADDING", (1, 0), (1, 0), 0),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
            out.append(KeepTogether(grab() + [t]))
        elif k == "pb":
            out.append(CondPageBreak(95 * mm))
        elif k == "hardpb":
            out.append(PageBreak())
        elif k == "cpb":
            out.append(CondPageBreak(item[1] * mm))
        elif k == "space":
            out.append(Spacer(1, item[1]))
        elif k == "checklist":
            items, cols = item[1], (item[2] if len(item) > 2 else 2)
            rows = []
            for i in range(0, len(items), cols):
                rows.append([Paragraph("☐  " + x, ss["cell"]) for x in items[i:i + cols]] +
                            [""] * (cols - len(items[i:i + cols])))
            t = Table(rows, colWidths=[W / cols] * cols)
            t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), 0.3, colors.HexColor("#D5DDD8")),
                                   ("TOPPADDING", (0, 0), (-1, -1), 3.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.2),
                                   ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            keep([t, Spacer(1, 6)], len(rows))
        elif k == "form":
            # ("form", [headers], n_rows, widths, row_height_pts)
            headers, n, widths = item[1], item[2], item[3]
            rh = item[4] if len(item) > 4 else 20
            rows = [headers] + [[""] * len(headers) for _ in range(n)]
            t = table(rows, widths)
            t.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7F9F8")])]))
            t._argH = [None] + [rh] * n
            keep([t, Spacer(1, 6)], n)
        elif k == "kv":
            # label: blank line fill-in form
            rows = [[Paragraph(f"<b>{lab}</b>", ss["cell"]), ""] for lab in item[1]]
            t = Table(rows, colWidths=[W * 0.40, W * 0.60])
            t.setStyle(TableStyle([("LINEBELOW", (1, 0), (1, -1), 0.6, colors.HexColor("#9AA5A0")),
                                   ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            keep([t, Spacer(1, 6)], len(rows))
        elif k == "keep":
            out.append(KeepTogether(render(item[1], ss, accent)))
        else:
            raise ValueError(k)
    if width is not None:  # nested inside a table cell: no KeepTogether wrappers
        flat = []
        for f in out:
            flat.extend(f._content if isinstance(f, KeepTogether) else [f])
        return flat
    return out


def draw_icon_big(c, name, x, y, size, col):
    d = Drawing(40, 40)
    G.icon(d, name, 0, 0, col)
    d.scale(size / 40.0, size / 40.0)
    d.width = d.height = size
    renderPDF.draw(d, c, x, y)


def build_volume(vol, content, out_dir):
    num, title, sub, colhex, ic = [s for s in SERIES if s[0] == vol["num"]][0]
    accent = colors.HexColor(colhex)
    dark = colors.HexColor(vol.get("dark", colhex))
    ss = make_styles(accent)

    def on_cover(c, doc):
        c.saveState()
        c.setFillColor(accent); c.rect(0, 0, PW, PH, stroke=0, fill=1)
        c.setFillColor(colors.Color(0, 0, 0, 0.18)); c.rect(0, 0, PW, 70 * mm, stroke=0, fill=1)
        # big faint number
        c.setFillColor(colors.Color(1, 1, 1, 0.09)); c.setFont("DejaVu-Bold", 300)
        c.drawRightString(PW - 6 * mm, 70 * mm + 6 * mm, str(num))
        c.setFillColor(colors.HexColor("#F2D58A")); c.setFont("DejaVu-Bold", 10.5)
        c.drawString(M, PH - 40 * mm, f"{SERIES_NAME}  ·  VOLUME {num}")
        c.setFillColor(colors.white); c.setFont("DejaVu-Bold", 34)
        ty = PH - 58 * mm
        for ln in G.wrap(title, 34, CW * 0.9, "DejaVu-Bold"):
            c.drawString(M, ty, ln); ty -= 40
        c.setFont("DejaVu", 15)
        c.drawString(M, ty - 2, sub)
        c.setFont("DejaVu", 10); c.setFillColor(colors.Color(1, 1, 1, 0.85))
        yy = ty - 26
        for ln in vol.get("cover_lines", []):
            c.drawString(M, yy, ln); yy -= 15
        # icon disc
        c.setFillColor(colors.white); c.circle(PW - M - 34 * mm, 105 * mm, 30 * mm, stroke=0, fill=1)
        draw_icon_big(c, ic, PW - M - 34 * mm - 22 * mm, 105 * mm - 22 * mm, 44 * mm, accent)
        # series strip
        c.setFont("DejaVu-Bold", 7.5); c.setFillColor(colors.Color(1, 1, 1, 0.8))
        c.drawString(M, 58 * mm, "THE SERIES")
        tw = CW / 9     # 9 tiles per row: 17 volumes in two rows
        for i, (n, t, s, ch, _) in enumerate(SERIES):
            r, cc = divmod(i, 9)
            x = M + cc * tw
            y = 42 * mm - r * 15 * mm
            if n == num:
                c.setFillColor(colors.white); c.roundRect(x, y, tw - 3, 12 * mm, 3, stroke=0, fill=1)
                c.setFillColor(accent)
            else:
                c.setFillColor(colors.HexColor(ch)); c.roundRect(x, y, tw - 3, 12 * mm, 3, stroke=0, fill=1)
                c.setFillColor(colors.white)
            c.setFont("DejaVu-Bold", 9); c.drawString(x + 4, y + 7 * mm, str(n))
            c.setFont("DejaVu", 6)
            for k, ln in enumerate(G.wrap(t, 6, tw - 10)[:2]):
                c.drawString(x + 4, y + 4.2 * mm - k * 7.5, ln)
        c.setFont("DejaVu", 7); c.setFillColor(colors.Color(1, 1, 1, 0.7))
        c.drawString(M, 12 * mm, COVER_FOOTER2)
        c.drawString(M, 8 * mm, FOOTER)
        c.restoreState()

    def on_page(c, doc):
        c.saveState()
        c.setFillColor(accent); c.rect(0, PH - 9 * mm, PW, 9 * mm, stroke=0, fill=1)
        c.setFont("DejaVu-Bold", 7.5); c.setFillColor(colors.white)
        c.drawString(M, PH - 6 * mm, f"{SERIES_NAME}  ·  VOL {num}  ·  {title.upper()}")
        c.drawRightString(PW - M, PH - 6 * mm, f"Emergency: {C('emergency.slash')}")
        c.setFillColor(GREY); c.setFont("DejaVu", 7.5)
        c.drawCentredString(PW / 2, 9 * mm, str(doc.page))
        c.restoreState()

    story = [NextPageTemplate("main"), PageBreak()]
    story.append(H("Contents", ss["h1"], 99) if False else Paragraph("Contents", ss["h1"]))
    toc = TableOfContents(); toc.levelStyles = [ss["toc1"], ss["toc2"]]
    story.append(toc)
    if vol.get("intro"):
        story.append(Spacer(1, 10))
        story += render(vol["intro"], ss, accent)
    story.append(PageBreak())
    story += render(content, ss, accent)
    # back page
    story.append(PageBreak())
    story += render(back_page(num), ss, accent)

    fn = os.path.join(out_dir, vol["file"])
    doc = Doc(fn, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=16 * mm,
              title=f"{SERIES_NAME} Vol {num}: {title}", author="Ready at Home series",
              subject=sub)
    frame = Frame(M, 16 * mm, CW, PH - 32 * mm, id="f")
    doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, PW, PH)], onPage=on_cover),
                          PageTemplate("main", frames=[frame], onPage=on_page)])
    doc.multiBuild(story)
    return fn


def emergency_rows():
    """The country's emergency_rows with empty number cells turned into write-in lines (the pack itself stays plain
    strings because export_web.py reads it)."""
    return [[FillLine() if (ri and ci == 1 and c == "") else c for ci, c in enumerate(r)]
            for ri, r in enumerate(CROWS("emergency_rows"))]


def back_page(num):
    rows = [["Vol", "Title", "What it covers"]]
    for n, t, s, ch, _ in SERIES:
        b = "<b>" if n == num else ""
        e = "</b>" if n == num else ""
        rows.append([f"{b}{n}{e}", f"{b}{t}{e}", s])
    return [
        ("h1", "Emergency numbers & the series"),
        ("table", emergency_rows(), [0.27, 0.27, 0.46]),
        ("small", C("back.numbers_note")),
    ] + CEXTRA("back.after_numbers") + [
        ("h2", f"The {SERIES_NAME.title()} series"),
        ("table", rows, [0.08, 0.32, 0.60]),
        ("small", "This series gives general preparedness guidance. It is not a substitute for professional medical, "
                  "electrical, gas or structural advice, or for a certified first-aid course. In an emergency, call "
                  f"{C('emergency.numbers')} and follow the call-taker's instructions."),
        ("small", LICENCE_LONG),
    ]


set_country(os.environ.get("RAH_COUNTRY", "ie"))
