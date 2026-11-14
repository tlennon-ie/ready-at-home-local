from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle

A = colors.HexColor("#6E7A1E")
VOL = dict(num=10, file="RAH-10-Grab-Bags-and-Kits.pdf",
           cover_lines=["A 72-hour grab bag for every person",
                        "A low-key car bag, plus baby, child and pet kits",
                        "Emergency cash, packing, and keeping it all in date"])


PACK = [("#C9D18A", "TOP", "rain jacket, first-aid kit, headtorch, snacks: things you need quickly."),
        ("#6E7A1E", "MIDDLE, against your back", "water, food, stove: the heaviest things."),
        ("#B5BE6A", "BOTTOM", "sleeping bag, spare clothes: light and bulky.")]


def _pack_pic(w):
    """side view: wearer's back on the left, pack zones against it"""
    d = Drawing(w, 206)
    x = w / 2 - 58
    # wearer (side silhouette strip) and straps
    d.add(Rect(x, 6, 18, 188, rx=9, ry=9, fillColor=colors.HexColor("#D5D9BB"), strokeColor=None))
    G.txt(d, x + 9, 196, "your back", 7.5, G.F, G.GREY, "middle")
    # pack body
    px, pw = x + 22, 96
    d.add(Rect(px, 14, pw, 172, rx=22, ry=22, fillColor=colors.HexColor("#E7EAD6"), strokeColor=G.INK,
               strokeWidth=1.5))
    zones = [(124, 56, 0), (66, 56, 1), (20, 44, 2)]
    for y, h, i in zones:
        d.add(Rect(px + 6, y, pw - 12, h - 4, rx=8, ry=8, fillColor=colors.HexColor(PACK[i][0]), strokeColor=None))
    # heaviest load hugs the back: darker block on the back side of the middle zone
    d.add(Rect(px + 6, 66, 44, 52, rx=8, ry=8, fillColor=colors.HexColor("#4E5715"), strokeColor=None))
    for y, h, i in zones:
        G.badge(d, px + pw / 2 + (20 if i == 1 else 0), y + h / 2 - 2, i + 1, G.INK)
    # hip belt
    d.add(Rect(x - 2, 28, 26, 7, rx=3, ry=3, fillColor=G.INK, strokeColor=None))
    return d


def _pack_key(w, size):
    parts = []
    lead = size * 1.25
    for i, (c, t, body) in enumerate(PACK):
        ls = G.wr(t + ": " + body, size, w - 24)
        h = len(ls) * lead + 2
        p = Drawing(w, h)
        G.badge(p, 9, h - size * 0.8 - 1 + size * 0.36, i + 1, G.INK)
        y = h - size * 0.8 - 1
        for k, ln in enumerate(ls):
            if k == 0:
                G.txt(p, 22, y, t + ":", size, G.FB, G.INK)
                G.txt(p, 22 + G.tw(t + ": ", size, G.FB), y, ln[len(t) + 2:], size)
            else:
                G.txt(p, 22, y, ln, size)
            y -= lead
        parts.append(p)
    parts.append(G.text_block([("Aim for under 10-15% of your body weight.", G.FB, A)], w, size))
    return G.stack(parts, w, 12)


def packing(W, narrow=False):
    if narrow:
        return G.stack([_pack_pic(W), _pack_key(W, G.NB)], W, 12)
    d = G.side_by_side(_pack_pic(170), _pack_key(W - 200, 8.6), W, 30)
    return G.set_narrow(d, packing(G.NW, True))


adult = ["Water: 3 L (bottles) + filter (Sawyer/LifeStraw)", "Food: 3 days, no-cook (bars, nuts, meal bags)",
         "Headtorch + spare batteries", "Power bank (charged) + cables", "Wind-up or battery radio",
         "First-aid kit (Vol 5) + personal medicines (7 days)", "Copies of documents + contact card (Vol 9)",
         f"Cash in small notes and coins ({money(100, 200)}, Section 4)", "Warm layers, hat, gloves, spare socks & underwear",
         "Waterproof jacket", "Foil blanket / bivvy bag", "Multi-tool or knife", "Whistle",
         "Hand sanitiser, wipes, toilet roll", "Toothbrush, toothpaste, period products", "Face masks (a few)",
         "Spare glasses / contact lenses", "Lighter + ferro rod", "Duct tape (wrapped round a pen)",
         "Notebook and pencil", "Bin bags (rain cover, seat, toilet)", "Spare house and car keys",
         "Phone numbers written down", "Small sewing kit, safety pins"]
child = ["Their own small backpack", "Comfort toy or blanket", "Snacks they like + water bottle",
         "Change of clothes, warm layer", "Torch (fun one) + spare batteries", "Card with parent names, numbers, "
         "address", "Small games, colouring book, cards", "Medicines and allergy info", "Whistle on a lanyard"]
baby = ["Nappies (3 days, ~25) + wipes + bags", "Formula/ready-to-feed + sterile bottles", "Bottled water for formula",
        "Baby paracetamol/ibuprofen (check label)", "Spare clothes ×3, hat, blanket", "Sling or carrier",
        "Nappy cream, muslins", "Small toys, dummy (and spare)"]
pet = ["Food (3 days) + bowls", "Water (about 50 ml per kg per day for dogs)", "Lead, harness, muzzle if needed",
       "Carrier for cats/small pets", "Medicines + vet records", "Microchip number + photo of pet",
       "Poo bags / litter + tray", "Blanket and a favourite toy"]
car = ["Ice scraper + de-icer", "Shovel (folding)", "Jump leads or jump starter", "High-vis vest for each seat",
       "Warning triangle", "Torch + batteries", "Blanket / sleeping bag", "Water + snacks", "Phone charger (12 V)",
       "First-aid kit", "Tow rope", "Tyre inflator / puncture kit", "Bag of grit or cat litter (grip)",
       "Wellies or boots", "Paper map", "Spare fuse set"]

content = [
    ("h1", "1. What a grab bag is for"),
    ("p", "A grab bag (sometimes called a bug-out bag) lets you leave home in minutes, because of fire, flooding, a gas leak, or being told to "
          "evacuate, and look after yourself for about three days. Keep one per person, near the door you'd leave by."),
    ("fig", G.icon_grid([("bag", "One each", "Everyone carries their own. Children's bags are lighter."),
                         ("clock", "Grab in 2 min", "Packed, near the exit, not buried in the attic."),
                         ("check", "Check quarterly", "Clothes fit, food in date, batteries charged (Vol 0)."),
                         ("doc", "Plan inside", "A copy of your household plan and contacts.")], CW, A, cols=4),
     None),
    ("h1", "2. Adult 72-hour grab bag"),
    ("checklist", adult, 2),
] + CEXTRA("v10.after_adult") + [
    ("fig", packing(CW), "Figure 1. Packing a backpack: heavy items close to your back and in the middle."),
    ("h1", "3. A low-key car bag"),
    ("side", "gb-gymbag", [
        ("p", "A plain sports holdall in the boot draws no attention and doesn't look like a 'survival kit' to anyone "
              "glancing into the car. It's the bag that gets you home if you're stranded or the roads close."),
        ("bullets", ["Water (2 L) and a few energy bars, rotated every 6 months",
                     "Warm layer, hat, gloves, spare socks, a cheap rain poncho",
                     "Comfortable walking shoes if you drive in work shoes",
                     "Headtorch, power bank and charging cable",
                     "Small first-aid kit, personal medicines for 2-3 days",
                     "Foil blanket, a few hand warmers",
                     f"{money(50, 100)} in small notes and coins, a paper map of your area",
                     "Phone numbers written on a card"]),
    ], 0.32),
    ("h1", "4. Emergency cash"),
    ("p", "Card machines and ATMs stop working in a power cut or network outage. Shops that stay open may only "
          "take cash. A small reserve covers fuel, food and a taxi or B&B if you need to leave."),
    ("table", [["Where", "How much", "Tips"],
               ["At home", f"{money(500, 1000)} for a family", C("v10.cash_notes") + " Keep it with your documents, "
                "in a fire-resistant bag or small safe, not in an obvious drawer."],
               ["Grab bags", f"{money(100, 200)} per adult", "Split between bags so one loss doesn't take it all."],
               ["Car", money(50, 100), "In the car bag, not the glovebox."],
               ["With trusted family elsewhere", "A sealed envelope", "If you have to leave home quickly, money is "
                "waiting where you're going. Note it in your plan (Volume 0)."]],
     [0.22, 0.2, 0.58]),
    ("small", "A Faraday bag protects electronics (a spare phone, radio, USB stick with documents) from electrical "
              "surges. Cash doesn't need one: a waterproof, fire-resistant document bag is what protects money and "
              "paper."),
    ("h1", "5. Children, babies & pets"),
    ("img", "gb-kidbag", "A child's own small bag, with a comfort toy and something to do.", 0.4, 55),
    ("h2", "Child's bag"),
    ("checklist", child, 2),
    ("h2", "Baby bag"),
    ("checklist", baby, 2),
    ("h2", "Pet kit"),
    ("checklist", pet, 2),
    ("h1", "6. Car kit"),
    ("p", "Rural roads can close fast in snow and floods. If you're stuck, it's usually safest to stay with the car. "
          "Clear snow from around the exhaust before running the engine, run it about 10 minutes an hour for heat, "
          "and open a window slightly while it runs."),
    ("checklist", car, 2),
    ("h1", "7. Keeping kits current"),
    ("form", ["Kit", "Last checked", "Food / water expires", "Batteries", "Notes"], 8, [0.22, 0.17, 0.22, 0.15, 0.24], 20),
    ("callout", "Tips", ["Put a date sticker on every food, water and medicine item.",
                         "Swap kids' clothes up a size every spring and autumn.",
                         "Use lithium AA/AAA batteries in kits: they last up to 20 years in storage and work in the cold.",
                         "Don't raid the grab bag for everyday use; if you do, replace it the same day."], "tip"),
]
