# key: (brief sections, where used, meaning / guidance, max chars)
# brief sections refer to docs/countries/RESEARCH-BRIEF.md; "E" = editorial (not in the brief: local colour, brands,
# housing wording); the converter writes these from general knowledge of the country and marks guesses in a note.
D = {
 # ---------------------------------------------------------------- emergency
 "emergency.numbers": ("2", "Every running footer, back page, cards, workbook, Vol 2/5/6 text, web",
    "Emergency numbers as said in a sentence: 'Call <b>112 or 999</b>'. Put 112 first; add the national number only if "
    "it is as universal as 112.", 14),
 "emergency.slash": ("2", "Page header strip of every volume ('Emergency: 112 / 999'), Vol 1, Vol 6",
    "Same numbers, compact form for headers.", 12),
 "emergency.short": ("2", "~40 places: 'call 112 if...' in Vol 2, 4, 5, 6, 8, 15, cards, workbook",
    "The single number to dial in running text. Usually 112.", 5),
 "emergency.icon": ("2", "Phone pictogram in diagrams (diag2.ic_phone)", "Number drawn on the phone icon.", 4),
 "emergency.card_sub": ("2", "Red EMERGENCY box on all four cards", "One line under the big number.", 32),
 # ---------------------------------------------------------------- utilities
 "power.op": ("3", "Vol 2 (fallen lines), Vol 7 shut-off table, Vol 12, workbook; rows via {power.op}",
    "Electricity network operator that handles power cuts (not the supplier). If split by region, name the main one "
    "or a generic 'your network operator' and list regions in an extra.", 30),
 "power.op_short": ("3", "Vol 2 timeline 'Report to ESB', Vol 2 after-storm steps, Vol 7 storm table",
    "Short name for tight spots.", 14),
 "power.number": ("3", "Vol 2 decision tree and callout, Vol 7 tables; rows", "Power-cut / fallen-line number (24/7).", 16),
 "power.map": ("3", "Vol 2 decision tree 'Check <map> or call <number>'; Vol 9 info_sources",
    "Name of the outage map/app.", 30),
 "power.map_where": ("3", "Vol 9 info_sources 'How' column", "Where the outage map is (site and/or app).", 28),
 "gas.op": ("3", "Vol 2 gas smell callout, Vol 7 shut-off table, workbook; rows", "Gas emergency operator.", 30),
 "gas.number": ("3", "As gas.op", "Gas emergency number (24/7).", 16),
 "water.op": ("3", "Vol 3 water-notices heading, Vol 9 info_sources", "Water utility (or 'your water company' where "
    "there are many).", 24),
 "water.op_long": ("3", "emergency_rows / household_card", "Longer form, e.g. with English gloss.", 32),
 "water.number": ("3", "rows, Vol 3 notices", "Water emergency number, or '' if per-region (then a write-in line).", 16),
 "water.url": ("3", "Vol 3 notices, Vol 9", "Where boil-water notices are published.", 24),
 "poisons.name": ("2", "Vol 5 poisoning table: 'Call the <name> <number> (<hours>).'", "Poisons information service; must read after 'the'.", 28),
 "poisons.number": ("2", "Vol 5 poisoning table", "Public number.", 16),
 "poisons.hours": ("2", "Vol 5 poisoning table", "Opening hours, e.g. '24/7'.", 16),
 "crisis.line": ("2", "Vol 6 mental-health row", "Main crisis line with number, e.g. 'Samaritans 116 123'.", 28),
 "police.name": ("2", "Vol 15 chemical smoke ('The fire service or <police> will tell you...')",
    "What people call the police, plural/collective form.", 16),
 "weather.service": ("4", "Interpolated in v00.warnings_intro, v02.intro, v07.flood_warning, rows", "National weather service.", 22),
 "radio.national": ("8", "Interpolated in Vol 2, 9, 15 strings and rows", "Main national radio station for emergencies.", 22),
 # ---------------------------------------------------------------- local
 "local.council": ("12", "Vol 0 contacts note, back page note, workbook", "Local authority, lower case, with 'your'.", 24),
 "local.council_cap": ("12", "Write-in rows of emergency_rows, household_card, info_sources, official_sources",
    "Same, capitalised.", 24),
 "local.council_poss": ("12", "Vol 7 after a flood: 'Get help from <x> emergency line'", "Possessive form.", 22),
 "local.other_area": ("12", "Vol 0: 'a relative in <another county> everyone checks in with'",
    "The next-level-up area word: another county/region/canton.", 18),
 "local.recycling": ("E", "Vol 2 generator oil: 'Take old oil to <x>'", "Household recycling/waste site.", 28),
 "trades.electrician": ("7", "Vol 2 boiler plug bullet", "Who may do mains wiring work (registration body in brackets).", 48),
 "health.gp": ("6", "Vol 0, 6, 11, 13, 15, household card", "Word for the family doctor. Keep short: it is used in table "
    "headers ('See GP / pharmacist if...').", 14),
 "health.ooh_doctor": ("6", "Vol 0 contacts note; household card label (capitalised by code)", "Out-of-hours doctor service, lower case.", 24),
 "health.ooh_service": ("6", "Vol 15 infectious illness callout ('your GP or <x>')", "Same, as a service.", 26),
 "address.code": ("1", "Household card 'When you call 112, read this out' label", "Name of the postcode/address code to give.", 14),
 "id.number_doc": ("E", "Vol 8 documents list, workbook", "National ID/tax/social-security numbers to copy, plural.", 24),
 "shop.name": ("E", "Vol 1 (every 'buy' line, shopping lists), Vol 11", "A big national supermarket chain whose own-brand "
    "names are used as examples ('<shop> Porridge Oats').", 12),
 "currency.few": ("1", "Vol 4 radiator key ('a few euro')", "Small amount in words.", 14),
 "currency.coin_ref": ("1", "Vol 6 burns/size reference ('a €2 coin')", "A coin about 2.5 cm across.", 16),
 "brand.ors": ("6", "Vol 6 diarrhoea and kit list", "Oral rehydration salts brand name in pharmacies.", 16),
 "brand.antiseptic": ("6", "Vol 5 first-aid kit table", "Common antiseptic cream brands, e.g. 'A, B'.", 24),
 "brand.milk_powder": ("E", "Vol 1 ingredient list", "Skimmed milk powder brand.", 16),
 "brand.stock_cube": ("E", "Vol 1 ingredient list", "Stock cube brands, 'A / B'.", 18),
 "brand.gravy": ("E", "Vol 1 ingredient list and recipes", "Instant gravy product (full name); use an instant brown "
    "sauce/gravy powder where gravy granules aren't sold.", 28),
 "back.numbers_note": ("2", "Back page of every volume, under the numbers table", "When numbers were checked and what to "
    "write in.", 190),
 # ---------------------------------------------------------------- Vol 0
 "v00.cover_risks": ("9", "Vol 0 cover, line 2", "", 44),
 "v00.season_label": ("E", "Vol 0 yearly calendar, 4th row label", "When to do the seasonal check.", 16),
 "v00.season_text": ("3, 9", "Vol 0 yearly calendar, 4th row", "Seasonal readiness jobs (winter in the north, maybe "
    "heat/wildfire in the south).", 150),
 "v00.three_things_warmth": ("9", "Vol 0 'three things that matter most' callout", "Keep the '<b>Warmth and light.</b>' "
    "lead-in (or '<b>Heat and light.</b>' etc.).", 125),
 "v00.likely_title": ("9", "Vol 0 section 1 h2", "", 36),
 "v00.likely_text": ("9", "Vol 0 section 1", "Paragraph on the most likely emergencies, with one recent real example.", 380),
 "v00.risk_caption": ("9", "Vol 0 Figure 1 caption", "Starts 'Figure 1. '.", 185),
 "home.fuel_shutoff": ("3", "Vol 0 'Where things are' form label", "The heating-fuel shut-off to locate.", 18),
 "home.fuel_shutoff_short": ("3", "Household card 'Where things are' label", "", 16),
 "v00.warnings_intro": ("4", "Vol 0 section 4, above Figure 4 (warning_levels)", "Name the service and its levels in <b></b>.", 125),
 # ---------------------------------------------------------------- Vol 2
 "v02.intro": ("4, 9", "Vol 2 section 1 opening paragraph", "", 190),
 "v02.warning_heading": ("4", "Vol 2 section 1 h2 above the storm checklist", "Use the country's colour names.", 44),
 "v02.priority_register": ("3", "Vol 2 medical-equipment callout, first bullet", "How to register as medically dependent "
    "on electricity.", 110),
 "v02.radio_bullet": ("8", "Vol 2 phones section, last bullet", "", 115),
 "v02.high_draw": ("3, E", "Vol 2 power-station bullets", "Appliances that draw too much (name the local hot-water "
    "heater type).", 105),
 "v02.solar_note": ("E", "Vol 2 solar table note", "Rough solar yields at this latitude.", 95),
 "v02.generator_backfeed": ("7", "Vol 2 generator bullets", "Back-feed warning naming the network crews; changeover "
    "switch by a registered electrician.", 220),
 "v02.gas_smell": ("3", "Vol 2 CO callout, last bullet", "", 110),
 # ---------------------------------------------------------------- Vol 3
 "v03.rural_title": ("E", "Vol 3 callout title", "", 42),
 "v03.rural_text": ("3, E", "Vol 3 callout body", "Private wells / pumps: power cut = water cut.", 250),
 "v03.rain_butt": ("7, E", "Vol 3 rainwater bullet", "Price in local currency; rainfall reality; mention any rules on "
    "rain harvesting.", 145),
 "v03.still_yield": ("E", "Vol 3 solar still paragraph (continues a sentence after a colon, lower case)", "", 70),
 "v03.cylinder_off": ("3, E", "Vol 3 Figure 2 step 1 (hot water cylinder diagram)", "How to switch off the hot-water "
    "heater and boiler before draining the tank.", 44),
 "v03.attic_tank": ("3, E", "Vol 3 'hidden water' first bullet", "Cold water storage tank, or another hidden supply "
    "typical of local homes.", 64),
 # ---------------------------------------------------------------- Vol 4
 "v04.cover_heating": ("3", "Vol 4 cover, line 1", "Name the common heating system.", 60),
 "v04.solid_fuel_rules": ("7", "Vol 4 note under the fire do/don't table", "Solid-fuel sale/burning rules.", 180),
 "v04.house_cools": ("3, E", "Vol 4 section 4 opening", "", 185),
 # ---------------------------------------------------------------- Vol 5/6
 "firstaid.course_orgs": ("6", "Vol 5 'How to use this book' callout, in brackets", "First-aid course providers.", 95),
 "v05.aed_where": ("6", "Vol 5 AED side panel, last bullet", "Where AEDs are and any AED map/app.", 100),
 "v05.antibiotic_creams": ("6", "Vol 5 first-aid kit, small note", "Prescription status of antibiotic creams.", 140),
 "v06.doctor_today": ("6", "Vol 6 'who to call' figure, middle row", "Same-day urgent care routes.", 170),
 "v06.uti_help": ("6", "Vol 6 table row", "Where to go for a urinary infection (pharmacist schemes).", 75),
 "v06.emergency_supply": ("6", "Vol 6 prescription callout", "Pharmacist emergency supply rule, with day limit.", 190),
 # ---------------------------------------------------------------- Vol 7/8
 "v07.flood_warning": ("4", "Vol 7 Figure 3 flood timeline, first card", "Flood alerts and the flood-map site.", 105),
 "v07.snow_fuel": ("3", "Vol 7 snow bullets", "Heating-fuel stock advice.", 85),
 "v07.water_also_know": ("3, E", "Vol 7 shut-off table, Water/'Also know' cell", "", 58),
 "v07.water_off_card": ("3, E", "Vol 7 Figure 2 burst-pipe card 1 (fixed-height card)", "", 110),
 "v07.drain_down_card": ("3, E", "Vol 7 Figure 2 burst-pipe card 3 (fixed-height card)", "", 100),
 "v08.community_title": ("11", "Vol 8 security callout title", "Community crime-watch scheme name.", 24),
 "v08.community_text": ("11", "Vol 8 security callout", "", 70),
 "v08.report_text": ("2", "Vol 8 security callout", "Where to report suspicious activity; non-emergency police number.", 100),
 "v08.keysafe_std": ("E", "Vol 8 key safe line", "Security rating standard for key safes.", 28),
 # ---------------------------------------------------------------- Vol 9
 "v09.ladder_radio": ("8", "Vol 9 Figure 'ways to communicate', radio rung", "", 95),
 "v09.alerts_note": ("4", "Vol 9 listening section", "Cell broadcast / alert app / sirens status.", 200),
 "v09.mesh_region": ("7", "Vol 9 Meshtastic steps", "LoRa region setting (EU_868 across Europe).", 60),
 # ---------------------------------------------------------------- Vol 10-15
 "v10.cash_notes": ("1", "Vol 10 cash bullet", "Which notes to keep.", 90),
 "v11.store_where": ("E", "Vol 11 storage table", "Where to keep a pantry store in local homes.", 100),
 "v11.heating_fuel": ("3", "Vol 11 'other stores' table cell", "", 80),
 "v12.sun_by_day": ("E", "Vol 12 navigation", "Sun direction and local solar noon (time zone, summer time).", 145),
 "maps.paper_long": ("10", "Vol 12 map & compass", "Agency (old name) + paper series + scale.", 72),
 "maps.paper_short": ("10", "Vol 14 offline maps table", "", 44),
 "v12.foraging": ("7", "Vol 12 section 6 (whole paragraph)", "Foraging caution with local poisonous look-alikes; "
    "mention any picking rules.", 360),
 "v13.kids_cards": ("E", "Vol 13 boredom-busters list", "Local family card games.", 42),
 "v13.adult_cards": ("E", "Vol 13 adult activities", "", 55),
 "v14.maps_backup": ("10", "Vol 14 'what to keep offline' table", "", 68),
 "v14.maps_download": ("10", "Vol 14 maps section", "Size of the country in Organic Maps.", 90),
 "v15.cover_nuclear": ("9", "Vol 15 cover, line 1", "", 60),
 "v15.intro": ("9", "Vol 15 opening paragraph", "", 210),
 "v15.heat_intro": ("9", "Vol 15 heatwaves", "", 180),
 "v15.fuel_check": ("3", "Vol 15 cut-off checklist item", "", 72),
 "v15.cut_off_help": ("5", "Vol 15 cut-off section", "Who has vehicles/volunteers for snow or flood (civil protection, "
    "army).", 185),
 "v01.potatoes": ("E", "Vol 1 potato dice block ('<shop> <potatoes>')", "A floury potato variety sold everywhere.", 20),
}
REF = {
 "ref.language": "1", "ref.address_system": "1", "ref.emergency_numbers": "2", "ref.emergency_text": "2",
 "ref.health_line": "2", "ref.poisons": "2", "ref.crisis_lines": "2", "ref.child_line": "2", "ref.power": "3",
 "ref.gas": "3", "ref.water": "3", "ref.weather": "4", "ref.public_alerts": "4", "ref.broadcaster": "8",
 "ref.booklet_title": "5", "ref.booklet_url": "5", "ref.booklet_pdf": "5", "ref.civil_protection": "5",
 "ref.firstaid_orgs": "6", "ref.aed_apps": "6", "ref.pharmacy_rules": "6", "ref.fuel_storage_law": "7",
 "ref.generator_rules": "7", "ref.radio_rules": "7", "ref.knife_law": "7", "ref.outdoor_rules": "7",
 "ref.nuclear_policy": "9", "ref.hazards": "9", "ref.mapping": "10", "ref.heating": "3", "ref.community": "11",
}
