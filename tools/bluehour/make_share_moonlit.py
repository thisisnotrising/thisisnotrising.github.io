"""NEBULA 9 LINK PREVIEW, MOONLIT (Dec 8, 2026). Kathi chose "Moonlit" for the picture people see when they share
nebularising.media.

Why: since iOS 18 and macOS 15, Messages paints the bar under a link's picture (the strip with the title) in a colour
it picks from the picture itself. No setting on the page controls it. The hall's golds (railings, tassels, fairy lights)
are its most colourful parts, so Messages painted the bar a warm taupe-brown, the old champagne look.

What it does: it calms the warm colours only. Every pixel whose hue is red, orange or gold keeps its brightness and its
hue but loses 45% of its colour strength, so the golds read as silvery champagne. The blues, lavenders, greens and pinks
are untouched, so the moonlit sky and the blue-hour light carry the picture.

Run after make_finish.py:  python3 make_share_moonlit.py <folder with share.jpg>
  -> share-moonlit.jpg in that folder (the page's og:image points to this file)
"""
import os, sys
import numpy as np
from PIL import Image

WARM_BELOW = 50    # hues from 0 to 50 degrees: reds, oranges, golds
WARM_ABOVE = 340   # and from 340 to 360: the reds that wrap round the colour wheel
CALM = 0.45        # how much colour strength the warm pixels lose (0 = none, 1 = all, leaving grey)


def moonlit(img):
    hsv = np.array(img.convert('RGB').convert('HSV'), dtype=float)   # PIL keeps hue, saturation, value as 0-255
    hue = hsv[..., 0] * 360 / 255
    warm = (hue < WARM_BELOW) | (hue > WARM_ABOVE)
    hsv[..., 1] = np.where(warm, hsv[..., 1] * (1 - CALM), hsv[..., 1])
    return Image.fromarray(hsv.clip(0, 255).astype('uint8'), 'HSV').convert('RGB')


if __name__ == '__main__':
    d = sys.argv[1]
    moonlit(Image.open(os.path.join(d, 'share.jpg'))).save(
        os.path.join(d, 'share-moonlit.jpg'), 'JPEG', quality=88, optimize=True, progressive=True)
    print('moonlit', d)
