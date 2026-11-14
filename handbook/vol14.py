from series import CW, C, CROWS, CBLOCK, CEXTRA, money
import diag2 as G
from reportlab.lib import colors

A = colors.HexColor("#365C72")
VOL = dict(num=14, file="RAH-14-Offline-Knowledge-and-Media.pdf",
           cover_lines=["Wikipedia, medical libraries and maps that work with no internet",
                        "Project NOMAD, Kiwix, offline maps and local AI",
                        "What to download now, and how to keep it powered"])

content = [
    ("callout", "Do it while the internet works", "Everything in this volume has to be downloaded in advance. Set an "
     "evening aside, start the big downloads overnight, and refresh them every six months or so.", "info"),

    ("h1", "1. What to back up"),
    ("table", [["Category", "Examples", "Rough size"],
               ["Your own documents", "Scans of passports, certificates, insurance, prescriptions, the household plan "
                "(Volume 0)", "Under 1 GB"],
               ["Photos and videos", "Family photos, especially ones that only exist on one phone", "10-500 GB"],
               ["This series", "All 17 Ready at Home PDFs (readyathome.info)", "About 100 MB"],
               ["Reference libraries", "Wikipedia, medical encyclopedias, how-to guides (Section 2)", "2-100 GB"],
               ["Maps", C("v14.maps_backup"), "0.2-2 GB"],
               ["Learning", "Khan Academy lessons, PhET science simulations, Wikibooks", "1-200 GB"],
               ["Books and audio", "Project Gutenberg ebooks, LibriVox audiobooks (both free and out of copyright)",
                "1-60 GB"],
               ["Music and films", "Your own collection, plus free music from Musopen or Free Music Archive",
                "Varies"],
               ["Faith texts", "Public-domain Bible translations (KJV, World English Bible); the Quran text from "
                "Tanzil; your own prayer books", "Under 100 MB"]],
     [0.2, 0.62, 0.18]),
    ("p", "Keep two copies: one on a laptop or small server at home, and one on a USB drive or SSD stored somewhere "
          "else (a relative's house, or a fire-resistant bag). Encrypt the drive that holds personal documents."),

    ("h1", "2. Offline libraries with Kiwix"),
    ("p", "Kiwix is a free reader for 'ZIM' files: whole websites packed into a single file. It runs on Android, "
          "iPhone, Windows, Mac and Linux, and can serve the library to every device on your home Wi-Fi."),
    ("steps", ["Install Kiwix (kiwix.org) on a phone, tablet or laptop.",
               "Open the built-in library or browse library.kiwix.org and download the files you want.",
               "Big files are best downloaded on a laptop and copied to an SD card or USB drive.",
               "Test: switch to airplane mode and look something up."]),
    ("table", [["Library (ZIM name)", "What it is", "Size*"],
               ["<b>Wikipedia</b> (wikipedia_en_all)", "All of English Wikipedia. 'nopic' versions skip images.",
                "14-120 GB"],
               ["<b>MDWiki</b> (mdwiki_en_all)", "Medical encyclopedia written for the public (formerly WikiMed)",
                "2-10 GB"],
               ["<b>MedlinePlus</b>", "US National Library of Medicine health topics and medicines", "about 1.9 GB"],
               ["<b>NHS Medicines A to Z</b> (UK)", "Plain-English guide to common medicines", "about 15 MB"],
               ["<b>Medical Library</b> (zimgit-medicine)", "Field and first-aid manuals collection", "about 70 MB"],
               ["<b>Military Medicine</b> (irp.fas.org)", "US military field medical manuals", "about 60 MB"],
               ["<b>iFixit</b>", "Repair guides for phones, appliances, cars, tools", "about 3.4 GB"],
               ["<b>Home Improvement Q&A</b>", "diy.stackexchange: plumbing, electrics, building", "about 2 GB"],
               ["<b>Wikivoyage</b>", "Travel guide (Europe-only version is smaller)", "0.1-1 GB"],
               ["<b>Gardening, Cooking Q&A</b>", "Growing and cooking food", "0.2-0.9 GB"],
               ["<b>Wikibooks, PhET</b>", "Textbooks and interactive science for children", "0.1-4.5 GB"],
               ["<b>Learning Self-Reliance</b>", "Video library on self-sufficiency", "about 3.8 GB"]],
     [0.34, 0.48, 0.18]),
    ("small", "*Sizes from the Kiwix library, November 2026; they change with each update. The Merck/MSD Manual is "
              "not available as a free ZIM; MSD offers a free app, so check whether it stores content offline before "
              "relying on it. WHO and the Red Cross (IFRC) publish free first-aid and health guidance as PDFs you can "
              "save."),

    ("h1", "3. Offline maps"),
    ("side", "ok-phone", [
        ("p", "Your phone's GPS works without mobile signal or Wi-Fi; what you lose is the map. Download maps in "
              "advance and navigation keeps working."),
        ("table", [["App", "Good for"],
                   ["<b>Organic Maps</b> (Android, iPhone)", "Free, no ads, based on OpenStreetMap. Download by "
                    "country or region; walking, cycling and driving directions offline."],
                   ["<b>OsmAnd</b> (Android, iPhone)", "More detail: contour lines, hiking trails, more settings."],
                   ["<b>Google Maps</b>", "'Offline maps' saves an area you draw; expires after a year unless "
                    "updated."],
                   ["<b>Paper maps</b>", f"{C('maps.paper_short')}. Never runs out of battery."]],
         [0.38, 0.62]),
    ], 0.3),
    ("bullets", [C("v14.maps_download"),
                 "Mark key places as favourites: family, meeting points, hospitals, pharmacies, water points.",
                 "Update the maps every few months."]),

    ("h1", "4. A home knowledge server: Project NOMAD"),
    ("side", "ok-server", [
        ("p", "Project NOMAD (by Crosstalk Solutions, free and open source) turns an old laptop or a mini PC into an "
              "offline 'internet in a box' that every phone and laptop in the house can use over Wi-Fi."),
        ("bullets", ["Kiwix libraries: Wikipedia, medical references, ebooks",
                     "Offline maps for the regions you choose",
                     "Kolibri with Khan Academy courses for children",
                     "A local AI assistant (Ollama) that can answer questions about your saved documents",
                     "Notes and other tools"]),
    ], 0.34),
    ("table", [["", "Minimum", "Comfortable"],
               ["Computer", "Any 64-bit PC, 4 GB RAM (Debian or Ubuntu Linux)", "Mini PC or laptop, 16-32 GB RAM; "
                "a graphics card helps the AI"],
               ["Storage", "10 GB for the system plus your libraries", "A 1-2 TB SSD"],
               ["Power", "Mini PCs draw 10-30 W: a 1 kWh power station runs one for a day or more (Volume 2)", ""]],
     [0.16, 0.42, 0.42]),
    ("callout", "Keep it private", "NOMAD has no passwords. Use it on your home network only and never expose it to "
     "the internet.", "warn"),

    ("h1", "5. AI that runs without internet"),
    ("p", "Small language models can now run on a laptop or recent phone with no connection. They're handy for "
          "explaining things, summarising your saved documents or helping children with homework."),
    ("table", [["Device", "App", "Suggested models"],
               ["Laptop / PC", "Ollama or LM Studio (free)", "Llama 3.x 8B, Gemma 3 4B-12B, Qwen 3 4B-8B, Mistral "
                "7B. 8 GB RAM minimum, 16 GB better."],
               ["Android / iPhone", "PocketPal AI (free, open source); Google AI Edge Gallery on Android",
                "1-4B models: Gemma 3 1B-4B, Llama 3.2 1B-3B, Qwen 3 1.7B-4B. Needs 6-8 GB of phone RAM."]],
     [0.18, 0.37, 0.45]),
    ("callout", "Know the limits", ["Offline AI can sound confident and still be wrong. Never use it to decide on "
                                    "medicines, doses or whether someone needs emergency care: use Volumes 5 and 6 "
                                    f"and call {C('emergency.short')}.",
                                    "Download models while you have internet; they're 1-8 GB each."], "warn"),

    ("h1", "6. Films, music and books"),
    ("p", "A media server keeps the household entertained in a long outage and runs happily on the same mini PC."),
    ("table", [["Tool", "What it does", "Notes"],
               ["<b>Jellyfin</b>", "Free, open-source media server: your films, TV, music and photos on any screen in "
                "the house", "Works fully offline once set up"],
               ["<b>YAMS</b>", "An installer that sets up Jellyfin plus tools to organise and fetch media", "Use only "
                "for media you own or that's free to share"],
               ["<b>Kiwix</b>", "TED talks and Project Gutenberg as ZIMs", "Educational video and ebooks"],
               ["<b>Free collections</b>", "Musopen (classical, public domain), Free Music Archive (Creative Commons), "
                "LibriVox audiobooks", "Download to a USB drive for the car too"]],
     [0.18, 0.5, 0.32]),
    ("p", "Rip the DVDs and CDs you already own, and keep children's favourite films and audiobooks on a tablet that "
          "stays charged in the no-power box (Volume 13)."),

    ("h1", "7. Keeping it all powered"),
    ("img", "st-power", None, 0.5, 55),
    ("bullets", ["Phones and tablets: power banks and a small solar panel (Volume 2).",
                 "Server or laptop: a power station; set the laptop to stop charging at 80% for battery life.",
                 "A Wi-Fi router runs on 10-15 W, so the whole house can share the library from one battery.",
                 "Store a spare copy of everything on a USB drive in a Faraday bag or metal tin. That protects the "
                 "electronics from surges; a waterproof bag protects them from damp."]),
]
