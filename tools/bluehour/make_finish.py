"""NEBULA 9 FINISHING TOUCHES (Dec 8, 2026, after the blue hour). Kathi: "make the ceiling more filled in with lush
flowers, lights and branches; make sure the clothes rack matches the gown and suit fabrics; make the vintage camera
point toward the photobooth; make sure the spiral staircase has an opening on the second floor. PRESERVE EVERYTHING
ELSE EXACTLY." Every fix writes only its own pixels: checked, nothing outside the four places changes.

Run after make_bluehour.py:  python3 make_finish.py <folder with room-wide.png and room-tall.png>
  -> room-wide.webp, room-tall.webp, share.jpg in that folder (the .png files are overwritten with the finished ones)

1. THE CEILING (fill_ceiling5, add_bulbs). New blossom clusters grow BEHIND everything: each is copied from a clean,
   sharp patch of the canopy (no drape, no bulb in it), its own sky keyed out, and it shows only where sky or the dark
   between branches shows now. So the drapes, the strings of lights, the old blossoms and the signs stay exactly as
   they were, in front; a clear ring of sky stays round the moon (the Get Ready sign hangs from it). Canopy sky went
   from 12% to 3%. Then 130 (wide) and 140 (tall) tiny warm fairy bulbs woven through the blossoms.
2. THE RACK (ivory_coat, boho_details, to_sage). Every piece is now one of the looks: the royal-blue coat (wide) and the
   navy pieces (tall) became the Wise Ice King's ivory brocade, tone-on-tone embroidery, every fold kept, white fur on
   the front edge and collar; the sage gown (wide) got the Boho Wanderer's gold cords with cream tassels and little
   wildflowers; the tall's lavender gown became her sage. Blush (Pixie), ice blue (Ice Queen) and cream with gold stars
   (Woodland Fairy) were already right.
3. THE CAMERA (aim_camera). The render had the lens on the camera's side while its back faced us. Now the lens is on
   the far side, aimed into the room at the booth: the old lens is gone (the rose garland behind it carried down from
   just above), the box's right side recedes, and only the brass rim of the lens peeks past it.
4. THE STAIRS (stair_opening, wide only: the tall already had one). The balcony railing above the top step is lifted
   out (the wall behind filled in from the wall between its bars), a new gold post (copied from the railing's own)
   ends it, and the stairs' handrail in front is untouched.
"""
import os, sys
import cv2, numpy as np
from PIL import Image

def lab(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)


CEIL = {
    'wide': dict(moon=(836, 68, 92), edge=[16, 21, 25, 21, 16], curtain=(14.5, 85.5)),
    'tall': dict(moon=(543, 215, 88), edge=[34, 30, 31, 30, 34], curtain=(18.5, 81.5)),
}


def canopy_masks(img, c):
    H, W = img.shape[:2]
    Lab = lab(img); L = Lab[..., 0] * 100 / 255; a = Lab[..., 1] - 128; b = Lab[..., 2] - 128
    xs = np.arange(W) / W * 100
    edge = np.interp(xs, [0, 25, 50, 75, 100], c['edge']) * H / 100
    band = (np.arange(H)[:, None] < edge[None, :])
    band &= (xs[None, :] > c['curtain'][0]) & (xs[None, :] < c['curtain'][1])
    g = L.astype(np.float32)
    std = np.sqrt(np.maximum(cv2.blur(g * g, (7, 7)) - cv2.blur(g, (7, 7)) ** 2, 0))
    blossom = (L > 70) & (np.hypot(a, b) < 22) & band & (std > 6)        # (busy: blossoms, not smooth wall)
    blossom = cv2.blur(blossom.astype(np.float32), (25, 25)) > 0.18           # (where blossoms crowd, not a stray edge)
    zone = cv2.dilate(blossom.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))) > 0
    zone &= band
    gap = ((L < 45) | ((b < -16) & (L < 72))) & zone
    mx, my, mr = c['moon']
    yy, xx = np.mgrid[0:H, 0:W]
    ring = (xx - mx) ** 2 + (yy - my) ** 2 < mr ** 2
    gap &= ~ring
    return zone & ~ring, gap, ring


SIGNS = {'wide': [[(428, 189), (606, 218), (605, 263), (429, 236)], [(1068, 218), (1248, 193), (1247, 240), (1070, 262)]],
         'tall': [[(163, 363), (306, 418), (305, 460), (164, 410)], [(778, 414), (927, 360), (926, 410), (779, 458)]]}


def skyness(img):
    """1 = open sky or the dark between the branches, 0 = anything lit (blossom, drape, light, wall)"""
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    blue = np.clip((-b - 8) / 12, 0, 1) * np.clip((64 - L) / 10, 0, 1)     # (sky seen through a sheer drape is paler: not open sky)
    dark = np.clip((40 - L) / 12, 0, 1) * np.clip((6 - b) / 10, 0, 1)
    return np.maximum(blue, dark)


def protect_mask(img, kind):
    H, W = img.shape[:2]
    m = np.zeros((H, W), np.uint8)
    for q in SIGNS[kind]:
        q = np.float32(q); c = q.mean(0)
        g = np.float32([p + (p - c) / np.linalg.norm(p - c) * 40 for p in q])
        cv2.fillConvexPoly(m, np.int32(g), 1)
    return m > 0


def clean_source(img, zone):
    """where a cluster may be copied from: blossom-dense, no smooth drape, no warm strings of lights"""
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    g = L.astype(np.float32)
    std = np.sqrt(np.maximum(cv2.blur(g * g, (5, 5)) - cv2.blur(g, (5, 5)) ** 2, 0))
    drape = (L > 74) & (std < 3.5)
    lights = (L > 80) & (b > 14)
    sky = skyness(img) > .5
    bad = cv2.blur((drape | lights).astype(np.float32), (35, 35))
    blos = cv2.blur(((L > 62) & ~drape & ~lights).astype(np.float32), (35, 35))
    sk = cv2.blur(sky.astype(np.float32), (35, 35))
    return zone & (bad < 0.04) & (blos > 0.55) & (sk < 0.35)


def protected(img, kind, ring):
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    g = L.astype(np.float32)
    std = np.sqrt(np.maximum(cv2.blur(g * g, (5, 5)) - cv2.blur(g, (5, 5)) ** 2, 0))
    drape = cv2.morphologyEx(((L > 72) & (std < 4)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    drape = cv2.dilate(drape, np.ones((5, 5), np.uint8))
    lights = cv2.dilate(((L > 78) & (b > 12)).astype(np.uint8), np.ones((5, 5), np.uint8))
    p = (drape > 0) | (lights > 0) | protect_mask(img, kind) | ring
    return p


def sharpness(img):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lap = cv2.Laplacian(g, cv2.CV_32F, ksize=3)
    return cv2.blur(lap * lap, (21, 21))


def fill_ceiling5(img, kind, target_left=0.08, max_tries=8000, seed=1208):
    rng = np.random.default_rng(seed)
    c = CEIL[kind]
    H, W = img.shape[:2]
    out = img.astype(np.float32)
    zone, gap0, ring = canopy_masks(img, c)
    prot = protect_mask(img, kind) | ring
    sky0 = skyness(img)
    behind = cv2.GaussianBlur(cv2.dilate((sky0 > .45).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.7)
    behind *= cv2.GaussianBlur((zone & ~prot).astype(np.float32), (0, 0), 1.5)
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    warm = cv2.blur(((L > 60) & (b > 8)).astype(np.float32), (25, 25))
    shp = sharpness(img)
    src = clean_source(img, zone & ~protect_mask(img, kind)) & (warm < (0.002 if kind == 'wide' else 0.03)) & (shp > np.percentile(shp[zone], 60))
    sy, sx = np.where(src)
    sk = sky0 * (zone & ~prot)
    laid = np.zeros((H, W), np.float32)
    z = zone.sum(); start = (sk > .5).sum() / z
    n = 0
    for i in range(max_tries):
        if i % 50 == 0 and (sk > .5).sum() / z < target_left:
            break
        gy, gx = np.where(sk > .5)
        if len(gy) == 0:
            break
        if i % 25 == 0:
            dens = cv2.blur(sk, (31, 31)); lay = cv2.blur(laid, (21, 21))
        k = rng.integers(len(gy), size=12)
        j = k[np.argmax(dens[gy[k], gx[k]] - 2 * lay[gy[k], gx[k]])]
        ty, tx = gy[j], gx[j]
        r = int(rng.integers(13, 22))
        s = rng.integers(len(sy)); cy, cx = sy[s], sx[s]
        if min(cy, cx, ty, tx) - r < 0 or cy + r >= H or ty + r >= H or cx + r >= W or tx + r >= W:
            continue
        if laid[ty - r:ty + r + 1, tx - r:tx + r + 1].mean() > .3:
            sk[ty, tx] = 0
            continue
        patch = img[cy - r:cy + r + 1, cx - r:cx + r + 1].astype(np.float32)
        if rng.random() < .5: patch = patch[:, ::-1]
        pu8 = np.clip(patch, 0, 255).astype(np.uint8)
        body = ((1 - skyness(pu8)) > .5).astype(np.uint8)
        body = cv2.morphologyEx(body, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
        body = cv2.morphologyEx(body, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
        wl = lab(pu8); wpx = cv2.dilate(((wl[..., 0] * 100 / 255 > 60) & (wl[..., 2] - 128 > 8)).astype(np.uint8), np.ones((5, 5), np.uint8))
        body = body * (1 - wpx)
        a_src = cv2.GaussianBlur(body.astype(np.float32), (0, 0), 0.6)
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1]
        round_ = np.clip((r - np.hypot(yy, xx)) / (r * .18), 0, 1)
        win = (slice(ty - r, ty + r + 1), slice(tx - r, tx + r + 1))
        dst = out[win]
        alpha = a_src * round_ * behind[win] * (1 - laid[win])
        pL = lab(pu8)[..., 0]; dL = lab(np.clip(dst, 0, 255).astype(np.uint8))[..., 0]
        pb, db = pL > 170, dL > 170
        if pb.sum() > 15 and db.sum() > 15:
            patch = patch * np.clip(np.median(dst[db], 0) / np.maximum(np.median(patch[pb], 0), 1), .88, 1.14)
        out[win] = patch * alpha[..., None] + dst * (1 - alpha[..., None])
        sk[win] *= (1 - alpha)
        laid[win] = np.maximum(laid[win], (round_ > .5) * (alpha > .05))
        n += 1
    print(f'{kind}: canopy sky {start * 100:.0f}% -> {(sk > .5).sum() / z * 100:.0f}% ({n} clusters)')
    return np.clip(out, 0, 255).astype(np.uint8)


def add_bulbs(img, before, kind, count, seed=77):
    rng = np.random.default_rng(seed)
    c = CEIL[kind]
    H, W = img.shape[:2]
    zone, gap, ring = canopy_masks(before, c)
    prot = protected(before, kind, ring)
    l = lab(img); L = l[..., 0] * 100 / 255
    ok = zone & ~prot & (L > 35) & (L < 86)                 # on blossom and branch, not on a bright drape or a bulb
    ok = cv2.erode(ok.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    ys, xs = np.where(ok)
    glow = np.zeros((H, W), np.float32); core = np.zeros((H, W), np.float32)
    placed = []
    for _ in range(count * 30):
        if len(placed) >= count:
            break
        i = rng.integers(len(ys)); y, x = ys[i], xs[i]
        if any((y - py) ** 2 + (x - px) ** 2 < 14 ** 2 for py, px in placed):
            continue
        placed.append((y, x))
        s = rng.uniform(.7, 1.15)
        cv2.circle(core, (int(x), int(y)), 1, s, -1, lineType=cv2.LINE_AA)
        glow[y, x] += s
    core = cv2.GaussianBlur(core, (0, 0), 0.5)
    halo = cv2.GaussianBlur(glow, (0, 0), 2.2) * 26 + cv2.GaussianBlur(glow, (0, 0), 5) * 60
    out = img.astype(np.float32)
    amber = np.float32([150, 205, 255])                     # (BGR) the strings' amber glow
    white = np.float32([215, 238, 255])                     # (BGR) the white-hot core
    out = out + halo[..., None] * amber / 255 * 0.9
    out = out * (1 - np.clip(core, 0, 1)[..., None]) + white * np.clip(core, 0, 1)[..., None]
    print(f'{kind}: {len(placed)} fairy bulbs')
    return np.clip(out, 0, 255).astype(np.uint8)


OPEN = dict(x0=523, x1=558, y0=343, post_src=(468, 487), post_x=516, post_y=(304, 428))


def handrail_y(x):
    return 410 - 0.5333 * (x - 470)


def stair_opening(img):
    out = img.astype(np.float32)
    o = OPEN
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    gold = (b > 12) | ((L < 62) & (b > 6))                     # the gold bars and rails (the wall is lavender)
    region = np.zeros(img.shape[:2], bool)
    for x in range(o['x0'], o['x1'] + 1):
        region[o['y0']:int(handrail_y(x) - 3), x] = True
    hole = region & cv2.dilate(gold.astype(np.uint8), np.ones((1, 3), np.uint8)).astype(bool)
    # pass 1: rows that are mostly wall: carry the wall across each run of gold
    for y in range(o['y0'], int(handrail_y(o['x0']))):
        xs = np.arange(o['x0'] - 6, o['x1'] + 1)
        row_hole = hole[y, xs]
        if row_hole.mean() > .6:
            continue
        good = ~row_hole & ~gold[y, xs]
        if good.sum() < 3:
            continue
        for c in range(3):
            out[y, xs[row_hole], c] = np.interp(xs[row_hole], xs[good], out[y, xs[good], c])
        hole[y, xs[row_hole]] = False
    # pass 2: what's left (the rails): from the wall above and below, column by column
    for x in range(o['x0'] - 6, o['x1'] + 1):
        ys = np.arange(o['y0'] - 8, int(handrail_y(x) - 3))
        col_hole = hole[ys, x]
        if not col_hole.any():
            continue
        good = ~col_hole & ~gold[ys, x]
        if good.sum() < 2:
            continue
        for c in range(3):
            out[ys[col_hole], x, c] = np.interp(ys[col_hole], ys[good], out[ys[good], x, c])
    # a whisper of vertical smoothing inside the opening, so the filled wall reads as one plaster surface
    sm = cv2.GaussianBlur(out, (0, 0), sigmaX=0.6, sigmaY=1.2)
    reg = cv2.GaussianBlur(region.astype(np.float32), (0, 0), 0.8)[..., None]
    out = sm * reg + out * (1 - reg)
    # the new post, from the railing's own post on the left
    sx0, sx1 = o['post_src']; py0, py1 = o['post_y']
    post = img[py0:py1, sx0:sx1].astype(np.float32)
    pl = lab(img[py0:py1, sx0:sx1]); pmask = ((pl[..., 2] - 128) > 10).astype(np.float32)
    # keep only the post itself (its widest gold column), not the rail running into it
    colsum = pmask.sum(0); core = colsum > 0.55 * colsum.max()
    xs_ = np.where(core)[0]; keepx = np.zeros_like(core); keepx[max(xs_.min() - 1, 0):xs_.max() + 2] = True
    pmask = pmask * keepx[None, :]
    pmask = cv2.GaussianBlur(pmask, (0, 0), 0.5)[..., None]
    px = o['post_x']
    dst = out[py0:py1, px:px + (sx1 - sx0)]
    out[py0:py1, px:px + (sx1 - sx0)] = post * pmask + dst * (1 - pmask)
    # the stairs' handrail and everything below it, back exactly as it was
    keep = np.zeros(img.shape[:2], bool)
    for x in range(o['x0'] - 10, o['x1'] + 2):
        keep[int(handrail_y(x) - 3):, x] = True
    out[keep] = img[keep]
    return np.clip(out, 0, 255).astype(np.uint8)


CAM = {
    # erase: the old lens (box). side: the right side face (near top, far top, far bottom, near bottom).
    # lens: the brass barrel peeking past the side (centre x, centre y, half width, half height).
    'wide': dict(erase=(681, 579, 708, 616), side=[(681, 579.5), (688.5, 583), (688.5, 622.5), (681, 627.5)],
                 lens=(690.8, 603, 2.6, 7.2), clone=(-40, 2)),
    'tall': dict(erase=(369, 806, 404, 864), side=[(368.5, 812), (377, 816), (377, 852), (368.5, 858)],
                 lens=(379.6, 834, 2.6, 8.0), clone=(-62, 0)),
}


def aim_camera(img, kind):
    c = CAM[kind]
    out = img.copy()
    x0, y0, x1, y1 = c['erase']
    # 1. the old lens off: the rose garland and the wall behind it carried down from just above the camera (the
    #    garland runs up and down there), blended in over a soft edge
    dy, dx = c['clone']
    src = img[y0 + dy:y1 + dy, x0 + dx:x1 + dx].astype(np.float32)
    fm = np.zeros((y1 - y0, x1 - x0), np.float32); fm[2:-2, 2:-2] = 1
    fm = cv2.GaussianBlur(fm, (0, 0), 1.2)[..., None]
    out[y0:y1, x0:x1] = (src * fm + out[y0:y1, x0:x1].astype(np.float32) * (1 - fm)).astype(np.uint8)
    # 2. draw the side and the lens at 8x
    K = 8
    pad = 6
    bx0, by0, bx1, by1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    crop = cv2.resize(out[by0:by1, bx0:bx1], None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    def P(pts): return np.int32([[(x - bx0) * K, (y - by0) * K] for x, y in pts])
    # the colours: the box's own black lacquer and brass, sampled from the camera's back
    if kind == 'wide':
        body = np.float32([30, 26, 26]); trim = np.float32([70, 130, 190]); brass_hi = np.float32([120, 190, 235]); brass_lo = np.float32([30, 80, 130])
    else:
        body = np.float32([28, 36, 52]); trim = np.float32([45, 85, 130]); brass_hi = np.float32([110, 175, 225]); brass_lo = np.float32([28, 70, 115])
    side = c['side']
    m = np.zeros(crop.shape[:2], np.uint8); cv2.fillPoly(m, [P(side)], 255, lineType=cv2.LINE_AA)
    # the side face: lacquer, a touch lighter toward us (the hall's light is in front), darker as it recedes
    h, w = crop.shape[:2]
    xx = np.linspace(0, 1, w)[None, :, None]
    shade = body * (1.25 - 0.35 * np.clip((xx * w / K + bx0 - side[0][0]) / (side[1][0] - side[0][0]), 0, 1))
    a = (m.astype(np.float32) / 255)[..., None]
    crop = shade * a + crop * (1 - a)
    # brass trim on the near corner and along the top and bottom edges
    cv2.line(crop, tuple(P([side[0]])[0]), tuple(P([side[3]])[0]), tuple(float(v) for v in trim), int(K * 0.9), cv2.LINE_AA)
    cv2.line(crop, tuple(P([side[0]])[0]), tuple(P([side[1]])[0]), tuple(float(v) for v in trim * 0.85), int(K * 0.6), cv2.LINE_AA)
    cv2.line(crop, tuple(P([side[3]])[0]), tuple(P([side[2]])[0]), tuple(float(v) for v in trim * 0.7), int(K * 0.6), cv2.LINE_AA)
    # the lens: the outside of a brass barrel, seen from behind as it turns away (no glass shows)
    lx, ly, lw, lh = c['lens']
    cxp, cyp = int((lx - bx0) * K), int((ly - by0) * K)
    lens = np.zeros(crop.shape[:2], np.uint8)
    cv2.ellipse(lens, (cxp, cyp), (int(lw * K), int(lh * K)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    la = (lens.astype(np.float32) / 255)[..., None]
    yy = (np.arange(h)[:, None, None] - cyp) / (lh * K)
    band = np.clip(1 - np.abs(yy + 0.35) * 1.6, 0, 1)            # a highlight band across the upper barrel
    brass = brass_lo + (brass_hi - brass_lo) * band
    crop = brass * la + crop * (1 - la)
    cv2.ellipse(crop, (cxp, cyp), (int(lw * K), int(lh * K)), 0, 0, 360, tuple(float(v) for v in brass_lo * 0.6), int(K * 0.5), cv2.LINE_AA)
    small = cv2.resize(crop, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA)
    # write only what was drawn (the side, its trim, the lens) and the filled-in lens area; nothing else is resampled
    drawn = np.zeros(crop.shape[:2], np.uint8)
    cv2.fillPoly(drawn, [P(side)], 255, lineType=cv2.LINE_AA)
    cv2.ellipse(drawn, (cxp, cyp), (int(lw * K), int(lh * K)), 0, 0, 360, 255, -1, cv2.LINE_AA)
    drawn = cv2.dilate(drawn, np.ones((K, K), np.uint8))
    dm = cv2.resize(drawn, (bx1 - bx0, by1 - by0), interpolation=cv2.INTER_AREA) > 0
    reg = out[by0:by1, bx0:bx1]
    reg[dm] = np.clip(small, 0, 255).astype(np.uint8)[dm]
    out[by0:by1, bx0:bx1] = reg
    return out


def fill_holes(m):
    m = m.astype(np.uint8)
    h, w = m.shape
    ff = m.copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 1)
    return (m | (1 - ff)).astype(bool)


def coat_mask(img, box, post=None, curtain_x=None):
    x0, y0, x1, y1 = box
    l = lab(img[y0:y1, x0:x1]); L = l[..., 0] * 100 / 255; a = l[..., 1] - 128; b = l[..., 2] - 128
    navy = ((L < 45) & (b < 2)) | (L < 24)                  # (the darkest collar and hem shadows too)
    m = cv2.morphologyEx(navy.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    # keep the biggest piece (the coat), fill its holes (the embroidery)
    n, lab_, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1:
        k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); m = (lab_ == k)
    m = fill_holes(m)
    full = np.zeros(img.shape[:2], bool); full[y0:y1, x0:x1] = m
    return full


def ivory_coat(img, m, post_x=None, fur=True, seed=5):
    """navy brocade -> ivory brocade, tone on tone, in the hall's blue-hour light"""
    rng = np.random.default_rng(seed)
    out = img.copy()
    if post_x is not None:
        l0 = lab(img); gold = ((l0[..., 2] - 128) > 8) & (l0[..., 0] * 100 / 255 > 45)
        cols = np.zeros_like(m); cols[:, post_x[0]:post_x[1] + 1] = True
        m = m & ~(cols & gold)
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sub = img[y0:y1, x0:x1]; mm = m[y0:y1, x0:x1]
    l = lab(sub); L = l[..., 0] * 100 / 255; a = l[..., 1] - 128; b = l[..., 2] - 128
    emb = np.clip((L - 30) / 22, 0, 1) * np.clip((b + 2) / 10, 0, 1)          # the gold embroidery
    base = ~(emb > .3) & mm
    # the folds: the navy's own light and shadow, smoothed, stretched onto the ivory's range
    Lb = np.where(base, L, np.nan)
    Lf = cv2.GaussianBlur(np.nan_to_num(Lb, nan=float(np.nanmedian(Lb))).astype(np.float32), (0, 0), 2.5)
    p5, p95 = np.percentile(Lf[mm], 5), np.percentile(Lf[mm], 95)
    shade = np.clip((Lf - p5) / max(p95 - p5, 1), 0, 1)
    detail = L - cv2.GaussianBlur(L.astype(np.float32), (0, 0), 1.2)
    Ln = 52 + 28 * shade + 0.45 * detail - 6 * emb + 3 * emb * np.clip(detail / 6, -1, 1)   # (the cream gown's range: 44-75)
    an = 6 + 2 * emb
    bn = -7 + 11 * emb                                                       # the champagne thread, a touch warmer
    new = np.dstack([np.clip(Ln, 0, 100) * 255 / 100, an + 128, bn + 128]).astype(np.float32)
    rgb = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    al = cv2.GaussianBlur(mm.astype(np.float32), (0, 0), 0.6)[..., None]
    res = rgb * al + sub.astype(np.float32) * (1 - al)
    if fur:
        # white faux fur down the front edge (the coat's left edge, as it hangs) and round the collar
        H, W = mm.shape
        band = np.zeros((H, W), np.float32)
        for yy in range(H):
            xr = np.where(mm[yy])[0]
            if len(xr) == 0: continue
            w_ = 4.5 + 1.5 * np.sin(yy / 5.0) + rng.normal(0, .6)
            band[yy, xr[0]:xr[0] + int(max(w_, 3))] = 1
        top = np.where(mm.any(1))[0][0]
        for xx in range(W):
            yr = np.where(mm[:, xx])[0]
            if len(yr) == 0: continue
            band[yr[0]:min(yr[0] + 6, H), xx] = 1
        band = band * mm
        fib = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), sigmaX=0.5, sigmaY=1.1)
        fa = cv2.GaussianBlur(band, (0, 0), 0.9) * np.clip(0.85 + 0.25 * fib, 0, 1)
        fshade = shade * 0.6 + 0.4
        furL = np.clip(78 + 12 * fshade + 4 * fib, 0, 100)
        fl = np.dstack([furL * 255 / 100, np.full_like(furL, 133), np.full_like(furL, 122)]).astype(np.float32)
        frgb = cv2.cvtColor(np.clip(fl, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        res = frgb * fa[..., None] + res * (1 - fa[..., None])
    out[y0:y1, x0:x1] = np.clip(res, 0, 255).astype(np.uint8)
    return out


BOHO = {'wide': dict(box=(1436, 560, 1480, 712), cords=[[(1449, 574), (1448, 600), (1450, 628), (1452, 646)],
                                                       [(1461, 576), (1462, 604), (1464, 634), (1466, 662)]],
                     flowers=[(1444, 601), (1455, 603), (1468, 606), (1441, 627), (1459, 630), (1471, 633), (1447, 653),
                              (1462, 656), (1474, 660), (1443, 679), (1456, 682), (1469, 686), (1451, 704), (1465, 707)])}


def boho_details(img, kind, seed=11):
    rng = np.random.default_rng(seed)
    c = BOHO[kind]
    x0, y0, x1, y1 = c['box']
    K = 6
    crop = cv2.resize(img[y0:y1, x0:x1], None, fx=K, fy=K, interpolation=cv2.INTER_CUBIC).astype(np.float32)
    def p(x, y): return (int((x - x0) * K), int((y - y0) * K))
    gold_hi, gold, gold_lo = (120, 200, 240), (60, 145, 205), (30, 85, 135)          # BGR, the rack's own gold
    cream, cream_lo = (205, 222, 236), (150, 170, 190)
    for cord in c['cords']:
        pts = np.int32([p(*q) for q in cord])
        cv2.polylines(crop, [pts], False, gold_lo, int(K * 1.0), cv2.LINE_AA)
        cv2.polylines(crop, [pts - [2, 0]], False, gold_hi, int(K * 0.45), cv2.LINE_AA)
        # beads along the cord
        for t in np.linspace(0.12, 0.85, 4):
            seg = t * (len(cord) - 1); i = int(seg); f = seg - i
            bx = cord[i][0] * (1 - f) + cord[i + 1][0] * f; by = cord[i][1] * (1 - f) + cord[i + 1][1] * f
            cv2.circle(crop, p(bx, by), int(K * 0.95), gold, -1, cv2.LINE_AA)
            cv2.circle(crop, (p(bx, by)[0] - 2, p(bx, by)[1] - 2), int(K * 0.35), gold_hi, -1, cv2.LINE_AA)
        # the tassel: a knot, then a fall of silk threads, a little wider at the bottom
        ex, ey = cord[-1]
        cv2.ellipse(crop, p(ex, ey + 0.6), (int(K * 1.1), int(K * 0.9)), 0, 0, 360, gold, -1, cv2.LINE_AA)
        top_w, bot_w, length = 1.2, 2.0, 8.5
        for k in range(14):
            fx = (k / 13 - .5)
            xa = ex + fx * top_w * 2; xb = ex + fx * bot_w * 2 + rng.normal(0, .15)
            col = cream if k % 3 else cream_lo
            cv2.line(crop, p(xa, ey + 1.4), p(xb, ey + 1.4 + length + rng.normal(0, .3)), col, max(1, int(K * 0.32)), cv2.LINE_AA)
    for (fx_, fy_) in c['flowers']:
        if rng.random() < .55:   # a daisy: white petals, a gold heart
            for ang in range(0, 360, 60):
                dx, dy = np.cos(np.radians(ang)) * 0.9, np.sin(np.radians(ang)) * 0.9
                cv2.ellipse(crop, p(fx_ + dx, fy_ + dy), (int(K * .55), int(K * .32)), ang, 0, 360, (236, 240, 246), -1, cv2.LINE_AA)
            cv2.circle(crop, p(fx_, fy_), int(K * .42), (60, 175, 225), -1, cv2.LINE_AA)
        else:                    # a little pink blossom
            for ang in range(0, 360, 72):
                dx, dy = np.cos(np.radians(ang)) * 0.75, np.sin(np.radians(ang)) * 0.75
                cv2.circle(crop, p(fx_ + dx, fy_ + dy), int(K * .5), (178, 160, 232), -1, cv2.LINE_AA)
            cv2.circle(crop, p(fx_, fy_), int(K * .35), (150, 130, 215), -1, cv2.LINE_AA)
    small = cv2.resize(crop, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    # the hall's blue hour falls on them too: pull them a little toward the gown's light (cool, softer)
    l = lab(np.clip(small, 0, 255).astype(np.uint8)); orig = lab(img[y0:y1, x0:x1])
    chg = (np.abs(small - img[y0:y1, x0:x1].astype(np.float32)).sum(2) > 6)[..., None]
    l[..., 2] = l[..., 2] - 6; l[..., 0] = l[..., 0] * 0.95
    cool = cv2.cvtColor(np.clip(l, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    out = img.copy()
    out[y0:y1, x0:x1] = np.where(chg, cool, img[y0:y1, x0:x1])
    return out


TALL_RACK = dict(coats=[[(921, 750), (940, 750), (941, 800), (938, 860), (933, 932), (913, 936), (912, 880), (915, 800)],
                        [(1022, 728), (1046, 728), (1048, 780), (1020, 780)]],
                 sage=[(942, 752), (962, 752), (964, 800), (962, 850), (958, 900), (952, 950), (948, 992),
                       (905, 992), (912, 950), (920, 900), (925, 860), (932, 820), (938, 790)])


def to_sage(img, poly):
    m = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 1)
    l = lab(img); L = l[..., 0] * 100 / 255; a = l[..., 1] - 128; b = l[..., 2] - 128
    fabric = (m > 0) & (b < 2) & (L > 18)                   # its blue-lavender cloth, not its gold appliqué
    w = cv2.GaussianBlur(fabric.astype(np.float32), (0, 0), 0.8)
    ref_a, ref_b = np.median(a[fabric]), np.median(b[fabric])
    na = a + (4 - ref_a) * w                                  # move the cloth's colour onto sage, keep its variation
    nb = b + (1 - ref_b) * w
    nL = L + (50 - np.median(L[fabric])) * 0.5 * w            # and halfway toward the wide sage's depth
    new = np.dstack([np.clip(nL, 0, 100) * 255 / 100, na + 128, nb + 128])
    rgb = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    out = img.copy(); touch = w > 0.002                       # (only the gown's own pixels are written)
    out[touch] = rgb[touch]
    return out


def poly_dark_mask(img, poly, Lmax=42, bmax=4):
    m = np.zeros(img.shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 1)
    l = lab(img); L = l[..., 0] * 100 / 255; b = l[..., 2] - 128
    d = ((L < Lmax) & (b < bmax) & (m > 0)).astype(np.uint8)
    d = cv2.morphologyEx(d, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    return fill_holes(d) & (m > 0)


def finish_all(wide, tall):
    w = fill_ceiling5(wide, 'wide', target_left=0.035); w = add_bulbs(w, wide, 'wide', 130)
    t = fill_ceiling5(tall, 'tall', target_left=0.035); t = add_bulbs(t, tall, 'tall', 140)
    w = stair_opening(w)                                      # (the tall already has its opening)
    w = aim_camera(w, 'wide'); t = aim_camera(t, 'tall')
    w = ivory_coat(w, coat_mask(w, (1505, 508, 1595, 815)), post_x=(1557, 1563))
    w = boho_details(w, 'wide')
    t0 = t
    t = to_sage(t, TALL_RACK['sage'])
    for i, poly in enumerate(TALL_RACK['coats']):
        t = ivory_coat(t, poly_dark_mask(t0, poly), fur=(i == 0))
    return w, t


if __name__ == '__main__':
    d = sys.argv[1]
    w, t = finish_all(cv2.imread(os.path.join(d, 'room-wide.png')), cv2.imread(os.path.join(d, 'room-tall.png')))
    cv2.imwrite(os.path.join(d, 'room-wide.png'), w); cv2.imwrite(os.path.join(d, 'room-tall.png'), t)
    wi = Image.fromarray(cv2.cvtColor(w, cv2.COLOR_BGR2RGB)); ti = Image.fromarray(cv2.cvtColor(t, cv2.COLOR_BGR2RGB))
    wi.save(os.path.join(d, 'room-wide.webp'), 'WEBP', quality=86, method=6)
    ti.save(os.path.join(d, 'room-tall.webp'), 'WEBP', quality=86, method=6)
    Hs = round(1672 / 1.9048); y0 = 22
    wi.crop((0, y0, 1672, y0 + Hs)).resize((1200, 630), Image.LANCZOS).save(os.path.join(d, 'share.jpg'), 'JPEG', quality=88, optimize=True, progressive=True)
    print('finished', d)
