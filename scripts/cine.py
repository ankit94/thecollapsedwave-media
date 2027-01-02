"""cine: light, depth, water and weather for the story films. In a story file write
    from cine import *        instead of   from storykit import *
Everything in storykit still works, but every shape is now lit from one side and people are redrawn with real hands and clothes.
`python3 cine.py` lists every helper with its arguments. How to build a shot, back to front:
  1 light(dx, dy, key, shade)  first line of every shot and again whenever the light changes: where it comes from and its two colours
  2 the far layer: sky + clouds + sun_disc + ridge + pine, or room() indoors; then mist, water or window_light
  3 each character or big prop in its own `with solid(c, ...) as g:` and drawn on g, with contact() under whatever touches the ground
  4 something close to the lens, out of focus: `with solid(c, blur=6) as g:`
  5 motes, rain or a Flow element on top
Mark a draw function with  fast = lambda t, T: True while something moves quickly  to get motion blur there.
finish() (glow, vignette, painted grain) runs on every frame by itself.
"""
import functools
import math
from contextlib import contextmanager

import cairocffi as cairo
import cv2
import numpy as np

import storykit as sk
from storykit import *  # noqa: F401,F403
from storykit import H, TAU, W, clamp, layer, mixc, rgba
from clips import element, plate  # noqa: F401  (Flow clips: plate(c, NAME, t) a place, element(c, NAME, t) light or weather on black)

cv2.setNumThreads(1)
LIGHT = {}


def light(dx=-.5, dy=-.8, key="#fff1d6", shade="#2b2350", k=1.0):
    """Where light comes from (screen direction, y down: -.5, -.8 is upper left), the colour of light and of shadow, strength."""
    n = math.hypot(dx, dy) or 1
    LIGHT.update(d=(dx / n, dy / n), key=key, shade=shade, k=k)


light()


# ---------- noise ----------
@functools.lru_cache(None)
def fbm(seed=1, n=1024, lo=3, octaves=5, gain=.55):
    """Tileable cloud noise, 0..1."""
    f = np.fft.fftfreq(n) * n
    r = np.hypot(*np.meshgrid(f, f))
    spec = np.zeros_like(r)
    for o in range(octaves):
        c = lo * 2 ** o
        spec += gain ** o * np.exp(-((r - c) / (c * .45)) ** 2) / math.sqrt(c)
    ph = np.random.default_rng(seed).uniform(0, TAU, (n, n))
    z = np.fft.ifft2(spec * np.exp(1j * ph)).real
    z = (z - z.mean()) / z.std()
    return np.clip(z / 5 + .5, 0, 1).astype(np.float32)


def samp(tile, u, v):
    """Sample a tile with wrap; u, v in tiles."""
    n = tile.shape[0]
    return cv2.remap(tile, ((u % 1) * n).astype(np.float32), ((v % 1) * n).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def a8(arr):
    n = arr.shape[0]
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, arr.shape[1])
    b = np.zeros((n, st), np.uint8)
    b[:, :arr.shape[1]] = np.clip(arr * 255, 0, 255)
    return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_A8, arr.shape[1], n, st)


@functools.lru_cache(None)
def _paint_tiles():
    """Gouache: short angled brush marks plus slow pigment drift; (darker, lighter) masks."""
    out = []
    for s in (11, 12):
        r = np.random.default_rng(s)
        z = np.zeros((1024, 1024), np.float32)
        for ang, a in ((20, 1.0), (-35, .8), (70, .5)):
            k = np.zeros((61, 61), np.float32)
            d = np.array([math.cos(math.radians(ang)), math.sin(math.radians(ang))]) * 26
            cv2.line(k, tuple(int(v) for v in 30 - d), tuple(int(v) for v in 30 + d), 1.0, 3, cv2.LINE_AA)
            n = r.normal(0, 1, (1024, 1024)).astype(np.float32)
            n = np.pad(n, 64, mode="wrap")
            n = cv2.filter2D(cv2.GaussianBlur(n, (0, 0), 1.0), -1, k / k.sum())[64:-64, 64:-64]
            z += a * n / n.std()
        z = z / z.std() * .6 + (fbm(s, lo=2) - .5) * 5 * .6
        out.append(a8(np.clip(z * .33 + .12, 0, 1)))
    return out


def _tile(i):
    p = cairo.SurfacePattern(_paint_tiles()[i])
    p.set_extend(cairo.EXTEND_REPEAT)
    return p


# ---------- lit shapes (replaces storykit's flat fill and stroke) ----------
S = .5


def _swell(a, cap):
    """How much each pixel of a silhouette faces the light (-1..1) if it were puffed up like a cushion."""
    D = cv2.distanceTransform((a > 127).astype(np.uint8), cv2.DIST_L2, 3)
    R = min(cap, float(D.max()))
    if R < 3:
        return None
    z = cv2.GaussianBlur(R * np.sin(np.minimum(D / R, 1) * math.pi / 2), (0, 0), max(1.2, R * .22))
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=.125), cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=.125)
    lx, ly = LIGHT["d"]
    return -(gx * lx + gy * ly) / np.sqrt(1 + gx * gx + gy * gy)


@contextmanager
def flat():
    """Shapes drawn inside get no light of their own (use with solid(puff=...), to light several shapes as one)."""
    k, LIGHT["k"] = LIGHT["k"], 0
    yield
    LIGHT["k"] = k


def _relief(c, col, k=1.0, stroke=None, cap=58):
    """Light overlay for the current path: (surface, x, y) or None. The path swells like a cushion and is lit from LIGHT."""
    k *= LIGHT["k"]
    if k <= 0:
        return None
    ex = c.stroke_extents() if stroke else c.path_extents()
    q = [c.user_to_device(x, y) for x in ex[::2] for y in ex[1::2]]
    x0, x1 = max(-50, min(p[0] for p in q) - 4), min(W + 50, max(p[0] for p in q) + 4)
    y0, y1 = max(-50, min(p[1] for p in q) - 4), min(H + 50, max(p[1] for p in q) + 4)
    if min(x1 - x0, y1 - y0) < 20:
        return None
    x0, y0 = math.floor(x0), math.floor(y0)
    w, h = int((x1 - x0) * S) + 2, int((y1 - y0) * S) + 2
    m = cairo.ImageSurface(cairo.FORMAT_A8, w, h)
    mc = cairo.Context(m)
    mc.set_matrix(c.get_matrix() * cairo.Matrix(S, 0, 0, S, -x0 * S, -y0 * S))
    mc.append_path(c.copy_path())
    if stroke:
        mc.set_line_width(stroke)
        mc.set_line_cap(cairo.LINE_CAP_ROUND)
        mc.set_line_join(cairo.LINE_JOIN_ROUND)
        mc.stroke()
    else:
        mc.fill()
    m.flush()
    a = np.frombuffer(m.get_data(), np.uint8).reshape(h, m.get_stride())[:, :w]
    s = _swell(a, cap * S)
    if s is None:
        return None
    al = np.clip(np.where(s > 0, s * .62, -s * .85) * k, 0, .9) * (a / 255.)
    hi = np.array(mixc(col, LIGHT["key"], .7)[:3], np.float32)
    lo = np.array(mixc(tuple(v * .5 for v in rgba(col)[:3]), LIGHT["shade"], .45)[:3], np.float32)
    rgb = np.where((s > 0)[..., None], hi, lo) * al[..., None] * 255
    ov = np.dstack([rgb[..., ::-1], al * 255]).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(ov.tobytes()), cairo.FORMAT_ARGB32, w, h), x0, y0


def _lay(c, r):
    c.save()
    c.identity_matrix()
    c.translate(r[1], r[2])
    c.scale(1 / S, 1 / S)
    c.set_source_surface(r[0])
    c.paint()
    c.restore()


def _finish(c, col, tex, shade, k=1.0):
    solid_col = rgba(col)
    c.set_source_rgba(*solid_col)
    r = _relief(c, col, k) if solid_col[3] > .6 else None
    if not (tex or shade or r):
        c.fill()
        return
    x0, y0, x1, y1 = c.path_extents()
    c.fill_preserve()
    c.save()
    c.clip()
    if shade:
        dx, dy, q = shade
        cx, cy, rr = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2
        g = cairo.LinearGradient(cx - dx * rr, cy - dy * rr, cx + dx * rr, cy + dy * rr)
        d = mixc(tuple(v * .45 for v in solid_col[:3]), LIGHT["shade"], .4)
        g.add_color_stop_rgba(.2, *d[:3], 0)
        g.add_color_stop_rgba(1, *d[:3], q * .8)
        c.set_source(g)
        c.paint()
    if r:
        _lay(c, r)
    t = clamp(.07 + .30 * (tex or 0), .07, .17) if solid_col[3] > .6 else 0
    lum = .3 * solid_col[0] + .6 * solid_col[1] + .1 * solid_col[2]
    if t:
        c.set_source_rgba(*mixc(col, LIGHT["shade"], .55)[:3], t * 1.5)
        c.mask(_tile(0))
        c.set_source_rgba(*mixc(col, LIGHT["key"], .5)[:3], t * (.35 + .9 * min(1, lum * 1.6)))
        c.mask(_tile(1))
    c.restore()


def sky(c, stops, tex=.06):
    """Vertical wash over the whole frame, with faint brush marks."""
    c.save()
    c.identity_matrix()
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, col in stops:
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.paint()
    for i, q in ((0, LIGHT["shade"]), (1, LIGHT["key"])):
        c.set_source_rgba(*rgba(q)[:3], tex)
        c.mask(_tile(i))
    c.restore()


def line(c, pts, w, col, smooth=True):
    """Stroke; rounded and lit when wider than 12."""
    sk.path(c, pts, False, 1.0 if smooth else 0.0)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgba(col))
    r = _relief(c, col, .9, stroke=w) if w > 12 and rgba(col)[3] > .6 else None
    c.stroke()
    if r:
        _lay(c, r)


def box(c, x, y, w, h, col, r=0, tex=0.0, shade=None):
    """Rectangle with top left corner (x, y), corner radius r."""
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()
    _finish(c, col, tex, shade, .45)               # flat things: a worn edge, not a pillow


sk._finish, sk.line, sk.box, sk.sky = _finish, line, box, sky    # people, trees and props in storykit now use these


# ---------- better people ----------
def tube(c, pts, ws, col, tex=.1, k=1.0):
    """Tapered limb, stem or tail through the points; ws = width at each point."""
    P, WD, m = [], [], len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(m - 1, i + 2)]
        for j in range(7 if i < m - 2 else 8):
            u = j / 7
            f = lambda a, b, d, e: .5 * (2 * b + (d - a) * u + (2 * a - 5 * b + 4 * d - e) * u * u + (3 * b - a - 3 * d + e) * u ** 3)
            P.append((f(p0[0], p1[0], p2[0], p3[0]), f(p0[1], p1[1], p2[1], p3[1])))
            WD.append(sk.lerp(ws[i], ws[i + 1], u * u * (3 - 2 * u)) / 2)
    L, R = [], []
    for i, (x, y) in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        L.append((x - dy / n * WD[i], y + dx / n * WD[i]))
        R.append((x + dy / n * WD[i], y - dx / n * WD[i]))
    a1 = math.atan2(P[-1][1] - P[-2][1], P[-1][0] - P[-2][0])
    a0 = math.atan2(P[0][1] - P[1][1], P[0][0] - P[1][0])
    c.new_sub_path()
    for q in L:
        c.line_to(*q)
    c.arc_negative(P[-1][0], P[-1][1], WD[-1], a1 + math.pi / 2, a1 - math.pi / 2)
    for q in R[::-1]:
        c.line_to(*q)
    c.arc_negative(P[0][0], P[0][1], WD[0], a0 + math.pi / 2, a0 - math.pi / 2)
    c.close_path()
    _finish(c, col, tex, None, k)


def band(c, a, b, w0, w1, col):
    """Flat cuff or strap across a limb, from a to b."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n / 2, dx / n / 2
    poly(c, [(a[0] + nx * w0, a[1] + ny * w0), (b[0] + nx * w1, b[1] + ny * w1), (b[0] - nx * w1, b[1] - ny * w1), (a[0] - nx * w0, a[1] - ny * w0)], col, .05)


def hand(c, x, y, ang, s, skin, kind="relaxed", flip=1):
    """Hand at the wrist (x, y) pointing along ang (degrees, 90 = down). s = palm width. kind relaxed | open | fist."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(ang - 90))
    c.scale(flip, 1)
    spread, ln = dict(relaxed=(5, .75), open=(15, .95), fist=(3, .28))[kind]
    for i in range(4):
        a = math.radians((i - 1.5) * spread)
        bx = (i - 1.5) * s * .24
        q = ln * (.88, 1, .96, .76)[i] * s
        tube(c, [(bx, s * .62), (bx + math.sin(a) * q, s * .68 + math.cos(a) * q)], [s * .27, s * .23], skin, .05, .7)
    blob(c, [(-s * .44, 0), (-s * .52, s * .5), (-s * .4, s * .86), (s * .4, s * .86), (s * .52, s * .5), (s * .44, 0), (0, -s * .22)], skin, .06)
    a = math.radians(-48 if kind != "fist" else -12)
    tube(c, [(-s * .34, s * .26), (-s * .34 + math.sin(a) * s * .55, s * .3 + math.cos(a) * s * .55)], [s * .32, s * .25], skin, .05, .8)
    c.restore()


def person(c, x, ground, h, ps="stand", face=1, coat="#e0a030", pants="#2f3350", skin="#e9b690", hair="#3a2430", hairdo="short",
           shoes="#241c2c", scarf=None, skirt=False, mood=0.0, eyes="open", view="side", coat_len=0.07, light=None, wind=0.0,
           blink=0.0, arms="both", build=1.0, shorts=None, beard=None, hands="relaxed", look=0.0):
    """storykit's person, redrawn: tapered limbs, real hands, cuffs, collar, fuller face. Same arguments and joints, plus
    shorts=colour (bare legs in skin colour below), beard=colour (moustache and beard), hands relaxed|open|fist,
    hairdo "fringe" (bald on top, hair round the sides), look -1..1 (front view: where the eyes point).
    Bare feet when shoes == skin."""
    p = sk.POSES[ps] if isinstance(ps, str) else ps
    f, front = face, view != "side"
    f2 = -f if front else f
    _d, lerp = sk._d, sk.lerp
    thigh, shin, torso, up, low = .205 * h, .205 * h, .27 * h, .15 * h, .14 * h
    wl, wa, r = .078 * h * build, .060 * h * build, .112 * h
    if shorts:
        pants = skin

    def leg(q, ff):
        a, b = _d(q[0], thigh, ff), _d(q[0] - q[1], shin, ff)
        return a, (a[0] + b[0], a[1] + b[1])
    k1, a1 = leg(p["leg"], f)
    k2, a2 = leg(p["leg2"] if not front else tuple(-v if i == 0 else v for i, v in enumerate(p["leg2"])), f2)
    drop = max(a1[1], a2[1], k1[1] * .9, k2[1] * .9) + .022 * h
    P = (x, ground - max(drop, .07 * h + p["seat"] * h))
    add = lambda u, v: (u[0] + v[0], u[1] + v[1])
    tx, ty = _d(p["lean"], torso, f)
    N = (P[0] + tx, P[1] - ty)
    Sh = (lerp(P[0], N[0], .9), lerp(P[1], N[1], .9))
    hx, hy = _d(p["lean"] * .55 + p["head"], .135 * h, f)
    Hc = (N[0] + hx, N[1] - hy)
    off, hipo, bb = (.098 * h * f, .035 * h * f, 0) if front else (0, 0, p["lean"] * .25)

    def arm(q, ff, sx):
        s0 = (Sh[0] + sx, Sh[1] + .014 * h)
        e = add(s0, _d(q[0] + bb, up, ff))
        return s0, e, add(e, _d(q[0] + q[1] + bb, low, ff))
    A1 = arm(p["arm"], f, off)
    A2 = arm(p["arm2"] if not front else tuple(-v for v in p["arm2"]) if p["arm2"][0] < 0 else p["arm2"], f2, -off)
    j = dict(hip=P, neck=N, head=Hc, hand=A1[2], hand2=A2[2], foot=add(P, a1), foot2=add(P, a2),
             back=(lerp(P[0], N[0], .75) - f * .07 * h, lerp(P[1], N[1], .75)), knee=add(P, k1), r=r, elbow=A1[1])
    dark = lambda col, k=.3: mixc(tuple(v * (1 - k * .5) for v in rgba(col)[:3]), LIGHT["shade"], k * .7)

    def draw_arm(A, col, sk_col, ff):
        ang = math.degrees(math.atan2(A[2][1] - A[1][1], A[2][0] - A[1][0]))
        bend = (p["arm"][1] if A is A1 else p["arm2"][1]) * ff
        hand(c, A[2][0], A[2][1], ang, wa * .92, sk_col, hands, 1 if (bend <= 0) == (math.cos(math.radians(ang - 90)) >= 0) else -1)
        tube(c, [A[0], A[1], (lerp(A[1][0], A[2][0], .97), lerp(A[1][1], A[2][1], .97))], [wa * 1.25, wa * 1.02, wa * .92], col)
        q = lambda u: (lerp(A[1][0], A[2][0], u), lerp(A[1][1], A[2][1], u))
        band(c, q(.84), q(.985), wa * 1.02, wa * 1.04, mixc(col, "#ffffff", .10))

    def draw_leg(k, a, col, ff, ox, sh_col, short):
        hp, kn, an = (P[0] + ox, P[1]), (P[0] + ox + k[0], P[1] + k[1]), (P[0] + ox + a[0], P[1] + a[1])
        sa = math.atan2(an[1] - kn[1], an[0] - kn[0]) - math.pi / 2
        bare = shoes == skin
        tube(c, [hp, kn, an], [wl * 1.35, wl * (1.0 if not bare else .92), wl * (.86 if not bare else .58)], col)
        c.save()
        c.translate(*an)
        c.rotate(clamp(sa, -1.5, 1.5) * .8)
        c.scale(ff, 1)
        if front:
            blob(c, [(-.026 * h, -.022 * h), (-.038 * h, .030 * h), (-.030 * h, .046 * h), (.034 * h, .050 * h), (.046 * h, .034 * h), (.026 * h, -.022 * h)], sh_col, .1)
            for i in range(4 if bare else 0):
                circle(c, (.032 - .019 * i) * h, (.046 - .002 * i) * h, (.0115 - .001 * i) * h, mixc(sh_col, "#ffffff", .08))
        elif bare:
            blob(c, [(-.034 * h, -.012 * h), (-.040 * h, .020 * h), (.01 * h, .026 * h), (.080 * h, .026 * h), (.088 * h, .010 * h), (.045 * h, -.008 * h), (.022 * h, -.034 * h)], sh_col, .08)
            for i in range(3):
                circle(c, (.088 - .012 * i) * h, (.018 + .003 * i) * h, .0095 * h, mixc(sh_col, "#ffffff", .08))
        else:
            blob(c, [(-.042 * h, -.02 * h), (-.046 * h, .022 * h), (.02 * h, .026 * h), (.086 * h, .026 * h), (.088 * h, .004 * h), (.045 * h, -.012 * h), (.03 * h, -.034 * h)], sh_col, .1)
            line(c, [(-.044 * h, .024 * h), (.086 * h, .026 * h)], .010 * h, mixc(sh_col, "#000000", .4))
        c.restore()
        if not bare:
            q = lambda u: (lerp(kn[0], an[0], u), lerp(kn[1], an[1], u))
            band(c, q(.84), q(.95), wl * .98, wl * 1.0, mixc(col, "#ffffff", .07))
        if short:
            q = lambda u: (lerp(hp[0], kn[0], u), lerp(hp[1], kn[1], u))
            tube(c, [hp, q(.45), q(.86)], [wl * 1.5, wl * 1.5, wl * 1.55], short)
    if arms == "near":
        draw_arm(A1, coat, skin, f)
        return j
    if arms != "none" and not front:
        draw_arm(A2, dark(coat), dark(skin, .22), f)
    draw_leg(k2, a2, dark(pants) if not front else pants, f2, -hipo, dark(shoes) if not front else shoes, shorts and (dark(shorts) if not front else shorts))
    draw_leg(k1, a1, pants, f, hipo, shoes, shorts)
    if scarf:
        tail = [add(N, (0, -.01 * h))]
        for i in range(1, 5):
            tail.append(add(tail[0], (-f * h * (.05 + .055 * wind) * i, h * (.055 - .03 * wind) * i + sk.wob(i * .3 + wind * .7, 1.0, .012 * h * (.3 + wind)))))
        tube(c, tail, [.036 * h, .044 * h, .048 * h, .052 * h, .054 * h], dark(scarf, .2))
    if hairdo == "long" and view != "back":
        blob(c, [add(Hc, (-f * .7 * r, -.5 * r)), add(Hc, (f * .2 * r, 0)), add(N, (f * .02 * h, .05 * h)),
                 add(N, (-f * (.09 + .08 * wind) * h, .12 * h)), add(Hc, (-f * (1.05 + .5 * wind) * r, .6 * r))], dark(hair, .15), .15)
    u = (N[0] - P[0]) / torso, (N[1] - P[1]) / torso
    n = (-u[1] * f, u[0] * f)
    pt = lambda al, o: (P[0] + u[0] * al * h + n[0] * o * h * build, P[1] + u[1] * al * h + n[1] * o * h * build)
    th = ((k1[0] + (k2[0] if not front else -k1[0])) / 2, (k1[1] + k2[1]) / 2)
    L = math.hypot(*th) or 1
    q = .5 if L > .05 * h else 0
    dn = (lerp(-u[0], th[0] / L, q), lerp(-u[1], th[1] / L, q))
    cl, fl = coat_len + (.09 if skirt else 0), .03 if skirt else .012
    hem = lambda o, e=0: (P[0] + dn[0] * (cl + e) * h + n[0] * o * h, P[1] + dn[1] * (cl + e) * h + n[1] * o * h)
    if front:
        pts = [pt(.278, .045), pt(.258, .105), pt(.12, .09), hem(.10 + fl), hem(0, .012), hem(-.10 - fl), pt(.12, -.09), pt(.258, -.105), pt(.278, -.045)]
    else:
        pts = [pt(.278, .03), pt(.22, .080), pt(.08, .084), hem(.088 + fl), hem(0, .010), hem(-.088 - fl), pt(.08, -.08), pt(.2, -.088), pt(.272, -.045)]
    blob(c, pts, coat, tex=.2, k=.85)
    for a0, o0, a1_, o1 in ((.02, .03, .10, .07), (.0, -.045, .085, -.06), (.17, -.02, .22, .03)):      # folds
        p0, p1 = pt(a0, o0), pt(a1_, o1)
        line(c, [p0, ((p0[0] + p1[0]) / 2 + n[0] * .008 * h, (p0[1] + p1[1]) / 2 + n[1] * .008 * h), p1], .006 * h, (*dark(coat, .5)[:3], .35))
    line(c, [hem(.088 + fl, -.014), hem(0, -.004), hem(-.088 - fl, -.014)], .004 * h, (*dark(coat, .5)[:3], .4))
    tube(c, [N, (lerp(N[0], Hc[0], .5), lerp(N[1], Hc[1], .5))], [.062 * h, .056 * h], dark(skin, .22))
    if scarf:
        tube(c, [add(N, (-.05 * h, -.004 * h)), add(N, (0, .014 * h)), add(N, (.05 * h, -.004 * h))], [.046 * h, .054 * h, .046 * h], scarf)
    else:
        e = .045 if front else .034
        tube(c, [add(N, (-e * h, .002 * h)), add(N, (0, .016 * h)), add(N, (e * h, .002 * h))], [.018 * h, .022 * h, .018 * h], mixc(coat, "#ffffff", .12), .05)
    c.save()
    c.translate(*Hc)
    c.rotate(math.radians((p["lean"] * .45 + p["head"]) * f) if not front else math.radians(p["head"] * f * .6))
    c.scale(f * r, r)
    _head(c, view, skin, hair, hairdo, mood, eyes, blink, dark, wind, beard, look * f)
    c.restore()
    if arms == "both":
        if front:
            draw_arm(A2, mixc(coat, "#ffffff", .02), skin, f2)
        draw_arm(A1, mixc(coat, "#ffffff", .04), skin, f)
    return j


def _soft(c, x, y, rx, ry, col, a):
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    q = rgba(col)
    g.add_color_stop_rgba(0, *q[:3], a)
    g.add_color_stop_rgba(1, *q[:3], 0)
    c.set_source(g)
    c.arc(0, 0, 1, 0, TAU)
    c.fill()
    c.restore()


def _head(c, view, skin, hair, hairdo, mood, eyes, blink, dark, wind, beard, look):
    """Head in units of its radius, facing +x."""
    ink, fr, bk = "#2a1a26", view == "front", view == "back"
    hl = mixc(hair, LIGHT["key"], .28)

    def strands(pts, n=5, w=.035):
        for i in range(n):
            u = (i + .5) / n
            a, b, d = [(sk.lerp(p[0], q[0], u), sk.lerp(p[1], q[1], u)) for p, q in zip(*pts)]
            line(c, [a, b, d], w, (*(hl if i % 2 else dark(hair, .5))[:3], .45))
    if bk:
        circle(c, 0, 0, 1, skin, .08)
        if hairdo not in ("bald",):
            y = 1.9 if hairdo == "long" else .75
            blob(c, [(-1.05, 0), (-.82, -.85), (0, -1.12), (.82, -.85), (1.05, 0), (.9, y * .9), (0, y + .15), (-.9, y * .9)], hair, .2)
            strands(([(-.7, -.6), (-.85, 0), (-.7, y * .7)], [(.7, -.6), (.85, 0), (.7, y * .7)]), 7)
        return
    if fr:
        if hairdo in ("bob", "long"):
            y = 1.0 if hairdo == "bob" else 2.0
            blob(c, [(-1.1, 0), (-.8, -.9), (0, -1.14), (.8, -.9), (1.1, 0), (1.05, y), (0, y * .8), (-1.05, y)], dark(hair, .15), .2)
        for s in (-1, 1):
            oval(c, s * .93, .12, .15, .22, dark(skin, .08), .05)
        blob(c, [(0, -1.02), (.66, -.8), (.94, -.1), (.84, .52), (.42, .94), (0, 1.04), (-.42, .94), (-.84, .52), (-.94, -.1), (-.66, -.8)], skin, .1)
    else:
        blob(c, [(-.95, -.1), (-.62, -.84), (.1, -1.0), (.70, -.72), (.86, -.24), (.90, .02), (1.10, .24), (1.02, .36), (.86, .38), (.86, .62),
                 (.62, .92), (.2, 1.0), (-.35, .85), (-.85, .45)], skin, .1)
    for ex in ((-.36, .36) if fr else (.46,)):
        m = -1 if ex < 0 else 1
        _soft(c, ex + (.14 * m if fr else -.10), .36, .26, .18, (.93, .34, .30), .42)
        px_ = ex + look * .05
        if eyes == "closed" or blink > .5:
            line(c, [(ex - .16, .02), (ex, .10), (ex + .16, .02)], .065, ink)
        elif eyes == "down":
            oval(c, ex, .04, .150, .145, mixc("#ffffff", skin, .12), 0)
            oval(c, px_ + .02, .085, .10, .105, ink)
            circle(c, px_ + .05, .05, .030, "#ffffff")
            line(c, [(ex - .18, .02), (ex - .02, -.115), (ex + .17, -.02)], .05, ink)
        else:
            b = .145 if eyes == "open" else .19
            oval(c, ex, .02, .155, b + .035, mixc("#ffffff", skin, .12), 0)
            oval(c, px_ + .01, .025, .105, b, ink)
            circle(c, px_ + .045, -.035, .038, "#ffffff")
            circle(c, px_ - .035, .075, .018, (1, 1, 1, .6))
            line(c, [(ex - .18, -.05), (ex, .02 - b - .05), (ex + .18, -.05)], .05, ink)
        br = -.34 - (.09 if eyes == "wide" else 0)
        tip = .13 * clamp(-mood)
        i_, o_ = br - tip, br + tip * .8
        bc = mixc(beard or hair, LIGHT["shade"], .18 if not beard else .30) if hairdo != "bald" or beard else "#5a4048"
        line(c, [(ex - .19 * m, i_), (ex, br - .045), (ex + .19 * m, o_)] if fr else [(ex - .2, o_), (ex, br - .045), (ex + .17, i_)], .075, bc)
    mx, w = (0, .22) if fr else (.64, .17)
    if beard:
        if fr:
            blob(c, [(-.86, .22), (-.62, .44), (0, .40), (.62, .44), (.86, .22), (.80, .72), (.42, 1.10), (0, 1.22), (-.42, 1.10), (-.80, .72)], beard, .2)
        else:
            blob(c, [(-.22, .18), (.10, .46), (.52, .48), (.92, .44), (.94, .72), (.66, 1.08), (.2, 1.12), (-.16, .82)], beard, .2)
    yy = .56
    c.move_to(mx - w, yy - .06 * mood)
    c.curve_to(mx - w * .5, yy + .12 * mood, mx + w * .5, yy + .12 * mood, mx + w, yy - .06 * mood)
    c.set_line_width(.07)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*rgba("#7a2f38"))
    c.stroke()
    if mood > .8:                                            # open smile
        c.move_to(mx - w, yy - .05)
        c.curve_to(mx - w * .5, yy + .04, mx + w * .5, yy + .04, mx + w, yy - .05)
        c.curve_to(mx + w * .7, yy + .30, mx - w * .7, yy + .30, mx - w, yy - .05)
        c.set_source_rgba(*rgba("#6d2730"))
        c.fill()
    if beard:                                                # moustache
        for s in ((-1, 1) if fr else (1,)):
            blob(c, [(mx + s * .02, .36), (mx + s * .22, .38), (mx + s * .42, .52), (mx + s * .2, .52), (mx, .47)] if fr else
                 [(.94, .38), (.66, .36), (.34, .52), (.62, .54), (.92, .48)], mixc(beard, "#ffffff", .2), .1)
    if fr:
        blob(c, [(-.02, .02), (.10, .22), (.06, .32), (-.06, .32), (-.10, .22)], mixc(skin, dark(skin, .3), .35), 0)
        _soft(c, 0, .20, .07, .07, LIGHT["key"], .5)
    elif hairdo not in ("bob", "long"):
        oval(c, -.16, .12, .15, .21, dark(skin, .06), .05)
        line(c, [(-.20, .02), (-.10, .08), (-.16, .22)], .04, (*dark(skin, .5)[:3], .6))
    if hairdo == "bald":
        _soft(c, .1 if not fr else -.2, -.66, .42, .2, LIGHT["key"], .35)
        return
    if hairdo == "fringe":
        if fr:
            for s in (-1, 1):
                blob(c, [(s * .84, -.42), (s * 1.06, -.2), (s * 1.10, .16), (s * .96, .30), (s * .86, .0)], hair, .2)
        else:
            blob(c, [(-.20, -.10), (-.62, -.44), (-1.02, -.30), (-1.12, .12), (-.92, .58), (-.5, .62), (-.34, .30)], hair, .2)
            strands(([(-.5, -.3), (-.66, .05), (-.56, .42)], [(-.95, -.1), (-1.02, .15), (-.86, .42)]), 4)
        _soft(c, .1 if not fr else -.2, -.66, .42, .2, LIGHT["key"], .35)
        return
    if hairdo == "beanie":
        blob(c, [(-1.0, -.12), (-.92, -.85), (-.1, -1.3), (.72, -.9), (.88, -.3), (0, -.42)], hair, .25)
        tube(c, [(-.98, -.16), (0, -.42), (.9, -.36)], [.26, .28, .26], dark(hair, .2), .25)
        return
    if fr:
        if hairdo == "curly":
            for a in range(-10, 200, 21):
                q = math.radians(a)
                circle(c, math.cos(q) * .86, -math.sin(q) * .80 - .22, .30, hair, .15)
            for a in range(25, 170, 29):
                q = math.radians(a)
                circle(c, math.cos(q) * .52, -math.sin(q) * .45 - .46, .25, mixc(hair, hl, .25), .15)
        else:
            blob(c, [(-.98, .1), (-.9, -.7), (0, -1.14), (.9, -.7), (.98, .1), (.78, -.3), (.2, -.62), (-.45, -.45), (-.8, -.2)], hair, .2)
            strands(([(.1, -1.0), (-.5, -.8), (-.84, -.3)], [(.3, -1.0), (.65, -.8), (.84, -.35)]), 6)
    elif hairdo == "curly":
        for a in range(-48, 140, 24):
            q = math.radians(a)
            circle(c, -math.cos(q) * .78 - .12, -math.sin(q) * .8 - .12, .36, hair, .15)
        for a in range(-20, 120, 32):
            q = math.radians(a)
            circle(c, -math.cos(q) * .46 - .16, -math.sin(q) * .5 - .2, .27, mixc(hair, hl, .25), .15)
    elif hairdo in ("bob", "long"):
        blob(c, [(.82, -.42), (.45, -1.02), (-.35, -1.12), (-1.0, -.65), (-1.12 - .2 * wind, .1), (-1.05 - .3 * wind, .85),
                 (-.45, .92), (-.12, .45), (-.1, -.1), (.35, -.45)], hair, .2)
        strands(([(.4, -.8), (-.2, -.5), (-.3, .6)], [(.0, -1.0), (-.85, -.5), (-.95, .6)]), 6)
    else:
        blob(c, [(.84, -.45), (.5, -1.02), (-.3, -1.12), (-.95, -.68), (-1.06, .02), (-.8, .55), (-.5, .42), (-.36, -.05), (.1, -.38), (.5, -.44)], hair, .2)
        strands(([(.6, -.62), (-.1, -.55), (-.5, .2)], [(.4, -.95), (-.6, -.8), (-.9, .1)]), 6)
    if hairdo == "bun":
        q = (-.95, -.95) if not fr else (0, -1.25)
        circle(c, *q, .42, hair, .25)
        line(c, [(q[0] - .2, q[1]), (q[0], q[1] - .2), (q[0] + .22, q[1] - .05)], .04, (*hl[:3], .5))


sk.person = person


def pine(c, x, y, h, col="#3c5a58", sway=0.0, seed=1, tiers=8):
    """A fir with ragged boughs."""
    r = np.random.default_rng(seed)
    tube(c, [(x, y), (x + sway * h * .01, y - h * .5), (x + sway * h * .02, y - h * 1.0)], [h * .04, h * .028, h * .006], mixc(col, "#2a1c22", .5))
    for i in range(tiers):
        k = i / tiers
        w, y0, y1 = h * .23 * (1 - k) ** .85 + h * .015, y - h * (.10 + .86 * k), y - h * (.10 + .86 * k + .25 * (1 - k * .5))
        cx, pts = x + sway * h * .02 * k, []
        m = 9
        for q in range(m):
            u = q / (m - 1) * 2 - 1
            pts.append((cx + u * w * r.uniform(.9, 1.08), y0 + (h * .030 if q % 2 else -h * .006) * (1 - k * .6) - abs(u) * h * .012))
        poly(c, pts + [(cx + w * .18, (y0 + y1) / 2), (cx, max(y1, y - h * 1.02)), (cx - w * .18, (y0 + y1) / 2)], mixc(col, LIGHT["key"], .05 * (i % 2)), .2)


def ridge(c, y, amp, seed, col, x0=-100, x1=W + 100):
    """Mountain line with its foot at y."""
    f = fbm(seed, lo=3, octaves=6, gain=.5)[seed * 37 % 1024]
    hgt = lambda x: y - amp * max(.05, (f[int((x / 2600 * 1024) % 1024)] - .25) * 1.7)
    pts = [(x, hgt(x)) for x in range(x0, x1 + 1, 12)]
    c.move_to(x0, y + 60)
    for q in pts:
        c.line_to(*q)
    c.line_to(x1, y + 60)
    c.close_path()
    _finish(c, col, .2, None, .5)


def ring(c, x, y, k, r=110, col="#ffffff", a=.8, n=3, flat=.24):
    """Spreading ripples; k 0..1+ is their age."""
    for i in range(n):
        q = k - i * .2
        if 0 < q < 1:
            for dy, cc, m in ((3, LIGHT["shade"], .35), (0, col, 1)):
                c.save()
                c.translate(x, y + dy)
                c.scale(1, flat)
                c.new_sub_path()
                c.arc(0, 0, r * (.15 + q), 0, TAU)
                c.restore()
                c.set_source_rgba(*rgba(cc)[:3], a * m * (1 - q) ** 1.3)
                c.set_line_width(5 - 2.5 * q)
                c.stroke()


# ---------- pictures as arrays ----------
def px(c):
    """Writable BGRA view of what has been drawn so far."""
    s = c.get_target()
    s.flush()
    return np.frombuffer(s.get_data(), np.uint8).reshape(s.get_height(), s.get_stride() // 4, 4), s


def bgr(col):
    return np.array(rgba(col)[2::-1], np.float32) * 255


def over(c, col, al, x=0, y=0, scale=1.0, op="over"):
    """Paint colour (or BGR image) through an alpha array onto the frame, in frame pixels."""
    al = np.clip(al, 0, 1).astype(np.float32)
    rgb = (np.broadcast_to(bgr(col), al.shape + (3,)) if not isinstance(col, np.ndarray) else col) * al[..., None]
    im = np.ascontiguousarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8))
    s = cairo.ImageSurface.create_for_data(bytearray(im.tobytes()), cairo.FORMAT_ARGB32, im.shape[1], im.shape[0])
    c.save()
    c.identity_matrix()
    c.set_operator(getattr(cairo, "OPERATOR_" + op.upper()))
    c.translate(x, y)
    c.scale(scale, scale)
    c.set_source_surface(s)
    c.get_source().set_extend(cairo.EXTEND_PAD)
    c.rectangle(0, 0, im.shape[1], im.shape[0])
    c.fill()
    c.restore()


def caustic(u, v, t, sharp=9.0):
    """Web of light at the bottom of a pool, 0..1."""
    a = samp(fbm(21, lo=4, octaves=2), u + t * .021, v + t * .013)
    b = samp(fbm(22, lo=4, octaves=2), u - t * .017, v + t * .019)
    return np.clip(1 - np.abs(a - b) * sharp, 0, 1) ** 1.5


@contextmanager
def solid(c, rim=.8, puff=0, shadow=None, reflect=None, haze=None, blur=0, dapple=0.0, alpha=1.0, t=0.0, rimw=7):
    """`with solid(c, ...) as g:` draw one character or prop on g as a single piece.
    rim 0..1 bright edge on the lit side | shadow=(dx, dy, blur, alpha) it casts on what is behind | reflect=(waterline y, alpha) mirror in water
    haze=(colour, k) far away | blur=px out of focus | dapple=k moving water light (pass t) | alpha
    puff=px lights everything inside as one rounded form; use it with `flat()` around the shapes, for a close-up arm or leg"""
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    g = cairo.Context(sf)
    g.set_matrix(c.get_matrix())
    yield g
    a, _ = px(g)
    bx, by, bw, bh = cv2.boundingRect((a[..., 3] > 4).astype(np.uint8))
    if not bw:
        return
    p = int(blur * 3) + 12
    x0, y0, x1, y1 = max(0, bx - p), max(0, by - p), min(W, bx + bw + p), min(H, by + bh + p)
    im = a[y0:y1, x0:x1].astype(np.float32)
    al = im[..., 3] / 255
    lx, ly = LIGHT["d"]
    if puff:
        s = _swell(cv2.resize(im[..., 3], None, fx=S, fy=S, interpolation=cv2.INTER_AREA), puff * S)
        if s is not None:
            s = cv2.resize(s, (x1 - x0, y1 - y0))[..., None] * LIGHT["k"]
            im[..., :3] += (bgr(LIGHT["key"]) * al[..., None] - im[..., :3]) * np.clip(s, 0, 1) * .42
            im[..., :3] *= 1 - np.clip(-s, 0, 1) * (.80 - .25 * bgr(LIGHT["shade"]) / 255)
    if rim:
        M = np.float32([[1, 0, -lx * rimw], [0, 1, -ly * rimw]])
        sh = cv2.GaussianBlur(cv2.warpAffine(al, M, (al.shape[1], al.shape[0])), (0, 0), 2.2)
        e = np.clip(al - sh, 0, 1) * rim
        im[..., :3] += (bgr(LIGHT["key"]) * al[..., None] - im[..., :3]) * e[..., None]
    if dapple:
        yy, xx = np.mgrid[y0:y1:2, x0:x1:2].astype(np.float32)
        q = cv2.resize(cv2.GaussianBlur(caustic(xx / 1500, yy / 1500, t, 6), (0, 0), 3), (x1 - x0, y1 - y0))
        im[..., :3] += (bgr(LIGHT["key"]) * al[..., None] - im[..., :3]).clip(0) * (q * dapple)[..., None]
    if haze:
        im[..., :3] += (bgr(haze[0]) * al[..., None] - im[..., :3]) * haze[1]
    if blur:
        im = cv2.GaussianBlur(im, (0, 0), blur)
    im = im.clip(0, 255)
    def put(arr, x, y, al=1.0):
        arr = np.ascontiguousarray(arr.astype(np.uint8))
        s = cairo.ImageSurface.create_for_data(bytearray(arr.tobytes()), cairo.FORMAT_ARGB32, arr.shape[1], arr.shape[0])
        c.save()
        c.identity_matrix()
        c.set_source_surface(s, x, y)
        c.paint_with_alpha(al)
        c.restore()
    if shadow:
        dx, dy, b, k = shadow
        q = cv2.GaussianBlur(np.pad(al, int(b * 2.5)), (0, 0), b)
        over(c, LIGHT["shade"], q * k, x0 + dx - int(b * 2.5), y0 + dy - int(b * 2.5))
    if reflect:
        wl, k = c.user_to_device(0, reflect[0])[1], reflect[1]
        n = int(min(H - wl, wl - y0, 900))
        if n > 4:
            top = int(wl) - y0                       # rows above the waterline, mirrored
            full = im if top <= im.shape[0] else np.pad(im, ((0, top - im.shape[0]), (0, 0), (0, 0)))
            src = np.ascontiguousarray(full[top - n:top][::-1])
            hh, ww = src.shape[:2]
            yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
            d = yy / 60 + 1
            wv = (samp(fbm(31, lo=5, octaves=3), (xx + x0) / 1500 + t * .03, np.log(yy + 30) * .9 - t * .05) - .5) * 46 * np.minimum(1, yy / 120 + .15)
            r = cv2.remap(src, xx + wv, yy + wv * .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            r = cv2.GaussianBlur(r, (0, 0), 2.2) * (1 - .75 * yy / max(n, 1))[..., None]
            put(r.clip(0, 255), x0, int(wl), k)
    put(im, x0, y0, alpha)


# ---------- sky, air, water ----------
def clouds(c, t, y0=0, y1=900, col="#ffffff", dark="#8f9bb0", cover=.5, a=.9, size=1100, speed=12, seed=2, stretch=2.4):
    """Soft banks of cloud between two heights, lit from LIGHT and drifting. cover 0..1 = how much sky they fill."""
    yy, xx = np.mgrid[0:int(y1 - y0):4, 0:W:4].astype(np.float32)
    u, v = (xx + t * speed) / size / stretch, yy / size
    big, fine = fbm(seed, lo=3, octaves=3, gain=.5), fbm(seed + 9, lo=14, octaves=4, gain=.6)
    lx, ly = LIGHT["d"]
    dens = lambda du, dv: samp(big, u + du, v + dv) + .22 * (samp(fine, u * 1.3 + du + t * .002, v * 1.3 + dv) - .5)
    n = dens(0, 0)
    m = np.clip((n - (.72 - .44 * cover)) / .30, 0, 1)
    m = m * m * (3 - 2 * m)
    k = np.clip(.55 + (n - dens(lx * .035, ly * .05)) * 4.5, 0, 1)[..., None]
    h = yy / (y1 - y0)
    edge = np.clip(np.minimum(1 if y0 <= 0 else h * 4, (1 - h) * 3), 0, 1)
    over(c, bgr(dark) * (1 - k) + bgr(col) * k, cv2.GaussianBlur(m * a * edge, (0, 0), 1.5), 0, y0, 4)


def mist(c, t, y, h, col="#ffffff", a=.6, speed=22, seed=7):
    """A drifting bank of fog centred on height y (frame pixels)."""
    yy, xx = np.mgrid[0:int(h):4, 0:W:4].astype(np.float32)
    n = samp(fbm(seed, lo=3, octaves=4), (xx + t * speed) / 1900, yy / 900 + t * .004)
    n2 = samp(fbm(seed + 1, lo=2, octaves=3), (xx - t * speed * .6) / 1500, yy / 700)
    b = np.sin(np.clip(yy / h, 0, 1) * math.pi) ** 1.3
    over(c, col, np.clip((n + n2 - .62) * 1.9, 0, 1) * b * a, 0, y - h / 2, 4)


def shafts(c, t, y0, x=700, y=-900, col=None, a=.5, y1=H, n=5.0, seed=5, soft=0):
    """Light beams fanning from a far source (x, y) across everything below y0 (frame pixels).
    soft = pixels over which they fade in at the top; use about 200 indoors, 0 at a waterline."""
    yy, xx = np.mgrid[int(y0):int(y1):4, 0:W:4].astype(np.float32)
    s = (xx - x) / (yy - y)
    f = fbm(seed, lo=6, octaves=3)
    q = samp(f, s * n / 4 + t * .006, np.full_like(s, .3 + t * .004)) * 1.0 + samp(f, s * n / 2.2 - t * .008, np.full_like(s, .7)) * .8
    q = np.clip((q - .86) * 3.2, 0, 1)
    fade = np.clip(1 - (yy - y0) / (y1 - y0), 0, 1) ** 1.1
    if soft:
        fade *= np.clip((yy - y0) / soft, 0, 1)
    over(c, col or LIGHT["key"], q * fade * a, 0, int(y0), 4, "screen")


@functools.lru_cache(None)
def _slopes(seed):
    """Wave slopes at 7 levels of detail, so distant water is smooth instead of speckled."""
    f, out = fbm(seed, lo=5, octaves=5, gain=.55), []
    for l in range(7):
        g = cv2.GaussianBlur(np.pad(f, 256, mode="wrap"), (0, 0), 1.2 * 2 ** l)
        gx, gy = [cv2.Sobel(g, cv2.CV_32F, *d)[256:-256, 256:-256] for d in ((1, 0), (0, 1))]
        if l == 0:
            n = gx.std(), gy.std()
        b = 2 ** (l * .55)
        out.append((gx / n[0] * b, gy / n[1] * b))
    return out


def water(c, y, t, deep="#2d5f6b", clear=.55, chop=1.0, sun=None, glint=.9, glintcol=None, speed=1.0, y1=H):
    """Lake or sea from the horizon y down. Mirrors whatever is already drawn above y, so draw sky, sun and far shore first.
    sun = x of the light for the glitter path; clear = how much of the deep colour shows near the viewer."""
    y0 = int(round(c.user_to_device(0, y)[1]))
    if y0 >= y1:
        return
    a, sf = px(c)
    up = cv2.resize(a[:max(y0, 2), :, :3], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype(np.float32)
    rows, cols = (y1 - y0 + 1) // 2, W // 2
    d1 = np.arange(rows, dtype=np.float32) * 2 + 3
    v1 = 1.35 * np.log(d1 + 24)                            # depth, squeezed toward the horizon
    lev = np.clip(np.log2(1.35 / (d1 + 24) * 2 * 1024 * .8), 0, 5.99)
    xs = (np.arange(cols, dtype=np.float32) * 2 - W / 2)[None]
    sx, sy = np.zeros((rows, cols), np.float32), np.zeros((rows, cols), np.float32)
    T = t * speed
    for seed, fu, fv, su, sv, w in ((41, 1.0, 1.0, .010, -.030, 1.0), (42, 1.9, 1.7, -.014, -.046, .6)):
        u = xs / (260 + d1[:, None] * 1.5) * .42 * fu + T * su
        v = np.repeat((v1 * fv)[:, None] + T * sv, cols, 1)
        for l in range(6):
            r0 = np.where((lev > l - 1) & (lev < l + 1))[0]
            if len(r0):
                r0 = slice(r0[0], r0[-1] + 1)
                m = np.clip(1 - np.abs(lev[r0] - l), 0, 1)[:, None] * w
                gx, gy = _slopes(seed)[l]
                sx[r0] += samp(gx, u[r0], v[r0]) * m
                sy[r0] += samp(gy, u[r0], v[r0]) * m
    near = np.clip(d1 / (y1 - y0), 0, 1)[:, None]
    amp = np.clip(d1 / 160, .10, 1)[:, None] * chop
    my = up.shape[0] - 1 - (d1[:, None] * (.92 - .25 * near) + sy * amp * 22 * (.4 + near)) / 2
    mx = np.repeat(np.arange(cols, dtype=np.float32)[None], rows, 0) + sx * amp * (4 + 8 * near)
    r = cv2.remap(up, mx, np.clip(my, 0, up.shape[0] - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    f = np.clip(.96 - clear * near ** .55 - sy * .085 * amp, .12, 1)[..., None]
    out = r * f + bgr(deep) * (1 - f)
    out *= (1 - np.clip(-sy, 0, 2) * .075 * amp)[..., None]
    if sun is not None:
        sxp = c.user_to_device(sun, 0)[0]
        m = np.exp(-((xs + W / 2 - sxp) / (70 + d1[:, None] * .34)) ** 2) * (1 - .55 * near)
        g = np.clip(sy * .55 + sx * .25 - 1.55 + 1.15 * m, 0, .55) * 2.2 * m * glint
        g = g + cv2.GaussianBlur(g, (0, 0), 5) * .5
        out += (bgr(glintcol or LIGHT["key"]) - out) * np.clip(g, 0, .95)[..., None]
    out = cv2.resize(out.clip(0, 255), (W, y1 - y0), interpolation=cv2.INTER_LINEAR)
    k = np.clip(np.arange(y1 - y0) / 5, 0, 1)[:, None, None]          # soft far edge
    a[y0:y1, :, :3] = a[y0:y1, :, :3] * (1 - k) + out * k
    sf.mark_dirty()


def sun_disc(c, x, y, r, col="#fff6e0", halo="#ffd9a0", a=.6):
    """Sun or moon: a clean bright disc with a wide soft halo. Draw it before hills and trees."""
    glow(c, x, y, r * 13, halo, a)
    glow(c, x, y, r * 3, col, .8)
    _soft(c, x, y, r * 1.12, r * 1.12, col, 1)
    c.new_sub_path()
    c.arc(x, y, r * .92, 0, TAU)
    c.set_source_rgba(*rgba(col))
    c.fill()


def room(c, y, wall="#8d97b5", floor="#6b5048", boards=7, skirting=True):
    """Inside: a wall with light falling off across it, and a floor in perspective from height y down. Draw furniture on top."""
    lx, _ = LIGHT["d"]
    g = cairo.LinearGradient(W / 2 + lx * W * .7, 0, W / 2 - lx * W * .7, H * .55)
    for p, col in ((0, mixc(wall, LIGHT["key"], .30)), (.5, wall), (1, mixc(tuple(v * .72 for v in rgba(wall)[:3]), LIGHT["shade"], .35))):
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.rectangle(-300, -300, W + 600, y + 300)
    c.fill()
    for i, q, a in ((0, LIGHT["shade"], .09), (1, LIGHT["key"], .07)):
        c.set_source_rgba(*rgba(q)[:3], a)
        c.save()
        c.rectangle(-300, -300, W + 600, y + 300)
        c.clip()
        c.mask(_tile(i))
        c.restore()
    g = cairo.LinearGradient(0, y, 0, H)
    for p, col in ((0, mixc(tuple(v * .62 for v in rgba(floor)[:3]), LIGHT["shade"], .3)), (.35, floor), (1, mixc(floor, LIGHT["key"], .10))):
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.rectangle(-300, y, W + 600, H)
    c.fill()
    for i in range(-boards, boards + 1):                   # boards run toward the viewer
        x0, x1 = W / 2 + i * 120, W / 2 + i * 330
        line(c, [(x0, y), (x1, H + 60)], 3, (*mixc(floor, "#120a18", .6)[:3], .5), smooth=False)
    c.save()
    c.rectangle(-300, y, W + 600, H)
    c.clip()
    c.set_source_rgba(*rgba(LIGHT["shade"])[:3], .12)
    c.mask(_tile(0))
    c.restore()
    if skirting:
        box(c, -300, y - 34, W + 600, 36, mixc(wall, "#ffffff", .25), 3)
    g = cairo.LinearGradient(0, y - 130, 0, y + 90)        # the corner where wall meets floor is darker
    for p, a in ((0, 0), (.6, .30), (1, 0)):
        g.add_color_stop_rgba(p, *rgba(LIGHT["shade"])[:3], a)
    c.set_source(g)
    c.rectangle(-300, y - 130, W + 600, 220)
    c.fill()


def window_light(c, x, y, w, h, lean=.35, col=None, a=.55, panes=(2, 2), sway=0.0, soft=7):
    """The bright shape a window throws on a wall or floor: top left corner (x, y), leaning sideways, soft edged.
    sway moves faint leaf shadows through it (pass wob(t, 5, 1))."""
    x, y = c.user_to_device(x, y)
    m = np.zeros((H // 2, W // 2), np.float32)
    gx, gy = .05, .05
    for i in range(panes[0]):
        for j in range(panes[1]):
            u0, u1 = (i + gx) / panes[0], (i + 1 - gx) / panes[0]
            v0, v1 = (j + gy) / panes[1], (j + 1 - gy) / panes[1]
            q = [(x + w * u + lean * h * v, y + h * v) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
            cv2.fillPoly(m, [np.int32(np.array(q) / 2)], 1.0)
    m = cv2.GaussianBlur(m, (0, 0), soft)
    if sway:
        yy, xx = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32)
        m *= 1 - .6 * np.clip((samp(fbm(61, lo=4, octaves=3), xx / 420 + .02 * sway, yy / 420 + .01 * sway) - .52) * 5, 0, 1)
    over(c, col or LIGHT["key"], m * a, 0, 0, 2, "soft_light")
    over(c, col or LIGHT["key"], cv2.GaussianBlur(m, (0, 0), 3) * a * .45, 0, 0, 2, "screen")


def contact(c, x, y, rx, ry, a=.5, col=None):
    """Soft shadow where something touches the ground."""
    c.save()
    c.translate(x, y)
    c.scale(rx, ry)
    g = cairo.RadialGradient(0, 0, 0, 0, 0, 1)
    q = rgba(col or LIGHT["shade"])
    for p, m in ((0, 1), (.45, .6), (1, 0)):
        g.add_color_stop_rgba(p, *q[:3], a * m)
    c.set_source(g)
    c.arc(0, 0, 1, 0, TAU)
    c.fill()
    c.restore()


def motes(c, t, n=40, col=None, a=.5, y0=0, y1=H, rise=14, seed=3, size=3.0):
    """Specks of light hanging in the air or water, near ones large and soft."""
    r = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s, ph, v = r.uniform(0, W), r.uniform(y0, y1), r.uniform(.4, 1) ** 3, r.random(), r.uniform(.5, 1.5)
        yy = y0 + (y - t * rise * v - y0) % (y1 - y0)
        xx = (x + 26 * math.sin(TAU * (t / 6 * v + ph))) % W
        rad = size * (1 + 5 * s)
        g = cairo.RadialGradient(xx, yy, 0, xx, yy, rad)
        q = rgba(col or LIGHT["key"])
        k = a * (.35 + .65 * (.5 + .5 * math.sin(TAU * (t / 3 * v + ph)))) * (1 - .6 * s)
        g.add_color_stop_rgba(0, *q[:3], k)
        g.add_color_stop_rgba(.4, *q[:3], k * .5)
        g.add_color_stop_rgba(1, *q[:3], 0)
        c.set_source(g)
        c.arc(xx, yy, rad, 0, TAU)
        c.fill()


# ---------- last pass on every frame ----------
@functools.lru_cache(None)
def _vig():
    yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
    r = np.hypot((xx - W / 2) / W * 1.05, (yy - H * .48) / H)
    v = 1 - .30 * np.clip((r - .34) / .42, 0, 1) ** 1.6
    return cv2.resize(v, (W, H))[..., None]


def finish(a, glow_k=.34, thr=.70):
    """a: BGR uint8 frame -> graded BGR float32."""
    s = cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    l = s.max(2, keepdims=True)
    b = s * np.clip((l - thr) / (1 - thr), 0, 1) ** 1.5
    b = cv2.GaussianBlur(b, (0, 0), 7) * .6 + cv2.GaussianBlur(b, (0, 0), 30) * .6
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    x = a.astype(np.float32) / 255 * _vig()
    x = 1 - (1 - x) * (1 - np.clip(b * glow_k, 0, 1))
    x = x + (x - .5) * .10 * (1 - np.abs(2 * x - 1))                     # a little more body in the midtones
    return x * 255


if __name__ == "__main__":
    import inspect
    for n, f in list(globals().items()):
        if inspect.isfunction(f) and f.__module__ == "__main__" and not n.startswith("_") and n not in ("fbm", "samp", "a8", "px", "bgr", "finish"):
            print(f"{n}{inspect.signature(f)}\n    {(inspect.getdoc(f) or '').strip()}")
