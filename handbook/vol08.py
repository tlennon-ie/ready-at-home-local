from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, Polygon, PolyLine

A = colors.HexColor("#C0561C")
VOL = dict(num=8, file="RAH-08-Fire-Safety-and-Security.pdf",
           cover_lines=["Smoke, heat and carbon monoxide alarms: where and how many",
                        "A family escape plan you've actually practised",
                        "Extinguishers, chip pan fires, batteries and home security"])


ALARMS = [("#B3261E", "S", "Smoke alarm: hall, landing, living room, bedrooms. Ideally interlinked so all sound "
           "together."),
          ("#D9A441", "H", "Heat alarm in the kitchen (smoke alarms there go off with toast)."),
          ("#4D5A63", "CO", "Carbon monoxide alarm in every room with a fuel-burning appliance (boiler, stove, open "
           "fire), and near bedrooms.")]


def _alarm(d, x, y, col, lab, r=7):
    d.add(Circle(x, y, r, fillColor=colors.HexColor(col), strokeColor=G.INK))
    G.txt(d, x, y - r * 0.36, lab, r * 0.86, G.FB, colors.white, "middle")


def _house(w):
    """a two-storey cross-section, 300 wide"""
    d = Drawing(w, 216)
    x0 = (w - 300) / 2
    d.add(Polygon([x0, 154, x0 + 150, 212, x0 + 300, 154], fillColor=colors.HexColor("#E2E5E8"), strokeColor=G.INK))
    d.add(Rect(x0, 4, 300, 150, fillColor=colors.HexColor("#F7F8F9"), strokeColor=G.INK))
    d.add(Rect(x0 + 130, 4, 40, 150, fillColor=colors.HexColor("#ECE7DD"), strokeColor=G.INK))
    d.add(Line(x0, 79, x0 + 300, 79, strokeColor=G.INK, strokeWidth=2))
    for lab, x, y in [("Bedroom", 65, 112), ("Bedroom", 235, 112), ("Living room", 65, 37), ("Kitchen", 235, 37)]:
        G.txt(d, x0 + x, y, lab, 8.5, G.F, G.GREY, "middle")
    G.txt(d, x0 + 150, 112, "Landing", 6.8, G.F, G.GREY, "middle")
    G.txt(d, x0 + 150, 37, "Hall", 6.8, G.F, G.GREY, "middle")
    for x, y, i in [(150, 140, 0), (150, 65, 0), (65, 65, 0), (235, 140, 0), (65, 140, 2), (220, 65, 2), (250, 65, 1)]:
        c, l, _ = ALARMS[i]
        _alarm(d, x0 + x, y, c, l)
    return d


def _alarm_key(w, size):
    lead = size * 1.25
    rows = [(c, l, G.wr(t, size, w - 28)) for c, l, t in ALARMS]
    H = sum(len(r[2]) * lead for r in rows) + 14 * (len(rows) - 1) + 4
    d = Drawing(w, H)
    y = H - size * 0.8 - 2
    for c, l, ls in rows:
        _alarm(d, 9, y + size * 0.36, c, l, 9)
        for ln in ls:
            G.txt(d, 26, y, ln, size)
            y -= lead
        y -= 14
    return d


def alarm_house(W, narrow=False):
    if narrow:
        return G.stack([_house(W), _alarm_key(W, G.NB)], W, 12)
    d = G.side_by_side(_house(310), _alarm_key(W - 330, 8.2), W, 20)
    return G.set_narrow(d, alarm_house(G.NW, True))


ESCAPE_TIPS = ["Draw your own plan: two ways out of every room where possible.",
               "Keep keys for doors and window locks in the same place, near the door.",
               "Keep the escape route clear (no bikes or boxes in the hall).",
               "Practise twice a year, including at night with lights off."]


def _plan(w):
    """ground-floor plan 280 x 180 with labels outside the walls"""
    d = Drawing(w, 226)
    x0 = (w - 280) / 2 + 6
    y0 = 24
    WIN = colors.HexColor("#5B8DB8")
    d.add(Rect(x0, y0, 280, 180, fillColor=colors.HexColor("#F7F8F9"), strokeColor=G.INK, strokeWidth=2))
    d.add(Line(x0 + 140, y0, x0 + 140, y0 + 180, strokeColor=G.INK))
    d.add(Line(x0, y0 + 90, x0 + 140, y0 + 90, strokeColor=G.INK))
    d.add(Line(x0 + 140, y0 + 100, x0 + 280, y0 + 100, strokeColor=G.INK))
    # internal doorways (gaps)
    for (ax, ay, bx, by) in [(x0 + 50, y0 + 90, x0 + 80, y0 + 90), (x0 + 195, y0 + 100, x0 + 225, y0 + 100),
                             (x0 + 140, y0 + 30, x0 + 140, y0 + 60)]:
        d.add(Line(ax, ay, bx, by, strokeColor=colors.HexColor("#F7F8F9"), strokeWidth=3))
    G.txt(d, x0 + 70, y0 + 140, "Bedroom 1", 8.5, G.F, G.GREY, "middle")
    G.txt(d, x0 + 44, y0 + 50, "Living room", 8.5, G.F, G.GREY, "middle")
    G.txt(d, x0 + 210, y0 + 145, "Bedroom 2", 8.5, G.F, G.GREY, "middle")
    G.txt(d, x0 + 210, y0 + 55, "Kitchen", 8.5, G.F, G.GREY, "middle")
    # doors
    d.add(Rect(x0 + 85, y0 - 5, 34, 10, fillColor=G.GREEN, strokeColor=None))
    G.txt(d, x0 + 102, y0 - 18, "front door", 7.5, G.FB, G.GREEN, "middle")
    d.add(Rect(x0 + 275, y0 + 20, 10, 32, fillColor=G.GREEN, strokeColor=None))
    G.txt(d, x0 + 285, y0 - 18, "back door", 7.5, G.FB, G.GREEN, "end")
    d.add(Line(x0 + 280, y0 - 9, x0 + 280, y0 + 18, strokeColor=G.GREEN, strokeWidth=0.8))
    # window: second way out of bedroom 1
    d.add(Rect(x0 - 5, y0 + 120, 10, 36, fillColor=WIN, strokeColor=None))
    G.txt(d, x0 - 4, y0 + 188, "window: 2nd way out", 7.5, G.FB, WIN)
    d.add(Line(x0, y0 + 184, x0, y0 + 158, strokeColor=WIN, strokeWidth=0.8))
    # routes through the doorways
    d.add(PolyLine([x0 + 70, y0 + 128, x0 + 65, y0 + 92, x0 + 85, y0 + 40], strokeColor=A, strokeWidth=2.5,
                   strokeDashArray=[5, 3]))
    G.arrow(d, x0 + 85, y0 + 40, x0 + 100, y0 + 9, col=A, w=2.5)
    d.add(PolyLine([x0 + 210, y0 + 135, x0 + 210, y0 + 102, x0 + 240, y0 + 60], strokeColor=A, strokeWidth=2.5,
                   strokeDashArray=[5, 3]))
    G.arrow(d, x0 + 240, y0 + 60, x0 + 270, y0 + 38, col=A, w=2.5)
    return d


def _meet(w, size):
    d = Drawing(w, 32)
    d.add(Circle(15, 16, 14, fillColor=G.GREEN, strokeColor=None))
    G.txt(d, 15, 12, "M", 10, G.FB, colors.white, "middle")
    G.txt(d, 36, 19, "Meeting point", size + 0.5, G.FB, G.INK)
    G.txt(d, 36, 7, "e.g. the front gate", size - 0.5, G.F, G.INK)
    return d


def _bullets(items, w, size, col):
    lead = size * 1.25
    ls = [G.wr(t, size, w - 12) for t in items]
    H = sum(len(l) * lead for l in ls) + 6 * (len(ls) - 1) + 2
    d = Drawing(w, H)
    y = H - size * 0.8 - 1
    for l in ls:
        d.add(Circle(3, y + size * 0.36, 2.5, fillColor=col, strokeColor=None))
        for ln in l:
            G.txt(d, 11, y, ln, size)
            y -= lead
        y -= 6
    return d


def escape_plan(W, narrow=False):
    if narrow:
        p = _plan(310)
        k = W / 310
        plan = Drawing(W, p.height * k)
        G.place(plan, p, 0, 0, k)
        return G.stack([plan, _meet(W, G.NB), _bullets(ESCAPE_TIPS, W, G.NB, A)], W, 12)
    rw = W - 324
    right = G.stack([_bullets(ESCAPE_TIPS, rw, 8.2, A), _meet(rw, 8.2)], rw, 18)
    d = G.side_by_side(_plan(310), right, W, 14)
    return G.set_narrow(d, escape_plan(G.NW, True))


def grid(W, H=330):
    d = Drawing(W, H)
    for x in range(0, int(W) + 1, 15):
        d.add(Line(x, 0, x, H, strokeColor=colors.HexColor("#E3E6E8"), strokeWidth=0.5))
    for y in range(0, H + 1, 15):
        d.add(Line(0, y, W, y, strokeColor=colors.HexColor("#E3E6E8"), strokeWidth=0.5))
    d.add(Rect(0, 0, W, H, fillColor=None, strokeColor=G.SILVER))
    return d


EXT = [("Water", "#B3261E", "A"), ("Foam", "#F2E6C8", "A, B"), ("CO2", "#22302A", "B, electrical"),
       ("Dry powder", "#3D5A80", "A, B, C, electrical"), ("Wet chemical", "#E2B33B", "F (cooking oil), A")]
EXT_NOTE = "EU extinguishers are red with a coloured band showing the type."


def _ext(d, x, y, band, s=1.0):
    """extinguisher, centre-bottom at (x, y), 100*s tall"""
    d.add(Rect(x - 18 * s, y, 36 * s, 90 * s, rx=12 * s, ry=12 * s, fillColor=G.RED, strokeColor=G.INK))
    d.add(Rect(x - 18 * s, y + 60 * s, 36 * s, 14 * s, fillColor=colors.HexColor(band), strokeColor=G.INK))
    d.add(Rect(x - 5 * s, y + 90 * s, 10 * s, 10 * s, fillColor=G.INK, strokeColor=None))


def extinguishers(W, narrow=False):
    if narrow:
        rh = 46
        H = len(EXT) * rh + 26
        d = Drawing(W, H)
        for i, (name, band, use) in enumerate(EXT):
            y = H - (i + 1) * rh
            _ext(d, 20, y + 3, band, 0.4)
            G.txt(d, 44, y + 25, name, G.NT, G.FB, G.INK)
            G.txt(d, 44, y + 11, "Fires: " + use, G.NB, G.FB, A)
        G.mtxt(d, 0, 14, EXT_NOTE, G.NB, W)
        return d
    H = 172
    d = Drawing(W, H)
    cw = W / 5
    for i, (name, band, use) in enumerate(EXT):
        x = i * cw + cw / 2
        _ext(d, x, 46, band)
        G.txt(d, x, 156, name, 9, G.FB, G.INK, "middle")
        G.mtxt(d, x, 33, "Fires: " + use, 7.4, cw - 8, G.FB, A, "middle")
    G.txt(d, W / 2, 4, EXT_NOTE, 7.8, G.F, G.INK, "middle")
    return G.set_narrow(d, extinguishers(G.NW, True))


content = [
    ("h1", "1. Alarms"),
    ("p", "House fires most often start at night while people are asleep, and smoke spreads much faster than flames. "
          "A working alarm wakes you early, which gives you time to get everyone out calmly."),
    ("side", "fs-alarm", [
        ("bullets", ["A smoke alarm on every floor, in the hall and landing, and in any room where someone sleeps "
                     "with electrics on (TV, chargers).",
                     "A heat alarm in the kitchen (smoke alarms there go off with toast).",
                     "A carbon monoxide alarm in every room with a fuel-burning appliance and near bedrooms.",
                     "Interlinked alarms (when one sounds, they all do) are best in two-storey houses."]),
    ], 0.34, 50),
    ("fig", alarm_house(CW), "Figure 1. Where to fit alarms."),
    ("table", [["Job", "How often"],
               ["Press the test button on every alarm", "Weekly or monthly"],
               ["Vacuum dust out of alarm vents", "Every 6 months"],
               ["Replace 9 V batteries (if not sealed 10-year units)", "Yearly"],
               ["Replace the whole alarm", "Every 10 years (date on the back); CO alarms per the label (often 7-10)"]],
     [0.6, 0.4]),
    ("h1", "2. Escape plan"),
    ("fig", escape_plan(CW), "Figure 2. Example escape plan. Draw your own on the grid at the end of this handbook."),
    ("fig", G.step_cards([("Shout 'FIRE!'", "Wake everyone. Don't stop to collect belongings or find the cause.",
                           "alarm"),
                          ("Feel the door", "Back of the hand. If it's hot, don't open it: use your second way out.",
                           "door"),
                          ("Get low", "Smoke rises. Crawl where the air is cleaner. Close doors behind you.", "crawl"),
                          ("Get out, stay out", "Go to the meeting point. Never go back in for anyone or anything.",
                           "house"),
                          (f"Call {C('emergency.short')}", "From outside. Tell them if anyone is still inside and where.", "phone"),
                          ("Trapped?", f"Close the door, put towels at the bottom, go to the window, call {C('emergency.short')} and shout "
                           "for help.", "window")], CW, A, cols=3),
     "Figure 3. If the alarm goes off at night."),
    ("h1", "3. Fighting small fires"),
    ("callout", "Only if it's safe",
     "Only tackle a fire if it's small (smaller than a waste-paper bin), you've raised the alarm, your exit is behind "
     "you, and you have the right extinguisher. If in doubt, get out.", "danger"),
    ("fig", extinguishers(CW), "Figure 4. Extinguisher types. Class A: wood, paper, fabric. B: flammable liquids. "
                               "C: gases. F: cooking oil and fat."),
    ("imgrow", [("fs-blanket", "Fire blanket: pull the tapes, hold it up to shield your hands, lay it over the pan."),
                ("fs-extinguisher", "Extinguisher: Pull, Aim at the base, Squeeze, Sweep.")], None),
    ("h2", "For most homes"),
    ("bullets", ["A <b>fire blanket</b> in the kitchen (wall-mounted, away from the cooker).",
                 "A <b>2 kg dry powder or foam extinguisher</b> in the hall or kitchen exit, and one in the garage, car "
                 "or workshop.", "Learn <b>PASS</b>: Pull the pin, Aim at the base of the fire, Squeeze the handle, "
                 "Sweep side to side."]),
    ("h2", "Chip pan or oil fire"),
    ("steps", ["Turn off the heat, if you can do it safely.", "Never move the pan.",
               "Never throw water on it: the water turns to steam instantly and throws burning oil out of the pan.",
               "Cover completely with a fire blanket or damp tea towel and leave for at least 30 minutes.",
               f"If it's out of control, get out, close the door and call {C('emergency.short')}."]),
    ("h1", "4. Common causes"),
    ("table", [["Risk", "Prevention"],
               ["Cooking", "Never leave the hob unattended. Turn pan handles in. Keep tea towels away."],
               ["Heaters", "Keep 1 m from curtains, furniture and drying clothes. Never cover them."],
               ["Candles", "Stable holder, away from curtains, never left lit in an empty room. LED is safer."],
               ["Open fires & stoves", "Sweep chimneys at least once a year. Use a fireguard. Let ash cool fully in a "
                "metal bucket outside."],
               ["Electrics", "Don't overload sockets or daisy-chain extension leads. Unroll cable reels fully."],
               ["Lithium batteries (e-bikes, scooters, power tools)", "Use the original charger. Charge while you're "
                "awake, on a hard surface, not in the hall or escape route. Stop using damaged or swollen batteries."],
               ["Smoking", "Never in bed. Use heavy ashtrays; wet the butts before binning."]],
     [0.3, 0.7]),
    ("h1", "5. Home security"),
    ("fig", G.icon_grid([("lock", "Lock up", "Lock doors and windows when out and at night. Don't leave keys near the "
                          "letterbox."),
                         ("bulb", "Light it", "Motion-sensor lights at the front and back. Timers on lamps when away."),
                         ("eye", "Cameras", "Wired or local-recording cameras keep working if Wi-Fi is blocked."),
                         ("shield", "Valuables", "Photograph and mark them (postcode marker). A fixed safe for "
                          "documents."),
                         ("house", "Look lived-in", "Cancel deliveries when away; ask a neighbour to move the bins."),
                         ("person", C("v08.community_title"), C("v08.community_text")),
                         ("phone", "Report it", C("v08.report_text")),
                         ("alarm", "Personal alarms", "Loud alarms on keys for anyone walking alone.")], CW, A, cols=4),
     "Figure 5. Simple security that works."),
    ("h2", "Simple upgrades"),
    ("cards", [("hs-keysafe", "Key lockbox", f"A police-approved ({C('v08.keysafe_std')}) key safe by the door lets a "
                "carer, neighbour or family get in if you're ill or locked out. Mount it out of view from the road "
                "and change the code from the default."),
               ("hs-film", "Window film and mesh", "Clear security or anti-shatter film holds broken glass together "
                "after a storm or break-in. Security mesh or grilles suit ground-floor back windows and sheds; keep "
                "at least one window in each room openable for escape."),
               (None, "Personal alarms", "Pocket alarms (130 dB, pull-pin) are cheap and loud. Clip one to keys for "
                "anyone walking alone, and keep one by the bed of an older relative so they can attract a "
                "neighbour.")], 3, False),
    ("h2", "Documents pack"),
    ("p", "Keep originals in a fire-resistant document bag or safe, with copies stored securely online or on an "
          "encrypted USB stick in your grab bag."),
    ("checklist", ["Passports and driving licences", "Birth and marriage certificates", C("id.number_doc"),
                   "Insurance policies (house, car, health)", "Property deeds / mortgage or tenancy documents",
                   "Bank details and account contacts", "Prescriptions and medical summaries", "Vaccination records",
                   "Vehicle registration (log book)", "Photos of valuables (for insurance)",
                   "Wills and power of attorney", "Pet microchip and vet details"], 2),
    ("pb",),
    ("h1", "6. Our escape plan"),
    ("p", "Draw each floor, mark two ways out of every room, the meeting point, and where keys are kept. Practise it."),
    ("fig", G.pdf_only(grid(CW)), None),
]
