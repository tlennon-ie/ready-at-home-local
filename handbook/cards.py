"""Printable one-page A4 cards (fridge / noticeboard / grab bag).

Builds into $RAH_OUT/<cc>/ (default ./out/ie/; national numbers and names come from the country pack):
    RAH-Card-CPR.pdf, RAH-Card-Choking.pdf, RAH-Card-Recovery-Position.pdf, RAH-Card-Household-Plan.pdf

Content follows Volume 5 (First Aid) and Volume 0 (Start Here). Each card must stay on exactly one page:
build() raises if one spills over.

usage: python cards.py [--country cc]      (or: python build_all.py [--country cc] cards)
"""
import io
import os
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                KeepTogether)

import series as S
from series import C

OUT = os.environ.get("RAH_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"))

PW, PH = S.PW, S.PH
M = 14 * mm                 # card margins (a little tighter than the handbooks)
CW = PW - 2 * M
HEAD_H = 34 * mm            # coloured title band
FOOT_H = 16 * mm
FIRST_AID = colors.HexColor([s for s in S.SERIES if s[0] == 5][0][3])
START = colors.HexColor([s for s in S.SERIES if s[0] == 0][0][3])
PALE = colors.HexColor("#F5F7F6")
LINE = colors.HexColor("#C9D3CD")


def styles(accent, k=1.0):
    """Card styles. k scales type and spacing so each card can be fitted to fill exactly one page."""
    ss = S.make_styles(accent)

    def st(name, parent, size, lead, **kw):
        for a in ("spaceAfter", "spaceBefore"):
            if a in kw:
                kw[a] *= k
        return ParagraphStyle(name, parent=parent, fontSize=size * k, leading=lead * k, **kw)
    ss["lead"] = st("lead", ss["body"], 12, 16, spaceAfter=6)
    ss["step"] = st("step", ss["body"], 11.4, 15, leftIndent=20 * k, bulletIndent=0, spaceAfter=4.5,
                    bulletFontName="DejaVu-Bold", bulletColor=accent, bulletFontSize=11.4 * k)
    ss["bul"] = st("bul", ss["step"], 10.6, 13.8, leftIndent=15 * k, spaceAfter=3, bulletFontSize=10.6 * k)
    ss["sec"] = st("sec", ss["h2"], 14, 17, spaceBefore=6, spaceAfter=5)
    ss["boxt"] = st("boxt", ss["h3"], 11.5, 14, spaceBefore=0, spaceAfter=3)
    ss["boxb"] = st("boxb", ss["body"], 10.4, 13.6, spaceAfter=2)
    ss["capb"] = st("capb", ss["cap2"], 9.4, 11.8, textColor=S.INK)
    ss["kvl"] = st("kvl", ss["cell"], 10, 12.5)
    ss["tcell"] = st("tcell", ss["cell"], 9.4, 11.8)
    ss["tcellw"] = ParagraphStyle("tcellw", parent=ss["tcell"], fontName="DejaVu-Bold", textColor=colors.white)
    ss["k"] = k
    return ss


# ------------------------------------------------------------------ building blocks
def steps(items, ss, style="step"):
    return [Paragraph(t, ss[style], bulletText=f"{n}.") for n, t in enumerate(items, 1)]


def bullets(items, ss):
    return [Paragraph(t, ss["bul"], bulletText="•") for t in items]


def box(flows, kind="info", width=CW, pad=9):
    bg, bd = S.KINDS[kind]
    t = Table([[flows]], colWidths=[width])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)),
                           ("BOX", (0, 0), (-1, -1), 1.2, colors.HexColor(bd)),
                           ("LEFTPADDING", (0, 0), (-1, -1), pad + 2), ("RIGHTPADDING", (0, 0), (-1, -1), pad + 2),
                           ("TOPPADDING", (0, 0), (-1, -1), pad - 2), ("BOTTOMPADDING", (0, 0), (-1, -1), pad)]))
    return t


SIGN_TITLE = {"warn": "#8A5A00", "tip": "#2E6B3E", "info": "#2F5E86", "danger": "#B3261E"}


def signs(title, items, ss, kind="warn"):
    """'Signs to look for' panel."""
    head = Paragraph(title, ParagraphStyle("st", parent=ss["boxt"], textColor=colors.HexColor(SIGN_TITLE[kind])))
    return box([head] + bullets(items, ss), kind)


def side(name, flows, ss, frac=0.40, maxh=80, width=CW):
    iw = width * frac
    t = Table([[S.img(name, iw - 8, maxh * mm), flows]], colWidths=[iw, width - iw])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), 10), ("RIGHTPADDING", (1, 0), (1, 0), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


def imgrow(pics, ss, maxh=52, width=CW):
    n = len(pics)
    cw = width / n
    cells = [[S.img(nm, cw - 12, maxh * mm) for nm, _ in pics],
             [Paragraph(lab, ss["capb"]) for _, lab in pics]]
    t = Table(cells, colWidths=[cw] * n)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, 0), "BOTTOM"), ("VALIGN", (0, 1), (-1, 1), "TOP"),
                           ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                           ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def kv(labels, ss, width=CW, lab_frac=0.42, pad=8):
    rows = [[Paragraph(f"<b>{lab}</b>", ss["kvl"]), ""] for lab in labels]
    t = Table(rows, colWidths=[width * lab_frac, width * (1 - lab_frac)])
    t.setStyle(TableStyle([("LINEBELOW", (1, 0), (1, -1), 0.6, colors.HexColor("#9AA5A0")),
                           ("VALIGN", (0, 0), (-1, -1), "BOTTOM"), ("LEFTPADDING", (0, 0), (-1, -1), 2),
                           ("TOPPADDING", (0, 0), (-1, -1), pad), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t


def two_col(left, right, gap=14):
    w = (CW - gap) / 2
    t = Table([[left, right]], colWidths=[w + gap / 2, w + gap / 2])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (0, 0), gap / 2), ("LEFTPADDING", (1, 0), (1, 0), gap / 2),
                           ("RIGHTPADDING", (1, 0), (1, 0), 0),
                           ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    return t


# ------------------------------------------------------------------ page furniture
def page_painter(accent, kicker, title, sub, source):
    def paint(c, doc):
        c.saveState()
        # title band
        c.setFillColor(accent); c.rect(0, PH - HEAD_H, PW, HEAD_H, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#F2D58A")); c.setFont("DejaVu-Bold", 9)
        c.drawString(M, PH - 10 * mm, f"{S.SERIES_NAME}  ·  {kicker}")
        c.setFillColor(colors.white); c.setFont("DejaVu-Bold", 27)
        c.drawString(M, PH - 21 * mm, title)
        c.setFont("DejaVu", 11.5); c.setFillColor(colors.Color(1, 1, 1, 0.9))
        c.drawString(M, PH - 28.5 * mm, sub)
        # 112 / 999 panel
        bw, bh = 56 * mm, 24 * mm
        bx, by = PW - M - bw, PH - HEAD_H + (HEAD_H - bh) / 2
        c.setFillColor(colors.white); c.roundRect(bx, by, bw, bh, 6, stroke=0, fill=1)
        c.setFillColor(S.RED); c.setFont("DejaVu-Bold", 8.5)
        c.drawCentredString(bx + bw / 2, by + bh - 6.5 * mm, "EMERGENCY")
        c.setFont("DejaVu-Bold", 25)
        c.drawCentredString(bx + bw / 2, by + 8.3 * mm, f"{C('emergency.numbers')}")
        c.setFillColor(S.INK); c.setFont("DejaVu", 7.4)
        c.drawCentredString(bx + bw / 2, by + 3.2 * mm, C('emergency.card_sub'))
        # footer
        c.setStrokeColor(LINE); c.setLineWidth(0.6); c.line(M, FOOT_H - 2 * mm, PW - M, FOOT_H - 2 * mm)
        c.setFillColor(S.INK); c.setFont("DejaVu-Bold", 8)
        c.drawString(M, FOOT_H - 6.5 * mm, "readyathome.info")
        x = M + c.stringWidth("readyathome.info", "DejaVu-Bold", 8) + 3 * mm
        c.setFont("DejaVu", 7.6); c.setFillColor(colors.HexColor("#4A524E"))
        c.drawString(x, FOOT_H - 6.5 * mm, source)
        c.drawString(M, FOOT_H - 10.5 * mm, f"{S.EDITION} · {S.LICENCE}")
        c.restoreState()
    return paint


def _render(target, accent, kicker, title, sub, source, story):
    doc = BaseDocTemplate(target, pagesize=(PW, PH), leftMargin=M, rightMargin=M,
                          topMargin=HEAD_H + 6 * mm, bottomMargin=FOOT_H + 2 * mm,
                          title=f"{S.SERIES_NAME}: {title}", author="Ready at Home series", subject=sub)
    frame = Frame(M, FOOT_H + 2 * mm, CW, PH - HEAD_H - FOOT_H - 8 * mm, id="f",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("card", frames=[frame], onPage=page_painter(accent, kicker, title, sub,
                                                                                    source))])
    doc.build(story)
    return doc.page


def build(card):
    """Render the card at the largest type scale that still fits on one page, then write it."""
    for k in [1.30 - 0.025 * i for i in range(17)]:  # 1.30 down to 0.90
        fn, accent, kicker, title, sub, source, story = card(k)
        if _render(io.BytesIO(), accent, kicker, title, sub, source, story) == 1:
            break
    else:
        raise SystemExit(f"{fn} doesn't fit on one page even at scale {k:.2f}")
    path = os.path.join(OUT, fn)
    _render(path, accent, kicker, title, sub, source, card(k)[-1])
    from pypdf import PdfReader
    n = len(PdfReader(path).pages)
    if n != 1:
        raise SystemExit(f"{fn} runs to {n} pages; it must fit on one")
    print(f"built {path} (scale {k:.3f})")
    return path


FA_SOURCE = "From Volume 5: First Aid. A reminder of what you'd learn on a first-aid course, not a replacement for one."


# ------------------------------------------------------------------ cards
def card_cpr(k=1.0):
    ss = styles(FIRST_AID, k)
    story = [
        signs("Signs to look for: start CPR when someone", [
            "<b>doesn't respond</b> when you speak loudly and tap their shoulders, <b>and</b>",
            "<b>isn't breathing normally</b>. Occasional gasps are a reflex, not normal breathing."], ss, "warn"),
        Spacer(1, 6 * k),
        Paragraph("Starting quickly gives the best possible chance, and you can't make things worse by trying. "
                  "The call-taker will count with you.", ss["lead"]),
        side("fa-cpr", steps([
            f"Call <b>{C('emergency.numbers')}</b> and put the phone on speaker. Ask someone to bring a defibrillator (AED).",
            "Kneel beside them. Heel of one hand in the <b>centre of the chest</b>, other hand on top, fingers "
            "linked.",
            "Arms straight, shoulders over your hands.",
            "Press down firmly, <b>5-6 cm</b>, then let the chest come fully back up.",
            "Keep a steady pace of <b>100-120 a minute</b>: the beat of 'Staying Alive'.",
            "Trained and willing? Give 2 rescue breaths after every 30 presses. If not, keep pressing. Both help.",
            "Keep going until the AED is ready, help takes over, or they start breathing normally."], ss),
             ss, frac=0.40, maxh=70 * k),
        Spacer(1, 8 * k),
        side("fa-aed", [
            Paragraph("Using a defibrillator (AED)", ss["boxt"]),
            Paragraph("AEDs are made for anyone to use. Open the lid or press the green button and it talks you "
                      "through each step.", ss["boxb"])] + bullets([
                "Stick the pads on bare skin, exactly where the pictures show.",
                "Nobody touches the person when it says 'analysing' or 'shock'.",
                "Start pressing again as soon as it tells you to."], ss), ss, frac=0.32, maxh=46 * k),
        Spacer(1, 8 * k),
        box([Paragraph("Children and babies", ss["boxt"]),
             Paragraph("Begin with <b>5 rescue breaths</b>, then 30 presses to 2 breaths. Press about "
                       "<b>one-third of the chest's depth</b>: one or two hands for a child; for a baby under 1, "
                       "hands around the chest with both thumbs on the centre (your mouth over the baby's mouth and "
                       "nose for breaths). On your own? Call on speaker and start straight away.", ss["boxb"])],
            "info"),
    ]
    return ("RAH-Card-CPR.pdf", FIRST_AID, "FIRST AID CARD", "CPR", "Hands-only or with breaths: what to do, "
                 "step by step", FA_SOURCE, story)


def card_choking(k=1.0):
    ss = styles(FIRST_AID, k)
    story = [
        signs("Signs to look for", [
            "Clutching at the throat, often during a meal.",
            "Can't speak, cough or breathe, or only a faint, weak cough.",
            "Lips or face may turn blue or grey."], ss, "warn"),
        Spacer(1, 7 * k),
        Paragraph("Adults and children over 1 year", ss["sec"]),
    ] + steps([
        "<b>Can they cough?</b> Encourage them to keep coughing. Stay with them.",
        "<b>Coughing isn't clearing it?</b> Lean them well forward. Give up to <b>5 firm back blows</b> between the "
        "shoulder blades with the heel of your hand.",
        "<b>Still stuck?</b> Give up to <b>5 abdominal thrusts</b>: stand behind, fist just above the belly button, "
        "pull sharply in and up. Keep alternating 5 back blows and 5 thrusts.",
        f"<b>If it doesn't clear</b>, call <b>{C('emergency.numbers')}</b> and keep going. If they stop responding, lower them "
        "gently to the floor and start CPR."], ss) + [
        Spacer(1, 2 * k),
        imgrow([("fa-backblows", "Back blows: lean them forward, heel of hand between the shoulder blades."),
                ("fa-thrusts", "Abdominal thrusts: fist above the belly button, pull in and up.")], ss, maxh=56 * k),
        Spacer(1, 4 * k),
        KeepTogether([Paragraph("Babies under 1 year", ss["boxt"]),
            imgrow([("fa-baby", "Back blows: face down along your forearm, head low, jaw supported."),
                    ("fa-baby-thrusts", "Chest thrusts: face up, head low, two fingers on the centre of the chest.")],
                   ss, maxh=34 * k)] + steps([
            "Lay the baby face down along your forearm, head lower than the body, supporting the jaw.",
            "Give up to 5 back blows with the heel of your hand.",
            "Turn them face up, head still low. Give up to 5 chest thrusts: two fingertips on the centre of the "
            "chest, pressing down sharply by about a third of its depth.",
            f"Never use abdominal thrusts on a baby. Keep repeating; call {C('emergency.short')} if it doesn't clear."], ss, "bul")),
        Spacer(1, 6 * k),
        box([Paragraph("Afterwards: anyone who has had abdominal or chest thrusts should be checked by a doctor, "
                       "even if they feel fine.", ss["boxb"])], "info", pad=7 * k),
    ]
    return ("RAH-Card-Choking.pdf", FIRST_AID, "FIRST AID CARD", "Choking", "Back blows and thrusts for "
                 "adults, children and babies", FA_SOURCE, story)


def card_recovery(k=1.0):
    ss = styles(FIRST_AID, k)
    story = [
        signs("Signs to look for: use the recovery position when someone", [
            "<b>doesn't respond</b> to your voice or a tap on the shoulders, <b>but</b>",
            "<b>is breathing normally</b>."], ss, "tip"),
        Spacer(1, 6 * k),
        Paragraph("Lying on their side keeps the airway clear and lets fluid drain from the mouth. Call "
                  f"<b>{C('emergency.numbers')}</b>, or ask someone else to.", ss["lead"]),
        imgrow([("fa-airway", "1. Open the airway: hand on the forehead, two fingers lifting the chin."),
                ("fa-roll", "2. Far arm across, far knee up, roll them towards you."),
                ("fa-recovery", "3. On their side: top knee bent, head tilted back, hand under cheek.")],
               ss, maxh=42 * k),
        Spacer(1, 6 * k),
    ] + steps([
        "Kneel beside them. Take off glasses and remove bulky items from pockets.",
        "Place the arm nearest you out at a right angle, elbow bent, palm up.",
        "Bring the far arm across their chest. Hold the back of that hand against their cheek.",
        "With your other hand, pull up the far knee so the foot is flat on the floor.",
        "Keeping their hand at their cheek, pull on the knee to roll them towards you onto their side.",
        "Bend the top leg so hip and knee are at right angles. Tilt the head back slightly to keep the airway open.",
        "Stay with them and keep checking their breathing until help arrives."], ss) + [
        Spacer(1, 6 * k),
        box([Paragraph("If their breathing stops being normal", ss["boxt"]),
             Paragraph(f"Roll them onto their back, call {C('emergency.short')} if nobody has, and start CPR.", ss["boxb"])], "warn",
            pad=7 * k),
        Spacer(1, 6 * k),
        box([Paragraph("If you think they've hurt their neck or back", ss["boxt"]),
             Paragraph("Only move them if you need to, for example to keep the airway clear or to get them away "
                       "from danger. Support the head in line with the body as you roll them.", ss["boxb"])],
            "info", pad=7 * k),
    ]
    return ("RAH-Card-Recovery-Position.pdf", FIRST_AID, "FIRST AID CARD", "Recovery position",
                 "For someone who doesn't respond but is breathing", FA_SOURCE, story)


def card_household(k=1.0):
    ss = styles(START, k)
    ss["kvl"] = ParagraphStyle("kvl2", parent=ss["kvl"], fontSize=9.4, leading=11.6)
    half = (CW - 14) / 2

    # national numbers from the country pack (rows.household_card; blank number = write-in line)
    rows = [[S.FillLine() if (ri and ci == 1 and c == "") else c for ci, c in enumerate(r)]
            for ri, r in enumerate(S.CROWS("household_card"))]
    data = [[Paragraph(c, ss["tcellw"] if i == 0 else ss["tcell"]) if isinstance(c, str) else c for c in r]
            for i, r in enumerate(rows)]
    nums = Table(data, colWidths=[half * 0.62, half * 0.38])
    nums.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.4, LINE), ("BACKGROUND", (0, 0), (-1, 0), START),
                              ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                              ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
                              ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]))

    left = [Paragraph("Useful numbers", ss["sec"]), nums]
    right = [Paragraph("Our own numbers", ss["sec"]),
             kv([C("health.gp"), S.cap(C("health.ooh_doctor")), "Pharmacy", "Neighbour", "Neighbour", "Out-of-area contact"], ss,
                half, 0.46, pad=8.6 * k)]

    story = [
        box([Paragraph(f"When you call {C('emergency.numbers')}, read this out", ss["boxt"]),
             kv(["Our address", S.C("address.code"), "Directions / landmark"], ss, CW - 22, 0.30, pad=9 * k)],
            "danger", pad=8 * k),
        Spacer(1, 2 * k),
        two_col(left, right),
        Paragraph("Meeting points", ss["sec"]),
        kv(["1. Just outside the house (fire)", "2. In our area (can't get home)", "3. Out of area (evacuation)"],
           ss, CW, 0.36, pad=8.6 * k),
        Paragraph("Where things are in our home", ss["sec"]),
        two_col(kv(["Water stopcock", "Gas shut-off valve", "Fuse board", S.C("home.fuel_shutoff_short")],
                   ss, half, 0.50, pad=8.6 * k),
                kv(["Torches & batteries", "First-aid kit", "Grab bags", "Spare keys"], ss, half, 0.46, pad=8.6 * k)),
        Paragraph("People who need extra help", ss["sec"]),
        kv(["Medicines, allergies, equipment", "Babies, children, pets", "Neighbours we check on"], ss, CW, 0.36,
           pad=8.6 * k),
        Spacer(1, 7 * k),
        box([Paragraph("Fill this in by hand and put it where everyone can see it: on the fridge or inside a "
                       "cupboard door. Keep a copy in each grab bag and a photo on every phone.", ss["boxb"])],
            "tip", pad=7 * k),
    ]
    return ("RAH-Card-Household-Plan.pdf", START, "HOUSEHOLD CARD", "Our emergency plan",
                 "Numbers, meeting points and where things are", "From Volume 0: Start Here. The full plan, with "
                 "people, contacts and special needs, is in Volume 0.", story)


CARDS = [card_cpr, card_choking, card_recovery, card_household]


def build_all():
    os.makedirs(OUT, exist_ok=True)
    return [build(f) for f in CARDS]


if __name__ == "__main__":
    import sys
    args = sys.argv[1:]
    # python cards.py [--country cc]  ->  $RAH_OUT/<cc>/ (default ie; $RAH_OUT defaults to ./out), like build_all.py
    cc = args[args.index("--country") + 1].lower() if "--country" in args else "ie"
    S.set_country(cc)
    OUT = os.path.join(OUT, cc)
    os.makedirs(OUT, exist_ok=True)
    build_all()
    S.check_missing(" (cards)")
    if S.MISSING:
        print("MISSING IMAGES:", " ".join(sorted(S.MISSING)))
