"""Illustrated fantasy map, engraved and hand-coloured, drawn once from world.py and cached with 4 mip levels.

Ink layer (grayscale): sea lines, coasts, rivers, multi-row mountain ranges with hatched shadow faces and snow,
illustrated forests (broadleaf / conifer), hills, marshes, drawn sites (castles, towers, villages, the Black Gate,
Barad-dur), Mordor's ash plain, lava and smoke, ships, a sea serpent, a cartouche, a scale bar, a compass rose, lettering.
Wash layer (RGB, half resolution): watercolour tints multiplied over the ink (sea, forests, mountains, Mordor, lava, gold)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, zlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageChops
from lib import font
import world as WD

X0, X1, Y0, Y1, K = WD.X0, WD.X1, WD.Y0, WD.Y1, WD.K
MW = int(round((X1 - X0) * K)); MH = int(round((Y1 - Y0) * K))
CITIES = WD.PLACES
u = K


def M(x, y):
    return ((x - X0) * K, (y - Y0) * K)


def rough(pts, seed, closed=True, amp=0.16, levels=4):
    """Midpoint displacement: turns a sketch polygon into a hand-drawn coast."""
    r = np.random.default_rng(seed); p = [np.array(q, float) for q in pts]
    for lv in range(levels):
        out = []; n = len(p) if closed else len(p) - 1
        for i in range(n):
            a, b = p[i], p[(i + 1) % len(p)]; out.append(a)
            d = b - a; L = np.hypot(*d)
            if L < 0.25 or L > 40: continue
            nrm = np.array([-d[1], d[0]]) / L
            out.append((a + b) / 2 + nrm * r.normal(0, amp * L * (0.8 ** lv)))
        if not closed: out.append(p[-1])
        p = out
    return np.array(p)


def px(arr):
    a = np.asarray(arr, float); return np.stack([(a[:, 0] - X0) * K, (a[:, 1] - Y0) * K], 1)


def _poly_mask(polys, w, h, scale=1.0):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    for q in polys: d.polygon([(x * scale, y * scale) for x, y in q], fill=255)
    return np.asarray(im) > 127


class Ink:
    """Drawing helpers on the big ink image (255 = ink, 0 = bare parchment). Records wash shapes as it goes."""

    def __init__(self, im):
        self.im = im; self.d = ImageDraw.Draw(im)
        self.wash = {}   # name -> list of ("poly", pts) / ("line", pts, width) / ("ell", box)

    def note(self, name, *shape): self.wash.setdefault(name, []).append(shape)

    def hatch(self, poly, ang=60, step=7, width=2, cross=False):
        """Fill a polygon with parallel ink lines (optionally cross-hatched)."""
        q = np.asarray(poly, float); x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
        w, h = int(x1 - x0), int(y1 - y0)
        if w < 3 or h < 3: return
        mk = Image.new("L", (w, h), 0); ImageDraw.Draw(mk).polygon([(x - x0, y - y0) for x, y in q], fill=255)
        ht = Image.new("L", (w, h), 0); dh = ImageDraw.Draw(ht); L = w + h
        for a in ([ang] + ([ang + 70] if cross else [])):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            for t in np.arange(-L, L, step):
                cx, cy = w / 2 - sa * t, h / 2 + ca * t
                dh.line([(cx - ca * L, cy - sa * L), (cx + ca * L, cy + sa * L)], fill=255, width=width)
        self.im.paste(255, (int(x0), int(y0)), ImageChops.multiply(ht, mk))

    def erase(self, poly): self.d.polygon([tuple(p) for p in poly], fill=0)

    def poly(self, pts, width=4, fill=0):
        self.d.polygon([tuple(p) for p in pts], fill=fill)
        self.d.line([tuple(p) for p in list(pts) + [pts[0]]], fill=255, width=width, joint="curve")

    def line(self, pts, width=3): self.d.line([tuple(p) for p in pts], fill=255, width=int(width), joint="curve")


# ------------------------------------------------------------------ glyphs
def mountain(I, cx, cy, s, seed, dark=False, snow=False):
    r = np.random.default_rng(seed)
    hgt = u * s * r.uniform(1.3, 1.85) * (1.15 if dark else 1); half = u * s * r.uniform(0.85, 1.1)
    apex = np.array([cx + r.uniform(-.15, .15) * half, cy - hgt])
    Lb, Rb = np.array([cx - half, cy]), np.array([cx + half, cy])

    def ridge(a, b, n, jag):
        pts = []
        for k in range(1, n):
            t = k / n; p = a + (b - a) * t; d = b - a; nrm = np.array([-d[1], d[0]]) / (np.hypot(*d) + 1e-6)
            pts.append(p + nrm * r.uniform(-jag, jag) * hgt * 0.12)
        return pts
    n = 4 if dark else 3; jag = 1.1 if dark else 0.9
    left = ridge(Lb, apex, n, jag); right = ridge(apex, Rb, n, jag)
    outline = [Lb] + left + [apex] + right + [Rb]
    sb = np.array([cx + half * r.uniform(0.05, 0.3), cy])
    spine = [apex, apex + (sb - apex) * 0.45 + np.array([r.uniform(-.08, .08) * half, 0]), sb]
    I.erase(outline)
    shadow = [apex] + right + [Rb, sb, spine[1]]
    if dark:
        I.d.polygon([tuple(p) for p in shadow], fill=255)
        for k in range(3):   # pale seams in the black rock
            t = 0.25 + k * 0.22; p = apex + (Rb - apex) * t
            I.d.line([tuple(p), tuple(p + (spine[1] - p) * 0.6 + np.array([0, hgt * 0.08]))], fill=0, width=2)
        I.hatch([Lb] + left + [apex, spine[1], sb], ang=60, step=7, width=2)
    else:
        I.hatch(shadow, ang=62, step=6, width=2)
    for k in range(3):   # a few strokes on the lit face
        t = 0.3 + k * 0.2
        p = apex + (Lb - apex) * t
        I.line([tuple(p + np.array([half * 0.12, 4])), tuple(p + np.array([half * 0.32, hgt * 0.16]))], 2)
    if snow and hgt > u * 1.1:
        a = apex + (Lb - apex) * 0.3; b = apex + (Rb - apex) * 0.3
        zz = [tuple(a)] + [tuple(a + (b - a) * t + np.array([0, (6 if i % 2 else -4)])) for i, t in enumerate(np.linspace(0.15, 0.85, 5))] + [tuple(b)]
        cap = [tuple(apex)] + [tuple(p) for p in right if p[1] < b[1]] + zz[::-1]
        I.erase(cap); I.line(zz, 2)
    I.line(outline, 4 if not dark else 5); I.line(spine, 3)
    for k in range(4):   # scree ticks at the foot
        x = cx + r.uniform(-1, 1) * half * 1.1
        I.line([(x, cy + 4), (x + r.uniform(-4, 4), cy + 12)], 2)
    I.note("dark_mtn" if dark else "mtn", "poly", outline)


def hill(I, cx, cy, s, seed, rocky=False):
    r = np.random.default_rng(seed); w = u * s * 1.1; h = u * s * 0.6
    t = np.linspace(math.pi, 2 * math.pi, 18)
    pts = [(cx + math.cos(a) * w, cy + math.sin(a) * h * (1 + (r.uniform(-.15, .15) if rocky else 0))) for a in t]
    I.erase(pts)
    I.hatch(pts[9:] + [(cx, cy)], ang=60, step=6, width=2)
    I.line(pts, 4)
    I.note("hill", "poly", pts)


def tree(I, cx, cy, s, kind, seed):
    r = np.random.default_rng(seed); rr = u * s
    if kind == "dark" and r.random() < 0.6:   # conifer
        I.line([(cx, cy), (cx, cy + rr * 0.5)], 4)
        for wf, yf in [(0.75, 0.15), (0.6, -0.45), (0.42, -1.0)]:
            tri = [(cx - rr * wf, cy + rr * yf), (cx, cy + rr * (yf - 0.85)), (cx + rr * wf, cy + rr * yf)]
            I.erase(tri); I.hatch([tri[1], tri[2], (cx, cy + rr * yf)], ang=70, step=4, width=2); I.line(tri + [tri[0]], 3)
        return
    rr *= 1.25 if kind == "old" else 1.0
    I.line([(cx, cy - rr * 0.1), (cx, cy + rr * 0.75)], 4)
    lobes = [(-0.45, 0.0, 0.62), (0.45, 0.0, 0.62), (0.0, -0.5, 0.68)]
    for dx, dy, rad in lobes:
        x, y, q = cx + dx * rr, cy + dy * rr, rad * rr
        I.d.ellipse([x - q, y - q, x + q, y + q], outline=255, width=3)
    for dx, dy, rad in lobes:
        x, y, q = cx + dx * rr, cy + dy * rr, rad * rr - 3
        I.d.ellipse([x - q, y - q, x + q, y + q], fill=0)
    sh = [(cx + rr * 0.1, cy - rr * 0.9), (cx + rr * 1.0, cy - rr * 0.2), (cx + rr * 0.85, cy + rr * 0.5), (cx + rr * 0.1, cy + rr * 0.55)]
    I.hatch(sh, ang=65, step=5 if kind != "dark" else 3, width=2)
    for dx, dy, rad in lobes:   # re-trace the outer rims over the hatching
        x, y, q = cx + dx * rr, cy + dy * rr, rad * rr
        I.d.arc([x - q, y - q, x + q, y + q], 150 if dx <= 0 else 250, 390 if dx <= 0 else 470, fill=255, width=3)


def site(I, kind, x, y, s):
    cx, cy = M(x, y); S = u * s; d = I.d

    def box(x0, y0, x1, y1, hatch=True, width=4):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; I.erase(pts)
        if hatch: I.hatch([((x0 + x1) / 2, y0), (x1, y0), (x1, y1), ((x0 + x1) / 2, y1)], 70, 5, 2)
        I.line(pts + [pts[0]], width)

    def crenel(x0, x1, y, n=4, h=8):
        wd = (x1 - x0) / (2 * n - 1)
        for k in range(n): box(x0 + 2 * k * wd, y - h, x0 + (2 * k + 1) * wd, y, False, 3)

    def roof(x0, x1, y, h):
        tri = [(x0 - 4, y), ((x0 + x1) / 2, y - h), (x1 + 4, y)]; I.erase(tri); I.hatch([tri[1], tri[2], ((x0 + x1) / 2, y)], 60, 4, 2); I.line(tri + [tri[0]], 3)

    def flag(x0, y0):
        I.line([(x0, y0), (x0, y0 - S * 0.5)], 3); I.poly([(x0, y0 - S * 0.5), (x0 + S * 0.32, y0 - S * 0.42), (x0, y0 - S * 0.33)], 3)

    def solid(pts, slits=()):
        d.polygon([tuple(p) for p in pts], fill=255)
        for (a, b, c_, e) in slits: d.rectangle([a, b, c_, e], fill=0)

    I.note("site", "ell", (cx - S * 1.2, cy - S * 1.6, cx + S * 1.2, cy + S * 0.3))
    if kind == "castle":
        box(cx - S * .55, cy - S * .8, cx + S * .55, cy)
        for sx in (-1, 1):
            box(cx + sx * S * .75 - S * .2, cy - S * 1.05, cx + sx * S * .75 + S * .2, cy); roof(cx + sx * S * .75 - S * .2, cx + sx * S * .75 + S * .2, cy - S * 1.05, S * .45)
        crenel(cx - S * .55, cx + S * .55, cy - S * .8, 4, S * .12); d.arc([cx - S * .15, cy - S * .35, cx + S * .15, cy + S * .05], 180, 360, fill=255, width=4)
        flag(cx + S * .75, cy - S * 1.5)
    elif kind == "minas_tirith":
        for k in range(7):   # seven walls climbing the hill, white tower on top
            wd = S * (1.25 - k * 0.15); yy = cy - k * S * 0.17
            pts = [(cx - wd, yy), (cx - wd, yy - S * .16), (cx + wd, yy - S * .16), (cx + wd, yy)]
            I.erase(pts); I.line(pts, 3)
            for xx in np.linspace(cx - wd + 6, cx + wd - 6, max(2, int(wd / 14))): I.line([(xx, yy - S * .16), (xx, yy - S * .2)], 3)
            I.hatch([(cx + wd * 0.55, yy), (cx + wd, yy), (cx + wd, yy - S * .16), (cx + wd * .55, yy - S * .16)], 70, 4, 2)
        top = cy - 7 * S * 0.17
        box(cx - S * .1, top - S * .9, cx + S * .1, top, True, 3); roof(cx - S * .1, cx + S * .1, top - S * .9, S * .25)
        I.line([(cx - S * .05, cy), (cx + S * .4, top + S * .2)], 4)
    elif kind == "orthanc":
        d.ellipse([cx - S * 1.1, cy - S * .35, cx + S * 1.1, cy + S * .25], outline=255, width=5)
        solid([(cx - S * .22, cy), (cx - S * .16, cy - S * 1.6), (cx - S * .3, cy - S * 1.95), (cx - S * .08, cy - S * 1.75), (cx, cy - S * 2.0),
               (cx + S * .08, cy - S * 1.75), (cx + S * .3, cy - S * 1.95), (cx + S * .16, cy - S * 1.6), (cx + S * .22, cy)], [(cx - 3, cy - S * 1.2, cx + 3, cy - S * 1.05)])
    elif kind == "hall":
        hill(I, cx, cy + 6, s * .9, 5)
        roofp = [(cx - S * .6, cy - S * .3), (cx, cy - S * .75), (cx + S * .6, cy - S * .3)]
        box(cx - S * .5, cy - S * .3, cx + S * .5, cy - S * .02, True, 3); I.erase(roofp); I.hatch(roofp, 30, 4, 2); I.line(roofp + [roofp[0]], 3)
        for sx in (-1, 1): I.line([(cx + sx * S * .1, cy - S * .75), (cx + sx * S * .28, cy - S * .95)], 3)
    elif kind == "holes":
        hill(I, cx, cy, s * 1.1, 9)
        for k, dx in enumerate((-0.55, 0.05, 0.6)):
            x_, y_ = cx + dx * S, cy - S * 0.12 - (0.18 if k == 1 else 0) * S
            d.ellipse([x_ - S * .14, y_ - S * .14, x_ + S * .14, y_ + S * .14], fill=0, outline=255, width=4); d.ellipse([x_ - 3, y_ - 3, x_ + 3, y_ + 3], fill=255)
    elif kind == "village":
        for k, dx in enumerate((-0.5, 0.1, 0.6)):
            x_ = cx + dx * S; y_ = cy - (k % 2) * S * .12
            box(x_ - S * .2, y_ - S * .3, x_ + S * .2, y_, True, 3); roof(x_ - S * .2, x_ + S * .2, y_ - S * .3, S * .3)
    elif kind == "house":
        box(cx - S * .45, cy - S * .5, cx + S * .45, cy, True, 3); roof(cx - S * .45, cx + S * .45, cy - S * .5, S * .4)
        box(cx + S * .5, cy - S * .85, cx + S * .72, cy, True, 3); roof(cx + S * .5, cx + S * .72, cy - S * .85, S * .35)
        d.arc([cx - S * .15, cy - S * .35, cx + S * .15, cy - S * .05], 180, 360, fill=255, width=3)
        for k in range(3): I.line([(cx - S * .75 - k * 6, cy - S * .9), (cx - S * .8 - k * 6, cy)], 2)
    elif kind == "gate":
        d.chord([cx - S * .45, cy - S * .8, cx + S * .45, cy + S * .1], 180, 360, fill=0, outline=255, width=4)
        d.rectangle([cx - S * .45, cy - S * .35, cx + S * .45, cy], fill=0); I.line([(cx - S * .45, cy - S * .35), (cx - S * .45, cy), (cx + S * .45, cy), (cx + S * .45, cy - S * .35)], 4)
        d.chord([cx - S * .25, cy - S * .55, cx + S * .25, cy + S * .1], 180, 360, fill=255)
    elif kind == "ruin":
        box(cx - S * .7, cy - S * .25, cx + S * .7, cy, True, 3)
        for dx in (-0.45, 0.0, 0.45): d.chord([cx + dx * S - S * .15, cy - S * .2, cx + dx * S + S * .15, cy + S * .15], 180, 360, fill=255)
        box(cx - S * .5, cy - S * .7, cx - S * .25, cy - S * .25, True, 3); I.line([(cx - S * .5, cy - S * .7), (cx - S * .4, cy - S * .82), (cx - S * .25, cy - S * .7)], 3)
    elif kind == "black_gate":
        for sx in (-1, 1):
            tx = cx + sx * S * .65
            solid([(tx - S * .22, cy), (tx - S * .18, cy - S * 1.3), (tx - S * .26, cy - S * 1.5), (tx, cy - S * 1.75), (tx + S * .26, cy - S * 1.5), (tx + S * .18, cy - S * 1.3), (tx + S * .22, cy)],
                  [(tx - 2, cy - S * 1.0, tx + 2, cy - S * .85)])
        solid([(cx - S * .45, cy), (cx - S * .45, cy - S * .85), (cx + S * .45, cy - S * .85), (cx + S * .45, cy)])
        for k in range(5): d.line([(cx - S * .35 + k * S * .175, cy - S * .8), (cx - S * .35 + k * S * .175, cy - 4)], fill=0, width=3)
        for k in range(5): d.polygon([(cx - S * .45 + k * S * .2, cy - S * .85), (cx - S * .35 + k * S * .2, cy - S * 1.0), (cx - S * .25 + k * S * .2, cy - S * .85)], fill=255)
    elif kind == "morgul":
        solid([(cx - S * .3, cy), (cx - S * .2, cy - S * 1.2), (cx, cy - S * 1.65), (cx + S * .2, cy - S * 1.2), (cx + S * .3, cy)], [(cx - 3, cy - S * .9, cx + 3, cy - S * .7)])
        d.arc([cx - S * .55, cy - S * 1.9, cx + S * .55, cy - S * 1.2], 200, 340, fill=255, width=3)
    elif kind == "dark_fort":
        hill(I, cx, cy + 4, s, 13, rocky=True)
        solid([(cx - S * .3, cy - S * .2), (cx - S * .25, cy - S * .95), (cx - S * .1, cy - S * .8), (cx, cy - S * 1.15), (cx + S * .12, cy - S * .85), (cx + S * .3, cy - S * .2)])
    elif kind == "havens":
        box(cx - S * .15, cy - S * 1.0, cx + S * .15, cy, True, 3); roof(cx - S * .15, cx + S * .15, cy - S * 1.0, S * .3)
    elif kind == "barad_dur":
        # a mountain of a fortress: rock foot, walled bastion, three stepped tiers, iron crown
        foot = [(cx - S * 1.3, cy), (cx - S * .9, cy - S * .35), (cx - S * .5, cy - S * .45), (cx + S * .5, cy - S * .45), (cx + S * .95, cy - S * .3), (cx + S * 1.3, cy)]
        I.erase(foot); I.hatch(foot, 55, 4, 2, cross=True); I.line(foot, 4)
        solid([(cx - S * .75, cy - S * .4), (cx - S * .7, cy - S * .85), (cx + S * .7, cy - S * .85), (cx + S * .75, cy - S * .4)])
        for k in range(7): d.rectangle([cx - S * .7 + k * S * .21, cy - S * .95, cx - S * .62 + k * S * .21, cy - S * .85], fill=255)
        for (hw, b0, b1) in [(0.48, 0.85, 1.75), (0.34, 1.75, 2.55), (0.22, 2.55, 3.2)]:
            solid([(cx - hw * S, cy - b0 * S), (cx - hw * S * .82, cy - b1 * S), (cx + hw * S * .82, cy - b1 * S), (cx + hw * S, cy - b0 * S)],
                  [(cx + dx * S - 2, cy - (b0 + (b1 - b0) * .35) * S, cx + dx * S + 2, cy - (b0 + (b1 - b0) * .35) * S + 10) for dx in (-hw * .5, 0, hw * .5)])
            for sx in (-1, 1):   # buttress fins
                solid([(cx + sx * hw * S, cy - b0 * S), (cx + sx * (hw + .14) * S, cy - b0 * S - 4), (cx + sx * hw * S * .9, cy - b1 * S * .97)])
        for dx, hh in [(-.2, .55), (-.1, .8), (0, 1.15), (.1, .8), (.2, .55)]:   # iron crown
            solid([(cx + dx * S - S * .05, cy - 3.2 * S), (cx + dx * S, cy - (3.2 + hh) * S), (cx + dx * S + S * .05, cy - 3.2 * S)])
        for sx in (-1, 1):
            solid([(cx + sx * S * .2, cy - 3.2 * S), (cx + sx * S * .42, cy - 3.75 * S), (cx + sx * S * .3, cy - 3.2 * S)])
        I.note("dark_site", "ell", (cx - S * 1.4, cy - S * 4.2, cx + S * 1.4, cy + S * .2))


def puff(I, cx, cy, R, seed):
    """A billowing engraved cloud puff: scalloped rim, a curl inside, hatched underside."""
    r = np.random.default_rng(seed); th = np.linspace(0, 2 * math.pi, 120)
    ph = r.uniform(0, 6); rr = R * (0.9 + 0.13 * np.abs(np.sin(4.5 * th + ph)))
    pts = [(cx + math.cos(a) * q, cy + math.sin(a) * q * 0.82) for a, q in zip(th, rr)]
    I.erase(pts)
    I.hatch([(cx - R, cy + R * .15), (cx + R, cy + R * .15), (cx + R * .7, cy + R * .75), (cx - R * .6, cy + R * .7)], 15, 5, 2)
    I.line(pts + [pts[0]], 4)
    I.d.arc([cx - R * .45, cy - R * .4, cx + R * .25, cy + R * .2], 200, 470, fill=255, width=3)


def volcano(I, x, y, s):
    """Orodruin: broad concave cone, crater rim, glowing lava channels, a smoke column in billows."""
    cx, cy = M(x, y); S = u * s; d = I.d
    H_, B, T = S * 1.35, S * 1.7, S * 0.26
    ts = np.linspace(0, 1, 24)
    left = [(cx - B + (B - T) * t, cy - H_ * t ** 1.7) for t in ts]
    right = [(cx + T + (B - T) * t, cy - H_ * (1 - t) ** 1.7) for t in ts]
    cone = left + right
    # smoke first (behind the cone): billows rising and leaning west
    for k in range(8, 0, -1):
        t = k / 8
        puff(I, cx - S * 1.5 * t ** 1.6, cy - H_ - S * 0.35 - S * 2.6 * t, S * (0.3 + 0.55 * t), 50 + k)
    I.note("smoke", "ell", (cx - S * 2.6, cy - H_ - S * 3.6, cx + S * 0.6, cy - H_))
    I.erase(cone)
    I.hatch(right + [(cx + T * .3, cy)], 58, 4, 2, cross=True)
    I.hatch(left + [(cx - T * .3, cy)], 62, 8, 2)
    for k, xo in enumerate((-0.9, -0.45, 0.35, 0.85)):   # gullies down the flanks
        p0 = (cx + xo * T * 2, cy - H_ * 0.92); p1 = (cx + xo * B * 0.95, cy)
        q = [(p0[0] + (p1[0] - p0[0]) * t + math.sin(t * 6 + k) * 6, p0[1] + (p1[1] - p0[1]) * t) for t in np.linspace(0, 1, 12)]
        I.line(q, 2)
    I.line(cone, 5)
    d.ellipse([cx - T, cy - H_ - T * .35, cx + T, cy - H_ + T * .35], fill=255)            # crater
    d.ellipse([cx - T * .7, cy - H_ - T * .2, cx + T * .7, cy - H_ + T * .2], fill=0)
    I.note("lava", "ell", (cx - T, cy - H_ - T * .5, cx + T, cy - H_ + T * .5))
    for k, (xo, dx) in enumerate(((-0.5, -1.0), (0.4, 0.8), (0.05, 0.2))):                 # lava channels from the rim
        q = [(cx + xo * T + dx * B * 0.85 * t ** 1.3 + math.sin(t * 9 + k) * 10, cy - H_ + T * 0.3 + (H_ - T * .3) * t) for t in np.linspace(0, 1, 30)]
        d.line(q, fill=255, width=16, joint="curve"); d.line(q, fill=0, width=8, joint="curve")
        I.note("lava", "line", q, 36)
    for lv in WD.LAVA:   # flows spreading over the plain
        q = [tuple(p) for p in px(rough(lv, 140, closed=False, amp=0.1, levels=3))]
        d.line(q, fill=255, width=12, joint="curve"); d.line(q, fill=0, width=5, joint="curve")
        I.note("lava", "line", q, 30)


def ship(I, x, y, s, facing):
    cx, cy = M(x, y); S = u * s; f = facing
    hull = [(cx - S * .9 * f, cy - S * .2), (cx + S * .9 * f, cy - S * .25), (cx + S * .6 * f, cy + S * .15), (cx - S * .6 * f, cy + S * .15)]
    I.erase(hull); I.hatch(hull, 20, 4, 2); I.line(hull + [hull[0]], 4)
    I.line([(cx, cy - S * .2), (cx, cy - S * 1.5)], 4)
    sail = [(cx + S * .05 * f, cy - S * 1.4), (cx + S * .7 * f, cy - S * 1.2), (cx + S * .6 * f, cy - S * .45), (cx + S * .05 * f, cy - S * .35)]
    I.erase(sail); I.line(sail + [sail[0]], 3)
    I.hatch([sail[1], sail[2], (cx + S * .4 * f, cy - S * .4), (cx + S * .45 * f, cy - S * 1.25)], 80, 5, 2)
    I.poly([(cx, cy - S * 1.5), (cx - S * .35 * f, cy - S * 1.42), (cx, cy - S * 1.34)], 3)
    for k in range(3): I.d.arc([cx - S * (1.1 - k * .3), cy + S * .1, cx - S * (0.8 - k * .3), cy + S * .3], 200, 340, fill=255, width=3)


def serpent(I, x, y, s):
    cx, cy = M(x, y); S = u * s
    for k in range(3):   # three coils breaking the water
        x0 = cx + (k - 1) * S * 1.1
        I.d.chord([x0 - S * .45, cy - S * .6, x0 + S * .45, cy + S * .6], 180, 360, fill=0)
        I.d.arc([x0 - S * .45, cy - S * .6, x0 + S * .45, cy + S * .6], 180, 360, fill=255, width=5)
        I.d.arc([x0 - S * .25, cy - S * .35, x0 + S * .25, cy + S * .35], 180, 360, fill=255, width=4)
        I.hatch([(x0, cy - S * .6), (x0 + S * .45, cy), (x0 + S * .25, cy), (x0, cy - S * .35)], 60, 4, 2)
        for j in range(3): I.line([(x0 - S * .55 + j * 12, cy + 4), (x0 - S * .45 + j * 12, cy - 4)], 2)
    hx, hy = cx + S * 1.9, cy - S * .7
    head = [(hx - S * .4, cy), (hx - S * .3, hy - S * .1), (hx, hy - S * .3), (hx + S * .45, hy - S * .1), (hx + S * .3, hy + S * .1), (hx, hy + S * .05), (hx - S * .05, cy)]
    I.erase(head); I.hatch(head[3:], 60, 4, 2); I.line(head + [head[0]], 4)
    I.d.ellipse([hx + S * .05, hy - S * .15, hx + S * .13, hy - S * .07], fill=255)
    I.line([(hx + S * .45, hy - S * .1), (hx + S * .7, hy - S * .2), (hx + S * .62, hy - S * .02)], 3)


def compass(I, x, y, R):
    cx, cy = M(x, y); R = R * u; d = I.d
    for k, f in enumerate((1.0, 0.86, 0.6)):
        d.ellipse([cx - R * f, cy - R * f, cx + R * f, cy + R * f], outline=255, width=5 if k == 0 else 2)
    for k in range(72):
        a = k * math.pi / 36; r0 = R * (0.9 if k % 2 else 0.86)
        I.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * R, cy + math.sin(a) * R)], 2)
    for k in range(16):
        a = k * math.pi / 8 - math.pi / 2; rr = R * (1.25 if k % 4 == 0 else 0.95 if k % 2 == 0 else 0.62)
        tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
        l = (cx + math.cos(a + 0.28) * R * .16, cy + math.sin(a + 0.28) * R * .16); r_ = (cx + math.cos(a - 0.28) * R * .16, cy + math.sin(a - 0.28) * R * .16)
        d.polygon([tip, l, (cx, cy)], fill=255); d.polygon([tip, r_, (cx, cy)], fill=0); d.line([tip, r_, (cx, cy), l, tip], fill=255, width=3)
    nx, ny = cx, cy - R * 1.25 - 20   # fleur-de-lis on north
    I.poly([(nx, ny - 70), (nx + 22, ny - 20), (nx, ny), (nx - 22, ny - 20)], 4, fill=255)
    for sx in (-1, 1):
        d.arc([nx + sx * 40 - 30, ny - 60, nx + sx * 40 + 30, ny], 90 if sx > 0 else 270, 270 if sx > 0 else 450, fill=255, width=6)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=255)
    I.note("gold", "ell", (cx - R * .62, cy - R * .62, cx + R * .62, cy + R * .62))


def cartouche(I, x, y, w, h):
    cx, cy = M(x, y); W2, H2 = w * u / 2, h * u / 2; d = I.d
    box = [cx - W2, cy - H2, cx + W2, cy + H2]
    d.rectangle(box, fill=0)
    for ins, wd in [(0, 7), (16, 3), (26, 2)]:
        d.rectangle([box[0] + ins, box[1] + ins, box[2] - ins, box[3] - ins], outline=255, width=wd)
    for sx in (-1, 1):   # scroll curls at the corners, pointed tabs at the sides
        for sy in (-1, 1):
            ox, oy = cx + sx * W2, cy + sy * H2
            for rr in (46, 30, 16): d.arc([ox - rr, oy - rr, ox + rr, oy + rr], 0, 300, fill=255, width=5)
        d.polygon([(cx + sx * (W2 + 70), cy), (cx + sx * W2, cy - 60), (cx + sx * W2, cy + 60)], fill=0, outline=255, width=5)
    I.note("cart", "poly", [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])])
    f = font("uncial", 128); t = "Terra-média"; tw = f.getlength(t)
    d.text((cx - tw / 2, cy - H2 + 70), t, font=f, fill=255)
    f2 = font("caps", 54); t2 = "NA TERCEIRA ERA DO SOL"; tw2 = sum(f2.getlength(c) for c in t2) + 10 * (len(t2) - 1); xx = cx - tw2 / 2
    for c in t2: d.text((xx, cy + 20), c, font=f2, fill=235); xx += f2.getlength(c) + 10
    bx0, by = cx - W2 * 0.7, cy + H2 - 160; seg = (W2 * 1.4) / 5   # scale bar
    for k in range(5):
        d.rectangle([bx0 + k * seg, by, bx0 + (k + 1) * seg, by + 26], fill=255 if k % 2 == 0 else 0, outline=255, width=3)
    f3 = font("caps", 44)
    for k, lab in enumerate(["0", "", "50", "", "", "100"]):
        if lab: d.text((bx0 + k * seg - f3.getlength(lab) / 2, by + 36), lab, font=f3, fill=235)
    d.text((cx - f3.getlength("LÉGUAS") / 2, by + 90), "LÉGUAS", font=f3, fill=235)


# ------------------------------------------------------------------ build
def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    if os.path.exists(f"{cache}/map0.png"): return load(cache)
    w, h = MW, MH
    land_rings = [px(rough(WD.LAND, 1))] + [px(rough(q, 10 + i, amp=0.2)) for i, q in enumerate(WD.ISLANDS)]
    lake_rings = [px(rough(q, 30 + i, amp=0.14, levels=3)) for i, q in enumerate(WD.LAKES.values())]
    land = _poly_mask(land_rings, w, h) & ~_poly_mask(lake_rings, w, h)
    regs = {k: px(rough(q, 50 + i, amp=0.06, levels=3)) for i, (k, q) in enumerate(WD.REGIONS.items())}
    mordor = (_poly_mask([regs["mordor"]], w, h) & land) if "mordor" in regs else np.zeros((h, w), bool)
    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(8, 2.2), (19, 1.8), (32, 1.5), (48, 1.3), (66, 1.1)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 5 * np.sin(xx / 46) + 3 * np.sin(xx / 13 + yy / 90)) % 22) - 11) < 1.1
    inkm = np.maximum(inkm, wav * (dist > 84) * 0.42); del wav, dist
    inkm = np.maximum(inkm, (land & ~mordor) * (np.abs(((xx + yy * 0.3) % 22) - 11) < 1.0) * 0.26)
    inkm = np.maximum(inkm, mordor * (np.abs(((xx + yy) % 11) - 5.5) < 1.1) * 0.55)          # Gorgoroth: dark ash
    inkm = np.maximum(inkm, mordor * (np.abs(((xx - yy) % 11) - 5.5) < 1.0) * 0.4)
    del xx, yy
    st = np.random.default_rng(4).random((h, w), dtype=np.float32) > 0.985
    inkm = np.maximum(inkm, mordor * st * 0.9); del st
    I = Ink(Image.fromarray((inkm * 255).astype(np.uint8))); del inkm
    d = I.d
    r = np.random.default_rng(8)
    # rivers
    for i, (name, pts) in enumerate(WD.RIVERS.items()):
        q = px(rough(pts, 70 + i, closed=False, amp=0.12, levels=3)); n = len(q)
        for j in range(n - 1): d.line([tuple(q[j]), tuple(q[j + 1])], fill=0, width=int(3 + 6 * j / max(1, n - 2) + 12))
        for j in range(n - 1): d.line([tuple(q[j]), tuple(q[j + 1])], fill=255, width=int(3 + 6 * j / max(1, n - 2)), joint="curve")
        I.note("river", "line", [tuple(p) for p in q], 18)
    # marshes
    for (mx, my) in WD.MARSHES:
        cx, cy = M(mx, my)
        for k in range(3): I.line([(cx - 30 + k * 22, cy), (cx - 22 + k * 22, cy)], 3)
        for k in range(4):
            bx = cx + r.uniform(-30, 30)
            for a in (-25, 0, 25): I.line([(bx, cy - 6), (bx + a * .5, cy - 26)], 2)
        I.note("marsh", "ell", (cx - 50, cy - 40, cx + 50, cy + 20))
    clear = [(M(x, y), u * s * 1.4) for k, x, y, s in WD.SITES]   # keep-clear zones around drawn sites

    def is_clear(px_, py_, extra=1.0):
        return all(math.hypot(px_ - c[0], py_ - c[1]) > rr * extra for c, rr in clear)

    trees = []
    for i, (name, poly) in enumerate(WD.FORESTS.items()):
        q = px(rough(poly, 90 + i, amp=0.1, levels=3)); fm = _poly_mask([q], w, h)
        kind = WD.FOREST_KIND.get(name, "old")
        I.note("forest_" + kind, "poly", [tuple(p) for p in q])
        x0, y0 = q.min(0); x1, y1 = q.max(0); step = 0.78 * u
        for row, yy_ in enumerate(np.arange(y0, y1, step * 0.62)):
            for xx_ in np.arange(x0, x1, step):
                cx = xx_ + r.uniform(-.25, .25) * step + (step / 2 if row % 2 else 0); cy = yy_ + r.uniform(-.15, .15) * step
                if 0 <= int(cy) < h and 0 <= int(cx) < w and fm[int(cy), int(cx)] and is_clear(cx, cy):
                    trees.append((cy, "t", cx, r.uniform(0.3, 0.38), kind))
    peaks = []
    for name, pts in WD.MOUNTAINS.items():
        q = np.asarray(pts, float); seg = np.hypot(*np.diff(q, axis=0).T); Lc = np.concatenate([[0], np.cumsum(seg)])
        dark = name in WD.DARK_RANGES; snow = name in WD.SNOW_RANGES
        for k, s_ in enumerate(np.arange(0, Lc[-1] + 1e-6, 1.05)):
            x = np.interp(s_, Lc, q[:, 0]); y = np.interp(s_, Lc, q[:, 1])
            j = int(min(len(seg) - 1, max(0, np.searchsorted(Lc, s_, side="right") - 1))); dv = (q[j + 1] - q[j]) / (seg[j] + 1e-9); nrm = np.array([-dv[1], dv[0]])
            sd = zlib.crc32(f"{name}{k}".encode())
            for off, sz in ((-0.55, r.uniform(0.75, 1.05)), (0.5, r.uniform(0.9, 1.3))):
                X, Y = M(x + nrm[0] * off * (1 if k % 2 else 0.6), y + nrm[1] * off * (1 if k % 2 else 0.6))
                if is_clear(X, Y, 0.8): peaks.append((Y, "m", X, sz, sd + int(off * 10), dark, snow))
            if not dark and k % 2 == 0:
                for off in (-1.5, 1.5):
                    X, Y = M(x + nrm[0] * off, y + nrm[1] * off)
                    if is_clear(X, Y, 0.8): peaks.append((Y, "h", X, r.uniform(0.32, 0.45), sd + 99))
    for name, (x, y, sz) in WD.PEAKS.items():
        if name == "orodruin": continue
        X, Y = M(x, y); peaks.append((Y, "m", X, sz, 7 + len(name), False, name == "erebor"))
    for name, hs in WD.HILLS.items():
        for k, (x, y, sz) in enumerate(hs):
            X, Y = M(x, y); peaks.append((Y, "h", X, sz, zlib.crc32(f"{name}{k}".encode())))
    for it in sorted(trees + peaks, key=lambda t: t[0]):
        if it[1] == "t": tree(I, it[2], it[0], it[3], it[4], int(it[2] * 7 + it[0]))
        elif it[1] == "h": hill(I, it[2], it[0], it[3], it[4], rocky=True)
        else: mountain(I, it[2], it[0], it[3], it[4], dark=it[5], snow=it[6])
    # Orodruin: crater, lava runs, a towering smoke plume drifting towards Barad-dur
    volcano(I, *WD.PEAKS["orodruin"])
    # coastlines (after glyphs so the shore stays crisp), then sites and decoration on top
    for q in land_rings + lake_rings:
        qq = np.vstack([q, q[:1]]); d.line([tuple(p) for p in qq], fill=255, width=6 if len(q) > 200 else 4, joint="curve")
    for k, x, y, s in WD.SITES: site(I, k, x, y, s)
    for x, y, s, f in WD.SHIPS: ship(I, x, y, s, f)
    serpent(I, *WD.SERPENT)
    compass(I, *WD.COMPASS)
    cartouche(I, *WD.CARTOUCHE)

    def label(text, x, y, fname, size, sp):
        f = font(fname, size); X, Y = M(x, y)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1); X -= tw / 2; Y -= size * 0.6
        halo = max(6, size // 7); x_ = X
        for c in text: d.text((x_, Y), c, font=f, fill=0, stroke_width=halo, stroke_fill=0); x_ += f.getlength(c) + sp
        x_ = X
        for c in text: d.text((x_, Y), c, font=f, fill=235); x_ += f.getlength(c) + sp
    for lb in WD.LABELS: label(*lb)

    a = np.asarray(I.im, np.float32) / 255
    cv2.imwrite(f"{cache}/map0.png", (255 - a * 230).astype(np.uint8)); del a
    # ---- watercolour wash (half resolution, RGB multipliers)
    hw, hh = w // 2, h // 2
    wash = np.ones((hh, hw, 3), np.float32)
    rg = np.random.default_rng(12)
    grain = cv2.GaussianBlur(rg.normal(0, 1, (hh, hw)).astype(np.float32), (0, 0), 9); grain /= grain.std()
    fine = cv2.GaussianBlur(rg.normal(0, 1, (hh, hw)).astype(np.float32), (0, 0), 2); fine /= fine.std()

    def mask_of(name, grow=0):
        im = Image.new("L", (hw, hh), 0); dd = ImageDraw.Draw(im)
        for sh in I.wash.get(name, []):
            if sh[0] == "poly": dd.polygon([(x / 2, y / 2) for x, y in sh[1]], fill=255)
            elif sh[0] == "line": dd.line([(x / 2, y / 2) for x, y in sh[1]], fill=255, width=int(sh[2] / 2))
            else: dd.ellipse([v / 2 for v in sh[1]], fill=255)
        m = np.asarray(im, np.float32) / 255
        if grow: m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (grow * 2 + 1, grow * 2 + 1)))
        return m

    def tint(m, col, strength=1.0, soft=6, pool=0.35):
        """Watercolour: soft edges, pigment pooling at the rim, uneven granulation."""
        m = np.clip(cv2.GaussianBlur(m, (0, 0), soft), 0, 1)
        rim = np.clip(m * (1 - m) * 4, 0, 1)
        a = np.clip(m * (0.85 + 0.12 * grain + 0.05 * fine) + rim * pool, 0, 1) * strength
        c = np.asarray(col, np.float32) / 255
        wash[:] = wash * (1 - a[..., None]) + wash * c[None, None] * a[..., None]

    landh = cv2.resize(land.astype(np.uint8), (hw, hh), interpolation=cv2.INTER_AREA).astype(np.float32)
    dsea = cv2.distanceTransform((landh < 0.5).astype(np.uint8), cv2.DIST_L2, 5)
    tint(1 - landh, (196, 214, 214), 0.9, 3, 0)
    tint((1 - landh) * np.clip(1 - dsea / 60, 0, 1), (150, 182, 186), 0.8, 4, 0)      # deeper colour hugging the coast
    tint(cv2.resize(mordor.astype(np.uint8), (hw, hh)).astype(np.float32), (150, 128, 112), 0.95, 8)
    tint(mask_of("mtn", 6), (214, 192, 160), 0.85)
    tint(mask_of("hill", 4), (218, 204, 168), 0.7)
    tint(mask_of("dark_mtn", 4), (128, 110, 100), 0.5)
    tint(mask_of("forest_dark", 10), (150, 170, 128), 0.95)
    tint(mask_of("forest_old", 10), (172, 192, 140), 0.9)
    tint(mask_of("forest_gold", 10), (232, 196, 112), 0.95)
    tint(mask_of("marsh"), (176, 186, 150), 0.8)
    tint(mask_of("river"), (168, 196, 204), 0.8, 2, 0)
    tint(mask_of("lava"), (236, 112, 52), 1.0, 5, 0.6)
    tint(mask_of("smoke"), (168, 158, 150), 0.55, 10)
    tint(mask_of("dark_site"), (120, 102, 94), 0.4, 16)
    tint(mask_of("gold"), (232, 190, 96), 0.9, 2)
    tint(mask_of("cart"), (246, 236, 210), 1.0, 2, 0)
    if "condado" in regs:
        tint(cv2.resize((_poly_mask([regs["condado"]], w, h) & land).astype(np.uint8), (hw, hh)).astype(np.float32), (196, 214, 150), 0.8)
    np.save(f"{cache}/wash.npy", np.clip(wash, 0, 1).astype(np.float16))
    # paint layers (half resolution), one per region, swept in on cue
    for i, (k, q) in enumerate(regs.items()):
        cm = cv2.resize((_poly_mask([q], w, h) & land).astype(np.uint8) * 255, (hw, hh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        rg2 = np.random.default_rng(5 + i)
        stt = cv2.blur(rg2.normal(0, 1, cm.shape).astype(np.float32), (61, 3)); stt /= stt.std()
        rgh = cv2.GaussianBlur(rg2.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
        am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rgh * 0.25 - 0.1, 0, 1)
        am *= 1 - 0.35 * (cv2.GaussianBlur(rg2.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
        np.save(f"{cache}/paint_{k}_a.npy", am.astype(np.float16)); np.save(f"{cache}/paint_{k}_s.npy", np.clip(1 + 0.05 * stt, 0.85, 1.1).astype(np.float16))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3): mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    paint = {k: (np.load(f"{cache}/paint_{k}_a.npy").astype(np.float32), np.load(f"{cache}/paint_{k}_s.npy").astype(np.float32)) for k in WD.REGIONS}
    paint["_wash"] = np.load(f"{cache}/wash.npy").astype(np.float32)
    return mips, paint


def region_bounds(k):
    q = np.asarray(WD.REGIONS[k], float); return q[:, 1].min(), q[:, 1].max()


def preview(level=2):
    """Coloured preview of the whole map (ink x wash), for checking."""
    from lib import BOARD, INK
    mips, paint = build()
    g = mips[level].astype(np.float32) / 255
    wsh = cv2.resize(paint["_wash"], (g.shape[1], g.shape[0]), interpolation=cv2.INTER_AREA)
    rgb = (BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])) * wsh
    return np.clip(rgb, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    import time; t = time.time()
    build(); print(MW, MH, round(time.time() - t, 1), "s")
    cv2.imwrite(os.path.join(HERE, "out_atlas_preview.png"), cv2.cvtColor(preview(), cv2.COLOR_RGB2BGR))
