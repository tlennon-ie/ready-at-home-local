"""Generic diagram builders + a small pictogram library for the Ready at Home series."""
import math
from reportlab.graphics.shapes import (Drawing, Rect, String, Line, Polygon, Circle, Ellipse, PolyLine, Group,
                                       Wedge)
from reportlab.lib import colors

F, FB = "DejaVu", "DejaVu-Bold"
INK = colors.HexColor("#22302A")
GREY = colors.HexColor("#8A8F8C")
SILVER = colors.HexColor("#C9CED1")
PALE = colors.HexColor("#F4F6F5")
WHITE = colors.white
RED = colors.HexColor("#B3261E")
AMBER = colors.HexColor("#D9A441")
GREEN = colors.HexColor("#3E7D4F")
BLUE = colors.HexColor("#5B8DB8")


def C(x):
    return colors.HexColor(x) if isinstance(x, str) else x


def txt(d, x, y, s, size=9, font=F, col=INK, anchor="start"):
    d.add(String(x, y, s, fontName=font, fontSize=size, fillColor=col, textAnchor=anchor))


# Figures are also shown on the web as SVG, where the browser substitutes Verdana (or the system sans) for
# DejaVu. Wrapping figure text with a little slack keeps it inside its boxes in both renderings.
SL = 1.05


def tw(s, size, font=F):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    return stringWidth(s, font, size)


def wrap(s, size, width, font=F, slack=1.0):
    from reportlab.pdfbase.pdfmetrics import stringWidth
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if stringWidth(t, font, size) * slack <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def mtxt(d, x, y, s, size, width, font=F, col=INK, anchor="start", lead=None):
    """multi-line text downward from y; returns y after"""
    lead = lead or size * 1.25
    for ln in wrap(s, size, width, font, SL):
        txt(d, x, y, ln, size, font, col, anchor)
        y -= lead
    return y


def box(d, x, y, w, h, fill=PALE, stroke=SILVER, r=6, sw=1):
    d.add(Rect(x, y, w, h, rx=r, ry=r, fillColor=fill, strokeColor=stroke, strokeWidth=sw))


def arrow(d, x1, y1, x2, y2, col=INK, w=1.5, head=6):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=w))
    a = math.atan2(y2 - y1, x2 - x1)
    p1 = (x2 - head * math.cos(a - 0.45), y2 - head * math.sin(a - 0.45))
    p2 = (x2 - head * math.cos(a + 0.45), y2 - head * math.sin(a + 0.45))
    d.add(Polygon([x2, y2, p1[0], p1[1], p2[0], p2[1]], fillColor=col, strokeColor=col))


def badge(d, x, y, n, col, r=9):
    d.add(Circle(x, y, r, fillColor=col, strokeColor=col))
    txt(d, x, y - 3.5, str(n), 9 if r >= 9 else 7, FB, WHITE, "middle")


# ============================================================== ICONS (drawn in a 40x40 box at x,y)
def ic_person(d, x, y, col=INK, s=1.0):
    d.add(Circle(x + 20 * s, y + 33 * s, 5.5 * s, fillColor=col, strokeColor=None))
    d.add(Rect(x + 13 * s, y + 12 * s, 14 * s, 15 * s, rx=4 * s, ry=4 * s, fillColor=col, strokeColor=None))
    d.add(Rect(x + 14 * s, y + 1 * s, 5 * s, 13 * s, fillColor=col, strokeColor=None))
    d.add(Rect(x + 21 * s, y + 1 * s, 5 * s, 13 * s, fillColor=col, strokeColor=None))


def ic_phone(d, x, y, col=INK):
    d.add(Rect(x + 12, y + 2, 16, 36, rx=3, ry=3, fillColor=col, strokeColor=None))
    d.add(Rect(x + 14, y + 7, 12, 25, fillColor=WHITE, strokeColor=None))
    import series  # late import: series imports diag2
    txt(d, x + 20, y + 16, series.C("emergency.icon"), 6, FB, RED, "middle")


def ic_chat(d, x, y, col=INK):
    """two speech bubbles: talking to someone"""
    d.add(Rect(x + 2, y + 16, 24, 18, rx=6, ry=6, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 7, y + 17, x + 14, y + 17, x + 6, y + 10], fillColor=col, strokeColor=None))
    d.add(Rect(x + 15, y + 5, 23, 17, rx=6, ry=6, fillColor=AMBER, strokeColor=WHITE, strokeWidth=1.5))
    d.add(Polygon([x + 28, y + 6, x + 34, y + 6, x + 35, y + 0], fillColor=AMBER, strokeColor=None))
    for k in range(3):
        d.add(Circle(x + 21 + k * 6, y + 13.5, 1.6, fillColor=WHITE, strokeColor=None))


def ic_camera(d, x, y, col=INK):
    d.add(Rect(x + 3, y + 8, 34, 23, rx=4, ry=4, fillColor=col, strokeColor=None))
    d.add(Rect(x + 13, y + 30, 13, 5, rx=2, ry=2, fillColor=col, strokeColor=None))
    d.add(Circle(x + 20, y + 19.5, 8, fillColor=WHITE, strokeColor=None))
    d.add(Circle(x + 20, y + 19.5, 5, fillColor=GREY, strokeColor=None))
    d.add(Rect(x + 30, y + 25, 4, 3, fillColor=AMBER, strokeColor=None))


def ic_door(d, x, y, col=INK):
    """a door with heat coming off it (feel the door)"""
    d.add(Rect(x + 6, y + 2, 20, 36, fillColor=col, strokeColor=None))
    d.add(Rect(x + 9, y + 5, 14, 30, fillColor=C("#8A6A4A"), strokeColor=None))
    d.add(Circle(x + 20, y + 19, 1.8, fillColor=AMBER, strokeColor=None))
    for k in range(3):
        yy = y + 10 + k * 9
        d.add(PolyLine([x + 29, yy, x + 32, yy + 3, x + 29, yy + 6, x + 32, yy + 9], strokeColor=RED, strokeWidth=1.6))


def ic_window(d, x, y, col=INK):
    d.add(Rect(x + 5, y + 6, 30, 30, fillColor=C("#CFE3EE"), strokeColor=col, strokeWidth=3))
    d.add(Line(x + 20, y + 6, x + 20, y + 36, strokeColor=col, strokeWidth=2.5))
    d.add(Line(x + 5, y + 21, x + 35, y + 21, strokeColor=col, strokeWidth=2.5))
    d.add(Rect(x + 2, y + 2, 36, 4, fillColor=col, strokeColor=None))


def ic_head(d, x, y, col=INK):
    """a head with an ache"""
    d.add(Rect(x + 13, y + 1, 10, 9, fillColor=col, strokeColor=None))
    d.add(Circle(x + 18, y + 19, 11, fillColor=WHITE, strokeColor=col, strokeWidth=2.5))
    d.add(Circle(x + 14, y + 20, 1.6, fillColor=col, strokeColor=None))
    d.add(Circle(x + 22, y + 20, 1.6, fillColor=col, strokeColor=None))
    d.add(PolyLine([x + 14, y + 13, x + 18, y + 15, x + 22, y + 13], strokeColor=col, strokeWidth=1.5))
    d.add(PolyLine([x + 28, y + 38, x + 32, y + 31, x + 28, y + 30, x + 33, y + 23], strokeColor=RED, strokeWidth=2.2))


def ic_spiral(d, x, y, col=INK):
    pts = []
    for i in range(60):
        a = i * 0.32
        r = 1.2 + i * 0.27
        pts += [x + 20 + r * math.cos(a), y + 20 + r * math.sin(a)]
    d.add(PolyLine(pts, strokeColor=col, strokeWidth=2.4))


def ic_crawl(d, x, y, col=INK):
    """a person crawling under a layer of smoke"""
    for k in range(3):
        d.add(Line(x + 2 + k * 4, y + 36 - k * 3, x + 38 - k * 2, y + 36 - k * 3, strokeColor=GREY, strokeWidth=2))
    d.add(Circle(x + 31, y + 17, 4.5, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 8, y + 15, x + 26, y + 16, x + 26, y + 9, x + 8, y + 9], fillColor=col, strokeColor=None))
    d.add(Line(x + 24, y + 11, x + 28, y + 2, strokeColor=col, strokeWidth=3.5))
    d.add(Line(x + 11, y + 10, x + 6, y + 2, strokeColor=col, strokeWidth=3.5))
    d.add(Line(x + 6, y + 3, x + 1, y + 3, strokeColor=col, strokeWidth=3.5))


def ic_people(d, x, y, col=INK):
    ic_person(d, x - 7, y, GREY, 0.85)
    ic_person(d, x + 9, y, col, 1.0)


def ic_heart(d, x, y, col=RED):
    d.add(Circle(x + 14, y + 26, 8, fillColor=col, strokeColor=None))
    d.add(Circle(x + 26, y + 26, 8, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 6.5, y + 23, x + 33.5, y + 23, x + 20, y + 6], fillColor=col, strokeColor=None))


def ic_hands(d, x, y, col=INK):
    # two stacked hands pressing down on a chest
    d.add(Rect(x + 2, y + 2, 36, 8, rx=3, ry=3, fillColor=SILVER, strokeColor=None))
    d.add(Rect(x + 10, y + 10, 20, 10, rx=4, ry=4, fillColor=col, strokeColor=None))
    d.add(Rect(x + 12, y + 18, 16, 8, rx=4, ry=4, fillColor=col, strokeColor=None))
    arrow(d, x + 20, y + 38, x + 20, y + 28, col=RED, w=2)


def ic_ear(d, x, y, col=INK):
    d.add(Ellipse(x + 20, y + 20, 11, 16, fillColor=None, strokeColor=col, strokeWidth=3))
    d.add(Ellipse(x + 21, y + 22, 4, 7, fillColor=None, strokeColor=col, strokeWidth=2))


def ic_drop(d, x, y, col=BLUE):
    d.add(Circle(x + 20, y + 15, 11, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 10, y + 19, x + 30, y + 19, x + 20, y + 38], fillColor=col, strokeColor=None))


def ic_flame(d, x, y, col=C("#E8762F")):
    d.add(Ellipse(x + 20, y + 14, 11, 12, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 9, y + 16, x + 31, y + 16, x + 22, y + 39, x + 18, y + 30], fillColor=col, strokeColor=None))
    d.add(Ellipse(x + 20, y + 12, 5, 6, fillColor=AMBER, strokeColor=None))


def ic_battery(d, x, y, col=GREEN, frac=0.7):
    d.add(Rect(x + 4, y + 10, 30, 20, rx=3, ry=3, fillColor=WHITE, strokeColor=INK, strokeWidth=1.5))
    d.add(Rect(x + 34, y + 16, 3, 8, fillColor=INK, strokeColor=None))
    d.add(Rect(x + 6, y + 12, 26 * frac, 16, fillColor=col, strokeColor=None))


def ic_bulb(d, x, y, col=AMBER):
    d.add(Circle(x + 20, y + 25, 11, fillColor=col, strokeColor=None))
    d.add(Rect(x + 15, y + 6, 10, 9, fillColor=GREY, strokeColor=None))


def ic_house(d, x, y, col=INK):
    d.add(Polygon([x + 4, y + 20, x + 20, y + 36, x + 36, y + 20], fillColor=col, strokeColor=None))
    d.add(Rect(x + 8, y + 3, 24, 18, fillColor=col, strokeColor=None))
    d.add(Rect(x + 17, y + 3, 7, 10, fillColor=WHITE, strokeColor=None))


def ic_radio(d, x, y, col=INK):
    d.add(Rect(x + 3, y + 6, 34, 22, rx=3, ry=3, fillColor=col, strokeColor=None))
    d.add(Circle(x + 13, y + 17, 6, fillColor=GREY, strokeColor=None))
    d.add(Rect(x + 23, y + 20, 10, 4, fillColor=AMBER, strokeColor=None))
    d.add(Line(x + 30, y + 28, x + 36, y + 39, strokeColor=col, strokeWidth=1.5))


def ic_wind(d, x, y, col=BLUE):
    for i, (yy, ww) in enumerate([(30, 28), (20, 34), (10, 22)]):
        d.add(Line(x + 3, y + yy, x + 3 + ww, y + yy, strokeColor=col, strokeWidth=3))
        d.add(Circle(x + 3 + ww, y + yy + 3, 3, fillColor=None, strokeColor=col, strokeWidth=2))


def ic_snow(d, x, y, col=BLUE):
    for a in range(0, 180, 60):
        r = math.radians(a)
        d.add(Line(x + 20 - 15 * math.cos(r), y + 20 - 15 * math.sin(r), x + 20 + 15 * math.cos(r),
                   y + 20 + 15 * math.sin(r), strokeColor=col, strokeWidth=3))


def ic_check(d, x, y, col=GREEN):
    d.add(Circle(x + 20, y + 20, 16, fillColor=col, strokeColor=None))
    d.add(PolyLine([x + 12, y + 20, x + 18, y + 13, x + 29, y + 27], strokeColor=WHITE, strokeWidth=3.5))


def ic_cross(d, x, y, col=RED):
    d.add(Circle(x + 20, y + 20, 16, fillColor=col, strokeColor=None))
    d.add(Line(x + 13, y + 13, x + 27, y + 27, strokeColor=WHITE, strokeWidth=3.5))
    d.add(Line(x + 13, y + 27, x + 27, y + 13, strokeColor=WHITE, strokeWidth=3.5))


def ic_clock(d, x, y, col=INK):
    d.add(Circle(x + 20, y + 20, 16, fillColor=WHITE, strokeColor=col, strokeWidth=2.5))
    d.add(Line(x + 20, y + 20, x + 20, y + 31, strokeColor=col, strokeWidth=2.5))
    d.add(Line(x + 20, y + 20, x + 28, y + 16, strokeColor=col, strokeWidth=2.5))


def ic_thermo(d, x, y, col=RED):
    d.add(Rect(x + 16, y + 12, 8, 26, rx=4, ry=4, fillColor=WHITE, strokeColor=INK, strokeWidth=1.5))
    d.add(Circle(x + 20, y + 9, 7, fillColor=col, strokeColor=INK, strokeWidth=1.5))
    d.add(Rect(x + 18, y + 12, 4, 16, fillColor=col, strokeColor=None))


def ic_pot(d, x, y, col=INK):
    d.add(Rect(x + 6, y + 6, 28, 20, rx=3, ry=3, fillColor=col, strokeColor=None))
    d.add(Rect(x + 3, y + 26, 34, 4, fillColor=col, strokeColor=None))
    d.add(Rect(x + 17, y + 30, 6, 3, fillColor=col, strokeColor=None))
    for k in range(3):
        d.add(Line(x + 12 + k * 8, y + 35, x + 14 + k * 8, y + 40, strokeColor=GREY, strokeWidth=1.5))


def ic_bucket(d, x, y, col=INK):
    d.add(Polygon([x + 6, y + 32, x + 34, y + 32, x + 30, y + 3, x + 10, y + 3], fillColor=col, strokeColor=None))
    d.add(Rect(x + 4, y + 31, 32, 4, fillColor=GREY, strokeColor=None))


def ic_tap(d, x, y, col=INK):
    d.add(Rect(x + 4, y + 22, 26, 8, fillColor=col, strokeColor=None))
    d.add(Rect(x + 22, y + 12, 8, 12, fillColor=col, strokeColor=None))
    d.add(Rect(x + 12, y + 30, 6, 6, fillColor=col, strokeColor=None))
    d.add(Rect(x + 6, y + 35, 18, 3, fillColor=col, strokeColor=None))
    d.add(Circle(x + 26, y + 6, 3, fillColor=BLUE, strokeColor=None))


def ic_wrench(d, x, y, col=INK):
    d.add(Polygon([x + 8, y + 4, x + 14, y + 4, x + 32, y + 26, x + 26, y + 30], fillColor=col, strokeColor=None))
    d.add(Circle(x + 30, y + 30, 8, fillColor=col, strokeColor=None))
    d.add(Rect(x + 28, y + 30, 5, 10, fillColor=WHITE, strokeColor=None))


def ic_shield(d, x, y, col=INK):
    d.add(Polygon([x + 6, y + 34, x + 20, y + 39, x + 34, y + 34, x + 32, y + 14, x + 20, y + 2, x + 8, y + 14],
                  fillColor=col, strokeColor=None))
    d.add(PolyLine([x + 13, y + 21, x + 18, y + 15, x + 27, y + 27], strokeColor=WHITE, strokeWidth=3))


def ic_alarm(d, x, y, col=INK):
    d.add(Circle(x + 20, y + 22, 15, fillColor=WHITE, strokeColor=col, strokeWidth=2.5))
    d.add(Circle(x + 20, y + 22, 5, fillColor=RED, strokeColor=None))
    for a in (200, 240, 300, 340):
        r = math.radians(a)
        d.add(Line(x + 20 + 9 * math.cos(r), y + 22 + 9 * math.sin(r), x + 20 + 12 * math.cos(r),
                   y + 22 + 12 * math.sin(r), strokeColor=GREY, strokeWidth=1.5))


def ic_compass(d, x, y, col=INK):
    d.add(Circle(x + 20, y + 20, 16, fillColor=WHITE, strokeColor=col, strokeWidth=2.5))
    d.add(Polygon([x + 20, y + 33, x + 24, y + 20, x + 16, y + 20], fillColor=RED, strokeColor=None))
    d.add(Polygon([x + 20, y + 7, x + 24, y + 20, x + 16, y + 20], fillColor=GREY, strokeColor=None))
    txt(d, x + 20, y + 38, "N", 6, FB, col, "middle")


def ic_tent(d, x, y, col=INK):
    d.add(Polygon([x + 2, y + 4, x + 20, y + 34, x + 38, y + 4], fillColor=col, strokeColor=None))
    d.add(Polygon([x + 15, y + 4, x + 20, y + 16, x + 25, y + 4], fillColor=WHITE, strokeColor=None))


def ic_bag(d, x, y, col=INK):
    d.add(Rect(x + 7, y + 3, 26, 30, rx=6, ry=6, fillColor=col, strokeColor=None))
    d.add(Rect(x + 14, y + 33, 12, 5, rx=2, ry=2, fillColor=None, strokeColor=col, strokeWidth=2))
    d.add(Rect(x + 11, y + 8, 18, 10, rx=2, ry=2, fillColor=GREY, strokeColor=None))


def ic_child(d, x, y, col=INK):
    ic_person(d, x + 6, y, col, 0.72)


def ic_pill(d, x, y, col=C("#8E3B6E")):
    d.add(Rect(x + 6, y + 13, 28, 14, rx=7, ry=7, fillColor=col, strokeColor=None))
    d.add(Rect(x + 20, y + 13, 14, 14, rx=7, ry=7, fillColor=WHITE, strokeColor=col, strokeWidth=1.5))
    d.add(Rect(x + 20, y + 14, 6, 12, fillColor=WHITE, strokeColor=None))


def ic_bandage(d, x, y, col=C("#C9A27A")):
    g = Group()
    g.add(Rect(-16, -6, 32, 12, rx=5, ry=5, fillColor=col, strokeColor=None))
    g.add(Rect(-6, -5, 12, 10, fillColor=C("#E9D6BE"), strokeColor=None))
    g.translate(x + 20, y + 20)
    g.rotate(35)
    d.add(g)


def ic_eye(d, x, y, col=INK):
    d.add(Ellipse(x + 20, y + 20, 17, 9, fillColor=WHITE, strokeColor=col, strokeWidth=2))
    d.add(Circle(x + 20, y + 20, 5.5, fillColor=col, strokeColor=None))


def ic_food(d, x, y, col=INK):
    d.add(Rect(x + 8, y + 3, 24, 30, rx=3, ry=3, fillColor=SILVER, strokeColor=col))
    d.add(Rect(x + 8, y + 26, 24, 4, fillColor=AMBER, strokeColor=None))
    d.add(Rect(x + 11, y + 9, 18, 10, fillColor=WHITE, strokeColor=None))


def ic_tin(d, x, y, col=INK):
    d.add(Rect(x + 9, y + 4, 22, 30, fillColor=SILVER, strokeColor=col))
    d.add(Ellipse(x + 20, y + 34, 11, 3, fillColor=GREY, strokeColor=col))
    d.add(Rect(x + 9, y + 12, 22, 12, fillColor=C("#B5523B"), strokeColor=None))


def ic_fire_ext(d, x, y, col=RED):
    d.add(Rect(x + 13, y + 2, 14, 28, rx=6, ry=6, fillColor=col, strokeColor=None))
    d.add(Rect(x + 17, y + 30, 6, 5, fillColor=INK, strokeColor=None))
    d.add(PolyLine([x + 23, y + 34, x + 31, y + 36, x + 33, y + 28], strokeColor=INK, strokeWidth=2))
    d.add(Rect(x + 13, y + 14, 14, 5, fillColor=WHITE, strokeColor=None))


def ic_lock(d, x, y, col=INK):
    d.add(Rect(x + 9, y + 4, 22, 18, rx=3, ry=3, fillColor=col, strokeColor=None))
    d.add(Rect(x + 13, y + 22, 14, 14, rx=7, ry=7, fillColor=None, strokeColor=col, strokeWidth=3))
    d.add(Circle(x + 20, y + 13, 3, fillColor=WHITE, strokeColor=None))


def ic_star(d, x, y, col=AMBER):
    pts = []
    for i in range(10):
        r = 16 if i % 2 == 0 else 7
        a = math.radians(90 + i * 36)
        pts += [x + 20 + r * math.cos(a), y + 20 + r * math.sin(a)]
    d.add(Polygon(pts, fillColor=col, strokeColor=None))


def ic_smile(d, x, y, col=AMBER):
    d.add(Circle(x + 20, y + 20, 16, fillColor=col, strokeColor=None))
    d.add(Circle(x + 14, y + 24, 2.2, fillColor=INK, strokeColor=None))
    d.add(Circle(x + 26, y + 24, 2.2, fillColor=INK, strokeColor=None))
    d.add(PolyLine([x + 12, y + 15, x + 16, y + 11, x + 24, y + 11, x + 28, y + 15], strokeColor=INK, strokeWidth=2))


def ic_sun(d, x, y, col=AMBER):
    d.add(Circle(x + 20, y + 20, 8, fillColor=col, strokeColor=None))
    for a in range(0, 360, 45):
        r = math.radians(a)
        d.add(Line(x + 20 + 11 * math.cos(r), y + 20 + 11 * math.sin(r), x + 20 + 16 * math.cos(r),
                   y + 20 + 16 * math.sin(r), strokeColor=col, strokeWidth=2.5))


def ic_doc(d, x, y, col=INK):
    d.add(Polygon([x + 9, y + 3, x + 31, y + 3, x + 31, y + 30, x + 24, y + 37, x + 9, y + 37], fillColor=WHITE,
                  strokeColor=col, strokeWidth=1.5))
    for k in range(4):
        d.add(Line(x + 13, y + 10 + k * 6, x + 27, y + 10 + k * 6, strokeColor=GREY, strokeWidth=1.5))


def ic_car(d, x, y, col=INK):
    d.add(Rect(x + 2, y + 10, 36, 12, rx=4, ry=4, fillColor=col, strokeColor=None))
    d.add(Polygon([x + 9, y + 22, x + 13, y + 31, x + 27, y + 31, x + 32, y + 22], fillColor=col, strokeColor=None))
    d.add(Circle(x + 10, y + 10, 5, fillColor=INK, strokeColor=WHITE))
    d.add(Circle(x + 30, y + 10, 5, fillColor=INK, strokeColor=WHITE))


def ic_paw(d, x, y, col=INK):
    d.add(Ellipse(x + 20, y + 13, 9, 8, fillColor=col, strokeColor=None))
    for (px, py) in [(9, 25), (16, 31), (24, 31), (31, 25)]:
        d.add(Circle(x + px, y + py, 4, fillColor=col, strokeColor=None))


def ic_knot(d, x, y, col=INK):
    d.add(Circle(x + 20, y + 20, 9, fillColor=None, strokeColor=col, strokeWidth=4))
    d.add(Line(x + 2, y + 14, x + 13, y + 16, strokeColor=col, strokeWidth=4))
    d.add(Line(x + 27, y + 24, x + 38, y + 28, strokeColor=col, strokeWidth=4))


ICONS = {k[3:]: v for k, v in globals().items() if k.startswith("ic_")}


def icon(d, name, x, y, col=None, scale=1.0):
    fn = ICONS[name]
    if scale == 1.0:
        if col is None:
            fn(d, x, y)
        else:
            fn(d, x, y, col)
        return
    g = Drawing(40, 40)
    if col is None:
        fn(g, 0, 0)
    else:
        fn(g, 0, 0, col)
    grp = Group(*g.contents)
    grp.translate(x, y)
    grp.scale(scale, scale)
    d.add(grp)


# ============================================================== LAYOUT HELPERS
# Every figure is drawn at the PDF column width (W ~ 493 pt). On a phone the web app shows it ~300 px wide, which
# makes 8 pt text about 5 px tall. So each builder also makes a "narrow" version (NW wide, one column, larger
# text) and attaches it to the wide drawing; export_web.py shows it on small screens. The PDF ignores it.
NW = 270          # narrow width (shown at ~1.1-1.4x on phones)
NB = 8.8          # narrow body text size
NT = 9.8          # narrow title size


def set_narrow(d, nd):
    """attach a phone-width version of a figure (Drawing rejects unknown attributes, so go via __dict__)"""
    if nd is not None:
        d.__dict__["narrow"] = nd
    return d


def pdf_only(d):
    """mark a figure as print-only (e.g. a blank grid to draw on); export_web.py leaves it out"""
    d.__dict__["pdf_only"] = True
    return d


def narrow_of(d):
    return d.__dict__.get("narrow")


def place(d, src, x, y, scale=1.0):
    """draw the contents of Drawing src into d with its origin at (x, y)"""
    grp = Group(*src.contents)
    grp.translate(x, y)
    if scale != 1.0:
        grp.scale(scale, scale)
    d.add(grp)


def vlines(d, x, cy, lines, size, font=F, col=INK, anchor="start", lead=None):
    """draw lines vertically centred on cy"""
    lead = lead or size * 1.25
    n = len(lines)
    y = cy + ((n - 1) * lead + 0.72 * size) / 2 - 0.72 * size
    for ln in lines:
        txt(d, x, y, ln, size, font, col, anchor)
        y -= lead


def lines_h(n, size, lead=None):
    lead = lead or size * 1.25
    return (n - 1) * lead + size if n else 0


def wr(s, size, width, font=F):
    return wrap(s, size, width, font, SL)


def stack(parts, W, gap=8):
    """stack drawings vertically (first on top) into one drawing of width W"""
    H = sum(p.height for p in parts) + gap * (len(parts) - 1)
    d = Drawing(W, H)
    y = H
    for p in parts:
        y -= p.height
        place(d, p, 0, y)
        y -= gap
    return d


# ============================================================== GENERIC DIAGRAMS
def step_cards(steps, W, accent, cols=3, card_h=None, text_size=7.8, _narrow=False):
    """steps: list of (title, text, icon_name or None). Card height fits the longest card."""
    if _narrow:
        return _step_cards_narrow(steps, W, accent)
    rows = math.ceil(len(steps) / cols)
    gap = 8
    cw = (W - gap * (cols - 1)) / cols
    lead = text_size * 1.25
    tls = [wr(t, 9.2, cw - 38, FB)[:2] for t, _, _ in steps]
    bls = [wr(b, text_size, cw - 18) for _, b, _ in steps]
    any_ic = any(ic for _, _, ic in steps)
    ntl = max(len(t) for t in tls)
    ch = 21 + ntl * 11 + (40 if any_ic else 4) + max(len(b) for b in bls) * lead + 8
    H = rows * ch + (rows - 1) * gap
    d = Drawing(W, H)
    for i, (t, body, ic) in enumerate(steps):
        r, c = divmod(i, cols)
        x = c * (cw + gap)
        y = H - (r + 1) * ch - r * gap
        top = y + ch
        box(d, x, y, cw, ch, fill=WHITE, stroke=SILVER)
        d.add(Rect(x, top - 4, cw, 4, fillColor=accent, strokeColor=None))
        badge(d, x + 14, top - 17, i + 1, accent)
        yy = top - 21
        for ln in tls[i]:
            txt(d, x + 28, yy, ln, 9.2, FB, accent)
            yy -= 11
        yy = top - 21 - ntl * 11
        if any_ic:
            if ic:
                icon(d, ic, x + cw / 2 - 16, yy - 32, None, 0.8)
            yy -= 40
        else:
            yy -= 4
        for ln in bls[i]:
            txt(d, x + 9, yy, ln, text_size)
            yy -= lead
    return set_narrow(d, None if W <= NW * 1.5 else _step_cards_narrow(steps, NW, accent))


def _step_cards_narrow(steps, W, accent):
    parts = []
    for i, (t, body, ic) in enumerate(steps):
        tl = wr(t, NT, W - 34 - (40 if ic else 8), FB)
        bl = wr(body, NB, W - 20 - (40 if ic else 0))
        h = max(19 + len(tl) * 12 + 4 + len(bl) * NB * 1.3 + 6, 52 if ic else 0)
        d = Drawing(W, h)
        box(d, 0, 0, W, h, fill=WHITE, stroke=SILVER)
        d.add(Rect(0, 0, 4, h, fillColor=accent, strokeColor=None))
        badge(d, 20, h - 15, i + 1, accent)
        y = h - 19
        for ln in tl:
            txt(d, 34, y, ln, NT, FB, accent)
            y -= 12
        y -= 4
        for ln in bl:
            txt(d, 12, y, ln, NB)
            y -= NB * 1.3
        if ic:
            icon(d, ic, W - 40, h - 40, None, 0.8)
        parts.append(d)
    return stack(parts, W, 6)


def decision_tree(nodes, W, accent, end_text, end_col=None, qh=34, _narrow=False):
    """nodes: list of (question, yes_action, yes_colour). Flow down on NO, right on YES."""
    if _narrow:
        return _decision_narrow(nodes, W, accent, end_text, end_col)
    gap = 18
    qw = W * 0.46
    gx = 50
    aw = W - qw - gx
    rows = []
    for q, act, col in nodes:
        ql, al = wr(q, 8.4, qw - 22, FB), wr(act, 8.2, aw - 22, FB)
        rows.append((ql, al, C(col), max(qh, max(len(ql), len(al)) * 10.4 + 14)))
    el = wr(end_text, 8.2, qw - 22, FB)
    eh = max(qh, len(el) * 10.4 + 14)
    H = sum(r[3] for r in rows) + gap * len(rows) + eh + 2
    d = Drawing(W, H)
    y = H - 1
    for ql, al, col, h in rows:
        y -= h
        box(d, 0, y, qw, h, fill=PALE, stroke=accent, r=8)
        vlines(d, qw / 2, y + h / 2, ql, 8.4, FB, INK, "middle", 10.4)
        arrow(d, qw + 3, y + h / 2, qw + gx - 4, y + h / 2, col=col)
        txt(d, qw + gx / 2, y + h / 2 + 5, "YES", 7, FB, col, "middle")
        box(d, qw + gx, y, aw, h, fill=col, stroke=col, r=8)
        vlines(d, qw + gx + aw / 2, y + h / 2, al, 8.2, FB, WHITE, "middle", 10.4)
        arrow(d, qw / 2, y - 1, qw / 2, y - gap + 1, col=INK)
        txt(d, qw / 2 + 6, y - gap / 2 - 3, "NO", 7, FB, INK)
        y -= gap
    y -= eh
    ec = C(end_col or GREEN)
    box(d, 0, y, qw, eh, fill=ec, stroke=ec, r=8)
    vlines(d, qw / 2, y + eh / 2, el, 8.2, FB, WHITE, "middle", 10.4)
    return set_narrow(d, None if W <= NW * 1.5 else _decision_narrow(nodes, NW, accent, end_text, end_col))


def _decision_narrow(nodes, W, accent, end_text, end_col):
    ind = 26          # action boxes are indented; the NO line runs down the left margin
    lead = NB * 1.25
    blocks = []
    for q, act, col in nodes:
        ql = wr(q, NB + 0.4, W - 20, FB)
        al = wr(act, NB, W - ind - 18, FB)
        blocks.append((ql, al, C(col), len(ql) * lead + 14, len(al) * lead + 14))
    el = wr(end_text, NB, W - 20, FB)
    eh = len(el) * lead + 14
    g1, g2 = 18, 18
    H = sum(qh + g1 + ah + g2 for _, _, _, qh, ah in blocks) + eh + 2
    d = Drawing(W, H)
    y = H - 1
    for ql, al, col, qh, ah in blocks:
        y -= qh
        box(d, 0, y, W, qh, fill=PALE, stroke=accent, r=8)
        vlines(d, W / 2, y + qh / 2, ql, NB + 0.4, FB, INK, "middle", lead)
        top = y
        # YES: straight down into the indented action box
        arrow(d, ind + 30, top - 1, ind + 30, top - g1 + 1, col=col)
        txt(d, ind + 36, top - g1 / 2 - 3, "YES", 7.5, FB, col)
        y = top - g1 - ah
        box(d, ind, y, W - ind, ah, fill=col, stroke=col, r=8)
        vlines(d, ind + (W - ind) / 2, y + ah / 2, al, NB, FB, WHITE, "middle", lead)
        # NO: down the left margin to the next question
        y -= g2
        arrow(d, 10, top - 1, 10, y + 1, col=INK)
        txt(d, 15, y + 5, "NO", 7.5, FB, INK)
    y -= eh
    ec = C(end_col or GREEN)
    box(d, 0, y, W, eh, fill=ec, stroke=ec, r=8)
    vlines(d, W / 2, y + eh / 2, el, NB, FB, WHITE, "middle", lead)
    return d


def timeline(points, W, accent, h=None, _narrow=False):
    """points: list of (label, text). Height fits the longest text."""
    if _narrow:
        return _timeline_narrow(points, W, accent)
    n = len(points)
    seg = (W - 20) / n
    size, lead = 7.6, 9.6
    tl = [wr(t, size, seg - 12) for _, t in points]
    H = 24 + 8 + 20 + max(len(t) for t in tl) * lead
    d = Drawing(W, H)
    y0 = H - 30
    d.add(Line(10, y0, W - 10, y0, strokeColor=accent, strokeWidth=3))
    for i, (lab, t) in enumerate(points):
        cx = 10 + seg * i + seg / 2
        d.add(Circle(cx, y0, 8, fillColor=accent, strokeColor=WHITE, strokeWidth=2))
        txt(d, cx, y0 + 14, lab, 8.5, FB, accent, "middle")
        yy = y0 - 22
        for ln in tl[i]:
            txt(d, cx, yy, ln, size, F, INK, "middle")
            yy -= lead
    return set_narrow(d, None if W <= NW * 1.5 else _timeline_narrow(points, NW, accent))


def _timeline_narrow(points, W, accent):
    lead = NB * 1.3
    rows = [(lab, wr(t, NB, W - 30)) for lab, t in points]
    hs = [14 + len(tl) * lead + 10 for _, tl in rows]
    H = sum(hs) + 2
    d = Drawing(W, H)
    y = H - 2
    ys = []
    for (lab, tl), h in zip(rows, hs):
        ys.append(y - 8)
        txt(d, 28, y - 11, lab, NT, FB, accent)
        yy = y - 11 - lead - 1
        for ln in tl:
            txt(d, 28, yy, ln, NB)
            yy -= lead
        y -= h
    d.add(Line(10, ys[0], 10, ys[-1], strokeColor=accent, strokeWidth=3))
    for yy in ys:
        d.add(Circle(10, yy, 6.5, fillColor=accent, strokeColor=WHITE, strokeWidth=2))
    # draw the line behind the dots
    d.contents.insert(0, d.contents.pop(-len(ys) - 1))
    return d


def traffic(rows, W, row_h=None, size=8.2, _narrow=False):
    """rows: list of (label, colour, text)"""
    if _narrow:
        return _traffic_narrow(rows, W)
    lw = 112
    lead = size * 1.3
    tws = W - lw - 24
    data = []
    for lab, col, t in rows:
        tl = wr(t, size, tws)
        ll = wr(lab, 9, lw - 14, FB)
        hh = max(28, len(tl) * lead + 14, len(ll) * 11 + 14)
        data.append((ll, C(col), tl, hh))
    H = sum(r[3] for r in data) + 6 * (len(rows) - 1) + 2
    d = Drawing(W, H)
    y = H - 1
    for ll, col, tl, hh in data:
        y -= hh
        box(d, 0.6, y, W - 1.2, hh, fill=WHITE, stroke=col, r=6, sw=1.2)
        d.add(Rect(0, y, lw, hh, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(lw - 12, y, 12, hh, fillColor=col, strokeColor=None))
        vlines(d, lw / 2, y + hh / 2, ll, 9, FB, WHITE, "middle", 11)
        vlines(d, lw + 12, y + hh / 2, tl, size, F, INK, "start", lead)
        y -= 6
    return set_narrow(d, None if W <= NW * 1.5 else _traffic_narrow(rows, NW))


def _traffic_narrow(rows, W):
    lead = NB * 1.3
    parts = []
    for lab, col, t in rows:
        col = C(col)
        ll = wr(lab, NT - 0.4, W - 20, FB)
        tl = wr(t, NB, W - 20)
        bh = len(ll) * 11.5 + 10
        h = bh + len(tl) * lead + 12
        d = Drawing(W, h)
        box(d, 0.6, 0.6, W - 1.2, h - 1.2, fill=WHITE, stroke=col, r=6, sw=1.2)
        d.add(Rect(0, h - bh, W, bh, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(0, h - bh, W, 6, fillColor=col, strokeColor=None))
        vlines(d, 10, h - bh / 2, ll, NT - 0.4, FB, WHITE, "start", 11.5)
        y = h - bh - 6 - NB * 0.8
        for ln in tl:
            txt(d, 10, y, ln, NB)
            y -= lead
        parts.append(d)
    return stack(parts, W, 6)


def bars(rows, W, unit="", maxv=None, label_w=None, bar_h=16, gap=10, fmt="{:g}", _narrow=False):
    """rows: list of (label, value, colour). The label column fits the longest label."""
    maxv = maxv or max(v for _, v, _ in rows) * 1.15
    if _narrow:
        return _bars_narrow(rows, W, unit, maxv, fmt)
    lw = max(tw(lab, 8.2) for lab, _, _ in rows) * SL + 14
    H = len(rows) * (bar_h + gap) + 4
    d = Drawing(W, H)
    right = W - 50
    for i, (lab, v, col) in enumerate(rows):
        y = H - (i + 1) * (bar_h + gap) + gap / 2
        txt(d, lw - 8, y + 4.5, lab, 8.2, F, INK, "end")
        w = (v / maxv) * (right - lw)
        d.add(Rect(lw, y, max(w, 2), bar_h, fillColor=C(col), strokeColor=None))
        txt(d, lw + w + 5, y + 4.5, fmt.format(v) + unit, 8.2, FB, INK)
    return set_narrow(d, None if W <= NW * 1.5 else _bars_narrow(rows, NW, unit, maxv, fmt))


def _bars_narrow(rows, W, unit, maxv, fmt):
    rh = 12 + 13 + 10
    H = len(rows) * rh
    d = Drawing(W, H)
    right = W - 46
    for i, (lab, v, col) in enumerate(rows):
        top = H - i * rh
        txt(d, 0, top - 10, lab, NB)
        w = (v / maxv) * right
        d.add(Rect(0, top - 27, max(w, 2), 13, fillColor=C(col), strokeColor=None))
        txt(d, w + 5, top - 23.5, fmt.format(v) + unit, NB, FB, INK)
    return d


def ladder(levels, W, accent_list, _narrow=False):
    """levels: list of (title, subtitle, items list) drawn as rising steps"""
    if _narrow:
        return _ladder_narrow(levels, W, accent_list)
    n = len(levels)
    sw = W / n
    size, lead = 7.5, 9.4
    need = max(sum(len(wr("• " + it, size, sw - 22)) for it in items) for _, _, items in levels)
    base = 54 + need * lead + 6
    H = base + (n - 1) * 30 + 2
    d = Drawing(W, H)
    for i, (t, sub, items) in enumerate(levels):
        h = base + i * 30
        x = i * sw
        col = C(accent_list[i % len(accent_list)])
        d.add(Rect(x + 3, 0, sw - 6, h, rx=6, ry=6, fillColor=col, strokeColor=None))
        txt(d, x + sw / 2, h - 18, t, 11, FB, WHITE, "middle")
        txt(d, x + sw / 2, h - 30, sub, 7.8, F, WHITE, "middle")
        yy = h - 46
        for it in items:
            for k, ln in enumerate(wr(it, size, sw - 27)):
                if k == 0:
                    txt(d, x + 11, yy, "•", size, F, WHITE)
                txt(d, x + 19, yy, ln, size, F, WHITE)
                yy -= lead
    return set_narrow(d, None if W <= NW * 1.5 else _ladder_narrow(levels, NW, accent_list))


def _ladder_narrow(levels, W, accent_list):
    lead = NB * 1.28
    parts = []
    for i, (t, sub, items) in enumerate(levels):
        col = C(accent_list[i % len(accent_list)])
        lines = [wr(it, NB, W - 34) for it in items]
        h = 30 + sum(len(l) for l in lines) * lead + 8
        d = Drawing(W, h)
        d.add(Rect(0, 0, W, h, rx=6, ry=6, fillColor=col, strokeColor=None))
        txt(d, 12, h - 20, t, 12, FB, WHITE)
        txt(d, 12 + tw(t, 12, FB) + 8, h - 20, sub, NB + 0.4, F, WHITE)
        y = h - 38
        for ls in lines:
            txt(d, 14, y, "•", NB, F, WHITE)
            for ln in ls:
                txt(d, 24, y, ln, NB, F, WHITE)
                y -= lead
        parts.append(d)
    return stack(parts, W, 6)


def icon_grid(items, W, accent, cols=4, cell_h=None, size=7.6, _narrow=False):
    """items: list of (icon, title, text). Cell height fits the longest text."""
    if _narrow:
        return _icon_grid_narrow(items, W, accent)
    rows = math.ceil(len(items) / cols)
    cw = W / cols
    lead = size * 1.25
    bls = [wr(b, size, cw - 22) for _, _, b in items]
    ch = 48 + max(len(b) for b in bls) * lead + 8
    H = rows * ch
    d = Drawing(W, H)
    for i, (ic, t, body) in enumerate(items):
        r, c = divmod(i, cols)
        x, y = c * cw, H - (r + 1) * ch
        top = y + ch
        box(d, x + 3, y + 3, cw - 6, ch - 6, fill=WHITE, stroke=SILVER)
        if ic:
            icon(d, ic, x + 9, top - 40, None, 0.75)
        tl = wr(t, 8.4, cw - 54, FB)[:2]
        vlines(d, x + 42, top - 22, tl, 8.4, FB, accent, "start", 10)
        yy = top - 50
        for ln in bls[i]:
            txt(d, x + 11, yy, ln, size)
            yy -= lead
    return set_narrow(d, None if W <= NW * 1.5 else _icon_grid_narrow(items, NW, accent))


def _icon_grid_narrow(items, W, accent):
    lead = NB * 1.28
    parts = []
    for ic, t, body in items:
        bl = wr(body, NB, W - 52)
        h = max(44, 12 + 12 + len(bl) * lead + 8)
        d = Drawing(W, h)
        box(d, 0, 0, W, h, fill=WHITE, stroke=SILVER)
        if ic:
            icon(d, ic, 7, h - 37, None, 0.75)
        txt(d, 44, h - 17, t, NT, FB, accent)
        y = h - 17 - lead - 1
        for ln in bl:
            txt(d, 44, y, ln, NB)
            y -= lead
        parts.append(d)
    return stack(parts, W, 5)


def do_dont(dos, donts, W, size=8, _narrow=False):
    if _narrow:
        return stack([_dd_box("DO", dos, GREEN, W, NB), _dd_box("DON'T", donts, RED, W, NB)], W, 8)
    hw = W / 2 - 5
    lead = size * 1.25

    def need(items):
        return sum(len(wr(it, size, hw - 30)) * lead + 4 for it in items)
    H = max(need(dos), need(donts)) + 44
    d = Drawing(W, H)
    for k, (title, items, col) in enumerate([("DO", dos, GREEN), ("DON'T", donts, RED)]):
        place(d, _dd_box(title, items, col, hw, size, H), k * (hw + 10), 0)
    return set_narrow(d, None if W <= NW * 1.5 else do_dont(dos, donts, NW, _narrow=True))


def _dd_box(title, items, col, w, size, H=None):
    lead = size * 1.25
    if H is None:
        H = sum(len(wr(it, size, w - 30)) * lead + 4 for it in items) + 44
    d = Drawing(w, H)
    box(d, 0.6, 0.6, w - 1.2, H - 1.2, fill=WHITE, stroke=col)
    d.add(Rect(0, H - 24, w, 24, rx=6, ry=6, fillColor=col, strokeColor=None))
    d.add(Rect(0, H - 24, w, 8, fillColor=col, strokeColor=None))
    txt(d, 12, H - 16, title, 10, FB, WHITE)
    yy = H - 38
    for it in items:
        d.add(Circle(11, yy + size * 0.36, 2.5, fillColor=col, strokeColor=None))
        for ln in wr(it, size, w - 30):
            txt(d, 19, yy, ln, size, F, INK)
            yy -= lead
        yy -= 4
    return d


def panels(items, W, accent=INK, size=7.6, _narrow=False):
    """Side-by-side picture panels. items: list of (title, graphic, body, title_colour or None), where graphic is a
    function g(w) -> Drawing of width w (any height) or None. On phones the panels stack."""
    if _narrow:
        return _panels_narrow(items, W, accent)
    n = len(items)
    pw = W / n
    lead = size * 1.27
    gs = [g(pw - 16) if g else None for _, g, _, *_ in items]
    gh = max((g.height for g in gs if g), default=0)
    bls = [wr(b, size, pw - 30) if b else [] for _, _, b, *_ in items]
    tls = [wr(t, 9.5, pw - 20, FB) for t, *_ in items]
    nt = max(len(t) for t in tls)
    H = 14 + nt * 11.5 + 8 + gh + (12 if any(bls) else 0) + max(len(b) for b in bls) * lead + 10
    d = Drawing(W, H)
    for i, (t, g, b, *tc) in enumerate(items):
        x = i * pw
        box(d, x + 4, 0.6, pw - 8, H - 1.2, fill=WHITE, stroke=SILVER)
        y = H - 20
        for ln in tls[i]:
            txt(d, x + pw / 2, y, ln, 9.5, FB, C(tc[0]) if tc and tc[0] else accent, "middle")
            y -= 11.5
        y = H - 14 - nt * 11.5 - 6
        if gs[i]:
            place(d, gs[i], x + 8, y - gh + (gh - gs[i].height) / 2)
        y -= gh + 12 + size * 0.75
        for ln in bls[i]:
            txt(d, x + 15, y, ln, size)
            y -= lead
    return set_narrow(d, None if W <= NW * 1.5 else _panels_narrow(items, NW, accent))


def _panels_narrow(items, W, accent):
    lead = NB * 1.28
    parts = []
    for t, g, b, *tc in items:
        gd = g(W - 16) if g else None
        bl = wr(b, NB, W - 24) if b else []
        tl = wr(t, NT + 0.4, W - 20, FB)
        h = 12 + len(tl) * 12.5 + 6 + (gd.height + 10 if gd else 0) + len(bl) * lead + 6
        d = Drawing(W, h)
        box(d, 0.6, 0.6, W - 1.2, h - 1.2, fill=WHITE, stroke=SILVER)
        y = h - 18
        for ln in tl:
            txt(d, W / 2, y, ln, NT + 0.4, FB, C(tc[0]) if tc and tc[0] else accent, "middle")
            y -= 12.5
        y = h - 12 - len(tl) * 12.5 - 4
        if gd:
            place(d, gd, 8, y - gd.height)
            y -= gd.height + 10
        y -= NB * 0.8
        for ln in bl:
            txt(d, 12, y, ln, NB)
            y -= lead
        parts.append(d)
    return stack(parts, W, 6)


def numbered_list(steps, W, accent, size=8.2, x0=0, gap=8):
    """a list of numbered steps (badge + wrapped text) as its own drawing"""
    lead = size * 1.25
    ls = [wr(s, size, W - x0 - 22) for s in steps]
    H = sum(len(l) * lead for l in ls) + gap * (len(ls) - 1) + 4
    d = Drawing(W, H)
    y = H - size * 0.8 - 1
    for i, l in enumerate(ls):
        badge(d, x0 + 8, y + size * 0.36, i + 1, accent, 8)
        for ln in l:
            txt(d, x0 + 22, y, ln, size)
            y -= lead
        y -= gap
    return d


def text_block(paras, W, size=8.4, gap=10, font=F, col=INK):
    """paragraphs (str or (str, font, colour)) as a drawing of width W"""
    lead = size * 1.25
    ps = [(p, font, col) if isinstance(p, str) else p for p in paras]
    ls = [(wr(p, size, W, f), f, c) for p, f, c in ps]
    H = sum(len(l) * lead for l, _, _ in ls) + gap * (len(ls) - 1) + 2
    d = Drawing(W, H)
    y = H - size * 0.8 - 1
    for l, f, c in ls:
        for ln in l:
            txt(d, 0, y, ln, size, f, c)
            y -= lead
        y -= gap
    return d


def side_by_side(left, right, W, gap=16, valign="middle"):
    """put two drawings next to each other in one W-wide drawing"""
    H = max(left.height, right.height)
    d = Drawing(W, H)
    for k, (p, x) in enumerate([(left, 0), (right, left.width + gap)]):
        y = (H - p.height) / 2 if valign == "middle" else H - p.height
        place(d, p, x, y)
    return d


def letter_steps(steps, W, cols=None, size=7.8, _narrow=False):
    """Mnemonic cards (DRSABCD, FAST). steps: list of (letter, word, text, colour). Narrow: one row per letter."""
    if _narrow:
        lead = NB * 1.28
        parts = []
        for L, word, body, col in steps:
            col = C(col)
            bl = wr(body, NB, W - 78)
            h = max(50, len(bl) * lead + 14)
            d = Drawing(W, h)
            box(d, 0.6, 0.6, W - 1.2, h - 1.2, fill=WHITE, stroke=col, sw=1.2)
            d.add(Rect(0, 0, 64, h, rx=6, ry=6, fillColor=col, strokeColor=None))
            d.add(Rect(56, 0, 8, h, fillColor=col, strokeColor=None))
            txt(d, 32, h / 2 - 2, L, 22, FB, WHITE, "middle")
            txt(d, 32, h / 2 - 15, word, 7.6, FB, WHITE, "middle")
            vlines(d, 74, h / 2, bl, NB, F, INK, "start", lead)
            parts.append(d)
        return stack(parts, W, 5)
    n = len(steps)
    gap = 6
    bw = (W - (n - 1) * gap) / n
    lead = size * 1.27
    bls = [wr(b, size, bw - 12) for _, _, b, _ in steps]
    hh = 54
    H = hh + 10 + max(len(b) for b in bls) * lead + 6
    d = Drawing(W, H)
    for i, (L, word, body, col) in enumerate(steps):
        col = C(col)
        x = i * (bw + gap)
        box(d, x + 0.6, 0.6, bw - 1.2, H - 1.2, fill=WHITE, stroke=col, sw=1.2)
        d.add(Rect(x, H - hh, bw, hh, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(x, H - hh, bw, 8, fillColor=col, strokeColor=None))
        txt(d, x + bw / 2, H - 31, L, 24, FB, WHITE, "middle")
        txt(d, x + bw / 2, H - hh + 7, word, 7.6 if bw < 80 else 8.4, FB, WHITE, "middle")
        y = H - hh - 10 - size * 0.75
        for ln in bls[i]:
            txt(d, x + 6, y, ln, size)
            y -= lead
    return set_narrow(d, None if W <= NW * 1.5 else letter_steps(steps, NW, _narrow=True))


def _jug(w, h=96):
    d = Drawing(w, h)
    cx = w / 2
    d.add(Rect(cx - 30, 4, 60, h - 8, rx=6, ry=6, fillColor=C("#CFE3EE"), strokeColor=INK))
    d.add(Rect(cx - 30, 4, 60, (h - 8) * 0.66, rx=6, ry=6, fillColor=C("#8DB9D6"), strokeColor=None))
    d.add(Line(cx - 30, 4 + (h - 8) * 0.66, cx + 30, 4 + (h - 8) * 0.66, strokeColor=C("#5B8DB8"), strokeWidth=1))
    return d


def _spoons(w, n, half=False, h=96):
    d = Drawing(w, h)
    cols = min(n, 3)
    rows = math.ceil(n / cols)
    for k in range(n):
        r, c = divmod(k, cols)
        cx = w / 2 + (c - (cols - 1) / 2) * 26
        cy = h / 2 + ((rows - 1) / 2 - r) * 28
        d.add(Circle(cx, cy, 10.5, fillColor=WHITE, strokeColor=INK, strokeWidth=1.2))
        if half:
            d.add(Wedge(cx, cy, 10.5, 90, 270, fillColor=C("#E9E4DA"), strokeColor=None))
            d.add(Line(cx, cy - 10.5, cx, cy + 10.5, strokeColor=INK, strokeWidth=1.2))
    return d


def ors(W, accent, note, _narrow=False):
    """WHO oral rehydration recipe: jug + 6 tsp sugar + 1/2 tsp salt = note"""
    parts = [("1 litre water", "boiled & cooled", lambda w: _jug(w, 80 if _narrow else 96)),
             ("6 level tsp", "sugar", lambda w: _spoons(w, 6, h=80 if _narrow else 96)),
             ("½ level tsp", "salt", lambda w: _spoons(w, 1, True, h=80 if _narrow else 96))]
    if _narrow:
        cw, op = (W - 28) / 3, 14
        gh = 80
        top = Drawing(W, gh + 26)
        for i, (t, sub, g) in enumerate(parts):
            x = i * (cw + op)
            place(top, g(cw), x, 26)
            txt(top, x + cw / 2, 13, t, 8.6, FB, INK, "middle")
            txt(top, x + cw / 2, 2, sub, 8, F, GREY, "middle")
            if i < 2:
                txt(top, x + cw + op / 2, 26 + gh / 2 - 6, "+", 18, FB, accent, "middle")
        return stack([top, text_block([note], W, NB)], W, 12)
    cw, op = 82, 34
    d = Drawing(W, 128)
    for i, (t, sub, g) in enumerate(parts):
        x = 4 + i * (cw + op)
        place(d, g(cw), x, 30)
        txt(d, x + cw / 2, 15, t, 9, FB, INK, "middle")
        txt(d, x + cw / 2, 4, sub, 7.5, F, GREY, "middle")
        txt(d, x + cw + op / 2, 72, "=" if i == 2 else "+", 22, FB, accent, "middle")
    tx = 4 + 3 * (cw + op) + 4
    tb = text_block([note], W - tx, 8.2)
    place(d, tb, tx, max(0, (128 - tb.height) / 2))
    return set_narrow(d, None if W <= NW * 1.5 else ors(W and NW, accent, note, _narrow=True))
