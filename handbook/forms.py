"""Household Workbook: full-page fill-in forms, logs and records to print and complete by hand.

Builds <out>/<cc>/RAH-Workbook.pdf (default country: ie).

usage: python forms.py [--country cc] [--out DIR]

The output folder follows cards.py: $RAH_OUT (default ./out), then a per-country subfolder. If series.py provides
a country-pack accessor (C / country / pack), national numbers and utility names come from it; otherwise Ireland
uses series.EMERGENCY_ROWS and other countries get generic write-in labels.

Pages are drawn straight onto the canvas (not flowed) so every rule, grid and box sits exactly where a printed
planner would put it. Layout units are millimetres measured from the top-left of the page.
"""
import argparse
import os
import re

from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as rl_canvas

import series as S

HERE = os.path.dirname(os.path.abspath(__file__))
FILE = "RAH-Workbook.pdf"

PW, PH = S.PW / mm, S.PH / mm        # 210 x 297
M = 15.0                             # side margin
CW = PW - 2 * M                      # 180
TOP = 37.0                           # content starts below the header band + how-to strip
BOTTOM = PH - 17.0                   # content ends above the footer
RH = 8.5                             # standard writing-row height

F, FB, FI = "DejaVu", "DejaVu-Bold", "DejaVu-Oblique"
INK = S.INK
SOFT_INK = colors.HexColor("#4A524E")
GREY = colors.HexColor("#7A827E")
RULE = colors.HexColor("#9AA5A0")
FAINT = colors.HexColor("#CFD7D2")
GRIDC = colors.HexColor("#D9E0DC")
SHADE = colors.HexColor("#F6F8F7")
GOLD = colors.HexColor("#F2D58A")

VOLCOL = {n: colors.HexColor(c) for n, _, _, c, _ in S.SERIES}


def tint(c, a):
    """Mix colour c with white (a = share of c)."""
    return colors.Color(1 - (1 - c.red) * a, 1 - (1 - c.green) * a, 1 - (1 - c.blue) * a)


def plain(s):
    return re.sub(r"<[^>]+>", "", s or "")


def wrap(text, font, size, width_mm):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) <= width_mm * mm or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------------------------- country data
GENERIC_NATIONAL = [
    ("Emergency services", "112", "Ambulance, police, fire. Free from any phone, any network."),
    ("Electricity network: power-cut number", "", "Power cuts, fallen or damaged lines"),
    ("Gas emergency number", "", "Smell of gas. Call from outside the house."),
    ("Water supplier: outages and boil notices", "", "Burst mains, no water, water-quality notices"),
    ("Non-emergency medical advice / out-of-hours", "", "When it's not an emergency but can't wait"),
    ("Poisons information", "", "Something swallowed, breathed in or on the skin"),
    ("Police: non-emergency", "", "Reporting things that aren't happening now"),
    ("Crisis / listening line", "", "Anyone struggling to cope"),
    ("Local council", "", "Roads, flooding, local emergency centres"),
    ("Weather warnings", "", "National weather service website or app"),
]


class Country:
    """Country-specific labels. Uses series.set_country()/C()/CROWS() (handbook/countries/<cc>.json) when the
    pack exists; otherwise generic write-in labels. Every C() call passes a default, so a missing key never
    breaks the workbook (it just falls back to the generic wording)."""

    def __init__(self, cc):
        self.cc = cc.lower()
        has = False
        if hasattr(S, "set_country"):
            try:
                S.set_country(self.cc)
                has = True
            except SystemExit:          # PackError: no pack for this country yet
                has = False
        self.has_pack = has

        def c(key, default):
            if not has:
                return default
            try:
                v = S.C(key, default)
            except Exception:
                return default
            return plain(v) if v and "[[" not in v else default

        self.c = c
        self.emergency = c("emergency.numbers", "112")
        self.short = c("emergency.short", self.emergency)
        self.name = c("country.name", "")
        rows = None
        if has and "emergency_rows" in (getattr(S, "PACK", None) or {}).get("rows", {}):
            rows = S.CROWS("emergency_rows")
        if rows:
            rows = [r for r in rows if plain(str(r[0])).strip().lower() != "service"]
            self.national = [(plain(str(r[0])), plain(str(r[1])) if len(r) > 1 else "",
                              plain(str(r[2])) if len(r) > 2 else "") for r in rows]
        else:
            self.national = GENERIC_NATIONAL
        op = c("power.op", "")
        self.power = f"{op} (power cuts)" if op else "Electricity network: power-cut number"
        gas = c("gas.op", "")
        self.gas = f"{gas} (gas emergencies)" if gas else "Gas emergency number"
        self.council = c("local.council", "Local council")
        self.council = self.council[0].upper() + self.council[1:] if self.council else "Local council"
        self.id_doc = c("id.number_doc", "")


def out_dir(cc, base=None):
    """Same rule as cards.py ($RAH_OUT or ./out), plus a per-country folder. Uses series.out_dir(cc) if present."""
    if base:
        return os.path.join(base, cc)
    fn = getattr(S, "out_dir", None)
    if callable(fn):
        try:
            return fn(cc)
        except Exception:
            pass
    return os.path.join(os.environ.get("RAH_OUT", os.path.join(HERE, "out")), cc)


# ---------------------------------------------------------------------------------------------- page drawing
class Book:
    def __init__(self, path, country):
        self.c = rl_canvas.Canvas(path, pagesize=(S.PW, S.PH))
        self.c.setTitle(f"{S.SERIES_NAME}: Household Workbook")
        self.c.setAuthor("Ready at Home series")
        self.c.setSubject("Fill-in forms, logs and records for your household")
        self.country = country
        self.page = 0
        self.y = TOP
        self.accent = VOLCOL[0]
        self.toc = []
        self.started = False

    # -- coordinate helpers (mm from top-left -> points)
    @staticmethod
    def X(x):
        return x * mm

    @staticmethod
    def Y(y):
        return (PH - y) * mm

    def text(self, x, y, s, size=9, font=F, col=INK, align="l"):
        c = self.c
        c.setFont(font, size); c.setFillColor(col)
        if align == "c":
            c.drawCentredString(x * mm, self.Y(y), s)
        elif align == "r":
            c.drawRightString(x * mm, self.Y(y), s)
        else:
            c.drawString(x * mm, self.Y(y), s)

    def line(self, x1, y1, x2, y2, col=RULE, w=0.5, dash=None):
        c = self.c
        c.setStrokeColor(col); c.setLineWidth(w)
        c.setDash(*dash) if dash else c.setDash()
        c.line(x1 * mm, self.Y(y1), x2 * mm, self.Y(y2))
        c.setDash()

    def rect(self, x, y, w, h, fill=None, stroke=None, lw=0.6, r=0):
        c = self.c
        if fill is not None:
            c.setFillColor(fill)
        if stroke is not None:
            c.setStrokeColor(stroke); c.setLineWidth(lw)
        if r:
            c.roundRect(x * mm, self.Y(y + h), w * mm, h * mm, r * mm, stroke=1 if stroke else 0,
                        fill=1 if fill is not None else 0)
        else:
            c.rect(x * mm, self.Y(y + h), w * mm, h * mm, stroke=1 if stroke else 0, fill=1 if fill is not None else 0)

    def tick(self, x, y, s=3.4, col=None):
        """tick box with its top-left at (x, y)"""
        self.rect(x, y, s, s, fill=colors.white, stroke=col or SOFT_INK, lw=0.7, r=0.5)

    def para(self, x, y, w, s, size=9, font=F, col=INK, lead=None):
        lead = lead or size * 0.47
        for ln in wrap(s, font, size, w):
            self.text(x, y, ln, size, font, col)
            y += lead
        return y

    def rich(self, x, y, parts, size=9):
        """one line of (text, font, colour) runs"""
        for s, font, col in parts:
            self.text(x, y, s, size, font, col)
            x += stringWidth(s, font, size) / mm
        return x

    # -- page furniture
    def new_page(self):
        if self.started and self.y > BOTTOM + 0.3:
            raise SystemExit(f"page {self.page} overflows the footer by {self.y - BOTTOM:.1f} mm")
        if self.started:
            self.footer()
            self.c.showPage()
        self.started = True
        self.page += 1

    def footer(self):
        y = PH - 9.5
        self.line(M, PH - 13.5, PW - M, PH - 13.5, FAINT, 0.6)
        x = self.rich(M, y, [("readyathome.info", FB, INK), ("   Household Workbook", F, SOFT_INK)], 7.6)
        self.text(M, y + 3.6, f"{S.EDITION} · {S.LICENCE} · Emergency: {self.country.emergency}", 6.8, F, GREY)
        self.text(PW - M, y, str(self.page), 8.5, FB, INK, "r")

    def form(self, num, title, howto, vol, part=None, see=None):
        """start a form page: coloured band, title, form number, one-line how-to"""
        self.new_page()
        acc = self.accent = VOLCOL[vol]
        if part is None or part[0] == 1:
            self.toc.append((num, title, self.page))
        self.rect(0, 0, PW, 22, fill=acc)
        self.text(M, 7.2, f"{S.SERIES_NAME}  ·  HOUSEHOLD WORKBOOK", 7.4, FB, GOLD)
        t = title + (f"  ({part[0]} of {part[1]})" if part else "")
        self.text(M, 16.2, title, 17, FB, colors.white)
        if part:
            self.text(M + stringWidth(title, FB, 17) / mm + 3, 16.2, f"{part[0]} of {part[1]}", 9.5, F,
                      colors.Color(1, 1, 1, 0.8))
        # form number disc
        self.c.setFillColor(colors.white)
        self.c.circle((PW - M - 7) * mm, self.Y(11), 7 * mm, stroke=0, fill=1)
        self.text(PW - M - 7, 9.3, "FORM", 5.6, FB, acc, "c")
        self.text(PW - M - 7, 14.6, str(num), 13, FB, acc, "c")
        ref = see or f"See Volume {vol}"
        self.text(PW - M - 17, 16.2, ref, 8, F, colors.Color(1, 1, 1, 0.85), "r")
        # how-to strip
        self.rect(M, 25, CW, 8.4, fill=tint(acc, 0.09), r=1.6)
        self.rect(M, 25, 1.4, 8.4, fill=acc)
        lab_w = stringWidth("How to use", FB, 8.6) / mm + 3.5
        lines = wrap(howto, F, 8.6, CW - 8 - lab_w)
        if len(lines) > 1:
            self.rect(M, 25, CW, 11.2, fill=tint(acc, 0.09), r=1.6)
            self.rect(M, 25, 1.4, 11.2, fill=acc)
        ty = 30.4 if len(lines) == 1 else 29.4
        self.text(M + 4, ty, "How to use", 8.6, FB, acc)
        for i, ln in enumerate(lines[:2]):
            self.text(M + 4 + lab_w, ty + i * 3.8, ln, 8.6, F, INK)
        self.y = TOP + (2.8 if len(lines) > 1 else 0)
        return t

    # -- building blocks (all return / advance self.y)
    def heading(self, s, note=None, gap=2.0, x=M, w=CW):
        y = self.y + gap
        self.text(x, y + 4.0, s, 10.5, FB, self.accent)
        tw = stringWidth(s, FB, 10.5) / mm
        if note:
            self.text(x + tw + 3, y + 4.0, note, 8.2, F, GREY)
            tw += stringWidth(note, F, 8.2) / mm + 3
        self.line(x + tw + 3, y + 2.6, x + w, y + 2.6, tint(self.accent, 0.35), 0.6)
        self.y = y + 6.8
        return self.y

    def space(self, h):
        self.y += h

    def fieldrow(self, segs, x=M, w=CW, rh=RH, size=8.8, y=None):
        """one writing row split into labelled segments: [(label, frac), ...]"""
        y0 = self.y if y is None else y
        base = y0 + rh - 1.2
        xx = x
        for i, (lab, frac) in enumerate(segs):
            sw = w * frac
            pad = 3 if i < len(segs) - 1 else 0
            lw = stringWidth(lab, FB, size) / mm + 1.8 if lab else 0
            if lab:
                self.text(xx, base - 0.7, lab, size, FB, SOFT_INK)
            self.line(xx + lw, base, xx + sw - pad, base, RULE, 0.55)
            xx += sw
        if y is None:
            self.y = y0 + rh
        return y0 + rh

    def fields(self, labels, x=M, w=CW, rh=RH, cols=1, size=8.8):
        for i in range(0, len(labels), cols):
            chunk = labels[i:i + cols]
            self.fieldrow([(lab, 1 / cols) for lab in chunk] + [("", 1 / cols)] * (cols - len(chunk)), x, w, rh, size)
        return self.y

    def lines(self, n, x=M, w=CW, rh=RH, label=None):
        if label:
            self.text(x, self.y + 3.6, label, 8.8, FB, SOFT_INK)
            self.y += 2.4
        for _ in range(n):
            self.y += rh
            self.line(x, self.y - 1.2, x + w, self.y - 1.2, RULE, 0.55)
        return self.y

    def table(self, cols, n=None, fill=None, x=M, w=CW, rh=RH, shade=True, head_size=8.6, cell_size=8.8,
              bottom=None, num=False):
        """
        cols: [(label, frac[, kind])], kind '' | 'tick' | 'c' (centred text) | 'date'
        n: number of blank rows (None = as many as fit above `bottom`)
        fill: list of row lists (pre-printed text; '' leaves the cell blank). Pre-printed rows come first.
        """
        acc = self.accent
        fill = fill or []
        ws = [w * c[1] for c in cols]
        kinds = [c[2] if len(c) > 2 else "" for c in cols]
        heads = [wrap(c[0], FB, head_size, wi - 2.6) for c, wi in zip(cols, ws)]
        nl = max(len(h) for h in heads)
        hh = 3.3 + nl * 3.6
        y0 = self.y
        if n is None:
            bottom = bottom or BOTTOM
            n = max(len(fill), int((bottom - y0 - hh) // rh))
        total = max(n, len(fill))
        # header
        self.rect(x, y0, w, hh, fill=tint(acc, 0.16))
        xx = x
        for i, (h, wi) in enumerate(zip(heads, ws)):
            ty = y0 + (hh - len(h) * 3.6) / 2 + 2.8
            for k, ln in enumerate(h):
                if kinds[i] in ("tick", "c"):
                    self.text(xx + wi / 2, ty + k * 3.6, ln, head_size, FB, INK, "c")
                else:
                    self.text(xx + 1.6, ty + k * 3.6, ln, head_size, FB, INK)
            xx += wi
        # rows
        y = y0 + hh
        if shade:
            for r in range(1, total, 2):
                self.rect(x, y + r * rh, w, rh, fill=SHADE)
        for r in range(total):
            row = fill[r] if r < len(fill) else None
            xx = x
            for i, wi in enumerate(ws):
                if kinds[i] == "tick":
                    self.tick(xx + wi / 2 - 1.7, y + rh / 2 - 1.7)
                elif kinds[i] == "date":
                    self.text(xx + wi / 2, y + rh - 2.0, "/        /", 8, F, FAINT, "c")
                if row and i < len(row) and row[i]:
                    s = row[i]
                    sz = cell_size
                    two = rh >= 8
                    while sz > 6.8:
                        lines_ = wrap(s, F, sz, wi - 3)
                        if len(lines_) == 1 or (two and len(lines_) == 2 and
                                                all(stringWidth(l, F, sz) / mm <= wi - 3 for l in lines_)):
                            break
                        sz -= 0.2
                    lines_ = wrap(s, F, sz, wi - 3)[:2]
                    ld = sz * 0.42
                    top = y + rh / 2 - (len(lines_) - 1) * ld / 2 + sz * 0.13
                    for k, ln in enumerate(lines_):
                        self.text(xx + 1.6, top + k * ld, ln, sz, F, INK)
                xx += wi
            if num and not (row and row[0]):
                self.text(x + 1.4, y + rh / 2 + 1.0, str(r + 1), 6.5, F, GREY)
            y += rh
            self.line(x, y, x + w, y, RULE, 0.45)
        # verticals and frame
        xx = x
        for wi in ws[:-1]:
            xx += wi
            self.line(xx, y0, xx, y, FAINT, 0.5)
        self.rect(x, y0, w, y - y0, stroke=tint(acc, 0.7), lw=0.8)
        self.y = y
        return y

    def grid(self, h, x=M, w=CW, step=5.0, label=None):
        y0 = self.y
        self.rect(x, y0, w, h, fill=colors.white)
        nx, ny = int(w // step), int(h // step)
        ox = x + (w - nx * step) / 2
        oy = y0 + (h - ny * step) / 2
        for i in range(nx + 1):
            self.line(ox + i * step, oy, ox + i * step, oy + ny * step, GRIDC if i % 4 else FAINT, 0.35)
        for j in range(ny + 1):
            self.line(ox, oy + j * step, ox + nx * step, oy + j * step, GRIDC if j % 4 else FAINT, 0.35)
        self.rect(x, y0, w, h, stroke=tint(self.accent, 0.7), lw=0.9)
        if label:
            lw = stringWidth(label, FB, 8.6) / mm + 5
            self.rect(x + 2, y0 + 2, lw, 5.6, fill=colors.white, stroke=tint(self.accent, 0.6), lw=0.6, r=1)
            self.text(x + 4.5, y0 + 6.0, label, 8.6, FB, self.accent)
        self.y = y0 + h
        return self.y

    def callout(self, s, title=None, kind="info", x=M, w=CW, size=8.6):
        bg, bd = S.KINDS[kind]
        lines = wrap(s, F, size, w - 8 - (stringWidth(title + "  ", FB, size) / mm if title else 0))
        h = 3.6 + len(lines) * 3.9
        y0 = self.y
        self.rect(x, y0, w, h, fill=colors.HexColor(bg), r=1.4)
        self.rect(x, y0, 1.3, h, fill=colors.HexColor(bd))
        tx = x + 4
        if title:
            self.text(tx, y0 + 5.0, title, size, FB, colors.HexColor(bd))
            tx += stringWidth(title + "  ", FB, size) / mm
        for i, ln in enumerate(lines):
            self.text(tx, y0 + 5.0 + i * 3.9, ln, size, F, INK)
        self.y = y0 + h
        return self.y

    def ticks(self, items, x=M, w=CW, rh=7.0, cols=2, size=8.8, line_after=False):
        cw = w / cols
        rows = (len(items) + cols - 1) // cols
        for r in range(rows):
            for cidx in range(cols):
                i = cidx * rows + r
                if i >= len(items):
                    continue
                xx = x + cidx * cw
                self.tick(xx, self.y + rh / 2 - 1.9)
                self.text(xx + 5.4, self.y + rh / 2 + 1.2, items[i], size, F, INK)
                if line_after:
                    tw = stringWidth(items[i], F, size) / mm + 7.5
                    self.line(xx + tw, self.y + rh - 1.4, xx + cw - 4, self.y + rh - 1.4, RULE, 0.5)
            self.y += rh
        return self.y

    def tickrow(self, label, items, x=M, w=CW, rh=RH, size=8.6, y=None):
        """inline row of tick boxes, wrapping onto a second row if needed"""
        y0 = self.y if y is None else y
        xx = x
        if label:
            self.text(xx, y0 + rh / 2 + 1.2, label, size, FB, SOFT_INK)
            xx += stringWidth(label, FB, size) / mm + 3
        x_start = xx
        yy = y0
        for it in items:
            iw = 5.0 + stringWidth(it, F, size) / mm + 3.8
            if xx + iw > x + w + 1:
                xx = x_start; yy += rh * 0.8
            self.tick(xx, yy + rh / 2 - 1.9)
            self.text(xx + 5.0, yy + rh / 2 + 1.2, it, size, F, INK)
            xx += iw
        end = yy + rh
        if y is None:
            self.y = end
        return end

    def card(self, title, body, x=M, w=CW, pad=3.0, title_note=None):
        """box with a tinted title strip; body(x, w) draws rows with self.y and returns nothing"""
        y0 = self.y
        self.rect(x, y0, w, 6.2, fill=tint(self.accent, 0.16))
        self.text(x + pad, y0 + 4.4, title, 9.2, FB, self.accent)
        if title_note:
            self.text(x + w - pad, y0 + 4.4, title_note, 7.8, F, GREY, "r")
        self.y = y0 + 6.2
        body(x + pad, w - 2 * pad)
        self.y += 1.6
        self.rect(x, y0, w, self.y - y0, stroke=tint(self.accent, 0.7), lw=0.8)
        return self.y

    def legend(self, items, x=M, w=CW, size=8.2):
        """symbol key: [(symbol, meaning)]"""
        xx, y = x, self.y
        for sym, mean in items:
            iw = 6 + stringWidth(mean, F, size) / mm + 5
            if xx + iw > x + w:
                xx = x; y += 5.4
            self.c.setFillColor(tint(self.accent, 0.16)); self.c.setStrokeColor(self.accent)
            self.c.setLineWidth(0.6)
            self.c.circle((xx + 2.3) * mm, self.Y(y + 2.4), 2.3 * mm, stroke=1, fill=1)
            self.text(xx + 2.3, y + 3.45, sym, 7.0, FB, self.accent, "c")
            self.text(xx + 5.8, y + 3.3, mean, size, F, INK)
            xx += iw
        self.y = y + 6.2
        return self.y

    def finish(self):
        self.footer()
        self.c.save()


# ---------------------------------------------------------------------------------------------- the pages
def cover(b):
    b.new_page()
    acc = VOLCOL[0]
    b.rect(0, 0, PW, 128, fill=acc)
    b.rect(0, 108, PW, 20, fill=colors.Color(0, 0, 0, 0.18))
    b.text(M, 116.5, "Free to print and share at readyathome.info", 9.6, FB, colors.white)
    b.text(M, 121.6, f"{S.EDITION}  ·  {S.LICENCE}", 8, F, colors.Color(1, 1, 1, 0.75))
    b.text(M, 34, f"{S.SERIES_NAME}  ·  COMPANION TO VOLUME 0", 10.5, FB, GOLD)
    b.text(M, 54, "Household", 36, FB, colors.white)
    b.text(M, 68, "Workbook", 36, FB, colors.white)
    b.text(M, 80, "Forms, logs and records to fill in by hand", 14, F, colors.white)
    for i, s in enumerate(["Your plan, contacts and medical details in one place",
                           "Logs for pantry, water, medicines, outages and repairs",
                           "Print the pages you need, as often as you need them"]):
        b.text(M, 89 + i * 5.4, s, 10, F, colors.Color(1, 1, 1, 0.86))
    # little ring-binder motif
    for i in range(3):
        b.c.setFillColor(colors.white); b.c.circle((PW - M - 18) * mm, b.Y(36 + i * 22), 3.2 * mm, stroke=0, fill=1)
    b.rect(PW - M - 46, 28, 22, 70, fill=colors.white, r=2)
    b.accent = acc
    for k in range(9):
        b.line(PW - M - 43, 37 + k * 6.6, PW - M - 27, 37 + k * 6.6, tint(acc, 0.4), 0.8)
    b.y = 134
    b.heading("This workbook belongs to")
    b.fieldrow([("Household", 0.62), ("Started on", 0.38)], rh=9.5, size=9.4)
    b.fieldrow([("Address", 1.0)], rh=9.5, size=9.4)
    b.space(4)
    b.heading("What's inside")
    b.toc_y = b.y


def cover_contents(b, entries):
    """called at the end, once page numbers are known: draws the contents on page 1"""
    # nothing: contents are drawn in a second pass (see build)


def how_to(b):
    b.form(0, "Using this workbook", "Read this first. Then fill in Forms 1 and 2 this week; the logs are for when "
           "you need them.", 0, see="Companion to Volume 0")
    b.heading("Getting the most from it")
    tips = [
        ("Print single-sided", "and keep the pages in a ring binder with Volume 0. Print extra copies of any log "
                               "that fills up."),
        ("Write in pencil", "for things that change (stock, phone numbers, medicines); pen for things that don't."),
        ("Make copies", "Photograph the plan, contacts and medical pages on every phone, and keep a paper copy "
                        "in each grab bag."),
        ("Keep it current", "Review it at the clock changes in spring and autumn, and after anything big: a new "
                            "baby, a move, a new medicine, a new neighbour."),
        ("Tell everyone", "Walk through Forms 1, 3 and 4 with everyone at home, including children and anyone "
                          "who stays often."),
    ]
    for t, s in tips:
        y = b.y + 1.5
        b.c.setFillColor(b.accent); b.c.circle((M + 1.4) * mm, b.Y(y + 2.5), 1.1 * mm, stroke=0, fill=1)
        b.text(M + 5, y + 3.6, t, 9.2, FB, INK)
        b.y = b.para(M + 42, y + 3.6, CW - 42, s, 9.2, lead=4.4) + 1.6
    b.space(2)
    b.callout("Never write PINs, passwords, bank or card numbers, or ID numbers (passport, licence, social security) "
              "in this workbook. Write down where things are kept, not the numbers themselves.", "Keep it safe",
              "warn")
    b.space(3)
    b.heading("Review record", "every six months, and after any big change")
    b.table([("Date", 0.14, "date"), ("Reviewed by", 0.2), ("What we changed", 0.48), ("Next review", 0.18, "date")],
            rh=9.0)


def f_household(b):
    C = b.country
    b.form(1, "Household plan", "One box per person; print this page twice for more than four. Medicines in "
           "detail go on Form 8, and a sheet for responders on Form 14.", 0, part=(1, 2))
    b.heading("People in our home", "including anyone who stays often")

    prh = 8.0

    def person(x, w):
        b.fieldrow([("Name", 0.56), ("Date of birth", 0.44)], x, w, prh)
        b.fieldrow([("Mobile", 0.56), ("Blood group (if known)", 0.44)], x, w, prh)
        b.fieldrow([("Medical conditions", 1.0)], x, w, prh)
        b.fieldrow([("Medicines", 0.56), ("Allergies", 0.44)], x, w, prh)
        b.fieldrow([("GP / surgery", 0.56), ("Pharmacy", 0.44)], x, w, prh)
        b.tickrow("Needs help with", ["Stairs / walking", "Hearing", "Sight", "Memory", "Equipment needing power"],
                  x, w, prh, size=8.4)
    gap = (BOTTOM - b.y - 4 * (6.2 + 6 * prh + 1.6)) / 3
    for i in range(4):
        b.card(f"Person {i + 1}", person)
        if i < 3:
            b.space(gap)

    b.form(1, "Household plan", "Agree all three meeting points with everyone, and walk to the local one together "
           "once.", 0, part=(2, 2))
    b.heading("Pets and animals")
    b.table([("Name", 0.17), ("Animal", 0.14), ("Vet", 0.21), ("Food, medicines, needs", 0.28),
             ("Where they'd go if we leave", 0.2)], n=3)
    b.space(2)
    b.heading("Meeting points")
    gap = 4
    cw = (CW - 2 * gap) / 3
    y0 = b.y
    pts = [("1. Near home", "If there's a fire: a safe spot outside"), ("2. In our area", "If we can't get home"),
           ("3. Out of area", "If we have to leave the area")]
    ends = []
    for i, (t, s) in enumerate(pts):
        b.y = y0
        x = M + i * (cw + gap)

        def body(x, w, s=s):
            b.text(x, b.y + 4.2, s, 7.8, FI, GREY)
            b.y += 4.2
            b.fieldrow([("Place", 1.0)], x, w)
            b.lines(1, x, w)
            b.text(x, b.y + 4.0, "How to get there", 8.6, FB, SOFT_INK)
            b.y += 1.6
            b.lines(3, x, w)
        ends.append(b.card(t, body, x, cw))
    b.y = max(ends)
    b.space(2)
    b.heading("Out-of-area contact", "everyone checks in with this person")
    b.fieldrow([("Name", 0.5), ("Relationship", 0.5)])
    b.fieldrow([("Phone", 0.5), ("Other phone", 0.5)])
    b.fieldrow([("Check-in times (e.g. 8am and 8pm)", 1.0)])
    b.space(2)
    b.heading("Who does what in an emergency")
    jobs = [f"Calls {C.emergency}", "Gets children and anyone who needs help", "Brings the grab bags and medicines",
            "Turns off gas, water or power (Form 3)", "Looks after pets", "Checks on neighbours (Form 5)",
            "Calls the out-of-area contact", "Collects children from school / crèche"]
    b.table([("Job", 0.42), ("Person", 0.29), ("Back-up person", 0.29)], fill=[[j, "", ""] for j in jobs],
            n=len(jobs) + 1)


def f_contacts(b):
    C = b.country
    howto = ("National numbers are printed for you; add your local and service numbers in the blank rows."
             if C.has_pack else "Write in the national and local numbers for where you live, then your services.")
    b.form(2, "Emergency contacts", howto, 9, part=(1, 2))
    b.heading("National numbers", C.name or None)
    rows = [[s, n, u] for s, n, u in C.national]
    b.table([("Service", 0.34), ("Number", 0.22), ("Use it for", 0.44)], fill=rows, n=len(rows) + 2, rh=8.2,
            cell_size=8.5)
    b.space(3)
    b.heading("Our services and suppliers", "account-holder name only: never account numbers")
    services = [C.power, "Electricity supplier", "Gas / heating oil supplier", "Water supplier",
                "Phone / broadband provider", "Home insurer (claims line)", "Car insurer / breakdown",
                "Landlord / management company", "Plumber", "Electrician", C.council]
    b.table([("Who", 0.3), ("Name / company", 0.24), ("Phone", 0.2), ("Notes", 0.26)],
            fill=[[s, "", "", ""] for s in services])

    b.form(2, "Emergency contacts", "Put the people you'd ring first at the top. Save every number in every phone "
           "as well.", 9, part=(2, 2))
    b.heading("Family, neighbours and the people we rely on")
    who = ["Family", "Family", "Family", "Neighbour", "Neighbour", "Neighbour", "Out-of-area contact", "GP / surgery",
           "Out-of-hours doctor", "Pharmacy", "Dentist", "Hospital (nearest A&E)", "School / crèche",
           "School / crèche", "Childminder", "Work", "Work", "Vet", "Carer / support worker"]
    b.table([("Who", 0.22), ("Name", 0.24), ("Phone", 0.2), ("Other number", 0.16), ("Notes", 0.18)],
            fill=[[w_, "", "", "", ""] for w_ in who])


def f_home_map(b):
    b.form(3, "Home map and shut-offs", "Sketch the ground floor and garden, then mark each place "
           "with its letter. Show everyone where they are.", 7, part=(1, 2))
    b.legend([("S", "Water stopcock"), ("G", "Gas valve / meter"), ("E", "Fuse board / main switch"),
              ("H", "Heating: boiler, oil tank"), ("T", "Torches"), ("F", "First-aid kit"), ("B", "Grab bags"),
              ("X", "Extinguisher / fire blanket"), ("K", "Spare keys"), ("D", "Documents"),
              ("W", "Stored water"), ("M", "Meeting point")])
    b.space(1)
    b.grid(BOTTOM - b.y - 12, label="Ground floor and outside")
    b.space(2.5)
    b.fieldrow([("Drawn by", 0.4), ("Date", 0.25), ("North is", 0.35)])

    b.form(3, "Home map and shut-offs", "Write exactly where each one is and how to turn it off. "
           "Tick when everyone over 12 has been shown.", 7, part=(2, 2))
    b.heading("Where things are and how to use them")
    items = ["Water stopcock (inside)", "Water stopcock (outside / road)", "Gas meter and shut-off valve",
             "Fuse board / main switch", "Oil tank, valve / heat source", "Well pump / pressure switch",
             "Torches and spare batteries", "First-aid kit", "Grab bags", "Fire extinguisher / fire blanket",
             "Smoke and CO alarms", "Spare keys (house, car)", "Important documents (Form 13)", "Stored water (Form 7)",
             "Radio", ""]
    b.table([("What", 0.26), ("Found", 0.07, "tick"), ("Exactly where", 0.26), ("How to turn off / use it", 0.27),
             ("Shown to all", 0.14, "tick")], fill=[[i, "", "", "", ""] for i in items], rh=11.6,
            bottom=BOTTOM - 31)
    b.space(2.5)
    b.lines(3, label="Notes (e.g. stiff valve, tool needed, key kept on a hook in the hall)")


def f_fire(b):
    b.form(4, "Fire escape plan", "Draw each floor. Mark two ways out of every room, the alarms, and where window "
           "and door keys are kept.", 8, part=(1, 2))
    b.legend([("→", "Main way out"), ("⇢", "Second way out"), ("A", "Smoke alarm"), ("C", "CO alarm"),
              ("K", "Keys kept here"), ("X", "Extinguisher / blanket"), ("M", "Meeting point outside")])
    h = (BOTTOM - b.y - 4) / 2
    b.grid(h, label="Ground floor")
    b.space(4)
    b.grid(BOTTOM - b.y, label="Upstairs / other floor")

    b.form(4, "Fire escape plan", "Practise twice a year, once in the dark. Time it: aim for everyone out and at "
           "the meeting point within two minutes.", 8, part=(2, 2))
    b.heading("Two ways out of every room")
    rooms = ["Bedroom 1", "Bedroom 2", "Bedroom 3", "Bedroom 4", "Living room", "Kitchen", "", ""]
    b.table([("Room", 0.17), ("Main way out", 0.22), ("Second way out", 0.22), ("Window opens, key nearby", 0.13,
                                                                                "tick"),
             ("Who needs help getting out", 0.26)], fill=[[r, "", "", "", ""] for r in rooms], n=8)
    b.space(2)
    b.fieldrow([("Meeting point outside", 0.6), ("Who calls " + b.country.emergency, 0.4)])
    b.space(2)
    b.heading("Practice log")
    b.table([("Date", 0.12, "date"), ("Time", 0.08), ("Night", 0.07, "tick"), ("Who took part", 0.22),
             ("Time to get out", 0.11), ("All heard alarm", 0.1, "tick"), ("What to improve", 0.3)])


def f_neighbours(b):
    b.form(5, "Neighbour check-in register", "Ask first and agree how you'll check. Note only what they're happy "
           "to share.", 9, part=(1, 2), see="See Volumes 9 and 13")

    def nb(x, w):
        b.fieldrow([("Name", 0.5), ("House / address", 0.5)], x, w)
        b.fieldrow([("Phone", 0.5), ("Other phone", 0.5)], x, w)
        b.fieldrow([("If worried, contact", 0.6), ("Phone", 0.4)], x, w)
        b.tickrow("Needs", ["Mobility", "Medical", "Power-dependent equipment", "Pets", "Language",
                            "Hearing / sight", "Lives alone"], x, w)
        b.fieldrow([("We agreed to check by (call, knock, text) and when", 1.0)], x, w)
    for i in range(4):
        b.card(f"Neighbour {i + 1}", nb)
        b.space(3.4)

    b.form(5, "Neighbour check-in register", "Log every check during a storm, outage or heatwave. If someone "
           "doesn't answer and you're worried, call " + b.country.emergency + ".", 9, part=(2, 2),
           see="See Volumes 9 and 13")
    b.heading("Check-in log")
    b.table([("Date", 0.11, "date"), ("Time", 0.08), ("Neighbour", 0.18), ("Checked by", 0.14),
             ("OK", 0.06, "tick"), ("Needs", 0.2), ("Action taken", 0.23)])


def f_pantry(b):
    cats = "Categories:  W water · T tins · D dry goods · B breakfast · S snacks · M meals · H hygiene · " \
           "Md medicines · P pet · F fuel and batteries"
    cols = [("Item", 0.2), ("Cat.", 0.06, "c"), ("Qty", 0.06, "c"), ("Unit", 0.07), ("Keep at least", 0.08, "c"),
            ("Where", 0.13), ("Best before", 0.11, "date"), ("Added", 0.1, "date"), ("Used / replaced", 0.19)]
    for part in (1, 2):
        b.form(6, "Pantry and stock inventory", "One row per item. Use the oldest first; when stock drops below "
               "'keep at least', add it to the shopping list.", 11, part=(part, 2))
        b.text(M, b.y + 3.2, cats, 8.0, F, SOFT_INK)
        b.y += 5.6
        b.table(cols, rh=8.4, num=True)


def f_water(b):
    b.form(7, "Water", "Fill in the stored-water log now. Use the daily log only when the water is off or unsafe "
           "to drink.", 3, part=(1, 2))
    b.callout("Store at least 3 litres per person per day for drinking and food, plus more for washing: "
              "9 litres each covers 3 days. Refresh stored tap water every 6 months.", "The rule", "tip")
    b.space(3)
    b.heading("How much we need")
    b.fieldrow([("People", 0.2), ("× 3 litres × days", 0.3), ("= litres needed", 0.25), ("Pets (litres)", 0.25)])
    b.space(2)
    b.heading("Stored-water log")
    b.table([("Container", 0.2), ("Litres", 0.08, "c"), ("Date filled", 0.12, "date"), ("Refresh by", 0.12, "date"),
             ("Where it's kept", 0.2), ("Treated", 0.08, "tick"), ("Refreshed on", 0.2)], rh=8.6)

    b.form(7, "Water", "Fill in one row a day during an outage. Days left = litres left ÷ (people × 3).", 3,
           part=(2, 2))
    b.fieldrow([("Water off / unsafe since (date, time)", 0.55), ("Notice / reference", 0.45)])
    b.fieldrow([("Boil-water notice", 0.35), ("Water back on (date, time)", 0.65)])
    b.space(1.5)
    b.heading("Daily usage during an outage", "litres")
    b.table([("Date", 0.11, "date"), ("People", 0.08, "c"), ("Drinking", 0.1, "c"), ("Cooking", 0.1, "c"),
             ("Washing", 0.1, "c"), ("Toilet", 0.09, "c"), ("Total used", 0.1, "c"), ("Litres left", 0.1, "c"),
             ("Days left", 0.08, "c"), ("Notes", 0.14)])


def f_medicines(b):
    b.form(8, "Medicines and prescriptions", "One sheet per person. Order repeats when you're down to 7 days, and "
           "keep the boxes or a printout of the prescription.", 6, part=(1, 2))
    b.fieldrow([("Name", 0.5), ("Date of birth", 0.25), ("Weight (kg)", 0.25)])
    b.fieldrow([("Allergic to (medicines)", 1.0)])
    b.fieldrow([("GP", 0.5), ("Pharmacy", 0.5)])
    b.space(2)
    b.heading("Regular medicines")
    b.table([("Medicine and strength", 0.2), ("Dose", 0.1), ("When / times", 0.12), ("What it's for", 0.14),
             ("Supply left (days)", 0.09, "c"), ("Order by", 0.1, "date"), ("Fridge", 0.06, "tick"),
             ("Notes", 0.19)], rh=11.5, bottom=BOTTOM - 31)
    b.space(2)
    b.heading("Medicines taken now and then", "e.g. inhalers, pain relief, antihistamines")
    b.table([("Medicine", 0.3), ("Dose and how often", 0.3), ("Notes", 0.4)], n=2)

    b.form(8, "Medicines and prescriptions", "Write each medicine and dose time on its own row, the date at the top "
           "of each column, then tick when taken.", 6, part=(2, 2))
    b.fieldrow([("Name", 0.5), ("Two-week chart starting (date)", 0.5)])
    b.space(1.5)
    b.heading("Daily dose chart")
    first = 0.3
    cols = [("Medicine, dose and time", first)] + [(f"Day {d}", (1 - first) / 14, "tick") for d in range(1, 15)]
    y_head = b.y
    b.table(cols, n=16, rh=9.6, head_size=7.6, bottom=BOTTOM - 40)
    # small date write-in boxes under each day label
    b.space(3)
    b.callout("If a dose is missed, don't double up unless the leaflet or your pharmacist says to. In a power cut, "
              "insulin and other fridge medicines keep for a time at room temperature: check the leaflet.",
              "Missed doses", "info")
    b.space(2)
    b.lines(2, label="Notes for the pharmacist or GP")


def f_maintenance(b):
    b.form(9, "Home maintenance and services", "Write the date each job was done in the next free box. Most jobs "
           "match the clock changes and the start of winter.", 7, part=(1, 3))
    jobs = [("Test smoke and CO alarms", "Monthly"), ("Replace alarm batteries / units", "Yearly / 10 yrs"),
            ("Boiler or heat pump service", "Yearly"), ("Chimney / flue swept", "Yearly, autumn"),
            ("Gutters and drains cleared", "Autumn"), ("Water tank, pipes lagged", "Autumn"),
            ("Turn stopcock off and on (check it moves)", "6 months"), ("Oil tank and bund checked", "6 months"),
            ("Generator / power station test run", "3 months"), ("Generator service, fuel rotated", "Yearly"),
            ("Fire extinguisher / blanket check", "6 months"), ("Roof, slates, aerial after storms", "After storms"),
            ("Septic tank / well checked (if any)", "Yearly"), ("Sump pump / flood barriers tested", "6 months"),
            ("", ""), ("", "")]
    b.table([("Job", 0.34), ("How often", 0.14)] + [(f"Done", 0.0866, "date") for _ in range(6)],
            fill=[[j, h] + [""] * 6 for j, h in jobs], rh=10.5, bottom=BOTTOM - 22)
    b.space(2)
    b.lines(2, label="Who we use (company, phone) for servicing")

    b.form(9, "Home maintenance and services", "Record every service, repair and callout. Keep receipts and "
           "certificates in the same folder.", 7, part=(2, 3))
    b.heading("Service and repair log")
    b.table([("Date", 0.11, "date"), ("What was done", 0.3), ("By whom", 0.17), ("Cost", 0.09),
             ("Next due", 0.11, "date"), ("Notes / certificate kept", 0.22)], rh=9.0)

    b.form(9, "Home maintenance and services", "Read the meters on the same day each month, and at the start and end "
           "of any outage. Photos of the meters help too.", 7, part=(3, 3))
    b.heading("Meter readings")
    b.table([("Date", 0.11, "date"), ("Time", 0.08), ("Electricity (day)", 0.12, "c"), ("Electricity (night)", 0.12,
                                                                                          "c"),
             ("Gas", 0.11, "c"), ("Water", 0.11, "c"), ("Oil level (cm / %)", 0.12, "c"), ("Notes", 0.23)], rh=8.6)


def f_incident(b):
    b.form(10, "Leak, damage and incident record", "Make people safe first. Then take photos before you clean up, "
           "and fill this in as you go: insurers ask for times and references.", 7, part=(1, 2))
    b.fieldrow([("Date found", 0.3), ("Time", 0.2), ("Found by", 0.5)])
    b.fieldrow([("Where in / around the home", 1.0)])
    b.tickrow("Type", ["Water leak / burst", "Flood", "Storm damage", "Fire / smoke", "Power / electrical",
                       "Break-in", "Other"])
    b.space(1)
    b.heading("What happened")
    b.lines(5)
    b.fieldrow([("Likely cause (if known)", 1.0)])
    b.space(1.5)
    b.heading("What we did straight away")
    b.ticks(["Turned off the water at the stopcock", "Turned off the electricity", "Turned off the gas",
             "Moved people / pets to safety", "Moved valuables and documents", "Put down towels, buckets, sandbags",
             f"Called {b.country.emergency}", "Called the network / supplier"], rh=7.2)
    b.space(1.5)
    b.lines(2, label="Other / times")
    b.space(1.5)
    b.heading("Photos and video", "before clean-up, wide shots then close-ups")
    b.tickrow(None, ["Overall scene", "Damage close-up", "Cause (pipe, roof...)", "Damaged items", "Meter readings"])
    b.fieldrow([("File names / where they're saved", 1.0)])
    b.space(1.5)
    b.heading("Damaged items", "keep damaged items until the insurer says you can throw them out")
    b.table([("Item", 0.3), ("Damage", 0.3), ("Age", 0.1, "c"), ("Value", 0.12), ("Photo", 0.09, "tick"),
             ("Kept", 0.09, "tick")])

    b.form(10, "Leak, damage and incident record", "Log every call: who you spoke to, when, and the reference they "
           "gave. Keep receipts for everything you pay for.", 7, part=(2, 2))
    b.heading("Who we contacted")
    b.table([("Date", 0.11, "date"), ("Time", 0.08), ("Who (insurer, landlord, plumber...)", 0.24),
             ("Spoke to", 0.14), ("Reference / claim no.", 0.17), ("What was agreed", 0.26)], n=9, rh=9.4)
    b.space(2.5)
    b.heading("Costs")
    b.table([("Date", 0.11, "date"), ("Item or service", 0.36), ("Paid to", 0.22), ("Amount", 0.13),
             ("Receipt kept", 0.09, "tick"), ("Claimed", 0.09, "tick")], n=6)
    b.space(2.5)
    b.heading("Follow-up")
    b.table([("To do", 0.56), ("By when", 0.16, "date"), ("Who", 0.18), ("Done", 0.1, "tick")])


def f_outage(b):
    b.form(11, "Power outage log", "Start this when the power goes. Keep fridge and freezer doors shut and read "
           "the thermometer at set times.", 2, part=(1, 2))
    b.fieldrow([("Power went off: date", 0.4), ("Time", 0.2), ("Whole area?  ☐ yes  ☐ just us", 0.4)])
    b.fieldrow([("Reported to", 0.4), ("Reference", 0.3), ("Time", 0.3)])
    b.fieldrow([("Restore estimate given", 0.5), ("Updates from", 0.5)])
    b.fieldrow([("Power back: date", 0.4), ("Time", 0.2), ("Total hours off", 0.4)])
    b.space(2)
    b.callout("Fridge food is safe at 5°C or below. Freezer food with ice crystals can be refrozen. A full freezer "
              "stays frozen about 48 hours if unopened. If in doubt, throw it out.", "Temperatures", "tip")
    b.space(2)
    b.heading("Fridge and freezer temperatures")
    b.table([("Date", 0.12, "date"), ("Time", 0.09), ("Fridge °C", 0.11, "c"), ("Freezer °C", 0.11, "c"),
             ("Doors opened", 0.1, "tick"), ("Notes (what was moved, eaten, cooled)", 0.47)], rh=8.6)

    b.form(11, "Power outage log", "Run generators outdoors only, well away from windows and doors. Note each run "
           "so you can plan fuel and charge.", 2, part=(2, 2))
    b.heading("Generator / power station")
    b.table([("Date", 0.11, "date"), ("Start", 0.08), ("Stop", 0.08), ("Hours", 0.07, "c"),
             ("Fuel added / charge %", 0.15, "c"), ("What it ran", 0.28), ("Notes", 0.23)], n=12, rh=8.6)
    b.space(2.5)
    b.heading("Food thrown out", "for your records and any insurance claim")
    b.table([("Item", 0.36), ("Quantity", 0.14), ("Why (temperature, time)", 0.32), ("Value", 0.18)], n=8)
    b.space(2.5)
    b.heading("Notes", "who checked on whom, what worked, what to buy before next time")
    b.lines(int((BOTTOM - b.y) // RH))


def f_kits(b):
    b.form(12, "Grab bag and kit checks", "One sheet per bag. Write the check date at the top of a column and tick "
           "each item that's there, in date and working.", 10, part=(1, 2))
    b.fieldrow([("Whose bag", 0.4), ("Kept where", 0.6)])
    items = ["Water (3 L) + filter", "Food: 3 days, no-cook", "Headtorch + spare batteries",
             "Power bank (charged) + cables", "Wind-up or battery radio", "First-aid kit",
             "Personal medicines (7 days)", "Copies of documents + contact card", "Cash in small notes and coins",
             "Warm layers, hat, gloves, socks", "Waterproof jacket", "Foil blanket / bivvy bag",
             "Multi-tool or knife", "Whistle", "Hand sanitiser, wipes, toilet roll",
             "Toothbrush, toothpaste, period products", "Spare glasses / contact lenses", "Lighter + ferro rod",
             "Notebook and pencil", "Bin bags", "Spare house and car keys", "Clothes still fit (children)", ""]
    b.table([("Item", 0.44)] + [("Check  __ / __ / __", 0.14, "tick") for _ in range(4)],
            fill=[[i, "", "", "", ""] for i in items], rh=7.5, bottom=BOTTOM - 50)
    b.space(2.5)
    b.heading("Other kits")
    b.table([("Kit", 0.3), ("Kept where", 0.22)] + [("Checked", 0.12, "date") for _ in range(4)],
            fill=[[k, ""] + [""] * 4 for k in ["Car kit", "First-aid kit (home)", "Child / baby bag", "Pet kit"]],
            rh=7.6)

    b.form(12, "Grab bag and kit checks", "Monthly: test alarms and charge power banks. Write what you rotated or "
           "replaced in each month's box.", 10, part=(2, 2), see="See Volumes 0 and 10")
    b.heading("Kit expiry and rotation calendar", "year: ________")
    months = [("January", "Check stores after the holidays. Test alarms."),
              ("February", "Check medicine and first-aid expiry dates."),
              ("March", "Clock change: refill stored water, review the plan, fire drill."),
              ("April", "Quarterly bag check. Children's clothes up a size."),
              ("May", "Charge the power station. Rotate bottled water."),
              ("June", "Eat and replace the oldest tins and meals."),
              ("July", "Quarterly bag check. Sun cream and hats in kits."),
              ("August", "Book boiler service and chimney sweep."),
              ("September", "Order heating fuel. Check torches and radio."),
              ("October", "Clock change: water, plan, fire drill. Car winter kit."),
              ("November", "Quarterly bag check. Gutters cleared, pipes lagged."),
              ("December", "Top up medicines before the holidays.")]
    cols, gap = 3, 4
    cw = (CW - (cols - 1) * gap) / cols
    rows = 4
    bh = (BOTTOM - b.y - (rows - 1) * gap) / rows
    y0 = b.y
    for i, (m, hint) in enumerate(months):
        r, cidx = divmod(i, cols)
        x = M + cidx * (cw + gap)
        y = y0 + r * (bh + gap)
        b.rect(x, y, cw, 6.4, fill=tint(b.accent, 0.16))
        b.text(x + 2.6, y + 4.5, m, 9.4, FB, b.accent)
        hl = wrap(hint, FI, 7.6, cw - 5)
        for k, ln in enumerate(hl[:2]):
            b.text(x + 2.6, y + 10.4 + k * 3.4, ln, 7.6, FI, GREY)
        ly = y + 10.4 + len(hl[:2]) * 3.4 + 6.4
        while ly < y + bh - 2:
            b.line(x + 2.6, ly, x + cw - 2.6, ly, RULE, 0.5)
            ly += 7.6
        b.rect(x, y, cw, bh, stroke=tint(b.accent, 0.7), lw=0.8)
    b.y = BOTTOM


def f_documents(b):
    b.form(13, "Important documents index", "Write where each original and copy is kept. Never write the numbers "
           "themselves here.", 8)
    b.callout("Don't write ID, account or policy numbers, PINs or passwords on this page. If it's lost or seen, "
              "it should only say where things are.", "No numbers", "danger")
    b.space(2.5)
    docs = ["Passports", "Driving licences", "Birth / marriage / civil partnership certificates",
            ("Social security / tax cards" + (f" ({b.country.id_doc} letter)" if b.country.id_doc else "")), "Medical cards, prescriptions, summaries", "Vaccination records",
            "Home insurance policy", "Car and health insurance", "Deeds / mortgage / tenancy agreement",
            "Wills, power of attorney", "Bank and pension contacts", "Vehicle registration (log book)",
            "Photos / video of valuables", "Pet records, microchip details", "School and exam records",
            "Warranties and receipts (big items)", "", "", ""]
    b.table([("Document", 0.29), ("Original kept", 0.19), ("Copy kept (paper / digital)", 0.21),
             ("To replace, contact", 0.19), ("Checked", 0.12, "date")], fill=[[d, "", "", "", ""] for d in docs],
            rh=9.6, bottom=BOTTOM - 12)
    b.space(2.5)
    b.fieldrow([("Digital copies are in (encrypted folder, USB)", 0.65), ("Who else knows", 0.35)])


def f_medical(b, n):
    b.form(14, "Medical information", "Hand this to paramedics or a doctor. Keep one on the fridge and one in the "
           "person's grab bag. Update it when medicines change.", 5, part=(n, 2))
    b.callout("For emergency responders: this sheet was filled in by the household. Check details with the person "
              "if you can.", None, "danger")
    b.space(2)
    b.fieldrow([("Name", 0.6), ("Date of birth", 0.4)], rh=9.5, size=9.4)
    b.fieldrow([("Address", 1.0)], rh=9.5, size=9.4)
    b.fieldrow([("Languages spoken", 0.6), ("Needs an interpreter  ☐", 0.4)])
    b.space(1.5)
    b.heading("Allergies", "medicines, foods, latex, stings")
    y0 = b.y
    b.rect(M, y0, CW, 2 * RH + 2, fill=colors.HexColor("#FBEAE8"))
    b.y += 1
    b.lines(2)
    b.y = y0 + 2 * RH + 2
    b.space(1.5)
    b.heading("Medical conditions")
    b.lines(3)
    b.space(1.5)
    b.heading("Medicines taken regularly")
    b.table([("Medicine", 0.36), ("Dose", 0.2), ("When", 0.2), ("Last taken", 0.24)], n=5, rh=8.4)
    b.space(2)
    left, gap = (CW - 6) / 2, 6

    def col(x, w, items):
        for lab in items:
            b.fieldrow([(lab, 1.0)], x, w)
    y0 = b.y
    b.heading("Contacts", x=M, w=left)
    col(M, left, ["Next of kin", "Phone", "Second contact", "Phone", "GP", "Phone"])
    yl = b.y
    b.y = y0
    b.heading("Other details", x=M + left + gap, w=left)
    col(M + left + gap, left, ["Blood group", "Devices / implants", "Mobility", "Hearing / sight / memory",
                               "Care plan / wishes kept at", "Updated on"])
    b.y = max(yl, b.y)
    b.space(2.5)
    b.tickrow("Copies:", ["On the fridge", "In grab bag", "Photo on phones", "With out-of-area contact"])


def f_notes(b):
    for i in (1, 2):
        b.form(15, "Notes", "Anything else worth writing down: lessons learned, ideas, things to buy, what worked.",
               0, part=(i, 2), see="Ready at Home")
        if i == 1:
            b.lines(int((BOTTOM - b.y) // RH))
        else:
            b.grid(BOTTOM - b.y, label="Sketches and plans")


# ---------------------------------------------------------------------------------------------- build
TITLES = {0: ("Using this workbook", "How it works, keeping it safe, review record"),
          1: ("Household plan", "People, pets, meeting points, who does what"),
          2: ("Emergency contacts", "National numbers, services, family and neighbours"),
          3: ("Home map", "Floor-plan sketch, shut-offs and key places"),
          4: ("Fire escape plan", "Floor plans, two ways out, practice log"),
          5: ("Neighbour check-in register", "Who to check on, their needs, check-in log"),
          6: ("Pantry and stock inventory", "52 rows: quantity, minimum, best-before"),
          7: ("Water", "Stored-water log and daily use in an outage"),
          8: ("Medicines and prescriptions", "Repeats, refill dates, 14-day dose chart"),
          9: ("Home maintenance and services", "Regular jobs, service log, meter readings"),
          10: ("Leak, damage and incident record", "Times, photos, references and costs for insurers"),
          11: ("Power outage log", "Times, temperatures, generator runs, food lost"),
          12: ("Grab bag and kit checks", "Bag checklist and a 12-month rotation calendar"),
          13: ("Important documents index", "Where originals and copies are kept"),
          14: ("Medical information", "One sheet per person, for responders"),
          15: ("Notes", "Ruled and squared pages")}


def draw_contents(b, toc):
    """Overlay the contents list on page 1 (drawn last on a fresh canvas page is not possible, so we pre-compute)."""


def build(country="ie", base=None):
    cc = country.lower()
    C = Country(cc)
    od = out_dir(cc, base)
    os.makedirs(od, exist_ok=True)
    path = os.path.join(od, FILE)
    # pass 1: find page numbers; pass 2: draw with the contents filled in on the cover
    toc = None
    for _ in range(2):
        b = Book(path, C)
        cover(b)
        if toc:
            contents(b, toc)
        how_to(b)
        f_household(b); f_contacts(b); f_home_map(b); f_fire(b); f_neighbours(b); f_pantry(b); f_water(b)
        f_medicines(b); f_maintenance(b); f_incident(b); f_outage(b); f_kits(b); f_documents(b)
        f_medical(b, 1); f_medical(b, 2); f_notes(b)
        toc = b.toc
        b.finish()
    from pypdf import PdfReader
    n = len(PdfReader(path).pages)
    print(f"built {path} ({n} pages)")
    return path


def contents(b, toc):
    b.accent = VOLCOL[0]
    y = b.toc_y
    seen = []
    for num, title, page in toc:
        if num in seen:
            continue
        seen.append(num)
    entries = [(num, page) for num, _, page in toc]
    first = {}
    for num, page in entries:
        first.setdefault(num, page)
    half = (CW - 8) / 2
    nums = sorted(first)
    per = (len(nums) + 1) // 2
    rh = (BOTTOM - y - 2) / per
    rh = min(rh, 13.5)
    for i, num in enumerate(nums):
        col, r = divmod(i, per)
        x = M + col * (half + 8)
        yy = y + r * rh
        t, s = TITLES[num]
        b.c.setFillColor(tint(b.accent, 0.12)); b.c.setStrokeColor(tint(b.accent, 0.5))
        lab = "i" if num == 0 else str(num)
        b.rect(x, yy + 0.6, 7, 7, fill=tint(VOLCOL[0], 0.12), r=1)
        b.text(x + 3.5, yy + 5.4, lab, 8.6, FB, VOLCOL[0], "c")
        b.text(x + 9.5, yy + 3.9, t, 9.2, FB, INK)
        b.text(x + 9.5, yy + 7.5, s, 7.6, F, GREY)
        b.text(x + half, yy + 3.9, str(first[num]), 9.2, FB, INK, "r")
        b.line(x + 9.5 + stringWidth(t, FB, 9.2) / mm + 2, yy + 4.0, x + half - 6, yy + 4.0, FAINT, 0.5, (1, 2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--country", default="ie", help="country code (default ie)")
    ap.add_argument("--out", default=None, help="base output folder (default $RAH_OUT or ./out); a <cc> subfolder "
                                                "is added")
    a = ap.parse_args()
    build(a.country, a.out)
