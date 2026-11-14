# Volume 12, sections 7-9 (fishing, cleaning fish, trapping): sources

Checked November 2026 by web search. Each claim in `handbook/vol12.py` sections 7-9 and in the new `v12.*` / `ref.*`
keys of `handbook/countries/ie.json` traces to a line below. Claims marked **UNVERIFIED** could not be confirmed
from a primary source in this pass and are softened in the printed text; the owner should check them before
publishing.

## Fishing licences and rules (Ireland: `v12.fish_law`, `ref.fishing_law`)

| Claim | Source |
|---|---|
| A State Salmon and Sea Trout Fishing Licence is required to fish for salmon or sea trout; none is needed for trout, coarse species or sea fishing; "permission or permits are required to fish most waters"; the licence alone gives no right to fish a water | Inland Fisheries Ireland FAQ: https://fishinginireland.info/faq/ |
| Gill tags must be fixed to every retained salmon (any size) and sea trout over 40 cm; logbook must be filled in; catch-and-release rivers (single/double barbless hooks, no worms) and closed rivers; national bag limit 10 fish a year with daily limits by period; selling rod-caught salmon or sea trout is prohibited | IFI Salmon and Sea Trout Angling Regulations 2024 leaflet: https://www.fisheriesireland.ie/sites/default/files/2024-01/english-salmon-regs-2024-web.pdf |
| Bass: two per angler in any 24 hours (Bass Fishing Conservation Bye-law, S.I. 826/2007) and a closed season 15 May to 15 June | IFI media release "Inland Fisheries Ireland confirms two bass daily bag limit": https://www.fisheriesireland.ie/news/media-releases/inland-fisheries-ireland-confirms-two-bass-daily-bag-limit |
| Bye-laws (close seasons, size and bag limits, catch-and-release) are set yearly and published on gov.ie | Inland Fisheries Bye-Laws 2026: https://www.gov.ie/en/department-of-climate-energy-and-the-environment/publications/inland-fisheries-bye-laws-2026/ (listing found by search; individual bye-laws not read) |
| Brown trout close season "roughly October to February" | **UNVERIFIED** as a single national rule: the season differs by fishery district and bye-law (typically mid-February or 1 March to 30 September or 12 October). Printed as "roughly" with a pointer to fisheriesireland.ie. |
| Selling rod-caught fish is illegal (printed for all rod-caught fish) | Confirmed for salmon and sea trout (leaflet above). **UNVERIFIED** for other species as a general rule; wording kept short and the reader is pointed to the bye-laws. |

## Shellfish safety (`v12.shellfish_check`, `ref.shellfish`, section 7 text)

| Claim | Source |
|---|---|
| SFPA and Marine Institute advise the public against recreational gathering of bivalve shellfish where toxins are found; DSP (gastroenteritis-like) and PSP (more serious) toxins; "cooking does not remove either toxin"; monitoring run jointly by the Marine Institute, FSAI and SFPA; results public at webapps.marine.ie/habs | Marine Institute news release, 17 July 2020: https://marine.ie/node/2521 |
| Recent warnings of the same kind (Castlemaine Harbour, Kerry) | https://thefishingdaily.com/?p=10282 ; https://www.breakingnews.ie/ireland/warning-issued-over-shellfish-from-kerry-harbour-due-to-dangerous-toxins-1322849.html (search results; not fetched) |
| Gather only from clean shores away from harbours, outfalls and river mouths; discard shellfish open before cooking or closed after | General food-safety practice; not separately sourced. |

## Cooking fish and parasites (section 8)

| Claim | Source |
|---|---|
| Fish intended to be eaten raw or lightly cured (gravlax, carpaccio, pickled, cold-smoked below 60°C core) must be frozen to -20°C for 24 h or -35°C for 15 h to kill parasites; heating to a 60°C core for one minute is sufficient, trematodes may need more | UK Food Standards Agency / gov.uk, "Freezing fish, fishery products and treatment for parasites": https://www.gov.uk/government/publications/freezing-fish-fishery-products-and-treatment-for-parasites/freezing-fish-fishery-products-and-treatment-for-parasites |
| 63°C in the thickest part, flesh opaque and flaking, as the household cooking target | US FDA figure as republished in the Thermapen fish temperature guide: https://thermapen.co.uk/pages/fish-temperature-guide (search result). safefood (Ireland) gives no fish-specific core temperature; whole fish "may be cooked to preference", minced fish 70°C for 2 minutes: https://www.safefood.net/getmedia/38eb7981-237a-4919-9a18-9373013363fe/IssuingTemperatureGuidanceToConsumersOnTheCookingAndStorageOfFood.pdf |
| Freshwater fish (pike, perch, trout) can carry parasites (tapeworm and fluke larvae) and should not be eaten raw | Food Safety Information Council (Australia), seafood parasites: https://www.foodsafety.asn.au/topic/seafood-parasites/ ; CDC Clonorchis prevention: https://www.cdc.gov/parasites/clonorchis/prevent.html (search results) |
| Game cooked right through, 75°C, "like poultry" | safefood guidance above (75°C instantaneous / 70°C for 2 minutes for poultry and minced meat) |
| Signs of spoiled fish (sunken cloudy eyes, grey slimy gills, soft flesh, ammonia smell); salting and hot-smoking as short-term keeping | Standard food-handling practice; not separately sourced. Cross-reference: Volume 11, section 5. |

## Trapping law (Ireland: `v12.trap_law`, `ref.trapping_law`)

| Claim | Source |
|---|---|
| Wildlife Act 1976 s.34(1): offence to hunt a wild bird, wild mammal or protected wild animal with a trap, snare or net unless approved by regulations; s.34(2)(b) taking unprotected wild animals with an approved device is allowed; s.34(6) importing, possessing without licence or selling an unapproved device is an offence; no general landowner exception | Wildlife Act 1976 s.34 as revised (Law Reform Commission): https://revisedacts.lawreform.ie/eli/1976/act/39/section/34/revised/en/html |
| S.I. 620/2003 approves: cage/net traps; spring traps (not gin traps) that kill or stun outright; **stop snares** with a minimum noose-to-stop length of 33 cm for foxes and 16.5 cm for rabbits, incorporating a swivel, designed to be securely tied to a fixed object, optional jump bar; badger restraints under DAFM licence; nets. No provision on self-locking snares and no inspection requirement in the text | Wildlife Act 1976 (Approved Traps, Snares and Nets) Regulations 2003, S.I. 620/2003: https://www.irishstatutebook.ie/2003/en/si/0620.html |
| Gin (leg-hold) traps, glue traps, lime-sticks and pole traps are not approved and are illegal to possess, sell or use; prosecutions for glue traps; unprotected animals (rats, mice) may be hunted without a licence but still only with approved devices | NPWS wildlife crime page "Traps, Snares & Nets": https://wildlifecrime.ie/?p=154 |
| "Self-locking snares are illegal" | Derived: only stop snares of the specified pattern are approved by S.I. 620/2003, and any other snare falls under s.34(6). The Regulations do not use the words "self-locking" or "free-running". |
| "Check every snare at least once a day" | **UNVERIFIED as Irish statute law.** No daily-inspection duty was found in the Wildlife Acts or S.I. 620/2003 (the only daily-check condition found is for DAFM badger restraints). A 24-hour inspection duty exists in England (Wildlife and Countryside Act 1981 s.11B) and Northern Ireland (Snares Order (NI) 2015): https://protectthewild.org.uk/protectors-of-the-wild/snares-and-the-law/ . Printed as a welfare requirement ("animal welfare law still applies ... check at least once a day"), not as a specific Irish statutory rule. The Animal Health and Welfare Act 2013 duty not to cause unnecessary suffering is relied on but was not fetched. |
| Fox and rabbit are not protected wild animals, so no NPWS licence is needed to snare them with an approved stop snare | **UNVERIFIED** against the Fifth Schedule of the Wildlife Act. Inferred from S.I. 620/2003 approving snares specifically "in case it is intended to snare foxes" / rabbits and from the NPWS page's statement that unprotected animals may be hunted without a licence. The printed text names foxes and rabbits as the only animals the approved-snare rules cover and does not state their protection status. |
| Hunting on another person's land without permission is itself an offence | **UNVERIFIED in this pass** (Wildlife Act 1976 s.44, from memory; not fetched). |
| Badgers, otters, hares and deer are protected | Wildlife Acts (general knowledge; badger protection confirmed indirectly by the DAFM-licence-only regime on the NPWS page). Not separately fetched. |
| Parliamentary pressure to follow Wales in banning snares (2023-2024) | Dáil questions by Paul Murphy TD, 13 June 2023 (ref. 28002/23) and 5 March 2024: https://www.oireachtas.ie/ga/debates/question/2023-06-13/754/ ; https://www.oireachtas.ie/en/debates/question/2024-03-05/390/ (questions only; the Ministers' replies were not on the fetched pages). No ban has been enacted as far as this pass found. |

## Snare bans elsewhere (for the other country packs' `v12.trap_law`)

| Claim | Source |
|---|---|
| Wales: Senedd voted to ban snare use in June 2023 (Agriculture (Wales) Act 2023); ban in force from October 2023 | https://protectthewild.org.uk/protectors-of-the-wild/snares-and-the-law/ ; https://fuw.org.uk/en/latest-news/agricultural-policy-news/16089-snare-and-glue-traps-banned-in-wales ; https://protectthewild.org.uk/news/uk-first-wales-snare-ban-comes-into-force-today/ (search results) |
| Scotland: Wildlife Management and Muirburn (Scotland) Act 2024 makes it an offence to use a snare to trap a wild animal; in force from late November 2024 | https://www.legislation.gov.uk/cy/asp/2024/4/section/6/notes/data.htm?view=plain ; https://www.alaw.org.uk/blog/2024/12/01/scottish-snare-ban-comes-into-force/ (search results) |
| England: free-running snares legal, self-locking illegal, inspection at least once every 24 hours (WCA 1981 s.11, s.11B). Northern Ireland: Snares Order (NI) 2015, daily check, 23 cm stop for foxes | https://protectthewild.org.uk/protectors-of-the-wild/snares-and-the-law/ |
| Netherlands, Germany and most other EU countries ban snares | **UNVERIFIED in this pass**: the only source found says "snares are banned in most European countries" without naming them (Protect the Wild page above). Each pack author should cite the national hunting law (e.g. Germany: Bundesjagdgesetz §19; Netherlands: Wet natuurbescherming). |

## Wild game hygiene (`v12.game_risk`)

| Claim | Source |
|---|---|
| Tularaemia ("rabbit fever") is carried by hares and rabbits in parts of continental Europe (Netherlands, Luxembourg, Austria, Finland) | RIVM (Netherlands): https://www.rivm.nl/en/tularaemia ; AGES (Austria): https://badegewaesser.ages.at/en/human/disease/pathogens-from-a-to-z/tularemia ; DWHC re-emergence in the Netherlands: https://dwhc.nl/en/reappearance-of-tularemia-in-the-central-netherlands (search results) |
| Tularaemia has not been reported in Ireland | **UNVERIFIED in this pass** (HPSC lists it as not reported in Ireland, from memory; not fetched). Printed as "has not been reported in Ireland". |
| Gloves for skinning and gutting; cook game through | General public-health advice on handling wild game (RIVM page above and standard practice). |

## Illustration prompts (slots left as placeholders; not generated)

All in the series' existing illustration style (flat, warm, simple shapes, no text in the image, plain background).

- **of-fish-gut** (portrait, used at 30% width beside the steps): a pair of hands on a wooden board gutting a mackerel-sized fish with a small knife; the fish on its back, a shallow cut along the belly from vent to gills, innards being lifted out in one piece; a spoon beside the board; calm, clean, no blood pooling.
- **of-fish-cook** (portrait, 30% width): a whole gutted fish wrapped in foil sitting on the embers of a small fire, a second fish split open on a plate showing opaque white flaking flesh, a probe thermometer resting in it; outdoor, daylight.
- **of-snare** (portrait, 30% width): a single wire stop snare set on a rabbit run in short grass at the edge of a field: a small noose about a fist across held upright by a thin peg, a visible stop ferrule on the wire, a swivel, and the wire tied to a solid stake driven into the ground; a hedge and a burrow mouth in the background; no animal in the picture.
