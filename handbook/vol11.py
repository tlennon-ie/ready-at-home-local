from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Ellipse, Drawing, Rect, Line, Circle

A = colors.HexColor("#8A6A2F")
VOL = dict(num=11, file="RAH-11-Pantry-and-Stockpile.pdf",
           cover_lines=[f"A 30-day food store, built in 8 weeks for {money(15, 20)} a week",
                        "Batteries, electronics and household items worth stocking",
                        "Rotating, preserving and 6 store-cupboard recipes"])


SHELF_TEXT = [("New shopping goes in at the BACK (or the top of a can rack).", G.FB, G.INK),
              ("Take from the FRONT, so the oldest gets eaten first.", G.FB, A),
              "Write the best-before date in large marker on the lid of each tin."]


def _shelf_pic(w):
    """side view of one shelf: back on the left, front on the right, dates getting older towards the front"""
    d = Drawing(w, 132)
    x0 = (w - 316) / 2
    dates = ["06/28", "03/28", "11/27", "08/27", "04/27", "01/27"]
    d.add(Rect(x0 + 4, 22, 228, 6, fillColor=colors.HexColor("#A07850"), strokeColor=None))
    d.add(Rect(x0 + 4, 22, 4, 92, fillColor=colors.HexColor("#A07850"), strokeColor=None))   # back wall
    for k, dt in enumerate(dates):
        x = x0 + 16 + k * 36
        d.add(Rect(x, 28, 30, 42, fillColor=G.SILVER, strokeColor=G.INK))
        d.add(Ellipse(x + 15, 70, 15, 3.5, fillColor=G.GREY, strokeColor=G.INK))
        d.add(Rect(x, 40, 30, 16, fillColor=colors.HexColor("#B5523B"), strokeColor=None))
        G.txt(d, x + 15, 45.5, dt, 6.8, G.FB, colors.white, "middle")
    G.txt(d, x0 + 8, 8, "BACK", 8, G.FB, G.GREY)
    G.txt(d, x0 + 232, 8, "FRONT", 8, G.FB, G.GREY, "end")
    # new tins arrive at the back
    G.arrow(d, x0 + 31, 112, x0 + 31, 78, col=G.INK, w=1.8)
    G.txt(d, x0 + 40, 104, "new in", 8.4, G.FB, G.INK)
    # oldest leaves from the front
    G.arrow(d, x0 + 246, 49, x0 + 300, 49, col=A, w=2.2)
    G.txt(d, x0 + 273, 58, "oldest out", 8.4, G.FB, A, "middle")
    return d


def shelf(W, narrow=False):
    if narrow:
        p = _shelf_pic(320)
        k = W / 320
        pic = Drawing(W, p.height * k)
        G.place(pic, p, 0, 0, k)
        return G.stack([pic, G.text_block(SHELF_TEXT, W, G.NB, 7)], W, 12)
    d = G.side_by_side(_shelf_pic(320), G.text_block(SHELF_TEXT, W - 344, 8.6, 9), W, 24)
    return G.set_narrow(d, shelf(G.NW, True))


def build_plan(W):
    rows = [("Week 1", "#A8884A", "Water (24 × 2 L bottles), 2 kg rice, 2 kg pasta, 1 kg oats."),
            ("Week 2", "#9E7E42", "6 tins tomatoes, 6 tins beans (baked, kidney, chickpeas), 2 jars pasta sauce."),
            ("Week 3", "#93743B", "6 tins fish (tuna, sardines, salmon), 4 tins meat (corned beef, chicken), "
             "peanut butter."),
            ("Week 4", "#886A34", "Long-life milk (6 L) or milk powder, cereal, crackers, jam, honey."),
            ("Week 5", "#7D602E", "Tinned fruit ×6, tinned veg ×6, instant mash ×3, soup ×6."),
            ("Week 6", "#7A5D28", "Oil (1 L), sugar, salt, stock cubes, spices, tea and coffee."),
            ("Week 7", "#6B5122", "Snacks and morale: chocolate, biscuits, nuts, dried fruit, hot chocolate."),
            ("Week 8", "#5C451C", "Gaps: multivitamins, baby/pet food, special diets, gas canisters.")]
    return G.traffic(rows, W)


content = [
    ("h1", "1. How much food?"),
    ("p", "An adult needs roughly 2,000-2,500 kcal a day, more in the cold or doing heavy work. Children need less. "
          "This list gives about 30 days for one adult. Multiply it for your household, and buy what you already eat: "
          "a store you don't like won't get rotated."),
    ("table", [["Group", "30 days for 1 adult", f"{C('shop.name')} examples", "Shelf life"],
               ["Grains & starch", "8 kg", "Rice, pasta, porridge oats, couscous, crackers, instant mash", "1-2 years"],
               ["Tinned protein", "30 tins (about 1 a day)", "Tuna, sardines, salmon, corned beef, chicken, mackerel",
                "2-4 years"],
               ["Beans & pulses", "4 kg (or 20 tins)", "Baked beans, kidney beans, chickpeas, red lentils", "2+ years"],
               ["Fruit & veg", "30 tins", "Tomatoes, sweetcorn, peas, carrots, peaches, pineapple", "1-2 years"],
               ["Dairy", "8 L long-life milk or 1 kg powder", "UHT milk, dried milk, hard cheese (short-term)",
                "6-12 months"],
               ["Fats", "1 L oil + 1 kg peanut butter", "Rapeseed/olive oil, peanut butter, nuts", "6-12 months"],
               ["Sugar & treats", "2 kg", "Sugar, honey, jam, chocolate, biscuits", "1-2 years (honey: years)"],
               ["Flavour", "As needed", "Stock cubes, salt, pepper, spices, soy sauce, curry paste", "1-2 years"],
               ["Drinks", "-", "Tea, coffee, hot chocolate, squash", "1-2 years"],
               ["Water", "90 L (3 L/day)", "See Volume 3", "Rotate 6-12 months"]],
     [0.16, 0.2, 0.44, 0.2]),
    ("callout", "Don't forget", ["A manual can opener (two!).", "Baby formula and food, pet food, special diets "
                                                                  "(coeliac, allergies).",
                                 "Multivitamins: helpful if the diet is limited for a while.",
                                 "Fuel to cook it (Vol 4) and water to rehydrate it (Vol 3)."], "warn"),
    ("small", "<b>Going further.</b> From 30 to 90 days: bulk staples, calories, nutrition over months and a 90-day "
              "calculator: Volume 16, section 3."),
    ("h1", "2. Building it without the big bill"),
    ("fig", build_plan(CW), f"Figure 1. An 8-week build-up, adding about {money(15, 20)} to the weekly shop."),
    ("h1", "3. Storing & rotating"),
    ("img", "st-shelf", None, 0.5, 60),
    ("fig", shelf(CW), "Figure 2. First in, first out."),
    ("bullets", [C("v11.store_where"),
                 "Decant opened dry goods into airtight boxes or jars against mice and pantry moths.",
                 "Check the store every 3 months: move anything near its date to the kitchen.",
                 "Dented tins are usually fine; throw out tins that are bulging, leaking, badly rusted, or spurt when "
                 "opened.", "Best-before dates are about quality, not safety: tinned and dry food is usually fine "
                 "past them if the pack is intact. Use-by dates are about safety: don't eat past them."]),
    ("h1", "4. Beyond food: what else to stock"),
    ("p", "Shortages after storms are rarely about food; it's batteries, gas, medicines and the small things that run "
          "out. Build these up alongside the pantry."),
    ("img", "st-power", None, 0.55, 60),
    ("table", [["Category", "Stock", "Notes"],
               ["Light", "A headtorch per person, 2 LED lanterns, glow sticks", "Volume 2"],
               ["Batteries", "AA and AAA: 24 of each (lithium for kits, alkaline or rechargeable for daily use); "
                "9 V for alarms; spare coin cells", "Lithium keeps 10-20 years; check alkaline dates"],
               ["Charging", "2-3 power banks (20,000 mAh), a power station if you can (Volume 2), car USB adapter, "
                "spare cables", "Recharge power banks every 3 months"],
               ["Radio", "Wind-up or battery FM/DAB radio", "Volume 9"],
               ["Cooking fuel", "Butane cartridges: 1 per person per 3-4 days, plus spares; matches and lighters",
                "Store upright, cool, out of the house"],
               ["Heating fuel", C("v11.heating_fuel"), "Volume 4"],
               ["Medicines", "Painkillers, rehydration sachets, antihistamines; your regular prescriptions with a "
                f"small buffer arranged through your {C('health.gp')} and pharmacist", "Don't stretch doses; see Volume 6"],
               ["Hygiene", "Toilet roll, wet wipes, hand sanitiser, period products, nappies, bin bags, bleach",
                "Bin bags double as toilet liners (Volume 3)"],
               ["Repairs", "Duct tape, cable ties, tarp, pipe repair tape, fuses", "Volume 7"],
               ["Comfort", "Tea, coffee, treats, cards and games, a few new books", "Morale matters (Volume 13)"],
               ["Cash", "Small notes and coins", "Volume 10"]],
     [0.15, 0.55, 0.3]),
    ("h1", "5. Preserving food at home"),
    ("imgrow", [("fd-dehydrator", "Dehydrating: see Volume 1 for full recipes."),
                ("fd-mylar", "Mylar bags with oxygen absorbers, heat-sealed."),
                ("st-canning", "Water-bath canning for jams, pickles and tomatoes.")], None),
    ("table", [["Method", "Good for", "Keep in mind"],
               ["Dehydrating", "Fruit, vegetables, lean cooked meat, complete meals", "Volume 1 covers it step by step"],
               ["Mylar + oxygen absorbers", "Dried foods, rice, pasta, oats, flour", "Only for food with very little "
                "moisture and fat; label and date"],
               ["Water-bath canning", "High-acid foods: jams, fruit, pickles, tomatoes with added lemon juice",
                "Use tested recipes, new lids, and processing times for your jar size"],
               ["Pressure canning", "Low-acid foods: vegetables, beans, meat, soups", "Needs a proper pressure "
                "<b>canner</b> with a gauge. A kitchen pressure cooker isn't safe for this: it can't hold the "
                "pressure precisely enough to destroy botulism spores"],
               ["Freezing", "Almost anything", "Lost in a long power cut (Volume 2)"]],
     [0.22, 0.38, 0.4]),

    ("h1", "6. Store-cupboard recipes"),
    ("p", "Each serves 4 and uses only shelf-stable ingredients, one pot and a camping stove."),
]

recipes = [
    ("Chickpea & tomato curry", ["2 tins chickpeas, drained", "1 tin chopped tomatoes", "1 tin coconut milk (or 4 tbsp "
     "milk powder + 300 ml water)", "2 tbsp curry powder", "1 stock cube", "300 g rice"],
     "Cook rice. In a second pot, warm the curry powder in 1 tbsp oil for 30 seconds, add tomatoes, coconut milk, "
     "crumbled stock cube and chickpeas. Simmer 10 minutes. Serve over rice."),
    ("Tuna & sweetcorn pasta", ["400 g pasta", "2 tins tuna", "1 tin sweetcorn, drained", "1 jar pasta sauce",
                                "Black pepper"],
     "Boil pasta, drain, keeping a cup of water. Stir in sauce, tuna and sweetcorn. Heat through, loosen with pasta "
     "water."),
    ("Corned beef hash", ["1 tin corned beef, diced", "1 packet instant mash (made up thick)", "1 tin peas or "
     "carrots", "1 tsp dried onion (or fresh)", "Oil"],
     "Make up the mash with a little less water than the pack says. Fry the corned beef in oil until crispy, "
     "add the mash and veg, press flat and fry until a crust forms. Turn in sections."),
    ("Three-bean chilli", ["1 tin kidney beans", "1 tin baked beans", "1 tin chickpeas or black beans",
                           "1 tin chopped tomatoes", "2 tsp chilli powder, 1 tsp cumin", "Rice or crackers"],
     "Drain the kidney beans and chickpeas. Put everything in a pot with the spices, simmer 15 minutes. Serve with "
     "rice or crackers."),
    ("Sardines on crackers & quick salsa", ["2 tins sardines", "1 tin chopped tomatoes, drained", "1 tin sweetcorn",
                                            "Crackers", "Pinch of chilli, salt"],
     "No cooking. Mix tomatoes, sweetcorn and seasoning. Pile sardines and salsa on crackers."),
    ("Creamy rice pudding", ["200 g pudding or short-grain rice", "1 L long-life milk (or 120 g powder + 1 L water)",
                             "4 tbsp sugar", "Tinned fruit or jam to serve"],
     "Simmer rice in milk with sugar for 25-30 minutes, stirring often, until thick. Or bring to the boil and haybox "
     "for an hour (Vol 4)."),
]
for name, ings, method in recipes:
    content.append(("h3", name))
    content.append(("table", [["Ingredients", "Method"],
                              ["<br/>".join("• " + i for i in ings), method]], [0.42, 0.58]))
