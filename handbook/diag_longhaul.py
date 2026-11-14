"""Figure builders for Volume 16 (The Long Haul). Built on diag2's helpers; diag2 itself is not changed.

Every builder returns a Drawing at the PDF column width with a phone-width version attached (G.set_narrow), like the
builders in diag2.
"""
from reportlab.graphics.shapes import Drawing, Rect, Line
from reportlab.lib import colors
import diag2 as G

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# ------------------------------------------------------------------ flow: a chain of boxes joined by arrows
def flow(steps, W, accent, size=7.6, _narrow=False):
    """steps: list of (title, text, colour or None, icon or None), drawn left to right with arrows between.
    On phones the chain runs top to bottom."""
    if _narrow:
        return _flow_narrow(steps, W, accent)
    n = len(steps)
    gap = 16
    bw = (W - gap * (n - 1)) / n
    lead = size * 1.27
    tls = [G.wr(t, 8.6, bw - 12, G.FB) for t, _, _, _ in steps]
    bls = [G.wr(b, size, bw - 14) for _, b, _, _ in steps]
    any_ic = any(ic for *_, ic in steps)
    th = max(len(t) for t in tls) * 10.5 + 12
    H = th + (40 if any_ic else 6) + max(len(b) for b in bls) * lead + 10
    d = Drawing(W, H)
    for i, (t, body, col, ic) in enumerate(steps):
        col = G.C(col) if col else accent
        x = i * (bw + gap)
        G.box(d, x + 0.6, 0.6, bw - 1.2, H - 1.2, fill=colors.white, stroke=col, sw=1.3)
        d.add(Rect(x, H - th, bw, th, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(x, H - th, bw, 7, fillColor=col, strokeColor=None))
        G.vlines(d, x + bw / 2, H - th / 2, tls[i], 8.6, G.FB, colors.white, "middle", 10.5)
        y = H - th - 6
        if any_ic:
            if ic:
                G.icon(d, ic, x + bw / 2 - 15, y - 32, None, 0.75)
            y -= 40
        y -= size * 0.4
        for ln in bls[i]:
            G.txt(d, x + 7, y, ln, size)
            y -= lead
        if i < n - 1:
            G.arrow(d, x + bw + 2, H - th / 2, x + bw + gap - 2, H - th / 2, col=G.INK, head=5)
    return G.set_narrow(d, None if W <= G.NW * 1.5 else _flow_narrow(steps, G.NW, accent))


def _flow_narrow(steps, W, accent):
    parts = []
    lead = G.NB * 1.28
    for i, (t, body, col, ic) in enumerate(steps):
        col = G.C(col) if col else accent
        tl = G.wr(t, G.NT, W - 20, G.FB)
        bl = G.wr(body, G.NB, W - (56 if ic else 20))
        th = len(tl) * 12 + 10
        h = th + max(len(bl) * lead + 10, 44 if ic else 0)
        p = Drawing(W, h)
        G.box(p, 0.6, 0.6, W - 1.2, h - 1.2, fill=colors.white, stroke=col, sw=1.3)
        p.add(Rect(0, h - th, W, th, rx=6, ry=6, fillColor=col, strokeColor=None))
        p.add(Rect(0, h - th, W, 6, fillColor=col, strokeColor=None))
        G.vlines(p, 10, h - th / 2, tl, G.NT, G.FB, colors.white, "start", 12)
        y = h - th - 4 - G.NB * 0.8
        for ln in bl:
            G.txt(p, 10, y, ln, G.NB)
            y -= lead
        if ic:
            G.icon(p, ic, W - 42, h - th - 40, None, 0.8)
        parts.append(p)
        if i < len(steps) - 1:
            a = Drawing(W, 16)
            G.arrow(a, W / 2, 15, W / 2, 1, col=G.INK, head=5)
            parts.append(a)
    return G.stack(parts, W, 2)


# ------------------------------------------------------------------ gantt: rows of month bars
def gantt(rows, W, legend=None, label_w=None, _narrow=False):
    """rows: list of (label, [(from_month, to_month, colour, text or ''), ...]); months 1-12, inclusive; a span
    whose end is before its start wraps round the new year. legend: list of (colour, text)."""
    if _narrow:
        return _gantt_narrow(rows, W, legend)
    fs = 7.8
    lw = label_w or (max(G.tw(r[0], fs, G.FB) for r in rows) * G.SL + 12)
    cw = (W - lw) / 12
    rh, bh = 19, 13
    leg_h = 18 if legend else 0
    H = 16 + len(rows) * rh + leg_h + 2
    d = Drawing(W, H)
    top = H - 16
    for m in range(12):
        x = lw + m * cw
        if m % 2 == 0:
            d.add(Rect(x, leg_h, cw, top - leg_h, fillColor=G.PALE, strokeColor=None))
        G.txt(d, x + cw / 2, top + 4, MONTHS[m], 7.2, G.FB, G.GREY, "middle")
    for i, (lab, spans) in enumerate(rows):
        y = top - (i + 1) * rh + (rh - bh) / 2
        G.vlines(d, lw - 6, y + bh / 2, [lab], fs, G.FB, G.INK, "end")
        lanes = max((s[4] for s in spans if len(s) > 4), default=0) + 1
        lh = bh / lanes
        for a, b, col, t, *lane in spans:
            ly = y + bh - (lane[0] + 1 if lane else 1) * lh
            segs = [(a, b)] if b >= a else [(a, 12), (1, b)]
            for sa, sb in segs:
                x0, x1 = lw + (sa - 1) * cw + 1, lw + sb * cw - 1
                d.add(Rect(x0, ly + 0.5, x1 - x0, lh - 1, rx=2.5, ry=2.5, fillColor=G.C(col), strokeColor=None))
                if t and lanes == 1 and G.tw(t, 6.8, G.FB) * G.SL + 6 < x1 - x0:
                    G.txt(d, x0 + 4, y + bh / 2 - 2.4, t, 6.8, G.FB, colors.white)
                t = "" if len(segs) > 1 else t
        d.add(Line(lw, y - (rh - bh) / 2, W, y - (rh - bh) / 2, strokeColor=G.SILVER, strokeWidth=0.3))
    if legend:
        x = lw
        for col, t in legend:
            d.add(Rect(x, 3, 14, 9, rx=2, ry=2, fillColor=G.C(col), strokeColor=None))
            G.txt(d, x + 19, 4.5, t, 7.6)
            x += 30 + G.tw(t, 7.6) * G.SL
    return G.set_narrow(d, None if W <= G.NW * 1.5 else _gantt_narrow(rows, G.NW, legend))


def _gantt_narrow(rows, W, legend):
    """phone version: label on its own line above a 12-month strip"""
    lead = 12
    rh = lead + 16
    leg = []
    if legend:
        leg = [G.wr(t, G.NB, W - 24) for _, t in legend]
    leg_h = sum(len(l) for l in leg) * (G.NB * 1.3) + 6 * len(leg)
    H = 14 + len(rows) * rh + leg_h + 4
    d = Drawing(W, H)
    cw = W / 12
    top = H - 14
    for m in range(12):
        if m % 2 == 0:
            d.add(Rect(m * cw, leg_h + 2, cw, top - leg_h - 2, fillColor=G.PALE, strokeColor=None))
        G.txt(d, m * cw + cw / 2, top + 3, MONTHS[m][0], 8, G.FB, G.GREY, "middle")
    for i, (lab, spans) in enumerate(rows):
        yt = top - i * rh
        G.txt(d, 2, yt - 10, lab, G.NB, G.FB, G.INK)
        y = yt - rh + 2
        lanes = max((s[4] for s in spans if len(s) > 4), default=0) + 1
        lh = 11 / lanes
        for a, b, col, _, *lane in spans:
            ly = y + 11 - (lane[0] + 1 if lane else 1) * lh
            segs = [(a, b)] if b >= a else [(a, 12), (1, b)]
            for sa, sb in segs:
                x0, x1 = (sa - 1) * cw + 1, sb * cw - 1
                d.add(Rect(x0, ly + 0.5, x1 - x0, lh - 1, rx=2.5, ry=2.5, fillColor=G.C(col), strokeColor=None))
    y = leg_h
    for (col, _), ls in zip(legend or [], leg):
        d.add(Rect(0, y - 10, 14, 9, rx=2, ry=2, fillColor=G.C(col), strokeColor=None))
        for ln in ls:
            G.txt(d, 20, y - 9, ln, G.NB)
            y -= G.NB * 1.3
        y -= 6
    return d


# ------------------------------------------------------------------ solar sizing: chain + daily energy bars
def solar_sizing(chain, bars_rows, W, accent, unit=" kWh", maxv=None, note=None):
    """chain: flow() steps (sun -> panels -> battery -> loads); bars_rows: G.bars rows (label, value, colour)."""
    top = flow(chain, W, accent)
    bars = G.bars(bars_rows, W, unit=unit, maxv=maxv, fmt="{:.1f}")
    parts = [top, bars]
    if note:
        parts.append(G.text_block([(note, G.FB, accent)], W, 8.2))
    d = G.stack(parts, W, 14)
    nparts = [G.narrow_of(top) or top, G.narrow_of(bars) or bars]
    if note:
        nparts.append(G.text_block([(note, G.FB, accent)], G.NW, G.NB))
    return G.set_narrow(d, G.stack(nparts, G.NW, 12))
