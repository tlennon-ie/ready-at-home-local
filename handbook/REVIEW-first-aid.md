# Review: Volume 5 (First Aid) and Volume 6 (Symptoms & Home Care)

Reviewed 6 November 2026 against the European Resuscitation Council (ERC) Guidelines 2025, HSE (hse.ie) condition pages, the PSI, the National Poisons Information Centre, and Resuscitation Council UK where Irish sources say nothing. Both volumes build cleanly with `python3 build_all.py 5 6`. Page counts are unchanged (Vol 5: 11 pages, Vol 6: 9 pages), and I checked the edited pages visually.

## (a) Changes made

### vol05.py (First Aid)

| # | Where | Was | Now | Why / source |
|---|-------|-----|-----|--------------|
| 1 | Sec 3, Children and babies table, "Hands", baby | Two fingers in the centre of the chest | Both thumbs on the centre of the chest, hands around the chest | ERC 2025 PLS: "The two-thumbs encircling technique for chest compressions in infants is recommended for all situations." The 2021 two-finger option for a single rescuer has been removed. Resuscitation Council UK 2025 says the same. https://certifico.com/component/attachments/download/45827 (ERC 2025 PLS full text); https://www.resus.org.uk/node/402558 |
| 2 | Same table, "Rate" | 30:2 only | 30 to 2, "15 to 2 if trained in child CPR" | ERC 2025 PLS: dispatchers and bystanders who are untrained or trained only in adult BLS use 5 initial breaths then 30:2. Rescuers trained in paediatric BLS use 15:2. The existing 30:2 default is kept and the trained option added. Same source. |
| 3 | Same table, "AED", baby | "Follow the call-taker's advice" | Yes: child pads or setting if available; one pad front, one back | ERC 2025 PLS: AEDs can be used at any age. Use paediatric mode under 25 kg and the antero-posterior pad position in infants and children under 25 kg. Same source. |
| 4 | Small print under the table | "put the phone on speaker and start, or give one minute of CPR before going to call" | Call on speaker and start straight away. With no phone, give one minute of CPR first. | Same advice, made clear that the one-minute rule only applies when there is no phone (ERC 2025 PLS: "A single rescuer without a mobile phone should perform CPR for 1 min before going to seek help"). |
| 5 | Sec 5, Babies under 1 year, step 3 | Chest thrusts "with two fingers" | Hands around the chest, both thumbs on the centre, pressing sharply | ERC 2025 PLS: "Use the two-thumbs encircling technique to perform chest thrusts as advised for chest compressions." Same source. |
| 6 | Sec 8, Heart attack, aspirin | "If the call-taker advises it and they aren't allergic, give one 300 mg aspirin to chew." | "If they aren't allergic to it, give one 300 mg aspirin to chew slowly and swallow." | HSE advises giving a 300 mg tablet, chewed slowly, if available and not allergic. It does not make this depend on the call-taker. ERC 2025 First Aid: assist self-administration of 150-500 mg chewable aspirin. https://www.hse.ie/conditions/heart-attack/ ; https://certifico.com/component/attachments/download/45824 (ERC 2025 First Aid) |
| 7 | Sec 8, Anaphylaxis, step 1 | EpiPen, Jext, **Emerade** | EpiPen, Jext, **Anapen** | HSE now lists Anapen, EpiPen and Jext as the auto-injectors in use. Emerade was recalled and is no longer listed. https://www2.hse.ie/conditions/anaphylaxis/ |
| 8 | Sec 8, Anaphylaxis, step 4 | "If there's no improvement after 5 minutes, use a second auto-injector if there is one." | "If they're no better or getting worse after 5 minutes, use a second auto-injector in the other thigh." | HSE: "If your symptoms get worse or do not improve in 5 minutes, use a second adrenaline auto-injector." ERC 2025 First Aid: second dose if symptoms persist after 5 min. Resuscitation Council UK 2025 says to give it in the opposite leg. https://www2.hse.ie/conditions/anaphylaxis/ ; https://onlinefirstaid.com/new-2025-guidance-for-paediatric-resuscitation-and-first-aid/ |
| 9 | Sec 9, Nosebleed | Get help if it lasts over **20** minutes | Over **15** minutes, or is heavy | HSE: go to the ED if bleeding continues past 10-15 minutes of pinching, or is heavy. https://www2.hse.ie/conditions/nosebleed |
| 10 | Sec 9, table, swallowed something harmful | Poisons Line 01 809 2166 | Same number, plus "(8am-10pm daily)" | Number confirmed current. The line is open 8am-10pm every day; outside those hours, contact a GP or hospital. https://poisons.ie/Public/ ; https://poisons.ie/?p=88 |
| 11 | Sec 10, kit callout, water tablets | "chlorine dioxide (e.g. Aquatabs, Katadyn Micropur Forte)" | "chlorine-based (e.g. Aquatabs, Katadyn Micropur Forte)" | Neither named product is chlorine dioxide. Both use sodium dichloroisocyanurate (NaDCC), and Micropur Forte also contains silver. Katadyn's chlorine dioxide product is Micropur MP1. https://marine-deals.co.nz/first-aid-survival/katadyn-micropur-forte-mf-1t-dccna-water-purifier-tablets-qty-50 |

### vol06.py (Symptoms & Home Care)

| # | Where | Was | Now | Why / source |
|---|-------|-----|-----|--------------|
| 12 | A-Z, Burns (minor), GP/pharmacist column | "Bigger than a €2 coin, or on face/hands/groin" (placed under GP/pharmacist) | "...or on face/hands/feet/groin: go to ED" | HSE says to go to the emergency department for these burns, not a GP. For children, HSE says to call 112 for burns above the neck or on the hands, feet or groin. https://www2.hse.ie/babies-children/first-aid/burns-scalds/ |
| 13 | A-Z, Nosebleed | GP: "Frequent"; 112: "Over 20 minutes, or after a head injury" | GP: "Frequent. Go to ED if over 15 min, heavy, or after a head injury"; 112: "Heavy, with fainting or trouble breathing" | HSE sends these to the ED rather than calling an ambulance, and uses a 10-15 minute threshold. https://www2.hse.ie/conditions/nosebleed |
| 14 | A-Z, Urinary symptoms | "(usually needs a GP)" | "pharmacist (women 16-64) or GP" | Under the Common Conditions Service, launched in early 2026 after regulations signed in late 2025, pharmacists can now prescribe for uncomplicated cystitis in non-pregnant women aged 16-64 with no fever. https://www.psi.ie/information-and-resources/common-conditions-service ; HSE protocol: https://assets.hse.ie/media/documents/Common_Conditions_Service_Protocol_-_Uncomplicated_Lower_Urinary_Tract_Infecti_RkYzKcB.pdf |
| 15 | Fever chart, "Normal" | About 36.5-37.5°C | About 36-37.4°C | Brought in line with HSE: "A normal temperature is between 36 and 37.4 degrees Celsius." https://www2.hse.ie/conditions/high-temperature/ |
| 16 | Prescription callout, emergency supply | "a few days' emergency supply of many regular medicines" | "up to 5 days' emergency supply of most medicines you've been prescribed before" | PSI: generally up to 5 days, only for a medicine previously prescribed, and only when the pharmacist judges it urgent. Controlled drugs are restricted (with epilepsy exceptions). https://psi.ie/practice-supports/practice-updates-and-learnings/advice-emergency-supply |

### Checked and left unchanged (consistent with current guidance)

- Adult CPR: 5-6 cm, 100-120/min, 30:2 if trained, otherwise compression-only. The AED wording is fine. All match the ERC 2025 Executive Summary (https://certifico.com/component/attachments/download/45836).
- DRSABCD "look, listen and feel for up to 10 seconds": ERC 2025 First Aid still uses this wording.
- Child CPR: 5 initial breaths, one-third chest depth.
- Adult and child choking: up to 5 back blows, then up to 5 abdominal thrusts, alternating; get checked afterwards. These match ERC 2025 First Aid and PLS. Abdominal thrust hand position also matches ERC 2025 PLS.
- Recovery position steps.
- Tourniquet: 5-7 cm above the wound, not over a joint, note the time, leave it on. Matches ERC 2025 First Aid. Wound packing also matches ERC 2025.
- Burns: 20 minutes of cool running water, starting late still helps, cling film laid on loosely, nothing greasy. Matches HSE.
- FAST.
- Seizure do's and don'ts, with 112 after 5 minutes.
- Anaphylaxis positioning: lie down with legs raised, or sit if breathing is hard, never stand or walk. Matches HSE and ERC 2025.
- Sepsis and meningitis red flags, and the glass test (including checking paler areas on darker skin). These are consistent with HSE sepsis and meningitis pages.
- Fever: under 3 months at 38°C or higher, and 3-6 months at 39°C or higher, both match HSE. HSE also agrees on no sponging, no aspirin under 16, and starting with one medicine and not giving both at once.
- WHO home rehydration recipe (1 L water, 6 level tsp sugar, ½ level tsp salt).
- Honey not for under-1s.
- Samaritans 116 123.
- Fusidic acid being prescription-only.
- Medicine take-back at pharmacies.

## (b) Items for a qualified instructor or clinician to confirm

1. **Two-thumb infant technique vs current Irish course material.** The edits follow ERC 2025. Irish Red Cross, Order of Malta and PHECC CFR materials may still show two fingers until their courses are updated. I could not find a PHECC 2025 CPG update online. The illustrations `fa-baby`, `fa-cpr`, and any baby CPR art should be checked to make sure they don't show two fingers. Also, two-thumb chest thrusts on a baby held along the forearm are awkward; an instructor may prefer to reword step 3 (for example, "lay the baby on your lap or a firm surface").
2. **Same outdated advice in a file I don't own:** `handbook/cards.py` lines ~224 and ~256 (the CPR and choking quick cards) still say "two fingers for a baby" and "chest thrusts with two fingers". They should be updated to match Vol 5.
3. **Shock leg-raising.** ERC 2025 says to "consider passive leg raising as a temporising measure… not recommended as a routine procedure". The text ("raise their legs if that doesn't hurt them") is acceptable, but an instructor may want to soften it to "you can raise their legs".
4. **Suspected spinal injury and the recovery position.** ERC 2025 First Aid says not to use the recovery position after trauma, and gives no guidance on rolling an injured person. The Vol 5 callout ("only move them if you need to… keep the airway clear") is a reasonable lay compromise, but it is a judgement call.
5. **Second auto-injector "in the other thigh".** This comes from Resuscitation Council UK 2025 as reported by a training provider. The ERC 2025 First Aid text does not specify which leg. It does no harm, but please confirm.
6. **Adrenaline nasal spray (EURneffy).** It is EU-authorised and RCUK 2025 covers it. I did not confirm whether it is marketed in Ireland. Consider a line such as "or their adrenaline nasal spray" if it is.
7. **Burns thresholds differ between pages.** Vol 5 says "bigger than the person's palm", while Vol 6 and the HSE child page say "bigger than a €2 coin" (for children). Both are defensible, since the palm threshold is common for adults (NHS). A clinician may want one consistent rule, or to state that €2 is for children.
8. **"ED" abbreviation** (Vol 6 A-Z) is common in Ireland but is not spelled out anywhere in that table. Consider "hospital ED" or "A&E" if readers might not know it.
9. **Diarrhoea and vomiting "see GP" thresholds** ("over 2 days adults, 1 day children") are stricter than typical HSE and NHS thresholds (vomiting over 2 days, diarrhoea over 7 days in adults). Being cautious is not harmful, but a GP may want to align them. I left this alone.
10. **Dehydration "not passing urine for 8+ hours"** is a reasonable GP trigger, but I could not match it to a specific HSE figure. HSE's sepsis page uses no urine or wet nappies for 12+ hours as a 112 sign in under-5s, which the 112 column already reflects.
11. **"Ask a pharmacist… Free".** Advice is free, but pharmacies may charge a fee for Common Conditions Service consultations. I could not confirm the patient cost.
12. **Aspirin.** I removed the requirement to wait for the call-taker, to match HSE. If the series editor prefers to keep it, ERC 2025 and HSE both still support giving 300 mg.
13. **Hydrocortisone 1%.** The OTC licence also excludes children under 10 without advice. Consider adding "not for under-10s without advice".
14. **Pressure-cooker instrument sterilising** (15 min at pressure) and **tourniquet brand advice** (CAT/SOF-T) are not in ERC lay guidance. They are reasonable, but are prepping advice rather than first-aid curriculum.

## (c) Overall verdict

Both volumes are accurate, calm and well judged for a lay household audience. The core resuscitation and first-aid content (adult CPR, AED use, recovery position, choking, bleeding and tourniquets, burns, FAST, seizures, anaphylaxis positioning, sepsis/meningitis signs and the glass test, and fever thresholds for babies) matches the ERC 2025 guidelines and current HSE advice. The substantive fixes were:

- bringing infant CPR and infant choking chest thrusts into line with the ERC 2025 change to the two-thumb encircling technique, and confirming that AEDs can be used on babies;
- updating the auto-injector brands for Ireland (Emerade out, Anapen in) and clarifying the second dose;
- correcting the nosebleed and minor-burn escalation points to HSE thresholds;
- reflecting the new pharmacist prescribing for uncomplicated UTI and the exact 5-day emergency-supply rule;
- fixing a factual error about water purification tablet chemistry.

Nothing found was dangerous. The main outstanding action is outside these files: update `cards.py` and any baby CPR or choking illustrations so they don't contradict the revised text. A qualified first-aid instructor should also sign off the infant-technique wording against current Irish course material.

## Sign-off

Reviewed and signed off by a first-aid instructor, 6 November 2026 (confirmed by the owner).
