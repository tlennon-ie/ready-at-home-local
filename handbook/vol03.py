from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, Polygon, Ellipse

A = colors.HexColor("#1C7C8C")
VOL = dict(num=3, file="RAH-03-Water-and-Sanitation.pdf",
           cover_lines=["How much water to store, and how to keep it fresh",
                        "Filtering, boiling and disinfecting water you're unsure of",
                        "Toilets and hygiene when the taps stop"])


def water_needs(W):
    rows = [("1 person, 3 days", 9, "#7FB3BD"), ("1 person, 1 week", 21, "#4F98A6"),
            ("Family of 4, 3 days", 36, "#2E8595"), ("Family of 4, 1 week", 84, "#1C7C8C"),
            ("Family of 4, 2 weeks", 168, "#145C68")]
    return G.bars(rows, W, unit=" L", maxv=190, label_w=150)


TREAT = [("1. SETTLE & PRE-FILTER", "Let murky water stand, then pour through a clean cloth or coffee filter. "
          "Removes silt so the next steps work.", "#9CC6CE", "bucket"),
         ("2. FILTER", "Sawyer Mini / LifeStraw. Removes bacteria and parasites. Does NOT remove viruses, "
          "chemicals or fuel.", "#4F98A6", "drop"),
         ("3. BOIL", "Bring to a rolling boil (an automatic kettle is fine). Kills bacteria, viruses and parasites. "
          "Let it cool before drinking.", "#1C7C8C", "pot"),
         ("OR DISINFECT", "Only if you can't boil: unscented household bleach, 2 drops per litre, stir, wait 30 "
          "minutes. Or purification tablets per the pack.", "#145C68", "pill")]


def treatment_ladder(W, narrow=False):
    if narrow:
        parts = []
        for i, (t, body, c, ic) in enumerate(TREAT):
            col = colors.HexColor(c)
            bl = G.wr(body, G.NB, W - 58)
            h = 26 + max(44, len(bl) * G.NB * 1.28 + 12)
            p = Drawing(W, h)
            G.box(p, 0.6, 0.6, W - 1.2, h - 1.2, fill=colors.white, stroke=col, sw=1.4)
            p.add(Rect(0, h - 22, W, 22, rx=6, ry=6, fillColor=col, strokeColor=None))
            p.add(Rect(0, h - 22, W, 8, fillColor=col, strokeColor=None))
            G.txt(p, 10, h - 15, t, G.NT, G.FB, colors.white)
            G.icon(p, ic, 7, h - 64, None, 0.85)
            y = h - 22 - 8 - G.NB * 0.8
            for ln in bl:
                G.txt(p, 50, y, ln, G.NB)
                y -= G.NB * 1.28
            parts.append(p)
        return G.stack(parts, W, 6)
    bw = (W - 30) / 4
    bls = [G.wr(body, 7.8, bw - 16) for _, body, _, _ in TREAT]
    H = 36 + 66 + max(len(b) for b in bls) * 9.75 + 6
    d = Drawing(W, H)
    for i, (t, body, c, ic) in enumerate(TREAT):
        x = i * (bw + 10)
        col = colors.HexColor(c)
        G.box(d, x + 0.6, 0.6, bw - 1.2, H - 1.2, fill=colors.white, stroke=col, sw=1.4)
        d.add(Rect(x, H - 36, bw, 36, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(x, H - 36, bw, 8, fillColor=col, strokeColor=None))
        G.vlines(d, x + bw / 2, H - 18, G.wr(t, 8.6, bw - 12, G.FB), 8.6, G.FB, colors.white, "middle", 10)
        G.icon(d, ic, x + bw / 2 - 18, H - 86, None, 0.9)
        y = H - 104
        for ln in bls[i]:
            G.txt(d, x + 8, y, ln, 7.8)
            y -= 9.75
        if i < 2:
            G.arrow(d, x + bw + 1, H - 68, x + bw + 9, H - 68, col=G.INK)
    return G.set_narrow(d, treatment_ladder(G.NW, True))


def _bucket(d, x, y, lab, col, s=1.0):
    """a bucket 90 wide, title above, with its bottom-left at (x, y)"""
    d.add(Polygon([x, y + 90 * s, x + 90 * s, y + 90 * s, x + 80 * s, y, x + 10 * s, y], fillColor=colors.HexColor(col),
                  strokeColor=G.INK))
    d.add(Ellipse(x + 45 * s, y + 92 * s, 48 * s, 7 * s, fillColor=colors.HexColor("#E9E2D2"), strokeColor=G.INK))
    d.add(Ellipse(x + 45 * s, y + 92 * s, 30 * s, 4 * s, fillColor=colors.HexColor("#7A6A55"), strokeColor=None))
    if lab:
        G.txt(d, x + 45 * s, y + 92 * s + 18, lab, 9.5, G.FB, G.INK, "middle")


BUCKETS = [("BUCKET 1: PEE", "Empty down a drain or onto the garden, away from wells.", "#D9A441"),
           ("BUCKET 2: POO", "Lined with 2 bin bags. Cover each use with a cup of sawdust, cat litter or shredded "
            "paper. Lid on.", "#8A6A2F")]
BUCKET_NOTE = "Keeping pee separate means far less smell and fewer bags. Wash hands after every use."


def two_bucket(W, narrow=False):
    if narrow:
        parts = []
        for lab, sub, col in BUCKETS:
            t = G.text_block([(lab, G.FB, G.INK), sub], W - 84, G.NB, 4)
            p = Drawing(W, max(80, t.height + 4))
            _bucket(p, 4, (p.height - 72) / 2, None, col, 0.72)
            G.place(p, t, 82, (p.height - t.height) / 2)
            parts.append(p)
        parts.append(G.text_block([(BUCKET_NOTE, G.FB, A)], W, G.NB))
        return G.stack(parts, W, 10)
    H = 160
    d = Drawing(W, H)
    for i, (lab, sub, col) in enumerate(BUCKETS):
        x = 24 + i * (W / 2)
        _bucket(d, x, 32, lab, col)
        t = G.text_block([sub], W / 2 - 140, 8.2)
        G.place(d, t, x + 104, 82 - t.height / 2)
    G.txt(d, W / 2, 8, BUCKET_NOTE, 8.2, G.FB, A, "middle")
    return G.set_narrow(d, two_bucket(G.NW, True))


CYL_STEPS = [C("v03.cylinder_off"), "Turn off the cold feed to the cylinder.",
             "Attach a hose to the drain valve and run it into clean containers.",
             "Let it cool; boil or filter before drinking.",
             "Refill the cylinder before switching the heat back on."]


def _cylinder(w):
    d = Drawing(w, 156)
    cx = w / 2
    d.add(Rect(cx - 35, 30, 70, 120, rx=30, ry=30, fillColor=colors.HexColor("#C8743A"), strokeColor=G.INK))
    G.txt(d, cx, 100, "Hot water", 8.5, G.FB, colors.white, "middle")
    G.txt(d, cx, 89, "cylinder", 8.5, G.FB, colors.white, "middle")
    G.txt(d, cx, 74, "~120 L", 10, G.FB, colors.white, "middle")
    d.add(Line(cx, 30, cx, 20, strokeColor=G.INK, strokeWidth=3))
    d.add(Rect(cx - 7, 16, 14, 6, fillColor=G.RED, strokeColor=None))
    G.txt(d, cx, 4, "drain valve (bottom)", 7.5, G.F, G.INK, "middle")
    return d


def hot_cylinder(W, narrow=False):
    if narrow:
        return G.stack([_cylinder(W), G.numbered_list(CYL_STEPS, W, A, G.NB, gap=6)], W, 14)
    d = G.side_by_side(_cylinder(160), G.numbered_list(CYL_STEPS, W - 186, A, 8.4, gap=9), W, 26)
    return G.set_narrow(d, hot_cylinder(G.NW, True))


content = [
    ("h1", "1. How much water you need"),
    ("p", "Plan on at least <b>3 litres per person per day</b> for drinking and food, plus more for washing. "
          "Children, nursing mothers, sick people and anyone working hard need more. Don't forget pets "
          "(roughly 50 ml per kg of dog per day)."),
    ("fig", water_needs(CW), "Figure 1. Drinking and cooking water only, at 3 L per person per day."),
    ("callout", C("v03.rural_title"), C("v03.rural_text"), "warn"),
    ("h2", "A simple home water store"),
    ("side", "wt-barrels", [
        ("p", "For a family, two 20-litre food-grade water containers plus a gravity filter covers most outages "
              "and gives you a way to make more safe water once they run low."),
        ("bullets", ["<b>2 × 20 L containers</b> (blue or white, marked food-grade or 'for drinking water'), with a "
                     "tap. Fill from the mains, add a date label, and refresh every 6 months.",
                     "Keep them somewhere cool and dark, off concrete, away from fuel and chemicals.",
                     "A full 20 L container weighs 20 kg: keep them low down, where you'll use them.",
                     "Add a crate of sealed bottled water for grab bags and the car.",
                     "Know where your <b>stopcock</b> is (Volume 7). If pipes burst you'll want to close it fast; "
                     "if you're on mains, also find the outside box near the boundary."]),
    ], 0.32),
    ("side", "wt-filter", [
        ("h3", "Gravity filters"),
        ("p", "A gravity filter (two stacked chambers: pour water in the top, clean water drips into the bottom) "
              "makes 10-20 litres a day with no power."),
        ("bullets", ["Ceramic candle filters (e.g. Doulton/British Berkefeld) and 'Berkey'-style systems are common. "
                     "Look for independent test results (e.g. NSF/ANSI 42, 53 or 401) rather than marketing claims.",
                     "Most remove bacteria and parasites but not viruses. For rain, stream or flood-affected water, "
                     "filter <b>and</b> then boil or use tablets.",
                     "Prime and clean the elements as the instructions say, and keep a spare set."]),
    ], 0.28, 58),
    ("h2", "Storing water"),
    ("table", [["Option", "Shelf life", "Tips"],
               ["Bottled water (sealed)", "Use-by on bottle (often 1-2 years)", "Easiest. Rotate: drink the oldest "
                "and replace."],
               ["Tap water in food-grade jerry cans", "6 months", "Wash containers with a little unscented bleach and "
                "rinse. Fill to the top, cap, date."],
               ["Large drums (25-200 L)", "6-12 months", "Food-grade only (blue drums). Use a siphon or tap. Keep off "
                "concrete floors."],
               ["Bath filled before a storm", "Days", "For flushing and washing, not drinking (unless the bath is "
                "spotless and you treat it)."]],
     [0.3, 0.25, 0.45]),
    ("bullets", ["Store in the dark, away from fuel, paint and chemicals (plastic absorbs smells).",
                 "Never reuse milk or juice cartons: they can't be cleaned well enough.",
                 "Label every container with the fill date."]),
    ("h2", "Hidden water already in your house"),
    ("fig", hot_cylinder(CW), "Figure 2. A hot water cylinder can hold over 100 litres."),
    ("bullets", [C("v03.attic_tank"), "Ice cubes and frozen bottles in the freezer.",
                 "Liquid in tinned vegetables and fruit.", "Never drink from toilet bowls, radiators or the heating "
                 "system: it's full of chemicals."]),
    ("pb",),
    ("h1", "2. Making water safe"),
    ("p", "If the mains supply is affected, or you're using rain, stream or well water, treat it before drinking, "
          "brushing teeth, washing food or making baby bottles."),
    ("fig", treatment_ladder(CW), "Figure 3. The treatment ladder. Filtering then boiling is the safest combination."),
    ("callout", "Using bleach correctly",
     ["Use plain, unscented household bleach (sodium hypochlorite). No added cleaners, scents or 'thick' formulas.",
      "2 drops per litre of clear water (4 drops if cloudy or very cold). Stir, wait 30 minutes.",
      "It should smell faintly of chlorine. If not, repeat and wait another 15 minutes.",
      "Bleach and filters don't remove chemicals, fuel or flood contamination. Don't drink flood water."], "warn"),
    ("imgrow", [("wt-boil", "Boiling: a full rolling boil for 1 minute."),
                ("wt-stream", "Stream water: collect from flowing water, pre-filter, then filter and boil.")], None),
    ("callout", "Water purification tablets", ["Chlorine dioxide tablets (e.g. Katadyn Micropur Forte, Aquatabs "
                                               "MicroPur) are the best all-round choice: they work against bacteria, "
                                               "viruses and most parasites.",
                                               "Follow the pack exactly; most need 30 minutes, some up to 4 hours for "
                                               "full protection against parasites.",
                                               "Iodine tablets are no longer recommended for regular use, and not at "
                                               "all in pregnancy or with thyroid conditions."], "tip"),
    ("h2", "Using a Sawyer Mini or similar filter"),
    ("steps", ["Fill the squeeze pouch with the clearest water you can find (pre-filter through cloth if murky).",
               "Screw on the filter. Squeeze clean water into a clean container, or drink through it.",
               "Keep 'dirty' and 'clean' threads and containers separate.",
               "Backflush with the syringe and clean water when the flow slows.",
               "Don't let it freeze when wet: ice can crack the fibres invisibly. Keep it in a pocket in winter."]),
] + CBLOCK("v03.water_notices") + [
    ("h2", "Collecting rainwater"),
    ("side", "wt-rainbutt", [
        ("bullets", [C("v03.rain_butt"),
                     "Let the first few minutes of rain run to waste: it washes dust and droppings off the roof.",
                     "Keep a lid on (mosquitoes, leaves, children).",
                     "Untreated rainwater is ideal for flushing, washing clothes and cleaning.",
                     "To drink it: filter, then boil or use tablets."]),
    ], 0.3),
    ("h2", "Condensation traps and solar stills"),
    ("side", "wt-solarstill", [
        ("p", "A clear plastic sheet over a pit or bowl, with a cup in the middle, collects water that "
              "evaporates and condenses. It does work, and it's a good thing to show children, but be realistic: "
              + C("v03.still_yield") + " Rain collection gives you far more for far less effort."),
    ], 0.3, 55),
    ("small", "<b>Going further.</b> Sizing a rain tank to your roof and rainfall, first-flush diverters and a daily "
              "water budget for months: Volume 16, section 2."),
    ("pb",),
    ("h1", "3. Toilets without running water"),
    ("fig", G.decision_tree([
        ("Are the drains and sewer (or septic tank) working?",
         "Flush by pouring about 5-8 litres of grey or rainwater quickly into the bowl.", "#1C7C8C"),
        ("Is there flooding, or have drains backed up?",
         "Don't flush or use sinks. Use the two-bucket system below.", "#B3261E"),
    ], CW, A, "Not sure? Use the two-bucket system until you are.", "#4D5A63"),
     "Figure 4. Can I still flush?"),
    ("fig", two_bucket(CW), "Figure 5. The two-bucket toilet."),
    ("table", [["Toilet kit", "Amount for a family of 4, 1 week"],
               ["Two buckets with tight lids (or a camping toilet)", "2"],
               ["Heavy-duty bin bags", "1 roll (20+)"],
               ["Sawdust, cat litter or peat", "1 large bag"],
               ["Toilet roll", "8-12 rolls"],
               ["Disinfectant, gloves, hand sanitiser", "1 each"]], [0.6, 0.4]),
    ("bullets", ["Tie off full bags, double-bag them and store in a lidded wheelie bin away from the house.",
                 "Don't put human waste in a compost bin or bury it near a well, stream or vegetable patch.",
                 "Babies' nappies: same as above. Store extra nappies and wipes."]),
    ("small", "<b>Going further.</b> Toilets and waste when water is off for months: Volume 16, section 7."),
    ("h1", "4. Hygiene when water is short"),
    ("fig", G.icon_grid([("tap", "Handwashing station", "Jerry can with a tap, a basin and soap by the toilet and "
                          "kitchen. Hands after toilet and before food: always."),
                         ("drop", "Hand sanitiser", "60%+ alcohol. Fine when hands aren't visibly dirty."),
                         ("bucket", "Grey water", "Reuse washing-up and wash water to flush the toilet."),
                         ("pot", "Washing up", "Paper plates save water. Wash in one basin, rinse in a second with a "
                          "capful of bleach."),
                         ("person", "Body wash", "Basin wash or wet wipes. Prioritise hands, face, armpits, groin, feet."),
                         ("smile", "Teeth", "Use treated or bottled water."),
                         ("bag", "Rubbish", "Bag tightly, keep lids on bins; flies spread illness fast."),
                         ("thermo", "Tummy bugs", "Spread fast without water. Bleach-clean toilet area daily (Vol 6).")],
                        CW, A, cols=4, cell_h=92),
     "Figure 6. Staying clean on a few litres a day."),
]
