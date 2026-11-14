from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle

A = colors.HexColor("#A3456F")
VOL = dict(num=13, file="RAH-13-Kids-Morale-and-Wellbeing.pdf",
           cover_lines=["Talking to children about emergencies",
                        "A daily routine, games for kids and fun for adults",
                        "Ten-minute exercises, stretches and calming practices"])


BOX_TEXT = ["Box breathing calms the body's stress response in a couple of minutes. Trace the square with a finger. "
            "Repeat 4-6 rounds.",
            "For children: 'smell the flower' (breathe in through the nose), 'blow out the candle' (slowly out "
            "through the mouth). Five times."]


def _box(w):
    d = Drawing(w, 168)
    s = 112
    x, y = (w - s) / 2, 26
    d.add(Rect(x, y, s, s, fillColor=None, strokeColor=A, strokeWidth=3))
    G.txt(d, x + s / 2, y + s + 9, "Breathe IN  4", 9, G.FB, A, "middle")
    G.txt(d, x + s / 2, y - 16, "Breathe OUT  4", 9, G.FB, A, "middle")
    G.txt(d, x + s + 8, y + s / 2 - 3, "HOLD 4", 9, G.FB, A)
    G.txt(d, x - 8, y + s / 2 - 3, "HOLD 4", 9, G.FB, A, "end")
    G.arrow(d, x + 10, y + s, x + s - 10, y + s, col=A)
    G.arrow(d, x + s, y + s - 10, x + s, y + 10, col=A)
    G.arrow(d, x + s - 10, y, x + 10, y, col=A)
    G.arrow(d, x, y + 10, x, y + s - 10, col=A)
    G.txt(d, x + s / 2, y + s / 2 - 4, "4 seconds", 8, G.F, G.GREY, "middle")
    G.txt(d, x + s / 2, y + s / 2 - 15, "each side", 8, G.F, G.GREY, "middle")
    return d


def box_breath(W, narrow=False):
    if narrow:
        return G.stack([_box(W), G.text_block(BOX_TEXT, W, G.NB, 8)], W, 10)
    d = G.side_by_side(_box(240), G.text_block(BOX_TEXT, W - 262, 8.6, 12), W, 22)
    return G.set_narrow(d, box_breath(G.NW, True))


def routine(W):
    return G.timeline([("Morning", "Get up at the usual time, wash, dress, breakfast. Check-in call/text."),
                       ("Late morning", "Jobs: water, tidy, check stores. Kids get a job too."),
                       ("Lunch", "A hot meal if possible. Fresh air walk in daylight."),
                       ("Afternoon", "Games, reading, school work, building, crafts."),
                       ("Evening", "Dinner together, radio news once, then cards or stories."),
                       ("Bed", "Same bedtime. Torches by beds. A calm wind-down.")], W, A, h=150)


activities = [C("v13.kids_cards"), "Board games and jigsaws", "Build a blanket fort",
              "Torch shadow puppets", "Storytelling: everyone adds a sentence", "Write and act a play",
              "Draw a map of the house or garden", "Treasure hunt with clues", "I spy / 20 questions",
              "Learn three knots (Vol 12)", "Bake on the camping stove (pancakes)", "Read aloud by headtorch",
              "Make a 'storm diary' with drawings", "Paper aeroplanes competition", "Learn morse code (SOS)",
              "Stargazing on a clear night", "Indoor obstacle course", "Rock painting", "Origami",
              "Make a weather station (rain gauge)", "Sing-song / instruments", "Lego or building challenge",
              "Plant seeds on a windowsill", "Write letters to relatives", "Charades", "Puppet show with socks",
              "Make a family 'ready' poster", "Sort and check the grab bags together", "Hide and seek (lights on!)",
              "Draw the escape plan together (Vol 8)"]

content = [
    ("h1", "1. Talking to children"),
    ("p", "Children cope best when they know what's happening, have something useful to do, and see adults who are "
          "calm. They notice far more than we think, so silence often worries them more than honest, simple words."),
    ("table", [["Age", "What helps"],
               ["Under 5", "Short, simple explanations: 'The wind broke the power lines. Men are fixing them. We're "
                "safe here.' Cuddles, normal routines, a favourite toy, a night light."],
               ["5-11", "Answer questions honestly without scary detail. Give them a job (torch keeper, water monitor, "
                "checking on the dog). Let them help pack their own grab bag."],
               ["12+", "Include them in planning. Teach real skills: first aid, the shut-offs, using the stove. Respect "
                "their worries and let them talk to friends."]],
     [0.15, 0.85]),
    ("callout", "Things to say", ["\"You're safe. We have a plan and we know what to do.\"",
                                  "\"It's okay to feel scared. I feel a bit worried too, and that's normal.\"",
                                  "\"Here's what's going to happen next...\"",
                                  "\"What questions do you have?\""], "tip"),
    ("h2", "Watch for signs of stress"),
    ("p", "Clinginess, bed-wetting, nightmares, tummy aches, anger, going quiet, or acting younger than their age are "
          "common after a frightening event. Most settle in a few weeks with routine and reassurance. If they don't, "
          f"talk to your {C('health.gp')}."),
    ("h1", "2. A daily routine"),
    ("p", "Structure is one of the best things for morale, for adults as much as children. Keep normal times for "
          "getting up, eating and bed."),
    ("fig", routine(CW), "Figure 1. A simple day without power."),
    ("h1", "3. 30 things to do without power"),
    ("imgrow", [("kd-cards", "Cards and board games by lantern light."),
                ("kd-fort", "A blanket fort with torches and stories.")], None),
    ("checklist", activities, 2),
    ("h2", "Games that need nothing at all"),
    ("table", [["Game", "Ages", "How to play"],
               ["Twenty questions", "5+", "One thinks of something; the others ask yes/no questions to guess it in 20."],
               ["Story chain", "4+", "Each person adds one sentence to a story. Record it on a phone to listen back."],
               ["Simon says", "3+", "Do only the actions that start with 'Simon says'. Great for burning off energy indoors."],
               ["Shadow puppets", "3+", "One torch, a bare wall and your hands: rabbit, dog, bird, crocodile."],
               ["Sardines", "5+", "Reverse hide and seek: one hides, each finder squeezes in with them."],
               ["Categories", "7+", "Pick a letter and a list (animals, countries, foods); first to fill it wins."]],
     [0.2, 0.1, 0.7]),
    ("h2", "For the grown-ups"),
    ("bullets", [C("v13.adult_cards"), "Chess, draughts, Scrabble, a big jigsaw.",
                 "A book club of two: read the same book and talk about it.",
                 "Cook a 'store-cupboard challenge' meal for each other (Volume 11).",
                 "Learn a skill: knots (Volume 12), first aid (Volume 5), a few chords on a guitar.",
                 "Write letters to people you've been meaning to contact.",
                 "Plan the next family day out, the garden, or a project for when it's over."]),
    ("h1", "4. Moving every day"),
    ("p", "Ten minutes of gentle movement, morning and afternoon, keeps you warm, eases stiffness and lifts mood. "
          "Go at your own pace and stop if anything hurts; if you have a health condition, stick to what your doctor "
          "or physio has advised."),
    ("cards", [("ex-march", "March on the spot", "1 minute to warm up. Lift knees, swing arms."),
               ("ex-squat", "Sit-to-stand", "Stand up from a chair and sit back down slowly. 10 times."),
               ("ex-wallpush", "Wall press-ups", "Hands on the wall at shoulder height, bend elbows, push back. 10 times."),
               ("ex-lunge", "Supported lunges", "Hold a chair, step one foot forward and bend both knees a little. "
                "8 each side."),
               ("ex-plank", "Plank", "On forearms and knees (or toes), body straight. Hold 15-30 seconds."),
               ("ex-hamstring", "Hamstring stretch", "Sit, one leg straight, reach towards your toes. Hold 20 seconds "
                "each side."),
               ("ex-catcow", "Cat-cow", "On hands and knees, slowly round then arch your back. 8 slow breaths."),
               ("ex-chest", "Doorway chest stretch", "Forearms on the door frame, lean gently through. Hold 20 "
                "seconds.")], 4),

    ("callout", "Build a 'no-power box'", "One box with cards, games, a jigsaw, colouring books, crayons, puzzle books, "
     "a few new treats and glow sticks. Only open it during an outage: the novelty is half the fun.", "info"),
    ("h1", "5. Looking after your mind"),
    ("fig", box_breath(CW), "Figure 2. Box breathing."),
    ("h2", "Three more calming practices"),
    ("table", [["Practice", "How", "When"],
               ["5-4-3-2-1 grounding", "Name 5 things you can see, 4 you can hear, 3 you can touch, 2 you can smell, "
                "1 you can taste.", "When thoughts are racing or panic is building"],
               ["Body scan", "Lying down, move your attention slowly from toes to head, noticing and relaxing each "
                "part.", "At bedtime, to help sleep"],
               ["Three good things", "Each evening, everyone names three things that went well today, however "
                "small.", "Around the dinner table; good for children too"]],
     [0.22, 0.5, 0.28]),
    ("fig", G.icon_grid([("sun", "Daylight", "Get outside in daylight every day, even 15 minutes."),
                         ("clock", "Sleep", "Keep regular times. Limit caffeine after midday."),
                         ("pot", "Eat & drink", "Regular meals and water keep mood and energy steady."),
                         ("person", "Move", "A walk, stretches or chores burn off stress."),
                         ("radio", "Limit news", "Check updates twice a day, not constantly."),
                         ("chat", "Connect", "Talk to someone each day: a neighbour, a friend, family."),
                         ("star", "Small wins", "Tick off one job at a time. Notice what's going well."),
                         ("heart", "Be kind", "To yourself and each other. Tempers fray: take a breather.")],
                        CW, A, cols=4), "Figure 3. Eight things that keep people going."),
    ("h2", "Support lines (confidential)"),
    ("table", CROWS("support_lines"), [0.3, 0.38, 0.32]),
    ("h1", "6. Community"),
    ("p", "The most resilient households aren't the ones with the most kit, they're the ones that know their "
          "neighbours. Swap numbers, agree who checks on whom (Vol 9), share a generator or a stove, and look out for "
          "people living alone. After the storm passes, a cup of tea together does more for morale than anything in "
          "this series."),
    ("small", "<b>Going further.</b> Morale, roles and pooling with neighbours over months: Volume 16, section 9."),
]
