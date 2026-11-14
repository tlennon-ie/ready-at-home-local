from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect

A = colors.HexColor("#B3261E")
VOL = dict(num=5, file="RAH-05-First-Aid.pdf",
           cover_lines=["What to look for, and what to do, step by step",
                        "CPR, the recovery position, choking, bleeding, burns",
                        f"A pharmacy first-aid kit for about {money(30)}"])


def drsabcd(W):
    steps = [("D", "Danger", "Make sure it's safe for you to help. Don't rush in."),
             ("R", "Response", "Speak loudly and tap their shoulders: \"Can you hear me?\""),
             ("S", "Shout", f"Get someone to call {C('emergency.numbers')} and fetch the nearest defibrillator (AED)."),
             ("A", "Airway", "Gently tilt the head back and lift the chin."),
             ("B", "Breathing", "Look, listen and feel for up to 10 seconds."),
             ("C", "CPR", "No normal breathing? Start chest compressions."),
             ("D", "Defib", "Switch the AED on. It talks you through every step.")]
    H = 200
    d = Drawing(W, H)
    n = len(steps)
    bw = (W - (n - 1) * 6) / n
    for i, (L, t, body) in enumerate(steps):
        x = i * (bw + 6)
        col = colors.HexColor("#6B2D2A") if i < 3 else A
        G.box(d, x, 0, bw, H - 2, fill=colors.white, stroke=col, sw=1.2)
        d.add(Rect(x, H - 56, bw, 54, rx=6, ry=6, fillColor=col, strokeColor=None))
        d.add(Rect(x, H - 56, bw, 8, fillColor=col, strokeColor=None))
        G.txt(d, x + bw / 2, H - 34, L, 24, G.FB, colors.white, "middle")
        G.txt(d, x + bw / 2, H - 50, t, 7.4, G.FB, colors.white, "middle")
        G.mtxt(d, x + 5, H - 72, body, 7.6, bw - 10)
    return d


def fast(W):
    items = [("F", "FACE", "Has one side of the face drooped? Can they smile evenly?"),
             ("A", "ARMS", "Can they lift both arms and keep them up?"),
             ("S", "SPEECH", "Is their speech slurred or muddled?"),
             ("T", "TIME", f"Call {C('emergency.short')} straight away. Note the time it started.")]
    H = 100
    d = Drawing(W, H)
    bw = (W - 18) / 4
    for i, (L, t, body) in enumerate(items):
        x = i * (bw + 6)
        G.box(d, x, 0, bw, H, fill=colors.white, stroke=A, sw=1.2)
        G.txt(d, x + 12, H - 40, L, 30, G.FB, A)
        G.txt(d, x + 44, H - 22, t, 9.5, G.FB, G.INK)
        G.mtxt(d, x + 44, H - 37, body, 7.6, bw - 50)
    return d


def choking_flow(W):
    return G.decision_tree([
        ("Can they cough, speak or breathe?", "Encourage them to keep coughing. Stay with them.", "#3E7D4F"),
        ("Coughing isn't clearing it, and they can't speak or breathe?",
         "Lean them forward. Give up to 5 firm back blows between the shoulder blades.", "#D9A441"),
        ("Still stuck?", "Give up to 5 abdominal thrusts (below). Then alternate 5 back blows and 5 thrusts.",
         "#C0561C"),
        ("They stop responding?", f"Call {C('emergency.short')}. Lower them gently to the floor and begin CPR.", "#B3261E"),
    ], W, A, "Anyone who has had abdominal thrusts should be checked by a doctor afterwards.", "#4D5A63")


content = [
    ("callout", "How to use this book",
     "This is a reminder of what you'd learn on a first-aid course, not a replacement for one. A half-day course "
     f"({C('firstaid.course_orgs')}) is the single best "
     f"thing you can do. In any emergency, call <b>{C('emergency.numbers')}</b> early: the call-taker will talk you through each "
     "step, including CPR.", "info"),

    ("h1", "1. The first minute"),
    ("p", "When someone has collapsed or is badly hurt, work through these steps in order. They keep you calm and make "
          "sure nothing important is missed."),
    ("fig", G.letter_steps([(L, w, t, "#6B2D2A" if i < 3 else "#B3261E") for i, (L, w, t) in enumerate([
        ("D", "Danger", "Make sure it's safe for you to help. Don't rush in."),
        ("R", "Response", "Speak loudly and tap their shoulders: \"Can you hear me?\""),
        ("S", "Shout", f"Get someone to call {C('emergency.numbers')} and fetch the nearest defibrillator (AED)."),
        ("A", "Airway", "Gently tilt the head back and lift the chin."),
        ("B", "Breathing", "Look, listen and feel for up to 10 seconds."),
        ("C", "CPR", "No normal breathing? Start chest compressions."),
        ("D", "Defib", "Switch the AED on. It talks you through every step.")])], CW),
     "Figure 1. DRSABCD: the first-minute checklist."),

    ("h1", "2. Signs to look for"),
    ("p", "These are the signs that tell you which page to turn to. You don't need to work out what's wrong; just "
          "match what you see."),
    ("table", [["What you notice", "What it means for you", "Go to"],
               ["Doesn't respond to your voice or a tap, <b>and</b> isn't breathing, or only gives occasional "
                "gasps", "They need CPR now. Gasps are a reflex, not normal breathing.", "Section 3"],
               ["Doesn't respond, but <b>is breathing normally</b>", "Keep the airway open while you wait for help.",
                "Section 4"],
               ["Clutching throat, can't speak or cough, may turn blue around the lips", "Something is blocking the "
                "airway.", "Section 5"],
               ["Blood flowing or spurting fast from a wound", "Press on it straight away.", "Section 6"],
               ["Pale, cold, clammy skin, fast breathing, confused", "Their circulation needs support.", "Section 6"],
               ["Burn or scald", "Cool it with running water for 20 minutes.", "Section 7"],
               ["Face drooping, arm weak, speech slurred", f"Possible stroke: call {C('emergency.short')}.", "Section 8"],
               ["Chest pain or pressure spreading to arm, jaw or back", f"Possible heart attack: call {C('emergency.short')}.",
                "Section 8"],
               ["Swelling of lips or tongue, wheeze, after a food, sting or medicine", "Possible severe allergy: "
                f"use their auto-injector, call {C('emergency.short')}.", "Section 8"]],
     [0.42, 0.42, 0.16]),

    ("h1", "3. CPR for adults"),
    ("p", "Start CPR when someone <b>doesn't respond and isn't breathing normally</b>. Starting quickly gives the best "
          "possible chance, and you can't make things worse by trying. The call-taker will count with you."),
    ("side", "fa-cpr", [
        ("steps", [f"Call {C('emergency.numbers')} and put the phone on speaker. Ask someone to bring an AED.",
                   "Kneel beside them on the floor. Place the heel of one hand in the centre of the chest, the other "
                   "hand on top, fingers linked.",
                   "Keep your arms straight with your shoulders over your hands.",
                   "Press down firmly, 5-6 cm, then let the chest come fully back up.",
                   "Go at 100-120 a minute: the beat of 'Staying Alive'.",
                   "If you've been trained and are willing, give 2 rescue breaths after every 30 compressions. "
                   "If not, keep doing compressions only. Both help.",
                   "Keep going until the AED is ready, help takes over, or they start breathing normally."]),
    ], 0.40),
    ("side", "fa-aed", [
        ("h3", "Using a defibrillator (AED)"),
        ("p", "AEDs are designed for anyone to use. Open the lid or press the green button and it gives clear spoken "
              "instructions."),
        ("bullets", ["Stick the pads on bare skin exactly where the pictures show.",
                     "Make sure nobody is touching the person when it says 'analysing' or 'shock'.",
                     "Restart compressions as soon as it tells you to.",
                     C("v05.aed_where")]),
    ], 0.34),
    ("h2", "Children and babies"),
    ("table", [["", "Child (1 year to puberty)", "Baby (under 1 year)"],
               ["Begin with", "5 rescue breaths, then 30 compressions", "5 rescue breaths (your mouth over the baby's "
                "mouth and nose)"],
               ["Hands", "One hand (or two), centre of chest", "Both thumbs on the centre of the chest, hands "
                "around the chest"],
               ["Depth", "About one-third of the chest", "About one-third of the chest"],
               ["Rate", "100-120 a minute, 30 to 2 (15 to 2 if trained in child CPR)", "100-120 a minute, 30 to 2 "
                "(15 to 2 if trained)"],
               ["AED", "Child pads or setting if there is one; adult pads otherwise", "Yes: child pads or setting if "
                "there is one, one pad on the front, one on the back"]],
     [0.16, 0.42, 0.42]),
    ("small", "If you are on your own with a child, call on speaker and start straight away. With no phone, give one "
              "minute of CPR before going for help."),

    ("h1", "4. The recovery position"),
    ("p", "For someone who <b>doesn't respond but is breathing normally</b>. Lying on their side keeps the airway clear "
          "and lets fluid drain from the mouth."),
    ("imgrow", [("fa-airway", "Open the airway: one hand on the forehead, two fingers lifting the chin."),
                ("fa-roll", "Kneel beside them. Bring the far arm across, bend the far knee, and roll them towards you."),
                ("fa-recovery", "On their side: top knee bent to stop them rolling, head tilted back, hand under "
                 "cheek.")], "Figure 2. From back to side."),
    ("steps", ["Kneel beside them. Take off glasses and remove bulky items from pockets.",
               "Place the arm nearest you out at a right angle, elbow bent, palm facing up.",
               "Bring the far arm across their chest and hold the back of that hand against their cheek.",
               "With your other hand, pull up the far knee so the foot is flat on the floor.",
               "Keeping their hand pressed to their cheek, pull on the knee to roll them towards you onto their side.",
               "Bend the top leg so hip and knee are at right angles. Tilt the head back slightly to keep the airway "
               "open.",
               "Stay with them and keep checking their breathing until help arrives. If it stops being normal, roll "
               "them onto their back and start CPR."]),
    ("callout", "If you think they've hurt their neck or back", "Only move them if you need to, for example to keep the "
     "airway clear or if they're in danger. Support the head in line with the body as you roll them.", "info"),

    ("h1", "5. Choking"),
    ("fig", choking_flow(CW), "Figure 3. Choking in adults and children over 1 year."),
    ("imgrow", [("fa-backblows", "Back blows: lean them well forward, heel of hand between the shoulder blades."),
                ("fa-thrusts", "Abdominal thrusts: stand behind, fist just above the belly button, pull sharply in "
                 "and up.")], None),
    ("keep", [("h3", "Babies under 1 year"),
        ("steps", ["Lay the baby face down along your forearm, head lower than the body, supporting the jaw.",
                   "Give up to 5 back blows with the heel of your hand.",
                   "Turn them face up, head still lower than the body, and give up to 5 chest thrusts: two fingertips on "
                   "the centre of the chest, pressing down sharply by about a third of its depth.",
                   f"Never use abdominal thrusts on a baby. Keep repeating, and call {C('emergency.short')} if it doesn't clear.",
                   f"If they stop responding, call {C('emergency.short')} and begin baby CPR."]),
        ("imgrow", [("fa-baby", "Back blows: face down along your forearm, head low, jaw supported."),
                    ("fa-baby-thrusts", "Chest thrusts: face up, head low, two fingers on the centre of the chest.")],
         None),
    ]),

    ("h1", "6. Bleeding and shock"),
    ("side", "fa-pressure", [
        ("h3", "Heavy bleeding"),
        ("steps", [f"Call {C('emergency.short')}. Put on gloves if you have them.",
                   "Press firmly on the wound with a pad or clean cloth. Use both hands and lean your weight in.",
                   "For a deep wound, pack gauze or cloth into it and keep pressing.",
                   "Don't lift the pad to look. If blood soaks through, add more on top.",
                   "Bandage firmly over the pad. Keep them lying down and warm."]),
    ], 0.36),
    ("h3", "Making a field dressing"),
    ("p", "A trauma (Israeli-type) bandage combines the pad and the bandage. If you don't have one, improvise: a folded "
          "clean tea towel or sanitary pad as the pad, held with a crepe bandage, a strip of sheet or cling film wrapped "
          "firmly round. It should be tight enough to keep pressure on, not so tight that fingers or toes beyond it go "
          "blue or numb."),
    ("side", "fa-tourniquet", [
        ("h3", "Tourniquets"),
        ("p", "Only for very heavy bleeding from an arm or leg that firm pressure isn't controlling."),
        ("bullets", ["Place it 5-7 cm above the wound, never over a joint.",
                     "Twist the windlass until the bleeding stops. It is usually uncomfortable; that's expected.",
                     "Lock the windlass and note the time on the strap.",
                     "Leave it on. Paramedics or the hospital will take it off.",
                     "Buy a genuine CAT or SOF-T tourniquet; cheap copies can snap."]),
    ], 0.34),
    ("side", "fa-shock", [
        ("h3", "Shock"),
        ("p", "After blood loss, burns or a severe allergic reaction, the body may not get enough circulation. Look for "
              "pale, cold, clammy skin; fast, shallow breathing; a fast, weak pulse; thirst; confusion or sleepiness."),
        ("bullets", [f"Call {C('emergency.short')} and deal with the cause (e.g. press on the bleeding).",
                     "Lie them down and raise their legs if that doesn't hurt them.",
                     "Keep them warm with coats or a blanket. Loosen tight clothing.",
                     "Nothing to eat or drink. Talk to them calmly and keep checking their breathing."]),
    ], 0.34),

    ("h1", "7. Burns and scalds"),
    ("side", "fa-burn", [
        ("steps", ["<b>Cool</b> under cool running water for 20 minutes, starting as soon as possible. It still helps "
                   "up to 3 hours later.",
                   "<b>Remove</b> rings, watches and clothing near the burn, unless stuck to the skin.",
                   "<b>Cover</b> loosely with cling film laid on (not wrapped), or a clean plastic bag over a hand.",
                   "<b>Keep warm</b>: cool the burn, not the person. Watch small children for shivering.",
                   "<b>Avoid</b> ice, butter, toothpaste, creams and fluffy dressings. Don't burst blisters."]),
    ], 0.34),
    ("callout", "Get medical help for", "Burns bigger than the person's palm, deep or white/charred burns, burns to the "
     "face, hands, feet, groin or joints, chemical and electrical burns, and any burn on a baby, young child or older "
     "person.", "warn"),

    ("h1", "8. Medical emergencies"),
    ("h2", "Stroke: think FAST"),
    ("fig", G.letter_steps([("F", "FACE", "Has one side of the face drooped? Can they smile evenly?", "#B3261E"),
                            ("A", "ARMS", "Can they lift both arms and keep them up?", "#B3261E"),
                            ("S", "SPEECH", "Is their speech slurred or muddled?", "#B3261E"),
                            ("T", "TIME", f"Call {C('emergency.short')} straight away. Note the time it started.", "#6B2D2A")], CW, size=8.4),
     None),
    ("h2", "Heart attack"),
    ("p", "Look for chest pain, pressure or tightness, often spreading to the arm, jaw, neck or back, with "
          "breathlessness, sweating or feeling sick. Women, older people and people with diabetes sometimes have "
          "milder or unusual symptoms such as tiredness or indigestion-like pain."),
    ("bullets", [f"Call {C('emergency.short')} straight away. An ambulance is safer than driving them in.",
                 "Help them sit comfortably, often half-sitting with knees bent.",
                 "If they aren't allergic to it, give one 300 mg aspirin to chew slowly and swallow.",
                 "If they stop responding and aren't breathing normally, begin CPR and get an AED."]),
    ("h2", "Seizures"),
    ("fig", G.do_dont(["Note the time it starts", "Move hard or sharp objects away", "Cushion their head",
                       "When it stops, use the recovery position", "Stay until they're fully alert"],
                      ["Hold them down", "Put anything in their mouth", "Give food or drink until fully alert",
                       "Leave them alone"], CW),
     f"Call {C('emergency.short')} if it lasts more than 5 minutes, it's their first seizure, they're injured, another one follows, or "
     "they don't come round."),
    ("h2", "Severe allergic reaction (anaphylaxis)"),
    ("p", "Signs: swelling of the lips, tongue or throat; wheeze or difficulty breathing; a hoarse voice; feeling faint; "
          "often within minutes of a food, sting or medicine."),
    ("steps", ["Use their adrenaline auto-injector (EpiPen, Jext, Anapen) into the outer thigh, through clothing if "
               "needed. Hold it in place for the time shown on the device.",
               f"Call {C('emergency.short')} and say 'anaphylaxis'.",
               "Lie them down with legs raised. If breathing is hard, let them sit up. Don't let them stand or walk.",
               "If they're no better or getting worse after 5 minutes, use a second auto-injector in the other thigh.",
               "If they stop responding and aren't breathing normally, begin CPR."]),

    ("h1", "9. Everyday injuries"),
    ("side", "fa-nosebleed", [
        ("h3", "Nosebleed"),
        ("p", "Sit down and lean <b>forward</b> (not back). Pinch the soft part of the nose firmly for 10-15 minutes and "
              "breathe through the mouth. Get help if it lasts over 15 minutes, is heavy, follows a head injury, or the person "
              "takes blood thinners."),
    ], 0.26, 50),
    ("table", [["Injury", "What to do", "Get help if"],
               ["<b>Head bump</b>", "Rest, cold pack wrapped in a cloth, an adult nearby for 24 hours.",
                f"{C('emergency.short')}: knocked out, repeated vomiting, drowsy, confused, a fit, clear fluid from nose or ears, "
                "headache getting worse"],
               ["<b>Sprain</b>", "Rest, cold pack 15-20 min every 2-3 hours, support bandage, raise the limb.",
                "Can't bear weight, looks misshapen, numb, or no better after a few days"],
               ["<b>Broken bone</b>", "Support it as you found it. Pad around it; a rolled towel or magazine makes a "
                "splint.", f"Always. {C('emergency.short')} if the bone is through the skin, or for hip, thigh, neck or back"],
               ["<b>Something in the eye</b>", "Chemical: rinse with clean water for 15+ minutes. Object stuck in: "
                "don't remove it, cover both eyes.", "Any chemical, embedded object, or change in vision"],
               ["<b>Swallowed something harmful</b>", "Don't make them sick. Keep the packet. Call the "
                f"{C('poisons.name')} {C('poisons.number')} ({C('poisons.hours')}).", f"{C('emergency.short')} if drowsy, fitting, struggling to breathe, or not responding"],
               ["<b>Cuts and grazes</b>", "Rinse under running water, pat dry, cover with a clean dressing.",
                "Gaping, deep, dirty, a bite, or spreading redness, heat, pus or fever"]],
     [0.18, 0.44, 0.38]),

    ("h1", f"10. A pharmacy first-aid kit for about {money(30)}"),
    ("p", "Pre-made kits are often padded with tiny plasters. You'll get a better kit by buying these at a pharmacy or "
          "supermarket. Keep one in the house, a smaller one in the car and grab bags, and check dates every six "
          "months."),
    ("img", "fa-kit", None, 0.5, 60),
    ("table", [["Item", "Roughly", "Why"],
               ["Disposable nitrile gloves (10 pairs)", money(3), "Protects you and the wound"],
               ["Sterile dressings, medium and large (4)", money(5), "The pad for any bleeding wound"],
               ["Crepe bandages 7.5 cm (2) + triangular bandage", money(5), "Hold dressings, support sprains, make a sling"],
               ["Fabric plasters, assorted + blister plasters", money(4), "Everyday cuts"],
               ["Medical tape + safety pins", money(2), "Securing dressings"],
               ["Saline pods (10)", money(4), "Rinsing eyes and wounds when water is doubtful"],
               [f"Antiseptic cream (e.g. {C('brand.antiseptic')})", money(4), "Minor cuts and grazes"],
               ["Tweezers, small scissors, tick remover", money(3), "Splinters, ticks, cutting tape"],
               ["Foil blanket (2)", money(2), "Warmth for shock"],
               ["Cling film (from the kitchen)", "-", "Covering burns"]],
     [0.5, 0.12, 0.38]),
    ("callout", "Worth adding as budget allows", ["A trauma bandage (Israeli-type) and a genuine CAT tourniquet.",
                                                 "A digital thermometer and a CPR face shield.",
                                                 "Paracetamol and ibuprofen (see Volume 6), antihistamine tablets, "
                                                 "oral rehydration sachets.",
                                                 "Water purification tablets: chlorine-based (e.g. Aquatabs, Katadyn "
                                                 "Micropur Forte) are preferred over iodine, which isn't suited to "
                                                 "regular use, pregnancy or thyroid conditions."], "tip"),
    ("small", C("v05.antibiotic_creams")),
    ("h2", "Sterilising tweezers and instruments"),
    ("p", "Boil metal instruments for 10 minutes in a covered pot, or run them through a pressure cooker cycle (about "
          "15 minutes at pressure). Let them cool in the closed pot and use them straight away. This cleans tools; it "
          "doesn't make a pressure cooker suitable for canning low-acid foods (see Volume 11)."),
]
