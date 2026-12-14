"""A jornada do Um Anel - lore map animation (example story). One engraved parchment map of Middle-earth,
a keyframed camera, collage pieces pinned to places. Map coordinates are world units (see world.py)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base     # timing, cue(), pieces, cards, sfx helpers
import world as WD
import medieval as mv

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
SFX = []


def sfx(name, at, vol=1.0): SFX.append((name, int(at), vol))


A = atlas
MIPS = PAINT = None
PAPER = SPECKS = None
P = base.P
PL = WD.PLACES
BOL, BRI, VAL, MOR, AMH = PL["bolsao"], PL["bri"], PL["valfenda"], PL["moria"], PL["amon_hen"]
ORO, BAR, MT = PL["orodruin"], PL["barad_dur"], PL["minas_tirith"]


# ------------------------------------------------------------------ camera
def C(x, y, z):
    X, Y = A.M(x, y); return (X, Y, z)


SH0 = C(25.5, 22.4, 0.78); SH = C(25.5, 22.2, 0.9)
WIDE = C(45, 36, 0.29); WIDE2 = C(45, 36, 0.3)
MORD = C(73.5, 46.5, 0.62); ROUTE1 = C(31.5, 22.4, 0.72); RIV = C(42.5, 22.8, 0.95)
MORIA = C(40.5, 30.5, 0.95); AMONH = C(55.5, 40.2, 0.95); ROUTE2 = C(64, 44, 0.6)
DOOM = C(72, 48.6, 0.95); DOOM2 = C(72, 48.6, 1.02)

KEYS = [(0, SH0), (STARTS[1] - 4, SH), (STARTS[1] + 30, WIDE), (cue(1, "sauron", -10), WIDE), (cue(1, "mordor", 0), MORD),
        (STARTS[2], MORD), (STARTS[2] + 26, ROUTE1), (STARTS[3], ROUTE1), (STARTS[3] + 16, RIV),
        (STARTS[4], RIV), (STARTS[4] + 16, MORIA), (STARTS[5], MORIA), (STARTS[5] + 18, AMONH),
        (STARTS[6], AMONH), (STARTS[6] + 18, ROUTE2), (STARTS[7], ROUTE2), (STARTS[7] + 18, DOOM),
        (cue(7, "destruido", 4), DOOM2), (cue(7, "destruido", 34), WIDE), (DUR, WIDE2)]


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
    return KEYS[-1][1]


def S(x, y, c, dx=0, dy=0):
    X, Y = A.M(x, y)
    return ((X - c[0]) * c[2] + W / 2 + dx, (Y - c[1]) * c[2] + H / 2 + dy)


# regions painted with a south -> north sweep: (region, start frame, colour)
PAINTS = []


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L; Az = z / sL
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])
    Mw = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
    cv *= cv2.warpAffine(PAINT["_wash"], Mw, (W, H), flags=cv2.INTER_LINEAR, borderValue=(1, 1, 1))   # watercolour
    for reg, t0, color, op in PAINTS:
        if f < t0: continue
        YA, YS = PAINT[reg]
        My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
        a = cv2.warpAffine(YA, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
        if a.max() <= 0: continue
        sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
        p = min(1, (f - t0) / 16)
        if p < 1:
            ytop, ybot = A.region_bounds(reg)
            y_lo = A.M(0, ybot)[1]; y_hi = A.M(0, ytop)[1]; thr = y_lo + (y_hi - y_lo) * p
            ys = (np.arange(H, dtype=np.float32) - H / 2) / z + cy
            a = a * np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
        a = (a * op)[..., None]
        col = color[None, None] / 255 * sh[..., None]
        cv[:] = cv * (1 - a) + cv * col * a


# ------------------------------------------------------------------ elements
def E(kind, at, **k):
    k.update(kind=kind, at=int(at)); return k


def anchor(el, c):
    if "ll" in el: return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]; i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1]); p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]; return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9): return
    t = f - at; key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip"):
        x, y = anchor(el, c)
        if x < -500 or x > W + 500 or y < -500 or y > H + 500: return
        if k == "piece": img = P[el["name"]]["img"]
        elif k == "sheet": img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip": img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else: img = base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc)
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / (el["end"] - at)); pos, ang = bez_point(pts, min(1, p))
        img = P[el["name"]]["img"]
        place(cv, img, pos[0] + bx + el.get("dx", 0), pos[1] + by + el.get("dy", 0), el.get("ang", 0) + math.sin(t / 3) * 4, slap(t))
    elif k == "title":
        x, y = anchor(el, c); n = int(t * el.get("cps", 1.0)) + 1; text = el["text"]
        col = tuple(el["color"].tolist()) if "color" in el else (36, 28, 22)
        if el.get("dropcap"):   # illuminated initial for the first letter, the rest is written after it
            ini = mv.initial(text[0], el["dc"], el.get("dcs", 0))
            place(cv, ini, el["dcx"], el["dcy"], 0, slap(t)); text = text[1:]; n -= 1
        if n > 0:
            draw_text(cv, text, x, y, el.get("font", "book"), el["size"], color=col, n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c); lines = el["text"].split("\n"); n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0), color=tuple(el.get("color", INK).tolist()) if "color" in el else (36, 28, 22))
            n -= len(l)
            if n <= 0: break
    elif k == "ink":
        dur = el.get("dur", 12); frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"): st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0)); rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c); r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        elif "splash" in el:
            x, y = anchor(el, c); st = []
            for a_ in (-150, -110, -70, -30):
                a = math.radians(a_); st.append(np.array([(x + math.cos(a) * 28, y + math.sin(a) * 22), (x + math.cos(a) * 52, y + math.sin(a) * 40)]))
        else:
            st = [spline(el["pts"], 20)]
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))


ROMAN = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]


def card(b, lines, until, h=None, note=None, fig=None):
    """Chapter card, top-left: a parchment scroll, red chapter heading, an illuminated initial, lines written by quill."""
    s = STARTS[b]
    h = h or (118 + max(2, len(lines)) * 64 + (78 if note else 0))
    els = [E("sheet", s, x=410, y=58 + h / 2, w=640, h=h, seed=80 + b, ang=-0.5, until=until),
           E("title", s + 2, x=130, y=92, text=fig or f"CAPÍTULO {ROMAN[b]}", size=24, font="capsb", sp=5, color=RED, cps=2, until=until)]
    for i, (text, at) in enumerate(lines):
        kw = dict(dropcap=True, dc=96, dcx=196, dcy=196, dcs=b % 3) if i == 0 else {}
        els.append(E("title", at, x=268 if i < 2 else 130, y=136 + i * 64, text=text, size=54, font="book", until=until, **kw))
    if note:
        els.append(E("note", note[1], x=140, y=136 + max(2, len(lines)) * 64 + 8, text=note[0], size=54, ang=-2, color=RED, until=until))
    return els


def build():
    global MIPS, PAINT, PAINTS
    for name, pic, sc, kw in [("ring_m", fg.ring(), 0.62, dict(tint=np.array([236, 196, 96], np.float32))),
                              ("ring_s", fg.ring(), 0.34, dict(tint=np.array([236, 196, 96], np.float32))),
                              ("hobbit_m", fg.hobbit(), 0.62, {}), ("hobbit_s", fg.hobbit(), 0.36, {}),
                              ("wizard_m", fg.wizard(), 0.55, {}), ("tower_m", fg.fortress(), 0.5, {}), ("tower_broken", fg.fortress(True), 0.5, {}),
                              ("sword_m", fg.sword(), 0.5, {})]:
        P[name] = base.piece_from(pic, sc, **kw)
    MIPS, PAINT = atlas.build()
    PAINTS = [("condado", cue(0, "condado", -4), GOLD, 0.6), ("mordor", cue(1, "mordor", -4), np.array([184, 74, 58], np.float32), 0.45)]
    els = []
    # ---- beat 1: Na Terceira Era, um hobbit do Condado herdou um anel.
    e1 = STARTS[1]
    els += card(0, [("Um hobbit,", cue(0, "hobbit", -4)), ("um anel.", cue(0, "anel", -4))], e1)
    els += [
        E("ransom", cue(0, "terceira", -4), x=1240, y=900, text="TERCEIRA ERA", size=92, seed=5, every=3, until=e1 + 6),
        E("piece", cue(0, "hobbit", -2), name="hobbit_m", ll=BOL, dx=250, dy=-70, ang=-3, until=e1 + 4),
        E("fig", cue(0, "condado", 2), ll=BOL, dx=0, dy=60, text="BOLSÃO", size=26, until=e1 + 4),
        E("piece", cue(0, "anel", -2), name="ring_m", ll=BOL, dx=520, dy=40, ang=8, until=e1 + 4),
        E("ink", cue(0, "anel", 8), path=[(BOL[0] + 5.9, BOL[1] + 1.6), (BOL[0] + 7.6, BOL[1] + 2.2), (BOL[0] + 9.8, BOL[1] + 1.4)], w=5, dur=8, until=e1),
        E("note", cue(0, "anel", 8), ll=BOL, dx=430, dy=170, text="só um anel?", size=66, ang=-5, until=e1),
        E("ink", cue(0, "anel", 2), pts=[(72, 248), (300, 243), (330, 250)], w=30, color=YEL, style="highlight", dur=8, until=e1),
    ]
    # ---- beat 2: Era o Um Anel, forjado por Sauron em Mordor.
    e2 = STARTS[2]; s2 = STARTS[1]
    arc = [BOL, (40, 14), (58, 16), (70, 28), (ORO[0] - 0.4, ORO[1] - 2.6)]
    els += card(1, [("O Um Anel.", cue(1, "um", -4)), ("Feito em Mordor.", cue(1, "mordor", -8))], e2)
    els += [
        E("ink", cue(1, "anel", -4), path=arc, dashed=True, w=5, dur=cue(1, "sauron", -4) - cue(1, "anel", -4), arrow=True, until=cue(1, "mordor", 0)),
        E("piece", cue(1, "forjado", -2), name="ring_s", ll=ORO, dx=-10, dy=-150, ang=-6, until=e2),
        E("fig", cue(1, "forjado", 4), ll=ORO, dx=-230, dy=10, text="MONTE DA PERDIÇÃO", size=24, until=e2),
        E("piece", cue(1, "sauron", -2), name="tower_m", ll=BAR, dx=10, dy=-250, ang=1, until=e2),
        E("fig", cue(1, "sauron", 4), ll=BAR, dx=10, dy=70, text="SAURON", size=30, until=e2),
        E("note", cue(1, "mordor", 6), ll=BAR, dx=-80, dy=260, text="lugar simpático.", size=58, ang=-4, color=RED, until=e2),
    ]
    # ---- beat 3: Frodo partiu para Valfenda.
    e3 = STARTS[3]; s3 = STARTS[2]
    route = [BOL, (31, 22.6), BRI, (39.5, 21.6), VAL]
    els += card(2, [("Rumo a", s3 + 6), ("Valfenda.", cue(2, "valfenda", -6))], e3)
    els += [
        E("fig", s3 + 8, ll=BOL, dx=-10, dy=-180, text="FRODO", size=26, until=cue(2, "partiu", 10)),
        E("mover", cue(2, "partiu", -4), end=cue(2, "valfenda", 6), name="hobbit_s", path=route, dy=-70, until=e3 + 20),
        E("ink", cue(2, "partiu", -2), path=route, dashed=True, w=5, dur=cue(2, "valfenda", 6) - cue(2, "partiu", -2), until=e3 + 20),
        E("ink", cue(2, "valfenda", 4), circle=VAL, r=(50, 38), seed=3, w=5, dur=10, until=STARTS[4]),
        E("fig", cue(2, "valfenda", 8), ll=VAL, dx=60, dy=70, text="VALFENDA", size=26, until=STARTS[4]),
    ]
    # ---- beat 4: Lá, nove caminhantes formaram a Sociedade do Anel.
    e4 = STARTS[4]; s4 = STARTS[3]
    els += card(3, [("A Sociedade", s4 + 6), ("do Anel.", cue(3, "sociedade", -2))], e4)
    els += [
        E("sheet", cue(3, "nove", -6), x=1450, y=740, w=520, h=360, seed=33, ang=1.5, until=e4),
        E("ransom", cue(3, "nove", -2), x=1450, y=690, text="9", size=210, seed=7, every=2, until=e4),
        E("title", cue(3, "caminhantes", -4), x=1450, y=830, text="CAMINHANTES", size=44, font="capsb", sp=6, anchor="mt", until=e4),
        E("note", cue(3, "anel", 4), x=300, y=840, text="nove contra um.", size=64, ang=-4, until=e4),
        E("piece", cue(3, "formaram", -2), name="sword_m", x=1760, y=700, ang=-24, until=e4),
    ]
    # ---- beat 5: Em Moria, Gandalf caiu.
    e5 = STARTS[5]; s5 = STARTS[4]
    els += card(4, [("Moria.", cue(4, "moria", -6))], e5, note=("ponte errada.", cue(4, "caiu", 6)))
    els += [
        E("ink", cue(4, "moria", 4), circle=MOR, r=(52, 40), seed=11, w=5, dur=10, until=e5),
        E("fig", cue(4, "moria", 8), ll=MOR, dx=0, dy=72, text="MORIA", size=26, until=e5),
        E("piece", cue(4, "gandalf", -2), name="wizard_m", ll=MOR, dx=330, dy=-60, ang=-2, until=cue(4, "caiu", 0)),
        E("fig", cue(4, "gandalf", 4), ll=MOR, dx=330, dy=130, text="GANDALF", size=28, until=e5),
        E("piece", cue(4, "caiu", 0), name="wizard_m", ll=MOR, dx=360, dy=40, ang=-78, until=e5),
        E("ink", cue(4, "caiu", 2), path=[(MOR[0] + 6.2, MOR[1] - 2.2), (MOR[0] + 6.6, MOR[1] + 0.6)], arrow=True, head=22, w=5, dur=8, until=e5),
        E("ink", cue(4, "caiu", 6), cross=MOR, r=24, w=7, dur=6, until=e5),
    ]
    # ---- beat 6: Em Amon Hen, a Sociedade se partiu.
    e6 = STARTS[6]; s6 = STARTS[5]
    els += card(5, [("Amon Hen:", cue(5, "amon", -6)), ("fim da Sociedade.", cue(5, "partiu", -10))], e6)
    els += [
        E("ink", cue(5, "hen", 0), circle=AMH, r=(48, 38), seed=13, w=5, dur=10, until=e6),
        E("fig", cue(5, "hen", 4), ll=AMH, dx=-40, dy=70, text="AMON HEN", size=26, until=e6),
        E("ink", cue(5, "partiu", -4), path=[(AMH[0] - 0.8, AMH[1] - 0.2), (AMH[0] - 4.5, AMH[1] - 1.4), (AMH[0] - 9, AMH[1] - 1.2)], arrow=True, w=5, dur=12, until=e6),
        E("ink", cue(5, "partiu", 0), path=[(AMH[0] + 0.8, AMH[1] - 0.4), (AMH[0] + 3.4, AMH[1] - 2.4), (AMH[0] + 6.2, AMH[1] - 2.0)], arrow=True, w=5, dur=12, until=e6),
        E("ink", cue(5, "partiu", 4), path=[(AMH[0] - 0.2, AMH[1] + 0.8), (AMH[0] - 1.2, AMH[1] + 3.4), (AMH[0] - 3.6, AMH[1] + 5.0)], arrow=True, w=5, dur=12, until=e6),
        E("note", cue(5, "partiu", 8), ll=AMH, dx=260, dy=150, text="drama.", size=80, ang=-6, until=e6),
    ]
    # ---- beat 7: Frodo e Sam seguiram para Mordor.
    e7 = STARTS[7]; s7 = STARTS[6]
    trek = [AMH, (63, 37.6), (66, 38.6), (69.6, 41.2), (68.6, 44.5), (69.8, 47.4), (73.5, 48.6), (ORO[0] - 0.6, ORO[1] + 0.2)]
    els += card(6, [("Frodo e Sam:", cue(6, "frodo", -4)), ("para Mordor.", cue(6, "mordor", -8))], e7)
    els += [
        E("mover", cue(6, "seguiram", -6), end=cue(6, "mordor", 14), name="hobbit_s", path=trek, dy=-70, until=e7 + 8),
        E("ink", cue(6, "seguiram", -4), path=trek, dashed=True, w=5, dur=cue(6, "mordor", 14) - cue(6, "seguiram", -4), arrow=True, until=e7 + 8),
        E("fig", cue(6, "sam", 0), ll=AMH, dx=20, dy=-140, text="FRODO + SAM", size=26, until=e7),
        E("note", cue(6, "mordor", 8), ll=(66, 38.6), dx=-40, dy=-120, text="a pé.", size=70, ang=-5, until=e7),
    ]
    # ---- beat 8: E no Monte da Perdição, o Anel foi destruído.
    s8 = STARTS[7]
    els += card(7, [("Monte da", s8 + 6), ("Perdição.", cue(7, "perdicao", -6))], cue(7, "destruido", 30))
    els += [
        E("piece", s8 + 6, name="tower_m", ll=BAR, dx=-60, dy=-250, ang=1, until=cue(7, "destruido", 0)),
        E("piece", cue(7, "destruido", 0), name="tower_broken", ll=BAR, dx=-60, dy=-230, ang=-6),
        E("piece", cue(7, "anel", -4), name="ring_m", ll=ORO, dx=0, dy=-230, ang=-8, until=cue(7, "destruido", -2)),
        E("ink", cue(7, "anel", 0), path=[(ORO[0], ORO[1] - 2.6), (ORO[0], ORO[1] - 1.2)], arrow=True, head=22, w=6, dur=8, color=RED, until=cue(7, "destruido", 10)),
        E("ink", cue(7, "destruido", -2), splash=True, ll=ORO, dy=-120, w=6, color=RED, dur=6, until=cue(7, "destruido", 40)),
        E("ink", cue(7, "destruido", 0), circle=ORO, r=(70, 50), seed=21, w=6, dur=10, color=RED),
        E("sheet", cue(7, "anel", -2), x=1020, y=900, w=980, h=230, seed=90, ang=0.8),
        E("title", cue(7, "anel", 0), x=620, y=816, text="O Anel foi", size=52, font="book", cps=1.4),
        E("ransom", cue(7, "destruido", -4), x=1020, y=942, text="DESTRUÍDO.", size=96, seed=6, every=2),
        E("ink", cue(7, "destruido", 22), pts=[(600, 1000), (1020, 994), (1440, 1002)], w=24, color=YEL, style="highlight", dur=10),
        E("note", cue(7, "destruido", 40), x=960, y=390, text="tchau, Sauron.", size=60, ang=-5),
    ]
    els = [e for e in els if e.get("until", 1) > 0]
    for i, e in enumerate(els): e["id"] = ("m", i)
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"): continue
        if k in ("piece", "clip") and e.get("slap", True): sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"): sfx("slap", at, 0.35)
        elif k == "title": sfx("type", at, 0.45)
        elif k == "note": sfx("marker", at, 0.55)
        elif k == "ink": sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.35 if e.get("style") == "highlight" else 0.45)
        elif k == "mover": sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,": sfx("slap", at + i * e.get("every", 3), 0.38)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40: sfx("slide", f0, 0.35)
    for reg, t0, _, _ in PAINTS: sfx("scribble", t0, 0.4)
    return els


ELS = []


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper(); SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS: draw_el(el, cv, sf, c)
    ba, clear = mv.border()
    cv[:] = cv * (1 - clear[..., None]) + (BOARD * 0.96)[None, None] * clear[..., None]
    cv[:] = cv * (1 - ba[..., None]) + INK[None, None] * ba[..., None]
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
