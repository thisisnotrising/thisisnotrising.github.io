# (Dec 19) THE BUNDLES on Merch: makes assets/img/nebula9/bundle-holiday.webp, bundle-tbh.webp and bundle-collectors.webp
# from the books' own covers. Run: python3 tools/nebula9/bundle-pictures.py
# Bundle pictures for Nebula 9's Merch: the site's own covers, tilted and stacked like Kathi's bundle thumbnails,
# on a see-through background (the cards' frosted glass shows behind), each cropped to its books.
import math
from PIL import Image, ImageFilter, ImageDraw
import os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "..", "assets", "img", "nebula9") + "/"
COV = {"vol1": "vol1-cover.webp", "s1": "tbh-s1-cover.webp", "s2": "tbh-s2-cover.webp", "hs": "tbh-holiday-cover.webp"}
W, H = 800, 1035
SS = 2  # draw at twice the size, then shrink, for clean edges
def place(base, name, w, cx, cy, ang, origin=(0.5, 0.5)):
    """cover `name`, w wide, its point `origin` (fractions of the cover) at (cx, cy), turned ang degrees clockwise about it"""
    h = round(w * 1035 / 800)
    c = Image.open(SRC + COV[name]).convert("RGBA").resize((w * SS, h * SS), Image.LANCZOS)
    ox, oy = origin[0] * w * SS, origin[1] * h * SS
    left, top = cx * SS - ox, cy * SS - oy
    # shadow: the cover's shape, dark, soft, a little down and right
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rectangle([left + 8 * SS, top + 16 * SS, left + 8 * SS + w * SS, top + 16 * SS + h * SS], fill=(0, 0, 0, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(18 * SS)).rotate(-ang, center=(cx * SS, cy * SS), resample=Image.BICUBIC)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0)); lay.paste(c, (round(left), round(top)))
    lay = lay.rotate(-ang, center=(cx * SS, cy * SS), resample=Image.BICUBIC)
    base.alpha_composite(sh); base.alpha_composite(lay)
def make(out, cards, margin=26, fit=748):
    # drawn on a big sheet (nothing gets cut), cropped to the books, fitted fit px on their longer side, with a margin
    # all round: each picture is its own shape (the card reads it from the file: --ar and aspect-ratio on its <img>)
    PAD = 300
    base = Image.new("RGBA", ((W + 2 * PAD) * SS, (H + 2 * PAD) * SS), (0, 0, 0, 0))
    for n, w, cx, cy, ang, *o in cards: place(base, n, w, cx + PAD, cy + PAD, ang, *o)
    a = base.getchannel("A").point(lambda v: 255 if v > 6 else 0); bb = a.getbbox()
    art = base.crop(bb)
    k = fit * SS / max(art.width, art.height) * (1 if art.width >= art.height else 1.25)
    art = art.resize((round(art.width * k / SS), round(art.height * k / SS)), Image.LANCZOS)
    im = Image.new("RGBA", (art.width + 2 * margin, art.height + 2 * margin), (0, 0, 0, 0)); im.alpha_composite(art, (margin, margin))
    print(out.split("/")[-1], im.size, "--ar:", round(im.width / im.height, 3))
    im.save(out, "WEBP", quality=86, method=6)
    # a preview on a dark ground like the card's glass

# The Holiday Bundle: the Holiday Special behind, Vol. 1 in front (like Kathi's Holiday Bundle thumbnail)
make(SRC + "bundle-holiday.webp", [("hs", 470, 330, 420, -7), ("vol1", 470, 470, 610, 5)])
# The To Be Human Bundle: Season 1 left, Season 2 right, the Holiday Special in front (like Kathi's To Be Human thumbnail)
make(SRC + "bundle-tbh.webp", [("s1", 400, 250, 500, -11), ("s2", 400, 550, 500, 11), ("hs", 430, 400, 540, 0)])
# The Collector's Bundle: the fan Kathi chose (Dec 19): Season 1, Season 2, the Holiday Special, Vol. 1 in front
P = (330, 820); fan = [("s1", -24, -52, 42), ("s2", -15, -33, 27), ("hs", -6, -15, 12), ("vol1", 12, 0, 0)]
make(SRC + "bundle-collectors.webp", [(n, 430, P[0] + dx, P[1] + dy, a, (0.12, 0.97)) for n, a, dx, dy in fan])
