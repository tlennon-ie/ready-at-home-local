# Ready at Home handbooks

Python/ReportLab source for the 17-volume *Ready at Home* series (Volumes 0-15 plus the optional Volume 16, *The Long Haul*).

```
pip install -r requirements.txt
python prep_img.py <raw_png_dir> img selection.json   # only when illustrations change
python build_all.py --country ie 0 1 2 ... 16 cards forms   # into $RAH_OUT/<cc>/ (default ./out/ie/)
python merge.py --country ie                                # complete binder (volumes only: no cards, no workbook)
python export_web.py ../site                                # site/data/<cc>/, site/pdf/<cc>/, countries.json + legacy Irish paths
```

The text is shared; everything country-specific (numbers, organisations, laws, heating, prices, brands, local
examples) comes from a country pack, `countries/<cc>.json`, read through `C()`, `CROWS()`, `CBLOCK()`, `CEXTRA()` and
`money()` in `series.py`. `ie.json` is the reference pack: another country's pack is complete when it has every key
of `ie.json`, and the build stops with a list of anything missing. Every key is documented in
`docs/countries/SCHEMA.md`. Never write a national name or number straight into a volume: add a key.

The printable one-page A4 cards (`cards.py`, also runnable as `python cards.py`) are
`RAH-Card-CPR.pdf`, `RAH-Card-Choking.pdf`, `RAH-Card-Recovery-Position.pdf` and `RAH-Card-Household-Plan.pdf`.
Their content follows Volume 5 (first aid) and Volume 0 (household plan), so update them together. Each card is
rendered at the largest type scale that still fits on one page, and the build stops if one can't fit.

Licence: CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/): free to copy and share, not to sell.
The wording lives in `series.py` (`LICENCE`, `LICENCE_LONG`) and appears on every cover, back page and card.

- `series.py` – page templates, styles and the content renderer (`render()`)
- `diag2.py` – vector diagrams and pictograms
- `cards.py` – one-page printable cards (CPR, choking, recovery position, household plan)
- `forms.py` – the printable Household Workbook (`RAH-Workbook.pdf`)
- `countries/` – country packs (`ie.json` is the reference)
- `volNN.py` – content for each volume (Volume 1 is a standalone script)
- `img/` – compressed illustrations (generated locally with Twill, plus CC/PD knot images credited in Volume 12)
