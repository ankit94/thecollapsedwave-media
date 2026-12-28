"""You won't ride unless someone holds the seat... The fear of starting is a hand on the saddle.
Shot 1 (side, tracking): a mother wobbles stiffly on a red bike along a seaside promenade while
her teenage daughter runs behind holding the seat; near the end the daughter's hand quietly opens.
Shot 2 (close-up): on "back" the mother turns her head and sees her daughter far behind, waving.
Shot 3 (wide): she sits up and rides alone, smiling and waving, gulls flying with her, toward a
lighthouse and the rising sun: a road ahead that only riding alone opens up."""
import storykit as sk
from storykit import *
from story_reel import Shot

QUOTE = "You won’t ride unless someone holds the seat. Look back. You’ve been riding on your own."
CREDITS = "Neville Goddard|Joseph Campbell"
MOOD = "bold"
COVER = 1.2

RED, CREAM, INK = "#d8432f", "#f3e2c2", "#33304f"
MOM = dict(coat="#2f3d6b", pants="#4a3a48", skin="#b07a55", hair="#24161c", hairdo="long", scarf=RED,
           shoes="#2a1e26")
KID = dict(coat="#7a8a3a", pants="#3d4a74", skin="#c08a62", hair="#3a2420", hairdo="curly", shoes="#f3ecdf")


# ---------- small kinematics so hands hold bars and feet push pedals ----------
def _ik(A, B, L1, L2, f, bend):
    dx, dy = (B[0] - A[0]) * f, B[1] - A[1]
    d = min(math.hypot(dx, dy), (L1 + L2) * .995)
    phi = math.atan2(dx, dy)
    cb = clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * max(d, 1e-3)), -1, 1)
    a1 = phi + bend * math.acos(cb)
    E = (A[0] + f * math.sin(a1) * L1, A[1] + math.cos(a1) * L1)
    a2 = math.atan2((B[0] - E[0]) * f, B[1] - E[1])
    return math.degrees(a1), math.degrees(a2)


def _shoulder(P, h, lean, f):
    a = math.radians(lean)
    N = (P[0] + f * math.sin(a) * .27 * h, P[1] - math.cos(a) * .27 * h)
    return (lerp(P[0], N[0], .9), lerp(P[1], N[1], .9) + .012 * h)


def _ground_for(P, h, p):
    """ground y that puts person()'s hip exactly at P."""
    ys = []
    for q in (p["leg"], p["leg2"]):
        k = math.cos(math.radians(q[0])) * .205 * h
        ys += [k + math.cos(math.radians(q[0] - q[1])) * .205 * h, k * .9]
    return P[1] + max(max(ys) + .022 * h, .07 * h + p["seat"] * h)


def arm_to(p, P, h, target, f=1, near=True):
    s0 = _shoulder(P, h, p["lean"], f)
    a1, a2 = _ik(s0, target, .15 * h, .14 * h, f, -1)
    p["arm" if near else "arm2"] = (a1 - p["lean"] * .25, a2 - a1)


def ring(c, x, y, r, w, col):
    c.new_path()
    c.arc(x, y, r, 0, TAU)
    c.set_line_width(w)
    c.set_source_rgba(*rgba(col))
    c.stroke()


def bike(c, x, g, h, crank, col=RED, part="all"):
    """City bike facing right, wheels on ground g. Returns seat, bars and the two pedals."""
    R = .2 * h
    rw, fw = (x - .3 * h, g - R), (x + .3 * h, g - R)
    bb = (x - .03 * h, g - .17 * h)
    seat = (bb[0] - .1 * h, bb[1] - .29 * h)
    ht = (fw[0] - .07 * h, g - .5 * h)
    bars = (ht[0] - .07 * h, ht[1] - .06 * h)
    L = .1 * h
    pa = lambda a: (bb[0] + math.sin(a) * L, bb[1] - math.cos(a) * L)
    p1, p2 = pa(crank), pa(crank + math.pi)
    tyre, dark = "#2a2238", mixc(col, "#1b1238", .35)
    if part in ("all", "back"):
        line(c, [bb, p2], .028 * h, "#3a3046")
        box(c, p2[0] - .035 * h, p2[1] - .01 * h, .07 * h, .02 * h, "#3a3046", r=3)
        for w in (rw, fw):
            ring(c, *w, R, .045 * h, tyre)
            ring(c, *w, R * .9, .012 * h, "#b9b3c4")
            for i in range(8):
                a = crank * .55 + i * math.pi / 4
                line(c, [w, (w[0] + math.cos(a) * R * .88, w[1] + math.sin(a) * R * .88)], .004 * h + 1, "#c9c3d4", smooth=False)
            circle(c, *w, .02 * h, "#c9c3d4")
        poly(c, [(rw[0] - .19 * h, rw[1] - .07 * h), (rw[0] + .12 * h, rw[1] - .07 * h), (rw[0] + .1 * h, rw[1] - .045 * h),
                 (rw[0] - .17 * h, rw[1] - .05 * h)], dark)                      # rear rack
        line(c, [rw, bb], .03 * h, col, smooth=False)
        line(c, [rw, (seat[0] + .01 * h, seat[1] + .03 * h)], .026 * h, col, smooth=False)
        line(c, [bb, (seat[0] + .01 * h, seat[1] + .03 * h)], .034 * h, col, smooth=False)
        line(c, [bb, (lerp(bb[0], ht[0], .5), g - .2 * h), (ht[0] + .005 * h, ht[1] + .1 * h)], .036 * h, col)  # step-through
        line(c, [ht, (ht[0] + .02 * h, ht[1] + .08 * h), fw], .03 * h, col)
        line(c, [ht, (ht[0] - .01 * h, ht[1] - .06 * h), bars], .022 * h, "#3a3046")
        circle(c, *bb, .045 * h, dark)
        line(c, [bb, p1], .03 * h, "#4a4058")
        box(c, p1[0] - .035 * h, p1[1] - .01 * h, .07 * h, .02 * h, "#4a4058", r=3)
        # front basket with flowers
        bx, by = fw[0] - .02 * h, ht[1] + .02 * h
        for i, cc in enumerate(("#f6e7a8", "#f4a3a0", "#fff4e6")):
            circle(c, bx - .04 * h + i * .045 * h, by - .035 * h + (i % 2) * .012 * h, .03 * h, cc)
        poly(c, [(bx - .1 * h, by - .02 * h), (bx + .11 * h, by - .02 * h), (bx + .09 * h, by + .1 * h), (bx - .08 * h, by + .1 * h)],
             "#c99a5e", tex=.4)
        for i in range(4):
            line(c, [(bx - .08 * h + i * .055 * h, by - .01 * h), (bx - .07 * h + i * .05 * h, by + .09 * h)], 3, "#9a6e40", smooth=False)
        blob(c, [(seat[0] - .06 * h, seat[1] + .005 * h), (seat[0] - .05 * h, seat[1] - .022 * h), (seat[0] + .07 * h, seat[1] - .012 * h),
                 (seat[0] + .06 * h, seat[1] + .012 * h)], "#3a2a2e")          # saddle
    return dict(seat=seat, bars=bars, p1=p1, p2=p2, bb=bb, fw=fw, rw=rw)


def rider(c, x, g, h, crank, lean=14, head=0, wave=0.0, look=0.0, **kw):
    """Mother on the bike: hip on the saddle, feet on the pedals, hands on the bars."""
    b = bike(c, x, g, h, crank)
    P = (b["seat"][0] + .01 * h, b["seat"][1] - .03 * h)
    p = pose(lean=lean, head=head)
    a1, a2 = _ik(P, b["p1"], .205 * h, .205 * h, 1, 1)
    p["leg"] = (a1, a1 - a2)
    a1, a2 = _ik(P, b["p2"], .205 * h, .205 * h, 1, 1)
    p["leg2"] = (a1, a1 - a2)
    arm_to(p, P, h, (b["bars"][0] + .02 * h, b["bars"][1] + .01 * h), near=False)
    arm_to(p, P, h, (b["bars"][0] + .03 * h, b["bars"][1] + .012 * h), near=True)
    if wave > 0:
        w = (lerp(p["arm"][0], 150 + wob(wave * 3, 1, 14), clamp(wave)), lerp(p["arm"][1], 18, clamp(wave)))
        p["arm"] = w
    gy = _ground_for(P, h, p)
    j = person(c, P[0], gy, h, p, **kw)
    if look > 0:                                   # she turns her head to look back
        args = dict(MOM, **{k: v for k, v in kw.items() if k in MOM})
        Hc, r = j["head"], j["r"]
        c.save()
        c.translate(*Hc)
        c.rotate(-math.radians(p["lean"] * .45 + head - 20 * look))
        c.scale(-r * 1.02, r * 1.02)
        sk._head(c, "side", args["skin"], args["hair"], args["hairdo"], kw.get("mood", 0), kw.get("eyes", "open"),
                 kw.get("blink", 0), lambda col, k=.32: mixc(col, "#1b1238", k), kw.get("wind", 0) * .3, -1)
        c.restore()
    return j, b


def runner(c, x, ground, h, phase, hand=None, effort=.5, **kw):
    p = walk(phase, effort)
    p.update(lean=10 + 8 * effort)
    if hand:
        ys = []                                    # hip height from the gait, then reach the saddle
        for q in (p["leg"], p["leg2"]):
            k = math.cos(math.radians(q[0])) * .205 * h
            ys += [k + math.cos(math.radians(q[0] - q[1])) * .205 * h, k * .9]
        P = (x, ground - max(max(ys) + .022 * h, .07 * h))
        arm_to(p, P, h, hand, near=True)
    return person(c, x, ground, h, p, **kw)


# ---------- the world ----------
def morning_sky(c, k=0.0):
    sky(c, [(0, mixc("#ef9f7c", "#f4b088", k)), (.35, mixc("#f5c39b", "#f8d4a8", k)), (.6, mixc("#f8dcbc", "#fbe8c8", k)), (1, "#f8e4c4")])


def sea(c, top, t, glints=1.0, sun_x=None, gold=0.0):
    poly(c, [(-20, top), (W + 20, top), (W + 20, H + 20), (-20, H + 20)], "#8e8db5", tex=.12)
    poly(c, [(-20, top), (W + 20, top), (W + 20, top + 26), (-20, top + 26)], "#a9a6c8")
    r = random.Random(3)
    for i in range(46):
        y = top + 30 + r.random() ** 1.6 * 380
        x = (r.uniform(-100, W + 100) - t * 30 * (1 + (y - top) / 300)) % (W + 200) - 100
        line(c, [(x, y), (x + 20 + (y - top) * .12, y)], 3 + (y - top) / 120, (1, .96, .92, .35 * glints))
    if sun_x is not None and gold > 0:
        for i in range(22):
            y = top + 10 + i * 18
            wdt = 30 + i * 14 + wob(t + i * .2, 1.3, 10)
            line(c, [(sun_x - wdt / 2 + wob(t, 1.7, 8, i * .3), y), (sun_x + wdt / 2, y)], 6 + i * .4, (1, .88, .55, gold * (.75 - i * .025)))


def promenade(c, g, t, speed, rail=True):
    """Promenade floor from y g down, railing behind; it all slides by at `speed` px/s."""
    s = t * speed
    if rail:
        top = g - 170
        line(c, [(-20, top), (W + 20, top)], 12, INK, smooth=False)
        line(c, [(-20, top + 60), (W + 20, top + 60)], 6, INK, smooth=False)
        for i in range(14):
            x = (i * 110 - s) % (W + 220) - 110
            line(c, [(x, top - 6), (x, g - 30)], 10, INK, smooth=False)
        for i in range(3):                         # lamp posts
            x = (i * 520 + 260 - s) % (W + 520) - 260
            line(c, [(x, g - 30), (x, g - 560)], 16, INK, smooth=False)
            line(c, [(x, g - 560), (x + 40, g - 590), (x + 70, g - 570)], 12, INK)
            oval(c, x + 70, g - 556, 26, 20, "#fbecd0")
    poly(c, [(-20, g - 40), (W + 20, g - 40), (W + 20, H + 20), (-20, H + 20)], CREAM, tex=.18)
    poly(c, [(-20, g - 40), (W + 20, g - 40), (W + 20, g - 26), (-20, g - 26)], "#d8bf98")
    for i in range(18):
        x = (i * 140 - s * 1.05) % (W + 280) - 140
        line(c, [(x, g - 26), (x - 60, H)], 4, "#e0c8a2", smooth=False)
    line(c, [(-20, g + 120), (W + 20, g + 120)], 4, "#e0c8a2", smooth=False)


def planters(c, y, t, speed):
    s = t * speed
    for i in range(6):
        x = (i * 300 - s) % (W + 600) - 300
        box(c, x, y, 230, 260, "#c97f55", r=10, tex=.3)
        for k in range(5):
            blob(c, [(x + 20 + k * 42, y + 10), (x + k * 42 + 4, y - 50 - (k % 2) * 30), (x + 40 + k * 42, y - 80 - (k % 3) * 20),
                     (x + 70 + k * 42, y - 30), (x + 56 + k * 42, y + 10)], ["#6f7a3a", "#5a6530", "#87913f"][k % 3], tex=.25)


# ---------- shots ----------
def wobbly(c, t, T):
    morning_sky(c)
    sea(c, 1060, t)
    blob(c, [(-40, 1062), (120, 1010), (260, 1030), (380, 1062)], "#a98aa0")  # far headland
    g = 1560
    promenade(c, g, t, 240)
    for i in range(2):                             # gulls overhead, unbothered
        x = (420 + i * 380 + t * 40) % (W + 200) - 100
        bird(c, x, 820 + i * 70 + wob(t, 1.8, 14, i * .4), 34, flap=t * 5 + i, col="#4a4466")
    w = wob(t, .85, 1) * 1.0 + wob(t, .37, .5)     # the wobble
    let = seg(t, T.said - .9, T.said + .1)        # near the end her hand opens, unnoticed
    with layer(c):
        c.translate(640, g)
        c.rotate(math.radians(3.2 * w))
        c.translate(-640 + 14 * w, -g)
        h = 430
        j, b = rider(c, 640, g, h, t * 4.2, lean=18, head=wob(t, .85, 3), mood=-1, eyes="wide",
                     blink=1 if 1.9 < t < 2.05 else 0, wind=.5, **MOM)
    sx, sy = b["seat"]
    ang = math.radians(3.2 * w)                    # the saddle's place in the frame, after the wobble
    dx, dy = sx - 640, sy - g
    sx2 = 640 + dx * math.cos(ang) - dy * math.sin(ang) + 14 * w
    sy2 = g + dx * math.sin(ang) + dy * math.cos(ang)
    kx = lerp(sx2 - 175, sx2 - 400, let ** 1.3)
    grip = (sx2 - 34, sy2 + 14)
    hand = grip if let < .02 else (lerp(grip[0], kx + 95, let), lerp(grip[1], grip[1] - 40, let))
    runner(c, kx, g + 6, 370, t * 1.25 * (1 - .5 * let), hand=hand, effort=.45 - .35 * let, mood=.8, eyes="open", **KID)


def look_back(c, t, T):
    tb = T.at("back")
    lk = seg(t, tb - .15, tb + .25)
    morning_sky(c, .2)
    sea(c, 1240, t, .6)
    # far behind, standing still, the daughter waves; she drifts away as we ride on
    d = seg(t, 0, T.dur)
    g2 = 1610
    with layer(c):
        line(c, [(-20, g2 - 120), (W + 20, g2 - 120)], 6, INK, smooth=False)
        for i in range(16):
            x = (i * 70 - t * 160) % (W + 140) - 70
            line(c, [(x, g2 - 124), (x, g2 - 20)], 5, INK, smooth=False)
        poly(c, [(-20, g2 - 20), (W + 20, g2 - 20), (W + 20, H + 20), (-20, H + 20)], CREAM, tex=.18)
        kx = lerp(210, 130, d)
        kh = lerp(300, 240, d)
        p = POSES["cheer"].copy()
        p["arm"] = (150 + wob(t, .6, 18), 14)
        p["arm2"] = (-150 - wob(t, .6, 18, .5), -14)
        person(c, kx, g2, kh, p, mood=1, eyes="open", **KID)
    h = 1500
    sway = wob(t, 1.3, 1.2)
    with layer(c):
        c.translate(0, 6 * sway)
        rider(c, 600, 2250, h, t * 3, lean=16 + 4 * lk, head=-6 * lk + wob(t, 1.2, 2), look=lk,
              mood=lerp(-.8, .5, seg(t, tb + .15, T.dur)), eyes="wide" if lk > .5 else "open",
              blink=1 if .55 < t < .68 else 0, wind=.05 + .05 * wob(t, 1.1), **MOM)


def own(c, t, T):
    to = T.at("own")
    up = seg(t, 0, .9)
    sun = seg(t, 0, T.dur)
    morning_sky(c, .6 + .4 * sun)
    sx, sy = 790, lerp(1090, 1000, sun)
    glow(c, sx, sy, 460, "#ffe0a0", .55 + .2 * sun)
    circle(c, sx, sy, 78, "#fff2cf")
    sea(c, 1150, t, 1, sx, .5 + .5 * sun)
    blob(c, [(760, 1152), (880, 1100), (1010, 1086), (1110, 1110), (1110, 1152)], "#9b7a92")   # headland + lighthouse
    poly(c, [(948, 1100), (972, 1100), (966, 960), (954, 960)], "#f6ecdc")
    for y in (1000, 1050):
        poly(c, [(950, y), (970, y), (969, y + 18), (951, y + 18)], RED)
    box(c, 946, 940, 28, 22, INK, r=4)
    glow(c, 960, 950, 120, "#fff0c0", .6 + .3 * wob(t, 1.4, 1))
    g = 1650
    promenade(c, g, t, 150)
    # far back, the daughter cheers, already small
    kx = lerp(170, 90, sun)
    p = POSES["cheer"].copy()
    jump = abs(math.sin(t * 4.2)) * 22
    p["arm"], p["arm2"] = (160 + wob(t, .5, 12), 10), (-160, -10)
    person(c, kx, g - 60 - jump, 210, p, mood=1, eyes="closed", **KID)
    # she sits up, rides alone and waves
    x = lerp(470, 540, sun)
    h = 500
    j, b = rider(c, x, g, h, t * 3.4, lean=lerp(16, 2, up), head=lerp(4, -12, up), wave=seg(t, to - .2, to + .4),
                 mood=lerp(.3, 1, up), eyes="open", blink=1 if 1.4 < t < 1.55 else 0, wind=.9 + .15 * wob(t, 1.3), **MOM)
    # gulls come and fly along with her
    for i in range(3):
        k = seg(t, to - .4 + i * .2, to + .8 + i * .2)
        gx = lerp(W + 120, x + 140 + i * 110, k) + wob(t, 2, 20, i)
        gy = 940 + i * 70 + wob(t, 1.5, 18, i * .3)
        if k > 0:
            bird(c, gx, gy, 50, flap=t * 4.5 + i * .7, col="#4a4466", face=1)
    planters(c, 1830, t, 210)


SHOTS = [Shot(wobbly, sents=(0,)), Shot(look_back, sents=(1,)), Shot(own, sents=(2,))]
