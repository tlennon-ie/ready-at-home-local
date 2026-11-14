# Credits and references

Ready at Home stands on a lot of free work. This page credits it, links to the projects the handbooks point people
to, and is honest about which parts have their own licences.

## Author

Written, designed and maintained by **Thomas Lennon**, Co. Mayo, Ireland: <https://readyathome.info>.
The handbook is independent and unofficial. It is not produced by, or endorsed by, any government, civil-protection
agency or emergency service. It is meant to sit **alongside** official household emergency leaflets, not replace them.

## Official sources the handbooks point to

Each country edition names its own official sources in `handbook/countries/<cc>.json` (keys `ref.*`) and in
`docs/countries/<cc>.md` (research notes with links). Examples used in the editions include the national civil-protection
agency, health service, weather service, electricity, gas and water operators, and the government's own household
emergency booklet. The handbook links to them; it does not copy them.

## Projects the handbooks quote or recommend (offline media and tools)

These are listed in the app's Library and in Volume 14. Ready at Home does not host or redistribute their files:
the links go to each project's official site or store. **Please support them directly**, and check each project's own
licence before sharing copies.

Highlights worth a star or a donation:

- [Kiwix](https://kiwix.org) and its ZIM library (Wikipedia, Wikibooks, Project Gutenberg, iFixit, medical references)
- [Project NOMAD](https://github.com/crosstalk-solutions/project-nomad): offline knowledge server
- [Internet-in-a-Box / IIAB](https://github.com/iiab/iiab): offline library on a Raspberry Pi
- [Organic Maps](https://organicmaps.app) and [OsmAnd](https://osmand.net): offline maps, built on [OpenStreetMap](https://www.openstreetmap.org) data (© OpenStreetMap contributors, ODbL)
- [PocketPal AI](https://github.com/a-ghorbani/pocketpal-ai) and [Google AI Edge Gallery](https://github.com/google-ai-edge/gallery): AI on your phone, offline
- [Ollama](https://ollama.com) and [LM Studio](https://lmstudio.ai): AI on your computer, offline
- [Meshtastic](https://meshtastic.org): off-grid text messaging over LoRa radio (Volume 9)
- [Project Gutenberg](https://www.gutenberg.org), [Standard Ebooks](https://standardebooks.org), [eBible.org](https://ebible.org), [Tanzil](https://tanzil.net), [Sefaria](https://www.sefaria.org): free books and faith texts
- [Musopen](https://musopen.org), [Free Music Archive](https://freemusicarchive.org): free music
- [IFRC First Aid](https://www.ifrc.org) and the [British Red Cross](https://www.redcross.org.uk) first-aid apps

The complete, always-current table is below. It is generated from `site/data/catalog.json` by
`python scripts/gen_credits.py`, so it matches what the app shows.

<!-- AUTO:library:start -->

### Medical & first aid

| Project | Licence | Source |
|---|---|---|
| First Aid (IFRC / Red Cross) | Free (no ads) | [Google Play](https://play.google.com/store/apps/details?id=com.cube.gdpc.fa) · [App Store](https://apps.apple.com/ie/app/first-aid-ifrc/id1312876691) |
| First aid by British Red Cross | Free | [Google Play](https://play.google.com/store/apps/details?id=com.cube.rca) · [App Store (UK)](https://apps.apple.com/gb/app/first-aid-by-british-red-cross/id483408666) · [Website](https://www.redcross.org.uk/first-aid/first-aid-apps) |
| Baby and child first aid (British Red Cross) | Free | [Google Play](https://play.google.com/store/apps/details?id=com.cube.rca.bcfa) · [App Store](https://apps.apple.com/ie/app/baby-and-child-first-aid/id646471621) |
| MDWiki (formerly WikiMed) | CC BY-SA | [Download maxi, text and images (about 2.3 GB)](https://download.kiwix.org/zim/mdwiki_en_all_maxi.zim) · [Download full, with videos (about 10.8 GB)](https://download.kiwix.org/zim/mdwiki_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=mdwiki) |
| Wikipedia: Medicine | CC BY-SA | [Download nopic, text only (about 1.0 GB)](https://download.kiwix.org/zim/wikipedia_en_medicine_nopic.zim) · [Download maxi, with images (about 1.9 GB)](https://download.kiwix.org/zim/wikipedia_en_medicine_maxi.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=wikimed) |
| MedlinePlus | Public domain (US Government) | [Download (about 1.9 GB)](https://download.kiwix.org/zim/medlineplus.gov_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=medlineplus) |
| NHS Medicines A to Z | Open Government Licence | [Download (about 17 MB)](https://download.kiwix.org/zim/nhs.uk_en_medicines.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=nhs) |
| Medical Library (zimgit) | Mixed open licences | [Download (about 70 MB)](https://download.kiwix.org/zim/zimgit-medicine_en.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=medical%20library) |
| Military Medicine | Public domain (US Government) | [Download (about 65 MB)](https://download.kiwix.org/zim/irp.fas.org_en_military-medicine.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=military%20medicine) |
| Where There Is No Doctor (Hesperian) | Free to download for personal use (Hesperian asks you to link to its page, not copy files) | [Download page](https://languages.hesperian.org/pages/en/pdf.html) · [Buy the book](https://store.hesperian.org/products/where-there-is-no-doctor) |
| LibreTexts Medicine | CC BY-NC-SA and others | [Download (about 1.2 GB)](https://download.kiwix.org/zim/libretexts.org_en_med.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=medicine%20libretexts) |
| WikiVet | CC BY-SA | [Download (about 57 MB)](https://download.kiwix.org/zim/other/wikivet.net_en_all_maxi_2026-07a.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=wikivet) |

### Emergencies, survival & repair

| Project | Licence | Source |
|---|---|---|
| Be Emergency Ready booklet (Government of Ireland) | Irish Government (free to read and share) | [Website](https://www.gov.ie/en/office-of-emergency-planning/campaigns/be-emergency-ready/) · [Booklet PDF (English, accessible)](https://assets.gov.ie/static/documents/749e8ee7/JAV16262_OEP_Preparedness_Campaign_Accessible_EN_V4_Web.pdf) · [Checklist PDF](https://assets.gov.ie/static/documents/cbe65d91/JAV16262_OEP_Preparedness_Campaign_Checklist_EN.pdf) |
| iFixit repair guides | CC BY-NC-SA | [Download (about 3.6 GB)](https://download.kiwix.org/zim/ifixit_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=ifixit) |
| Home Improvement Q&A | CC BY-SA | [Download (about 2.1 GB)](https://download.kiwix.org/zim/diy.stackexchange.com_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=home%20improvement) |
| Practical guides: water, food, knots, post-disaster | Mixed open licences | [Download water (about 21 MB)](https://download.kiwix.org/zim/zimgit-water_en.zim) · [Download food preparation (about 98 MB)](https://download.kiwix.org/zim/zimgit-food-preparation_en.zim) · [Download knots (about 28 MB)](https://download.kiwix.org/zim/zimgit-knots_en.zim) |
| Appropedia | CC BY-SA | [Download (about 582 MB)](https://download.kiwix.org/zim/appropedia_en_all_maxi.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=appropedia) |
| Learning Self-Reliance | Creator-permitted | [Download (about 4.0 GB)](https://download.kiwix.org/zim/lrnselfreliance_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=self-reliance) |
| Canadian Prepper video collections | Creator-permitted | [Download winter prepping (about 1.3 GB)](https://download.kiwix.org/zim/canadian-prepper_en_winterprepping.zim) · [Download prepping food (about 2.2 GB)](https://download.kiwix.org/zim/canadian-prepper_en_preppingfood.zim) · [Download bug-out roll (about 879 MB)](https://download.kiwix.org/zim/canadian-prepper_en_bugoutroll.zim) |
| Gardening, Cooking & Outdoors Q&A | CC BY-SA | [Download gardening (about 933 MB)](https://download.kiwix.org/zim/gardening.stackexchange.com_en_all.zim) · [Download cooking (about 238 MB)](https://download.kiwix.org/zim/cooking.stackexchange.com_en_all.zim) · [Download outdoors (about 142 MB)](https://download.kiwix.org/zim/outdoors.stackexchange.com_en_all.zim) |
| FEMA 'Are You Ready?' guide | Public domain (US Government) | [Download page](https://www.ready.gov/publications) |

### Education & reference

| Project | Licence | Source |
|---|---|---|
| Wikipedia: top articles | CC BY-SA | [Download mini, article intros (about 297 MB)](https://download.kiwix.org/zim/wikipedia_en_top_mini.zim) · [Download nopic, full text (about 2.7 GB)](https://download.kiwix.org/zim/wikipedia_en_top_nopic.zim) · [Download maxi, with images (about 7.0 GB)](https://download.kiwix.org/zim/wikipedia_en_top_maxi.zim) |
| Wikipedia (all of English) | CC BY-SA | [Download nopic, full text (about 53 GB)](https://download.kiwix.org/zim/wikipedia_en_all_nopic.zim) · [Download maxi, with images (about 127 GB)](https://download.kiwix.org/zim/wikipedia_en_all_maxi.zim) · [Download mini, article intros (about 14.4 GB)](https://download.kiwix.org/zim/wikipedia_en_all_mini.zim) |
| Khan Academy & other courses (Kolibri) | CC BY-NC-SA (Khan Academy); others vary | [Google Play](https://play.google.com/store/apps/details?id=org.learningequality.Kolibri) · [Windows installer](https://learningequality.org/r/kolibri-windows-setup-latest) · [Mac installer](https://learningequality.org/r/kolibri-mac-latest) |
| PhET simulations | CC BY | [Download (about 109 MB)](https://download.kiwix.org/zim/phet_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=phet) |
| Crash Course videos | CC BY-NC-ND | [Download (about 23 GB)](https://download.kiwix.org/zim/crashcourse_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=crashcourse) |
| Wikibooks | CC BY-SA | [Download nopic, text only (about 3.5 GB)](https://download.kiwix.org/zim/wikibooks_en_all_nopic.zim) · [Download maxi, with images (about 4.7 GB)](https://download.kiwix.org/zim/wikibooks_en_all_maxi.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=wikibooks) |
| Wiktionary | CC BY-SA | [Download nopic (about 9.2 GB)](https://download.kiwix.org/zim/wiktionary_en_all_nopic.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=wiktionary) |
| Wikivoyage | CC BY-SA | [Download Europe nopic (about 84 MB)](https://download.kiwix.org/zim/wikivoyage_en_europe_nopic.zim) · [Download Europe maxi (about 385 MB)](https://download.kiwix.org/zim/wikivoyage_en_europe_maxi.zim) · [Download whole world nopic (about 272 MB)](https://download.kiwix.org/zim/wikivoyage_en_all_nopic.zim) |
| The World Factbook | Public domain (US Government) | [Download (about 407 MB)](https://download.kiwix.org/zim/theworldfactbook_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=factbook) |
| TED talks | CC BY-NC-ND | [Download TED kids collection (about 4.0 GB)](https://download.kiwix.org/zim/ted_mul_kids.zim) · [Download TED-Ed collection (about 6.4 GB)](https://download.kiwix.org/zim/ted_mul_ted-ed.zim) · [Download all TED talks (about 91 GB)](https://download.kiwix.org/zim/ted_mul_all.zim) |
| OpenStax textbooks | CC BY | [Website](https://openstax.org/subjects) |

### Books & audiobooks

| Project | Licence | Source |
|---|---|---|
| Project Gutenberg | Public domain in the US; check for Ireland/EU (life + 70 years) | [Website](https://www.gutenberg.org/) · [Download whole library for Kiwix (about 221 GB)](https://download.kiwix.org/zim/gutenberg_en_all.zim) · [Browse in Kiwix library](https://browse.library.kiwix.org/#lang=eng&q=gutenberg) |
| Standard Ebooks | CC0 (public domain) | [Website](https://standardebooks.org/) |
| LibriVox audiobooks | Public domain | [Website](https://librivox.org/) |
| Internet Archive | Check each item | [Website](https://archive.org/) |

### Faith & sacred texts

| Project | Licence | Source |
|---|---|---|
| World English Bible | Public domain ('World English Bible' is a trademark: don't use the name for altered text) | [Download page](https://ebible.org/find/details.php?id=eng-web) · [EPUB](https://eBible.org/epub/eng-web.epub) |
| King James Version | Public domain in Ireland (Crown copyright applies only in the UK) | [Download page](https://ebible.org/find/details.php?id=eng-kjv2006) |
| Douay-Rheims Bible | Public domain | [Download page](https://ebible.org/find/details.php?id=engDRA) |
| Bibles in other languages | Varies, mostly open | [Download page](https://ebible.org/download.php) |
| YouVersion Bible App | Free app; each translation has its own licence | [Google Play](https://play.google.com/store/apps/details?id=com.sirma.mobile.bible.android) · [App Store](https://apps.apple.com/ie/app/bible/id282935706) |
| The Quran (Tanzil) | Text may be copied verbatim with credit to Tanzil (no changes); translations vary | [Download page](https://tanzil.net/download/) · [Translations](https://tanzil.net/trans/) |
| Quran.com app | Free | [Google Play](https://play.google.com/store/apps/details?id=com.quran.labs.androidquran) · [App Store](https://apps.apple.com/ie/app/quran-by-quran-com-%D9%82%D8%B1%D8%A2%D9%86/id1118663303) · [Website](https://quran.com/apps) |
| Sefaria | Mostly CC / public domain | [Google Play](https://play.google.com/store/apps/details?id=org.sefaria.sefaria) · [App Store](https://apps.apple.com/ie/app/sefaria-jewish-texts-library/id1163273965) · [Website](https://www.sefaria.org/) |
| Bhagavad Gita, Dhammapada, Tao Te Ching & more | Public domain (older translations) | [Gutenberg search](https://www.gutenberg.org/ebooks/search/?query=bhagavad+gita) |

### Free music & audio

| Project | Licence | Source |
|---|---|---|
| Musopen | Public domain / CC | [Website](https://musopen.org/) |
| Free Music Archive | Creative Commons (check each track) | [Website](https://freemusicarchive.org/) |
| Incompetech | CC BY | [Website](https://incompetech.com/music/) |
| Live Music Archive | Band-permitted (non-commercial) | [Website](https://archive.org/details/etree) |

### Offline maps

| Project | Licence | Source |
|---|---|---|
| Organic Maps | Open source (Apache 2.0) | [Google Play](https://play.google.com/store/apps/details?id=app.organicmaps) · [App Store](https://apps.apple.com/ie/app/organic-maps-offline-map-gps/id1567437057) · [F-Droid](https://f-droid.org/packages/app.organicmaps/) |
| OsmAnd | Open source (GPL); paid extras | [Google Play](https://play.google.com/store/apps/details?id=net.osmand) · [App Store](https://apps.apple.com/ie/app/osmand-maps-travel-navigate/id934850257) · [Web map (browser)](https://osmand.net/map/) |
| Google Maps offline areas | Free (Google terms) | [Help page (Android)](https://support.google.com/maps/answer/6291838?hl=en&co=GENIE.Platform%3DAndroid) · [Help page (iPhone and iPad)](https://support.google.com/maps/answer/6291838?hl=en&co=GENIE.Platform%3DiOS) |
| Paper maps: Tailte Éireann Discovery Series | Copyright Tailte Éireann (buy) | [Shop](https://store.tailte.ie/paper-products/discovery-and-discoverer.html) · [Website](https://tailte.ie/map-shop/tourist-leisure-maps/) |
| OpenStreetMap data: Geofabrik & Protomaps (advanced) | ODbL (OpenStreetMap) | [Geofabrik](https://download.geofabrik.de/europe/ireland-and-northern-ireland.html) · [Protomaps](https://maps.protomaps.com/builds/) |

### Local AI

| Project | Licence | Source |
|---|---|---|
| PocketPal AI | Open source (MIT); optional paid extras | [Google Play](https://play.google.com/store/apps/details?id=com.pocketpalai) · [App Store](https://apps.apple.com/ie/app/pocketpal-ai/id6502579498) · [Website](https://github.com/a-ghorbani/pocketpal-ai) |
| Google AI Edge Gallery | Open source (Apache 2.0) | [Google Play](https://play.google.com/store/apps/details?id=com.google.ai.edge.gallery) · [App Store](https://apps.apple.com/ie/app/google-ai-edge-gallery/id6749645337) · [APK (no Play Store)](https://github.com/google-ai-edge/gallery/releases/latest/) |
| Ollama | Open source (MIT) | [Windows](https://ollama.com/download/windows) · [Mac](https://ollama.com/download/mac) · [Linux](https://ollama.com/download/linux) |
| LM Studio | Free (closed source) | [Windows (about 630 MB)](https://lmstudio.ai/download/latest/win32/x64) · [Mac, Apple Silicon (about 570 MB)](https://lmstudio.ai/download/latest/darwin/arm64) · [Linux AppImage (about 1 GB)](https://lmstudio.ai/download/latest/linux/x64) |

### Apps & servers

| Project | Licence | Source |
|---|---|---|
| Kiwix | Open source (GPL) | [Google Play](https://play.google.com/store/apps/details?id=org.kiwix.kiwixmobile) · [App Store](https://apps.apple.com/ie/app/kiwix/id997079563) · [Android APK (no Play Store, about 236 MB)](https://download.kiwix.org/release/kiwix-android/org.kiwix.kiwixmobile.standalone.apk) |
| Kiwix-serve | Open source (GPL) | [Windows (zip)](https://download.kiwix.org/release/kiwix-tools/kiwix-tools_win-i686.zip) · [Mac (Apple Silicon)](https://download.kiwix.org/release/kiwix-tools/kiwix-tools_macos-arm64.tar.gz) · [Linux (64-bit PC)](https://download.kiwix.org/release/kiwix-tools/kiwix-tools_linux-x86_64.tar.gz) |
| VLC | Open source (GPL) | [Google Play](https://play.google.com/store/apps/details?id=org.videolan.vlc) · [App Store](https://apps.apple.com/ie/app/vlc-media-player/id650377962) · [Windows](https://www.videolan.org/vlc/download-windows.html) |
| Kolibri | Open source (MIT) | [Google Play](https://play.google.com/store/apps/details?id=org.learningequality.Kolibri) · [Windows installer](https://learningequality.org/r/kolibri-windows-setup-latest) · [Mac installer](https://learningequality.org/r/kolibri-mac-latest) |
| Project NOMAD | Open source (Apache 2.0) | [Website](https://github.com/crosstalk-solutions/project-nomad) |
| Internet-in-a-Box | Open source | [Website](https://internet-in-a-box.org/) · [Raspberry Pi images](https://github.com/iiab/iiab/wiki/Raspberry-Pi-Images-~-Summary#iiab-images-for-raspberry-pi) |
| Jellyfin | Open source (GPL) | [Server for Windows](https://jellyfin.org/downloads/windows) · [Server for Mac](https://jellyfin.org/downloads/macos) · [Server for Linux](https://jellyfin.org/downloads/linux) |
<!-- AUTO:library:end -->

## Code and fonts bundled in this repository

| Component | Use | Licence |
|---|---|---|
| [pdf.js](https://github.com/mozilla/pdf.js) 3.11.174 (`site/assets/vendor/pdfjs/`) | In-app PDF viewer, bundled so it works offline | Apache-2.0 (licence file alongside) |
| [ReportLab](https://www.reportlab.com/opensource/) | Builds the PDFs (`handbook/`) | BSD |
| [pypdf](https://github.com/py-pdf/pypdf), [Pillow](https://python-pillow.org), [Matplotlib](https://matplotlib.org) | PDF merge, images, charts | BSD / HPND / PSF-style (see each project) |
| [DejaVu fonts](https://dejavu-fonts.github.io) | PDF typography (installed on the build machine, not bundled here) | Bitstream Vera / public domain changes |

## Images

Illustrations are original or restyled work. Provenance for each image, including structure references and the licences
that apply, is in [`docs/image-references.md`](docs/image-references.md) and [`docs/image-audit.md`](docs/image-audit.md).
Some figures were drawn with AI image tools from the author's own sketches; a few were *structure-referenced* from
public-domain US government manuals and from Creative Commons photographs.

**Known licence note:** two figures (`kn-tautline`, `kn-truckers`) were redrawn from Wikimedia Commons photographs
licensed CC BY-SA 4.0, which asks that derivatives are shared under the same licence. The rest of the handbook is
CC BY-NC 4.0. Until those two are replaced or carved out, treat them as CC BY-SA 4.0, credit "USCG PTC Developer
(Wikimedia Commons)", and do not combine them into products you sell. Maintainers: see the open item in
`docs/image-references.md`.

## The book

The printed book and Kindle edition are the author's own, sold separately on Amazon to help cover costs. They contain the
same material as the free PDFs. Buying is optional and the free handbook is complete without it.

## How to credit this project

> "Ready at Home" by Thomas Lennon, <https://readyathome.info>, licensed CC BY-NC 4.0.
