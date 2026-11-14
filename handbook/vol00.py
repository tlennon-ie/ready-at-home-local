from series import CW, SERIES, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors

A = colors.HexColor("#3A3F44")

VOL = dict(num=0, file="RAH-00-Start-Here.pdf",
           cover_lines=["How the series works and where to start",
                        C("v00.cover_risks"),
                        "Your household plan, numbers and yearly check-up"])


RISKS = [(lab, int(lc), int(ir)) for lab, lc, ir in CROWS("risk_matrix")]  # (label, likelihood 0-2, impact 0-2)


def risk_matrix(W, narrow=False):
    from reportlab.graphics.shapes import Drawing, Rect, Circle
    cols = [["#F4E3A1", "#F2C27A", "#E8955E"], ["#F7EFC8", "#F4E3A1", "#F2C27A"], ["#E7F1E2", "#F7EFC8", "#F4E3A1"]]
    if narrow:
        x0, cell = 44, (W - 46) / 3
        legend = [G.wr(f"{i + 1}. {lab}", G.NB, W - 10) for i, (lab, _, _) in enumerate(RISKS)]
        lh = sum(len(l) for l in legend) * G.NB * 1.3
        y0 = lh + 40
        H = y0 + 3 * cell * 0.62 + 4
        ch = (H - y0 - 4) / 3
    else:
        x0, y0 = 74, 32
        cell = (W - x0 - 2) / 3
        H = 206
        ch = (H - y0 - 2) / 3
    d = Drawing(W, H)
    for r in range(3):
        for c in range(3):
            d.add(Rect(x0 + c * cell, y0 + (2 - r) * ch, cell, ch, fillColor=colors.HexColor(cols[r][c]),
                       strokeColor=colors.white, strokeWidth=2))
    s = 8 if narrow else 7.5
    for i, lab in enumerate(["Low", "Medium", "High"]):
        G.txt(d, x0 + (i + 0.5) * cell, y0 - 11, lab, s, G.F, G.GREY, "middle")
        G.txt(d, x0 - 5, y0 + (i + 0.5) * ch - 3, lab, s, G.F, G.GREY, "end")
    G.txt(d, x0 + 1.5 * cell, y0 - 24, "LIKELIHOOD in any given year  \u2192", s + 0.5, G.FB, G.INK, "middle")
    G.txt(d, 0, H - 10, "IMPACT", s + 0.5, G.FB, G.INK)
    if not narrow:
        G.txt(d, 0, H - 21, "on your", 7.5, G.F, G.INK)
        G.txt(d, 0, H - 31, "household", 7.5, G.F, G.INK)
    for c in range(3):
        for r in range(3):
            here = [(i, lab) for i, (lab, lc, ir) in enumerate(RISKS) if lc == c and ir == r]
            if not here:
                continue
            cx, top = x0 + c * cell, y0 + (r + 1) * ch
            if narrow:  # numbered dots in a row, centred
                n = len(here)
                for k, (i, lab) in enumerate(here):
                    px = cx + cell / 2 + (k - (n - 1) / 2) * 22
                    d.add(Circle(px, top - ch / 2, 8.5, fillColor=A, strokeColor=colors.white))
                    G.txt(d, px, top - ch / 2 - 3.3, str(i + 1), 9, G.FB, colors.white, "middle")
            else:       # dot + label, stacked inside the cell
                lines = [(lab, G.wr(lab, 7.6, cell - 26, G.FB)) for i, lab in here]
                tot = sum(len(l) * 9.5 for _, l in lines) + 6 * (len(lines) - 1)
                y = top - ch / 2 + tot / 2 - 7
                for lab, ls in lines:
                    d.add(Circle(cx + 12, y + 2.8, 4.5, fillColor=A, strokeColor=colors.white))
                    for ln in ls:
                        G.txt(d, cx + 21, y, ln, 7.6, G.FB, G.INK)
                        y -= 9.5
                    y -= 6
    if narrow:
        y = lh + 2
        for ls in legend:
            for ln in ls:
                G.txt(d, 0, y - G.NB, ln, G.NB)
                y -= G.NB * 1.3
        return d
    return G.set_narrow(d, risk_matrix(G.NW, True))


def calendar(W):
    rows = [("Monthly", "#3E7D4F", "Test smoke & CO alarms. Eat 2-3 stored meals and replace them. Charge power banks, "
             "lanterns and the power station to 80-100%."),
            ("Every 3 months", "#5B8DB8", "Check grab bags (clothes still fit, batteries, phone chargers). Run the radio "
             "and torches. Rotate bottled water you've opened. Check medicine expiry dates."),
            ("Every 6 months (clock change)", "#D9A441", "Refill stored tap water. Review this plan with everyone. "
             "Practise the fire escape route. Check the first-aid kit."),
            (C("v00.season_label"), "#B3261E", C("v00.season_text"))]
    return G.traffic(rows, W)


content = [
    ("h1", "1. How the series works"),
    ("p", "<b>Ready at Home</b> is a set of short handbooks you can print, punch and keep in one folder. Each volume "
          "stands on its own, but they all link together. Start with this one: it helps you work out what matters "
          "most for your household, then points you to the right volume."),
    ("table", [["Vol", "Handbook", "Read it when..."]] + [[str(n), f"<b>{t}</b>", s] for n, t, s, _, _ in SERIES],
     [0.07, 0.33, 0.60]),
    ("callout", "The three things that matter most",
     ["<b>Water.</b> You can't flush, wash or cook without it. Store it first (Vol 3).",
      C("v00.three_things_warmth"),
      "<b>Knowing what to do.</b> Basic first aid and a family plan are free and make the biggest difference (Vols 5, 9)."],
     "tip"),
    ("h2", C("v00.likely_title")),
    ("p", C("v00.likely_text")),
    ("fig", risk_matrix(CW), C("v00.risk_caption")),
] + CEXTRA("v00.after_risks") + [
    ("pb",),
    ("h1", "2. How prepared do you want to be?"),
    ("p", f"Work up in stages. Each level builds on the last, and Level 1 can be done in a weekend for under {money(100)}."),
    ("small", "Official advice is short on purpose: most emergencies last days, so the EU and the UK say 72 hours, "
              "Switzerland about a week, Germany ten days. Levels 1-2 match that. Level 3 covers the rare two-week "
              "outage. Level 4 is for households that want to go further; Volume 16 explains how, a little at a "
              "time."),
    ("fig", G.ladder([("Level 1", "72 hours", ["3 days of water (9 L/person)", "Torch + spare batteries per person",
                                                "Power bank charged", "3 days of no-cook food",
                                                "Battery or wind-up radio", "First-aid kit", f"Cash ({money(100, 200)})",
                                                "This plan filled in"]),
                      ("Level 2", "1 week", ["Water for 7 days or a way to treat it", "Camping stove + fuel",
                                             "One warm room plan", "Power station or big power banks",
                                             "7 days of meals (Vol 1, 11)", "Grab bags packed", f"Medicines buffer agreed with {C('health.gp')}"]),
                      ("Level 3", "2 weeks +", ["Water filter + rain collection", "Dehydrated meal stock",
                                                "30-day pantry rotation", "Solar charging", "Off-grid comms (Vol 9)",
                                                "First-aid course done", "Offline library and maps (Vol 14)", "Neighbour network"]),
                      ("Level 4", "3 months + (optional)", ["Rain tank + filter you can renew",
                                                            "90 days of staples, rotated",
                                                            "A season of fuel", "Solar + battery",
                                                            "Medicine buffer, toilet plan",
                                                            "Garden, neighbours (Vol 16)"])],
                     CW, ["#6B7A84", "#4D5A63", "#3A3F44", "#5C2E3E"]),
     "Figure 2. Readiness levels. Most households should aim for Level 2; Level 4 (Volume 16) is optional."),
    ("h2", "Your first weekend: 10 jobs"),
    ("checklist", ["Fill in the household plan (next pages)", "Save emergency numbers in every phone",
                   "Find the water stopcock, gas valve and fuse board (Vol 7)", "Test smoke and CO alarms",
                   "Store 9 litres of water per person", "Put a torch by every bed",
                   "Charge and label power banks", "Buy a battery/wind-up FM radio",
                   "Set aside 3 days of no-cook food", f"Put {money(100, 200)} cash somewhere safe"], 2),
    ("pb",),
    ("h1", "3. Household emergency plan"),
    ("p", "Fill this in by hand, keep one copy in this folder and one in each grab bag. Take a photo of it on every "
          "phone."),
    ("h2", "People in the house"),
    ("form", ["Name", "Date of birth", "Medical conditions / allergies", "Medicines & doses", "Mobile"], 6,
     [0.18, 0.13, 0.27, 0.25, 0.17], 22),
    ("h2", "Key contacts"),
    ("form", ["Who", "Name", "Phone", "Notes"], 9, [0.22, 0.25, 0.2, 0.33], 20),
    ("small", f"Include: {C('health.gp')}, {C('health.ooh_doctor')}, pharmacy, vet, two nearby neighbours, an out-of-area contact (a "
              f"relative in {C('local.other_area')} everyone checks in with), school or crèche, work, "
              f"{C('local.council')}, insurance policy numbers."),
    ("pb",),
    ("h2", "Where things are in our home"),
    ("kv", ["Water stopcock (inside)", "Water stopcock (outside / road)", "Gas meter & shut-off valve",
            C("home.fuel_shutoff"), "Fuse board / main switch", "Well pump / pressure switch (if any)",
            "Torches & batteries", "First-aid kit", "Grab bags", "Stored water", "Spare keys",
            "Important documents", "Emergency cash (and any kept with family elsewhere)"]),
    ("h2", "Meeting points"),
    ("kv", ["1. Just outside the house (fire)", "2. In our area (can't get home)", "3. Out of area (evacuation)",
            "Out-of-area contact person"]),
    ("h2", "Special needs to plan for"),
    ("kv", ["Medical equipment needing power", "Medicines that must stay cold", "Mobility / hearing / sight",
            "Babies & young children", "Pets & animals", "Elderly neighbours we check on"]),
    ("pb",),
    ("h1", "4. Keeping it current"),
    ("p", "A plan only works if the batteries are charged and the food is in date. Tie these jobs to dates you'll "
          "remember, like the clock changes."),
    ("fig", calendar(CW), "Figure 3. The yearly maintenance rhythm."),
    ("h2", "When a warning is issued"),
    ("p", C("v00.warnings_intro")),
    ("fig", G.traffic([tuple(r) for r in CROWS("warning_levels")], CW),
     "Figure 4. Turning weather warnings into actions."),
] + CBLOCK("v00.training")
