# Run from the repo root: python3 tools/make-share-covers.py assets/img/nebula9/
# Makes the 1200 x 630 link-preview pictures: each book's whole cover, centred on the hall seen through frosted glass
# (share-hc-bg.webp, the backdrop of the "I support human curation" share picture), with a soft shadow under it.
import sys
from PIL import Image, ImageFilter
D = sys.argv[1]
bg = Image.open(D + "share-hc-bg.webp").convert("RGB")
bg = bg.resize((1200, round(bg.height * 1200 / bg.width)), Image.LANCZOS)
top = (bg.height - 630) // 2
bg = bg.crop((0, top, 1200, top + 630))
for cover, out in [("vol1-cover.webp", "share-vol1.jpg"), ("tbh-s1-cover.webp", "share-tbh-s1.jpg"),
                   ("tbh-s2-cover.webp", "share-tbh-s2.jpg"), ("tbh-holiday-cover.webp", "share-tbh-holiday.jpg")]:
    c = Image.open(D + cover).convert("RGB")
    H = 560; W = round(c.width * H / c.height); c = c.resize((W, H), Image.LANCZOS)
    x, y = (1200 - W) // 2, (630 - H) // 2
    im = bg.copy()
    sh = Image.new("L", (1200, 630), 0); sh.paste(150, (x + 4, y + 12, x + W + 4, y + H + 12))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    im = Image.composite(Image.new("RGB", im.size, (0, 0, 0)), im, sh)
    im.paste(c, (x, y))
    im.save(D + out, quality=88)
    print(out, im.size)
