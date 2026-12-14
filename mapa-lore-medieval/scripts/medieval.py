"""Medieval manuscript look: engraved (hatched) figures, parchment scrolls, ribbon banners,
illuminated initials and an ornamental frame. Replaces the modern collage pieces
(halftone cut-outs, paper notes, yellow tags, ransom letters)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import INK, GOLD, RED, BLUE, CREAM, PARCH, W, H, font, to_rgba

SS = 2   # supersampling for PIL drawings


# ------------------------------------------------------------------ engraved figures
def engrave(gray, mask, tint=None, pitch=4.2, ang=32, outline=3):
    """Grayscale picture -> woodcut/engraving: parallel hatch lines whose weight follows the darkness,
    cross-hatching in the deep shadows, an ink contour, a parchment (or gold) body. No halftone, no paper edge."""
    pad = outline + 6
    g = np.pad(gray, pad, constant_values=1.0); m = np.pad(mask, pad).astype(np.float32)
    h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dk = np.clip((1 - g) * 1.15, 0, 1)
    a = math.radians(ang)
    u = (xx * math.cos(a) + yy * math.sin(a)) / pitch
    wob = 0.18 * np.sin(yy / 23 + xx / 31)                    # hand-cut lines are never perfectly straight
    fr = np.abs(((u + wob) % 1) - 0.5)
    line1 = np.clip(((0.5 - fr) - (1 - dk) * 0.5) * pitch * 0.9 + 0.5, 0, 1) * (dk > 0.12)
    a2 = math.radians(-ang - 20)
    u2 = (xx * math.cos(a2) + yy * math.sin(a2)) / (pitch * 1.1)
    fr2 = np.abs((u2 % 1) - 0.5)
    line2 = np.clip(((0.5 - fr2) - (1 - (dk - 0.55) * 2.2) * 0.5) * pitch * 0.9 + 0.5, 0, 1) * (dk > 0.55)
    inkm = np.maximum(line1, line2) * (m > 0.5)
    mb = (m > 0.5).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (outline * 2 + 1, outline * 2 + 1))
    contour = (cv2.dilate(mb, k) - cv2.erode(mb, np.ones((2, 2), np.uint8))).astype(np.float32)
    inkm = np.maximum(inkm, cv2.GaussianBlur(contour, (0, 0), 0.6))
    body = (PARCH if tint is None else np.asarray(tint, np.float32))
    rgb = body[None, None] * (1 - inkm[..., None]) + INK[None, None] * inkm[..., None]
    alpha = np.clip(cv2.GaussianBlur(cv2.dilate(mb, k).astype(np.float32), (0, 0), 0.7), 0, 1)
    return to_rgba(rgb, alpha)


# ------------------------------------------------------------------ parchment scroll
@functools.lru_cache(None)
def scroll(w, h, seed=1):
    """Parchment sheet with rolled ends left and right, burnt edges and a red double rule."""
    roll = 30; pad = 14
    Wd, Hd = w + 2 * roll + 2 * pad, h + 2 * pad + 16
    r = np.random.default_rng(seed)
    body = np.zeros((Hd, Wd), np.uint8)
    x0, x1, y0, y1 = pad + roll, pad + roll + w, pad + 8, pad + 8 + h
    cv2.rectangle(body, (x0, y0), (x1, y1), 1, -1)
    d = cv2.distanceTransform(body, cv2.DIST_L2, 5)
    stain = cv2.GaussianBlur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (0, 0), 18); stain /= stain.std() + 1e-6
    fib = cv2.GaussianBlur(r.normal(0, 1, (Hd, Wd)).astype(np.float32), (0, 0), 1.2)
    shade = 1 - 0.2 * np.exp(-d / 10) - 0.018 * np.clip(stain, 0, 3) + 0.015 * fib
    rgb = CREAM[None, None] * shade[..., None]
    a = body.astype(np.float32)
    im = Image.new("L", (Wd * SS, Hd * SS), 0); dr = ImageDraw.Draw(im)
    for k, inset in enumerate((14, 21)):
        dr.rectangle([(x0 + inset) * SS, (y0 + inset - 4) * SS, (x1 - inset) * SS, (y1 - inset + 4) * SS], outline=255, width=(3 if k == 0 else 1) * SS)
    rule = cv2.resize(np.asarray(im, np.float32) / 255, (Wd, Hd), interpolation=cv2.INTER_AREA) * 0.85
    rgb = rgb * (1 - rule[..., None]) + RED[None, None] * rule[..., None]
    # rolled ends: shaded cylinders with an ink contour and curl at the bottom
    for cx in (x0, x1):
        cyl = np.zeros((Hd, Wd), np.float32)
        cv2.rectangle(cyl, (cx - roll // 2 - 4, y0 - 8), (cx + roll // 2 + 4, y1 + 8), 1.0, -1)
        cv2.ellipse(cyl, (cx, y1 + 8), (roll // 2 + 4, 7), 0, 0, 360, 1.0, -1)
        cv2.ellipse(cyl, (cx, y0 - 8), (roll // 2 + 4, 7), 0, 0, 360, 1.0, -1)
        t = np.clip((np.arange(Wd, dtype=np.float32) - (cx - roll / 2 - 4)) / (roll + 8), 0, 1)
        cyl_shade = 0.62 + 0.5 * np.clip(np.sin(t * math.pi), 0, 1) ** 0.7
        col = CREAM[None, None] * 0.92 * cyl_shade[None, :, None]
        rgb = rgb * (1 - cyl[..., None]) + col * cyl[..., None]
        a = np.maximum(a, cyl)
        edge = cv2.morphologyEx((cyl > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8)).astype(np.float32)
        rgb = rgb * (1 - edge[..., None] * 0.8) + INK[None, None] * edge[..., None] * 0.8
        cv2.ellipse(rgb, (cx, y1 + 8), (roll // 4, 4), 0, 0, 360, tuple(float(v) for v in INK * 0.9), 2)
    # faint shadow so the scroll lifts off the map
    sh = cv2.GaussianBlur(np.roll(np.roll(a, 7, 0), 5, 1), (0, 0), 7) * 0.22
    A = a + sh * (1 - a)
    rgb2 = (rgb * a[..., None] + np.array([40, 30, 20], np.float32) * (sh * (1 - a))[..., None]) / np.maximum(A, 1e-4)[..., None]
    return to_rgba(np.clip(rgb2, 0, 255), np.clip(A, 0, 1))


# ------------------------------------------------------------------ ribbon banner (place names)
@functools.lru_cache(None)
def ribbon(text, size=26, color=None):
    f = font("capsb", size * SS); sp = 3 * SS
    tw = int(sum(f.getlength(c) for c in text) + sp * (len(text) - 1)); th = int(size * SS * 1.15)
    bw, bh = tw + 34 * SS, th + 12 * SS; tail = 26 * SS; drop = 9 * SS
    Wd, Hd = bw + 2 * tail + 8 * SS, bh + drop + 8 * SS
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    bx0, by0 = tail + 4 * SS, 4 * SS; bx1, by1 = bx0 + bw, by0 + bh
    inkc = tuple(int(v) for v in INK) + (255,)
    back = tuple(int(v * 0.82) for v in CREAM) + (255,)
    front = tuple(int(v) for v in (CREAM if color is None else color)) + (255,)
    mid = by0 + drop + bh / 2; fold = tuple(int(v * 0.6) for v in CREAM) + (255,)
    for pts, tri in (([(bx0 + 14 * SS, by0 + drop), (bx0 - tail, by0 + drop), (bx0 - tail + 14 * SS, mid), (bx0 - tail, by1 + drop), (bx0 + 14 * SS, by1 + drop)],
                      [(bx0, by1), (bx0 + 14 * SS, by1), (bx0 + 14 * SS, by1 + drop)]),
                     ([(bx1 - 14 * SS, by0 + drop), (bx1 + tail, by0 + drop), (bx1 + tail - 14 * SS, mid), (bx1 + tail, by1 + drop), (bx1 - 14 * SS, by1 + drop)],
                      [(bx1, by1), (bx1 - 14 * SS, by1), (bx1 - 14 * SS, by1 + drop)])):
        d.polygon(pts, fill=back, outline=inkc, width=3 * SS)       # swallowtail folded behind the band
        d.polygon(tri, fill=fold, outline=inkc, width=2 * SS)
    d.rectangle([bx0, by0, bx1, by1], fill=front, outline=inkc, width=3 * SS)
    x = bx0 + 17 * SS
    for c in text:
        d.text((x, by0 + 4 * SS), c, font=f, fill=inkc); x += f.getlength(c) + sp
    im = im.resize((Wd // SS, Hd // SS), Image.LANCZOS)
    a = np.asarray(im, np.float32); return np.dstack([a[..., :3], a[..., 3] / 255])


# ------------------------------------------------------------------ illuminated initial
@functools.lru_cache(512)
def initial(ch, size, style=0):
    """Gilded square initial: gold leaf ground (or red / blue), ink frame, letter in Uncial with a white-line flourish."""
    grounds = [(GOLD, RED), (RED, GOLD), (BLUE, GOLD)]
    bg, fg = grounds[style % 3]
    s = int(size * 1.25) * SS; Wd = Hd = s + 8 * SS
    im = Image.new("RGBA", (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    inkc = tuple(int(v) for v in INK) + (255,)
    d.rectangle([4 * SS, 4 * SS, 4 * SS + s, 4 * SS + s], fill=tuple(int(v) for v in bg) + (255,), outline=inkc, width=4 * SS)
    d.rectangle([12 * SS, 12 * SS, s - 4 * SS, s - 4 * SS], outline=(250, 240, 210, 170), width=SS)
    for k in range(6):   # little vine flourishes in the corners
        cx, cy = (14 + (k % 2) * (s / SS - 28)) * SS, (14 + (k // 2 % 2) * (s / SS - 28)) * SS
        d.ellipse([cx - 3 * SS, cy - 3 * SS, cx + 3 * SS, cy + 3 * SS], fill=(250, 240, 210, 200))
    f = font("uncial", int(size * 0.95) * SS)
    bb = d.textbbox((0, 0), ch, font=f)
    tx = 4 * SS + (s - (bb[2] - bb[0])) / 2 - bb[0]; ty = 4 * SS + (s - (bb[3] - bb[1])) / 2 - bb[1]
    d.text((tx + 2 * SS, ty + 2 * SS), ch, font=f, fill=(20, 14, 10, 120))
    d.text((tx, ty), ch, font=f, fill=tuple(int(v) for v in fg) + (255,), stroke_width=SS, stroke_fill=inkc)
    im = im.resize((Wd // SS, Hd // SS), Image.LANCZOS)
    a = np.asarray(im, np.float32); out = np.dstack([a[..., :3], a[..., 3] / 255])
    if bg is GOLD:   # gold leaf: diagonal sheen + crackle
        hh, ww = out.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        sheen = 1 + 0.18 * np.sin((xx + yy) / ww * 4.0) + 0.04 * np.random.default_rng(len(ch) + size).normal(0, 1, (hh, ww))
        out[..., :3] = np.clip(out[..., :3] * sheen[..., None], 0, 255)
    return out


# ------------------------------------------------------------------ frame overlay
@functools.lru_cache(None)
def border():
    """Screen-space ornamental frame: double ink rule and corner ornaments, plus burnt parchment edges."""
    im = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(im)
    for inset, wd in ((20, 4), (30, 1.5)):
        d.rectangle([inset * SS, inset * SS, (W - inset) * SS, (H - inset) * SS], outline=255, width=int(wd * SS))
    for cx, cy in ((25, 25), (W - 25, 25), (25, H - 25), (W - 25, H - 25)):
        r = 16
        d.polygon([(cx * SS, (cy - r) * SS), ((cx + r) * SS, cy * SS), (cx * SS, (cy + r) * SS), ((cx - r) * SS, cy * SS)], fill=0, outline=255, width=3 * SS)
        d.ellipse([(cx - 4) * SS, (cy - 4) * SS, (cx + 4) * SS, (cy + 4) * SS], fill=255)
    for cx in (W / 2,):   # small diamond mid-top and mid-bottom
        for cy in (25, H - 25):
            d.polygon([(cx * SS, (cy - 9) * SS), ((cx + 9) * SS, cy * SS), (cx * SS, (cy + 9) * SS), ((cx - 9) * SS, cy * SS)], fill=0, outline=255, width=2 * SS)
    a = cv2.resize(np.asarray(im, np.float32) / 255, (W, H), interpolation=cv2.INTER_AREA)
    clear = np.zeros((H, W), np.float32)
    clear[:30, :] = clear[-30:, :] = 1; clear[:, :30] = clear[:, -30:] = 1   # parchment margin outside the frame
    return a, clear
