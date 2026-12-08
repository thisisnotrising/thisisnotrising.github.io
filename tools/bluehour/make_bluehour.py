"""NEBULA 9 AT BLUE HOUR (Dec 8, 2026): the recipe that makes the hall's pictures. See README.md for the why.

In:   champagne-wide.png  the photographic champagne hall, wide (1672 x 941), the picture the WIDE MAP was measured on
      champagne-tall.png  the same hall, tall (1086 x 1448)
      bluehour-tall.png   the designer's blue-hour tall, lined up to the pixel with champagne-tall
Out:  room-wide.webp, room-tall.webp, share.jpg   (into the folder given last)

Run:  python3 make_bluehour.py champagne-wide.png champagne-tall.png bluehour-tall.png <out folder>
Needs Python with opencv-contrib-python, numpy, scipy, pillow and playwright, and Google Chrome (or set CHROME=...).

THE STEPS
  1. THE COLOUR TABLE. For every colour in the champagne tall (in 33 x 33 x 33 boxes), the average colour the same
     pixels became in the designer's blue tall. The night sky is learned on its own (black became deep blue there,
     while the camera and the lettering stayed black), so it gets its own small table, used only inside the sky mask.
  2. THE LIGHT MAP. The table carries colours, not WHERE the light falls (the pink-lavender glow up on the walls). So:
     the blue tall minus the table's tall, blurred until only the broad glow is left, carried across to the wide
     picture through 26 matching points picked by hand (PAIRS), bent smoothly between them.
  3. THE WIDE = the champagne wide through the table, plus the light map. Same room, same light as the tall, and
     every spot on the wide map is still where it was.
  4. THE THEATER SIGNS, on both pictures. The old marquee comes off (its four corners are QUADS): the wall around it
     is flattened (a perspective warp, so its mouldings run straight), carried across the hole row by row from both
     sides, and bent back. Then the new sign goes on: Chrome draws it with the hall's own "Get Ready" neon styles
     (neon_sign.html: the Sacramento script, the white-hot tube, the ice-blue glow, the smoky night-blue acrylic with
     the arched top), and it is bent onto the wall through the old sign's corners, a little bigger than the old board
     so its arch covers it. Drawn at 3x and shrunk, so the thin script stays smooth.
  5. THE FILES: WebP at quality 86 (about 400 KB each), and the link preview (1200 x 630) cut from the wide.
"""
import sys, os, json, subprocess
import cv2, numpy as np
from scipy.ndimage import uniform_filter
from scipy.interpolate import RBFInterpolator
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
N = 33                                    # colour table boxes per channel

# ---- 1. THE COLOUR TABLE --------------------------------------------------------------------------------------------

def sky_mask(img, top_frac):
    """the night sky in the canopy's opening: dark pixels in the top of the picture, as one soft mask"""
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    L = lab[..., 0] * 100 / 255
    H = img.shape[0]
    m = (L < 30).astype(np.float32)
    m[int(H * top_frac):] = 0
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    soft = cv2.GaussianBlur(np.clip((32 - L) / 14, 0, 1) * (m > -1), (0, 0), 1.2)
    soft[int(H * top_frac):] = 0
    return np.clip(soft, 0, 1)


def learn(src, dst, weight):
    """the average destination colour per source-colour box; empty boxes filled in from their neighbours"""
    idx = np.clip((src.astype(np.float32) * (N - 1) / 255 + 0.5).astype(int), 0, N - 1)
    flat = (idx[..., 0] * N + idx[..., 1]) * N + idx[..., 2]
    w = weight.ravel()
    acc = np.zeros((N ** 3, 3)); cnt = np.zeros(N ** 3)
    np.add.at(cnt, flat.ravel(), w)
    for c in range(3):
        np.add.at(acc[:, c], flat.ravel(), dst[..., c].astype(np.float64).ravel() * w)
    lut = np.zeros((N ** 3, 3)); have = cnt > 0.5
    lut[have] = acc[have] / cnt[have, None]
    grid = np.stack(np.meshgrid(*[np.arange(N)] * 3, indexing='ij'), -1).reshape(-1, 3) * 255 / (N - 1)
    shift = np.where(have[:, None], lut - grid, 0).reshape(N, N, N, 3)
    known = have.reshape(N, N, N).astype(np.float64)
    s, k = shift.copy(), known.copy()
    for _ in range(40):
        sb = np.stack([uniform_filter(s[..., c] * k, 3) for c in range(3)], -1)
        kb = uniform_filter(k, 3)
        fill = sb / np.maximum(kb, 1e-6)[..., None]
        s = np.where(known[..., None] > 0, shift, np.where(kb[..., None] > 1e-6, fill, s))
        k = np.maximum(known, (kb > 1e-6).astype(np.float64) * 0.999)
    s = np.stack([uniform_filter(s[..., c], 3) * 0.5 + s[..., c] * 0.5 for c in range(3)], -1)
    return grid.reshape(N, N, N, 3) + s


def apply(lut, img):
    """look each pixel up in the table (trilinear)"""
    f = img.astype(np.float32) * (N - 1) / 255
    i0 = np.floor(f).astype(int).clip(0, N - 2); t = f - i0
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                wgt = (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
                out = out + lut[i0[..., 0] + dx, i0[..., 1] + dy, i0[..., 2] + dz] * wgt[..., None]
    return np.clip(out, 0, 255)


def graded(img, lut, lut_sky):
    sky = sky_mask(img, 0.30)
    return apply(lut, img) * (1 - sky[..., None]) + apply(lut_sky, img) * sky[..., None], sky

# ---- 2. THE LIGHT MAP -----------------------------------------------------------------------------------------------

# matching points, in % of each picture: (tall x, tall y) -> (wide x, wide y)
PAIRS = [
    ((50, 15), (50, 7)),        # the moon
    ((49.5, 49), (48, 58)),     # NOT RISING
    ((40, 64), (43.5, 73.5)),   # the booth's bottom left
    ((59.5, 64), (53.5, 73.5)), # the booth's bottom right
    ((34, 57), (40, 63)),       # the camera
    ((34, 72), (39.5, 85)),     # the tripod's feet
    ((21.5, 27.5), (30.5, 25)), # the left theater sign
    ((78.5, 28), (69, 24)),     # the right theater sign
    ((50, 33), (50, 33)),       # the bar's middle arch
    ((36, 33), (40.5, 33)),     # the bar's left arch
    ((64, 33), (59.5, 33)),     # the bar's right arch
    ((70.5, 54), (67, 60)),     # the first vanity mirror
    ((76.5, 54), (72.2, 60)),   # the second vanity mirror
    ((77, 47.8), (69, 52)),     # On NEBULA 9
    ((88, 48), (83, 53)),       # the rack's top left
    ((23, 63), (30, 74)),       # the stairs' foot
    ((30, 37), (34.5, 36)),     # the stairs' top
    ((4, 44), (6, 47)),         # the Wall of Humans, top left
    ((5, 65), (7.5, 80)),       # the Wall of Humans, bottom left
    ((52, 37.5), (50, 40)),     # the rose arch's crown
    ((14, 86), (27, 94)),       # the front arch's left foot
    ((84, 84), (70, 95)),       # the front arch's right foot
    ((78, 64), (73, 77)),       # the rug
    ((82, 58), (77.5, 65)),     # the peacock chair
    ((3, 57), (3.5, 60)),       # the left tassel
    ((97, 57), (96.5, 63)),     # the right tassel
]


def light_map(ct, bt, lut, lut_sky):
    tt, skyT = graded(ct, lut, lut_sky)
    A = cv2.cvtColor(tt.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    B = cv2.cvtColor(bt, cv2.COLOR_BGR2LAB).astype(np.float32)
    R = B - A
    R = np.stack([cv2.medianBlur(np.clip(R[..., c] + 128, 0, 255).astype(np.uint8), 9).astype(np.float32) - 128 for c in range(3)], -1)
    keep = (1 - skyT)[..., None]
    num = cv2.GaussianBlur(R * keep, (0, 0), 28); den = cv2.GaussianBlur(keep, (0, 0), 28)[..., None]
    return num / np.maximum(den, 1e-3)


def carry(Rt, wide_shape, tall_shape):
    Hw, Ww = wide_shape; Ht, Wt = tall_shape
    src = np.array([[w[0] * Ww / 100, w[1] * Hw / 100] for t, w in PAIRS])
    dst = np.array([[t[0] * Wt / 100, t[1] * Ht / 100] for t, w in PAIRS])
    f = RBFInterpolator(src, dst, kernel='thin_plate_spline', smoothing=2.0)
    gx, gy = np.meshgrid(np.linspace(0, Ww - 1, Ww // 8), np.linspace(0, Hw - 1, Hw // 8))
    m = f(np.stack([gx.ravel(), gy.ravel()], 1)).astype(np.float32)
    mx = cv2.resize(m[:, 0].reshape(gx.shape), (Ww, Hw), interpolation=cv2.INTER_CUBIC)
    my = cv2.resize(m[:, 1].reshape(gx.shape), (Ww, Hw), interpolation=cv2.INTER_CUBIC)
    return cv2.remap(Rt, np.clip(mx, 0, Wt - 1), np.clip(my, 0, Ht - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

# ---- 3. THE WIDE ----------------------------------------------------------------------------------------------------

def make_wide(cw, ct, bt):
    sky = sky_mask(ct, 0.30)
    lut = learn(ct, bt, 1 - sky)
    lut_sky = learn(ct, bt, (sky > 0.6).astype(np.float32))
    Rw = carry(light_map(ct, bt, lut, lut_sky), cw.shape[:2], ct.shape[:2])
    base, skyW = graded(cw, lut, lut_sky)
    lab = cv2.cvtColor(base.astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
    out = np.clip(lab + Rw * (1 - skyW[..., None]), 0, 255)
    return cv2.cvtColor(out.astype(np.uint8), cv2.COLOR_LAB2BGR)

# ---- 4. THE THEATER SIGNS -------------------------------------------------------------------------------------------

# the old marquees' corners (top left, top right, bottom right, bottom left), in pixels of each picture
QUADS = {
    'wide': {'L': [(428, 189), (606, 218), (605, 263), (429, 236)],
             'R': [(1068, 218), (1248, 193), (1247, 240), (1070, 262)]},
    'tall': {'L': [(163, 363), (306, 418), (305, 460), (164, 410)],
             'R': [(778, 414), (927, 360), (926, 410), (779, 458)]},
}
GROW = 6                                   # px, the new sign's reach past the old board (with TOP/SIDE/BOT below)
GROW2 = 10                                 # px, the hole: the old board, its bulbs' glow and its shadow
TOP_EXT, SIDE_EXT, BOT_EXT = 0.16, 4, 2    # the new sign past the old board: top (x its height, for the arch), sides, bottom


def grow_quad(q, px):
    q = np.float32(q); c = q.mean(0)
    return np.float32([p + (p - c) / np.linalg.norm(p - c) * px * 1.4 for p in q])


def wall_fill(img, quads):
    out = img.astype(np.float32)
    for q in quads.values():
        g = grow_quad(q, GROW2)
        g[2:] += (g[2:] - g[1::-1]) / np.linalg.norm(g[2:] - g[1::-1], axis=1, keepdims=True) * 4
        TL, TR, BR, BL = g
        vt = (TR - TL) / np.linalg.norm(TR - TL); vb = (BR - BL) / np.linalg.norm(BR - BL)
        ul = (TL - BL) / np.linalg.norm(TL - BL); ur = (TR - BR) / np.linalg.norm(TR - BR)
        P = np.float32([TL - vt * 24 + ul * 8, TR + vt * 24 + ur * 8, BR + vb * 24 - ur * 8, BL - vb * 24 - ul * 8])
        Wr = int(np.linalg.norm(P[1] - P[0])) * 2; Hr = int(np.linalg.norm(P[3] - P[0])) * 2
        rect = np.float32([[0, 0], [Wr, 0], [Wr, Hr], [0, Hr]])
        M = cv2.getPerspectiveTransform(P, rect)
        flat = cv2.warpPerspective(out, M, (Wr, Hr), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        hole = np.zeros((Hr, Wr), np.uint8)
        cv2.fillConvexPoly(hole, np.int32(np.round(cv2.perspectiveTransform(g[None], M)[0])), 1)
        filled = flat.copy()
        for y in range(Hr):
            xs = np.where(hole[y])[0]
            if len(xs) == 0:
                continue
            xa, xb = xs[0], xs[-1]
            left = flat[y, max(xa - 30, 0):max(xa - 3, 1)]
            right = flat[y, min(xb + 3, Wr - 1):min(xb + 30, Wr)]
            lv = np.percentile(left, 40, axis=0) if len(left) else None
            rv = np.percentile(right, 40, axis=0) if len(right) else None
            lv = rv if lv is None else lv; rv = lv if rv is None else rv
            t = np.linspace(0, 1, xb - xa + 1)[:, None]
            filled[y, xa:xb + 1] = lv * (1 - t) + rv * t
        sm = cv2.GaussianBlur(filled, (0, 0), sigmaX=0.1, sigmaY=1.6)
        filled = np.where(hole[..., None] > 0, sm, flat)
        grain = cv2.GaussianBlur(np.random.default_rng(9).normal(0, 1.6, (Hr, Wr)).astype(np.float32), (0, 0), 0.8)[..., None]
        filled = np.where(hole[..., None] > 0, filled + grain, filled)
        back = cv2.warpPerspective(filled, np.linalg.inv(M), (img.shape[1], img.shape[0]), flags=cv2.INTER_LINEAR)
        m = np.zeros(img.shape[:2], np.float32); cv2.fillConvexPoly(m, np.int32(np.round(g)), 1)
        m = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)), (0, 0), 1.2)[..., None]
        out = back * m + out * (1 - m)
    return np.clip(out, 0, 255).astype(np.uint8)


def sign_quad(q, grow, side_ext, bot_ext):
    TL, TR, BR, BL = [np.float32(p) for p in q]
    vl, vr = TL - BL, TR - BR
    h = (np.linalg.norm(vl) + np.linalg.norm(vr)) / 2
    ul, ur = vl / np.linalg.norm(vl), vr / np.linalg.norm(vr)
    vt, vb = (TR - TL) / np.linalg.norm(TR - TL), (BR - BL) / np.linalg.norm(BR - BL)
    t = TOP_EXT * h + grow
    return np.float32([TL + ul * t - vt * side_ext, TR + ur * t + vt * side_ext,
                       BR - ur * bot_ext + vb * side_ext, BL - ul * bot_ext - vb * side_ext])


def lay_sign(img, quad, name, k=3):
    """draw the sign at 3x, bend it onto the wall, shrink back; only the sign's own area changes"""
    big = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
    q = sign_quad([(x * k, y * k) for x, y in quad], GROW * k, SIDE_EXT * k, BOT_EXT * k)
    w = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
    h = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    sheet_png = os.path.join(HERE, f'neon-{name}.png')
    info = json.loads(subprocess.check_output(['python3', os.path.join(HERE, 'render_neon.py'), f'{w / h:.4f}', sheet_png]).decode().strip().splitlines()[-1])
    sx, sy, sw, sh = info['sign']
    sheet = cv2.imread(sheet_png, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    M = cv2.getPerspectiveTransform(np.float32([[sx, sy], [sx + sw, sy], [sx + sw, sy + sh], [sx, sy + sh]]), q)
    H, W = big.shape[:2]
    wc = cv2.warpPerspective(sheet[..., :3] * sheet[..., 3:], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    wa = cv2.warpPerspective(sheet[..., 3], M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)[..., None]
    laid = (np.clip(wc + big.astype(np.float32) / 255 * (1 - wa), 0, 1) * 255 + .5).astype(np.uint8)
    small = cv2.resize(laid, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_AREA)
    m = np.zeros(img.shape[:2], np.float32)
    cv2.fillConvexPoly(m, np.int32(np.round(sign_quad(quad, GROW, SIDE_EXT, BOT_EXT))), 1)
    m = cv2.GaussianBlur(cv2.dilate(m, np.ones((61, 61), np.uint8)), (0, 0), 6)[..., None]
    os.remove(sheet_png)
    return (small * m + img * (1 - m)).astype(np.uint8)


def theater_signs(img, kind):
    img = wall_fill(img, QUADS[kind])
    for side, q in QUADS[kind].items():
        img = lay_sign(img, q, f'{kind}-{side}')
    return img

# ---- 5. THE FILES ---------------------------------------------------------------------------------------------------

if __name__ == '__main__':
    cw, ct, bt = (cv2.imread(p) for p in sys.argv[1:4])
    out = sys.argv[4]; os.makedirs(out, exist_ok=True)
    wide = theater_signs(make_wide(cw, ct, bt), 'wide')
    tall = theater_signs(bt, 'tall')
    w = Image.fromarray(cv2.cvtColor(wide, cv2.COLOR_BGR2RGB)); t = Image.fromarray(cv2.cvtColor(tall, cv2.COLOR_BGR2RGB))
    w.save(os.path.join(out, 'room-wide.webp'), 'WEBP', quality=86, method=6)
    t.save(os.path.join(out, 'room-tall.webp'), 'WEBP', quality=86, method=6)
    Hs = round(1672 / 1.9048); y0 = 22                       # the link preview: 1200 x 630, a little trimmed top and bottom
    w.crop((0, y0, 1672, y0 + Hs)).resize((1200, 630), Image.LANCZOS).save(os.path.join(out, 'share.jpg'), 'JPEG', quality=88, optimize=True, progressive=True)
    cv2.imwrite(os.path.join(out, 'room-wide.png'), wide); cv2.imwrite(os.path.join(out, 'room-tall.png'), tall)
    print('made', out)
