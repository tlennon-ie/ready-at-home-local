"""Turn chosen raw Twill renders into compact JPEGs for the books.
usage: python prep_img.py <raw_dir> <out_dir> [selection.json]
selection.json maps book-name -> raw file stem (e.g. "fa-baby": "s-backblows-12").
Anything not listed uses <name>-21.png.
"""
import sys, os, json, glob
from PIL import Image, ImageChops

raw, out = sys.argv[1], sys.argv[2]
sel = {}
if len(sys.argv) > 3 and os.path.exists(sys.argv[3]):
    sel = json.load(open(sys.argv[3], encoding="utf-8-sig"))
os.makedirs(out, exist_ok=True)

names = {}
for f in glob.glob(os.path.join(raw, "*-21.png")):
    stem = os.path.basename(f)[:-7]
    names[stem] = f
for k, v in sel.items():
    names[k] = os.path.join(raw, v + ".png")


def trim(im, pad=24):
    bg = Image.new("RGB", im.size, (255, 255, 255))
    diff = ImageChops.difference(im, bg).convert("L").point(lambda p: 255 if p > 18 else 0)
    box = diff.getbbox()
    if not box:
        return im
    l, t, r, b = box
    l, t = max(0, l - pad), max(0, t - pad)
    r, b = min(im.width, r + pad), min(im.height, b + pad)
    return im.crop((l, t, r, b))


n = 0
for name, f in sorted(names.items()):
    if not os.path.exists(f):
        print("MISSING", name, f); continue
    im = Image.open(f)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    else:
        im = im.convert("RGB")
    im = trim(im)
    if im.width > 900:
        im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    im.save(os.path.join(out, name + ".jpg"), "JPEG", quality=82, optimize=True, progressive=True)
    n += 1
print("prepared", n)
