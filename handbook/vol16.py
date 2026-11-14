"""Volume 16: The Long Haul (3 months and beyond). Optional 'Level 4' for households that already have Level 2-3.

Rule for this volume: nothing already taught in Volumes 0-15 is explained again. Each section adds only the
long-duration layer (quantities, sizing, renewal, rotation, what changes after two weeks) and points back to the
volume and section that teaches the skill.

Country facts use the series accessors with keys prefixed v16 (documented in docs/countries/SCHEMA.md).
"""
import series as S
from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
import diag_longhaul as L
from reportlab.lib import colors


A = colors.HexColor("#5C2E3E")
VOL = dict(num=16, file="RAH-16-The-Long-Haul.pdf",
           cover_lines=["Optional Level 4: for households that want to go further",
                        "Water, food, fuel and power that last a season",
                        "Health, sanitation, growing and a 12-month build-up plan"])


def n(x):
    """whole number with a thousands comma"""
    return f"{int(round(x)):,}"


# ------------------------------------------------------------------ figures
def ladder4(W):
    return G.ladder([("Level 1", "72 hours", ["3 days of water and food", "Torches, radio, power bank",
                                               "First-aid kit, cash, the plan"]),
                     ("Level 2", "1 week", ["A week of water or a filter", "Stove, fuel, one warm room",
                                            "Power station, grab bags", "Medicine buffer agreed"]),
                     ("Level 3", "2 weeks +", ["Filter and rain butt", "30-day pantry, dried meals",
                                               "Solar charging, off-grid comms", "First-aid course, offline library",
                                               "Neighbour network"]),
                     ("Level 4", "3 months +", ["Water you can renew, not just store", "90 days of staples, rotated",
                                                "A season of cooking fuel and heat", "Solar with a battery",
                                                "Medicine buffer agreed", "A toilet plan for months",
                                                "A garden started", "Neighbours pooling"])],
                    W, ["#9A8F94", "#7E6A72", "#6A4B57", "#5C2E3E"])


ROOF = 50          # m², the worked example
RUNOFF = 0.8       # pitched hard roof (DIN 1989-1)
RAIN_MM = int(C("v16.rain_example_mm").replace(",", ""))
RAIN_L_YEAR = ROOF * RAIN_MM * RUNOFF
NEED_DAY = 4 * 15  # family of four at the Sphere minimum
DRY_DAYS = 21


def rain_flow(W):
    return L.flow([("Roof & gutters", "Clean them each autumn. A leaf guard at the top of the downpipe.",
                    "#7FA9B3", "house"),
                   ("First flush", f"Diverts the dirtiest water: about 0.4 L per m² of roof ({int(ROOF * 0.4)} L for "
                    f"{ROOF} m²).", "#5E95A1", "drop"),
                   ("Tank", "Opaque, lidded, mesh on every opening, on a level base. Overflow to a drain.",
                    "#3F7F8C", "bucket"),
                   ("Use as it is", "Flushing, laundry, cleaning, the garden.", "#2E6C78", "tap"),
                   ("Drink only after", "Settle, filter, then boil or disinfect (Volume 3, section 2).",
                    "#1C5560", "pot")], W, colors.HexColor("#1C7C8C"))


FOOD = [  # (staple, amount label, kg or litres, kcal per unit, shop-pack life, sealed life)
    ("Porridge oats", "9 kg", 9, 3750, "1-2 years", "up to 30 years"),
    ("White rice", "10 kg", 10, 3600, "2 years +", "30 years +"),
    ("Pasta", "9 kg", 9, 3600, "2 years", "up to 30 years"),
    ("Plain flour", "6 kg", 6, 3400, "6-12 months", "rotate instead"),
    ("Dried lentils, peas, beans", "7.5 kg", 7.5, 3300, "2 years", "up to 30 years"),
    ("Cooking oil", "3 L", 3, 8280, "1-2 years, dark", "rotate instead"),
    ("Tinned fish and meat", "60 tins", 60, 200, "2-4 years", "-"),
    ("Peanut butter", "2 kg", 2, 5900, "6-12 months", "rotate instead"),
    ("Milk powder", "3 kg", 3, 3500, "about 1 year", "up to 20 years"),
    ("Sugar and honey", "3 kg", 3, 3900, "years", "30 years +"),
    ("Salt", "1 kg", 1, 0, "indefinite", "indefinite"),
]
FOOD_KCAL = sum(q * k for _, _, q, k, _, _ in FOOD)


def food_bars(W):
    pal = ["#C9A36B", "#B98F55", "#A87C42", "#97693A", "#7E5A33", "#6A4B2C", "#5A3F25"]
    rows = sorted([(f"{s} ({lab})", q * k / 1000, pal[0]) for s, lab, q, k, _, _ in FOOD if k], key=lambda r: -r[1])
    return G.bars([(lab, v, pal[min(i, len(pal) - 1)]) for i, (lab, v, _) in enumerate(rows)], W,
                  unit="k kcal", fmt="{:.0f}", maxv=48)


LOAD = [  # (item, watts, hours a day)
    ("Fridge-freezer (A-rated, averaged)", 35, 24),
    ("Boiler controls and pump", 120, 3),
    ("CPAP or similar medical device", 40, 8),
    ("Wi-Fi router", 10, 24),
    ("LED lights, 5 rooms", 25, 5),
    ("Laptop", 60, 2),
    ("Phones x4 (about 15 Wh each)", 15, 4),
]
LOAD_WH = sum(w * h for _, w, h in LOAD)
SOL_JUN, SOL_DEC = float(C("v16.solar_jun")), float(C("v16.solar_dec"))
PANEL_KW = 2.0
BATT_KWH = 5


def solar_fig(W):
    chain = [("Panels: 2 kW", f"About {PANEL_KW * SOL_JUN:.0f} kWh a day in June, {PANEL_KW * SOL_DEC:.1f} kWh in "
              "December, facing south.", "#D9A441", "sun"),
             ("Charge controller and inverter", "Charges the battery safely and turns it into mains power for "
              "sockets.", "#8C7A6B", "bulb"),
             (f"Battery: {BATT_KWH} kWh", f"LiFePO4. About {BATT_KWH * 0.8:.0f} kWh usable: two days of the load "
              "with no sun.", "#3E7D4F", "battery"),
             ("The load", f"About {LOAD_WH / 1000:.1f} kWh a day (table below).", A, "house")]
    bars = [("Daily load", LOAD_WH / 1000, "#5C2E3E"),
            ("2 kW of panels, June day", PANEL_KW * SOL_JUN, "#D9A441"),
            ("2 kW of panels, December day", PANEL_KW * SOL_DEC, "#8A8F8C")]
    return L.solar_sizing(chain, bars, W, A, unit=" kWh",
                          note="Summer: plenty to spare. December: the gap has to be closed by using less, or by "
                               "topping up from a car or generator (section 4).")


def grow_rows():
    def span(s):
        a, b = s.split("-")
        return int(a), int(b)
    rows = []
    for crop, sow, harv in CROWS("v16.grow_calendar")[1:]:
        rows.append((crop, [(*span(sow), "#7FA36B", "", 0), (*span(harv), "#3F6B47", "", 1)]))
    return rows


def grow_fig(W):
    # two lanes per crop: sowing on top, harvest underneath (they overlap in some months)
    return L.gantt(grow_rows(), W, legend=[("#7FA36B", "Sow or plant"), ("#3F6B47", "Harvest")])


PLAN = [
    ("Month 1", "Plan", "Check Level 2 is done. Count people x 90 days. Measure your roof, storage space and budget."),
    ("Month 2", "Water", "Tank, first-flush diverter and base. Gutters cleaned and repaired."),
    ("Month 3", "Water", "Gravity filter and spare elements. Test the well if you have one."),
    ("Month 4", "Food", "One third of the staples. Food-grade buckets and lids. Start eating from the store."),
    ("Month 5", "Food", "Pulses, oil, milk powder, sugar. Cook the sample week once and adjust."),
    ("Month 6", "Garden", "Beds, tools, seed. Plant what the season allows (section 8)."),
    ("Month 7", "Fuel", "Gas cylinders. Order logs to season. Practise haybox cooking."),
    ("Month 8", "Power", "Measure your load. Power station and panels, or a quote for a wired system."),
    ("Month 9", "Health", f"{S.cap(C('health.gp'))} and pharmacist about a medicine buffer. Dentist, optician, hygiene stock."),
    ("Month 10", "Sanitation", "90-day toilet kit, cover material, lidded bins, handwashing station."),
    ("Month 11", "People & money", "Neighbour meeting and skills list. Savings, insurance, documents."),
    ("Month 12", "Test", "A long weekend on stores only. Fix the gaps. Put rotation dates in the calendar."),
]


def plan_fig(W):
    col = {"Plan": "#9A8F94", "Water": "#1C7C8C", "Food": "#8A6A2F", "Garden": "#3F6B47", "Fuel": "#A8462F",
           "Power": "#D9A441", "Health": "#7B3A6B", "Sanitation": "#4D5A63", "People & money": "#3D5A80",
           "Test": "#5C2E3E"}
    order = []
    for _, f, _ in PLAN:
        if f not in order:
            order.append(f)
    rows = []
    for f in order:
        ms = [int(m.split()[1]) for m, ff, _ in PLAN if ff == f]
        rows.append((f, [(min(ms), max(ms), col[f], "")]))
    rows.append(("Rotate food and fuel", [(4, 12, "#C9B79A", "")]))
    d = L.gantt(rows, W)
    return d


# ------------------------------------------------------------------ content
def rain_table():
    rows = [["Weather station", "Rain a year", f"From a {ROOF} m² roof", "Per day, on average"]]
    for place, mm in CROWS("v16.rainfall")[1:]:
        v = int(mm.replace(",", ""))
        lit = ROOF * v * RUNOFF
        rows.append([place, f"{n(v)} mm", f"{n(round(lit, -3))} L a year", f"about {n(round(lit / 365, -1))} L"])
    return rows


def food_table():
    rows = [["Staple (per adult)", "90 days", "Calories", "Shop pack keeps", "Sealed, low oxygen*"]]
    for s, lab, q, k, shop, sealed in FOOD:
        rows.append([s, lab, f"{n(q * k)}" if k else "-", shop, sealed])
    rows.append(["<b>Total</b>", "", f"<b>{n(FOOD_KCAL)}</b>", f"about {n(FOOD_KCAL / 90)} a day", ""])
    return rows


AE = 3.4    # two adults + two children at about 0.7 each


def household_table():
    items = [(s, q * AE, lab) for s, lab, q, k, _, _ in FOOD]
    out = []
    for s, v, lab in items:
        unit = "tins" if "tins" in lab else ("L" if lab.endswith(" L") else "kg")
        out.append((s, f"{v:.0f} {unit}" if v >= 10 else f"{v:.1f} {unit}"))
    half = (len(out) + 1) // 2
    rows = [["Staple", "Household of 4", "Staple", "Household of 4"]]
    for i in range(half):
        a = out[i]
        b = out[i + half] if i + half < len(out) else ("", "")
        rows.append([a[0], a[1], b[0], b[1]])
    return rows


def load_table():
    rows = [["Appliance", "Watts", "Hours a day", "Wh a day"]]
    for item, w, h in LOAD:
        rows.append([item, str(w), str(h), n(w * h)])
    rows.append(["<b>Total</b>", "", "", f"<b>{n(LOAD_WH)}</b>"])
    return rows


lpg_day_lo, lpg_day_hi = 0.15, 0.25        # kg a day, family of four, cooking only
gen_l_h = 0.65                              # L/h, ~2 kW inverter generator at half load
gen_hours = 4
PETROL_LIMIT = int(C("v16.petrol_limit"))

content = [
    ("callout", "Why official advice stops at a few days",
     "Most emergencies are over in days. Storms, floods and power cuts usually end within a week and rarely run "
     "past two or three. That is why official advice is short: across Europe it ranges from 72 hours (the EU and "
     "the UK) through a week (Switzerland) to about 10 days (Germany). " + C("v16.official_local") +
     " <b>For most households, Level 2 (a week) is still the right goal.</b> This volume is for those who have "
     "Levels 2 and 3 in place and want to go further, calmly and a little at a time.", "info"),

    ("h1", "1. Why and who"),
    ("p", "Level 4 is the top rung of the ladder in Volume 0. It's for households that are far from help (an island, "
          "a mountain road, the end of a long rural line), that depend on power for health, or that simply want "
          "the peace of mind of being able to manage a whole season on their own."),
    ("fig", ladder4(CW), "Figure 1. Level 4 builds on everything below it. Don't start here."),
    ("h2", "What changes after two weeks"),
    ("table", [["Up to two weeks", "Three months"],
               ["Stored water runs low", "Stored water runs out: you need a way to <b>renew</b> it"],
               ["Fresh food, then tins", "Nutrition starts to matter: protein, fats, vitamins C and D"],
               ["A few gas cartridges", "A season of fuel, stored legally, and using less of it"],
               ["Power banks and a power station", "Panels and a battery sized to your daily use"],
               ["Your usual medicines", "Repeat supplies, dental problems, glasses, chronic conditions"],
               ["A bucket toilet for a week", "Waste, rubbish and flies become a health issue"],
               ["Adrenaline and novelty", "Tiredness, boredom and friction: routines and roles matter"]],
     [0.42, 0.58]),
    ("h2", "The honest cost"),
    ("p", "A Level 4 store is mostly bought slowly and eaten or used, so the real cost is money tied up rather than "
          "money spent. Rough figures for a household of four:"),
    ("table", [["Area", "Rough cost", "Space"],
               ["Food: 90 days of staples", money(600, 900), "Two sturdy shelving units, or a cool spare room corner"],
               ["Water: tank, first flush, gravity filter", money(300, 700), "About 1.2 × 1 m outside, by a downpipe"],
               ["Fuel: gas cylinders and a winter of logs", money(400, 800), "A covered log store, a cylinder cage"],
               ["Power: power station and panels", money(1500, 3000), "Panels on a shed or frame; battery indoors"],
               ["Power: wired solar with a battery", money(6000, 12000), "Roof panels; a battery by the fuse board"],
               ["Health, hygiene and toilet stock", money(300, 600), "A few large boxes"],
               ["Garden: beds, tools and seed", money(100, 300), "10-20 m² of garden, or pots"]],
     [0.42, 0.2, 0.38]),
    ("small", "Prices are rough and change; grants for wired solar may apply. You don't need the wired option: the "
              "power station route covers most homes."),
    ("callout", "Build it over a year", "Spread it out: one area a month, as in the plan in section 11. Buying "
     "slowly avoids waste, lets you learn what you actually eat and use, and never empties the shelves for anyone "
     "else.", "tip"),

    ("pb",),
    ("h1", "2. Water for months"),
    ("p", f"At 3 litres per person per day (Volume 3, section 1), three months is <b>270 litres per person</b>: "
          f"over a thousand litres for a family of four, and that's drinking water only. Humanitarian standards "
          f"(Sphere) put the minimum for drinking, cooking and basic washing at <b>15 litres per person per day</b>, "
          f"which is {n(4 * 15 * 90)} litres for four people over 90 days. Nobody can store that in jerry cans. "
          f"The long-haul answer is a two-week store (Volume 3) plus a supply you can <b>renew</b>: usually rain from "
          f"your roof, and a well if you have one."),
    ("h2", "How much rain your roof collects"),
    ("callout", "The formula", f"<b>Litres = roof area (m²) × rainfall (mm) × 0.8</b><br/>"
     "Use the area of the roof seen from above (its footprint), not the sloping surface. The 0.8 allows for "
     "splash, evaporation and the first flush on a pitched tiled or slate roof. One millimetre of rain on one "
     "square metre is one litre.", "tip"),
    ("table", rain_table(), [0.34, 0.18, 0.26, 0.22]),
    ("small", C("v16.rain_source") + f" A {ROOF} m² footprint is about one side of a small house, or a whole garage or "
              "shed: you can collect from several downpipes."),
    ("h3", "A worked example"),
    ("steps", [f"For {C('v16.rain_example_place')}: {ROOF} m² × {n(RAIN_MM)} mm × 0.8 = <b>{n(RAIN_L_YEAR)} litres a "
               f"year</b>, about {n(round(RAIN_L_YEAR / 365, -1))} litres a day on average.",
               f"A family of four at 15 L each needs {NEED_DAY} litres a day: comfortably covered on average.",
               f"Average isn't the problem; dry spells are. {C('v16.dry_spells')}",
               f"{DRY_DAYS} days × {NEED_DAY} L = {n(DRY_DAYS * NEED_DAY)} L. So a <b>1,000 litre tank</b>, plus the "
               "two-week store from Volume 3, carries this household through a long dry spell.",
               f"A wet day of 10 mm puts about {n(ROOF * 10 * RUNOFF)} litres back in the tank."]),
    ("fig", rain_flow(CW), "Figure 2. From roof to tap. Fitting a simple water butt: Volume 3, section 2."),
    ("side", "lh-ibc", [
        ("h3", "Choosing and placing the tank"),
        ("bullets", ["A 1,000 L food-grade IBC (intermediate bulk container) is the usual choice. Buy one that held "
                     "food or drink only, never chemicals, and wash it out.",
                     "Light grows algae: paint it, or cover it with a dark wrap or a wooden box.",
                     "Full, it weighs a tonne. It needs a level, solid base: paving slabs on compacted hardcore.",
                     "Fine mesh on the inlet and overflow keeps out mosquitoes, leaves and frogs.",
                     "Lag the outlet tap, or drain it, before hard frost.",
                     "Clean the tank and first flush once a year, in autumn."]),
    ], 0.3, 60),
    ("h3", "Making it drinkable"),
    ("p", "Roof water can carry bird and animal droppings, so treat everything you drink, use for cooking or brush "
          "your teeth with. The chain is the same one Volume 3 teaches for any doubtful water: settle, filter, then "
          "boil or disinfect. Over months, the parts that wear out are what matter:"),
    ("bullets", ["Gravity filter elements: most last a few thousand litres. Note the date and litres on the lid; keep "
                 "a spare set and clean them as the maker says.",
                 "Fuel to boil: plan it into your gas (section 4), or switch to disinfecting clear, filtered water.",
                 "Unscented bleach loses strength over months; buy small bottles and rotate them. Chlorine dioxide "
                 "tablets keep longer.",
                 "A cloth pre-filter and a settling bucket save the filter for the water that needs it."]),
    ("h3", "If you have a well"),
    ("p", C("v16.well_testing") + " An electric pump is the weak point in a power cut: section 5 shows how to "
          "power one."),
    ("h2", "A daily water budget"),
    ("table", [["Use", "Litres per person a day", "Where it comes from", "Treat it?"],
               ["Drinking and food", "2.5-3", "Stored water first, then treated rain or well water", "Yes"],
               ["Cooking", "3-6", "Treated water (boiling for pasta counts)", "Yes"],
               ["Washing yourself", "2-6", "Rain or well water, warmed", "Not usually"],
               ["Dishes and laundry", "3-5", "Rain water; reuse the rinse water", "No"],
               ["Toilet flushing", "5-8 per flush", "Grey water and rain water (Volume 3, section 3)", "No"]],
     [0.22, 0.2, 0.42, 0.16]),
    ("small", "Drinking, cooking and washing figures from the Sphere humanitarian standards (15 litres per person per "
              "day minimum). Flushing is extra, and only works if the drains do."),

    ("pb",),
    ("h1", "3. Food for 90 days"),
    ("p", "Volume 11 builds a 30-day pantry you rotate. Going to 90 days is not three times the tins: it means "
          "switching the bulk of your calories to cheap, dense dry staples you cook, and keeping the tins for "
          "protein and variety."),
    ("h2", "How many calories"),
    ("p", f"An adult needs roughly 2,000-2,500 kcal a day (Volume 11), so <b>180,000-225,000 kcal</b> for 90 days. "
          f"Children need less: count a child as about 0.7 of an adult, and a teenager as a full adult. The staples "
          f"below give one adult about {n(FOOD_KCAL)} kcal, or {n(FOOD_KCAL / 90)} a day."),
    ("table", food_table(), [0.3, 0.12, 0.14, 0.2, 0.24]),
    ("small", "*Figures for dry goods packed in sealed cans or Mylar with oxygen absorbers and kept cool, from long-"
              "term storage studies (Church of Jesus Christ food storage guidance, BYU). Packing: Volume 1, section 5. "
              "Plan to rotate long before these dates."),
    ("fig", food_bars(CW), "Figure 3. Where the calories come from (thousands of kcal, one adult, 90 days). "
                           "Grains and oil do most of the work."),
    ("callout", "Add these for health and flavour, not calories",
     ["Tinned tomatoes, fruit in juice and vegetables (Volume 11 quantities, scaled up).",
      "Baking powder, bread soda and dried yeast; stock cubes, spices, curry paste, vinegar.",
      "A multivitamin for each person, and vitamin D (below). Tea, coffee and treats for morale (Volume 13)."],
     "tip"),
    ("h2", "Nutrition over months"),
    ("p", "For a week, calories are all that matter. Over months, what's in them matters too. Signs to look for, "
          "and what prevents them:"),
    ("table", [["Need", "Where it comes from in a store", "Signs of a shortfall"],
               ["Protein", "Pulses and grains eaten together (lentils and rice, beans on bread), tinned fish and "
                "meat, milk powder, peanut butter", "Always tired, losing muscle, cuts slow to heal"],
               ["Fats", "Oil, peanut butter, oily fish", "Hard to eat enough; weight dropping; dry skin"],
               ["Vitamin C", "Tinned tomatoes and fruit in juice, potatoes, kale, sprouted lentils or mung beans "
                "(cook lightly), a multivitamin. It fades in storage.", "After a month or more without it: "
                "tiredness and aching legs, then sore or bleeding gums and easy bruising"],
               ["Vitamin D", "Sun on the skin in summer, oily fish, a supplement in winter",
                "No early signs; aching bones and muscles over time"],
               ["Fibre", "Oats, pulses, wholemeal flour, plenty of water", "Constipation (Volume 6)"],
               ["Iron and B vitamins", "Pulses, tinned meat and fish, fortified cereals, a multivitamin",
                "Pale, tired, breathless on stairs"]],
     [0.15, 0.5, 0.35]),
    ("small", C("v16.vitamin_d")),
    ("h2", "Storing it"),
    ("side", "lh-buckets", [
        ("bullets", ["Decant big bags into food-grade buckets with tight lids, or metal bins: mice chew through "
                     "plastic sacks and pantry moths get into paper.",
                     "Freeze new bags of flour and oats for 3-4 days before storing: it kills any insect eggs.",
                     "Cool matters: every 6°C warmer roughly halves how long dry food keeps. A cool, dark room beats "
                     "a warm kitchen cupboard.",
                     "Off the floor, away from walls, out of sunlight, away from fuel and chemicals.",
                     "Label every bucket with what it is and the date you filled it."]),
    ], 0.3, 55),
    ("h3", "Store what you eat"),
    ("p", "A 90-day store only works if it's part of normal cooking. Make porridge, dal, soda bread and pasta "
          "everyday meals now, eat from the oldest bucket, and refill it when it empties. Volume 11, section 3 shows "
          "the first-in, first-out shelf. Home-dried meals (Volume 1) are a good layer on top: light, quick and "
          "fuel-saving. Preserving your own produce: Volume 11, section 5."),
    ("h2", "A sample week from the store"),
    ("table", [["Day", "Breakfast", "Lunch", "Dinner"],
               ["Mon", "Porridge, milk powder, honey", "Flatbreads, peanut butter, tinned fruit", "Lentil dal with rice"],
               ["Tue", "Porridge with raisins", "Bean and tomato soup, flatbread", "Tuna & sweetcorn pasta (Vol 11)"],
               ["Wed", "Pancakes with jam", "Sardines on crackers & salsa (Vol 11)", "Chickpea & tomato curry (Vol 11)"],
               ["Thu", "Porridge", "Leftover curry in flatbreads", "Pasta with tomato and lentil sauce"],
               ["Fri", "Rice pudding (Vol 11)", "Split pea soup", "Fish cakes: tinned salmon and instant mash"],
               ["Sat", "Porridge with peanut butter", "Three-bean chilli (Vol 11) with rice", "Corned beef hash (Vol 11)"],
               ["Sun", "Griddle soda bread, tea", "Lentil and vegetable soup", "Store-cupboard stew, rice pudding"]],
     [0.08, 0.27, 0.33, 0.32]),
    ("small", "Flatbreads, pancakes and griddle bread need only flour, water or milk powder, a little oil and a raising "
              "agent, cooked in a dry pan. Red lentils and split peas cook in 20-40 minutes with no soaking; whole "
              "beans need soaking overnight and an hour or more of simmering, so they cost far more fuel (section 4)."),
    ("h3", "Working out your own store"),
    ("p", f"Multiply the per-adult amounts by your household. Example: two adults and two children aged 7 and 9 "
          f"count as 2 + 0.7 + 0.7 = <b>{AE} adults</b>."),
    ("table", household_table(), [0.29, 0.21, 0.29, 0.21]),
    ("small", "Round up, then subtract what your 30-day pantry (Volume 11) already holds. Add special diets, baby "
              "food and pet food separately."),

    ("pb",),
    ("h1", "4. Cooking fuel and heat for a season"),
    ("p", "Volume 4 covers stoves, fires and the one warm room. For months, the question is how much fuel, where "
          "it lives, and how to need less of it."),
    ("h2", "How much cooking fuel"),
    ("table", [["Fuel", "Rough use, family of 4", "90 days"],
               ["Gas cartridges, 230 g (Volume 4)", "1 per person every 3-4 days", "90-120 cartridges: not practical"],
               [f"Propane or butane cylinder ({C('v16.lpg_cyl')})", f"{lpg_day_lo}-{lpg_day_hi} kg a day on a "
                "two-burner stove", f"{lpg_day_lo * 90:.0f}-{lpg_day_hi * 90:.0f} kg: about two cylinders, plus "
                "one spare"],
               ["Wood stove", "Cooks for free if it's lit for heat anyway", "Part of the heating wood below"],
               ["Haybox and lids on pots", "Cuts simmering time and fuel a lot", "Makes every option above last "
                "longer"]],
     [0.32, 0.34, 0.34]),
    ("small", "Gas figures assume about an hour of burner use a day, with lids on and a haybox for rice, porridge and "
              "stews (Volume 4, section 3). Propane holds about 14 kWh of energy per kg."),
    ("bullets", ["<b>Choose quick-cooking staples.</b> Oats, pasta, couscous, red lentils and split peas cook fast. "
                 "Whole dried beans are cheap but fuel-hungry: soak them, then use a pressure cooker (10-25 minutes "
                 "instead of an hour or two) or the haybox.",
                 "<b>Boil once, use twice.</b> Fill flasks with every kettle; use pasta water for washing up.",
                 "<b>Batch cook</b> on days the stove is lit for heat."]),
    ("h3", "Heat for a winter"),
    ("p", C("v16.main_heating")),
    ("side", "lh-logstore", [
        ("table", [["Fuel", "One warm room, all winter", "Keep in mind"],
                   ["Seasoned logs", "About 2 m³ as a top-up; 3-4 m³ as the main heat", "Needs a year of drying "
                    "(Volume 4, section 2) and a lot of space"],
                   ["Gas cabinet heater", "0.1-0.3 kg of gas an hour", "6 hours a day for 90 days is 50-160 kg: not "
                    "a winter plan (Volume 4 safety rules)"],
                   ["Heating oil", "Your tank", "Above a quarter before winter (Volume 4)"]],
         [0.26, 0.38, 0.36]),
        ("small", "A thousand litres of heating oil holds about as much energy as three tonnes of dry firewood, which "
                  "takes about four times the space."),
    ], 0.24, 50),
    ("bullets", ["<b>Logs:</b> buy or cut a year ahead. Split, stacked off the ground with the sides open to the wind "
                 "and a roof on top. Cutting safely: Volume 12, section 2.",
                 "<b>Heat people, not the house</b>: one warm room, layers, hot drinks (Volume 4, section 4). A "
                 "small, well-insulated room needs a fraction of the fuel.",
                 "Sweep the chimney before the season, and again mid-winter if you burn every day."]),
    ("h3", "Storing fuel safely and legally"),
    ("bullets", [C("v16.lpg_rules"),
                 "Keep logs a little away from the house wall, and never stack fuel against an oil tank, boiler "
                 "house or escape route.",
                 "Petrol, diesel and the legal limits: Volume 2, section 5."]),
    ("callout", "Why a generator-only plan doesn't scale",
     f"A 2 kW inverter generator burns about {gen_l_h} litres of petrol an hour at half load. Four hours a day for "
     f"90 days is about <b>{n(gen_l_h * gen_hours * 90)} litres</b>. {C('v16.petrol_law')}, and untreated petrol "
     "goes stale in about six months. Keep a generator for short top-ups and emergencies; for months, power has "
     "to come from the sun (section 5).", "warn"),

    ("pb",),
    ("h1", "5. Power that lasts"),
    ("p", "Volume 2 covers power stations, generators and phones for a short outage. For months, you size a system "
          "to what you use each day and recharge it from the sun."),
    ("h2", "Step 1: write down your daily load"),
    ("p", "List what must keep running, its watts (on the label or a plug-in meter) and hours a day. A worked "
          "example for a family of four with one person using a CPAP machine:"),
    ("table", load_table(), [0.5, 0.14, 0.18, 0.18]),
    ("small", "A fridge-freezer cycles on and off; its label gives kWh a year (divide by 365). Kettles, heaters, "
              "showers and ovens are left out on purpose: no home battery runs those for long."),
    ("h2", "Step 2: size the battery and panels"),
    ("steps", [f"<b>Battery:</b> daily load × days with no sun ÷ 0.8 (you shouldn't empty it fully). "
               f"{LOAD_WH / 1000:.1f} kWh × 2 ÷ 0.8 ≈ <b>{LOAD_WH / 1000 * 2 / 0.8:.0f} kWh</b>.",
               f"<b>Panels, summer:</b> daily load ÷ {SOL_JUN} kWh per kW of panels = about "
               f"{LOAD_WH / 1000 / SOL_JUN:.1f} kW.",
               f"<b>Panels, winter:</b> daily load ÷ {SOL_DEC} = about {LOAD_WH / 1000 / SOL_DEC:.1f} kW, more than "
               "most homes can fit. So plan winter differently (below)."]),
    ("fig", solar_fig(CW), f"Figure 4. A {PANEL_KW:.0f} kW, {BATT_KWH} kWh system against the example load."),
    ("p", C("v16.solar_winter")),
    ("bullets", ["<b>Cut the winter load.</b> Eat down the freezer first (Volume 2, section 3), then switch it off. "
                 "In cold weather a lidded box in a shaded outside spot works as a fridge, if a fridge thermometer "
                 "shows 5°C or below.",
                 "<b>Run big loads in daylight.</b> Pump the well into a header tank or containers, wash, and charge "
                 "everything while the sun is up.",
                 "<b>Top up</b> from the car while it runs, or a generator for an hour on dull days."]),
    ("h3", "Batteries: chemistry and safety"),
    ("side", "lh-solar", [
        ("bullets", ["<b>LiFePO4</b> (lithium iron phosphate) is the best choice for home storage: 3,000-6,000 "
                     "charge cycles (ten years or more of daily use) and far less prone to overheating than other "
                     "lithium types.",
                     "Most LiFePO4 batteries must not be charged below 0°C; their electronics block it. Keep them "
                     "indoors or choose a heated model.",
                     "Lead-acid is cheaper but heavy, shorter-lived and gives off hydrogen while charging, so it "
                     "needs ventilation.",
                     "Buy certified products, not the cheapest. Keep batteries out of bedrooms and escape routes, on a "
                     "non-combustible surface, with a smoke alarm nearby (Volume 8)."]),
    ], 0.26, 50),
    ("h3", "Well pumps"),
    ("p", "A well pump may draw 500-1,000 W and several times that for a second as it starts. Ask the installer for "
          "its starting current, choose an inverter that can take it, and run it in daylight to fill containers or a "
          "header tank."),
] + CBLOCK("v16.grid_rules") + [

    ("pb",),
    ("h1", "6. Health over months"),
    ("p", "Volumes 5 and 6 cover first aid, red flags and the medicine cabinet. Over months, the problems are "
          "running out, wear and tear, and the things you'd normally pop out to sort."),
    ("h2", "Prescription medicines"),
    ("p", C("v16.rx_rules") + " You usually can't stockpile prescriptions, and you shouldn't try to on your own. "
          "What you can do:"),
    ("bullets", [f"Ask your {C('health.gp')} and pharmacist whether you can order each repeat a few days early, so "
                 "that over a few months you build a buffer of <b>one to two months</b>, where that's safe for the "
                 "medicine.",
                 "Ask whether any medicine can be prescribed for longer, or switched to one that keeps better.",
                 "Rotate: always take the oldest pack first, and keep the buffer within its expiry date.",
                 "Never stretch doses to make a supply last (Volume 6, section 6). Running-low rules: Volume 6."]),
    ("h2", "Stock for 90 days"),
    ("p", "Rough amounts for a household of four. Buy over several shops and months; pack sizes of some medicines are "
          "limited."),
    ("table", [["Item", "About", "Notes"],
               ["Toilet roll", "100-150 rolls", "Or a bottle or jug for washing, which cuts use a lot"],
               ["Soap", "12 bars", "About a bar per person a month; plus washing-up liquid"],
               ["Toothpaste, toothbrushes, floss", "8 tubes, 8 brushes", "New brush every 3 months"],
               ["Hand sanitiser (60%+ alcohol)", "2-3 L", "For when water is short"],
               ["Unscented bleach", "5-10 L", "Small bottles, rotated (it weakens)"],
               ["Nitrile gloves", "100-200", "Toilet emptying, nursing the sick, first aid"],
               ["Heavy bin bags", "200+", "Toilet liners and rubbish (section 7)"],
               ["Period products", "About 20 per cycle each", "Or a menstrual cup or washable pads, which last years"],
               ["Nappies", "550-700 for a toddler", "Or washable nappies, if you can wash and dry them"],
               ["First-aid consumables", "The Volume 5 kit, three times over", "Dressings, tape, plasters, saline"],
               ["Medicine cabinet (Volume 6)", "Three times over, in date", "Plus 20+ rehydration sachets"]],
     [0.32, 0.26, 0.42]),
    ("h3", "Teeth, eyes and long-term conditions"),
    ("table", [["", "Before", "During"],
               ["Teeth", "A check-up and any fillings done. A dental repair kit (temporary filling) from a pharmacy.",
                "Brush, floss, limit sugary snacking. Toothache: Volume 6 A-Z."],
               ["Glasses", "A spare pair to your current prescription; a repair kit.", "Keep a pair by the bed."],
               ["Contact lenses", "Three months of lenses and solution, and glasses as backup.", "Switch to glasses "
                "when you can't wash your hands well."],
               ["Diabetes", "A sick-day plan and spare supplies agreed with your diabetes team.", "Most insulin in "
                "use keeps at room temperature for about four weeks: check the leaflet. Unopened stock needs cool."],
               ["Powered equipment", "Ask the supplier about backup. Size your battery for it (section 5).",
                "Charge it first, before anything else."],
               ["Dialysis, cancer care", "Ask your unit about its emergency plan and how you'd get there.",
                "Keep a written summary of treatment with you."],
               ["Allergies", "Two in-date adrenaline pens each. Safe foods in the store.", "Label anything "
                "repacked."]],
     [0.18, 0.42, 0.4]),
    ("bullets", [f"Make sure everyone's tetanus vaccinations are up to date: months of garden and wood work mean more "
                 f"cuts. Ask your {C('health.gp')}.",
                 "Infectious illness in the house: Volume 15, section 5."]),

    ("pb",),
    ("h1", "7. Sanitation and waste for months"),
    ("p", "Volume 3 covers flushing with a bucket of water and the two-bucket toilet for a week. Over months, "
          "volumes add up and where the waste goes becomes the real question. Bad sanitation, not hunger, is what "
          "makes people ill in long emergencies, so this deserves as much planning as food."),
    ("p", C("v16.septic")),
    ("h2", "Long-term toilet options"),
    ("side", "lh-drytoilet", [
        ("table", [["Option", "When it works", "Over months", "Watch for"],
                   ["Flushing with grey or rain water (Volume 3)", "Sewer or septic tank still working",
                    "5-8 L per flush; your rain tank covers it", "Blocked or backing-up drains: stop at once"],
                   ["Two-bucket toilet (Volume 3)", "Anywhere", "Bags and cover material add up (below)",
                    "Where full bags go if collections stop"],
                   ["Separating dry toilet", "A shop-bought unit, or a separator seat on a bucket", "Least smell and "
                    "volume: pee is drained away, solids dry out", "Needs dry cover material"],
                   ["Outdoor composting toilet", "A garden with space, set up once", "Contents need 1.5-2 years of "
                    "storage before they're safe", "Never used on vegetables or fruit eaten raw"]],
         [0.24, 0.24, 0.27, 0.25]),
    ], 0.26, 90),
    ("h3", "Quantities for four people, 90 days"),
    ("bullets", ["<b>Cover material</b> (untreated sawdust, wood shavings, peat-free compost): a cupful per use is "
                 "about 2-3 litres a day, so 200-270 litres. That's three or four bales of pet-bedding shavings.",
                 "<b>Liners:</b> a bag every 2-3 days, double-bagged: about 80 heavy bags.",
                 "<b>Gloves, bleach and a lidded bin</b> kept only for toilet waste."]),
    ("h3", "Where it goes"),
    ("steps", [f"While bins are collected: double-bag, tie, and follow the advice of your bin company or "
               f"{C('local.council')}.",
               "If collections stop: store sealed bags in a lidded bin away from the house, the well and the vegetable "
               "beds.",
               "For longer: bury it in a trench at least 30 metres from any well, spring or stream and above the water "
               "table, covering each deposit with soil, or start a composting toilet. Never near food crops.",
               "Pee (kept separate) can be diluted and poured onto grass or a soakaway, well away from wells and "
               "vegetables."]),
    ("small", "The 30 metre distance from water sources is the Sphere humanitarian standard. Composting times from "
              "WHO-based guidance on dry toilets."),
    ("h3", "Handwashing, rubbish and keeping illness out"),
    ("bullets", ["A handwashing station by every toilet and by the kitchen, with soap, for months: a jerry can with a "
                 "tap and a basin (Volume 3, section 4). Empty the basin onto a soakaway, not by the door.",
                 "Rinse and flatten recycling; it can wait months. Keep food waste in a sealed caddy and compost it "
                 "(no meat or fish) to keep rats away.",
                 C("v16.waste_burning"),
                 "Metal bins with lids. Flies and rats spread illness faster than anything else in a long emergency.",
                 "Signs to look for: diarrhoea in more than one person, many flies, rats by the bins. Act early: "
                 "Volume 6 (rehydration) and Volume 15, section 5."]),

    ("pb",),
    ("h1", "8. Growing and preserving"),
    ("p", "Be realistic: in the first 90 days a garden gives salads, greens and some potatoes, not most of your "
          "calories. It's the long-term layer that makes stored food last, and it's good for morale. Start in a good "
          "year, not in an emergency."),
    ("p", C("v16.grow_intro")),
    ("fig", grow_fig(CW), "Figure 5. When to sow and harvest. Indoors on a windowsill, salad leaves and sprouts grow "
                          "all year."),
    ("h2", "A first veg patch"),
    ("side", "lh-vegbeds", [
        ("table", [["Space", "Grow", "Why"],
                   ["Bed 1 (1.2 × 4 m)", "Early potatoes; when they're dug, plant out kale and leeks", "Potatoes give the "
                    "most food per square metre; kale and leeks stand all winter"],
                   ["Bed 2 (1.2 × 4 m)", "Peas, onions, carrots, chard, a row of salad sown every 3 weeks", "A steady supply "
                    "from late spring into winter"],
                   ["Pots by the door", "Parsley, chives, mint, thyme", "Flavour for stored food"],
                   ["Windowsill", "Salad leaves, pea shoots, sprouted lentils", "Fresh greens in 1-4 weeks, any month"]],
         [0.22, 0.42, 0.36]),
    ], 0.26, 70),
    ("bullets", ["Tools: spade, fork, rake, hoe, a watering can, horticultural fleece for frost.",
                 "Compost kitchen peelings; collect rain from the shed roof for watering.",
                 "Slugs: go out with a torch on damp evenings and pick them off."]),
    ("h3", "Saving seed"),
    ("bullets", ["Grow 'open-pollinated' or heritage varieties: seed from 'F1' hybrids doesn't come true.",
                 "Easiest to save: peas, beans, lettuce and tomatoes. Leave a few plants to finish, dry the seed, and "
                 "store it in paper envelopes in a sealed jar somewhere cool, dark and dry.",
                 "Keep two years of seed in hand, since a bad year happens. " + C("v16.seed_orgs")]),
    ("p", "Turning a glut into stored food: Volume 11, section 5 (and dehydrating, Volume 1). Wild food, with its "
          "cautions: Volume 12, section 6."),

    ("pb",),
    ("h1", "9. People and morale over months"),
    ("p", "Volume 13 covers daily routines, children and calming practices. What changes over months is energy: "
          "novelty wears off, small irritations grow, and people grieve for normal life. That's normal, and "
          "planning for it helps."),
    ("table", [["Weeks 1-2", "Weeks 3-6", "Months 2-3"],
               ["Adrenaline, novelty, helping out", "Tiredness, boredom, short tempers, worry about money and family",
                "Routines either hold or sag; some people withdraw, others push too hard"]],
     [0.33, 0.34, 0.33]),
    ("h2", "What helps"),
    ("side", "lh-rota", [
        ("bullets", ["<b>Roles and a rota.</b> Water, wood, cooking, garden, checking on neighbours. Everyone, including "
                     "children, has a real job.",
                     "<b>A short weekly meeting</b> to check stores, share out jobs and air grievances before they grow.",
                     "<b>Some privacy every day</b> for everyone, even 30 minutes.",
                     "<b>Learning.</b> School work for children a few hours a day, and a skill for adults: the offline "
                     "library in Volume 14 has courses, books and how-to guides.",
                     "<b>Mark the calendar.</b> Keep weekends, birthdays and a treat night."]),
    ], 0.28, 70),
    ("callout", "Signs to look for", "Withdrawing, sleeping much more or less, snapping, drinking more, saying things "
     "are hopeless. Talk about it, share the load, and use the support lines in Volume 13, section 5.", "info"),
    ("h3", "Pooling with neighbours"),
    ("p", "Three months is a long time for one household and a manageable one for a road or a townland. "
          + C("v16.community_groups")),
    ("bullets", ["Make a skills and kit list: who has a chainsaw ticket, a generator, a well, nursing experience, a "
                 "polytunnel.",
                 "Share a weekly meal: one pot feeds three families for the same fuel.",
                 "Share water points, tools and childcare; buy staples in bulk together.",
                 "Keep checking on people who live alone (Volume 9, section 6)."]),

    ("h1", "10. Money and admin"),
    ("p", "In a long emergency, money problems often outlast the emergency itself. Cash for the short term: Volume 10, "
          "section 4. Documents pack: Volume 8, section 5."),
    ("table", [["Risk", "What helps"],
               ["Income stops", "Savings for 3 months of essential spending, if you can build them. Know your monthly "
                "essentials and which direct debits can pause."],
               ["Cards and banking down", "Cash in small notes in two places; a paper list of accounts and helpline "
                "numbers."],
               ["Bills and payments", "Contact lenders, landlords and suppliers early: most have hardship "
                "arrangements if you ask before you fall behind."],
               ["Insurance", "Read your home policy now: storm, flood, freezer contents, alternative "
                "accommodation. Photograph your home and contents once a year."],
               ["Someone else may need to act for you", "A will and an enduring power of attorney; a note for a "
                "trusted person saying where things are."]],
     [0.27, 0.73]),
    ("small", C("v16.money_help")),

    ("pb",),
    ("h1", "11. A 12-month build-up plan"),
    ("p", "One area a month, starting any month. Move the garden and fuel jobs to suit the season."),
    ("fig", plan_fig(CW), "Figure 6. A year of steady building. Rotation starts as soon as the first food goes in."),
    ("table", [["When", "Focus", "Jobs"]] + [[m, f"<b>{f}</b>", j] for m, f, j in PLAN],
     [0.13, 0.17, 0.7]),
    ("h2", "Level 4 checklist"),
    ("checklist", ["Levels 1-3 in place (Volume 0)", "Roof area measured; tank sized",
                   "Tank, first flush and mesh fitted", "Gravity filter + spare elements",
                   "Well tested this year (if you have one)", "90 days of staples for everyone",
                   "Store rotated through the kitchen", "Multivitamins and vitamin D",
                   "Two gas cylinders + a spare", "Logs for a winter, seasoning",
                   "Daily load written down", "Battery and panels sized; winter plan",
                   "Wired work by an electrician, notified", "Medicine buffer agreed",
                   "Dentist, optician, spare glasses", "90-day hygiene and first-aid stock",
                   "Long-term toilet plan and cover material", "Handwashing stations",
                   "Veg beds and seed for two years", "Household rota agreed",
                   "Neighbour skills and kit list", "Savings, insurance, documents checked",
                   "A weekend trial on stores only", "Rotation dates in the calendar"], 2),
]
