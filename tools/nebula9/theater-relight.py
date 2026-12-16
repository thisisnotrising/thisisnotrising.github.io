"""THE DIM THEATER (Kathi, Dec 15): only the Milky Way carpet, the ceiling and the screens give light; everything else
falls into a cool dark, lit a little by the screens' glow. Then the audience: rows of silhouettes in the seats.
It starts from the first, fully lit theater pictures (assets/img/nebula9/theater-wide.webp and theater-tall.webp as they
were before Dec 15, in the repo's history), saved next to this file as orig-theater-wide.webp / orig-theater-tall.webp.
Usage: python3 theater-relight.py tall|wide out.webp [preview.png]   (needs numpy, opencv-python, cairocffi, pillow)"""
import sys, math, random
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

which, out = sys.argv[1], sys.argv[2]
src = Image.open(f'orig-theater-{which}.webp').convert('RGB')
img = np.asarray(src).astype(np.float32) / 255.0
H, W = img.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

def poly_mask(pts, feather):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), feather) if feather else m
def smooth(a, b, v):                       # 1 above a, 0 below b (y grows downward)
    t = np.clip((b - v) / (b - a), 0, 1); return t * t * (3 - 2 * t)

if which == 'wide':
    CEIL = (235, 345)
    CARPET = [(652, 941), (1012, 941), (884, 616), (792, 616)]
    SCREEN = [(658, 364), (1021, 364), (1021, 538), (658, 538)]
    SIDES = [[(92, 344), (402, 371), (402, 508), (92, 521)], [(1580, 344), (1270, 371), (1270, 508), (1580, 521)]]
else:
    CEIL = (400, 520)
    CARPET = [(262, 1448), (826, 1448), (610, 918), (478, 918)]
    SCREEN = [(272, 543), (815, 543), (815, 803), (272, 803)]
    SIDES = []

ceiling = smooth(*CEIL, yy) * 0.95
carpet = poly_mask(CARPET, 1.5)
screen = poly_mask(SCREEN, 1.0)
sides = sum((poly_mask(q, 1.0) for q in SIDES), np.zeros((H, W), np.float32))
k = W / 1672
glow_near = cv2.GaussianBlur(screen, (0, 0), 55 * k) * 1.1 + cv2.GaussianBlur(sides, (0, 0), 38 * k) * 0.9
glow_far = cv2.GaussianBlur(screen, (0, 0), 230 * k) * 1.6 + cv2.GaussianBlur(sides, (0, 0), 140 * k) * 0.8
carpet_glow = cv2.GaussianBlur(carpet, (0, 0), 22 * k) * 0.45 + cv2.GaussianBlur(carpet, (0, 0), 70 * k) * 0.25
AMBIENT = 0.15
L = np.clip(AMBIENT + np.maximum.reduce([ceiling, carpet, screen, sides]) + 0.55 * glow_near + 0.32 * glow_far + carpet_glow, 0, 1)
# colour: the dark goes cool and blue; the screens' glow is a cool white; the lit parts keep their own colours
lit = np.maximum.reduce([ceiling, carpet, screen, sides])[..., None]
cool = np.array([0.80, 0.90, 1.18], np.float32)
tint = cool + (1 - cool) * np.clip(lit + 0.35 * carpet_glow[..., None], 0, 1)
outp = np.clip(img * L[..., None] * tint, 0, 1)

# ---- THE AUDIENCE ----
random.seed(20261220 if which == 'wide' else 20261221)
if which == 'wide':
    VPX = 836
    ROWS = [  # top of the seat backs (y), seat width (px), seat centres (x)
        (825, 292, [147, 437, 1242, 1531]),
        (707, 180, [-10, 170, 350, 522, 1140, 1322, 1502, 1682]),
        (651, 145, [25, 140, 280, 440, 605, 1077, 1236, 1393, 1537, 1660]),
        (622, 112, [10, 120, 246, 360, 470, 575, 667, 1018, 1136, 1250, 1365, 1478, 1590, 1680]),
    ]
    # the far rows: as far apart as the seats get with the distance (vanishing at y 505), from the aisle outwards
    for top in (605, 593, 584, 577, 571):
        p = 292 * (top - 505) / 320
        aisle_l = 660 + (941 - top) * 0.405 - 0.55 * p - 18 * (top - 505) / 320
        aisle_r = 1000 - (941 - top) * 0.374 + 0.55 * p + 18 * (top - 505) / 320
        xs = [aisle_l - i * p for i in range(int(aisle_l / p) + 2)] + [aisle_r + i * p for i in range(int((W - aisle_r) / p) + 2)]
        ROWS.append((top, p, xs))
else:
    ROWS = [
        (1240, 330, [70, 1010]),
        (1055, 240, [115, 970]),
        (970, 205, [-25, 195, 895, 1105]),
        (932, 165, [105, 275, 812, 978]),
        (905, 140, [30, 180, 328, 757, 895, 1030]),
    ]
    for top in (889, 879, 872, 867):                   # the far rows, spaced as the seats shrink toward y 754
        p = 330 * (top - 754) / 486
        aisle_l = 280 + 0.379 * (1448 - top) - 0.55 * p
        aisle_r = 815 - 0.392 * (1448 - top) + 0.55 * p
        xs = [aisle_l - i * p for i in range(int(aisle_l / p) + 2)] + [aisle_r + i * p for i in range(int((W - aisle_r) / p) + 2)]
        ROWS.append((top, p, xs))
ROWS.sort(key=lambda r: r[0])                # far rows first: nearer heads cover them

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
def seat_back(c, x, top, p):                 # the back of a seat: a rounded top, as wide as most of the seat
    w, r = 0.94 * p, 0.2 * p; l = x - w / 2
    c.new_sub_path(); c.arc(l + r, top + r, r, math.pi, 1.5 * math.pi); c.arc(l + w - r, top + r, r, 1.5 * math.pi, 2 * math.pi)
    c.line_to(l + w, H + 10); c.line_to(l, H + 10); c.close_path()
def person(c, x, top, p, kind, s, tilt):
    hw, hh = 0.150 * p * s, 0.190 * p * s                    # half the head's width, half its height
    hy = top - 0.09 * p * s                                   # the head's middle, just above the seat back (high-backed seats: the lower half hides)
    c.save(); c.translate(x, hy); c.rotate(tilt)
    c.rectangle(-0.55 * hw, 0, 1.1 * hw, hh * 2.2); c.fill()   # the neck (behind the seat back)

    if kind == 'curls':
        hw2, hh2 = hw * 1.32, hh * 1.18
        c.save(); c.scale(hw2, hh2); c.arc(0, -0.08, 1, 0, 2 * math.pi); c.restore(); c.fill()
    else:
        c.save(); c.scale(hw, hh); c.arc(0, 0, 1, 0, 2 * math.pi); c.restore(); c.fill()
    if kind == 'bun':
        c.arc(0.08 * hw, -hh * 1.05, hw * 0.42, 0, 2 * math.pi); c.fill()
    elif kind == 'long':                                     # hair falling to the shoulders
        c.move_to(-hw * 1.02, -hh * 0.1); c.curve_to(-hw * 1.18, hh * 0.9, -hw * 1.25, hh * 1.5, -hw * 1.05, hh * 1.9)
        c.line_to(hw * 1.05, hh * 1.9); c.curve_to(hw * 1.25, hh * 1.5, hw * 1.18, hh * 0.9, hw * 1.02, -hh * 0.1); c.close_path(); c.fill()
    elif kind == 'pony':
        c.move_to(hw * 0.2, -hh * 0.2); c.curve_to(hw * 1.1, -hh * 0.4, hw * 1.25, hh * 0.6, hw * 0.75, hh * 1.4)
        c.curve_to(hw * 0.6, hh * 0.7, hw * 0.4, hh * 0.3, hw * 0.0, hh * 0.1); c.close_path(); c.fill()
    elif kind == 'cap':                                      # a beanie or a cap
        c.save(); c.scale(hw * 1.06, hh * 0.78); c.arc(0, -0.38, 1, math.pi, 2 * math.pi); c.restore(); c.fill()
    c.restore()

KINDS = ['short'] * 5 + ['long'] * 4 + ['bun'] * 2 + ['pony'] * 2 + ['curls'] * 2 + ['cap']
for top, p, xs in ROWS:
    for x in xs:
        if random.random() < (0.5 if p > 250 else 0.12): continue   # an empty seat, here and there (it's full, not packed; the nearest row half full)
        xj = x + random.uniform(-0.05, 0.05) * p
        cx.save()
        cx.rectangle(-10, -10, W + 20, H + 20); seat_back(cx, x, top, p)   # everything but this seat's own back
        cx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); cx.clip(); cx.set_fill_rule(cairo.FILL_RULE_WINDING)
        cx.set_source_rgba(1, 1, 1, 1)
        person(cx, xj, top, p, random.choice(KINDS), random.uniform(0.86, 1.14), math.radians(random.uniform(-8, 8)))
        cx.restore()
surf.flush()
a = np.ndarray((H, W, 4), np.uint8, surf.get_data(), strides=(surf.get_stride(), 4, 1))[..., 3].astype(np.float32) / 255
# the silhouettes: nearly black, a breath of blue; a thin edge of the screens' light along their tops
SIL = np.array([0.018, 0.020, 0.036], np.float32)
up = np.zeros_like(a); up[3:] = a[:-3]
rim = np.clip(a - up, 0, 1)                                  # where a head's top edge is
rim = cv2.GaussianBlur(rim, (0, 0), 0.9) * np.clip(0.75 + 1.4 * glow_far + 0.8 * glow_near, 0, 1.5)
outp = outp * (1 - a[..., None]) + SIL * a[..., None]
outp = np.clip(outp + rim[..., None] * np.array([0.42, 0.50, 0.66], np.float32) * 0.9, 0, 1)

res = Image.fromarray((outp * 255 + 0.5).astype(np.uint8))
res.save(out, 'WEBP', quality=84, method=6)
if len(sys.argv) > 3: res.save(sys.argv[3])
print(which, res.size, 'saved')
