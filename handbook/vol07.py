import math
from series import CW, C, CNUM, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import PolyLine, Drawing, Rect, Line, Circle, Polygon, Ellipse

A = colors.HexColor("#4D5A63")
VOL = dict(num=7, file="RAH-07-Home-Systems-and-Repairs.pdf",
           cover_lines=["Find and use your water, gas and electricity shut-offs",
                        "Burst and frozen pipes, storm damage, broken windows",
                        "Flooding: before, during and after"])


BRASS = colors.HexColor("#C8A15A")


def _stopcock(w):
    """side view of a stopcock on a pipe, with a curved 'clockwise' arrow over the handle seen from above"""
    d = Drawing(w, 78)
    cx = w / 2
    d.add(Rect(cx - 66, 6, 132, 14, fillColor=BRASS, strokeColor=G.INK))
    d.add(Rect(cx - 8, 20, 16, 18, fillColor=BRASS, strokeColor=G.INK))
    d.add(Ellipse(cx, 42, 24, 7, fillColor=G.RED, strokeColor=G.INK))
    # clockwise arrow (seen from above): an arc over the handle ending in a head
    pts = []
    for k in range(0, 23):
        a = math.radians(200 - k * 10)
        pts += [cx + 34 * math.cos(a), 58 + 9 * math.sin(a)]
    d.add(PolyLine(pts, strokeColor=G.INK, strokeWidth=1.6))
    G.arrow(d, pts[-4], pts[-3], pts[-2], pts[-1], col=G.INK, w=1.6, head=6)
    G.txt(d, cx, 72, "turn clockwise to close", 7.6, G.FB, G.INK, "middle")
    return d


def _gasvalve(w):
    d = Drawing(w, 78)
    for k, (lab, on) in enumerate([("ON", True), ("OFF", False)]):
        cx = w / 2 - 36 + k * 72
        d.add(Rect(cx - 4, 18, 8, 58, fillColor=BRASS, strokeColor=G.INK))
        if on:
            d.add(Rect(cx - 3, 30, 6, 34, fillColor=colors.HexColor("#E2B33B"), strokeColor=G.INK))
        else:
            d.add(Rect(cx - 17, 44, 34, 6, fillColor=colors.HexColor("#E2B33B"), strokeColor=G.INK))
        G.txt(d, cx, 3, lab, 9, G.FB, G.GREEN if on else G.RED, "middle")
    return d


def _fuseboard(w):
    d = Drawing(w, 78)
    bw = 136
    x = (w - bw) / 2
    d.add(Rect(x, 8, bw, 62, rx=4, ry=4, fillColor=colors.HexColor("#EDEFF1"), strokeColor=G.INK))
    d.add(Rect(x + 9, 20, 28, 40, fillColor=G.RED, strokeColor=G.INK))
    G.txt(d, x + 23, 37, "MAIN", 6.8, G.FB, colors.white, "middle")
    for k in range(6):
        d.add(Rect(x + 45 + k * 14.5, 26, 10, 28, fillColor=colors.white, strokeColor=G.INK))
        d.add(Rect(x + 47 + k * 14.5, 40, 6, 9, fillColor=G.INK, strokeColor=None))
    return d


def shutoffs(W):
    return G.panels([
        ("WATER STOPCOCK", _stopcock, "Usually under the kitchen sink. A second one is often outside at the boundary "
         "(a small cover in the footpath). If it's stiff, don't force it: try gently back and forth.", "#1C7C8C"),
        ("GAS METER VALVE", _gasvalve, "Handle in line with the pipe = ON. Turn it a quarter turn so it's across the "
         "pipe = OFF. Only turn back on if you can relight pilots safely; otherwise call a gas installer.", "#C0561C"),
        ("FUSE BOARD", _fuseboard, "The main switch turns off everything. Trip switches (MCBs/RCDs) protect circuits. "
         "Dry hands, and stand on a dry floor. Never touch it if water is near the board.", "#1F4E79")], W)


def flood_timeline(W):
    return G.timeline([("Warning", C("v07.flood_warning")),
                       ("Hours before", "Move valuables, documents and electricals upstairs. Put flood barriers or "
                        "sandbags at doors and airbricks."),
                       ("Water rising", "Turn off electricity at the main switch, only if it's dry to reach. Turn off "
                        "gas. Go upstairs."),
                       ("During", "Never walk or drive through flood water: 15 cm can knock you over, 30 cm can float "
                        "a car."),
                       ("After", "Photograph everything. Don't use electrics until checked. Clean with disinfectant. "
                        "Treat water as unsafe (Vol 3).")], W, A, h=165)


content = [
    ("h1", "1. Know your house"),
    ("p", "In a burst pipe, gas leak or flood you have minutes. Find these now, label them with a tag, and fill in the "
          "map in Volume 0. Make sure every adult (and older children) knows where they are."),
    ("fig", shutoffs(CW), "Figure 1. The three shut-offs every adult in the house should be able to use."),
    ("imgrow", [("hs-stopcock", "Water: turn the stopcock clockwise to close."),
                ("hs-gasvalve", "Gas: turn the lever a quarter turn so it's across the pipe."),
                ("hs-fuseboard", "Electricity: main switch down to OFF.")], None),
    ("table", [["System", "Where to look", "Also know"],
               ["Water", "Under kitchen sink; where the pipe enters the house; outside boundary box",
                C("v07.water_also_know")],
               ["Gas (mains)", "Next to the meter (inside or in an outside box)", CNUM('gas.op','gas.number')],
               ["LPG / bottled gas", "On top of the bottle or tank", "Turn clockwise to close"],
              ] + CROWS("shutoff_heating_rows") + [
               ["Electricity", "Fuse board in hall, under stairs or utility room", CNUM('power.op')],
               ["Well pump", "Pump house or under the house; pressure switch", "Fuse/isolator for the pump"],
               ["Septic tank", "Garden", "Don't overload it after a flood; get it checked"]],
     [0.17, 0.43, 0.40]),
    ("h1", "2. Leaks & burst pipes"),
    ("fig", G.step_cards([("Water off", C("v07.water_off_card"), "tap"),
                          ("Electrics off", "If water is near sockets, lights or the board, switch off at the main "
                           "switch if it's dry to do so.", "bulb"),
                          ("Drain down", C("v07.drain_down_card"), "drop"),
                          ("Contain it", "Buckets, towels, move furniture. Pierce a bulging ceiling at the lowest "
                           "point with a bucket under it.", "bucket"),
                          ("Patch it", "Pipe repair clamp or self-amalgamating tape over the split as a temporary "
                           "fix.", "wrench"),
                          ("Record & call", "Photograph damage for the insurer. Call a plumber. Check the electrics "
                           "are dry before use.", "camera")], CW, A, cols=3, card_h=112),
     "Figure 2. Burst pipe: first six steps."),
    ("side", "hs-pipe", [
        ("h3", "A temporary pipe repair"),
        ("steps", ["Turn the water off and dry the pipe.",
                   "Wrap self-amalgamating tape tightly over the split, stretching it as you go, overlapping by half, "
                   "5 cm beyond each side.",
                   "Or fit a pipe repair clamp (15 mm or 22 mm, to match your pipe) centred on the split.",
                   "Turn the water back on slowly and check. Get a plumber to make a proper repair."]),
    ], 0.3, 55),
    ("h2", "Preventing and thawing frozen pipes"),
    ("do_dont",),
]
content[-1] = ("fig", G.do_dont(["Lag pipes in the attic, garage and outside walls", "Lag or cover outside taps",
                                 "Keep heating on low (about 12°C) if you're away in frost",
                                 "Open the attic hatch in a cold snap so some warmth gets up",
                                 "Thaw slowly with a hairdryer or hot-water towels, working from the tap end"],
                                ["Use a blowtorch or naked flame", "Leave a frozen pipe without turning off the water",
                                 "Pour boiling water on plastic pipes",
                                 "Ignore a tap with no flow in frost: it's often frozen"], CW), None)
content += [
    ("h1", "3. Storm damage"),
    ("table", [["Problem", "Temporary fix", "Safety"],
               ["Broken window", "Tape cracked glass in an X. Board with plywood/OSB screwed into the frame, or heavy "
                "plastic sheeting and battens.", "Thick gloves; sweep and vacuum glass; keep pets and children out"],
               ["Slates or tiles off", "Bucket any leaks inside. A tarp over the damaged area, weighted or battened.",
                "Don't go on a roof in wind, rain or alone. Wait for a roofer if you're unsure"],
               ["Fallen tree", f"Leave it if it's touching lines ({CNUM('power.op_short')}). Small branches: clear by hand.",
                "Chainsaws only with training and protective gear"],
               ["Fence or shed down", "Weigh down or tie loose panels so they can't blow about.", "Wait until wind "
                "drops"],
               ["Chimney damage", "Don't light a fire until checked.", "Keep clear of the area below"],
               ["Water coming in", "Find the source: roof, flashing, window, gutter. Clear blocked gutters when safe.",
                "Turn off electrics in affected rooms"]],
     [0.17, 0.48, 0.35]),
    ("side", "hs-board", [
        ("h3", "Boarding a broken window"),
        ("steps", ["Wear thick gloves and eye protection. Pick out loose glass from the frame, working from the top.",
                   "Cut plywood or OSB (12 mm or thicker) a little larger than the opening.",
                   "Screw it to the frame (not nails: screws come out without more damage) every 20-30 cm.",
                   "From inside, cover the gap with heavy plastic and tape to keep the draught out."]),
    ], 0.3, 55),
    ("h2", "Tool and repair kit"),
    ("checklist", ["Adjustable spanner and pipe wrench", "Screwdrivers and a cordless drill + bits",
                   "Pipe repair clamps (15 & 22 mm)", "Self-amalgamating tape", "Duct tape and gaffer tape",
                   "Heavy tarp (4×6 m) and bungees", "Plywood/OSB sheets for windows", "Box of screws and nails",
                   "Hammer, saw, utility knife", "Work gloves and safety glasses", "Buckets, mop, towels",
                   "Stopcock key (for outside boundary box)", "Torch / headtorch", "Sandbags or flood sacks",
                   "Wet & dry vacuum (if you have power)", "Contacts for plumber, electrician, roofer"], 2),
    ("h1", "4. Flooding"),
    ("fig", flood_timeline(CW), "Figure 3. Flood timeline."),
    ("side", "hs-sandbags", [
        ("h3", "Keeping water out"),
        ("bullets", ["Sandbags (or self-inflating flood sacks, which store flat) across doorways, two layers, joints "
                     "overlapping like bricks, with a plastic sheet behind them.",
                     "Fit flood boards to doors and covers to airbricks if your house is at risk.",
                     "Move valuables, documents and electricals upstairs early.",
                     "Turn off electricity and gas before water reaches sockets or appliances."]),
    ], 0.3, 55),
    ("callout", "Stay safe around flood water",
     ["It can be contaminated with sewage, fuel and chemicals: wear gloves and boots, wash hands, cover cuts.",
      "Hidden hazards: open manholes, debris, live electrics.",
      "Don't let children play in it. Throw out food that's been touched by it, even sealed packets."], "danger"),
    ("h2", "After a flood"),
    ("steps", ["Contact your insurer before throwing anything out. Photograph and list damaged items.",
               "Have a registered electrician check the wiring before switching back on.",
               "Get a gas installer to check boilers and appliances that were under water.",
               "Pump out water gradually. Remove wet carpets, underlay and plasterboard.",
               "Clean and disinfect all hard surfaces. Ventilate and use dehumidifiers to dry out (it can take weeks).",
               f"Watch for mould. Get help from {C('local.council_poss')} emergency line if you can't stay in the house."]),
    ("h1", "5. Snow & ice"),
    ("bullets", ["Keep a bag of rock salt or grit and a snow shovel. Clear paths early, before snow is packed down.",
                 "Don't use boiling water to clear steps: it refreezes as ice.",
                 "Check gutters and roof valleys after heavy snow; large build-ups can damage gutters.",
                 C("v07.snow_fuel"),
                 "Stock up the pantry (Vol 11) when snow is forecast. Rural roads can be impassable for days."]),
]
