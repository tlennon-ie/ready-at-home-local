# Image references and provenance (Nov 2026 image pass)

All new figures were generated on the owner's ComfyUI (Fibo2 edit workflow) with `fa-cpr.jpg` as the style reference.
Structure sources are listed below. Nothing from commercial stock was used.

| Image(s) | Structure source | Licence / status |
|---|---|---|
| kn-bowline, kn-eight, kn-reef, kn-sheet, kn-clove, kn-roundturn | Line drawings fm-A8, A4, A5, A6, A15, A3 (cropped finished-knot panels) from US Army field-manual rigging illustrations, already held in `scratch/rah-figs/ref` | US Government work, believed public domain. **Exact source manual and licence not yet verified: confirm before release.** |
| kn-tautline, kn-truckers | Existing Wikimedia Commons photographs by USCG PTC Developer (previously `kn-tautline.jpg`, `kn-truckers.jpg`) | CC BY-SA 4.0. The redrawn images are derivative works: credit and share under CC BY-SA 4.0. Note this is not compatible with the handbook's CC BY-NC 4.0 licence unless these two images are carved out. |
| of-snare | Own sketch built to the owner's spec (noose held up by a thin peg, stop, swivel, wire to stake). Concept cross-checked against Figure 5-5 "Simple snare" and the "Drag noose" text in FM 21-76 Survival Manual (https://dn790002.ca.archive.org/0/items/Fm21-76SurvivalManual/FM21-76_SurvivalManual.pdf, pp. 80-81 of the PDF; found via archive.org search results) | FM 21-76 is a US Army publication (public domain). The FM figure itself was not copied. |
| of-firelay-teepee, of-firelay-logcabin | Own PIL sketches (cone of sticks / alternating crossed layers), restyled | Original work |
| of-fish-gut, of-fish-cook, fa-baby, fa-baby-thrusts, lh-* | Earlier Twill (z-image) renders and ComfyUI edits | Original generated work |

No reference web page was reused for fish-in-foil: search returned only recipe pages (commercial or unclear licence), so the
foil parcel was drawn from the owner's brief.

## Round 2 references (structure-only, restyled; licence not a constraint)

| Image | Reference URL | Use |
|---|---|---|
| of-firelay-teepee, of-firelay-logcabin | https://www.artofmanliness.com/wp-content/uploads/2021/10/Campfire-Lays-1-copy2.jpg | image-1 structure for edit chain (cropped teepee and log-cabin lays) |
| of-snare | https://www.gwct.org.uk/media/707303/snare-components.jpg | wire noose, stop, swivel, anchor layout; scene (hedge, burrow, run, stake) from an edit render |
| of-snare | https://dn790002.ca.archive.org/0/items/Fm21-76SurvivalManual/FM21-76_SurvivalManual.pdf | FM 21-76 simple snare concept (pp. 80-81) |
| lh-ibc | https://www.level.org.nz/fileadmin/downloads/Water_Use/LevelDiagram88.pdf ; JoJo first-flush leaflets (jojo.co.za PDFs) | rainwater and first-flush diverter layout |
| lh-drytoilet | Appropedia, "How to make and use a sawdust toilet" (PDF via ftpmirror.your.org, _wa_How_to_make_and_use_a_sawdust_toilet_ap_en_lp_150910_.pdf), page 2 photo | bucket with wooden seat and lid |
| (not used) | Baja Box composting toilet PDF; Wikimedia Commons "Gilling and gutting Skipjack Tuna (1966)" (crowded factory scene, unusable) | downloaded, rejected |

Disclosure: the final of-snare is a deterministic PIL drawing (noose, stop, swivel, stake tie, peg) laid over an
edit-generated flat scene, with the part layout taken from the GWCT photo. It is the one image in this pass that is not a
pure model render.

## Round 2b references (fish, foil, knots)

| Image | Reference | Use |
|---|---|---|
| of-fish-gut | https://commons.wikimedia.org/wiki/File:Gut_a_Trout.JPG (thumb fetched via the Commons API, thumb.wikimedia.org/.../Gut_a_Trout.JPG) | photo of a hand pressing a trout with the belly cut open; restyled to flat vector, then edited to show innards lifted in one piece |
| of-fish-cook | https://gutenberg.org/cache/epub/62832/pg62832-images.html ("Outdoor Cooking with Reynolds Wrap", Project Gutenberg 62832): images p12a.jpg (foil parcel on embers) and p06a.jpg (fish on foil) | structure for the crimped-edge foil parcel on embers; second panel (split cooked fish with probe) edited from the flat fish render |
| kn-* (all 8) | own earlier renders and the FM line drawings already listed; round 2b passes only removed rope texture | flat colour rope |

Search results used (not downloaded): WebSearch for gutting a fish (playbook.boostly.co.uk, thumbwind.com, saveur.com, campingworld.com, instructables.com) and foil parcel on campfire (outcamp.com.au, rei.com, almanac.com).

## Knots (round 3): code-drawn, no generated images
All eight kn-*.jpg are now deterministic vector drawings (see docs/knots-spec.md). No generative model, photograph or traced outline is in them.
Structures were taken from the public-domain FM 21-76 / Verrill descriptions and checked against: EB1911 figure-of-eight and sheet bend plates (PD),
Wikimedia bowline step diagram and round-turn diagram (structure only), USCG PTC Developer taut-line photographs (CC BY-SA 4.0, structure only).
The earlier CC BY-SA derivative concern for taut-line and trucker's hitch no longer applies.
