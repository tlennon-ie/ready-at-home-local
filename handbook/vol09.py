from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing, Rect, Line, Circle

A = colors.HexColor("#3D5A80")
VOL = dict(num=9, file="RAH-09-Communications.pdf",
           cover_lines=["A family plan that works when phones don't",
                        "Radios to listen to, walkie-talkies and Meshtastic",
                        "Signalling for help: whistles, torches, window cards"])


def comms_ladder(W):
    rows = [("1. Mobile call", "#3E7D4F", "Works most of the time. First thing to fail in a big outage as masts lose "
             "battery and networks overload."),
            ("2. Text / SMS", "#6B9A5B", "Gets through when calls won't. Keep them short. Send, then switch the phone off "
             "to save battery."),
            ("3. Messaging apps", "#8DA94F", "Need data. WhatsApp, Signal etc. work on any Wi-Fi you can reach."),
            ("4. Walkie-talkies (PMR446)", "#D9A441", "Licence-free, no network needed. Good for the house, farm, "
             "street, or a few km in open country."),
            ("5. Meshtastic", "#C0561C", "Off-grid text messages over several km, relayed by other nodes. Needs a phone "
             "paired by Bluetooth."),
            ("6. Radio (listen only)", "#3D5A80", C("v09.ladder_radio")),
            ("7. Notes & meeting points", "#4D5A63", "When nothing else works: a note on the door, and agreed places "
             "and times to meet.")]
    return G.traffic(rows, W)


def _whistle(w):
    d = Drawing(w, 74)
    for row, (n, col, lab) in enumerate([(6, A, "I need help"), (3, G.GREEN, "Message received")]):
        y = 56 - row * 38
        x = w / 2 - (n * 22 - 6) / 2
        for i in range(n):
            d.add(Rect(x + i * 22, y, 16, 12, rx=3, ry=3, fillColor=col, strokeColor=None))
        G.txt(d, w / 2, y - 12, lab, 7.8, G.FB, G.INK, "middle")
    return d


def _sos(w):
    d = Drawing(w, 58)
    seq = [0, 0, 0, 1, 1, 1, 0, 0, 0]
    widths = [7 if s == 0 else 18 for s in seq]
    total = sum(widths) + 3 * 8 + 2 * 7
    x = w / 2 - total / 2
    starts = []
    for i, ww in enumerate(widths):
        starts.append(x)
        d.add(Rect(x, 40, ww, 11, rx=3, ry=3, fillColor=colors.HexColor("#E2B33B"), strokeColor=G.INK))
        x += ww + 3 + (7 if i in (2, 5) else 0)
    for g, L in enumerate("SOS"):
        a, b = starts[g * 3], starts[g * 3 + 2] + widths[g * 3 + 2]
        G.txt(d, (a + b) / 2, 22, L, 11, G.FB, G.INK, "middle")
    G.txt(d, w / 2, 4, "short · long · short", 7.8, G.F, G.GREY, "middle")
    return d


def _cards(w):
    d = Drawing(w, 54)
    for k, (t, col, fs) in enumerate([("OK", G.GREEN, 16), ("HELP", G.RED, 13)]):
        x = w / 2 - 66 + k * 70
        d.add(Rect(x, 2, 62, 50, fillColor=col, strokeColor=None))
        G.txt(d, x + 31, 27 - fs * 0.36, t, fs, G.FB, colors.white, "middle")
    return d


def signals(W):
    return G.panels([
        ("WHISTLE", _whistle, "Six long blasts, wait a minute, repeat. Three blasts in reply mean 'we hear you'."),
        ("TORCH: SOS", _sos, "3 short, 3 long, 3 short, then a pause. Works with a torch, phone light or car horn."),
        ("WINDOW CARDS", _cards, "Agree with neighbours: a green card in the front window means 'we're fine', red "
         "means 'please call in'.")], W, A)


pmr = [["Ch", "Frequency (MHz)", "Ch", "Frequency (MHz)"]]
for i in range(8):
    f1 = 446.00625 + i * 0.0125
    f2 = 446.00625 + (i + 8) * 0.0125
    pmr.append([str(i + 1), f"{f1:.5f}", str(i + 9), f"{f2:.5f}"])

content = [
    ("h1", "1. The family communication plan"),
    ("p", "In a real emergency, the problem usually isn't the radio: it's that nobody knows who to call, when, or "
          "where to go. Agree this now and put a copy in every grab bag and wallet."),
    ("h2", "Our plan"),
    ("kv", ["Out-of-area contact (everyone checks in with them)", "Their phone numbers", "Check-in times (e.g. 8am & 8pm)",
            "Meeting point near home", "Meeting point in town", "Meeting point out of area",
            "Who collects the children from school", "Who checks on (neighbour / relative)",
            "Walkie-talkie channel & code", "Meshtastic channel name", "Where we leave notes (e.g. inside porch)"]),
    ("h2", "Wallet card"),
    ("p", "Write the key numbers on a card for each person: phones may be dead or lost and few people know numbers by "
          "heart. Children should know your mobile number and their address."),
    ("form", ["Name", "Mobile", "Name", "Mobile"], 4, [0.25, 0.25, 0.25, 0.25], 20),
    ("h1", "2. Ways to communicate, best to last"),
    ("fig", comms_ladder(CW), "Figure 1. Work down the list as each option fails."),
    ("h2", "Making phones last"),
    ("bullets", ["Low-power mode on, brightness down, Bluetooth and location off unless needed.",
                 "Switch the phone off between check-ins if battery is low.",
                 "Charge from a power bank, the car (engine running, outdoors), or a power station (Vol 2).",
                 "Save offline maps and your contacts as a screenshot."]),
    ("h1", "3. Listening for information"),
    ("table", CROWS("info_sources"), [0.32, 0.4, 0.28]),
    ("h1", "4. Walkie-talkies (PMR446)"),
    ("p", "PMR446 radios are licence-free across Europe and need no network. Range is a few hundred metres in town and "
          "several km across open country or from high ground. All PMR446 radios can talk to each other on the same "
          "channel and code."),
    ("table", pmr, [0.1, 0.4, 0.1, 0.4]),
    ("h2", "Channel plan"),
    ("kv", ["Main channel + privacy code", "Backup channel", "Listening schedule (e.g. first 5 minutes of each hour)",
            "Call signs / names", "Emergency word (means 'come now')"]),
    ("imgrow", [("cm-pmr", "Licence-free PMR446 walkie-talkies: fixed aerial, 0.5 W."),
                ("cm-radio", "A wind-up FM/DAB radio with a torch and USB charging.")], None),
] + CBLOCK("v09.radio_rules") + [
    ("h3", "Two Baofengs that won't talk to each other?"),
    ("p", "Usually a settings mismatch, not range. Check both are on exactly the same frequency, with the same "
          "bandwidth (narrow/wide), the same CTCSS/DCS tone (or none), no repeater offset, and that the 'busy channel "
          "lockout' and power save are off. Short 'rubber duck' aerials and being indoors also cut range sharply."),
    ("h2", "Radios to listen to"),
    ("table", [["Radio", "Why", "Look for"],
               ["Wind-up FM/DAB radio", "Works with no batteries or mains. Many charge a phone.", "Hand crank + solar "
                "+ USB, built-in torch, FM and DAB+"],
               ["Battery FM/DAB radio", "Better sound, long battery life", "Runs on AA batteries you already stock"],
               ["Car radio", "Always there", "Run the engine every so often to keep the battery up"]],
     [0.25, 0.4, 0.35]),
    ("small", C("v09.alerts_note")),
    ("h1", "5. Meshtastic (off-grid text messaging)"),
    ("steps", ["Buy a LoRa node for each household or person (e.g. Heltec V3, LilyGo T-Echo, RAK WisBlock).",
               "Install the Meshtastic app on your phone and pair the node by Bluetooth.",
               C("v09.mesh_region"),
               "Create a private channel and share it with family by QR code. Keep the public channel too, to "
               "reach neighbours.",
               "Give each node a short name. Put one node high up (attic window, roof) as a relay.",
               "Test it monthly. Keep nodes charged from a power bank or small solar panel."]),
    ("h1", "6. Signalling for help"),
    ("fig", signals(CW), "Figure 2. Signals anyone can use."),
    ("h2", "Checking on neighbours"),
    ("p", "List the people near you who might need help in a power cut or snow: older people living alone, people with "
          "medical needs, new parents. Agree how you'll check on them."),
    ("form", ["Name", "Address", "Phone", "Needs", "Who checks"], 5, [0.2, 0.25, 0.17, 0.2, 0.18], 20),
]
