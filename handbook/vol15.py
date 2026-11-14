from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors

A = colors.HexColor("#5E4B7A")
VOL = dict(num=15, file="RAH-15-Other-Emergencies.pdf",
           cover_lines=[C("v15.cover_nuclear"),
                        "Chemical smoke and fumes nearby, heatwaves, cut off by snow or flood",
                        "Caring for someone with an infectious illness at home"])

content = [
    ("p", C("v15.intro")),
] + CBLOCK("v15.nuclear") + [

    ("h1", "2. Smoke or chemical fumes nearby"),
    ("p", "A large fire at a factory, farm or warehouse, or a chemical leak from a lorry or train, can send smoke or "
          f"fumes over nearby homes. The fire service or {C('police.name')} will tell you what to do; usually it's to stay inside "
          "until it passes."),
    ("steps", ["Go indoors and stay there unless you're told to leave.",
               "Close windows and doors. Turn off extractor fans, ventilation systems and wood stoves.",
               "Bring pets in. Don't go out to collect children from school: schools have their own plans.",
               "Listen to local radio for updates.",
               "If you're caught outside in smoke, move upwind and away from it.",
               f"If you feel unwell (sore eyes, coughing, breathlessness), call your {C('health.gp')} or {C('emergency.short')} if it's severe."]),

    ("h1", "3. Heatwaves"),
    ("p", C("v15.heat_intro")),
    ("table", [["Do", "Watch for"],
               ["Close curtains on sunny sides by day; open windows at night when it's cooler outside",
                "Heat exhaustion: headache, dizziness, nausea, heavy sweating, cramps, fast pulse. Move somewhere "
                "cool, give water, loosen clothes"],
               ["Drink water regularly, even if not thirsty; avoid alcohol in the heat", "Heatstroke: hot dry skin, "
                f"confusion, fainting, a temperature over 40°C. Call {C('emergency.short')} and cool them while you wait"],
               ["Avoid the sun between 11 am and 3 pm; use sunscreen, a hat and shade", ""],
               ["Check on older neighbours; never leave children or pets in a parked car", ""]],
     [0.5, 0.5]),

    ("h1", "4. Cut off by snow or flooding"),
    ("p", "Rural roads can be impassable for several days. With the stores in this series, being cut off is mostly "
          "a matter of patience."),
    ("checklist", [C("v15.fuel_check"),
                   "Food for at least a week (Volume 11)", "Water stored, especially if you're on a well (Volume 3)",
                   "Medicines: repeat prescriptions collected before the weather turns (Volume 6)",
                   "Phones and power banks charged; a radio", "Grit or salt and a shovel",
                   "A plan to check on neighbours by phone", "Pet food and animal feed, if you keep livestock"], 2),
    ("p", C("v15.cut_off_help")),

    ("h1", "5. Infectious illness at home"),
    ("p", "Flu, COVID-19, a stomach bug or another infection can spread through a household. These steps help "
          "protect everyone else while you care for the person who's ill."),
    ("table", [["Area", "What helps"],
               ["Room", "Keep the sick person in one room if you can, door closed, window open a little. One carer "
                "where possible."],
               ["Hands", "Wash with soap for 20 seconds after every contact; hand sanitiser by the door."],
               ["Surfaces", "Clean handles, taps, toilets and phones daily with diluted bleach or a disinfectant."],
               ["Laundry and dishes", "Wash at 60°C; dishwasher or hot soapy water."],
               ["Fluids", "Small, frequent drinks; oral rehydration for vomiting and diarrhoea (Volume 6)."],
               ["Masks", "A well-fitting mask for the sick person and carer when in the same room."]],
     [0.2, 0.8]),
    ("callout", "When to get help", f"Use the red flags in Volume 6. Call {C('emergency.short')} for difficulty breathing, chest pain, "
     "confusion, a rash that doesn't fade under a glass, or a person who is very hard to wake. Otherwise contact "
     f"your {C('health.gp')} or {C('health.ooh_service')}.", "info"),

    ("h1", "6. Where official information comes from"),
    ("table", CROWS("official_sources"), [0.35, 0.65]),
]
