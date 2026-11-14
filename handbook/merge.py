"""Merge all volumes into one binder PDF with bookmarks.
usage: python merge.py <pdf_dir>            e.g. python merge.py out/ie
       python merge.py --country gb         (= out/gb, or $RAH_OUT/gb)"""
import sys, os, glob
from pypdf import PdfWriter, PdfReader
a = sys.argv[1:]
if a and a[0] == "--country":
    d = os.path.join(os.environ.get("RAH_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")),
                     a[1].lower())
else:
    d = a[0]
w = PdfWriter()
# volumes only (RAH-NN-*.pdf); the one-page cards (RAH-Card-*.pdf) and the workbook (RAH-Workbook.pdf) are not
# part of the binder
for f in sorted(glob.glob(os.path.join(d, "RAH-[0-9][0-9]-*.pdf"))):
    r = PdfReader(f)
    start = len(w.pages)
    for p in r.pages:
        w.add_page(p)
    w.add_outline_item(os.path.basename(f)[4:-4].replace("-", " ", 1).replace("-", " "), start)
w.add_metadata({"/Title": "Ready at Home: the complete binder", "/Author": "Ready at Home series"})
out = os.path.join(d, "Ready-at-Home-Complete-Binder.pdf")
with open(out, "wb") as fh:
    w.write(fh)
print("binder", out, len(w.pages), "pages")
