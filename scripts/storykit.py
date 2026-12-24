"""storykit: a small drawing kit for theCollapsedWave story Reels (cairo, 1080x1920).

It is a paintbox, not a template. A story file draws whatever its quote needs with plain cairo
calls plus these helpers. c is a cairo context; y grows downward; colours are "#rrggbb" or
(r, g, b[, a]) in 0..1. Angles for people are in degrees.

time      seg(t, a, b) eased 0..1 between two times | lerp | wob(t, period, amp, phase)
          pop(t, a, d) 0..1 with a small overshoot | mixc(c1, c2, k) blend colours
paint     sky(c, stops) | blob(c, pts, col, tex, shade) smooth closed shape through points
          poly | line(c, pts, w, col) smooth stroke | circle | oval | box | glow (additive light)
          hill(c, y, amp, seed, col) returns f(x) = ground height | tint(c, col, a, op)
          cam(c, x, y, zoom, rot) use inside `with layer(c):` ; world point (x, y) -> frame centre
people    person(c, x, ground_y, h, pose, ...) -> dict of joints (hand, hand2, head, neck, back,
          hip, foot, foot2) so props can be attached; poses are dicts, mix with mixpose(a, b, k)
props     tree, cloud, stone, lamp, bird, flower, grass, house, window, table, chair, mug, phone,
          suitcase, balloon, boat, cat, stars, rain, snow, dust  (draw anything else yourself)
"""
import functools
import math
import random
from contextlib import contextmanager

import cairocffi as cairo
import numpy as np

W, H, FPS = 1080, 1920, 30
TAU = 2 * math.pi


# ---------- time and colour ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, k):
    return a + (b - a) * k


def seg(t, a, b):
    x = clamp((t - a) / max(1e-6, b - a))
    return x * x * (3 - 2 * x)


def pop(t, a, d=0.5):
    x = clamp((t - a) / d)
    return 0.0 if x <= 0 else 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2


def wob(t, period=2.0, amp=1.0, phase=0.0):
    return amp * math.sin(TAU * (t / period + phase))


def rgba(col, a=1.0):
    if isinstance(col, str):
        h = col.lstrip("#")
        return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)
    return tuple(col[:3]) + ((col[3] if len(col) > 3 else 1.0) * a,)


def mixc(c1, c2, k):
    a, b = rgba(c1), rgba(c2)
    return tuple(lerp(p, q, k) for p, q in zip(a, b))


# ---------- paint ----------
@contextmanager
def layer(c, alpha=None):
    """Save/restore; with alpha, everything inside is drawn as one see-through group."""
    c.save()
    if alpha is not None:
        c.push_group()
    try:
        yield c
    finally:
        if alpha is not None:
            c.pop_group_to_source()
            c.paint_with_alpha(clamp(alpha))
        c.restore()


def cam(c, x=W / 2, y=H / 2, zoom=1.0, rot=0.0):
    c.translate(W / 2, H / 2)
    c.scale(zoom, zoom)
    c.rotate(math.radians(rot))
    c.translate(-x, -y)


@functools.lru_cache(None)
def _noise():
    r = np.random.default_rng(5)
    import cv2
    n = 512
    acc = np.zeros((n, n), np.float32)
    for s, g in ((1.2, 0.5), (5, 0.9), (22, 1.0)):      # fine tooth, bristle, wash
        z = r.normal(0, 1, (n, n)).astype(np.float32)
        z = cv2.GaussianBlur(np.tile(z, (3, 3)), (0, 0), s * 1.8, sigmaY=s * 0.7)[n:2 * n, n:2 * n]
        acc += g * z / z.std()
    acc = np.clip((acc / acc.std()) * 0.28 + 0.35, 0, 1)
    st = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_A8, n)
    buf = np.zeros((n, st), np.uint8)
    buf[:, :n] = (acc * 255).astype(np.uint8)
    s = cairo.ImageSurface.create_for_data(bytearray(buf.tobytes()), cairo.FORMAT_A8, n, n, st)
    p = cairo.SurfacePattern(s)
    p.set_extend(cairo.EXTEND_REPEAT)
    return p


def _finish(c, col, tex, shade):
    """Fill the current path; tex adds dry-brush texture; shade=(dx, dy, k) darkens that side."""
    c.set_source_rgba(*rgba(col))
    if not tex and not shade:
        c.fill()
        return
    x0, y0, x1, y1 = c.path_extents()
    c.fill_preserve()
    c.save()
    c.clip()
    if shade:
        dx, dy, k = shade
        cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, max(x1 - x0, y1 - y0) / 2
        g = cairo.LinearGradient(cx - dx * r, cy - dy * r, cx + dx * r, cy + dy * r)
        d = mixc(col, "#120a24", 0.75)
        g.add_color_stop_rgba(0.35, *d[:3], 0)
        g.add_color_stop_rgba(1, *d[:3], k)
        c.set_source(g)
        c.paint()
    if tex:
        c.set_source_rgba(*mixc(col, "#1a1030", 0.6)[:3], tex)
        c.mask(_noise())
    c.restore()


def path(c, pts, closed=True, k=1.0):
    """Smooth curve through the points (Catmull-Rom); k=0 gives straight sides."""
    n = len(pts)
    c.move_to(*pts[0])
    for i in range(n if closed else n - 1):
        if closed:
            p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        else:
            p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n - 1, i + 2)]
        c.curve_to(p1[0] + (p2[0] - p0[0]) * k / 6, p1[1] + (p2[1] - p0[1]) * k / 6,
                   p2[0] - (p3[0] - p1[0]) * k / 6, p2[1] - (p3[1] - p1[1]) * k / 6, *p2)
    if closed:
        c.close_path()


def blob(c, pts, col, tex=0.0, shade=None, k=1.0):
    path(c, pts, True, k)
    _finish(c, col, tex, shade)


def poly(c, pts, col, tex=0.0, shade=None):
    blob(c, pts, col, tex, shade, k=0)


def line(c, pts, w, col, smooth=True):
    path(c, pts, False, 1.0 if smooth else 0.0)
    c.set_line_width(w)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgba(col))
    c.stroke()


def oval(c, x, y, rx, ry, col, tex=0.0, shade=None, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    c.scale(max(rx, 0.01), max(ry, 0.01))
    c.new_sub_path()
    c.arc(0, 0, 1, 0, TAU)
    c.restore()
    _finish(c, col, tex, shade)


def circle(c, x, y, r, col, tex=0.0, shade=None):
    oval(c, x, y, r, r, col, tex, shade)


def box(c, x, y, w, h, col, r=0, tex=0.0, shade=None):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()
    _finish(c, col, tex, shade)


def sky(c, stops, tex=0.10):
    """Vertical wash over the whole frame: [(0, "#..."), (0.6, "#..."), (1, "#...")]."""
    c.save()
    c.identity_matrix()
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, col in stops:
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.paint()
    if tex:
        c.scale(2.2, 2.2)
        c.set_source_rgba(*mixc(stops[0][1], "#1a1030", 0.5)[:3], tex)
        c.mask(_noise())
    c.restore()


def glow(c, x, y, r, col, a=0.6):
    """Soft light added on top (sun haze, lamp, screen, window)."""
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    q = rgba(col)
    for p, m in ((0, 1), (0.25, 0.55), (0.55, 0.18), (1, 0)):
        g.add_color_stop_rgba(p, *q[:3], a * m)
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    c.set_source(g)
    c.rectangle(x - r, y - r, 2 * r, 2 * r)
    c.fill()
    c.restore()


def tint(c, col, a, op="multiply"):
    """Colour the whole frame: op multiply (darken), screen (lighten), soft_light, overlay."""
    c.save()
    c.identity_matrix()
    c.set_operator(getattr(cairo, "OPERATOR_" + op.upper()))
    c.set_source_rgba(*rgba(col, a))
    c.paint()
    c.restore()


def hill(c, y, amp, seed, col, x0=-600, x1=1700, tex=0.22, shade=None, slope=0.0, depth=2400, wave=520):
    """A rolling ground shape down from about y. Returns f(x), the ground height, to stand on."""
    r = random.Random(seed)
    ph = [r.uniform(0, TAU) for _ in range(3)]

    def f(x):
        return (y + slope * (x - W / 2) + amp * (0.6 * math.sin(x / wave * 2 + ph[0])
                + 0.3 * math.sin(x / wave * 4.3 + ph[1]) + 0.1 * math.sin(x / wave * 9 + ph[2])))
    c.move_to(x0, y + depth)
    for i in range(int((x1 - x0) / 20) + 1):
        c.line_to(x0 + i * 20, f(x0 + i * 20))
    c.line_to(x1, y + depth)
    c.close_path()
    _finish(c, col, tex, shade)
    return f


# ---------- people ----------
def pose(lean=0, head=0, arm=(8, 12), arm2=(-8, 10), leg=(4, 4), leg2=(-6, 4), seat=0.0):
    """arm/arm2 = near/far (shoulder, elbow); leg/leg2 = near/far (hip, knee). 0 is straight
    down, positive is toward where the person faces; knees bend backward. seat = height of what
    they sit on, as a share of h (0 ground)."""
    return dict(lean=lean, head=head, arm=arm, arm2=arm2, leg=leg, leg2=leg2, seat=seat)


def mixpose(a, b, k):
    k = clamp(k)
    m = lambda p, q: tuple(lerp(i, j, k) for i, j in zip(p, q)) if isinstance(p, tuple) else lerp(p, q, k)
    return {n: m(a[n], b[n]) for n in a}


def walk(phase, effort=0.0):
    """Walk cycle; phase goes up by 1 per two steps. effort 0 strolling .. 1 trudging."""
    s, s2 = math.sin(TAU * phase), math.sin(TAU * phase + math.pi)
    lift = lambda p: 10 + 42 * max(0, math.cos(TAU * phase + p)) + 22 * effort
    return pose(lean=5 + 26 * effort, head=10 * effort, arm=(-26 * s, 16), arm2=(-26 * s2, 16),
                leg=(26 * s + 14 * effort, lift(0)), leg2=(26 * s2 + 14 * effort, lift(math.pi)))


POSES = dict(
    stand=pose(),
    sit_ground=pose(lean=-14, head=6, arm=(-28, 6), arm2=(38, 30), leg=(92, 14), leg2=(118, 78)),
    hug_knees=pose(lean=20, head=26, arm=(62, 32), arm2=(66, 30), leg=(132, 112), leg2=(128, 108)),
    sit_chair=pose(lean=4, head=8, arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=0.175),
    slump=pose(lean=30, head=34, arm=(20, 60), arm2=(24, 56), leg=(84, 82), leg2=(80, 76), seat=0.175),
    kneel=pose(lean=12, head=18, arm=(40, 30), arm2=(46, 26), leg=(88, 92), leg2=(4, 94)),
    reach=pose(lean=6, head=-14, arm=(150, 8), arm2=(-14, 10), leg=(10, 4), leg2=(-14, 6)),
    cheer=pose(lean=-4, head=-18, arm=(160, 12), arm2=(-160, -12), leg=(12, 6), leg2=(-14, 8)),
    carry=pose(lean=48, head=-10, arm=(-52, -66), arm2=(-46, -62), leg=(40, 52), leg2=(8, 36)),
    head_in_hands=pose(lean=36, head=30, arm=(66, 96), arm2=(70, 92), leg=(88, 86), leg2=(84, 80), seat=0.175),
    hug=pose(lean=8, head=12, arm=(78, 22), arm2=(66, 28), leg=(6, 6), leg2=(-8, 4)),
    lie=pose(lean=-88, head=8, arm=(108, 4), arm2=(100, 8), leg=(88, 4), leg2=(96, 20)),
)


def _d(ang, L, f):
    a = math.radians(ang)
    return f * math.sin(a) * L, math.cos(a) * L


def _limb(c, a, b, d, w0, w1, col):
    """Two-part limb with a soft joint; tapers from w0 to w1."""
    line(c, [a, b], w0, col)
    line(c, [b, d], (w0 + w1) / 2, col)


def person(c, x, ground, h, ps="stand", face=1, coat="#e0a030", pants="#2f3350", skin="#e9b690",
           hair="#3a2430", hairdo="short", shoes="#241c2c", scarf=None, skirt=False, mood=0.0, eyes="open",
           view="side", coat_len=0.07, light=(1, -0.6), wind=0.0, blink=0.0, arms="both", build=1.0):
    """Draw a storybook person standing on (x, ground), h tall. ps = pose dict or name.
    face 1 right / -1 left. mood -1 sad .. 1 happy. eyes open | closed | wide | down.
    hairdo short | bob | long | bun | curly | beanie | bald | grey-friendly: pass any hair colour.
    view side | front | back. wind pushes scarf and long hair. arms both | near | none (to draw
    a prop between the arms, draw it after the person and call person again with arms="near")."""
    p = POSES[ps] if isinstance(ps, str) else ps
    f = face
    front = view != "side"
    f2 = -f if front else f                         # far limbs mirror in front/back view
    thigh, shin, torso, up, low = 0.205 * h, 0.205 * h, 0.27 * h, 0.15 * h, 0.14 * h
    w_leg, w_arm, r = 0.078 * h * build, 0.062 * h * build, 0.112 * h

    def leg(q, ff):
        k = _d(q[0], thigh, ff)
        s = _d(q[0] - q[1], shin, ff)
        return k, (k[0] + s[0], k[1] + s[1])
    k1, a1 = leg(p["leg"], f)
    k2, a2 = leg(p["leg2"] if not front else tuple(-v if i == 0 else v for i, v in enumerate(p["leg2"])), f2)
    drop = max(a1[1], a2[1], k1[1] * 0.9, k2[1] * 0.9) + 0.022 * h
    py = ground - max(drop, 0.07 * h + p["seat"] * h)
    P = (x, py)
    add = lambda u, v: (u[0] + v[0], u[1] + v[1])
    tx, ty = _d(p["lean"], torso, f)
    N = (P[0] + tx, P[1] - ty)                      # base of the neck
    S = (lerp(P[0], N[0], 0.9), lerp(P[1], N[1], 0.9))
    hx, hy = _d(p["lean"] * 0.55 + p["head"], 0.135 * h, f)
    Hc = (N[0] + hx, N[1] - hy)
    off = 0.098 * h * f if front else 0
    hipo = 0.035 * h * f if front else 0
    bb = p["lean"]

    def arm(q, ff, sx):
        s0 = (S[0] + sx, S[1] + 0.012 * h)
        e = add(s0, _d(q[0] + (0 if front else bb * 0.25), up, ff))
        return s0, e, add(e, _d(q[0] + q[1] + (0 if front else bb * 0.25), low, ff))
    A1 = arm(p["arm"], f, off)
    A2 = arm(p["arm2"] if not front else tuple(-v for v in p["arm2"]) if p["arm2"][0] < 0 else p["arm2"], f2, -off)
    j = dict(hip=P, neck=N, head=Hc, hand=A1[2], hand2=A2[2], foot=add(P, a1), foot2=add(P, a2),
             back=(lerp(P[0], N[0], 0.75) - f * 0.07 * h, lerp(P[1], N[1], 0.75)), knee=add(P, k1), r=r)
    dark = lambda col, k=0.32: mixc(col, "#1b1238", k)

    def draw_arm(A, col, hand=True):
        line(c, [A[0], A[1], A[2]], w_arm, col, smooth=False)
        if hand:
            circle(c, A[2][0], A[2][1], w_arm * 0.46, skin)

    def draw_leg(k, a, col, ff, ox):
        hp, kn, an = (P[0] + ox, P[1]), (P[0] + ox + k[0], P[1] + k[1]), (P[0] + ox + a[0], P[1] + a[1])
        line(c, [hp, kn, an], w_leg, col, smooth=False)
        sa = math.atan2(an[1] - kn[1], an[0] - kn[0]) - math.pi / 2
        c.save()
        c.translate(*an)
        c.rotate(clamp(sa, -1.5, 1.5) * 0.8)
        oval(c, 0 if front else ff * 0.028 * h, 0.004 * h, (0.04 if front else 0.06) * h, 0.03 * h, shoes)
        c.restore()
    if arms == "near":
        draw_arm(A1, coat)
        return j
    if arms != "none" and not front:
        draw_arm(A2, dark(coat, 0.3))
    draw_leg(k2, a2, dark(pants, 0.3) if not front else pants, f2, -hipo)
    draw_leg(k1, a1, pants, f, hipo)

    # scarf tail behind the body
    if scarf:
        tail = [add(N, (0, -0.01 * h))]
        for i in range(1, 5):
            tail.append(add(tail[0], (-f * h * (0.05 + 0.055 * wind) * i, h * (0.055 - 0.03 * wind) * i
                                     + wob(i * 0.3 + wind * 0.7, 1.0, 0.012 * h * (0.3 + wind)))))
        line(c, tail, 0.045 * h, dark(scarf, 0.2))
    # long hair falls behind the coat
    if hairdo == "long" and view != "back":
        blob(c, [add(Hc, (-f * 0.7 * r, -0.5 * r)), add(Hc, (f * 0.2 * r, 0)), add(N, (f * 0.02 * h, 0.05 * h)),
                 add(N, (-f * (0.09 + 0.08 * wind) * h, 0.12 * h)), add(Hc, (-f * (1.05 + 0.5 * wind) * r, 0.6 * r))], dark(hair, 0.15))
    # coat
    u = (N[0] - P[0]) / torso, (N[1] - P[1]) / torso  # up the spine
    n = (-u[1] * f, u[0] * f)                       # toward the chest
    pt = lambda along, out: (P[0] + u[0] * along * h + n[0] * out * h * build, P[1] + u[1] * along * h + n[1] * out * h * build)
    th = ((k1[0] + (k2[0] if not front else -k1[0])) / 2, (k1[1] + k2[1]) / 2)
    L = math.hypot(*th) or 1
    q = 0.5 if L > 0.05 * h else 0
    dn = (lerp(-u[0], th[0] / L, q), lerp(-u[1], th[1] / L, q))
    cl = coat_len + (0.09 if skirt else 0)
    fl = 0.03 if skirt else 0.012
    hem = lambda out: (P[0] + dn[0] * cl * h + n[0] * out * h, P[1] + dn[1] * cl * h + n[1] * out * h)
    if front:
        pts = [pt(.27, .05), pt(.255, .10), pt(.12, .088), hem(.10 + fl), hem(-.10 - fl), pt(.12, -.088), pt(.255, -.10), pt(.27, -.05)]
    else:
        pts = [pt(.275, .03), pt(.22, .078), pt(.08, .08), hem(.085 + fl), hem(-.085 - fl), pt(.08, -.078),
               pt(.2, -.085), pt(.27, -.045)]
    blob(c, pts, coat, tex=0.18, shade=(-light[0], -light[1], 0.5), k=0.8)
    # neck + head
    line(c, [N, (lerp(N[0], Hc[0], .5), lerp(N[1], Hc[1], .5))], 0.055 * h, dark(skin, 0.18))
    if scarf:
        line(c, [add(N, (-0.045 * h, -0.004 * h)), add(N, (0, 0.012 * h)), add(N, (0.045 * h, -0.004 * h))], 0.05 * h, scarf)
    c.save()
    c.translate(*Hc)
    c.rotate(math.radians((p["lean"] * 0.45 + p["head"]) * f) if not front else math.radians(p["head"] * f * 0.6))
    c.scale(f * r, r)
    _head(c, view, skin, hair, hairdo, mood, eyes, blink, dark, wind, light[0] * f)
    c.restore()
    if arms == "both":
        if front:
            draw_arm(A2, dark(coat, 0.1))
        draw_arm(A1, mixc(coat, "#ffffff", 0.05))
    return j


def _head(c, view, skin, hair, hairdo, mood, eyes, blink, dark, wind, lx):
    """Head in units of its radius, facing +x."""
    if view == "back":
        circle(c, 0, 0, 1, skin)
        if hairdo != "bald":
            blob(c, [(-1.04, -.1), (-.8, -.85), (0, -1.12), (.8, -.85), (1.04, -.1), (.8, .7), (0, .85), (-.8, .7)]
                 if hairdo != "long" else [(-1.05, 0), (-.8, -.85), (0, -1.12), (.8, -.85), (1.05, 0), (1.0, 1.9), (0, 2.1), (-1.0, 1.9)],
                 hair, tex=0.2)
    elif view == "front":
        if hairdo in ("bob", "long"):
            y = 1.0 if hairdo == "bob" else 2.0
            blob(c, [(-1.1, 0), (-.8, -.9), (0, -1.14), (.8, -.9), (1.1, 0), (1.05, y), (0, y * .8), (-1.05, y)], dark(hair, .15))
        oval(c, 0, 0.05, 0.92, 1.0, skin, shade=(-lx * .6, .5, .25))
    else:
        blob(c, [(-.95, -.1), (-.6, -.85), (.1, -1.0), (.72, -.7), (.9, -.18), (1.06, .16), (.9, .3), (.82, .66),
                 (.35, .98), (-.35, .85), (-.85, .45)], skin, shade=(-lx, .5, .28))
    if view != "back":
        xs = (-.36, .36) if view == "front" else (.42,)
        for ex in xs:
            m = -1 if ex < 0 else 1
            if eyes == "closed" or blink > 0.5:
                line(c, [(ex - .15, .02), (ex, .09), (ex + .15, .02)], .07, "#2a1a26")
            elif eyes == "down":
                line(c, [(ex - .15, .04), (ex, .1), (ex + .15, .06)], .08, "#2a1a26")
                line(c, [(ex + .04, .1), (ex + .06, .18)], .06, "#2a1a26")
            else:
                oval(c, ex, .02, .085, .13 if eyes == "open" else .17, "#2a1a26")
                circle(c, ex + .03, -.03, .03, "#ffffff")
            br = -.30 - (.08 if eyes == "wide" else 0)
            tip = .13 * clamp(-mood)                  # worried brows rise toward the middle
            inner, outer = br - tip, br + tip * .8
            line(c, [(ex - .17 * m, inner), (ex + .17 * m, outer)] if view == "front" else
                 [(ex - .18, outer), (ex + .16, inner)], .06, dark(hair, .1) if hairdo != "bald" else "#5a4048")
            c.save()
            oval(c, ex + (.12 * m if view == "front" else -.08), .34, .17, .1, (.93, .36, .32, .28))
            c.restore()
        mx = 0 if view == "front" else .56
        w = .2 if view == "front" else .17
        c.move_to(mx - w, .52 - .05 * mood)
        c.curve_to(mx - w * .5, .52 + .1 * mood, mx + w * .5, .52 + .1 * mood, mx + w, .52 - .05 * mood)
        c.set_line_width(.065)
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*rgba("#7a3038"))
        c.stroke()
        if view == "front":
            line(c, [(0, .12), (.05, .26), (-.02, .28)], .045, dark(skin, .3))
        elif hairdo not in ("bob", "long"):
            oval(c, -.16, .12, .13, .18, dark(skin, .1))
        if hairdo == "bald":
            return
        if hairdo == "beanie":
            blob(c, [(-1.0, -.12), (-.92, -.85), (-.1, -1.3), (.72, -.9), (.88, -.3), (0, -.42)], hair, tex=.2)
            line(c, [(-.98, -.16), (0, -.42), (.9, -.36)], .24, dark(hair, .2))
            return
        if view == "front":
            blob(c, [(-.98, .1), (-.9, -.7), (0, -1.14), (.9, -.7), (.98, .1), (.78, -.3), (.2, -.62), (-.45, -.45), (-.8, -.2)], hair, tex=.2)
        elif hairdo == "curly":
            for a in range(-48, 140, 24):
                q = math.radians(a)
                circle(c, -math.cos(q) * .78 - .12, -math.sin(q) * .8 - .12, .36, hair)
        elif hairdo in ("bob", "long"):
            blob(c, [(.82, -.42), (.45, -1.02), (-.35, -1.12), (-1.0, -.65), (-1.12 - .2 * wind, .1), (-1.05 - .3 * wind, .85),
                     (-.45, .92), (-.12, .45), (-.1, -.1), (.35, -.45)], hair, tex=.2)
        else:
            blob(c, [(.84, -.45), (.5, -1.02), (-.3, -1.12), (-.95, -.68), (-1.06, .02), (-.8, .55), (-.5, .42),
                     (-.36, -.05), (.1, -.38), (.5, -.44)], hair, tex=.2)
        if hairdo == "bun":
            circle(c, -.95 if view == "side" else 0, -.95 if view == "side" else -1.25, .42, hair, tex=.2)


# ---------- props and weather ----------
def tree(c, x, y, h, leaf="#4c7a56", trunk="#4a3140", sway=0.0, seed=1, bare=False, blossom=None):
    r = random.Random(seed)
    top = (x + sway * h * .12, y - h * .62)
    line(c, [(x, y + 6), (x - h * .02, y - h * .3), top], h * .05, trunk)
    for s in (-1, 1):
        line(c, [(x - h * .01, y - h * .34), (x + s * h * .13, y - h * .5), (top[0] + s * h * .2, y - h * .64)], h * .024, trunk)
    if bare:
        for i in range(9):
            a = math.radians(-160 + i * 17.5)
            line(c, [(top[0], top[1] + h * .08), (top[0] + math.cos(a) * h * r.uniform(.2, .32), top[1] + math.sin(a) * h * r.uniform(.2, .32))], h * .012, trunk)
        return
    for i in range(11):
        a = r.uniform(0, TAU)
        d = r.uniform(.05, .22) * h
        k = i / 10
        circle(c, top[0] + math.cos(a) * d * 1.15 + sway * h * .06 * k, top[1] - h * .08 + math.sin(a) * d * .75, h * r.uniform(.12, .17),
               mixc(mixc(leaf, "#1b1238", .32), leaf, k), tex=.25)
    if blossom:
        for _ in range(40):
            a, d = r.uniform(0, TAU), r.uniform(0, .3) * h
            circle(c, top[0] + math.cos(a) * d * 1.1, top[1] - h * .08 + math.sin(a) * d * .8, h * .012, blossom)


def cloud(c, x, y, s, col="#ffffff", a=0.8, seed=1):
    r = random.Random(seed)
    with layer(c, a):
        for i in range(7):
            k = (i - 3) / 3
            circle(c, x + k * s, y - (1 - k * k) * s * r.uniform(.15, .38), s * r.uniform(.2, .34) * (1.2 - .5 * abs(k)), col)
        box(c, x - s * 1.1, y - s * .18, s * 2.2, s * .3, col, r=s * .15)


def stone(c, x, y, r, col="#4b4a63", seed=3, rot=0.0, light=(1, -1)):
    """A heavy boulder centred on (x, y)."""
    rr = random.Random(seed)
    pts = []
    for i in range(11):
        a = TAU * i / 11 + math.radians(rot)
        k = rr.uniform(.88, 1.06)
        pts.append((x + math.cos(a) * r * k, y + math.sin(a) * r * k))
    blob(c, pts, col, tex=.4, shade=(-light[0] * .7, -light[1] * .7, .75), k=.55)
    a0 = math.radians(rot)
    P = lambda a, d: (x + math.cos(a + a0) * r * d, y + math.sin(a + a0) * r * d)
    ink = mixc(col, "#120a24", .55)
    line(c, [P(-1.9, .9), P(-1.6, .55), P(-1.0, .5), P(-.6, .15)], r * .025, ink)
    line(c, [P(-1.0, .5), P(-.5, .62)], r * .018, ink)
    line(c, [P(2.3, .85), P(2.1, .45), P(1.4, .4)], r * .022, ink)


def lamp(c, x, y, h, on=1.0, col="#2a2438", light="#ffd48a"):
    line(c, [(x, y), (x, y - h), (x + h * .08, y - h * 1.05)], h * .022, col)
    poly(c, [(x + h * .04, y - h * 1.0), (x + h * .13, y - h * 1.0), (x + h * .11, y - h * 1.07), (x + h * .06, y - h * 1.07)], col)
    if on > 0:
        oval(c, x + h * .085, y - h * .985, h * .035, h * .02, mixc(light, "#ffffff", .4))
        glow(c, x + h * .085, y - h * .97, h * .55, light, .75 * on)


def bird(c, x, y, s, flap=0.0, col="#2b2540", face=1, sit=False):
    if sit:
        blob(c, [(x + face * s * .75, y - s * .75), (x + face * s * .3, y - s * 1.1), (x - face * s * .2, y - s * .7), (x - face * s * 1.1, y - s * .15),
                 (x - face * s * .2, y - s * .05), (x + face * s * .45, y - s * .25)], col)
        poly(c, [(x + face * s * .68, y - s * .85), (x + face * s * 1.0, y - s * .72), (x + face * s * .66, y - s * .66)], "#e79a3c")
        circle(c, x + face * s * .42, y - s * .84, s * .07, "#ffffff")
        return
    w = math.sin(flap * TAU) * s * .7
    line(c, [(x - s, y - w), (x - s * .4, y - s * .18 - w * .3), (x, y), (x + s * .4, y - s * .18 - w * .3), (x + s, y - w)], s * .16, col)


def flower(c, x, y, h, col="#f08a8a", k=1.0, sway=0.0, stem="#4c7a56"):
    """k grows it from 0 to 1."""
    if k <= 0:
        return
    tx, ty = x + sway * h * .2, y - h * k
    line(c, [(x, y), (x + sway * h * .05, y - h * k * .5), (tx, ty)], h * .05, stem)
    oval(c, x + h * .1, y - h * k * .4, h * .12 * k, h * .045 * k, stem, rot=-30)
    for i in range(6):
        a = TAU * i / 6
        circle(c, tx + math.cos(a) * h * .12 * k, ty + math.sin(a) * h * .12 * k, h * .1 * k, col)
    circle(c, tx, ty, h * .08 * k, "#ffd77a")


def grass(c, f, x0, x1, n, h, col, t=0.0, seed=2):
    """Tufts along a ground line f(x)."""
    r = random.Random(seed)
    for _ in range(n):
        x = r.uniform(x0, x1)
        y, hh, sw = f(x) + 4, h * r.uniform(.5, 1.2), wob(t, 3.0, .16, x / 700)
        for d in (-.35, 0, .3):
            line(c, [(x + d * 8, y), (x + (d + sw * .5) * hh * .5, y - hh * .55), (x + (d + sw) * hh, y - hh)], 4, col)


def house(c, x, y, w, col="#d98f6c", roof="#5a3550", lit=1.0, light="#ffd48a"):
    h = w * .8
    box(c, x - w / 2, y - h, w, h + 8, col, tex=.2, shade=(-1, .4, .4))
    poly(c, [(x - w * .62, y - h + 4), (x, y - h * 1.65), (x + w * .62, y - h + 4)], roof, tex=.25)
    window(c, x - w * .3, y - h * .72, w * .24, w * .26, lit, light)
    box(c, x + w * .08, y - h * .55, w * .22, h * .55 + 6, mixc(roof, "#1b1238", .3), r=w * .04)


def window(c, x, y, w, h, lit=1.0, light="#ffd48a", frame="#3a2838"):
    box(c, x - w * .06, y - w * .06, w * 1.12, h + w * .12, frame, r=w * .05)
    box(c, x, y, w, h, mixc("#26304f", light, lit))
    line(c, [(x + w / 2, y), (x + w / 2, y + h)], w * .05, frame)
    line(c, [(x, y + h * .45), (x + w, y + h * .45)], w * .05, frame)
    if lit > .1:
        glow(c, x + w / 2, y + h / 2, w * 1.6, light, .4 * lit)


def table(c, x, y, w, h, col="#8a5a48"):
    for s in (-1, 1):
        line(c, [(x + s * w * .42, y - h), (x + s * w * .45, y)], w * .035, mixc(col, "#1b1238", .3))
    box(c, x - w / 2, y - h, w, w * .055, col, r=8, tex=.25)


def chair(c, x, y, h, face=1, col="#6d4450"):
    s = h * .45
    for dx in (-.4, .4):
        line(c, [(x + dx * s, y - s), (x + dx * s * 1.1, y)], h * .05, mixc(col, "#1b1238", .25))
    line(c, [(x - face * .45 * s, y - s), (x - face * .6 * s, y - h)], h * .06, col)
    box(c, x - s * .55, y - s - h * .03, s * 1.1, h * .07, col, r=6)


def mug(c, x, y, s, col="#e9e2d4", t=0.0, steam=1.0):
    c.save()
    c.set_line_width(s * .13)
    c.set_source_rgba(*rgba(col))
    c.arc(x + s * .5, y - s * .5, s * .26, 0, TAU)
    c.stroke()
    c.restore()
    box(c, x - s * .45, y - s, s * .95, s, col, r=s * .16, shade=(-1, .3, .35))
    for i in (-1, 1):
        if steam > 0:
            line(c, [(x + i * s * .18 + wob(t, 2.4, s * .09, k * .25 + i), y - s * (1.15 + .28 * k)) for k in range(5)],
                 s * .07, (1, 1, 1, .32 * steam))


def phone(c, x, y, s, lit=1.0, rot=0.0, screen="#bfe0ff"):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    box(c, -s * .28, -s * .5, s * .56, s, "#1c1826", r=s * .08)
    box(c, -s * .23, -s * .43, s * .46, s * .86, mixc("#2a2a3a", screen, lit), r=s * .04)
    c.restore()
    if lit > 0:
        glow(c, x, y, s * 2.4, screen, .55 * lit)


def suitcase(c, x, y, w, col="#b5533c"):
    h = w * .68
    line(c, [(x - w * .14, y - h), (x - w * .12, y - h * 1.2), (x + w * .12, y - h * 1.2), (x + w * .14, y - h)], w * .05, mixc(col, "#1b1238", .4))
    box(c, x - w / 2, y - h, w, h, col, r=w * .08, tex=.25, shade=(-1, .4, .4))
    for s in (-.28, .28):
        box(c, x + s * w - w * .03, y - h, w * .06, h, mixc(col, "#1b1238", .35))


def balloon(c, hand, x, y, r, col="#e2574c"):
    line(c, [hand, ((hand[0] + x) / 2 + r * .2, (hand[1] + y) / 2 + r * .6), (x, y + r * 1.15)], 3, "#f5e8d8")
    oval(c, x, y, r * .92, r * 1.1, col, tex=.12, shade=(-.8, .6, .45))
    poly(c, [(x - r * .12, y + r * 1.2), (x, y + r * 1.05), (x + r * .12, y + r * 1.2)], col)
    oval(c, x + r * .32, y - r * .45, r * .13, r * .26, (1, 1, 1, .5), rot=25)


def boat(c, x, y, w, col="#b5533c", paper=False, rot=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(rot))
    if paper:
        poly(c, [(-w * .22, 0), (0, -w * .42), (w * .22, 0)], "#fff8ea", shade=(-1, 0, .3))
        poly(c, [(-w * .5, -w * .1), (w * .5, -w * .1), (w * .28, w * .14), (-w * .28, w * .14)], "#f1e6d2", shade=(-1, .3, .3))
    else:
        blob(c, [(-w * .5, -w * .1), (0, -w * .05), (w * .52, -w * .12), (w * .36, w * .1), (-w * .34, w * .1)], col, tex=.25, k=.5)
    c.restore()


def cat(c, x, y, s, col="#3a3048", tail=0.0, face=1):
    """Sitting cat."""
    f = face
    line(c, [(x - f * s * .3, y - s * .08), (x - f * s * .7, y - s * .15), (x - f * s * (.8 + .1 * tail), y - s * (.5 + .1 * tail))], s * .1, col)
    blob(c, [(x - f * s * .38, y), (x - f * s * .34, y - s * .4), (x, y - s * .7), (x + f * s * .24, y - s * .4), (x + f * s * .26, y)], col, tex=.2)
    circle(c, x + f * s * .1, y - s * .8, s * .24, col)
    for d in (-.1, .26):
        poly(c, [(x + f * s * (d - .06), y - s * .92), (x + f * s * (d + .02), y - s * 1.16), (x + f * s * (d + .1), y - s * .92)], col)
    circle(c, x + f * s * .19, y - s * .82, s * .028, "#ffe08a")


def stars(c, n=90, y1=1100, t=0.0, a=0.9, seed=4):
    r = random.Random(seed)
    for _ in range(n):
        x, y, s = r.uniform(0, W), r.uniform(0, y1), r.choice([1.5, 2, 2.4, 3.6])
        circle(c, x, y, s, (1, .96, .86, a * (.55 + wob(t, r.uniform(1.5, 4), .4, r.random())) * (1 - .6 * y / y1)))


def rain(c, t, n=110, a=0.4, slant=0.18, speed=1700, seed=6, col="#dfe8ff"):
    r = random.Random(seed)
    for _ in range(n):
        z = r.uniform(.5, 1.2)
        y = (r.uniform(0, H + 200) + t * speed * z) % (H + 200) - 100
        x = (r.uniform(0, W + 500) - y * slant) % (W + 100) - 50
        line(c, [(x, y), (x - slant * 58 * z, y + 58 * z)], 2.6 * z, rgba(col, a * z), smooth=False)


def snow(c, t, n=110, a=0.85, seed=7, col="#ffffff", speed=95):
    """Also works for petals, ash, pollen or leaves: change col and speed."""
    r = random.Random(seed)
    for _ in range(n):
        z = r.uniform(.4, 1.3)
        y = (r.uniform(0, H + 60) + t * speed * z) % (H + 60) - 30
        x = (r.uniform(0, W) + wob(t, r.uniform(3, 6), 26 * z, r.random())) % W
        circle(c, x, y, 5 * z, rgba(col, a * min(1, z)))


def dust(c, x, y, k, s=200, col="#e9c9a8", seed=8):
    """A puff that bursts outward as k goes 0 -> 1 (landing, footstep, slam)."""
    if not 0 < k < 1:
        return
    r = random.Random(seed)
    for _ in range(16):
        a, d = r.uniform(math.pi, TAU), r.uniform(.3, 1) * s * (1 - (1 - k) ** 3)
        circle(c, x + math.cos(a) * d * 1.5, y + math.sin(a) * d * .45, s * r.uniform(.08, .2) * (.5 + k), rgba(col, .55 * (1 - k)))
