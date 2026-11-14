import sys, math
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle,
                                PageBreak, KeepTogether, NextPageTemplate, CondPageBreak)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

import series as SR  # registers DejaVu fonts from wherever they're installed

from data import *
import diagrams as D

GREEN = colors.HexColor("#2F5D46"); INK = colors.HexColor("#22302A"); LIGHT = colors.HexColor("#EAF1EC")
AMBER = colors.HexColor("#D9A441"); RED = colors.HexColor("#B5523B"); GREY = colors.HexColor("#8A8F8C")
CREAM = colors.HexColor("#FBF7EF")

PW, PH = A4
M = 18 * mm
CW = PW - 2 * M

ss = {}
ss["body"] = ParagraphStyle("body", fontName="DejaVu", fontSize=9.4, leading=13.2, textColor=INK, spaceAfter=5)
ss["small"] = ParagraphStyle("small", parent=ss["body"], fontSize=8, leading=10.5, spaceAfter=2)
ss["h1"] = ParagraphStyle("h1", fontName="DejaVu-Bold", fontSize=20, leading=24, textColor=GREEN, spaceAfter=8,
                          spaceBefore=2)
ss["h2"] = ParagraphStyle("h2", fontName="DejaVu-Bold", fontSize=13, leading=16, textColor=GREEN, spaceBefore=10,
                          spaceAfter=5)
ss["h3"] = ParagraphStyle("h3", fontName="DejaVu-Bold", fontSize=10.5, leading=13, textColor=INK, spaceBefore=6,
                          spaceAfter=3)
ss["bullet"] = ParagraphStyle("bullet", parent=ss["body"], leftIndent=12, bulletIndent=2, spaceAfter=2.5)
ss["cell"] = ParagraphStyle("cell", fontName="DejaVu", fontSize=8.3, leading=10.4, textColor=INK)
ss["cellb"] = ParagraphStyle("cellb", parent=ss["cell"], fontName="DejaVu-Bold")
ss["cellw"] = ParagraphStyle("cellw", parent=ss["cell"], fontName="DejaVu-Bold", textColor=colors.white)
ss["caption"] = ParagraphStyle("caption", parent=ss["small"], textColor=GREY, alignment=TA_CENTER, spaceAfter=8)
ss["toc1"] = ParagraphStyle("toc1", fontName="DejaVu-Bold", fontSize=10, leading=15, textColor=GREEN)
ss["toc2"] = ParagraphStyle("toc2", fontName="DejaVu", fontSize=8.8, leading=12, leftIndent=14, textColor=INK)


def P(t, s="body"):
    return Paragraph(t, ss[s])


def bullets(items, s="bullet"):
    return [Paragraph(i, ss[s], bulletText="•") for i in items]


def numbered(items):
    return [Paragraph(i, ss["bullet"], bulletText=f"{n}.") for n, i in enumerate(items, 1)]


class H(Paragraph):
    """Heading that registers in TOC"""
    def __init__(self, text, style, level):
        super().__init__(text, ss[style])
        self.toc_level = level
        self.toc_text = text


class Doc(BaseDocTemplate):
    def afterFlowable(self, f):
        if isinstance(f, H):
            self.notify("TOCEntry", (f.toc_level, f.toc_text, self.page))


def callout(flows, fill=LIGHT, border=GREEN, title=None):
    content = []
    if title:
        content.append(Paragraph(title, ParagraphStyle("ct", parent=ss["h3"], textColor=border, spaceBefore=0)))
    content += flows
    t = Table([[content]], colWidths=[CW])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), fill), ("BOX", (0, 0), (-1, -1), 1, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


def table(data, widths, header=True, zebra=True, head_bg=GREEN):
    rows = []
    for ri, r in enumerate(data):
        row = []
        for c in r:
            if isinstance(c, str):
                row.append(Paragraph(c, ss["cellw"] if (header and ri == 0) else ss["cell"]))
            else:
                row.append(c)
        rows.append(row)
    t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3CD")),
          ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
          ("TOPPADDING", (0, 0), (-1, -1), 2.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.6),
          ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), head_bg))
    if zebra:
        for i in range(1 if header else 0, len(rows)):
            if i % 2 == 0:
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F5F8F6")))
    t.setStyle(TableStyle(st))
    return t


def fig(drawing, caption=None):
    out = [drawing]
    if caption:
        out.append(P(caption, "caption"))
    return KeepTogether(out)


# ------------------------------------------------------------------ page decorations
def on_page(c, doc):
    c.saveState()
    c.setFillColor(GREEN)
    c.rect(0, PH - 9 * mm, PW, 9 * mm, stroke=0, fill=1)
    c.setFont("DejaVu-Bold", 7.5); c.setFillColor(colors.white)
    c.drawString(M, PH - 6 * mm, "READY AT HOME  ·  VOL 1  ·  JUST ADD WATER")
    c.setFont("DejaVu", 7.5)
    c.drawRightString(PW - M, PH - 6 * mm, f"Emergency: {SR.C('emergency.slash')}")
    c.setFillColor(GREY); c.setFont("DejaVu", 7.5)
    c.drawCentredString(PW / 2, 9 * mm, f"{doc.page}")
    c.restoreState()


def on_cover(c, doc):
    c.saveState()
    c.setFillColor(GREEN); c.rect(0, 0, PW, PH, stroke=0, fill=1)
    c.setFillColor(colors.HexColor("#264C39")); c.rect(0, 0, PW, PH * 0.36, stroke=0, fill=1)
    # stylised bags
    import random
    random.seed(7)
    cols = ["#5E8C4A", "#D9A441", "#B5523B", "#C9733A", "#8DA9C4"]
    for i in range(7):
        x = M + i * (CW / 7) + 6
        y = PH * 0.12
        w, h = CW / 7 - 12, 120 + (i % 3) * 18
        c.setFillColor(colors.HexColor("#DADFE3")); c.roundRect(x, y, w, h, 4, stroke=0, fill=1)
        c.setFillColor(colors.HexColor("#C8A66A")); c.rect(x + 4, y + 4, w - 8, h * 0.62, stroke=0, fill=1)
        c.setFillColor(AMBER); c.rect(x, y + h - 14, w, 5, stroke=0, fill=1)
        c.setFillColor(colors.white); c.rect(x + 5, y + 20, w - 10, 26, stroke=0, fill=1)
        c.setFillColor(colors.HexColor(cols[i % 5])); c.rect(x + 5, y + 40, w - 10, 6, stroke=0, fill=1)
        for k in range(8):
            c.setFillColor(colors.HexColor(cols[(i + k) % 5]))
            c.circle(x + 9 + random.random() * (w - 18), y + 55 + random.random() * (h * 0.62 - 60), 2.3,
                     stroke=0, fill=1)
    c.setFillColor(AMBER); c.setFont("DejaVu-Bold", 11)
    c.drawString(M, PH - 48 * mm, "READY AT HOME  ·  VOLUME 1")
    c.setFillColor(colors.white); c.setFont("DejaVu-Bold", 38)
    c.drawString(M, PH - 66 * mm, "Just Add Water")
    c.setFont("DejaVu", 17)
    c.drawString(M, PH - 78 * mm, "Home-dehydrated emergency meals")
    c.drawString(M, PH - 87 * mm, f"from {SR.C('shop.name')} ingredients")
    c.setFont("DejaVu", 10.5); c.setFillColor(colors.HexColor("#CFE0D5"))
    lines = ["23 meal recipes  ·  16 building blocks  ·  exact grams & water (ml)",
             "Dehydrate, condition, pack, seal with oxygen absorbers, store, rotate",
             "For anyone at home with a dehydrator (oxygen absorbers optional)"]
    for i, l in enumerate(lines):
        c.drawString(M, PH - 104 * mm - i * 15, l)
    c.setFont("DejaVu", 7); c.setFillColor(colors.HexColor("#A9C2B2"))
    c.drawString(M, 16 * mm, SR.COVER_FOOTER2)
    c.drawString(M, 12 * mm, f"{SR.EDITION} · Free at readyathome.info · Any equivalent brand works · {SR.LICENCE}")
    c.restoreState()


# ------------------------------------------------------------------ build story
story = []
story.append(NextPageTemplate("main"))
story.append(PageBreak())

# Contents
story.append(P("Contents", "h1"))
toc = TableOfContents()
toc.levelStyles = [ss["toc1"], ss["toc2"]]
toc.dotsMinLevel = 0
story.append(toc)
story.append(PageBreak())

# ---------------- Part 1
story.append(H("1. How this guide works", "h1", 0))
story.append(P(f"This guide turns everyday {SR.C('shop.name')} groceries into sealed, shelf-stable meals that you cook by adding "
               "boiling water, the same idea as the shop-bought freeze-dried buckets, made at home with a dehydrator. "
               "It is built in two layers:"))
story += bullets([
    "<b>Building blocks</b> (Part 2): single ingredients you dry in bulk, such as instant rice, beef 'rocks', dried "
    "onion and tomato powder. Each has prep, cook, temperature, time and a dryness test.",
    f"<b>Meal recipes</b> (Part 3): 23 recipes that weigh those blocks plus a few dry {SR.C('shop.name')} staples into one bag "
    "per serving. Each lists exact grams, how many bags a batch makes, the water in ml and how to cook it.",
])
story.append(P("Every recipe page shows a 'batch of 4 bags' column, the building blocks you need, a diagram of "
               "what's in the bag, and the water level. The shopping list in Part 4 totals everything if you make "
               "the full set."))
story.append(callout([
    P("<b>Oxygen absorbers are optional, but they are what makes long storage work.</b> Without them, store "
      "bags or jars somewhere cool and eat within 3-6 months. With Mylar bags and absorbers, the best-before dates "
      "on each recipe apply. Absorbers are only for food that is brittle-dry (see the dryness test).", "body")],
    fill=colors.HexColor("#FFF6E0"), border=AMBER, title="Absorbers: optional but important"))
story.append(Spacer(1, 6))
story.append(H("The whole process at a glance", "h2", 1))
story.append(fig(D.process_flow(CW), "Figure 1. The twelve-step loop. Steps 4-6 (dry, test, condition) are where most "
                 "batches fail, so don't rush them."))

# Kit
story.append(H("Kit list", "h2", 1))
kit = [["Item", "Why", "Notes"],
       ["Dehydrator with temperature control", "Drying", "Needs to reach 68°C for meat. Mesh or solid sheets for small pieces."],
       ["Digital kitchen scales (1 g steps)", "Weighing each bag", "Accuracy matters: water amounts are based on weight."],
       ["Food-grade Mylar bags, 1 litre (approx. 18 × 26 cm)", "One bag = one meal", "5-mil (thick) bags resist punctures. Zip-top versions are handy."],
       ["Oxygen absorbers, 100 cc", "Remove oxygen", "Sold in sealed packs of 10-100. Keep spares in a jar."],
       ["Hair straightener or clothes iron", "Heat-sealing", "An impulse sealer is quicker if you do a lot."],
       ["Glass jars with lids", "Conditioning", "Any large clean jars (e.g. 1 L Kilner)."],
       ["Small zip bags", "Inner pouches", "For instant mash or anything kept separate in a meal."],
       ["Permanent marker + labels", "Labelling", "Write before filling."],
       ["Food-grade bucket or plastic box", "Storage", "Keeps out light, mice and crushing."],
       ["Blender or spice grinder", "Tomato powder", "Also good for crumbling dried veg for soups."]]
story.append(table(kit, [62 * mm, 36 * mm, CW - 98 * mm]))

story.append(CondPageBreak(120 * mm))
story.append(H("2. Safety rules (read first)", "h1", 0))
story.append(P("Dried food is safe because microbes can't grow without water. Most problems come from food that is "
               "not dry enough, fat that goes rancid, or meat that wasn't properly cooked before drying."))
rules = [
    "<b>Cook all meat before drying.</b> Mince must reach 71°C and chicken 74°C in the pan, before it goes in the "
    "dehydrator. Dehydrator heat alone is not enough to make raw meat safe.",
    "<b>Lean only.</b> Use 5% fat mince and skinless breast. Rinse cooked mince with boiling water. Fat goes rancid "
    "in weeks and gives an off, paint-like smell.",
    "<b>Brittle-dry before using an absorber.</b> Low oxygen plus moisture can allow dangerous bacteria (including "
    "the one that causes botulism) to grow. If it bends, it isn't ready.",
    "<b>Never home-dry eggs, cheese, butter or cream.</b> Buy powders made commercially instead (this guide uses "
    "dried skimmed milk).",
    "<b>Condition every batch</b> for 7 days in a jar to even out moisture before sealing.",
    "<b>Hands, boards and trays clean.</b> Use a separate board for raw meat. Wash trays in hot soapy water.",
    "<b>When in doubt, throw it out.</b> Discard any bag that is puffed up, smells off or rancid, or shows mould, "
    "damp patches or insects.",
    "<b>Allergens:</b> stock cubes, noodles, gravy granules and couscous contain gluten, and milk powder contains "
    "milk. Check labels if anyone in your household has allergies.",
]
story += numbered(rules)
story.append(Spacer(1, 4))
safe = [["Good for this guide", "Short-term only (jar, 1-3 months)", "Do not dry & store"],
        ["Rice, pasta, lentils, beans (cooked then dried)", "Leathery fruit, jerky with fat", "Raw eggs, cheese, butter, cream"],
        ["Vegetables, onions, peppers, mushrooms", "Nuts, seeds, trail mix (fats)", "Fatty mince or sausages"],
        ["Lean cooked mince, poached chicken breast", "Brown rice (oily bran)", "Avocado, olives, anything oily"],
        ["Tomato purée (as powder), crisp apple", "Whole-milk powder", "Anything that still bends after drying"]]
t = table(safe, [CW / 3] * 3)
t.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), GREEN), ("BACKGROUND", (1, 0), (1, 0), AMBER),
                       ("BACKGROUND", (2, 0), (2, 0), RED)]))
story.append(t)

story.append(PageBreak())
story.append(H("3. Dehydrating properly", "h1", 0))
story.append(H("Temperatures", "h2", 1))
story.append(fig(D.temp_chart(CW), "Figure 2. Drying temperatures used in this guide. Times vary with your machine, "
                 "humidity and piece size, so always use the dryness test, not just the clock."))
story.append(H("Loading trays", "h2", 1))
story.append(fig(D.tray_diagram(CW), "Figure 3. One layer, small gaps, same-size pieces. Piled food dries on the "
                 "outside and stays wet in the middle."))
story.append(fig(D.airflow_side(CW), "Figure 4. Rotate trays for even drying, especially on stacking (base-fan) models."))

story.append(PageBreak())
story.append(H("4. Is it dry? Testing and conditioning", "h1", 0))
story.append(H("The dryness test", "h2", 1))
story.append(P("Take a few pieces off the tray and let them cool for 5 minutes first, because warm food feels softer "
               "than it is. Then test:"))
story.append(fig(D.dryness_test(CW), "Figure 5. Vegetables, grains and meat should snap or shatter. Squeeze a "
                 "handful in kitchen roll: there should be no damp marks."))
story.append(H("Conditioning (7 days)", "h2", 1))
story.append(P("Even a 'dry' batch has some pieces wetter than others. Conditioning lets moisture spread out evenly "
               "so you catch wet spots before sealing."))
story.append(fig(D.conditioning(CW), "Figure 6. If the jar fogs or droplets appear, put the whole batch back in the "
                 "dehydrator for 2-4 hours, then start conditioning again."))
story.append(callout(bullets([
    "Label each jar with what's in it and the date it came off the trays.",
    "Conditioned building blocks keep in sealed jars for 1-3 months while you build up a full set to bag.",
    "Weigh the batch when it comes off the trays. Your yield tells you how much of each recipe you can make."
]), title="Tips"))

story.append(PageBreak())
story.append(H("5. Packing & sealing", "h1", 0))
story.append(fig(D.sealing_steps(CW), "Figure 7. Six steps from weighed ingredients to a sealed meal bag."))
story.append(H("Oxygen absorber sizing", "h2", 1))
story.append(fig(D.absorber_chart(CW), "Figure 8. Absorber size by container. Every meal in this guide fits a 1 litre bag "
                 "with one 100 cc absorber."))
story.append(H("Handling absorbers", "h3", 1))
story += bullets([
    "Absorbers start working as soon as they touch air. Open the pack, take out only what you'll use in 15 minutes, "
    "and seal the rest in a small jar straight away.",
    "A good absorber feels soft, like powder inside. If it feels hard and lumpy, it's used up.",
    "Line up all your filled bags first, then add absorbers and seal one after another.",
    "No absorbers? Seal the bags anyway, squeezing out as much air as possible. Store cool and eat within 3-6 months.",
])
story.append(H("Heat-sealing with a hair straightener", "h3", 1))
story += bullets([
    "Wipe the inside of the bag mouth clean. Powder in the seal causes leaks.",
    "Highest heat. Clamp 2-3 cm below the top edge for 3-5 seconds, then move along overlapping by 1 cm.",
    "Do a second seal line 1 cm below the first for safety.",
    "Check after 24 hours: bags with absorbers go tight and 'vacuum-packed'. A loose bag usually means a leaky "
    "seal, so open it, add a fresh absorber and reseal.",
])

story.append(PageBreak())
story.append(H("6. Labelling, storage & rotation", "h1", 0))
story.append(fig(D.label_template(CW), "Figure 9. Every bag gets a label like this. The water amount is the most important line."))
story.append(fig(D.storage_diagram(CW), "Figure 10. Where and how to store sealed meals."))
story.append(fig(D.rotation_diagram(CW), "Figure 11. First in, first out keeps stock fresh."))
story.append(CondPageBreak(90 * mm))
story.append(H("How long will it last?", "h2", 1))
story.append(fig(D.shelf_life_chart(CW), "Figure 12. Conservative best-before dates used on the recipe pages. Home-dried "
                 "food won't match the 25-year claims of commercial freeze-dried meals; plan to rotate."))

story.append(PageBreak())
story.append(H("7. Cooking from a bag", "h1", 0))
story.append(fig(D.rehydration(CW), "Figure 13. Two cooking methods. Each recipe says which to use."))
story += bullets([
    "<b>Measure the water.</b> The ml on each label is a starting point. Add a splash more for a looser sauce. "
    "Soups are deliberately generous.",
    "<b>Boiling water matters.</b> Lukewarm water leaves the meat and rice chewy. If you're unsure of the water "
    "source, boil it hard for 1 minute (filtered water still needs boiling for viruses).",
    "<b>Fuel saving:</b> with Method A, put the pot in a 'cosy' made from a towel, sleeping bag or insulated box. It "
    "keeps cooking with no extra gas.",
    "<b>Stir twice</b>, at the start and before eating, to break up milk powder and tomato powder clumps.",
])
story.append(H("A day of meals", "h2", 1))
story.append(fig(D.daily_plan(CW), "Figure 14. A simple day from three bags. Typical values; see each recipe for exact numbers."))
story.append(P("Store at least <b>3 litres of water per person per day</b> (about 2 L to drink, plus about 1 L to cook "
               "these meals). For a family of four for one week, that is about 84 litres."))

# ---------------- Part 2 Building blocks
story.append(PageBreak())
story.append(H("Part 2: Building blocks", "h1", 0))
story.append(P("Dry these in bulk, condition them, then keep each in a labelled jar until you assemble meals. "
               "The table shows roughly what you get back. Dried food weighs a fraction of fresh."))
yt = [["Building block", f"Buy ({SR.C('shop.name')})", "Raw in", "Dry out", "°C", "Hours"]]
for b in BLOCKS:
    yt.append([f"<b>{b['name']}</b>", b["buy"], f"{b['raw']} g", f"~{b['dry']} g", str(b["temp"]), b["hours"]])
story.append(table(yt, [38 * mm, 66 * mm, 16 * mm, 17 * mm, 11 * mm, CW - 148 * mm]))
story.append(P("Raw weights for tinned beans are drained weight. Yields are typical; yours will vary.", "small"))

for b in BLOCKS:
    blk = []
    head = Table([[Paragraph(b["name"], ParagraphStyle("bh", fontName="DejaVu-Bold", fontSize=12, textColor=colors.white,
                                                         leading=14)),
                   Paragraph(f"{b['temp']}°C  ·  {b['hours']} h  ·  {b['raw']} g in -> ~{b['dry']} g out",
                             ParagraphStyle("bh2", fontName="DejaVu-Bold", fontSize=8.5, textColor=colors.white,
                                            leading=11, alignment=2))]],
                 colWidths=[CW * 0.5, CW * 0.5])
    head.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), GREEN), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                              ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    blk.append(Spacer(1, 8))
    blk.append(H(b["name"], "h3", 1) if False else head)
    blk.append(Spacer(1, 4))
    blk.append(P(f"<b>Buy:</b> {b['buy']} ({b['raw']} g makes about {b['dry']} g dried)", "body"))
    steps = [("Prep", s) for s in b["prep"]] + [("Cook", s) for s in b["cook"]] + [
        ("Dry", f"Spread in a single layer. Dehydrate at <b>{b['temp']}°C for {b['hours']} hours</b>, rotating trays every 2-3 hours."),
        ("Test", b["test"]),
        ("Condition", "Cool, then jar for 7 days, shaking daily. If the jar fogs, dry for 2-4 more hours."),
        ("Store", "Sealed jar (up to 3 months) or straight into meal bags.")]
    rows = [[Paragraph(f"<b>{n}</b>", ss["cell"]), Paragraph(k, ss["cellb"]), Paragraph(s, ss["cell"])]
            for n, (k, s) in enumerate(steps, 1)]
    st = Table(rows, colWidths=[8 * mm, 24 * mm, CW - 32 * mm])
    st.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.3,
                                                                    colors.HexColor("#D5DDD8")),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                            ("TEXTCOLOR", (0, 0), (0, -1), GREEN)]))
    blk.append(st)
    if b["tip"]:
        blk.append(Spacer(1, 3))
        blk.append(P(f"<b>Tip:</b> {b['tip']}", "small"))
    story.append(KeepTogether(blk))

# ---------------- Part 3 recipes
story.append(PageBreak())
story.append(H("Part 3: Meal recipes", "h1", 0))
story.append(P("Each recipe is <b>one serving per bag</b>, with quantities for a batch of 4 bags. Scale up as you like. "
               "Make the building blocks first, then assemble meals in one sitting."))
idx = [["#", "Recipe", "Type", "Dry g", "kcal", "Water", "Method", "Tier"]]
for i, r in enumerate(RECIPES, 1):
    dry, kcal, water = recipe_calcs(r)
    idx.append([str(i), f"<b>{r['name']}</b>", r["cat"], str(dry), str(kcal), f"{water} ml",
                "Simmer" if r["method"] == "B" else "Pour", str(r["tier"])])
story.append(table(idx, [8 * mm, 58 * mm, 30 * mm, 13 * mm, 13 * mm, 17 * mm, 15 * mm, CW - 154 * mm]))
story.append(Spacer(1, 6))
tier_rows = [["Tier", "What's in it", "Best before on label"]]
for k, (n, desc, bb, c) in TIERS.items():
    tier_rows.append([f"<b>{n}</b>", desc, bb])
story.append(table(tier_rows, [20 * mm, 70 * mm, CW - 90 * mm]))
story.append(P("kcal are approximate, calculated from typical values for each ingredient.", "small"))


def tier_badge(t):
    n, desc, bb, c = TIERS[t]
    tb = Table([[Paragraph(f"<b>{n}</b>  {bb}", ParagraphStyle("tb", fontName="DejaVu", fontSize=8,
                                                                 textColor=colors.white, leading=10))]])
    tb.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(c)),
                            ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return tb


for i, r in enumerate(RECIPES, 1):
    story.append(PageBreak())
    dry, kcal, water = recipe_calcs(r)
    story.append(H(f"{i}. {r['name']}", "h1", 1))
    meta = Table([[Paragraph(f"<b>{r['cat']}</b>  ·  1 serving per bag  ·  ~{kcal} kcal  ·  {dry} g dry",
                             ss["body"]), tier_badge(r["tier"])]], colWidths=[CW * 0.6, CW * 0.4])
    meta.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(meta)
    story.append(Spacer(1, 4))
    story.append(P("<b>What's in the bag</b> (by weight)", "small"))
    story.append(D.composition_bar(r["items"], INGR, GROUP_COLOURS, GROUP_NAMES, CW))
    # ingredients table
    rows = [["Ingredient", "Per bag", "Batch of 4", "Note"]]
    for k, g, note in r["items"]:
        rows.append([f"<b>{INGR[k][0]}</b>", f"{g} g", f"{g * 4} g", note])
    rows.append(["<b>Total dry weight</b>", f"<b>{dry} g</b>", f"<b>{dry * 4} g</b>", ""])
    story.append(Spacer(1, 4))
    story.append(table(rows, [70 * mm, 17 * mm, 20 * mm, CW - 107 * mm]))
    # prep blocks
    story.append(P("Step 1: Prepare & dehydrate the building blocks", "h3"))
    blk_rows = [["Block", "Need (4 bags)", "Buy about", "Prep & cook (summary)", "Dry"]]
    for k, g, _ in r["items"]:
        if INGR[k][1] != "B":
            continue
        b = BLOCK_BY_KEY[k]
        need = g * 4
        raw = int(math.ceil(need * b["raw"] / b["dry"] / 10.0) * 10)
        how = b["short"]
        blk_rows.append([f"<b>{b['name']}</b>", f"{need} g", f"{raw} g raw", how, f"{b['temp']}°C, {b['hours']} h"])
    story.append(table(blk_rows, [34 * mm, 19 * mm, 18 * mm, CW - 98 * mm, 27 * mm], head_bg=colors.HexColor("#5E8C4A")))
    story.append(P("Full method, dryness test and tips for each block are in Part 2. Condition every block for 7 days "
                   "before packing.", "small"))
    # assemble
    story.append(P("Step 2: Assemble, seal & label", "h3"))
    asm = [
        "Set out 4 Mylar bags (1 L) and label them first: name, date, best-before, "
        f"<b>{water} ml</b>, and the method.",
        "For each bag, weigh every ingredient into a bowl using the 'Per bag' column. Crumble stock cubes, mix, then "
        "funnel into the bag.",
    ]
    if any(k == "mash" and n for k, g, n in r["items"]):
        asm.append("Put the instant mash in its own small zip bag, sealed, and drop it into the Mylar bag.")
    asm += [
        "Tap the bag down, leave 5 cm headspace, add one <b>100 cc oxygen absorber</b> on top (optional).",
        "Squeeze out the air and heat-seal twice, 2-3 cm below the top. Check the bags are tight after 24 hours.",
    ]
    story += numbered(asm)
    # cook box
    method_txt = ("<b>Simmer:</b> put the contents and the water in a pot, bring to the boil and simmer gently "
                  f"for <b>{r['stand']} minutes</b>, stirring. Rest 5 minutes with the lid on."
                  if r["method"] == "B" else
                  "<b>Pour & stand:</b> empty into a pot or bowl, pour over the boiling water, stir, cover and "
                  f"stand for <b>{r['stand']} minutes</b> (wrap in a towel). Stir and serve.")
    wtxt = f"<b>{water} ml boiling water</b>"
    if r.get("water_override"):
        wtxt += f" ({r['water_override'][1]})"
    cook_flows = [P(wtxt, "body"), P(method_txt, "body")]
    if r["serve"]:
        cook_flows.append(P(f"<b>Tip:</b> {r['serve']}", "small"))
    ct = Table([[D.water_gauge(water), cook_flows]], colWidths=[34 * mm, CW - 34 * mm])
    ct.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF4F9")),
                            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#8DA9C4")),
                            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                            ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story.append(Spacer(1, 4))
    story.append(KeepTogether([P("To cook (print this on the label)", "h3"), ct]))

# ---------------- Part 4 shopping list
story.append(PageBreak())
story.append(H("Part 4: Master shopping list", "h1", 0))
story.append(P("Totals for making <b>every recipe once as a batch of 4</b>: 92 bags (about a month of meals for one "
               "person, or a week for a family of four at three meals a day). Building-block quantities are converted "
               "back to what you buy raw. Round up to pack sizes."))
need = {}
for r in RECIPES:
    for k, g, _ in r["items"]:
        need[k] = need.get(k, 0) + g * 4
rows = [[f"Buy at {SR.C('shop.name')}", "For", "Dried needed", "Buy (approx.)"]]
for b in BLOCKS:
    if b["key"] in need:
        n = need[b["key"]]
        raw = int(math.ceil(n * b["raw"] / b["dry"] / 50.0) * 50)
        rows.append([b["buy"], b["name"], f"{n} g", f"{raw/1000:.2f} kg".replace(".00", "") if raw >= 1000 else f"{raw} g"])
for k in ["oats", "couscous", "noodles", "mash", "milk", "sugar", "raisins", "banana", "stock", "gravy"]:
    if k in need:
        n = need[k]
        extra = ""
        if k == "stock":
            extra = f" (~{math.ceil(n / 10)} cubes)"
        rows.append([INGR[k][0], "Use as bought", f"{n} g", f"{int(math.ceil(n / 50.0) * 50)} g{extra}"])
story.append(table(rows, [70 * mm, 46 * mm, 25 * mm, CW - 141 * mm]))
story.append(Spacer(1, 6))
story.append(P("Spice cupboard (small jars cover the whole set)", "h3"))
story.append(P("Mild curry powder, chilli powder, ground cumin, paprika, turmeric, ground cinnamon, nutmeg, dried "
               "thyme, mixed herbs, dried parsley, garlic granules, Chinese five spice, black pepper, salt."))
story.append(P("Packaging (for 92 bags)", "h3"))
story += bullets(["100 × 1 litre food-grade Mylar bags (spares for mistakes)",
                  "100 × 100 cc oxygen absorbers (bought in sealed packs of 10-20, so they aren't wasted)",
                  "Small zip bags for the 4 shepherd's pie mash pouches",
                  "2-3 food-grade buckets with lids, labels and a marker"])

# ---------------- Inventory log
story.append(PageBreak())
story.append(H("Part 5: Stock log", "h1", 0))
story.append(P("Print this page and keep it on the storage bucket. Tick bags out as you eat them."))
log = [["Recipe", "Bags", "Packed", "Best before", "Location", "Eaten"]]
for _ in range(26):
    log.append(["", "", "", "", "", ""])
lt = table(log, [62 * mm, 14 * mm, 24 * mm, 26 * mm, 30 * mm, CW - 156 * mm], zebra=True)
lt.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F5F8F6")]),
                        ("TOPPADDING", (0, 1), (-1, -1), 7), ("BOTTOMPADDING", (0, 1), (-1, -1), 7)]))
story.append(lt)
story.append(Spacer(1, 10))
story.append(P("This guide gives general food-preservation guidance based on common home-drying practice. Home "
               "dehydrated food does not have the shelf life of commercial freeze-dried food. Inspect every bag "
               "before eating and follow the safety rules in Section 2.", "small"))

# ------------------------------------------------------------------ doc
story.append(PageBreak())
story += SR.render(SR.back_page(1), SR.make_styles(GREEN), GREEN)
import os
OUT = os.path.join(os.environ.get("RAH_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")), "RAH-01-Just-Add-Water.pdf")
doc = Doc(OUT, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=16 * mm, bottomMargin=16 * mm,
          title="READY AT HOME Vol 1: Just Add Water", author="Ready at Home series",
          subject=f"Survival food prep with a home dehydrator and {SR.C('shop.name')} ingredients")
frame = Frame(M, 16 * mm, CW, PH - 32 * mm, id="f")
doc.addPageTemplates([PageTemplate("cover", frames=[Frame(0, 0, PW, PH)], onPage=on_cover),
                      PageTemplate("main", frames=[frame], onPage=on_page)])
doc.multiBuild(story)
print("ok", OUT)
