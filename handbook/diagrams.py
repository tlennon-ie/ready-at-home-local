from reportlab.graphics.shapes import (Drawing, Rect, String, Line, Polygon, Circle, Ellipse,
                                       PolyLine, Group)
from reportlab.lib import colors

F = "DejaVu"
FB = "DejaVu-Bold"
INK = colors.HexColor("#22302A")
GREEN = colors.HexColor("#2F5D46")
LIGHT = colors.HexColor("#EAF1EC")
CREAM = colors.HexColor("#FBF7EF")
AMBER = colors.HexColor("#D9A441")
RED = colors.HexColor("#B5523B")
GREY = colors.HexColor("#8A8F8C")
SILVER = colors.HexColor("#C9CED1")
BLUE = colors.HexColor("#8DA9C4")


def txt(d, x, y, s, size=9, font=F, col=INK, anchor="start"):
    d.add(String(x, y, s, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))


def box(d, x, y, w, h, fill=LIGHT, stroke=GREEN, r=6, sw=1):
    d.add(Rect(x, y, w, h, rx=r, ry=r, fillColor=fill, strokeColor=stroke, strokeWidth=sw))


def arrow(d, x1, y1, x2, y2, col=GREEN, w=1.6, head=6):
    import math
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=col, strokeColor=col))


def num_badge(d, x, y, n, col=GREEN, r=9):
    d.add(Circle(x, y, r, fillColor=col, strokeColor=col))
    txt(d, x, y - 3.5, str(n), 9, FB, colors.white, "middle")


# ---------------------------------------------------------------- process flow
def process_flow(W=480):
    from series import C as _C   # late import, like diag2.ic_phone
    steps = [
        ("Buy", f"{_C('shop.name')} staples"), ("Prep", "wash, chop, dice"), ("Cook", "rice, pasta, meat"),
        ("Dehydrate", "single layer"), ("Test", "brittle snap"), ("Condition", "7 days in jar"),
        ("Assemble", "weigh per bag"), ("Absorber", "O₂ sachet in"), ("Seal", "heat seal"),
        ("Label", "name, date, water"), ("Store", "cool, dark, dry"), ("Rotate", "eat oldest first"),
    ]
    cols, rows = 4, 3
    bw, bh, gx, gy = 98, 46, 26, 34
    H = rows * bh + (rows - 1) * gy + 20
    d = Drawing(W, H)
    x0 = (W - (cols * bw + (cols - 1) * gx)) / 2
    pos = []
    for i, (t, sub) in enumerate(steps):
        r = i // cols
        c = i % cols if r % 2 == 0 else cols - 1 - i % cols  # snake
        x = x0 + c * (bw + gx)
        y = H - 10 - bh - r * (bh + gy)
        pos.append((x, y))
        fill = LIGHT if i not in (4,) else colors.HexColor("#FFF3D6")
        box(d, x, y, bw, bh, fill=fill)
        num_badge(d, x + 2, y + bh - 2, i + 1)
        txt(d, x + bw / 2, y + 25, t, 11, FB, GREEN, "middle")
        txt(d, x + bw / 2, y + 11, sub, 7.5, F, INK, "middle")
    for i in range(len(steps) - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        if abs(y1 - y2) < 1:
            if x2 > x1:
                arrow(d, x1 + bw + 2, y1 + bh / 2, x2 - 3, y2 + bh / 2)
            else:
                arrow(d, x1 - 2, y1 + bh / 2, x2 + bw + 3, y2 + bh / 2)
        else:
            arrow(d, x1 + bw / 2, y1 - 2, x2 + bw / 2, y2 + bh + 3)
    return d


# ---------------------------------------------------------------- temperature chart
def temp_chart(W=480):
    data = [("Vegetables", 55, "#5E8C4A"), ("Onion / herbs", 52, "#5E8C4A"),
            ("Fruit (apple)", 57, "#C9733A"), ("Tomato leather", 57, "#C9733A"),
            ("Cooked rice / pasta / pulses", 57, "#D9A441"),
            ("Cooked mince / chicken", 68, "#B5523B")]
    H = 40 + len(data) * 30
    d = Drawing(W, H)
    left, right = 175, W - 30
    tmin, tmax = 40, 75

    def X(t):
        return left + (t - tmin) / (tmax - tmin) * (right - left)
    for t in range(40, 76, 5):
        d.add(Line(X(t), 22, X(t), H - 8, strokeColor=SILVER, strokeWidth=0.5))
        txt(d, X(t), 8, f"{t}°C", 7.5, F, GREY, "middle")
    for i, (lab, t, c) in enumerate(data):
        y = H - 34 - i * 30
        txt(d, left - 8, y + 6, lab, 9, F, INK, "end")
        d.add(Rect(X(tmin), y, X(t) - X(tmin), 18, fillColor=colors.HexColor(c), strokeColor=None))
        txt(d, X(t) + 5, y + 5, f"{t}°C", 9, FB, INK)
    # meat safety line
    d.add(Line(X(71), 22, X(71), H - 8, strokeColor=RED, strokeWidth=1.2, strokeDashArray=[3, 2]))
    txt(d, X(71) + 3, H - 16, "71°C: meat must reach this", 7, F, RED)
    txt(d, X(71) + 3, H - 25, "BEFORE drying (in the pan)", 7, F, RED)
    return d


# ---------------------------------------------------------------- tray loading
def tray_diagram(W=480):
    H = 190
    d = Drawing(W, H)
    # good tray
    for k, (ox, good) in enumerate([(20, True), (255, False)]):
        tw, th = 200, 120
        oy = 40
        d.add(Circle(ox + tw / 2, oy + th / 2, th / 2 + 8, fillColor=colors.HexColor("#F3F3F1"),
                     strokeColor=GREY))
        d.add(Circle(ox + tw / 2, oy + th / 2, 12, fillColor=colors.white, strokeColor=GREY))
        import random
        random.seed(3 + k)
        cx, cy = ox + tw / 2, oy + th / 2
        if good:
            for gx in range(-60, 61, 16):
                for gy in range(-56, 57, 16):
                    if gx * gx + gy * gy < 62 * 62 and gx * gx + gy * gy > 22 * 22:
                        d.add(Rect(cx + gx - 5, cy + gy - 5, 10, 10, fillColor=colors.HexColor("#5E8C4A"),
                                   strokeColor=None))
        else:
            for _ in range(160):
                gx, gy = random.uniform(-60, 60), random.uniform(-60, 60)
                if 22 * 22 < gx * gx + gy * gy < 62 * 62:
                    d.add(Rect(cx + gx - 6, cy + gy - 6, 12, 12, fillColor=colors.HexColor("#5E8C4A"),
                               strokeColor=colors.HexColor("#3E6A33"), strokeWidth=0.4))
        col = GREEN if good else RED
        mark = "✓  Single layer, small gaps" if good else "✗  Piled up & overlapping"
        txt(d, cx, 14, mark, 10, FB, col, "middle")
        txt(d, cx, oy + th + 18, "GOOD" if good else "BAD", 11, FB, col, "middle")
    return d


def airflow_side(W=480):
    H = 150
    d = Drawing(W, H)
    x, y, w = 120, 20, 240
    # stacked trays
    for i in range(4):
        ty = y + 15 + i * 26
        d.add(Rect(x, ty, w, 6, fillColor=SILVER, strokeColor=GREY))
        for j in range(12):
            d.add(Rect(x + 8 + j * 19, ty + 6, 12, 7, fillColor=colors.HexColor("#5E8C4A"), strokeColor=None))
    d.add(Rect(x - 10, y, w + 20, 125, fillColor=None, strokeColor=INK, strokeWidth=1.2, rx=8, ry=8))
    txt(d, x + w / 2, y + 4, "fan + heater (base or back)", 7.5, F, GREY, "middle")
    for i in range(4):
        ty = y + 25 + i * 26
        arrow(d, x - 50, ty, x - 14, ty, col=AMBER, w=1.3)
    txt(d, x - 55, 110, "warm air", 8, FB, AMBER, "end")
    txt(d, x - 55, 100, "moves across", 8, F, AMBER, "end")
    txt(d, x + w + 20, 112, "Rotate trays top-to-", 8, F, INK)
    txt(d, x + w + 20, 102, "bottom every 2-3 h", 8, F, INK)
    txt(d, x + w + 20, 86, "Keep 1 cm gaps", 8, F, INK)
    txt(d, x + w + 20, 76, "Same-size pieces", 8, F, INK)
    txt(d, x + w + 20, 66, "on the same tray", 8, F, INK)
    txt(d, x + w + 20, 50, "Don't mix onion", 8, F, INK)
    txt(d, x + w + 20, 40, "with fruit (taint)", 8, F, INK)
    return d


# ---------------------------------------------------------------- dryness test
def dryness_test(W=480):
    H = 150
    d = Drawing(W, H)
    panels = [("SNAPS", "Ready to store", GREEN, "snap"), ("BENDS", "Back in dehydrator", RED, "bend"),
              ("SQUEEZE", "No moisture beads", GREEN, "squeeze")]
    pw = W / 3
    for i, (t, sub, col, kind) in enumerate(panels):
        cx = pw * i + pw / 2
        box(d, pw * i + 8, 10, pw - 16, H - 20, fill=colors.white, stroke=col)
        if kind == "snap":
            d.add(Polygon([cx - 45, 80, cx - 4, 86, cx - 6, 74, cx - 45, 70], fillColor=colors.HexColor("#C9733A"),
                          strokeColor=INK, strokeWidth=0.6))
            d.add(Polygon([cx + 4, 90, cx + 45, 96, cx + 45, 86, cx + 6, 80], fillColor=colors.HexColor("#C9733A"),
                          strokeColor=INK, strokeWidth=0.6))
            for a in range(3):
                d.add(Line(cx - 2, 96 + a * 3, cx + 2 + a * 4, 104 + a * 4, strokeColor=AMBER, strokeWidth=1.2))
        elif kind == "bend":
            d.add(PolyLine([cx - 45, 70, cx - 20, 82, cx, 88, cx + 20, 82, cx + 45, 70], strokeColor=colors.HexColor("#C9733A"),
                           strokeWidth=9))
        else:
            d.add(Rect(cx - 32, 64, 64, 34, fillColor=colors.HexColor("#E9E2D2"), strokeColor=INK, rx=6, ry=6))
            txt(d, cx, 76, "kitchen roll", 7, F, GREY, "middle")
            arrow(d, cx, 122, cx, 101, col=INK)
            arrow(d, cx, 42, cx, 61, col=INK)
        txt(d, cx, 44 if kind != "squeeze" else 26, t, 12, FB, col, "middle")
        txt(d, cx, 30 if kind != "squeeze" else 15, sub, 8, F, INK, "middle")
    return d


# ---------------------------------------------------------------- conditioning jar
def conditioning(W=480):
    H = 170
    d = Drawing(W, H)
    days = ["Day 1", "Day 2-6", "Day 7"]
    texts = [["Fill jar 2/3 full", "loosely, lid on"], ["Shake once a day", "Watch for fog"],
             ["No fog or drops?", "Ready to pack"]]
    pw = W / 3
    for i in range(3):
        cx = pw * i + pw / 2
        jx, jy, jw, jh = cx - 32, 45, 64, 90
        d.add(Rect(jx, jy, jw, jh, rx=10, ry=10, fillColor=colors.HexColor("#F4F8F9"), strokeColor=GREY,
                   strokeWidth=1.2))
        d.add(Rect(jx + 6, jy + jh, jw - 12, 12, fillColor=AMBER, strokeColor=INK, strokeWidth=0.6))
        fh = jh * 0.62
        d.add(Rect(jx + 3, jy + 3, jw - 6, fh, rx=8, ry=8, fillColor=colors.HexColor("#9BB57F"), strokeColor=None))
        for k in range(14):
            d.add(Circle(jx + 10 + (k * 13) % 46, jy + 10 + (k * 7) % (fh - 14), 3,
                         fillColor=colors.HexColor("#5E8C4A"), strokeColor=None))
        if i == 1:
            for k in range(5):
                d.add(Circle(jx + 12 + k * 10, jy + fh + 14, 1.8, fillColor=BLUE, strokeColor=None))
            txt(d, cx + 40, jy + fh + 12, "fog = still wet", 7, F, RED)
            d.add(Line(cx - 46, 100, cx - 40, 108, strokeColor=INK, strokeWidth=1.2))
            d.add(Line(cx + 40, 108, cx + 46, 100, strokeColor=INK, strokeWidth=1.2))
        if i == 2:
            txt(d, cx, jy + jh + 26, "✓", 16, FB, GREEN, "middle")
        txt(d, cx, 28, days[i], 11, FB, GREEN, "middle")
        txt(d, cx, 15, texts[i][0], 8, F, INK, "middle")
        txt(d, cx, 5, texts[i][1], 8, F, INK, "middle")
        if i < 2:
            arrow(d, cx + 52, 90, cx + pw - 52, 90)
    return d


# ---------------------------------------------------------------- mylar bag
def bag(d, x, y, w, h, fill_frac=0.6, absorber=False, seal=False, label=False):
    d.add(Rect(x, y, w, h, fillColor=colors.HexColor("#DADFE3"), strokeColor=GREY, strokeWidth=1, rx=3, ry=3))
    d.add(Rect(x + 4, y + 4, w - 8, (h - 8) * fill_frac, fillColor=colors.HexColor("#C8A66A"), strokeColor=None))
    for k in range(10):
        d.add(Circle(x + 10 + (k * 17) % (w - 18), y + 10 + (k * 11) % max(6, int((h - 8) * fill_frac - 12)), 2.2,
                     fillColor=colors.HexColor("#5E8C4A"), strokeColor=None))
    if absorber:
        d.add(Rect(x + w / 2 - 9, y + 4 + (h - 8) * fill_frac - 2, 18, 12, fillColor=colors.white,
                   strokeColor=INK, strokeWidth=0.6))
        txt(d, x + w / 2, y + 4 + (h - 8) * fill_frac + 1, "O₂", 6, FB, INK, "middle")
    if seal:
        d.add(Rect(x, y + h - 16, w, 6, fillColor=AMBER, strokeColor=None))
    if label:
        d.add(Rect(x + 6, y + 14, w - 12, 22, fillColor=colors.white, strokeColor=INK, strokeWidth=0.5))
        txt(d, x + w / 2, y + 27, "CHILLI", 6.5, FB, INK, "middle")
        txt(d, x + w / 2, y + 18, "350 ml", 6, F, INK, "middle")


def sealing_steps(W=480):
    H = 330
    d = Drawing(W, H)
    pw, ph = W / 3, 160
    panels = [
        ("Weigh the meal", ["Weigh each ingredient", "into a bowl, mix, pour", "into a 1 L Mylar bag"]),
        ("Leave headspace", ["Fill no higher than", "5 cm below the top", "so it can seal flat"]),
        ("Drop in absorber", ["Add O₂ absorber last,", "on top of the food.", "Work fast (15 min max)"]),
        ("Squeeze out air", ["Press the bag flat on", "the counter, pushing", "air towards the opening"]),
        ("Heat seal", ["Straightener / iron on", "hot. Seal 2-3 cm below", "the top, 3-5 seconds"]),
        ("Check & label", ["Bag shrinks tight in", "12-24 h. Write name,", "date, water on label"]),
    ]
    for i, (t, lines) in enumerate(panels):
        r, c = divmod(i, 3)
        x0, y0 = c * pw, H - (r + 1) * ph
        box(d, x0 + 5, y0 + 5, pw - 10, ph - 10, fill=colors.white, stroke=SILVER)
        num_badge(d, x0 + 18, y0 + ph - 18, i + 1)
        txt(d, x0 + 32, y0 + ph - 22, t, 10, FB, GREEN)
        bx, by, bw, bh = x0 + pw / 2 - 28, y0 + 52, 56, 72
        if i == 0:
            bag(d, bx, by, bw, bh, 0.45)
            d.add(Polygon([bx + 10, by + bh + 12, bx + 46, by + bh + 12, bx + 36, by + bh - 4, bx + 20, by + bh - 4],
                          fillColor=SILVER, strokeColor=GREY))
        elif i == 1:
            bag(d, bx, by, bw, bh, 0.6)
            d.add(Line(bx + bw + 6, by + bh, bx + bw + 6, by + 4 + (bh - 8) * 0.6, strokeColor=RED, strokeWidth=1))
            txt(d, bx + bw + 9, by + bh - 20, "5 cm", 7, FB, RED)
        elif i == 2:
            bag(d, bx, by, bw, bh, 0.6, absorber=True)
        elif i == 3:
            bag(d, bx, by, bw, bh * 0.85, 0.7, absorber=True)
            arrow(d, bx - 14, by + 20, bx - 2, by + 20, col=INK)
            arrow(d, bx + bw + 14, by + 20, bx + bw + 2, by + 20, col=INK)
        elif i == 4:
            bag(d, bx, by, bw, bh, 0.6, absorber=True, seal=True)
            d.add(Rect(bx - 12, by + bh - 22, bw + 24, 5, fillColor=INK, strokeColor=None))
            d.add(Rect(bx - 12, by + bh - 9, bw + 24, 5, fillColor=INK, strokeColor=None))
        else:
            bag(d, bx, by, bw, bh * 0.82, 0.7, seal=True, label=True)
        for k, ln in enumerate(lines):
            txt(d, x0 + pw / 2, y0 + 36 - k * 10, ln, 7.6, F, INK, "middle")
    return d


# ---------------------------------------------------------------- absorber sizing
def absorber_chart(W=480):
    rows = [("1 litre bag (single meal)", 100, 100), ("2 litre bag", 200, 300),
            ("4 litre bag (1 gallon)", 300, 500), ("20 litre bucket (loose fill)", 2000, 2500)]
    H = 50 + len(rows) * 34
    d = Drawing(W, H)
    left, right = 190, W - 60
    mx = 2500

    def X(v):
        return left + (v / mx) * (right - left)
    txt(d, left, H - 14, "Dense food (rice, lentils, oats)", 8, FB, GREEN)
    txt(d, left + 175, H - 14, "Airy food (pasta, veg, mixed meals)", 8, FB, AMBER)
    d.add(Rect(left - 12, H - 15, 9, 9, fillColor=GREEN, strokeColor=None))
    d.add(Rect(left + 163, H - 15, 9, 9, fillColor=AMBER, strokeColor=None))
    for i, (lab, dense, airy) in enumerate(rows):
        y = H - 48 - i * 34
        txt(d, left - 10, y + 7, lab, 8.5, F, INK, "end")
        d.add(Rect(left, y + 8, max(4, X(dense) - left), 10, fillColor=GREEN, strokeColor=None))
        d.add(Rect(left, y - 3, max(4, X(airy) - left), 10, fillColor=AMBER, strokeColor=None))
        txt(d, X(dense) + 4, y + 9, f"{dense} cc", 7.5, FB, GREEN)
        txt(d, X(airy) + 4, y - 2, f"{airy} cc", 7.5, FB, AMBER)
    return d


# ---------------------------------------------------------------- label template
def label_template(W=480):
    H = 150
    d = Drawing(W, H)
    x, y, w, h = 60, 10, 360, 130
    d.add(Rect(x, y, w, h, fillColor=colors.white, strokeColor=INK, strokeWidth=1.2, rx=6, ry=6))
    d.add(Rect(x, y + h - 26, w, 26, fillColor=GREEN, strokeColor=None, rx=6, ry=6))
    d.add(Rect(x, y + h - 26, w, 8, fillColor=GREEN, strokeColor=None))
    txt(d, x + 12, y + h - 18, "BEEF CHILLI CON CARNE + RICE", 11, FB, colors.white)
    fields = [("Packed:", "07/11/2026"), ("Best before:", "07/05/2027"), ("Dry weight:", "152 g"),
              ("Add water:", "350 ml BOILING"), ("Method:", "Simmer 10 min"), ("Absorber:", "100 cc  |  Tier 3")]
    for i, (k, v) in enumerate(fields):
        cx = x + 14 + (i % 2) * 180
        cy = y + h - 48 - (i // 2) * 26
        txt(d, cx, cy, k, 8.5, FB, GREY)
        txt(d, cx + 72, cy, v, 9.5, FB, INK)
    txt(d, x + w / 2, y + 8, "Write in permanent marker BEFORE filling (it's easier on a flat bag)", 7.5, F, GREY, "middle")
    return d


# ---------------------------------------------------------------- storage bucket
def storage_diagram(W=480):
    H = 200
    d = Drawing(W, H)
    bx, by, bw, bh = 40, 30, 150, 140
    d.add(Polygon([bx, by + bh, bx + bw, by + bh, bx + bw - 12, by, bx + 12, by], fillColor=colors.HexColor("#EDEDED"),
                  strokeColor=INK, strokeWidth=1.2))
    d.add(Rect(bx - 6, by + bh, bw + 12, 10, fillColor=GREEN, strokeColor=INK, strokeWidth=0.8))
    for k in range(5):
        bag(d, bx + 16 + k * 24, by + 10, 22, 92, 0.75, seal=True)
    d.add(Rect(bx - 20, by - 14, bw + 40, 12, fillColor=colors.HexColor("#A07850"), strokeColor=None))
    txt(d, bx + bw / 2, by - 25, "off the floor (pallet / shelf)", 7.5, F, GREY, "middle")
    txt(d, bx + bw / 2, by + bh + 16, "Food-grade bucket + lid", 8.5, FB, GREEN, "middle")
    rules = [("10-20°C", "Steady, cool. Every 10°C hotter roughly halves shelf life."),
             ("DARK", "Light breaks down fats and vitamins."),
             ("DRY", "Not a damp shed or under the sink."),
             ("PEST-PROOF", "Mylar alone won't stop mice - use a bucket/box."),
             ("UPRIGHT", "Bags standing, labels facing out, oldest at front."),
             ("NOT NEAR", "Fuel, paint, chemicals - smells pass through.")]
    for i, (k, v) in enumerate(rules):
        y = H - 22 - i * 28
        d.add(Rect(230, y - 4, 72, 18, fillColor=LIGHT, strokeColor=GREEN, rx=4, ry=4))
        txt(d, 266, y + 1, k, 8, FB, GREEN, "middle")
        txt(d, 310, y + 1, v, 7.6, F, INK)
    return d


def rotation_diagram(W=480):
    H = 110
    d = Drawing(W, H)
    labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
    for i, lab in enumerate(labels):
        x = 40 + i * 52
        bag(d, x, 30, 34, 52, 0.7, seal=True)
        txt(d, x + 17, 18, lab, 8, FB, INK, "middle")
    arrow(d, 340, 56, 40 + 5 * 52 + 40, 56, col=GREEN)
    arrow(d, 36, 56, 12, 56, col=RED)
    txt(d, 8, 90, "EAT oldest", 8.5, FB, RED)
    txt(d, 350, 75, "ADD new bags at back", 8.5, FB, GREEN)
    txt(d, 350, 40, "Eat 1-2 bags a month", 8, F, INK)
    txt(d, 350, 30, "(camping, busy nights) and", 8, F, INK)
    txt(d, 350, 20, "replace them. Stock stays fresh.", 8, F, INK)
    return d


# ---------------------------------------------------------------- shelf life
def shelf_life_chart(W=480):
    rows = [("Tier 1: veg, rice, pasta, pulses (+ O₂)", 24, 60, "#5E8C4A"),
            ("Tier 2: + milk powder / oats (+ O₂)", 12, 24, "#D9A441"),
            ("Tier 3: + home-dried meat (+ O₂)", 6, 12, "#B5523B"),
            ("Any meal in a jar, no absorber", 3, 6, "#9A9A9A"),
            ("Leathery fruit (not crisp)", 3, 6, "#C9733A")]
    H = 60 + len(rows) * 30
    d = Drawing(W, H)
    left, right = 215, W - 15
    mx = 60

    def X(m):
        return left + m / mx * (right - left)
    for m in range(0, 61, 12):
        d.add(Line(X(m), 24, X(m), H - 26, strokeColor=SILVER, strokeWidth=0.5))
        txt(d, X(m), 12, f"{m // 12} yr" if m else "0", 7.5, F, GREY, "middle")
    for i, (lab, label_m, max_m, c) in enumerate(rows):
        y = H - 52 - i * 30
        txt(d, left - 8, y + 4, lab, 8, F, INK, "end")
        d.add(Rect(left, y, X(label_m) - left, 16, fillColor=colors.HexColor(c), strokeColor=None))
        d.add(Rect(X(label_m), y, X(max_m) - X(label_m), 16, fillColor=colors.HexColor(c),
                   strokeColor=None, fillOpacity=0.3))
    d.add(Rect(left, H - 18, 12, 10, fillColor=GREY, strokeColor=None))
    txt(d, left + 16, H - 17, "Best-before we put on the label", 7.5, F, INK)
    d.add(Rect(left + 175, H - 18, 12, 10, fillColor=GREY, strokeColor=None, fillOpacity=0.3))
    txt(d, left + 191, H - 17, "Often OK longer if kept cool", 7.5, F, INK)
    return d


# ---------------------------------------------------------------- rehydration
def rehydration(W=480):
    H = 200
    d = Drawing(W, H)
    pw = W / 2
    # Method A
    box(d, 6, 6, pw - 12, H - 12, fill=colors.white, stroke=GREEN)
    txt(d, pw / 2, H - 28, "METHOD A: Pour & stand", 11, FB, GREEN, "middle")
    txt(d, pw / 2, H - 42, "veggie meals, porridge, couscous", 8, F, INK, "middle")
    # kettle
    kx, ky = 30, 70
    d.add(Rect(kx, ky, 40, 46, rx=8, ry=8, fillColor=SILVER, strokeColor=INK))
    d.add(Polygon([kx + 40, ky + 34, kx + 58, ky + 46, kx + 58, ky + 40, kx + 40, ky + 26], fillColor=SILVER,
                  strokeColor=INK))
    for k in range(4):
        d.add(Circle(kx + 62 + k * 4, ky + 34 - k * 9, 2, fillColor=BLUE, strokeColor=None))
    # pot/bowl with lid
    d.add(Polygon([110, 100, 190, 100, 180, 60, 120, 60], fillColor=colors.HexColor("#E9E2D2"), strokeColor=INK))
    d.add(Rect(106, 100, 88, 6, fillColor=INK, strokeColor=None))
    txt(d, 150, 78, "lid on", 8, FB, INK, "middle")
    txt(d, pw / 2, 40, "1. Empty bag into bowl/pot  2. Add boiling water", 7.6, F, INK, "middle")
    txt(d, pw / 2, 28, "3. Stir, cover, wrap in a towel  4. Stand 10-15 min", 7.6, F, INK, "middle")
    txt(d, pw / 2, 16, "5. Stir again before eating", 7.6, F, INK, "middle")
    # Method B
    ox = pw
    box(d, ox + 6, 6, pw - 12, H - 12, fill=colors.white, stroke=RED)
    txt(d, ox + pw / 2, H - 28, "METHOD B: Simmer", 11, FB, RED, "middle")
    txt(d, ox + pw / 2, H - 42, "any meal with meat, noodles, rice pudding", 8, F, INK, "middle")
    px = ox + 50
    d.add(Rect(px, 64, 110, 44, fillColor=colors.HexColor("#E9E2D2"), strokeColor=INK, rx=4, ry=4))
    d.add(Rect(px + 110, 92, 40, 6, fillColor=INK, strokeColor=None))
    for k in range(5):
        d.add(Polygon([px + 12 + k * 20, 58, px + 20 + k * 20, 58, px + 16 + k * 20, 46],
                      fillColor=colors.HexColor("#E8762F"), strokeColor=None))
    for k in range(4):
        d.add(Circle(px + 20 + k * 22, 112 + (k % 2) * 4, 3, fillColor=None, strokeColor=BLUE))
    txt(d, ox + pw / 2, 36, "1. Water + bag contents in pot  2. Bring to boil", 7.6, F, INK, "middle")
    txt(d, ox + pw / 2, 24, "3. Simmer gently (time on label), stirring", 7.6, F, INK, "middle")
    txt(d, ox + pw / 2, 12, "4. Lid on, rest 5 min. Meat should be tender", 7.6, F, INK, "middle")
    return d


# ---------------------------------------------------------------- per-recipe composition bar
def composition_bar(items, INGR, GROUP_COLOURS, GROUP_NAMES, W=480):
    H = 46
    d = Drawing(W, H)
    groups = {}
    for k, g, _ in items:
        grp = INGR[k][4]
        groups[grp] = groups.get(grp, 0) + g
    total = sum(groups.values())
    order = ["carb", "protein", "veg", "fruit", "dairy", "extra"]
    x = 0
    y = 22
    lx = 0
    for grp in order:
        if grp not in groups:
            continue
        w = groups[grp] / total * W
        d.add(Rect(x, y, w, 18, fillColor=colors.HexColor(GROUP_COLOURS[grp]), strokeColor=colors.white,
                   strokeWidth=1))
        if w > 34:
            txt(d, x + w / 2, y + 5, f"{groups[grp]} g", 8, FB, colors.white, "middle")
        x += w
        # legend
        d.add(Rect(lx, 4, 9, 9, fillColor=colors.HexColor(GROUP_COLOURS[grp]), strokeColor=None))
        txt(d, lx + 12, 5, GROUP_NAMES[grp], 7.5, F, INK)
        lx += 14 + len(GROUP_NAMES[grp]) * 5 + 14
    return d


# ---------------------------------------------------------------- water bottle gauge
def water_gauge(ml, W=110, H=78):
    d = Drawing(W, H)
    x, y, w, h = 30, 4, 46, 62
    cap = 600
    d.add(Rect(x + 14, y + h, 18, 8, fillColor=GREEN, strokeColor=None))
    d.add(Rect(x, y, w, h, rx=6, ry=6, fillColor=colors.white, strokeColor=INK, strokeWidth=1))
    fh = min(ml / cap, 1) * (h - 4)
    d.add(Rect(x + 2, y + 2, w - 4, fh, rx=4, ry=4, fillColor=BLUE, strokeColor=None))
    for m in (100, 200, 300, 400, 500):
        yy = y + 2 + m / cap * (h - 4)
        d.add(Line(x, yy, x + 6, yy, strokeColor=INK, strokeWidth=0.5))
        txt(d, x - 3, yy - 2.5, str(m), 5.5, F, GREY, "end")
    txt(d, x + w / 2, y + max(fh / 2 - 4, 4), f"{ml}", 10, FB, INK, "middle")
    return d


# ---------------------------------------------------------------- daily planner chart
def daily_plan(W=480):
    H = 140
    d = Drawing(W, H)
    meals = [("Breakfast", "Porridge bag", 470, 350), ("Lunch", "Soup bag", 380, 480),
             ("Dinner", "Main bag", 510, 340), ("Drinking", "", 0, 2000)]
    left = 20
    for i, (t, sub, kcal, water) in enumerate(meals):
        x = left + i * 115
        box(d, x, 20, 105, 105, fill=colors.white, stroke=SILVER)
        txt(d, x + 52, 108, t, 10, FB, GREEN, "middle")
        if sub:
            txt(d, x + 52, 95, sub, 8, F, INK, "middle")
            txt(d, x + 52, 70, f"~{kcal} kcal", 11, FB, AMBER, "middle")
        else:
            txt(d, x + 52, 95, "per person, per day", 7.5, F, INK, "middle")
        txt(d, x + 52, 45 if sub else 60, f"{water} ml", 12, FB, BLUE, "middle")
        txt(d, x + 52, 32 if sub else 47, "water", 7.5, F, GREY, "middle")
    txt(d, W / 2, 4, "Bags give ~1,400 kcal. Top up with snacks, bread, tins to reach ~2,000-2,500 kcal/day.", 8, F, INK,
        "middle")
    return d
