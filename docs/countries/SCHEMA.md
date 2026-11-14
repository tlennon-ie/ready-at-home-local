# Country pack schema (Ready at Home)

**Paths**

| What | Where |
|---|---|
| Country pack (the data this file describes) | `handbook/countries/<cc>.json` (reference pack: `handbook/countries/ie.json`) |
| Research notes it is written from | `docs/countries/<cc>.md`, in the structure of `docs/countries/RESEARCH-BRIEF.md` |
| Built PDFs | `handbook/out/<cc>/RAH-NN-*.pdf` (17 volumes), `RAH-Card-*.pdf` (4 cards), `RAH-Workbook.pdf`, `Ready-at-Home-Complete-Binder.pdf` (`$RAH_OUT/<cc>/` if `RAH_OUT` is set) |
| Web export | `site/data/<cc>/volumes.json`, `site/data/<cc>/vol/NN.json`, `site/data/<cc>/numbers.json`, `site/pdf/<cc>/*.pdf`, `site/data/countries.json` |
| Legacy Irish web paths (until the app reads `site/data/<cc>/`) | `site/data/volumes.json`, `site/data/vol/NN.json`, `site/data/numbers.json`, `site/pdf/*.pdf` |

Country codes: `ie` (default), `gb` (England, Scotland, Wales), `fr`, `de`, `pl`, `at`, `ch`, `nl`, `es`, `pt`. English only.

```
cd handbook
python3 build_all.py --country cc 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 cards forms   # -> out/cc/
python3 merge.py --country cc                    # binder: volumes only, no cards, no workbook
python3 export_web.py ../site                    # every country with a complete pack + built PDFs
```

## 1. How a pack works

The handbook text is shared. Everything that changes from country to country (numbers, organisations, laws,
warning systems, heating, prices, brands, local examples) is read from the pack through five accessors in
`handbook/series.py`:

| Accessor | Pack section | Used for |
|---|---|---|
| `C("key")` | `strings` | a word, a name, a number or a whole sentence dropped into shared text |
| `CROWS("key")` | `rows` | a table or list the code draws (back-page numbers, risk matrix, warning colours...) |
| `CBLOCK("id")` | `blocks` | a whole section whose content genuinely differs by country (heating system, fuel law, nuclear plan...) |
| `CEXTRA("slot")` | `extras` | optional extra content at fixed places (e.g. a UK nations note); `[]` when not needed |
| `money(lo, hi)` | `meta.currency` | prices: the source writes euro amounts for Ireland, the pack converts and formats them |

**Complete means: every key in `ie.json`.** `strings`, `rows` and `blocks` must have exactly the keys of the Irish
pack (extra keys are ignored). `extras` slots are optional. Any value that is missing, `null` or starts with `TODO`
counts as missing. `build_all.py --country cc` stops before building anything and lists every missing key, e.g.

```
Country pack 'nl' is incomplete (3 key(s) missing or TODO):
  blocks:v15.nuclear
  strings:v02.high_draw
  strings:v03.attic_tank
See docs/countries/SCHEMA.md.
```

A key the code asks for that isn't in the pack at all is reported the same way after the volumes are loaded.
`export_web.py` skips (and reports) any country with no pack, an incomplete pack or missing PDFs, and marks it
`"ready": false` in `site/data/countries.json`.

### Writing rules (all sections)

- **Language and tone**: English (Irish/British spelling: colour, litre, centre), calm and practical, short sentences,
  second person. Same register as the Irish pack. No em dashes: use a colon, comma or full stop. Ranges with a hyphen
  (`1-3 days`, `8am-10pm`).
- **Inline markup**: only `<b>` and `<i>` (ReportLab paragraph markup, also valid HTML for the web). A plain `&` is
  fine (the Irish pack uses it); don't use any other `<` or `>`.
- **Interpolation**: a string, row cell or block text may contain `{section.key}` to insert another string key, e.g.
  `"Sign up for {weather.service} alerts"`. Use it so a name or number is written once (`power.op`, `gas.number`,
  `weather.service`, `radio.national`, `local.council_cap`...). `{country.name}`, `{country.name_the}`,
  `{country.adjective}` read `meta`.
- **Numbers** are written the way people dial them locally, with the usual spacing (`1800 372 999`, `01 809 2166`).
  Free/24h status goes in the surrounding text, not in the number.
- **Empty number cell `""`** in `emergency_rows` / `household_card` (column 2) draws a write-in line. Use it where the
  number is regional (local council, regional water company).
- **Prices**: amounts inside shared text use `money()` and convert automatically. A price written inside a pack
  string (e.g. `v03.rain_butt`, `v10.cash_notes`) is written by hand in local currency.
- **Lengths**: each string has a maximum below. Volumes are laid out for the Irish text; staying under the maximum keeps
  page breaks and fixed-height boxes (cards, diagram cards, cover lines) intact. Blocks should stay within ±15% of
  the Irish block's length. After writing a pack, build it and compare page counts with Ireland (section 7).
- **Unverified facts** never go into printed text as fact. Soften the wording ("check with ...") and record the
  doubt in the matching `ref.*` line as `UNVERIFIED: ...`.
- **Nations / regions** (UK nations, Swiss cantons, Spanish autonomous communities, German/Austrian Länder): print the
  national/common value; where a number or rule changes by nation/region, either say "your regional ..." in the
  string and put the list in an `extras` slot (e.g. `back.after_numbers`), or use a write-in `""` cell.

## 2. `meta`

| Key | Format | Meaning | Ireland |
|---|---|---|---|
| `code` | 2 lower-case letters | Same as the file name. | `ie` |
| `name` | ≤ 24 chars | Country name for menus, `countries.json`. | `Ireland` |
| `name_the` | ≤ 30 chars | Name as used after "in": covers ("Written for households in ..."). Include "the" where English needs it (`the Netherlands`). | `Ireland` |
| `adjective` | ≤ 16 chars | Demonym adjective (`{country.adjective}`). | `Irish` |
| `nations` | list of names, or `[]` | Constituent nations/regions the pack covers when that matters to readers (`gb`: England, Scotland, Wales). Written to `countries.json`. | `[]` |
| `language_note` | ≤ 160 chars | Official languages; whether services answer in English. Not printed yet. | `English is the handbook language. ...` |
| `checked` | `Month YYYY` | When the facts were checked. | `November 2026` |
| `currency.code` | ISO 4217 | | `EUR` |
| `currency.single` | template with `{n}` | One amount. | `€{n}` (PLN: `{n} zł`, GBP: `£{n}`, CHF: `CHF {n}`) |
| `currency.range` | template with `{lo}`, `{hi}` | A range. | `€{lo}-{hi}` (PLN: `{lo}-{hi} zł`) |
| `currency.thousands` | one character | Thousands separator. | `,` (`" "` for PLN, `'` for CHF) |
| `currency.per_eur` | number | Units per euro (rounded to shop prices: under 10 exact, then to 5/10/50/100). Keep the same rough value for the whole pack; `1` for euro countries. | `1` |


## 3. `strings`

One line per key. **Brief** = section of RESEARCH-BRIEF.md the fact comes from (E = editorial). **Max** = characters (plain text, tags not counted) that still keep the Irish layout; the Irish length is shown for scale.


### Emergency and national services

| Key | Brief | Used in | Meaning / guidance | Max (IE) | Ireland |
|---|---|---|---|---|---|
| `emergency.numbers` | 2 | Every running footer, back page, cards, workbook, Vol 2/5/6 text, web | Emergency numbers as said in a sentence: 'Call &lt;b&gt;112 or 999&lt;/b&gt;'. Put 112 first; add the national number only if it is as universal as 112. | 14 (10) | `112 or 999` |
| `emergency.slash` | 2 | Page header strip of every volume ('Emergency: 112 / 999'), Vol 1, Vol 6 | Same numbers, compact form for headers. | 12 (9) | `112 / 999` |
| `emergency.short` | 2 | ~40 places: 'call 112 if...' in Vol 2, 4, 5, 6, 8, 15, cards, workbook | The single number to dial in running text. Usually 112. | 5 (3) | `112` |
| `emergency.icon` | 2 | Phone pictogram in diagrams (diag2.ic_phone) | Number drawn on the phone icon. | 4 (3) | `112` |
| `emergency.card_sub` | 2 | Red EMERGENCY box on all four cards | One line under the big number. | 32 (28) | `Any phone, any network, free` |
| `power.op` | 3 | Vol 2 (fallen lines), Vol 7 shut-off table, Vol 12, workbook; rows via {power.op} | Electricity network operator that handles power cuts (not the supplier). If split by region, name the main one or a generic 'your network operator' and list regions in an extra. | 30 (12) | `ESB Networks` |
| `power.op_short` | 3 | Vol 2 timeline 'Report to ESB', Vol 2 after-storm steps, Vol 7 storm table | Short name for tight spots. | 14 (3) | `ESB` |
| `power.number` | 3 | Vol 2 decision tree and callout, Vol 7 tables; rows | Power-cut / fallen-line number (24/7). | 16 (12) | `1800 372 999` |
| `power.map` | 3 | Vol 2 decision tree 'Check &lt;map&gt; or call &lt;number&gt;'; Vol 9 info_sources | Name of the outage map/app. | 30 (23) | `ESB Networks PowerCheck` |
| `power.map_where` | 3 | Vol 9 info_sources 'How' column | Where the outage map is (site and/or app). | 28 (21) | `esbnetworks.ie or app` |
| `gas.op` | 3 | Vol 2 gas smell callout, Vol 7 shut-off table, workbook; rows | Gas emergency operator. | 30 (20) | `Gas Networks Ireland` |
| `gas.number` | 3 | As gas.op | Gas emergency number (24/7). | 16 (13) | `1800 20 50 50` |
| `water.op` | 3 | Vol 3 water-notices heading, Vol 9 info_sources | Water utility (or 'your water company' where there are many). | 24 (13) | `Uisce Éireann` |
| `water.op_long` | 3 | emergency_rows / household_card | Longer form, e.g. with English gloss. | 32 (27) | `Uisce Éireann (Irish Water)` |
| `water.number` | 3 | rows, Vol 3 notices | Water emergency number, or '' if per-region (then a write-in line). | 16 (12) | `1800 278 278` |
| `water.url` | 3 | Vol 3 notices, Vol 9 | Where boil-water notices are published. | 24 (8) | `water.ie` |
| `poisons.name` | 2 | Vol 5 poisoning table: 'Call the &lt;name&gt; &lt;number&gt; (&lt;hours&gt;).' | Poisons information service; must read after 'the'. | 28 (12) | `Poisons Line` |
| `poisons.number` | 2 | Vol 5 poisoning table | Public number. | 16 (11) | `01 809 2166` |
| `poisons.hours` | 2 | Vol 5 poisoning table | Opening hours, e.g. '24/7'. | 16 (14) | `8am-10pm daily` |
| `crisis.line` | 2 | Vol 6 mental-health row | Main crisis line with number, e.g. 'Samaritans 116 123'. | 28 (18) | `Samaritans 116 123` |
| `police.name` | 2 | Vol 15 chemical smoke ('The fire service or &lt;police&gt; will tell you...') | What people call the police, plural/collective form. | 16 (6) | `Gardaí` |
| `weather.service` | 4 | Interpolated in v00.warnings_intro, v02.intro, v07.flood_warning, rows | National weather service. | 22 (11) | `Met Éireann` |
| `radio.national` | 8 | Interpolated in Vol 2, 9, 15 strings and rows | Main national radio station for emergencies. | 22 (11) | `RTÉ Radio 1` |

### Local, health and everyday words

| Key | Brief | Used in | Meaning / guidance | Max (IE) | Ireland |
|---|---|---|---|---|---|
| `local.council` | 12 | Vol 0 contacts note, back page note, workbook | Local authority, lower case, with 'your'. | 24 (19) | `your county council` |
| `local.council_cap` | 12 | Write-in rows of emergency_rows, household_card, info_sources, official_sources | Same, capitalised. | 24 (19) | `Your county council` |
| `local.council_poss` | 12 | Vol 7 after a flood: 'Get help from &lt;x&gt; emergency line' | Possessive form. | 22 (14) | `your council's` |
| `local.other_area` | 12 | Vol 0: 'a relative in &lt;another county&gt; everyone checks in with' | The next-level-up area word: another county/region/canton. | 18 (14) | `another county` |
| `local.recycling` | E | Vol 2 generator oil: 'Take old oil to &lt;x&gt;' | Household recycling/waste site. | 28 (20) | `a civic amenity site` |
| `trades.electrician` | 7 | Vol 2 boiler plug bullet | Who may do mains wiring work (registration body in brackets). | 48 (40) | `a registered electrician (Safe Electric)` |
| `health.gp` | 6 | Vol 0, 6, 11, 13, 15, household card | Word for the family doctor. Keep short: it is used in table headers ('See GP / pharmacist if...'). | 14 (2) | `GP` |
| `health.ooh_doctor` | 6 | Vol 0 contacts note; household card label (capitalised by code) | Out-of-hours doctor service, lower case. | 24 (19) | `out-of-hours doctor` |
| `health.ooh_service` | 6 | Vol 15 infectious illness callout ('your GP or &lt;x&gt;') | Same, as a service. | 26 (20) | `out-of-hours service` |
| `address.code` | 1 | Household card 'When you call 112, read this out' label | Name of the postcode/address code to give. | 14 (7) | `Eircode` |
| `id.number_doc` | E | Vol 8 documents list, workbook | National ID/tax/social-security numbers to copy, plural. | 24 (11) | `PPS numbers` |
| `shop.name` | E | Vol 1 (every 'buy' line, shopping lists), Vol 11 | A big national supermarket chain whose own-brand names are used as examples ('&lt;shop&gt; Porridge Oats'). | 12 (5) | `Tesco` |
| `currency.few` | 1 | Vol 4 radiator key ('a few euro') | Small amount in words. | 14 (10) | `a few euro` |
| `currency.coin_ref` | 1 | Vol 6 burns/size reference ('a €2 coin') | A coin about 2.5 cm across. | 16 (9) | `a €2 coin` |
| `brand.ors` | 6 | Vol 6 diarrhoea and kit list | Oral rehydration salts brand name in pharmacies. | 16 (9) | `Dioralyte` |
| `brand.antiseptic` | 6 | Vol 5 first-aid kit table | Common antiseptic cream brands, e.g. 'A, B'. | 24 (17) | `Savlon, Germolene` |
| `brand.milk_powder` | E | Vol 1 ingredient list | Skimmed milk powder brand. | 16 (6) | `Marvel` |
| `brand.stock_cube` | E | Vol 1 ingredient list | Stock cube brands, 'A / B'. | 18 (11) | `Oxo / Knorr` |
| `brand.gravy` | E | Vol 1 ingredient list and recipes | Instant gravy product (full name); use an instant brown sauce/gravy powder where gravy granules aren't sold. | 28 (20) | `Bisto Gravy Granules` |
| `back.numbers_note` | 2 | Back page of every volume, under the numbers table | When numbers were checked and what to write in. | 190 (164) | `Numbers checked November 2026. Write in {local.council}'s number above, and your own local numbers (GP, out-of-hours doctor, pharmacy, vet, neighbours …` |
| `home.fuel_shutoff` | 3 | Vol 0 'Where things are' form label | The heating-fuel shut-off to locate. | 18 (16) | `Oil tank & valve` |
| `home.fuel_shutoff_short` | 3 | Household card 'Where things are' label | &nbsp; | 16 (14) | `Oil tank valve` |

### Volume text

| Key | Brief | Used in | Meaning / guidance | Max (IE) | Ireland |
|---|---|---|---|---|---|
| `v00.cover_risks` | 9 | Vol 0 cover, line 2 | &nbsp; | 44 (41) | `Ireland's most likely emergencies, ranked` |
| `v00.season_label` | E | Vol 0 yearly calendar, 4th row label | When to do the seasonal check. | 16 (13) | `Every October` |
| `v00.season_text` | 3, 9 | Vol 0 yearly calendar, 4th row | Seasonal readiness jobs (winter in the north, maybe heat/wildfire in the south). | 150 (137) | `Winter-ready: heating oil or fuel stocked, gutters cleared, outdoor taps lagged, chimney swept, grit/salt in, car winter kit in the boot.` |
| `v00.three_things_warmth` | 9 | Vol 0 'three things that matter most' callout | Keep the '&lt;b&gt;Warmth and light.&lt;/b&gt;' lead-in (or '&lt;b&gt;Heat and light.&lt;/b&gt;' etc.). | 125 (104) | `<b>Warmth and light.</b> Irish emergencies are mostly winter storms. Plan for a week without power (Vols 2, 4).` |
| `v00.likely_title` | 9 | Vol 0 section 1 h2 | &nbsp; | 36 (33) | `What's actually likely in Ireland` |
| `v00.likely_text` | 9 | Vol 0 section 1 | Paragraph on the most likely emergencies, with one recent real example. | 380 (354) | `Prepare for the emergencies you're most likely to face, not the dramatic ones. In January 2025 Storm Éowyn cut power to hundreds of thousands of homes …` |
| `v00.risk_caption` | 9 | Vol 0 Figure 1 caption | Starts 'Figure 1. '. | 185 (170) | `Figure 1. A rough guide for a rural or small-town household in the west. Move the dots for your own situation (e.g. if you're on a well, a power cut a …` |
| `v00.warnings_intro` | 4 | Vol 0 section 4, above Figure 4 (warning_levels) | Name the service and its levels in &lt;b&gt;&lt;/b&gt;. | 125 (89) | `{weather.service} issues <b>Yellow</b>, <b>Orange</b> and <b>Red</b> weather warnings. Treat them as triggers:` |
| `v02.intro` | 4, 9 | Vol 2 section 1 opening paragraph | &nbsp; | 190 (173) | `Storms are the most common cause of long power cuts in Ireland. You usually get 1-3 days' warning from {weather.service}, which is enough time to do e …` |
| `v02.warning_heading` | 4 | Vol 2 section 1 h2 above the storm checklist | Use the country's colour names. | 44 (41) | `When a Yellow or Orange warning is issued` |
| `v02.priority_register` | 3 | Vol 2 medical-equipment callout, first bullet | How to register as medically dependent on electricity. | 110 (77) | `Ask your electricity supplier to put you on their Priority Services Register.` |
| `v02.radio_bullet` | 8 | Vol 2 phones section, last bullet | &nbsp; | 115 (102) | `Keep a wind-up or battery FM/DAB radio. {radio.national} and local radio give outage and road updates.` |
| `v02.high_draw` | 3, E | Vol 2 power-station bullets | Appliances that draw too much (name the local hot-water heater type). | 105 (95) | `Kettles, heaters, ovens and immersions use far too much. Use gas or stored hot drinks (flasks).` |
| `v02.solar_note` | E | Vol 2 solar table note | Rough solar yields at this latitude. | 95 (86) | `Rough Irish yields, panel facing south and angled to the sun. Cloud cuts output a lot.` |
| `v02.generator_backfeed` | 7 | Vol 2 generator bullets | Back-feed warning naming the network crews; changeover switch by a registered electrician. | 220 (203) | `Never plug a generator into a wall socket or wire it to the fuse board. It can send power back down the lines to ESB crews. To power house circuits, h …` |
| `v02.gas_smell` | 3 | Vol 2 CO callout, last bullet | &nbsp; | 110 (96) | `A smell of gas (rotten eggs) is different: leave and call {gas.op} on {gas.number} from outside.` |
| `v03.rural_title` | E | Vol 3 callout title | &nbsp; | 42 (38) | `Why this matters more in rural Ireland` |
| `v03.rural_text` | 3, E | Vol 3 callout body | Private wells / pumps: power cut = water cut. | 250 (231) | `If your house is on a private well or a group scheme with an electric pump, a power cut is also a water cut. Electric showers, pressure pumps and some …` |
| `v03.rain_butt` | 7, E | Vol 3 rainwater bullet | Price in local currency; rainfall reality; mention any rules on rain harvesting. | 145 (128) | `Fit a water butt to a downpipe with a diverter kit (€30-60). In Ireland a 200 L butt can fill after a day or two of steady rain.` |
| `v03.still_yield` | E | Vol 3 solar still paragraph (continues a sentence after a colon, lower case) | &nbsp; | 70 (64) | `in Irish weather expect a few hundred millilitres a day at best.` |
| `v03.cylinder_off` | 3, E | Vol 3 Figure 2 step 1 (hot water cylinder diagram) | How to switch off the hot-water heater and boiler before draining the tank. | 44 (40) | `Turn off the immersion and boiler first.` |
| `v03.attic_tank` | 3, E | Vol 3 'hidden water' first bullet | Cold water storage tank, or another hidden supply typical of local homes. | 64 (57) | `The cold water tank in the attic (treat before drinking).` |
| `v04.cover_heating` | 3 | Vol 4 cover, line 1 | Name the common heating system. | 60 (57) | `Radiators, oil boilers, stoves and lighting a proper fire` |
| `v04.solid_fuel_rules` | 7 | Vol 4 note under the fire do/don't table | Solid-fuel sale/burning rules. | 180 (163) | `Ireland's solid-fuel rules ban the sale of smoky coal and of wet wood in small quantities. Buy wood marked 'Ready to Burn' or check it with a cheap mo …` |
| `v04.house_cools` | 3, E | Vol 4 section 4 opening | &nbsp; | 185 (169) | `Without heating, a typical Irish house cools to about 10-12°C within a day or two in winter. That's chilly but manageable if you heat people rather th …` |
| `firstaid.course_orgs` | 6 | Vol 5 'How to use this book' callout, in brackets | First-aid course providers. | 95 (88) | `Red Cross, Order of Malta, St John Ambulance, or a local Community First Responder group` |
| `v05.aed_where` | 6 | Vol 5 AED side panel, last bullet | Where AEDs are and any AED map/app. | 100 (85) | `Find your nearest AEDs now: pharmacies, GAA clubs, churches and shops often have one.` |
| `v05.antibiotic_creams` | 6 | Vol 5 first-aid kit, small note | Prescription status of antibiotic creams. | 140 (126) | `Antibiotic creams (e.g. fusidic acid) are prescription-only in Ireland. For wounds that look infected, see a pharmacist or GP.` |
| `v06.doctor_today` | 6 | Vol 6 'who to call' figure, middle row | Same-day urgent care routes. | 170 (160) | `Your GP, out-of-hours GP service, or an injury unit. Problems that are getting worse, very painful, or in babies, the elderly and people with long-ter …` |
| `v06.uti_help` | 6 | Vol 6 table row | Where to go for a urinary infection (pharmacist schemes). | 75 (68) | `Burning or frequent passing of urine: pharmacist (women 16-64) or GP` |
| `v06.emergency_supply` | 6 | Vol 6 prescription callout | Pharmacist emergency supply rule, with day limit. | 190 (172) | `If you're running low in an emergency, contact any pharmacy: pharmacists in Ireland can give up to 5 days' emergency supply of most medicines you've b …` |
| `v07.flood_warning` | 4 | Vol 7 Figure 3 flood timeline, first card | Flood alerts and the flood-map site. | 105 (101) | `Sign up for {weather.service} and council alerts. Know if you're in a flood-risk area (floodinfo.ie).` |
| `v07.snow_fuel` | 3 | Vol 7 snow bullets | Heating-fuel stock advice. | 85 (77) | `Keep heating oil above a third in winter; deliveries may stop in bad weather.` |
| `v07.water_also_know` | 3, E | Vol 7 shut-off table, Water/'Also know' cell | &nbsp; | 58 (54) | `The attic tank's outlet valve; how to drain the system` |
| `v07.water_off_card` | 3, E | Vol 7 Figure 2 burst-pipe card 1 (fixed-height card) | &nbsp; | 110 (105) | `Close the stopcock fully. If water's coming through a ceiling, also close the valve under the attic tank.` |
| `v07.drain_down_card` | 3, E | Vol 7 Figure 2 burst-pipe card 3 (fixed-height card) | &nbsp; | 100 (91) | `Open all cold taps and flush toilets to empty the pipes. Turn off the boiler and immersion.` |
| `v08.community_title` | 11 | Vol 8 security callout title | Community crime-watch scheme name. | 24 (15) | `Community Alert` |
| `v08.community_text` | 11 | Vol 8 security callout | &nbsp; | 70 (53) | `Join your local Community Alert or Text Alert scheme.` |
| `v08.report_text` | 2 | Vol 8 security callout | Where to report suspicious activity; non-emergency police number. | 100 (84) | `Suspicious activity: your local Garda station. Crime in progress: {emergency.short}.` |
| `v08.keysafe_std` | E | Vol 8 key safe line | Security rating standard for key safes. | 28 (23) | `Sold Secure or LPS 1175` |
| `v09.ladder_radio` | 8 | Vol 9 Figure 'ways to communicate', radio rung | &nbsp; | 95 (87) | `A battery or wind-up FM radio: {radio.national} and local radio carry official updates.` |
| `v09.alerts_note` | 4 | Vol 9 listening section | Cell broadcast / alert app / sirens status. | 200 (184) | `Ireland plans to introduce mobile phone emergency alerts (cell broadcast) in 2027. Until then, local radio and {radio.national} are the main way warni …` |
| `v09.mesh_region` | 7 | Vol 9 Meshtastic steps | LoRa region setting (EU_868 across Europe). | 60 (47) | `Set the region to <b>EU_868</b> (required in Ireland).` |
| `v10.cash_notes` | 1 | Vol 10 cash bullet | Which notes to keep. | 90 (81) | `Mostly €5, €10 and €20 notes plus coins: nobody can change a €50 in an emergency.` |
| `v11.store_where` | E | Vol 11 storage table | Where to keep a pantry store in local homes. | 100 (92) | `Cool, dry and dark: a press, under the stairs, a spare room. Not a damp shed or a hot attic.` |
| `v11.heating_fuel` | 3 | Vol 11 'other stores' table cell | &nbsp; | 80 (71) | `Oil tank above a quarter, a few bags of smokeless fuel or seasoned logs` |
| `v12.sun_by_day` | E | Vol 12 navigation | Sun direction and local solar noon (time zone, summer time). | 145 (134) | `By day in Ireland: the sun rises roughly east, is due south around 12.30 pm in winter (1.30 pm in summer time), and sets roughly west.` |
| `maps.paper_long` | 10 | Vol 12 map & compass | Agency (old name) + paper series + scale. | 72 (66) | `Tailte Éireann (Ordnance Survey Ireland) Discovery Series 1:50,000` |
| `maps.paper_short` | 10 | Vol 14 offline maps table | &nbsp; | 44 (40) | `Tailte Éireann Discovery Series 1:50,000` |
| `v12.foraging` | 7 | Vol 12 section 6 (whole paragraph) | Foraging caution with local poisonous look-alikes; mention any picking rules. | 360 (341) | `Only eat a wild plant or mushroom if you're completely sure what it is. Several poisonous plants grow in Ireland and look like edible ones (e.g. hemlo …` |
| `v12.shellfish_check` | 7, 13 | Vol 12 section 7, "Shellfish are the risky one" bullet (first sentence after the lead-in) | One sentence: where the public can check shellfish biotoxin closures / warnings before gathering (the monitoring body's map or notices, with the web address). Starts "Before gathering, check ..." or similar. If there is no public map, name the authority that issues warnings. | 170 (152) | `Before gathering, check the Marine Institute's shellfish toxin map (webapps.marine.ie/habs) and any Sea-Fisheries Protection Authority warning for that bay.` |
| `v12.game_risk` | 6, 7 | Vol 12 section 9, "Handling wild game", end of the first bullet | One sentence on the main disease risk from handling wild rabbits, hares and other game in the country (tularaemia is present in much of continental Europe and absent in Ireland and Britain), ending with the general caution about other infections and parasites. Soften where unsure. | 200 (183) | `Tularaemia ('rabbit fever'), a risk from hares and rabbits in parts of Europe, has not been reported in Ireland, but wild rabbits and hares here can still carry other infections, fleas and worms.` |
| `v13.kids_cards` | E | Vol 13 boredom-busters list | Local family card games. | 42 (37) | `Card games (snap, Go Fish, rummy, 25)` |
| `v13.adult_cards` | E | Vol 13 adult activities | &nbsp; | 55 (49) | `Card games: 25, 45, rummy, poker for matchsticks.` |
| `v14.maps_backup` | 10 | Vol 14 'what to keep offline' table | &nbsp; | 68 (63) | `Your county, Ireland, and anywhere you might travel (Section 3)` |
| `v14.maps_download` | 10 | Vol 14 maps section | Size of the country in Organic Maps. | 90 (84) | `Download all of Ireland (well under 1 GB in Organic Maps), plus anywhere you travel.` |
| `v15.cover_nuclear` | 9 | Vol 15 cover, line 1 | &nbsp; | 60 (57) | `A radiation incident abroad, and what Ireland's plan says` |
| `v15.intro` | 9 | Vol 15 opening paragraph | &nbsp; | 210 (198) | `Most emergencies in Ireland are storms, floods and power cuts (Volumes 2-4). This volume covers the less likely ones calmly and briefly, so you know w …` |
| `v15.heat_intro` | 9 | Vol 15 heatwaves | &nbsp; | 180 (163) | `Irish homes are built to keep heat in, so they can get uncomfortably hot in a heatwave. Older people, babies and people with heart or lung conditions …` |
| `v15.fuel_check` | 3 | Vol 15 cut-off checklist item | &nbsp; | 72 (66) | `Fuel: oil tank above a quarter, logs or briquettes, gas cartridges` |
| `v15.cut_off_help` | 5 | Vol 15 cut-off section | Who has vehicles/volunteers for snow or flood (civil protection, army). | 185 (172) | `If someone needs medical help and roads are closed, call {emergency.short}: the emergency services, Civil Defence and the Defence Forces have vehicles …` |
| `v01.potatoes` | E | Vol 1 potato dice block ('&lt;shop&gt; &lt;potatoes&gt;') | A floury potato variety sold everywhere. | 20 (16) | `Rooster Potatoes` |

#### Volume 16 (The Long Haul)

Volume 16 also reuses existing keys: `weather.service`, `health.gp`, `power.op`, `trades.electrician`, `local.council`, `emergency.*` (header), and `money()`. Sources: `docs/longhaul-sources.md`.

| Key | Used in | Meaning / guidance | Max (IE) | Ireland |
|---|---|---|---|---|
| `v16.official_local` | Opening callout | One sentence: what the national preparedness booklet/site says about how long to prepare for and water per person. Name the booklet in `<i>`. | 220 (196) | `Ireland's <i>Be Emergency Ready</i> booklet (2026) asks households to keep enough food and water to see them through an emergency, with 2-3 litres of drinking water per person a day.` |
| `v16.latitude` | Interpolated into `v16.solar_winter` | Latitude range of the country, e.g. `about 51-55°N`. | 16 (13) | `about 51-55°N` |
| `v16.rain_source` | Note under the rainfall table | Who the rainfall figures come from and the period; one clause on regional spread. | 150 (118) | `{weather.service} station averages, 1981-2010. Hills and the far west get more; the midlands and east get less.` |
| `v16.rain_example_place` | Worked example, step 1 | A real place for the worked example, lower case start: `a house near <town>, <region>`. Should be a row (or near one) in `v16.rainfall`. | 40 (36) | `a house near Claremorris, Co. Mayo` |
| `v16.rain_example_mm` | Worked example (the code does the arithmetic) | Annual rainfall in mm for that place, digits only. | 5 (4) | `1174` |
| `v16.dry_spells` | Worked example, step 3 | When dry spells come and how long; ends by telling the reader to size the tank for them. | 220 (188) | `Rain falls all year, but spring and early summer can bring two or three weeks with little useful rain. Size the tank to carry you through that, not through an average week.` |
| `v16.well_testing` | Section 2 "If you have a well" | National advice on private well testing (how often, when), and who to ask for a lab. Use `{local.council}`. | 340 (300) | `The EPA advises testing a private well at least once a year ...` |
| `v16.main_heating` | Section 4 "Heat for a winter" | The common home heating fuel and what a long power cut means for it. 1-2 sentences. | 240 (205) | `Many rural homes heat with an oil boiler. A full tank lasts many weeks, but ...` |
| `v16.lpg_cyl` | Fuel table row label | The usual domestic refillable gas cylinder size, e.g. `11 kg`, `13 kg`, `10.5 kg`. | 8 (5) | `11 kg` |
| `v16.lpg_rules` | Section 4 fuel storage bullets | What the national rules or industry code say about keeping gas cylinders at home (limit if any; upright, outdoors/ventilated, not below ground), ending with a sensible household ceiling. | 320 (286) | `There is no simple household limit on gas cylinders in Ireland. The industry code says: ...` |
| `v16.petrol_limit` | (reserved for arithmetic) | Legal household petrol limit in litres without licence/notice, digits only. Must agree with the pack's `v02.fuel_storage` block. | 5 (3) | `100` |
| `v16.petrol_law` | Generator callout | Clause (no full stop) stating the petrol limit and pointing to Volume 2, section 5. | 130 (104) | `Irish rules let a household keep up to 100 litres of petrol in approved cans (Volume 2, section 5)` |
| `v16.solar_jun` | Solar sizing (arithmetic and figure) | Typical daily yield in June, kWh per kW of south-facing panels, one decimal. | 4 (3) | `4.5` |
| `v16.solar_dec` | Solar sizing | Same for December. | 4 (3) | `0.6` |
| `v16.solar_winter` | Section 5 after Figure 4 | One or two sentences on winter solar at this latitude. Use `{v16.latitude}`. | 240 (203) | `At Irish latitudes ({v16.latitude}) a south-facing panel makes roughly a fifth or less ...` |
| `v16.rx_rules` | Section 6 first paragraph | How long prescriptions are valid and how repeats are usually dispensed. One sentence. | 180 (152) | `Since 2024 Irish prescriptions can be written for up to 12 months, but repeat medicines are usually handed out a month at a time.` |
| `v16.vitamin_d` | Note under the nutrition table | National vitamin D supplement advice (who, dose, months). | 240 (210) | `The Department of Health advises a daily 15 µg ...` |
| `v16.grow_intro` | Section 8 second paragraph | Climate in one sentence, the easy crops, last-frost timing and the main pest. | 220 (177) | `Ireland's mild, wet climate suits potatoes, kale, cabbage, leeks, peas, beans, onions and salad leaves. Frost can come into May, and slugs are the main pest.` |
| `v16.seed_orgs` | Seed-saving bullet (appended) | National seed-saving / grow-your-own organisations, one sentence. | 160 (134) | `GIY (Grow It Yourself) and the Irish Seed Savers Association sell seed suited to Irish conditions and run courses.` |
| `v16.septic` | Section 7 second paragraph | How common septic tanks / private treatment are and what a power cut does to them; or, for sewered countries, a sentence on what happens to sewage pumping stations in a long outage. | 260 (218) | `Many rural homes have a septic tank. ...` |
| `v16.waste_burning` | Section 7 rubbish bullets | The law on burning household rubbish, one sentence, plus never burn plastic/nappies. | 160 (134) | `Burning household rubbish is illegal in Ireland and gives off toxic smoke. Never burn plastic, packaging or nappies.` |
| `v16.money_help` | Note under the money table | Free debt-advice service with number, and the emergency welfare payment route for essential costs. | 380 (338) | `If income stops, contact your lender or landlord early, and MABS ... 0818 07 2000 ...` |
| `v16.community_groups` | Section 9 "Pooling with neighbours" | The everyday local organisations that already link neighbours (sports clubs, parishes, village groups, alert schemes). | 220 (183) | `GAA clubs, parishes, Tidy Towns groups, Men's Sheds and Community Alert already link neighbours together. ...` |

### Reference facts (`ref.*`)

Not printed yet: a terse fact sheet per country that the app's country page and reviewers use, and that the converter uses to check the printed strings agree. One line each, ≤ 250 characters, sources stay in the research notes. Write `UNVERIFIED: ...` where the research could not confirm a fact; leave `""` only for `ref.booklet_pdf` when there is no PDF.

| Key | Brief | Ireland |
|---|---|---|
| `ref.language` | 1 | `English (Irish/Gaeilge also official)` |
| `ref.address_system` | 1 | `Eircode (7 characters, e.g. F23 XXXX) identifies every address; give it with the address when calling 112. Advanced Mobile Location (AML) sends a mobile caller's position automatically.` |
| `ref.emergency_numbers` | 2 | `112 and 999 (identical, free, any phone). Ask for ambulance, Garda, fire, coast guard; mountain and cave rescue via 112/999 Garda.` |
| `ref.emergency_text` | 2 | `112 SMS for deaf, hard of hearing and speech-impaired users (register first by texting REGISTER to 112).` |
| `ref.health_line` | 2 | `HSELive 1800 700 700 (information); out-of-hours GP co-ops for urgent care.` |
| `ref.poisons` | 2 | `Public Poisons Line 01 809 2166, 8am-10pm daily, for the public.` |
| `ref.crisis_lines` | 2 | `Samaritans 116 123 (24/7); Text About It: text HELLO to 50808 (24/7); Pieta 1800 247 247 or text HELP to 51444.` |
| `ref.child_line` | 2 | `Childline 1800 66 66 66 (24/7).` |
| `ref.power` | 3 | `ESB Networks 1800 372 999 (24/7), PowerCheck at esbnetworks.ie and app.` |
| `ref.gas` | 3 | `Gas Networks Ireland 1800 20 50 50 (24/7).` |
| `ref.water` | 3 | `Uisce Éireann 1800 278 278, water.ie (boil water notices).` |
| `ref.weather` | 4 | `Met Éireann (met.ie, app): Yellow, Orange and Red warnings.` |
| `ref.public_alerts` | 4 | `No cell broadcast yet; planned for 2027. Warnings via RTÉ, local radio, gov.ie.` |
| `ref.broadcaster` | 8 | `RTÉ (RTÉ Radio 1 on FM) and local radio stations.` |
| `ref.booklet_title` | 5 | `Be Emergency Ready` |
| `ref.booklet_url` | 5 | `https://www.gov.ie/en/campaigns/be-emergency-ready/` |
| `ref.booklet_pdf` | 5 | *(empty)* |
| `ref.civil_protection` | 5 | `Office of Emergency Planning; local authorities; Civil Defence volunteers.` |
| `ref.firstaid_orgs` | 6 | `Irish Red Cross, Order of Malta, St John Ambulance, Irish Heart Foundation, Community First Responders.` |
| `ref.aed_apps` | 6 | `Community First Responder groups; no single national AED app recorded.` |
| `ref.pharmacy_rules` | 6 | `Pharmacists can give up to 5 days' emergency supply of most previously prescribed medicines. Antibiotic creams are prescription-only.` |
| `ref.fuel_storage_law` | 7 | `Dangerous Substances (Retail and Private Petroleum Stores) Regulations 1979 (S.I. 311/1979): up to 100 L petrol without licence or notice; notify the fire authority for 100-273 L or containers over 23 L.` |
| `ref.generator_rules` | 7 | `Never back-feed the house wiring; a registered electrician (Safe Electric) fits a changeover switch.` |
| `ref.radio_rules` | 7 | `PMR446 licence-free (type-approved, fixed aerial, 0.5 W). Amateur bands need a ComReg licence; Baofeng-type radios are not legal on PMR446.` |
| `ref.knife_law` | 7 | `UNVERIFIED in this pack: carrying knives in public without good reason is an offence (Firearms and Offensive Weapons Act 1990); pepper spray is a prohibited firearm.` |
| `ref.outdoor_rules` | 7 | `Burning vegetation is illegal 1 March to 31 August. Never light fires on peat or bogland.` |
| `ref.fishing_law` | 7 | `State Salmon and Sea Trout licence (with gill tags and logbook) needed for salmon and sea trout; none for brown trout, coarse fish, pike or sea angling, but most waters need the owner's or club's permit and IFI bye-laws set seasons and limits. Bass: 2 per day, closed 15 May-15 June (S.I. 826/2007).` |
| `ref.shellfish` | 7, 13 | `Marine Institute, SFPA and FSAI run the biotoxin monitoring; public advised not to gather bivalves where a bay is closed (webapps.marine.ie/habs). DSP/PSP toxins are not destroyed by cooking.` |
| `ref.trapping_law` | 7 | `Wildlife Act 1976 s.34 bans traps, snares and nets unless approved. S.I. 620/2003 approves stop snares for foxes (stop at 33 cm) and rabbits (16.5 cm) with a swivel, tied to a fixed object; self-locking snares, gin and glue traps are not approved. UNVERIFIED: no statutory daily-check rule found; fox and rabbit assumed unprotected species.` |
| `ref.nuclear_policy` | 9 | `No nuclear plants. National Plan for Nuclear and Radiological Emergency Exposures (July 2026): iodine tablets not expected to be needed; monitoring by the EPA.` |
| `ref.hazards` | 9 | `Storms and long power cuts; flooding; snow and ice; boil-water notices; house fires.` |
| `ref.mapping` | 10 | `Tailte Éireann (formerly Ordnance Survey Ireland): Discovery Series 1:50,000.` |
| `ref.heating` | 3 | `Oil (kerosene) boilers common in rural homes; gas in towns; solid fuel stoves and open fires; growing heat pumps.` |
| `ref.community` | 11 | `Community Alert and Text Alert schemes (with An Garda Síochána).` |
| `v16.ref_official` | 16 | `Be Emergency Ready booklet (2026, all households): 'enough food and water to see you through an emergency', 2-3 L drinking water per person per day; no number of days given.` |
| `v16.ref_rainfall` | 16 | `Met Éireann 1981-2010 station annual totals (Dublin 758 mm ... Valentia 1,557 mm); national 1991-2020 average 1,288 mm.` |
| `v16.ref_lpg` | 16 | `UNVERIFIED: no household cylinder limit found. Flogas/industry code (I.S. 3213): upright, outdoors or ventilated, never below ground; code applies to premises over 70 kg.` |
| `v16.ref_rx` | 16 | `Prescriptions valid up to 12 months from March 2024 (S.I. 73/2024); pharmacists can extend eligible 6-month prescriptions to 12. Emergency supply: up to 5 days (ref.pharmacy_rules).` |
| `v16.ref_grid` | 16 | `ESB Networks NC6 'inform and fit': up to 25 A single-phase (about 6 kVA) or 16 A three-phase (about 11 kVA); registered electrical contractor; inverter to I.S. EN 50549-1; changeover switch for standby use.` |
| `v16.ref_well` | 16 | `EPA: test private wells for microbiological contamination at least yearly, chemicals about every 3 years, ideally after heavy rain.` |
| `v16.ref_vitd` | 16 | `Department of Health: 15 µg vitamin D daily for adults 65+; winter supplement advice for adults and children (October-March).` |
| `v16.ref_money` | 16 | `MABS 0818 07 2000 (Mon-Fri 9am-8pm). Additional Needs Payment (Supplementary Welfare Allowance) via Community Welfare Service; available to people in work on low incomes.` |

## 4. `rows`

Each is a list of rows; each row is a list of cells (strings unless stated). Cells take the inline markup and
`{key}` interpolation above. Where a header row is listed, keep the same header text (it's shared wording).

| Key | Brief | Used in | Format and limits | Ireland |
|---|---|---|---|---|
| `emergency_rows` | 2, 3, 4 | Back page of every volume (`series.back_page`), web `numbers.json`, workbook | Header `["Service", "Number", "Use it for"]` + **8-12 rows** of 3 cells. Row 1 is the emergency number row, in `<b>`. Column widths 27/27/46%: service ≤ 30, number ≤ 26, use ≤ 85 chars. Order: emergency, power, gas, water, health line, poisons, crisis lines, child line, local council (`""` write-in), weather. More rows push the series table onto a second back page. | 12 rows incl. header: 112/999, ESB Networks, Gas Networks Ireland, Uisce Éireann, HSELive, Poisons Line, Samaritans, Text About It, Childline, county council (write-in), Met Éireann |
| `household_card` | 2, 3 | Household Plan card, "National numbers" box | Header `["Service", "Number"]` + **exactly 6 rows**, service ≤ 30, number ≤ 16 (`""` = write-in). The card is fitted to one page; more rows shrink the type. | power, gas, water, health line, poisons, council |
| `risk_matrix` | 9 | Vol 0 Figure 1 | **6-9 rows** `[label, likelihood, impact]`, label ≤ 26 chars, likelihood and impact are integers 0-2 (low/medium/high, likelihood "in any given year" for a typical household). At most 3 labels in one cell. | `["Storm & power cut 1-3 days", 2, 1]`, house fire, flooding, long outage, injury, snow, boil-water notice, tummy bug |
| `warning_levels` | 4 | Vol 0 Figure 4 | **3-4 rows** `[LEVEL, "#hex", actions]`: level name in capitals ≤ 8 chars (the national colours: GB uses AMBER), colour hex (keep `#D9A441` yellow, `#E07B39` orange/amber, `#B3261E` red; add `#3E7D4F` for a green level), actions ≤ 135 chars starting "Be aware." / "Be prepared." / "Take action." or the national wording. | YELLOW / ORANGE / RED |
| `shutoff_heating_rows` | 3 | Vol 7 shut-off table, after the gas rows | **0-2 rows** `[system, where to look, also know]` for the main heating fuel shut-off (oil, district heating, heat pump isolator...), cells ≤ 40/45/45 chars. `[]` if nothing beyond gas/electricity. | `["Oil heating", "Fire valve on the pipe from the tank", "Check level before winter; theft risk"]` |
| `info_sources` | 3, 4, 8 | Vol 9 "Listening for information" table | Header `["Source", "What you get", "How"]` + **5-7 rows**, cells ≤ 45/55/40 chars: national radio, regional/local radio (one real example), weather service, power outage map, water utility, local council. | RTÉ Radio 1, Midwest Radio (Mayo), Met Éireann, ESB PowerCheck, Uisce Éireann, county council |
| `support_lines` | 2 | Vol 13 "Support lines" table | Header `["Service", "Contact", "For"]` + **5-7 rows**, cells ≤ 30/40/45 chars; last row is `["Emergency", "{emergency.numbers}", "If someone is in immediate danger"]`. Free, national, 24/7 lines first (crisis voice line, text line, child line, mental-health info line). | Samaritans, Text About It, Pieta, Childline, HSE mental health line, Emergency |
| `official_sources` | 4, 5, 8, 9 | Vol 15 section 6 "Where official information comes from" | Header `["Source", "For"]` + **6-8 rows**, cells ≤ 40/110 chars: broadcaster, government preparedness site/booklet, weather service, radiation monitoring body, health service, local council, phone alerts status. | RTÉ + local radio, gov.ie Be Emergency Ready, Met Éireann, EPA, HSE, county council, cell broadcast (2027) |
| `v16.rainfall` | 16 | Section 2 rainfall table (the code adds the litres columns) | Header `["Weather station", "Rain a year (mm)"]` + **6-8 rows** `[place (with region in brackets), mm as digits]`, driest first. Spread across the country's wet and dry regions. Cell 1 ≤ 26 chars. | Dublin 758 ... Valentia 1557 |
| `v16.grow_calendar` | 16 | Figure 5 (sow/harvest chart) | Header `["Crop", "Sow or plant", "Harvest"]` + **9-12 rows** `[crop, "m-m", "m-m"]` with months 1-12 inclusive; an end month before the start month wraps round the new year (`"8-4"` = August to April). Crop ≤ 20 chars. Include potatoes (early and maincrop), a winter green, a salad, a root, a legume, an onion/leek, herbs. | Salad leaves 3-9 / 4-10 ... Parsley, chives 3-6 / 5-11 |

## 5. `blocks`

A block replaces a whole section. It is a list of content items in the same form the volumes use. Keep the block's
**structure and length close to the Irish one (±15%)**, so the volume keeps its page count; write what is true for
the country rather than translating the Irish text.

### Item types

| Item | Form |
|---|---|
| Heading (section) | `["h1", "1. Title"]`: only where the Irish block has one (`v15.nuclear`), keep the number |
| Sub-headings | `["h2", "Title"]`, `["h3", "Title"]` |
| Paragraphs | `["p", "text"]`, `["small", "note in small type"]` |
| Lists | `["bullets", ["...", "..."]]`, `["steps", ["...", "..."]]` (numbered) |
| Table | `["table", [[header...], [row...], ...], [col fractions summing to 1]]` |
| Callout box | `["callout", "Title", "text" or ["bullet", ...], "info" \| "tip" \| "warn" \| "danger"]` |
| Picture beside text | `["side", "image-id", [items...], picture width fraction, (max height mm)]` |
| Picture | `["img", "image-id", "caption", width fraction, max height mm]`, `["imgrow", [["image-id", "label"], ...], null]` |
| Checklist | `["checklist", ["...", ...], columns]` |
| Page break if near the end | `["pb"]` |

**Image ids** must exist in `handbook/img/` (a missing one is reported as `MISSING IMAGES`). Heating and safety
pictures available: `ht-oilboiler`, `ht-oiltank`, `ht-radiator`, `ht-stove`, `ht-heater`, `ht-firelay`, `ht-warmroom`,
`hs-gasvalve`, `hs-fuseboard`, `hs-stopcock`, `pw-generator`, `pw-station`, `cm-radio`, `cm-pmr`, `hz-radio`,
`wt-boil`, `wt-filter`. When nothing fits, drop the `side` and use plain items. New pictures are a separate job.

| Block | Brief | Where | Irish content and what to write |
|---|---|---|---|
| `v00.training` | 6 | Vol 0, end of section 4 | One `callout` "Training worth doing", 3 bullets, kind `info`: first-aid course providers, free CPR/AED sessions, community first-responder schemes / AED apps. |
| `v02.fuel_storage` | 7 | Vol 2, section 5 after generators | `h2` "Storing fuel legally and safely" + `table` (Fuel / What the rules allow at home / How to keep it; 4 rows: petrol, diesel, heating fuel, gas cylinders; widths 0.2/0.38/0.42) + `small` naming the regulation and who summarises it. Give the legal limits (litres, container sizes, notification) from brief §7. |
| `v03.water_notices` | 3 | Vol 3, section 2 end | `h2` "Water notices from {water.op}" + `table` (Notice / What it means / What to do; one row per official notice type, ≤ 4) + `small` where to check. Use the official notice names. |
| `v04.heating_system` | 3 | Vol 4, section 1 after radiators | The most common home heating system and what to do when it fails. Ireland: `h2` "Oil (kerosene) boilers", two `side` blocks (`ht-oilboiler` lockout reset steps, `ht-oiltank` running out of oil), `callout` tip "Avoid running out". For gas-combi, heat-pump or district-heating countries, cover that system (pressure/reset, power cut behaviour, who to call). About one page. |
| `v09.radio_rules` | 7 | Vol 9, PMR446 section | One `callout` kind `warn`, ≤ 5 bullets: what the radio rules say about dual-band handhelds (Baofeng-type) on PMR446 and amateur bands, the amateur licence body, and that listening is fine. |
| `v12.fire_law` | 7 | Vol 12, fire-lighting section | One `callout` "Fire safety & the law", kind `warn`, 3 bullets: where fires are allowed (and peat/forest/wildfire rules), how to put one out, legal burning seasons or bans. |
| `v12.fish_law` | 7 | Vol 12, section 7 "Fishing for the pot", after the kit and safety bullets | One `callout` "Licences and rules in <country>", kind `warn`, **4 bullets** (Irish block about 1,050 characters, ±15%): (1) which fish need a State/national rod licence (Ireland: salmon and sea trout, with tags and a logbook) and that the licence alone gives no right to fish a water; (2) which need no licence but still need the owner's or club's permit, and that bye-laws set close seasons, size and bag limits and catch-and-release rules; (3) sea angling from the shore: free or licensed, and the main shore species' limit (Ireland: bass, 2 a day, closed 15 May-15 June); (4) where to check the current rules (the fisheries body's site) and that selling rod-caught fish is illegal. Where a general rod licence covers everything (e.g. England), say so in bullet 1 and use bullet 2 for permits. Every legal statement in this section must come from this block, not the shared text. |
| `v12.trap_law` | 7 | Vol 12, section 9 "Trapping: know the law first", after the opening paragraph and before "Handling wild game" | **Two templates.** *Snaring legal under conditions* (Ireland): one `callout` "Traps and snares: the law in <country>", kind `warn`, **4 bullets** (about 1,100 characters): (1) the Act, which devices are approved (Ireland: stop snares for foxes and rabbits with stop lengths and swivel, tied to a fixed object) and that self-locking snares, leg-hold, glue and home-made traps are illegal and dangerous to pets and children; (2) landowner's permission; (3) animal-welfare law, check at least daily at first light, never leave a snare you can't check; (4) humane dispatch and the protected species to release unharmed. Then one `side` block with image `of-snare`, width 0.3, holding an `h3` "Rabbit snares: the basics, where legal" and **3 bullets** (about 620 characters) on placement away from paths, gardens and pets, noose size and height, daily checks and taking every snare up. *Snaring banned* (Wales and Scotland in `gb`, and any country where snares are illegal: check the national hunting/wildlife law): one `callout` "Traps and snares: the law in <country>", kind `danger`, **2-3 bullets** (about 500 characters): the ban (Act and year), that possession or use is an offence and what the penalty is, and that the only lawful routes to wild game are licensed hunting or buying from a registered dealer; **no `side` block and no how-to**, so the section stays about half a page shorter. For `gb`, where England and Northern Ireland allow free-running snares with a 24-hour inspection duty while Wales and Scotland ban them, use the legal template for the national text and add the bans as a bullet, or use the banned template and note England/NI in a bullet; don't print a how-to without saying where it is illegal. |
| `v15.nuclear` | 9 | Vol 15, section 1 | `h1` "1. ..." (title fits the country: "A nuclear or radiological incident abroad" / "...at a nearby power station"), `side` `hz-radio` with 2 `p` (plants in or near the country, the national plan's advice on sheltering, evacuation and iodine), `table` What to do / Why, 4 rows (widths 0.45/0.55). Where iodine tablets are pre-distributed or available from pharmacies, say who gets them and when to take them (only when told). |
| `v16.grid_rules` | 16 | End of section 5 (Power) | One `callout` "Connecting to the house wiring", kind `warn`, **4 bullets**: (1) plug-in power stations need no permission, wired systems do; (2) who may install, inverter standard, how the network operator is notified (`{power.op}`, `{trades.electrician}`) and the size limit of the simple route; (3) grid-tied solar switches off in an outage, standby needs a changeover switch; (4) paperwork for the insurer. Mention a grant scheme in one clause if there is a national one. |

## 6. `extras`

Optional content items (same item types as blocks) inserted at fixed places; `[]` when not needed. They are not
required for completeness. Keep each to a short `small` note or one `callout`: they add length.

| Slot | Where | Use for |
|---|---|---|
| `back.after_numbers` | Back page of every volume, under the numbers table | Nation/region differences in the numbers (brief §12), e.g. a `small` line "Scotland: NHS 24 on 111; Wales: NHS 111 Wales". |
| `v00.after_risks` | Vol 0, after the risk matrix | A regional note on hazards (e.g. avalanche cantons, wildfire regions). |
| `v10.after_adult` | Vol 10, after the adult grab-bag list | A grab-bag legal note (brief §7: knives, multitools, pepper spray in a bag or car). |
| `v12.after_foraging` | Vol 12, after foraging | Picking rules (protected species, right of access). |

## 7. Checking a pack

1. `python3 build_all.py --country cc 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 cards forms` must run with no
   missing-key error and no `MISSING IMAGES`.
2. Page counts should match Ireland (`pdfinfo out/cc/RAH-NN-*.pdf` vs `out/ie/...`): 8, 44, 9, 8, 10, 11, 9, 7, 8,
   8, 6, 8, 10, 7, 6, 5, 18 for volumes 0-16. A changed count usually means a string is over its maximum or a block is
   too long. Cards must each fit one page (the build stops otherwise).
3. `pdftotext out/cc/*.pdf - | grep -nE "\[\[|TODO|Ireland|Irish"` should find nothing (`[[key]]` marks a key the
   pack lacks; Irish names mean an Irish value was copied) apart from the two Vol 1 dish names "Irish Beef & Potato
   Stew" and "Irish Vegetable & Lentil Soup", which are shared.
4. `python3 merge.py --country cc`, then `python3 export_web.py ../site`: the country should be reported `READY`.


## 8. Research brief → keys

Where each section of a `docs/countries/<cc>.md` note ends up. Rows/blocks are listed with the sections they draw on.

| Brief section | Keys |
|---|---|
| 1. Basics | `address.code`, `currency.few`, `currency.coin_ref`, `v10.cash_notes`, `ref.language`, `ref.address_system` |
| 2. Emergency numbers | `emergency.numbers`, `emergency.slash`, `emergency.short`, `emergency.icon`, `emergency.card_sub`, `poisons.name`, `poisons.number`, `poisons.hours`, `crisis.line`, `police.name`, `back.numbers_note`, `v08.report_text`, `ref.emergency_numbers`, `ref.emergency_text`, `ref.health_line`, `ref.poisons`, `ref.crisis_lines`, `ref.child_line`, rows.`emergency_rows`, rows.`household_card`, rows.`support_lines` |
| 3. Utilities | `power.op`, `power.op_short`, `power.number`, `power.map`, `power.map_where`, `gas.op`, `gas.number`, `water.op`, `water.op_long`, `water.number`, `water.url`, `v00.season_text`, `home.fuel_shutoff`, `home.fuel_shutoff_short`, `v02.priority_register`, `v02.high_draw`, `v02.gas_smell`, `v03.rural_text`, `v03.cylinder_off`, `v03.attic_tank`, `v04.cover_heating`, `v04.house_cools`, `v07.snow_fuel`, `v07.water_also_know`, `v07.water_off_card`, `v07.drain_down_card`, `v11.heating_fuel`, `v15.fuel_check`, `ref.power`, `ref.gas`, `ref.water`, `ref.heating`, rows.`emergency_rows`, rows.`household_card`, rows.`shutoff_heating_rows`, rows.`info_sources`, blocks.`v03.water_notices`, blocks.`v04.heating_system` |
| 4. Warnings & alerts | `weather.service`, `v00.warnings_intro`, `v02.intro`, `v02.warning_heading`, `v07.flood_warning`, `v09.alerts_note`, `ref.weather`, `ref.public_alerts`, rows.`emergency_rows`, rows.`warning_levels`, rows.`info_sources`, rows.`official_sources` |
| 5. National preparedness | `v15.cut_off_help`, `ref.booklet_title`, `ref.booklet_url`, `ref.booklet_pdf`, `ref.civil_protection`, rows.`official_sources` |
| 6. Health | `health.gp`, `health.ooh_doctor`, `health.ooh_service`, `brand.ors`, `brand.antiseptic`, `firstaid.course_orgs`, `v05.aed_where`, `v05.antibiotic_creams`, `v06.doctor_today`, `v06.uti_help`, `v06.emergency_supply`, `ref.firstaid_orgs`, `ref.aed_apps`, `ref.pharmacy_rules`, blocks.`v00.training` |
| 7. Laws | `trades.electrician`, `v02.generator_backfeed`, `v03.rain_butt`, `v04.solid_fuel_rules`, `v09.mesh_region`, `v12.foraging`, `ref.fuel_storage_law`, `ref.generator_rules`, `ref.radio_rules`, `ref.knife_law`, `ref.outdoor_rules`, blocks.`v02.fuel_storage`, blocks.`v09.radio_rules`, blocks.`v12.fire_law`, extras.`v10.after_adult`, extras.`v12.after_foraging` |
| 8. Broadcast | `radio.national`, `v02.radio_bullet`, `v09.ladder_radio`, `ref.broadcaster`, rows.`info_sources`, rows.`official_sources` |
| 9. Nuclear & other hazards | `v00.cover_risks`, `v00.season_text`, `v00.three_things_warmth`, `v00.likely_title`, `v00.likely_text`, `v00.risk_caption`, `v02.intro`, `v15.cover_nuclear`, `v15.intro`, `v15.heat_intro`, `ref.nuclear_policy`, `ref.hazards`, rows.`risk_matrix`, rows.`official_sources`, blocks.`v15.nuclear`, extras.`v00.after_risks` |
| 10. Maps | `maps.paper_long`, `maps.paper_short`, `v14.maps_backup`, `v14.maps_download`, `ref.mapping` |
| 11. Community | `v08.community_title`, `v08.community_text`, `ref.community` |
| 12. Nation/region differences | `local.council`, `local.council_cap`, `local.council_poss`, `local.other_area`, extras.`back.after_numbers`, extras.`v00.after_risks` |
| E. Editorial (not in the brief) | `local.recycling`, `id.number_doc`, `shop.name`, `brand.milk_powder`, `brand.stock_cube`, `brand.gravy`, `v00.season_label`, `v02.high_draw`, `v02.solar_note`, `v03.rural_title`, `v03.rural_text`, `v03.rain_butt`, `v03.still_yield`, `v03.cylinder_off`, `v03.attic_tank`, `v04.house_cools`, `v07.water_also_know`, `v07.water_off_card`, `v07.drain_down_card`, `v08.keysafe_std`, `v11.store_where`, `v12.sun_by_day`, `v13.kids_cards`, `v13.adult_cards`, `v01.potatoes` |
| 16. The Long Haul (brief section 16, `docs/longhaul-sources.md`) | `v16.official_local`, `v16.latitude`, `v16.rain_source`, `v16.rain_example_place`, `v16.rain_example_mm`, `v16.dry_spells`, `v16.well_testing`, `v16.main_heating`, `v16.lpg_cyl`, `v16.lpg_rules`, `v16.petrol_limit`, `v16.petrol_law`, `v16.solar_jun`, `v16.solar_dec`, `v16.solar_winter`, `v16.rx_rules`, `v16.vitamin_d`, `v16.grow_intro`, `v16.seed_orgs`, `v16.septic`, `v16.waste_burning`, `v16.money_help`, `v16.community_groups`, `v16.ref_*`, rows.`v16.rainfall`, rows.`v16.grow_calendar`, blocks.`v16.grid_rules` |
| 13. Sources / 14. Open questions | Not in the pack. Keep them in the research note; put `UNVERIFIED` in the matching `ref.*` line and soften the printed wording. |
