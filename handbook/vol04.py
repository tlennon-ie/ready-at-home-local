from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, Polygon, Ellipse

A = colors.HexColor("#A8462F")
VOL = dict(num=4, file="RAH-04-Cooking-and-Warmth.pdf",
           cover_lines=[C("v04.cover_heating"),
                        "Cooking on camping stoves and the BBQ; haybox cooking",
                        "Draughts, layers, one warm room, safe homemade light"])


HAYBOX_STEPS = ["Bring the pot to a full boil (stew: simmer 10 min first).",
                "Lid on tight. Move it straight into the box (no peeking).",
                "Pack insulation all round and on top.",
                "Leave it: rice 30-45 min, porridge overnight, stews 2-4 h, meal bags 30 min.",
                "Reheat to boiling before serving if it's below 63°C (piping hot)."]


def _haybox_pic(w):
    d = Drawing(w, 194)
    x0 = (w - 200) / 2
    d.add(Rect(x0, 24, 200, 140, rx=6, ry=6, fillColor=colors.HexColor("#C8A66A"), strokeColor=G.INK))
    d.add(Rect(x0 + 15, 39, 170, 110, rx=30, ry=30, fillColor=colors.HexColor("#F2E6C8"), strokeColor=None))
    for k in range(18):
        d.add(Line(x0 + 20 + (k * 37) % 160, 44 + (k * 23) % 100, x0 + 28 + (k * 37) % 160, 50 + (k * 23) % 100,
                   strokeColor=colors.HexColor("#C9B07A"), strokeWidth=1))
    d.add(Rect(x0 + 60, 64, 80, 55, rx=4, ry=4, fillColor=G.INK, strokeColor=None))
    d.add(Rect(x0 + 55, 119, 90, 6, fillColor=G.INK, strokeColor=None))
    G.txt(d, x0 + 100, 89, "hot pot", 8.5, G.FB, colors.white, "middle")
    d.add(Rect(x0, 164, 200, 14, rx=4, ry=4, fillColor=colors.HexColor("#A88A52"), strokeColor=G.INK))
    G.txt(d, x0 + 100, 184, "insulated lid / cushion", 7.8, G.F, G.INK, "middle")
    G.txt(d, x0 + 100, 10, "packed with duvets, sleeping bag, cushions or towels", 7.5, G.F, G.INK, "middle")
    return d


def haybox(W, narrow=False):
    if narrow:
        return G.stack([_haybox_pic(W), G.numbered_list(HAYBOX_STEPS, W, A, G.NB, gap=6)], W, 12)
    d = G.side_by_side(_haybox_pic(230), G.numbered_list(HAYBOX_STEPS, W - 250, A, 8.4, gap=9), W, 20)
    return G.set_narrow(d, haybox(G.NW, True))


content = [
    ("h1", "1. Keeping your heating working"),
    ("p", "Most heating problems in a cold snap are small ones you can fix yourself in a few minutes. Knowing how "
          "saves a cold night waiting for a call-out."),
    ("h2", "Bleeding a radiator"),
    ("side", "ht-radiator", [
        ("p", "If a radiator is cold at the top and warm at the bottom, air is trapped in it."),
        ("steps", ["Turn the heating off and let the radiators cool (hot water can spray).",
                   f"Hold a cloth under the bleed valve at the top corner. Fit a radiator key ({C('currency.few')} in "
                   "any hardware shop; keep two).",
                   "Turn the key a quarter turn anticlockwise. You'll hear air hissing out.",
                   "As soon as water starts to dribble out, close it again (clockwise). Don't over-tighten.",
                   "Do every radiator that needed it, starting downstairs.",
                   "Check the boiler pressure gauge. Sealed systems usually sit at 1-1.5 bar when cold. If it has "
                   "dropped below 1, top it up using the filling loop as your boiler manual describes."]),
    ], 0.34),
] + CBLOCK("v04.heating_system") + [
    ("h1", "2. Lighting a proper fire"),
    ("p", "An open fire or stove is a great backup, but only if it's lit well and the chimney is clean. A cold, smoky "
          "fire wastes fuel and coats the chimney with tar."),
    ("side", "ht-firelay", [
        ("h3", "The top-down fire"),
        ("steps", ["Open the stove's air vents fully (or the damper on an open fire).",
                   "Bottom layer: 2-3 larger logs or a few lumps of smokeless fuel, side by side.",
                   "Middle: a layer of smaller split logs crossways on top.",
                   "Top: a generous layer of dry kindling with 2 firelighters (or twists of newspaper) in it.",
                   "Light the top. It burns down through the layers with little smoke and needs no fiddling.",
                   "After 15-20 minutes, once the bigger logs are burning well, close the vents partly to slow "
                   "the burn."]),
    ], 0.36),
    ("table", [["Do", "Don't"],
               ["Burn dry, seasoned wood (under 20% moisture), smokeless fuel or approved briquettes", "Burn wet "
                "wood, painted or treated timber, pallets, plastic or rubbish"],
               ["Have the chimney swept at least once a year (twice if burning a lot of wood)", "Leave a fire "
                "burning overnight in an open grate, or leave the room without a fireguard if children are about"],
               ["Fit a carbon monoxide alarm in the room and keep a fireguard in front", "Use petrol, paraffin or "
                "barbecue fluid to light a fire"],
               ["Store fuel off the ground and under cover, a few days' supply indoors to dry", "Close a stove "
                "right down to smoulder all night; it causes tar build-up"]],
     [0.5, 0.5]),
    ("small", C("v04.solid_fuel_rules")),

    ("h1", "3. Cooking without mains power"),
    ("table", [["Stove", "Fuel", "Use indoors?", "Notes"],
               ["Single-burner camping stove", "Butane cartridge", "Only in a well-ventilated room, window open, CO "
                "alarm, never left alone", "Cheap and quick. Butane struggles below about 5°C."],
               ["Twin-burner camping stove", "Propane bottle", "Better outdoors or a well-ventilated porch",
                "Good for family meals."],
               ["Meths (Trangia-type)", "Methylated spirits", "Ventilated room, on a non-flammable surface",
                "Silent, fuel keeps for years. Flame is hard to see."],
               ["Wood-burning stove", "Wood, smokeless fuel", "Yes, if it's an installed stove with a swept "
                "chimney", "Cook and boil a kettle on top."],
               ["Charcoal or gas BBQ", "Charcoal, propane", "<b>No</b>. Outdoors only", "Gives off carbon "
                "monoxide; never bring it inside, even when cooling."],
               ["Kelly kettle / rocket stove", "Twigs, scrap wood", "No", "Boils water fast, outside."]],
     [0.22, 0.17, 0.3, 0.31]),
    ("side", "ht-bbq", [
        ("h3", "Boiling a kettle on the barbecue"),
        ("steps", ["Set the BBQ up outdoors on level ground, well away from the house, sheds and fences.",
                   "Gas: light a burner (or the side burner) and put a stovetop kettle or pot straight on the grill.",
                   "Charcoal: light it and wait until the coals are covered in grey ash (20-30 minutes). Spread "
                   "them into a tight pile under the kettle.",
                   "A metal stovetop kettle or saucepan with a lid works; never an electric kettle.",
                   "Fill flasks with every kettle you boil, so the next cup needs no fuel.",
                   "Let charcoal die out completely outside before putting it away. Never bring it into a house, "
                   "porch, garage or tent."]),
    ], 0.36),
    ("callout", "Stove safety", ["Use stoves on a stable, non-flammable surface away from curtains and cupboards.",
                                 "Change gas cartridges outdoors, away from any flame.",
                                 "Keep a fire blanket within reach and children well back.",
                                 "Turn off at the valve when finished. Store cylinders upright, outside the living "
                                 "space."], "warn"),
    ("h2", "How much cooking gas to keep"),
    ("table", [["Task", "Gas used (roughly)", "Per 230 g cartridge"],
               ["Boil 1 litre of water", "10-15 g", "15-20 litres boiled"],
               ["One meal bag (350-500 ml water)", "5-8 g", "about 30 meals"],
               ["Simmer a meal 10 minutes", "15-20 g", "about 12 meals"],
               ["A simple day for one person (3 meals, 2 hot drinks)", "40-60 g", "about 4 days"]],
     [0.45, 0.25, 0.30]),
    ("small", "Approximate for a canister stove with a lid on the pot. Plan on one 230 g cartridge per person every "
              "3-4 days. Meals that only need hot water added (Volume 1), couscous, instant noodles and porridge oats "
              "use the least fuel and water."),
    ("h2", "Haybox (retained-heat) cooking"),
    ("p", "The best way to save fuel. Food keeps cooking in its own heat inside an insulated box, like a slow cooker "
          "with no power. Good for rice, porridge, pasta, stews and the meal bags in Volume 1."),
    ("img", "ht-haybox", "A box, a lidded pot and old bedding is all you need.", 0.38, 50),
    ("fig", haybox(CW), "Figure 1. How to haybox."),
    ("callout", "Food safety", "Food should still be steaming hot (above 63°C) when you take it out. If it has cooled "
     "to lukewarm, bring it back to a full boil before eating. Don't leave cooked food in the box overnight to eat "
     "later.", "warn"),
    ("small", "<b>Going further.</b> How much gas and firewood a season takes, and storing it legally: Volume 16, "
              "section 4."),

    ("h1", "4. Staying warm"),
    ("p", C("v04.house_cools")),
    ("img", "ht-layers", "Figure 2. Layering: base, mid, outer, plus hat, socks and gloves. Trapped air does the work, "
                         "so several loose layers beat one thick one.", 0.95, 75),
    ("table", [["Layer", "What to wear"],
               ["Base", "Wool, merino or synthetic thermals. Avoid cotton next to the skin; it holds damp."],
               ["Mid", "Fleece or a wool jumper. Two thin layers beat one thick."],
               ["Outer", "A down or synthetic jacket indoors if needed; windproof and waterproof outside."],
               ["Ends", "Hat, thick socks, slippers, fingerless gloves. Cold hands and feet make you miserable "
                "fastest."]],
     [0.15, 0.85]),
    ("h2", "One warm room"),
    ("side", "ht-warmroom", [
        ("bullets", ["Pick one room: the smallest, sunniest one with the fewest outside walls.",
                     "Shut the doors to every other room and put draught snakes along the bottom.",
                     "Open curtains in sunshine; close them, plus a blanket, as soon as the light goes.",
                     "Rugs, blankets or even cardboard on bare floors.",
                     "Everyone in together: each person gives off about as much heat as a 100 W bulb.",
                     "Sleep there too if the rest of the house gets very cold."]),
    ], 0.36),
    ("h2", "Stopping draughts"),
    ("imgrow", [("ht-draught", "Draught snake and heavy curtain at the door."),
                ("ht-window", "Foam strip and film kit on a leaky window.")], None),
    ("table", [["Where", "Quick fix", "Cost"],
               ["Bottom of doors", "Draught snake (or a rolled towel); brush strip screwed to the door", money(5, 15)],
               ["Door and window frames", "Self-adhesive foam or rubber strip in the gap", money(5, 10) + " a roll"],
               ["Single-glazed or leaky windows", "Shrink-film secondary glazing kit (applied with a hairdryer), or "
                "bubble wrap pressed onto wet glass", money(10, 20)],
               ["Letterbox and keyhole", "Letterbox brush, keyhole cover", money(5)],
               ["Unused chimney", "Chimney balloon or a removable board. <b>Remove before lighting a fire.</b>",
                money(20, 30)],
               ["Floorboards and skirting", "Flexible filler or a rug", money(5)]],
     [0.26, 0.6, 0.14]),
    ("callout", "Keep air vents open", "Don't block wall vents or window trickle vents in any room with a fire, stove, "
     "boiler or gas heater. They supply the air those appliances need to burn safely.", "warn"),
    ("h2", "Portable gas heaters"),
    ("side", "ht-heater", [
        ("p", "A cabinet heater running on a butane or propane bottle can warm a living room for a day or so per "
              "bottle. Used carefully, it's a useful backup."),
        ("bullets", ["Buy one with an oxygen depletion sensor (ODS) and tip-over cut-off.",
                     "Keep a window open a little and a working CO alarm in the room.",
                     "Never use one in a bedroom, bathroom, small room, caravan or tent, or while asleep.",
                     "Keep it a metre from furniture and curtains. Change bottles outdoors.",
                     "A wood-burning stove that's properly installed is safer for long outages."]),
    ], 0.3),
    ("h2", "Warmth tricks that work"),
    ("table", [["Do", "Why"],
               ["Hot water bottle with hot (not boiling) water, in a cover", "Boiling water perishes rubber and can "
                "scald. Replace bottles every couple of years."],
               ["Eat regularly and have hot drinks", "Your body turns food into heat."],
               ["Move about every hour", "Ten minutes of activity warms you through (Volume 13 has ideas)."],
               ["Sleep in a hat, in a sleeping bag under the duvet", "Several degrees warmer than a duvet alone."],
               ["Put a mat or blanket <b>under</b> you", "You lose heat into a cold mattress or floor."],
               ["Foil (Mylar) blanket, as a last resort", "Wrapped inside your clothes or bedding it holds body heat; "
                "on its own it's crinkly and gets damp. Blankets and sleeping bags are better."]],
     [0.5, 0.5]),
    ("callout", "Never use these to heat a room",
     "Gas hobs or ovens, barbecues, patio heaters, camping stoves or generators. They give off carbon monoxide, a gas "
     "you can't see or smell (see Volume 2).", "danger"),

    ("h1", "5. Light without power"),
    ("p", "LED headtorches and lanterns are the safest and brightest option (Volume 2). Candles and oil lamps are a "
          "backup. Lit flames are the most common cause of house fires during power cuts, so use them carefully."),
    ("imgrow", [("ht-oillamp", "A cooking-oil lamp in a jar."),
                ("ht-candles", "Tin candles with home-made wicks.")], None),
    ("table", [["Light", "How to make it", "Notes"],
               ["Cooking-oil lamp", "Bend a paperclip or florist's wire into a stand that holds a cotton wick (a "
                "strip of old T-shirt or a shoelace) upright. Put it in a jam jar with 2-3 cm of olive or vegetable "
                "oil; the wick should stick up about 5 mm above the oil. Let the wick soak, then light it.",
                "Olive oil is hard to ignite if spilled, which makes it a safer choice. About an hour per tablespoon."],
               ["Tuna-tin lamp", "A tin of tuna in oil: push a hole in the lid, feed in a twist of paper or cotton, "
                "let it soak for a minute, light.", "Burns 1-2 hours. Eat the tuna afterwards."],
               ["Fat or wax candle", "Melt lard, dripping or leftover candle wax in a pan of hot water (never over a "
                "direct flame). Pour into a tin with a cotton wick held upright by a clothes peg or pencil across "
                "the top.", "Lard candles are smoky and smell of cooking; wax is cleaner."],
               ["Crayon candle", "Stand a wax crayon upright in a dish and light the tip of the paper label.",
                "Lasts about 30 minutes. Fun in an emergency, not a long-term light."]],
     [0.18, 0.54, 0.28]),
    ("callout", "Flame safety", ["Always stand flames on a plate or tray, on a stable surface, away from curtains, "
                                 "books and anything that can catch.",
                                 "Never leave one burning in an empty room or while sleeping.",
                                 "Keep them out of reach of children and pets.",
                                 "Have a working smoke alarm on every floor (Volume 8)."], "danger"),

    ("h1", "6. Hypothermia"),
    ("p", "Hypothermia means the body's core has cooled below 35°C. It can creep up slowly indoors in a cold house, "
          "especially for older people, babies, and anyone who is unwell or has been drinking."),
    ("fig", G.traffic([("EARLY", "#D9A441", "Shivering, cold pale skin, tiredness, clumsy hands, slow speech. Get them "
                        "warm and dry now."),
                       ("SERIOUS", "#B3261E", "Shivering stops, confusion, very drowsy, slow breathing, hard to wake. "
                        f"Call {C('emergency.short')}."),
                       ("BABIES", "#7B3A6B", "May look well but feel cold, are limp, very quiet and won't feed. Call "
                        f"{C('emergency.short')}.")], CW),
     "Figure 3. Signs to look for."),
    ("steps", [f"Move them somewhere warmer and out of the wind. Call {C('emergency.short')} if you see the serious signs.",
               "Swap wet clothes for dry ones.",
               "Wrap them in blankets or a sleeping bag, including the head (not the face).",
               "Warm the middle of the body first: chest, neck, armpits, groin. Wrapped warm bottles or your own "
               "body heat work well.",
               "If they're alert and can swallow, give warm sweet drinks and food. No alcohol.",
               "Be gentle. Don't rub limbs, use a hot bath or put heat directly on the skin.",
               "Stay with them and keep checking on them."]),
    ("h2", "Check on people"),
    ("p", "During any cold-weather outage, look in on older neighbours and anyone living alone at least once a day. A "
          "warm drink, a spare blanket or a lift to somewhere with heat makes a real difference."),
]
