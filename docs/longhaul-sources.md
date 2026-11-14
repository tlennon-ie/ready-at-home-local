# Volume 16 (The Long Haul): sources

Checked November 2026 by web search. Each claim in `handbook/vol16.py` and the `v16.*` keys of `handbook/countries/ie.json` traces
to a line below. "Derived" marks arithmetic done in the volume from the cited figures.

## Why official advice is short (opening callout)

| Claim | Source |
|---|---|
| EU Preparedness Union Strategy (March 2025) asks citizens to be self-sufficient for at least 72 hours | https://www.euronews.com/2025/03/26/brussels-ask-eu-citizens-to-put-together-a-72-hour-emergency-kit-to-face-crises ; https://irishtimes.com/world/europe/2025/03/26/stockpile-72-hours-of-supplies-in-case-of-disaster-or-attack-eu-tells-citizens |
| UK "Prepare" campaign (May 2024): three days of tinned food and water | https://itv.com/news/2024-05-22/batteries-wet-wipes-and-wind-up-radios-government-issues-new-emergency-advice |
| Switzerland: about one week of food; 9 L water per person for three days | https://www.bwl.admin.ch/en/we-advise-emergency-supplies |
| Germany (BBK): a 10-day stock, 2 L water per person per day | https://ov-hagen.thw.de/fileadmin/user_upload/LVNW/GBOC/OHAG/Downloads/Notfallinformationen/ratgeber-notfallvosorge-checkliste.pdf (BBK checklist as republished by THW Hagen); https://www.infranken.de/ratgeber/verbraucher/notfall-vorraete-diese-offizielle-checkliste-zeigt-was-du-brauchst-art-5310710 |
| Ireland, *Be Emergency Ready* (2026): "enough food and water to see you through an emergency"; 2-3 L drinking water per person per day; no number of days | https://www.sdcc.ie/en/services/environment/be-emergency-ready/english_accessible_booklet.pdf ; https://www.irishtimes.com/life-style/2026/09/17/governments-emergency-booklet-what-is-in-it-and-how-does-it-compare-to-eu-countries/ |

## Water (section 2)

| Claim | Source |
|---|---|
| Sphere minimum 15 L/person/day; drinking 2.5-3 L, hygiene 2-6 L, cooking 3-6 L | https://sphereprototype.conted.ox.ac.uk/sphereprototype.conted.ox.ac.uk/standards/watersupply/accessAndWaterQuantity.html |
| Rainwater yield = roof area × rainfall × runoff coefficient (× filter efficiency); 0.8 for a pitched hard roof (DIN 1989-1) | https://www.bosta.com/en-gb/lenz_knowledge_base/article/c4bcb1764d624abf8dbdd0bbcd1773f0 |
| First-flush rule of thumb about 0.41 L per m² of roof | https://eng.libretexts.org/Bookshelves/Environmental_Engineering_(Sustainability_and_Conservation)/Book%3A_To_Catch_the_Rain_(Grafman)/04%3A_Calculations/4.04%3A_First-Flush_Sizing |
| Irish station annual rainfall 1981-2010 (Dublin 758, Birr 846, Shannon 978, Malin Head 1076, Claremorris 1174, Cork 1228, Belmullet 1245, Valentia 1557 mm) | https://currentresults.com/Weather/Ireland/precipitation-annual-average.php (Met Éireann data) |
| National average 1991-2020 1,288 mm; east +3-6%, west and north +6-12% vs 1961-1990 | https://www.gov.ie/en/press-release/5fccc-ireland-has-become-warmer-and-wetter-in-the-last-thirty-years-met-eireann-publishes-irelands-new-climate-averages-for-1991-2020 |
| EPA: test private wells yearly for microbiological contamination, about every 3 years for chemicals, best after heavy rain, and if taste/smell/colour change | https://www.epa.ie/take-action/in-the-home/drinking-water/ |
| Worked example (50 m² × 1,174 mm × 0.8 = 46,960 L/yr; 21 dry days × 60 L = 1,260 L) | Derived |

## Food (section 3)

| Claim | Source |
|---|---|
| About 2,000 kcal/day women, 2,500 men | https://www.ifst.org/node/7273 (FSA Northern Ireland) |
| Long-term (sealed, low-oxygen, cool) shelf life: white rice, wheat, sugar 30+ yrs; rolled oats, pasta, pinto beans 30; non-fat milk powder 20; store at 24°C or below, about 10% moisture, off the floor; about 11.5 kg grain + 2.5 kg beans per adult per month | https://www.churchofjesuschrist.org/topics/food-storage/longer-term-food-supply?lang=eng (BYU-based studies) |
| Every ~10.8°F (6°C) rise roughly halves shelf life; freeze dry goods 3-4 days to kill insect eggs; dry goods only in low-oxygen packs (botulism) | https://oc4h.ucanr.edu/sites/default/files/2020-09/336113.pdf (Utah State University Extension) |
| Scurvy: symptoms after at least a month of little or no vitamin C; early signs weakness, fatigue, sore limbs, then gum and bleeding signs | https://en.wikipedia.org/wiki/Scurvy |
| Ireland: 15 µg vitamin D daily for adults 65+ (Department of Health); winter supplement advice for adults and children (Oct-Mar) | https://www.gov.ie/en/press-release/7d595-new-advice-on-vitamin-d-supplement-for-people-aged-65-years-and-older ; https://www.irishtimes.com/health/2024/01/10/vitamin-d-supplements-advised-for-adults-and-children-in-winter-department-of-health |
| Calorie densities used (per kg): oats 3,750; rice 3,600; pasta 3,600; flour 3,400; pulses 3,300; oil 8,280/L; peanut butter 5,900; milk powder 3,500; sugar 3,900; tinned fish/meat about 200 per tin | Standard food-composition values (rounded); not separately fetched |

## Fuel and heat (section 4)

| Claim | Source |
|---|---|
| Propane about 14 kWh/kg (6 kg cylinder ≈ 84 kWh); consumption scales with burner kW | https://www.newbusiness.co.uk/node/10424 |
| Seasoned logs: about 2 m³ a winter for evening/weekend use, 3-4 m³ as main heat (one stove); open fires 20-30% efficient vs stoves 60-80% | https://hswf.co.uk/blogs/burning-questions/how-much-firewood-do-you-need-for-a-uk-winter |
| 1,000 L heating oil ≈ 3 t well-dried firewood ≈ about four times the storage volume (6 m³ vs 1.5 m³) | https://teagasc.ie/wp-content/uploads/media/website/rural-economy/rural-development/diversification/Energy-20-Wood-Energy.pdf |
| LPG cylinders: upright, valve up, outdoors or well-ventilated, never below ground; the code's thresholds apply to premises over 70 kg; no household limit found (UNVERIFIED) | https://res.cloudinary.com/flogas-prd/image/upload/v1778177448/Uploads/Flogas/prd/33533_Flogas_LPG_Code_A4_96276d57e9.pdf (refers to I.S. 3213) |
| Petrol: up to 100 L at home without licence or notification (Ireland) | Existing pack `ref.fuel_storage_law` / `v02.fuel_storage` (S.I. 311/1979, HSA summary) |
| 2 kW inverter generator about 0.65-0.7 L/h at 50% load | https://home-petrol-generators-uk.pages.dev/petrol-generator-fuel-consumption-calculator-uk.html |
| LPG cooking 0.15-0.25 kg/day for a family (about 1 h of burner use) | Derived from 14 kWh/kg and typical 1.5-3 kW burners |

## Power (section 5)

| Claim | Source |
|---|---|
| Irish solar seasonal output per kW: winter about 1.0 kWh/day, summer about 5.05, spring 4.35, autumn 2.0 (Kerry example); December taken as about 0.6, June as about 4.5 | https://profilesolar.com/locations/Ireland/Co-Kerry/ (seasonal averages; monthly extremes estimated from them, and consistent with Volume 2's 100 W panel table) |
| LiFePO4 3,000-6,000+ cycles vs NMC 500-2,000; more resistant to thermal runaway; slight disadvantage charging in the cold | https://www.jackery.com/blogs/knowledge/lifepo4-vs-nmc-which-home-battery-backup-is-right-for-you |
| ESB Networks micro-generation: NC6 notification; up to 25 A single-phase (about 6 kVA) / 16 A three-phase (about 11 kVA) at no charge; registered electrical contractor to Safe Electric standards; inverter to I.S. EN 50549-1; standby use needs a changeover switch; grid-tied systems don't supply during an outage unless designed for standby | https://www.esbnetworks.ie/help-centre/generator-connections/connect-a-micro-generator |

## Health (section 6)

| Claim | Source |
|---|---|
| Irish prescriptions valid up to 12 months from 1 March 2024; pharmacists may extend eligible 6-month prescriptions to 12 | https://www.irishtimes.com/health/2024/02/29/prescriptions-to-be-legally-valid-for-up-to-12-months-under-new-rules ; https://www.irishstatutebook.ie/2024/en/si/0073.html |
| Pharmacist emergency supply up to 5 days | Existing pack `v06.emergency_supply` / `ref.pharmacy_rules` |

## Sanitation (section 7)

| Claim | Source |
|---|---|
| Bucket/elevated toilets with replaceable bags; handwashing station at every sanitation facility; Sphere 50 then 20 people per latrine | https://webarchive.library.unt.edu/web/20121017184534/http://www.cdc.gov/healthywater/emergency/cleaning/sanitation.html |
| Dry-toilet faeces: 1.5-2 years storage at ambient temperature (≤20°C) to eliminate most bacterial pathogens; pH>9 for 6 months; not for crops eaten raw; WHO (1989/2006) based | https://www.lowimpact.org/wp-content/uploads/ESR-factsheet-05.pdf (Sustainable Sanitation Alliance factsheet) |
| 30 m from water sources | Sphere excreta standard (stated in the volume as Sphere; not separately fetched this session) |

## Growing (section 8)

| Claim | Source |
|---|---|
| Earlies planted mid-March to early April (St Patrick's Day), harvest about 14 weeks; maincrop mid-late April, about 18 weeks, usually October; store dark, cool, frost-free | https://giy.ie/blogs/veg-directory/potatoes |
| Kale: sow Feb-Apr (modules Mar-Jun), harvest Aug-Oct and on to mid-spring | https://shop.giy.ie/products/kale01 |
| Other crop months in `v16.grow_calendar` | General Irish/UK sowing calendars (GIY, allotment calendars found in the same searches); treat as approximate |

## Money (section 10)

| Claim | Source |
|---|---|
| MABS helpline 0818 07 2000, Mon-Fri 9am-8pm | https://mabs.ie/contact |
| Additional Needs Payment: assessed by a Community Welfare Officer; available to people not on a social welfare payment, including those working on low income | https://www.gov.ie/en/service/4eb45-additional-needs-payment |
