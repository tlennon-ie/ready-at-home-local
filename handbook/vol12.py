from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle, Polygon, PolyLine

A = colors.HexColor("#3F6B47")
VOL = dict(num=12, file="RAH-12-Outdoor-Skills.pdf",
           cover_lines=["Lighting fires: ferro rods, char cloth, a five-part fire kit",
                        "Cutting wood safely, tarp shelters and eight useful knots",
                        "Finding your way without a phone",
                        "Fishing for the pot, cleaning a fish, and what the law says about traps"])

WOOD = colors.HexColor("#8A5A32")


FLAME = colors.HexColor("#E2B33B")


def _fuel_sizes(w):
    sizes = [("Tinder", "fluffy, dry: cotton wool + Vaseline, birch bark, dry grass", 1),
             ("Kindling", "matchstick to pencil thick, dead and snapping dry", 3),
             ("Fuel", "thumb to wrist thick, added gradually", 7)]
    fs = 8.6 if w > 200 else 7.6
    lead = fs * 1.26
    blocks = [(t, G.wr(sub, fs, w - 10), sw) for t, sub, sw in sizes]
    H = sum(20 + len(l) * lead for _, l, _ in blocks) + 2
    d = Drawing(w, H)
    y = H
    for t, ls, sw in blocks:
        y -= 10
        d.add(Line(4, y, 52, y, strokeColor=WOOD, strokeWidth=sw))
        G.txt(d, 60, y - 3.5, t, fs + 1, G.FB, G.INK)
        y -= 16
        for ln in ls:
            G.txt(d, 4, y, ln, fs)
            y -= lead
        y += 6
    return d


def _pic(name, h=92):
    """A raster figure (img/<name>.jpg) as a Drawing of height h, centred and scaled to fit the panel."""
    import os
    from PIL import Image as _PI
    from reportlab.graphics.shapes import Image as _GI
    from series import IMG_DIR

    def g(w):
        fn = os.path.join(IMG_DIR, name + ".jpg")
        iw, ih = _PI.open(fn).size
        sc = min((w - 4) / iw, h / ih)
        d = Drawing(w, h)
        d.add(_GI((w - iw * sc) / 2, (h - ih * sc) / 2, iw * sc, ih * sc, fn))
        return d
    return g


_teepee = _pic("of-firelay-teepee", 96)
_logcabin = _pic("of-firelay-logcabin", 96)


def fire_lays(W):
    return G.panels([("FUEL SIZES", _fuel_sizes, None),
                     ("TEEPEE", _teepee, "Quick to catch, good for boiling water. Leave a gap on the windward side to "
                      "light it."),
                     ("LOG CABIN", _logcabin, "Burns steadily and makes good coals for cooking.")], W, A)


TARP = colors.HexColor("#5B8DB8")
GRASS = colors.HexColor("#6B8E4E")


def _aframe(w):
    d = Drawing(w, 112)
    gy = 12
    cx = w / 2
    d.add(Line(4, gy, w - 4, gy, strokeColor=GRASS, strokeWidth=2))
    for tx in (14, w - 14):
        d.add(Rect(tx - 4, gy, 8, 96, fillColor=WOOD, strokeColor=None))
    d.add(Line(14, 92, w - 14, 92, strokeColor=G.INK, strokeWidth=1.2))
    d.add(Polygon([cx, 92, cx - 56, gy, cx + 56, gy], fillColor=TARP, strokeColor=G.INK))
    d.add(Polygon([cx, 72, cx - 24, gy, cx + 24, gy], fillColor=colors.HexColor("#3E6E96"), strokeColor=None))
    for px, dx in ((cx - 56, -12), (cx + 56, 12)):     # guy lines to pegs, above the ground line
        d.add(Line(px, gy, px + dx, gy, strokeColor=G.INK, strokeWidth=1.2))
        d.add(Polygon([px + dx - 2, gy, px + dx + 2, gy, px + dx, gy - 6], fillColor=G.INK, strokeColor=None))
    G.txt(d, w - 18, 96, "ridge line", 7, G.F, G.GREY, "end")
    return d


def _leanto(w):
    d = Drawing(w, 112)
    gy = 12
    px = w * 0.36
    d.add(Line(4, gy, w - 4, gy, strokeColor=GRASS, strokeWidth=2))
    d.add(Rect(px - 8, gy, 8, 96, fillColor=WOOD, strokeColor=None))
    d.add(Polygon([px, 88, w - 22, gy, px, gy], fillColor=colors.HexColor("#EEF4F9"), strokeColor=None))
    d.add(Line(px, 88, w - 22, gy, strokeColor=TARP, strokeWidth=5))
    G.arrow(d, w - 4, 86, w - 40, 86, col=G.GREY)
    G.txt(d, w - 4, 92, "wind", 7, G.F, G.GREY, "end")
    G.icon(d, "flame", px - 46, gy, None, 0.55)
    G.txt(d, px - 35, gy + 27, "fire", 7, G.F, G.GREY, "middle")
    return d


def shelters(W):
    return G.panels([("A-FRAME (front view)", _aframe, "Ridge line between two trees, tarp draped over, edges pegged "
                      "down. Best in wind and rain."),
                     ("LEAN-TO (side view)", _leanto, "One edge tied high, the other pegged to the ground. Open side "
                      "away from the wind; reflects a fire's heat.")], W, A)


NORTH_TEXT = ["At night: find the Plough (the 'saucepan'). Follow the two stars at the end of the pan about five times "
              "the gap between them. That's the Pole Star, almost exactly north.",
              C("v12.sun_by_day")]


def _sky(w):
    """the Plough and the Pole Star, pointer stars ~5 gaps from Polaris"""
    H = 196
    d = Drawing(w, H)
    d.add(Rect(0, 0, w, H, rx=8, ry=8, fillColor=colors.HexColor("#1B2A41"), strokeColor=None))
    ox = (w - 230) / 2
    pts = [(14, 52), (46, 62), (74, 66), (100, 66), (104, 40), (136, 34), (141, 60)]   # Alkaid ... Merak, Dubhe
    pts = [(ox + x, y) for x, y in pts]
    line = colors.HexColor("#6C7FA0")
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d.add(Line(ax, ay, bx, by, strokeColor=line, strokeWidth=1))
    d.add(Line(pts[3][0], pts[3][1], pts[6][0], pts[6][1], strokeColor=line, strokeWidth=1))
    for (px, py) in pts:
        d.add(Circle(px, py, 2.6, fillColor=colors.white, strokeColor=None))
    (mx, my), (dx, dy) = pts[5], pts[6]
    gx, gy = dx - mx, dy - my
    polx, poly = dx + 4.6 * gx, dy + 4.6 * gy
    gold = colors.HexColor("#E2B33B")
    d.add(Line(dx, dy, polx, poly - 8, strokeColor=gold, strokeWidth=1, strokeDashArray=[3, 3]))
    for k in range(1, 5):   # tick marks: one pointer-gap each
        tx, ty = dx + k * gx, dy + k * gy
        d.add(Line(tx - 3, ty, tx + 3, ty, strokeColor=gold, strokeWidth=1))
    G.icon(d, "star", polx - 10, poly - 12, gold, 0.5)
    G.txt(d, polx - 14, poly - 7, "Pole Star", 8.6, G.FB, colors.white, "end")
    G.txt(d, polx - 14, poly - 18, "NORTH", 7.5, G.FB, gold, "end")
    G.txt(d, dx + 10, dy - 2, "pointers", 7.5, G.F, colors.HexColor("#AFC0DA"))
    G.txt(d, ox + 30, 22, "The Plough", 8.6, G.FB, colors.white)
    return d


def north_star(W, narrow=False):
    if narrow:
        return G.stack([_sky(W), G.text_block(NORTH_TEXT, W, G.NB, 8)], W, 12)
    d = G.side_by_side(_sky(int(W * 0.4)), G.text_block(NORTH_TEXT, W * 0.6 - 18, 8.6, 14), W, 18)
    return G.set_narrow(d, north_star(G.NW, True))


content = [
    ("h1", "1. Fire"),
] + CBLOCK("v12.fire_law") + [
    ("fig", fire_lays(CW), "Figure 1. Gather everything before you strike a spark: twice as much kindling as you "
                           "think you need."),
    ("h2", "Using a ferro rod"),
    ("side", "of-ferro", [
        ("steps", ["Make a fist-sized nest of tinder. A Vaseline cotton ball catches every time and burns for a minute "
                   "or more.",
                   "Hold the rod's tip right in the tinder at about 45°.",
                   "Hold the striker still against the rod and pull the rod back sharply. This keeps you from knocking "
                   "the tinder over.",
                   "When it catches, shield it and feed in the thinnest kindling, then bigger pieces.",
                   "Don't smother it: fire needs air. Blow gently at the base if it struggles."]),
    ], 0.34),
    ("h2", "Home-made fire starters"),
    ("cards", [("of-vaseline", "Vaseline cotton balls", "Rub a blob of petroleum jelly into cotton wool balls until "
                "they're saturated but still fluffy inside. Pack 20 into an old pill tub or film canister. Pull one "
                "open to expose dry fibres before striking. Burns 2-3 minutes, works when damp."),
               ("of-charcloth", "Char cloth", "Cut 100% cotton (old jeans or a T-shirt) into 5 cm squares. Put them "
                "in a small tin with a nail hole in the lid and set it in a fire or on a camping stove outdoors. Smoke "
                "and gas jet out of the hole; when it stops (5-10 min), take it off and let it cool fully before "
                "opening. The black squares catch a single spark and glow."),
               ("of-steelwool", "9 V battery and steel wool", "Fine (0000 grade) steel wool fluffed out on a stone. "
                "Touch both terminals of a 9-volt battery to it and it glows instantly; blow gently into tinder. Keep "
                "the battery's cap on and store it apart from the steel wool so they can't touch in your kit.")],
     3, False),
    ("callout", "Not with phone power banks or lithium batteries",
     "You'll see videos using a lithium power bank or phone battery to light steel wool. Don't: shorting a lithium "
     "battery can make it overheat, vent toxic gas or catch fire, and you also lose the power bank you need for "
     "your phone. A cheap 9 V alkaline battery is the right tool.", "danger"),
    ("h2", "A five-part fire kit in a tin"),
    ("side", "of-firekit", [
        ("p", "Put one in every grab bag and the car. Each part backs up another, so it still works if something gets "
              "wet or lost."),
        ("table", [["Part", "What to pack"],
                   ["1. Flame", "A cheap lighter and a box of matches in a sealed bag"],
                   ["2. Spark", "Ferro rod and striker (works soaking wet, thousands of strikes)"],
                   ["3. Tinder", "6-10 Vaseline cotton balls in a tube; a few squares of char cloth"],
                   ["4. Extender", "A tea light or candle stub to hold a flame while kindling catches"],
                   ["5. Dry", "A zip bag around everything, plus a little dry twine or birch bark"]],
         [0.25, 0.75]),
    ], 0.3),

    ("h1", "2. Cutting wood safely"),
    ("imgrow", [("of-saw", "Saw on a sawhorse or log, at hip height, the cut just past the support."),
                ("of-axe", "Splitting: block on a chopping block, feet apart, axe swung down between them.")], None),
    ("table", [["Do", "Don't"],
               ["Wear boots, gloves and safety glasses. Clear the area of people, pets and trip hazards", "Cut with "
                "anyone within two axe-lengths of you, or with children nearby"],
               ["Use a bow saw for logs: let the saw do the work with long, steady strokes", "Hold small pieces in "
                "your hand while you cut or split them"],
               ["Split on a solid chopping block so the axe ends in wood, not the ground or your leg", "Swing an axe "
                "towards your feet or across your body"],
               ["Keep blades sharp (blunt tools bounce) and guarded when not in use", "Use a chainsaw without training "
                f"and full protective gear, or cut trees touching power lines (call {C('power.op')})"],
               ["Stop when you're tired: most injuries happen at the end of a session", "Leave tools lying in grass"]],
     [0.5, 0.5]),

    ("h1", "3. Shelter"),
    ("side", "of-tarp", [
        ("p", "A tarp (3×3 m), 15 m of paracord and a few pegs give you a dry space to cook, wait out rain, or shelter "
              "in the garden if the house is unsafe."),
    ], 0.3, 50),
    ("fig", shelters(CW), "Figure 2. Two simple tarp shelters."),

    ("h1", "4. Eight useful knots"),
    ("p", "Knots are easiest to learn with a piece of string in your hands. Tie each one ten times and they'll stay "
          "with you."),
    ("cards", [("kn-bowline", "Bowline", "A fixed loop that won't slip or jam: round a tree, a rescue loop. Small loop, "
                "end up through it ('out of the hole'), round behind the standing part ('round the tree'), back down "
                "the hole. Pull tight."),
               ("kn-reef", "Reef (square) knot", "Joining two ends of the same cord: bandages, bundles. Left over right "
                "and under, then right over left and under. Not for loads that matter."),
               ("kn-eight", "Figure-of-eight", "A stopper so a rope can't pull through a hole or pulley. Loop the end "
                "round the standing part, then pass it down through the first loop."),
               ("kn-clove", "Clove hitch", "Quickly tying to a post or pole. Two turns, the second crossing over the "
                "first, with the end tucked under the second turn."),
               ("kn-sheet", "Sheet bend", "Joining two ropes of different thickness. Make a bight in the thick rope; "
                "pass the thin one up through it, round behind both strands, and under itself."),
               ("kn-roundturn", "Round turn & two half hitches", "Tying a line to a ring, rail or post so it holds "
                "under load. Two full turns round, then two half hitches round the standing part."),
               ],
     4, False, 33),
    ("cards", [("kn-tautline", "Taut-line hitch", "Adjustable tension for tarp and tent guy lines. Round the peg, then "
                "two turns round the standing line inside the loop and one outside. Slide to tighten."),
               ("kn-truckers", "Trucker's hitch", "Pulling a ridge line or load tie-down really tight. A loop in the "
                "line acts as a pulley; pull down hard and finish with two half hitches.")],
     1, False, 32),
    ("small", "Knot images are original vector drawings from the structures in US Army FM 21-76 and Verrill's Knots, "
              "Splices and Rope Work (public domain); taut-line and trucker's checked against USCG PTC Developer "
              "(CC BY-SA 4.0, structure only, nothing copied)."),

    ("h1", "5. Finding your way"),
    ("bullets", [f"Keep paper maps for your area: {C('maps.paper_long')}.",
                 "Download offline maps on your phone before you need them (Volume 14).",
                 "Your phone's GPS works with no mobile signal; it's the map that needs downloading in advance.",
                 "Note landmarks, junctions and distances on any walk, especially in fog on hills."]),
    ("fig", north_star(CW), "Figure 3. Finding north without a compass."),
    ("h2", "Using a compass with a map"),
    ("side", "of-compass", [
        ("steps", ["Lay the compass on the map with its edge joining where you are to where you're going.",
                   "Turn the dial until the orienting lines line up with the map's north-south grid lines (N at the "
                   "top).",
                   "Lift the compass off. Turn your body until the red needle sits inside the red outline arrow.",
                   "Walk in the direction of the travel arrow. Pick a landmark on that line, walk to it, repeat."]),
    ], 0.24, 30),

    ("h1", "6. Foraging: a word of caution"),
    ("p", C("v12.foraging")),
    ("small", "<b>Going further.</b> Growing and saving seed for the long haul: Volume 16, section 8."),
] + CEXTRA("v12.after_foraging") + [

    ("h1", "7. Fishing for the pot"),
    ("p", "Fishing is the one wild food that can realistically add to a household's meals. It supplements the food "
          "store (Volumes 11 and 16), it doesn't replace it, and the rules still apply in an emergency."),
    ("table", [["What", "Where and when", "Kit and method"],
               ["Mackerel", "Piers, harbour walls and safe rocks, about June to October, best at dawn and dusk",
                "A string of 'feathers' or a shiny spinner on a handline or rod, jigged up and down"],
               ["Coarse fish (roach, perch, bream)", "Lakes, canals and slow rivers, all year", "Float or ledger "
                "with worms, bread or sweetcorn. Bony: best in a fish cake or soup"],
               ["Trout", "Rivers and lakes in season; most waters need a permit", "Worm or spinner after rain. "
                "Return undersized fish"],
               ["Shellfish (mussels, cockles, winkles)", "Clean shores well away from harbours, outfalls and river "
                "mouths, and only when no toxin warning is in force", "Gather at low tide, keep cool and alive, "
                "cook the same day until the shells open"]],
     [0.2, 0.4, 0.4]),
    ("p", "<b>A basic kit (about " + money(30, 60) + "):</b> a handline or cheap telescopic rod and reel, 100 m of "
          "20 lb line, hooks in sizes 2-6, mackerel feathers, a spinner, a few weights, a float, a small knife and a "
          "bag. Bait: garden worms, bread, bacon rind or a strip of the first fish you catch."),
    ("bullets", ["<b>Safety first.</b> Rocks and piers in a swell drown experienced anglers every year. Fish with "
                 "someone, wear a lifejacket near deep water, never turn your back on the sea, and stay off flooded "
                 "riverbanks.",
                 "<b>Dispatch quickly.</b> One or two firm blows to the top of the head with a short stick, then cut "
                 "the gills to bleed it. Keep the catch cold and shaded and gut it within a few hours.",
                 "<b>Shellfish are the risky one.</b> " + C("v12.shellfish_check") + " Algal-bloom toxins survive "
                 "cooking. Discard any shellfish open before cooking or shut after it."]),
] + CBLOCK("v12.fish_law") + [

    ("h1", "8. Gutting and cooking fish safely"),
    ("side", "of-fish-gut", [
        ("steps", ["Rinse the fish and lay it on a board. If it has scales, scrape them off from tail to head with "
                   "the back of the knife.",
                   "Put the knife tip in the vent (the small hole near the tail) and cut shallowly along the belly "
                   "to the gills, without bursting the gut.",
                   "Pull out the innards in one handful, cut them free at the throat, and scrape out the dark blood "
                   "line along the backbone with a spoon or thumbnail.",
                   "Cut out the gills (they spoil first), rinse the cavity well and pat dry. Small fish cook whole; "
                   "fillet big ones by cutting along the backbone from head to tail on each side."]),
    ], 0.3, 24),
    ("side", "of-fish-cook", [
        ("p", "<b>Cook it through.</b> Fish is done when the flesh is opaque to the bone and flakes easily: about "
              "63°C in the thickest part. Fry, grill, bake in foil in the embers, or poach in a soup. Never eat "
              "freshwater fish raw, pickled, cold-smoked or lightly cured: pike, perch and trout can carry parasites "
              "that only thorough cooking (or 24 hours in a deep freeze) kills."),
        ("p", "<b>Guts and heads</b> draw rats and flies. Bury them at least 30 cm deep away from water and the "
              "house, bin them, or return sea-fish offal to the sea. Don't compost them."),
    ], 0.3, 24),
    ("bullets", ["<b>No fridge?</b> Gutted and kept cool and shaded, eat within a day. <b>Salt</b> fillets in a "
                 "thick layer of salt under a weight for 1-2 days, then dry them in a breeze (soak before cooking). "
                 "<b>Hot-smoke</b> over a small fire in a covered tin for an hour or more: it cooks and part-preserves. "
                 "Preserving and canning: Volume 11, section 5.",
                 "<b>Don't eat it if</b> the eyes are sunken and cloudy, the gills grey or slimy, the flesh soft, or "
                 "it smells of ammonia or sour; if it was found dead or taken from water with dead fish, scum or an "
                 "algal bloom; or if it's shellfish from anywhere a warning is in force."]),

    ("h1", "9. Trapping: know the law first"),
    ("p", "Be honest about trapping: for a household it yields very little for a lot of work, and the law is "
          "strict for good reasons. A rabbit is a few hundred calories; a shelf of tins is a month. Stored food "
          "(Volume 11), a garden (Volume 16) and a fishing line feed you far better than the woods, and in a real "
          "emergency your neighbours and the authorities matter more than any snare."),
] + CBLOCK("v12.trap_law") + [
    ("h3", "Handling wild game"),
    ("bullets", ["Wear gloves to skin and gut any wild animal; wash hands and knife well afterwards. "
                 + C("v12.game_risk"),
                 "Don't eat an animal that looked sick, was found dead, or has spotted organs or a bad smell when "
                 "opened. Cook game right through (no pink, 75°C). Bury the remains away from water."]),
]
