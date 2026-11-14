from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle

A = colors.HexColor("#7B3A6B")
VOL = dict(num=6, file="RAH-06-Symptoms-and-Home-Care.pdf",
           cover_lines=[f"Red flags: when to call {C('emergency.short')} straight away",
                        "A-Z of common problems you can care for at home",
                        "Medicine cabinet, rehydration drink, fever guide"])


def ors_diagram(W):
    H = 150
    d = Drawing(W, H)
    items = [("jug", "1 litre", "clean water (boiled and cooled)"), ("sugar", "6 level tsp", "sugar"),
             ("salt", "½ level tsp", "salt")]
    x = 10
    # jug
    d.add(Rect(x + 10, 30, 70, 90, rx=6, ry=6, fillColor=colors.HexColor("#CFE3EE"), strokeColor=G.INK))
    d.add(Rect(x + 10, 30, 70, 60, rx=6, ry=6, fillColor=colors.HexColor("#8DB9D6"), strokeColor=None))
    G.txt(d, x + 45, 15, "1 litre water", 9, G.FB, G.INK, "middle")
    G.txt(d, x + 45, 4, "boiled & cooled", 7.5, G.F, G.GREY, "middle")
    G.txt(d, 115, 70, "+", 22, G.FB, A, "middle")
    for k in range(6):
        cx = 150 + (k % 3) * 26
        cy = 95 - (k // 3) * 30
        d.add(Circle(cx, cy, 10, fillColor=colors.white, strokeColor=G.INK))
        G.txt(d, cx, cy - 3, "S", 8, G.FB, G.GREY, "middle")
    G.txt(d, 176, 15, "6 level tsp", 9, G.FB, G.INK, "middle")
    G.txt(d, 176, 4, "sugar", 7.5, G.F, G.GREY, "middle")
    G.txt(d, 245, 70, "+", 22, G.FB, A, "middle")
    d.add(Circle(290, 80, 10, fillColor=colors.white, strokeColor=G.INK))
    d.add(Rect(280, 70, 10, 20, fillColor=colors.white, strokeColor=None))
    d.add(Line(290, 70, 290, 90, strokeColor=G.INK))
    G.txt(d, 290, 15, "½ level tsp", 9, G.FB, G.INK, "middle")
    G.txt(d, 290, 4, "salt", 7.5, G.F, G.GREY, "middle")
    G.txt(d, 345, 70, "=", 22, G.FB, A, "middle")
    G.mtxt(d, 370, 118, "Stir until dissolved. Sip little and often: a mouthful every 1-2 minutes if vomiting. "
                        "Make fresh daily. Too much salt is dangerous, so measure carefully. Shop-bought sachets "
                        f"(e.g. {C('brand.ors')}) are better if you have them.", 8.2, W - 375)
    return d


def fever_chart(W):
    rows = [("Normal", "#3E7D4F", "About 36-37.4°C. A little higher in the evening or after exercise."),
            ("Fever", "#D9A441", "38°C or above. Usually a sign of infection. Rest, fluids, light clothing. Paracetamol "
             "or ibuprofen for comfort, by the label."),
            ("Urgent", "#B3261E", "Any baby under 3 months with 38°C or higher: contact a doctor now. Babies 3-6 months "
             f"with 39°C or higher: see a {C('health.gp')} the same day. Anyone with fever plus a red-flag sign (Section 2): {C('emergency.short')}."),
            ("Too cold", "#5B8DB8", "Below 35°C is hypothermia (Vol 4).")]
    return G.traffic(rows, W)


def triage(W):
    return G.traffic([(f"CALL {C('emergency.slash')}", "#B3261E", "Urgent: the red-flag signs on the next page. Don't wait, "
                       "don't drive yourself."),
                      ("SEE A DOCTOR TODAY", "#E07B39", C("v06.doctor_today")),
                      ("ASK A PHARMACIST", "#D9A441", "Minor illness, medicine questions, the right dose for a child. "
                       "Free, no appointment."),
                      ("CARE AT HOME", "#3E7D4F", "Most colds, tummy bugs, minor cuts and sprains. Use the A-Z, and "
                       "move up a level if things get worse.")], W)


AZ = [
    ("Allergic reaction (mild)", "Antihistamine by the label. Avoid the trigger. Cool compress for itchy skin.",
     "Rash spreading, or keeps coming back", "Swelling of lips/tongue/throat, wheeze, collapse (Vol 5)"),
    ("Back pain", "Keep moving gently. Heat pack. Paracetamol/ibuprofen by the label.", "No better after 2 weeks, "
     "or pain down a leg", "Numb groin/bottom, can't control bladder or bowel, after a fall with weakness"),
    ("Bites & stings", "Remove sting by scraping sideways. Wash, cold pack, antihistamine.", "Spreading redness or "
     "hot swelling after 2 days; any animal or human bite that broke the skin", "Signs of anaphylaxis"),
    ("Blisters", "Leave intact. Cover with a blister plaster.", "Signs of infection", ""),
    ("Burns (minor)", "Cool under running water 20 min, then cover loosely (Vol 5).", f"Bigger than {C('currency.coin_ref')}, or on "
     "face/hands/feet/groin: go to ED", "Large, deep, electrical or chemical burns"),
    ("Cold", "Rest, fluids, honey and lemon (not for under 1s), paracetamol by the label.", "Over 3 weeks, or "
     "earache/sinus pain getting worse", "Struggling to breathe"),
    ("Constipation", "More water, fibre (fruit, veg, oats, prunes), move about.", "Over a week, severe pain, or "
     "blood in stools", "Severe tummy pain with vomiting and no wind passed"),
    ("Cough", "Fluids, honey (over 1s), steam, rest.", "Over 3 weeks, coughing blood, or weight loss", "Struggling "
     "to breathe, blue lips, chest pain"),
    ("Cuts & grazes", "Rinse under running water, pat dry, clean dressing.", "Gaping, dirty, or infected", "Bleeding "
     "you can't stop with pressure (Vol 5)"),
    ("Dehydration", "Sip water or rehydration drink (opposite).", "Not passing urine for 8+ hours", "Very drowsy, "
     "confused, sunken eyes, no urine for 12+ hours, or a floppy baby"),
    ("Diarrhoea & vomiting", "Small frequent sips; rehydration drink; eat plain food when ready. Wash hands, bleach "
     "toilet.", "Over 2 days (adults) or 1 day (children); blood in stools", "Signs of severe dehydration, vomiting "
     "blood or green fluid"),
    ("Earache", "Paracetamol/ibuprofen by the label, warm cloth. Usually settles in 3 days.", "Over 3 days, fluid "
     "from the ear, swelling behind ear", ""),
    ("Eye: red / gritty", "Wash with cooled boiled water; don't rub. No contact lenses.", "Painful, light-sensitive, "
     "or vision changes", "Chemical in eye or sudden loss of vision"),
    ("Fever", "See the fever guide opposite.", "Over 3 days, or a baby (see chart)", "Fever with red-flag signs"),
    ("Food poisoning", "As diarrhoea & vomiting.", "Over 2-3 days", "Severe dehydration, blood, high fever"),
    ("Hay fever", "Antihistamine, close windows, shower after being outside.", "Wheezing", ""),
    ("Headache", "Water, rest, paracetamol/ibuprofen by the label.", "Frequent, or with vision changes",
     "Sudden 'worst ever' headache, with stiff neck, rash, confusion, or after a head injury"),
    ("Heartburn", "Smaller meals, avoid late eating, antacid by the label.", "Weekly or more, trouble swallowing",
     "Chest pain spreading to arm/jaw (treat as heart attack)"),
    ("Insomnia / stress", "Routine, daylight, less caffeine; slow breathing (Vol 13).", "Lasting weeks or affecting "
     "daily life", f"Thoughts of suicide: {C('emergency.short')}, or {C('crisis.line')}"),
    ("Nosebleed", "Lean forward, pinch soft part 10-15 min (Vol 5).", "Frequent. Go to ED if over 15 min, heavy, or "
     "after a head injury", "Heavy, with fainting or trouble breathing"),
    ("Rash", "Note when it started; cool, loose clothing.", "Spreading, blistering, with fever", "Doesn't fade when "
     "a glass is pressed on it (possible meningitis/sepsis)"),
    ("Sore throat", "Fluids, gargle warm salt water (adults), paracetamol/ibuprofen by the label.",
     "Over a week, white patches with fever", "Drooling, can't swallow saliva, struggling to breathe"),
    ("Splinter", "Clean tweezers, pull out at the same angle it went in, wash.", "Deep, or signs of infection", ""),
    ("Sprain", "Rest, ice wrapped 15-20 min, support, raise (Vol 5).", "Can't bear weight after a day", "Deformed limb"),
    ("Sunburn", "Cool shower, after-sun or aloe, fluids, stay out of the sun.", "Blistering over a large area",
     "Confused, fainting (heatstroke)"),
    ("Tick bite", "Remove with fine tweezers or a tick remover close to the skin, pull straight up. Wash.",
     "A spreading red 'bullseye' rash or flu-like illness within weeks (possible Lyme disease)", ""),
    ("Toothache", "Paracetamol/ibuprofen by the label, cold pack, avoid very hot/cold food.", "See a dentist",
     "Swelling of face/neck with fever or trouble swallowing"),
    ("Urinary symptoms", "Drink plenty of water.", C("v06.uti_help"),
     "With high fever, back pain, shivering or confusion"),
]


content = [
    ("callout", "How to use this handbook",
     f"Start with the <b>red flags</b>. If any apply, call {C('emergency.numbers')} now. Otherwise, use the A-Z to care for minor "
     "problems at home and see when to get help. This is general information, not a diagnosis. If you're worried, "
     "trust your instinct and ask for help. Always read medicine labels and ask a pharmacist about doses for "
     "children.", "info"),
    ("h1", "1. Which level of help?"),
    ("fig", triage(CW), "Figure 1. Matching the problem to the right help."),
    ("h1", f"2. Red flags: call {C('emergency.numbers')}"),
    ("table", [["Area", f"Call {C('emergency.slash')} if you notice..."],
               ["<b>Breathing</b>", "Struggling to breathe, can't finish a sentence, blue or grey lips, choking"],
               ["<b>Chest</b>", "Chest pain or pressure, especially spreading to arm, jaw, neck or back, or with "
                "sweating"],
               ["<b>Stroke</b>", "Face drooping, arm weakness, slurred speech (FAST, Vol 5), sudden confusion or "
                "loss of vision"],
               ["<b>Consciousness</b>", "Unresponsive, very hard to wake, fitting, sudden confusion"],
               ["<b>Bleeding</b>", "Bleeding that won't stop with firm pressure; vomiting or coughing blood"],
               ["<b>Sepsis</b>", "Infection plus any of: slurred speech or confusion; extreme shivering or muscle pain; "
                "no urine all day; severe breathlessness; says they feel extremely unwell, worse than ever before; mottled or discoloured skin"],
               ["<b>Meningitis</b>", "Fever with stiff neck, dislike of bright lights, severe headache, drowsiness, "
                "or a rash that doesn't fade under a glass"],
               ["<b>Allergy</b>", "Swelling of lips, tongue or throat, wheeze, collapse after a trigger"],
               ["<b>Injury</b>", "Serious head injury, suspected broken hip/thigh/neck/back, large or deep burns"],
               ["<b>Mental health</b>", "Someone at immediate risk of harming themselves or others"]],
     [0.2, 0.8], {"head_bg": colors.HexColor("#B3261E")}),
    ("h2", "Extra red flags in babies and children"),
    ("checklist", ["Baby under 3 months with a temperature of 38°C or higher", "Floppy, unresponsive or very hard to wake",
                   "Weak, high-pitched or continuous cry", "Ribs pulling in, grunting, or very fast breathing",
                   "Not feeding, or far fewer wet nappies", "A rash that doesn't fade under a glass",
                   "Pale, blotchy, blue or grey skin", "Fit (seizure) for the first time",
                   "Bulging soft spot on a baby's head", "Green vomit, or vomiting with severe tummy pain"], 2),
    ("h2", "The glass test"),
    ("side", "sy-glass", [
        ("steps", ["Press the side of a clear drinking glass firmly against the spots or rash.",
                   "Look through the glass. Most rashes fade or turn pale under the pressure.",
                   f"If the spots <b>stay visible</b> through the glass, call {C('emergency.short')} or go to the emergency department "
                   "straight away. It can be a sign of meningitis or sepsis, which need urgent treatment.",
                   "On darker skin, check paler areas: palms, soles, inside the eyelids and the roof of the mouth."]),
        ("small", "Someone who seems very unwell needs help even if there's no rash, or the rash fades. Trust your "
                  "instinct."),
    ], 0.34),
    ("h1", "3. A-Z of common problems"),
    ("table", [["Problem", "Care at home", f"See {C('health.gp')} / pharmacist if...", f"Call {C('emergency.short')} if..."]] +
     [[f"<b>{a}</b>", b, c, e or "-"] for a, b, c, e in AZ],
     [0.17, 0.33, 0.25, 0.25], {"pad": 2.5}),
    ("pb",),
    ("h1", "4. Fever & dehydration"),
    ("fig", fever_chart(CW), "Figure 2. Fever guide. Measure under the arm or in the ear with a digital thermometer."),
    ("bullets", ["Treat the child, not the number: a child who is playing and drinking is usually okay.",
                 "Dress in light clothes; don't wrap up or sponge with cold water.",
                 "Offer plenty of fluids. Paracetamol or ibuprofen can be given for distress, by the label, based on "
                 "age and weight. Don't give both at once unless a doctor or pharmacist says so.",
                 "Never give aspirin to anyone under 16."]),
    ("h2", "Homemade rehydration drink"),
    ("fig", G.ors(CW, A, "Stir until dissolved. Sip little and often: a mouthful every 1-2 minutes if vomiting. "
                         "Make fresh daily. Too much salt is dangerous, so measure carefully. Shop-bought sachets "
                         f"(e.g. {C('brand.ors')}) are better if you have them."),
     "Figure 3. World Health Organization home recipe for rehydration."),
    ("h1", "5. Simple home remedies"),
    ("p", "For everyday aches, colds and stress, these simple measures genuinely help and cost very little. They "
          "work alongside medicines, not instead of getting help when you need it."),
    ("img", "sy-remedies", None, 0.45, 55),
    ("table", [["For", "Try", "Notes"],
               ["Cough", "A teaspoon of honey in warm water with lemon", "Not for babies under 1 year (risk of "
                "botulism)"],
               ["Sore throat", "Gargle with warm salt water (half a teaspoon of salt in a glass); warm drinks, ice "
                "lollies for children", f"See a {C('health.gp')} if it lasts over a week or swallowing is very hard"],
               ["Blocked nose", "Saline nose spray or drops; raise the head of the bed; steam from a hot shower",
                "Avoid bowls of boiling water with children: scalds are common"],
               ["Feeling sick", "Small sips often; ginger biscuits or ginger tea; fresh air", "Watch for "
                "dehydration (Section 4)"],
               ["Indigestion, wind", "Peppermint tea; smaller meals; don't lie down straight after eating", ""],
               ["Constipation", "More water, fruit, prunes, oats; a daily walk", ""],
               ["Itchy skin, bites", "Cool compress; a lukewarm bath with a cup of porridge oats in a sock", ""],
               ["Aches, stiff muscles", "Warm (not hot) water bottle or warm bath; gentle stretching (Volume 13)",
                "Ice wrapped in a cloth for fresh sprains instead"],
               ["Poor sleep, worry", "Regular bedtime, daylight in the morning, less caffeine after midday, box "
                "breathing (Volume 13)", "Talk to someone if it's weighing on you"]],
     [0.17, 0.5, 0.33]),

    ("h1", "6. Medicine cabinet"),
    ("p", "Keep enough for a two-week emergency (longer if you're following Volume 16). Store cool, dry, locked or out of reach of children, in original "
          "packaging. Always read the label. Ask your pharmacist what suits your family."),
    ("table", [["Item", "Used for", "Notes"],
               ["Paracetamol (adult + children's liquid)", "Pain, fever", "Check other products don't also contain "
                "paracetamol"],
               ["Ibuprofen (adult + children's liquid)", "Pain, fever, inflammation", "With food. Not for everyone "
                "(asthma, stomach, kidney problems): ask a pharmacist"],
               ["Antihistamine tablets/liquid", "Hay fever, itchy bites, mild allergy", "Some cause drowsiness"],
               ["Oral rehydration sachets", "Diarrhoea and vomiting", "Better than homemade"],
               ["Antacid", "Heartburn, indigestion", ""],
               ["Loperamide (adults)", "Diarrhoea when you must travel", "Not for children, or if there's blood or fever"],
               ["Antiseptic cream / wipes", "Cleaning minor wounds", ""],
               ["Hydrocortisone 1% cream", "Insect bites, mild skin irritation", "Ask a pharmacist; not for the face"],
               ["After-sun / aloe vera", "Sunburn, minor burns after cooling", ""],
               ["Your prescription medicines", "Long-term conditions", "See below"],
               ["Inhalers, EpiPens, insulin etc.", "As prescribed", "Note expiry dates and storage needs (insulin "
                "needs cool)"]],
     [0.3, 0.3, 0.4]),
    ("callout", "Prescription medicines: plan ahead, don't stretch them", [f"Ask your {C('health.gp')} and pharmacist about keeping "
     "a small buffer (often a couple of weeks) and ordering repeats early before winter or a trip.",
     "Don't cut doses or skip tablets to make a supply last longer. That can make a condition flare up and is riskier "
     "than running short.",
     C("v06.emergency_supply"),
     "Keep a written list of everyone's medicines, doses and allergies in the grab bag (Volume 10)."], "info"),
    ("small", "<b>Going further.</b> Medicines, hygiene stock, teeth, eyes and long-term conditions over months: "
              "Volume 16, section 6."),
    ("h2", "Medicine log"),
    ("form", ["Name", "Medicine", "Dose & time", "Spare until", "Notes"], 7, [0.17, 0.23, 0.22, 0.15, 0.23], 20),
    ("callout", "Old medicines", "Don't throw medicines in the bin or flush them. Return out-of-date medicines to "
     "your pharmacy for safe disposal.", "tip"),
]
