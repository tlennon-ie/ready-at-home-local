from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, Polygon

A = colors.HexColor("#1F4E79")
VOL = dict(num=2, file="RAH-02-Power-Cuts-and-Storms.pdf",
           cover_lines=["Before, during and after a big storm",
                        "Keeping food cold, lights on and phones charged",
                        "Power stations, generators and carbon monoxide safety"])


def fridge_timeline(W, narrow=False):
    rows = [("Fridge (door shut)", [(0, 4, "#3E7D4F", "OK"), (4, 48, "#B3261E", "high-risk food unsafe")]),
            ("Freezer, half full", [(0, 24, "#3E7D4F", "stays frozen"), (24, 48, "#D9A441", "check each item")]),
            ("Freezer, full", [(0, 48, "#3E7D4F", "stays frozen ~48 h if unopened")])]
    if narrow:
        rh, bh, left, right, fs = 44, 18, 4, W - 6, G.NB - 0.6
    else:
        rh, bh, left, right, fs = 32, 20, 110, W - 10, 7.5
    H = 22 + len(rows) * rh
    d = Drawing(W, H)
    hmax = 48

    def X(h):
        return left + h / hmax * (right - left)
    for h in ((0, 12, 24, 36, 48) if narrow else (0, 4, 12, 24, 36, 48)):
        d.add(Line(X(h), 14, X(h), H - 2, strokeColor=G.SILVER, strokeWidth=0.5))
        G.txt(d, X(h), 4, f"{h} h", 8 if narrow else 7.5, G.F, G.GREY,
              "start" if narrow and h == 0 else "end" if narrow and h == 48 else "middle")
    for i, (lab, segs) in enumerate(rows):
        y = H - (i + 1) * rh
        if narrow:
            if lab.startswith("Fridge"):
                lab += ": OK for about 4 h"
            G.txt(d, left, y + bh + 6, lab, G.NB, G.FB, G.INK)
        else:
            G.txt(d, left - 6, y + 6, lab, 8.2, G.FB, G.INK, "end")
        for a, b, c, t in segs:
            d.add(Rect(X(a), y, X(b) - X(a), bh, fillColor=colors.HexColor(c), strokeColor=colors.white))
            if X(b) - X(a) > G.tw(t, fs, G.FB) * G.SL + 8:
                G.txt(d, X(a) + 5, y + bh / 2 - fs * 0.36, t, fs, G.FB, colors.white)
    return d if narrow else G.set_narrow(d, fridge_timeline(G.NW, True))


def outage_timeline(W):
    return G.timeline([("0-1 h", f"Check it's not just you. Report to {C('power.op_short')}. Torches on. Note the time."),
                       ("1-4 h", "Keep fridge and freezer shut. Unplug sensitive electronics. Phones to power-save."),
                       ("4-12 h", "Move to one warm room. Eat fridge food first. Cook on a safe stove (Vol 4)."),
                       ("Day 1-2", "Charge phones from power station/car. Ration battery. Check neighbours twice a day."),
                       ("Day 3+", "Switch to stored water & meal bags (Vols 1, 3). Refill fuel. Keep to routines (Vol 13).")],
                      W, A, h=150)


def power_budget(W):
    rows = [("LED lantern (5 W)", 48, "#5B8DB8"), ("Wi-Fi router (10 W)", 24, "#5B8DB8"),
            ("TV, small (40 W)", 6, "#5B8DB8"), ("Fridge, average (50 W)", 5, "#D9A441"),
            ("Electric blanket, single (60 W)", 4, "#D9A441"), ("Gas/oil boiler controls & pump (120 W)", 2, "#B3261E"),
            ]
    return G.bars(rows, W, unit=" h", maxv=55)


content = [
    ("h1", "1. Before the storm"),
    ("p", C("v02.intro")),
    ("h2", C("v02.warning_heading")),
    ("checklist", ["Charge every phone, power bank, laptop and lantern", "Charge the power station to 100%",
                   "Fill water containers and the bath (washing and flushing)", "Fill the car with fuel; get some cash",
                   "Turn the freezer to its coldest setting", "Freeze bottles of water to fill gaps",
                   "Bring in bins, trampolines, garden furniture", "Park away from trees and power lines",
                   "Check torches and spare batteries", "Check on elderly or vulnerable neighbours",
                   "Download offline maps and save numbers", "Put stored meals and a stove where you can reach them"], 2),
    ("callout", "If someone at home depends on electricity for medical equipment",
     [C("v02.priority_register"),
      "Ask the equipment supplier (oxygen concentrator, CPAP, home dialysis, pumps) what backup they provide and how "
      "long the battery lasts.",
      "Have a plan to go somewhere with power (family, hospital) if an outage will last longer than your backup."],
     "danger"),
    ("h1", "2. When the power goes"),
    ("fig", G.decision_tree([
        ("Are your neighbours' lights out too?", f"Wider outage. Check {C('power.map')} or call {C('power.number')}.",
         "#1F4E79"),
        ("Has a trip switch or the main switch on your fuse board dropped?",
         "Unplug the last thing you switched on, then reset the switch. If it trips again, leave it off and call an "
         "electrician.", "#D9A441"),
        ("Do you smell burning or see scorch marks or sparks?",
         f"Turn off the main switch if it's safe. Get out and call {C('emergency.short')}.", "#B3261E"),
    ], CW, A, "Check your fuse board and meter first (and your credit, if you prepay). Otherwise call your electricity supplier.", "#4D5A63"),
     "Figure 1. Is it just my house?"),
    ("callout", "Fallen or damaged lines",
     "Always assume a fallen line is live, even if it's sparking or silent. Keep everyone, including pets, well back. "
     f"Don't touch anything it's lying on (fences, trees, cars, water). Call {C('power.op')} on {C('power.number')} "
     f"straight away, or {C('emergency.short')} if someone is hurt.", "danger"),
    ("h2", "The first day, hour by hour"),
    ("fig", outage_timeline(CW), "Figure 2. What to do as an outage goes on."),
    ("pb",),
    ("h1", "3. Food in the fridge and freezer"),
    ("p", "Keep the doors shut. Every opening lets out cold air. Food is safe as long as it stays at 5°C or below "
          "in the fridge and frozen solid in the freezer."),
    ("fig", fridge_timeline(CW), "Figure 3. Typical times with doors kept shut. A fridge thermometer removes the "
                                 "guesswork."),
    ("table", [["Food", "Above 5°C for more than 2-4 hours", "Notes"],
               ["Raw & cooked meat, fish, poultry", "Throw out", "Includes deli meats, sausages, leftovers"],
               ["Milk, cream, soft cheese, yoghurt", "Throw out", "Hard cheese and butter usually keep"],
               ["Cooked rice, pasta, potatoes", "Throw out", "Rice is a particular risk"],
               ["Eggs, egg dishes, custards", "Throw out", ""],
               ["Fruit, raw veg, jams, sauces, bread", "Usually fine", "Discard if mouldy, slimy or smells off"],
               ["Freezer food with ice crystals", "Safe to refreeze", "Quality may drop"],
               ["Freezer food fully thawed and warm", "Throw out", "Cook straight away only if still cold"]],
     [0.38, 0.28, 0.34]),
    ("callout", "If in doubt, throw it out", "Food that has gone unsafe often looks and smells normal. Never taste "
     "something to check it.", "warn"),
    ("h2", "Make your freezer last longer"),
    ("bullets", ["A full freezer stays cold far longer. Fill gaps with bottles of water (leave room to expand).",
                 "Group items together and cover the freezer with blankets or a duvet (don't block vents once power "
                 "returns).", "Eat fridge food first, then freezer food, then stored food."]),
    ("pb",),
    ("h1", "4. Light, power & phones"),
    ("h2", "Lighting"),
    ("fig", G.do_dont(["A headtorch for every person (hands free)", "LED lanterns for rooms",
                       "Rechargeable batteries plus a set of alkaline spares", "Glow sticks for children's rooms and stairs",
                       "Solar garden lights: bring them in at night as night lights"],
                      ["Candles near curtains, children, pets or in bedrooms", "Leaving a candle unattended, even briefly",
                       "Paraffin or oil lamps without good ventilation", "Car headlights for long (flat battery)"], CW),
     "Figure 4. LED lights are safer, brighter and cheap. Volume 4 covers candles and oil lamps as a backup."),
    ("h2", "What a power station can run"),
    ("p", "A typical 'river size' power station (about 250-300 Wh, such as the EcoFlow River 3 Plus) gives roughly "
          "240 Wh of usable power. Runtime is roughly <b>usable Wh ÷ watts</b>."),
    ("fig", power_budget(CW), "Figure 5. Approximate hours on one full charge of a ~240 Wh usable power station."),
    ("table", [["Charging", "Energy per charge", "Charges from ~240 Wh"],
               ["Smartphone", "about 15 Wh", "about 15"], ["Tablet", "about 30 Wh", "about 8"],
               ["Laptop", "about 60 Wh", "about 4"], ["Power bank 20,000 mAh", "about 75 Wh", "about 3"],
               ["Headtorch / lantern", "5-10 Wh", "25+"]], [0.4, 0.3, 0.3]),
    ("bullets", [C("v02.high_draw"),
                 "<b>Recharge it</b> from a car, a solar panel, or a friend with power (Section 5).",
                 "Many central-heating boilers won't fire without electricity. Ask "
                 f"{C('trades.electrician')} about fitting a plug so the boiler can run from a power station or "
                 "generator.",
                 "Medical devices first, then light, then communications, then comfort."]),
    ("h2", "Phones when the network struggles"),
    ("bullets", ["Mobile masts have backup batteries that can run out in a long outage. Texts get through when "
                 "calls don't.", "Turn on low-power mode, lower brightness, turn off Bluetooth and location.",
                 "Agree a check-in time with family (e.g. 8 am and 8 pm) instead of calling all day.",
                 C("v02.radio_bullet")]),
    ("pb",),
    ("h1", "5. Backup power: car, power station, generator"),
    ("h2", "Power from the car"),
    ("side", "pw-inverter", [
        ("p", "A car battery holds roughly 500-700 Wh, but you need to keep enough to start the engine. Treat the car as a "
              "charger that runs while the engine is on."),
        ("bullets", ["USB sockets and a 12 V USB adapter charge phones and power banks.",
                     "A small inverter (150 W) in the 12 V socket runs a laptop or router.",
                     "A larger inverter (300-1000 W) clips straight onto the battery terminals: red to +, black to -. "
                     "Keep the engine running while you use it.",
                     "Choose a 'pure sine wave' inverter for laptops and medical devices.",
                     "Run the engine outdoors only, never in a garage, and not with the exhaust near a window."]),
    ], 0.34),
    ("h2", "Power stations and solar"),
    ("side", "pw-station", [
        ("p", "A portable power station is a big rechargeable battery with sockets. It's silent, safe indoors and has "
              "no fumes. Size it to what you'd actually run (Figure 5)."),
        ("table", [["Panel", "Summer day", "Winter day"],
                   ["100 W", "300-500 Wh", "50-150 Wh"],
                   ["200 W", "600-1000 Wh", "100-300 Wh"]], [0.3, 0.35, 0.35]),
        ("small", C("v02.solar_note")),
    ], 0.34),
    ("h2", "Generators"),
    ("side", "pw-generator", [
        ("bullets", ["Run it outdoors only, at least 6 metres from doors, windows and vents, exhaust pointing away "
                     "from the house. Never in a garage, shed, porch or under a carport.",
                     "Plug appliances into the generator itself with outdoor-rated extension leads.",
                     C("v02.generator_backfeed"),
                     "Switch it off and let it cool before refuelling.",
                     "Keep it dry: use it under an open-sided cover, not a tarp wrapped round it."]),
    ], 0.34),
    ("side", "pw-oilchange", [
        ("h3", "Looking after a generator"),
        ("steps", ["Check the oil level on the dipstick before every use, on level ground.",
                   "Change the oil after the first 5-20 hours (see the manual), then every 50-100 hours, or every "
                   "season.",
                   "To change it: run for a few minutes to warm the oil, switch off and let it cool a little, drain "
                   "it into a pan, refill with the grade in the manual (often 10W-30) to the mark.",
                   f"Take old oil to {C('local.recycling')}.",
                   "Run it for 15 minutes under a light load once a month, so it starts when you need it.",
                   "Keep a spare spark plug, an air filter and a funnel with it."]),
    ], 0.34),
] + CBLOCK("v02.fuel_storage") + [
    ("small", "<b>Going further.</b> For power over months (sizing panels and a battery to your daily load, winter "
              "yields, why a generator alone doesn't scale), see Volume 16, sections 4-5."),
    ("h2", "Carbon monoxide"),
    ("p", "Carbon monoxide (CO) is a poisonous gas with no smell or colour, given off by anything that burns fuel. "
          "Power cuts raise the risk because people use stoves, barbecues and generators they don't normally use. A "
          "CO alarm on every floor gives you early warning."),
    ("fig", G.icon_grid([("head", "Headache", "Often the first sign. Does it ease outside?"),
                         ("spiral", "Dizziness", "Feeling faint, confused or unsteady"),
                         ("drop", "Nausea", "Feeling sick or being sick"),
                         ("wind", "Breathless", "Short of breath, chest tight"),
                         ("clock", "Tiredness", "Unusual sleepiness"),
                         ("people", "Others too", "Several people or pets unwell at once"),
                         ("alarm", "CO alarm", "One on every floor, near boilers, stoves and bedrooms"),
                         ("phone", "Act", f"Get everyone into fresh air. Call {C('emergency.short')}.")], CW, A, cols=4),
     "Figure 6. Signs to look out for."),
    ("callout", "If you suspect CO", ["Turn off the appliance if you can do it quickly.",
                                      "Open doors and windows and get everyone outside.",
                                      f"Call {C('emergency.numbers')} if anyone has symptoms. Don't go back in until "
                                      "it's been checked.",
                                      C("v02.gas_smell")],
     "danger"),
    ("h1", "6. After the storm"),
    ("steps", ["Check on neighbours, especially anyone living alone or elderly.",
               "Walk round the outside of the house in daylight: roof, slates, chimney, gutters, trees, fences.",
               "Photograph all damage before you clear anything, for your insurer.",
               f"Leave fallen trees near lines to {C('power.op_short')}. Chainsaws need training and protective gear.",
               "When power returns, switch appliances back on a few at a time.",
               "Check the fridge and freezer contents (Section 3) before eating anything.",
               "Recharge everything, refill water, restock what you used and write down what you wished you'd had."]),
]
