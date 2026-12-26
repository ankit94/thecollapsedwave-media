"""You boil over at one small comment... HE is the kettle. Shot 1: his daughter says one small thing in the
kitchen doorway; behind him the red kettle screams on the flame, his face goes red and steam puffs off his head.
Shot 2: close: his hand lifts the kettle off the flame, the burner dies, he closes his eyes and breathes;
the jet of steam (and his red face) settle to one soft curl. Shot 3: at the table he pours a cup and slides it
to her; her crossed arms open around it and the two cups' steam meets in a heart."""
from storykit import *
from story_reel import Shot

QUOTE = "You boil over at one small comment. Step off the heat for one breath. Then pour something kind."
CREDITS = "Viktor Frankl|Thich Nhat Hanh"
MOOD = "calm"
COVER = 1.2

KET = "#d8343c"
WALL, HOT = "#b9d1a0", "#f0a07c"
HIM = dict(coat="#c9333c", pants="#3b3f52", skin="#e6b88e", hair="#1c1618", hairdo="short", shoes="#2a2228")
HER = dict(coat="#a48fdb", pants="#2f3448", skin="#d9a47c", hair="#2a1d22", hairdo="long", shoes="#f1ece2")


def joints(*a, **k):
    """Where a person's hands etc. would be, without drawing."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2, 2)
    return person(cairo.Context(s), *a, **k)


def ik(S, Hd, a, b, bend=1):
    """Elbow for a two-part arm from shoulder S to hand Hd."""
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]
    d = min(math.hypot(dx, dy), a + b - 1)
    ang = math.atan2(dy, dx)
    cosA = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)
    e = ang + bend * math.acos(cosA)
    E = (S[0] + math.cos(e) * a, S[1] + math.sin(e) * a)
    Hn = (S[0] + math.cos(ang) * d, S[1] + math.sin(ang) * d)
    return E, Hn


def arm_to(c, j, h, target, col, skin, bend=1):
    P, N = j["hip"], j["neck"]
    S = (lerp(P[0], N[0], .9), lerp(P[1], N[1], .9) + .012 * h)
    E, Hn = ik(S, target, .15 * h, .14 * h, bend)
    line(c, [S, E, Hn], .062 * h, col, smooth=False)
    circle(c, Hn[0], Hn[1], .062 * h * .55, skin)
    return Hn


def head_space(c, j, p, f, fn):
    """Draw in the head's own units (radius 1, facing +x), side view."""
    c.save()
    c.translate(*j["head"])
    c.rotate(math.radians((p["lean"] * .45 + p["head"]) * f))
    c.scale(f * j["r"], j["r"])
    fn()
    c.restore()


def cross_brow(c, j, p, f, k, col="#1c1618"):
    if k > .02:
        head_space(c, j, p, f, lambda: line(c, [(.2, -.46), (.64, -.2)], .13, rgba(col, k)))


def kettle(c, x, y, s, heat, t, d=1, tilt=0.0, rattle=0.0, col=KET):
    """Enamel kettle standing on (x, y), s wide, spout toward d. Returns (handle top, spout tip)."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(tilt))
    blob(c, [(-.46 * s, .01 * s), (-.53 * s, -.3 * s), (-.36 * s, -.62 * s), (0, -.73 * s), (.36 * s, -.62 * s),
             (.53 * s, -.3 * s), (.46 * s, .01 * s)], col, tex=.12, shade=(-d * .6, .5, .45))
    box(c, -.47 * s, -.07 * s, .94 * s, .08 * s, mixc(col, "#2a1420", .35), r=.03 * s)
    poly(c, [(d * .38 * s, -.17 * s), (d * .86 * s, -.6 * s), (d * .82 * s, -.69 * s), (d * .4 * s, -.46 * s)], mixc(col, "#2a1420", .12))
    oval(c, -d * .2 * s, -.42 * s, .07 * s, .16 * s, (1, 1, 1, .35), rot=-d * 25)
    oval(c, 0, -.72 * s - rattle, .22 * s, .055 * s, mixc(col, "#2a1420", .25))
    circle(c, 0, -.79 * s - rattle * 1.6, .055 * s, "#2a2430")
    line(c, [(-.34 * s, -.6 * s), (-.3 * s, -.98 * s), (.3 * s, -.98 * s), (.34 * s, -.6 * s)], .07 * s, "#2a2430")
    c.restore()
    a = math.radians(tilt)
    rot = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
    return rot(0, -.98 * s), rot(d * .86 * s, -.66 * s)


def steam(c, tip, d, heat, t, s, top=720):
    """heat 1: a hard jet with whistle lines; heat 0.1: one slow curl."""
    sx, sy = tip
    if heat > .25:
        for i in range(18):
            q = (t * 1.9 + i / 18) % 1
            x = sx + d * q * 320 * heat + wob(t, .5, 10, i * .3) * q
            y = sy - q * 330 * heat - q * q * 120
            a = .75 * (1 - q) * clamp((heat - .25) / .5) * clamp((y - top) / 120)
            circle(c, x, y, s * (.05 + .2 * q), (1, 1, 1, a))
        if heat > .75:
            for i in range(3):                         # the whistle
                k = (t * 3 + i / 3) % 1
                r = 40 + 60 * k
                c.save()
                c.set_source_rgba(1, 1, 1, .7 * (1 - k))
                c.set_line_width(5)
                c.arc(sx, sy, r, math.radians(-70 if d > 0 else 200), math.radians(-20 if d > 0 else 250))
                c.stroke()
                c.restore()
    w = clamp(1.4 - heat * 1.6)
    if w > 0:                                          # the soft curl
        pts = [(sx + d * 10 + wob(t + k * .25, 2.6, 18 * k), sy - 14 - k * 46) for k in range(8)]
        line(c, pts, 12, (1, 1, 1, .5 * w))


def flames(c, x, y, k, t, n=9, w=190):
    if k <= .01:
        return
    glow(c, x, y - 10, w * .9, "#6aa8ff", .45 * k)
    for i in range(n):
        fx = x - w / 2 + w * i / (n - 1)
        hh = (34 + 10 * wob(t, .23, 1, i * .37)) * k
        poly(c, [(fx - 11, y), (fx + wob(t, .3, 3, i), y - hh), (fx + 11, y)], "#3b6cf0")
        poly(c, [(fx - 5, y), (fx, y - hh * .55), (fx + 5, y)], "#bfe2ff")


def puffs(c, j, k, t, n=3, big=1.0):
    """Cartoon steam off a hot head."""
    if k <= .02:
        return
    hx, hy, r = j["head"][0], j["head"][1], j["r"]
    for side in (-1, 1):
        for i in range(n):
            q = (t * 1.3 + i / n + (.5 if side > 0 else 0)) % 1
            circle(c, hx + side * (r * .9 + 60 * q * big), hy - r * .6 - 120 * q * big, (16 + 30 * q) * big, (1, 1, 1, .85 * k * (1 - q)))


def tiles(c, x0, y0, x1, y1, col, gap=64):
    box(c, x0, y0, x1 - x0, y1 - y0, col, tex=.08)
    for x in range(int(x0), int(x1), gap):
        line(c, [(x, y0), (x, y1)], 3, mixc(col, "#5a5a50", .25))
    for y in range(int(y0), int(y1), gap):
        line(c, [(x0, y), (x1, y)], 3, mixc(col, "#5a5a50", .25))


def bubble(c, x, y, t, a=1.0):
    """A small speech bubble with three dots: the small comment."""
    with layer(c, a):
        poly(c, [(x - 40, y + 30), (x - 74, y + 84), (x - 6, y + 40)], "#fbf6ec")
        oval(c, x, y, 92, 58, "#fbf6ec", shade=(0, 1, .15))
        for i in range(3):
            k = .6 + .4 * clamp(math.sin(t * 5 - i * .9))
            circle(c, x - 34 + i * 34, y, 9 * k + 2, "#6a5a70")


def kitchen(c, heat, t):
    """The kitchen, wide: doorway at left, counter and stove at right."""
    sky(c, [(0, mixc(WALL, HOT, heat * .55)), (.6, mixc(WALL, HOT, heat * .8)), (1, mixc(WALL, HOT, heat))], tex=.1)
    # doorway to the hall
    box(c, 60, 1000, 330, 760, "#7e8c99", tex=.15)
    glow(c, 225, 1300, 300, "#dfe8f0", .25)
    box(c, 44, 986, 362, 22, "#e9e0cc")
    box(c, 44, 986, 22, 780, "#e9e0cc")
    box(c, 384, 986, 22, 780, "#e9e0cc")
    # backsplash, counter, stove
    tiles(c, 430, 1040, 1200, 1450, mixc("#f1e6cf", "#ffd0b0", heat * .5))
    box(c, 430, 1470, 800, 270, "#6e8d68", tex=.2, shade=(1, .3, .3))
    for x in (450, 720):
        box(c, x + 14, 1490, 240, 230, mixc("#6e8d68", "#ffffff", .08), r=8)
        line(c, [(x + 120, 1520), (x + 120, 1560)], 8, "#3a3038")
    box(c, 425, 1436, 800, 40, "#e9e0cc", r=6, shade=(0, 1, .25))
    box(c, 705, 1420, 290, 20, "#34323a", r=6)
    poly(c, [(-200, 1740), (1300, 1740), (1300, 2500), (-200, 2500)], "#a7765a", tex=.3)
    for i in range(7):
        line(c, [(-200 + i * 250, 1740), (-400 + i * 300, 2500)], 4, "#8a5e48")


def boil(c, t, T):
    tb = T.at("boil")
    hit = seg(t, tb - .1, tb + .35)
    heat = .72 + .28 * hit
    zoom = 1.2 + .07 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 560, 1290, zoom)
        kitchen(c, heat, t)
        glow(c, 850, 1380, 480, "#ff6a3c", .4 * heat)
        flames(c, 850, 1420, .95 + .25 * heat, t, w=190)
        rat = abs(math.sin(t * 22)) * 10 * heat
        jig = wob(t, .09, 3 * heat)
        _, tip = kettle(c, 850 + jig, 1418, 210, heat, t, d=-1, rattle=rat)
        # her: one small comment, arms crossed in the doorway
        hp = pose(lean=-2, head=-4 + wob(t, 3, 2), arm=(36, 112), arm2=(42, 108), leg=(3, 3), leg2=(-5, 3))
        person(c, 225, 1745, 500, hp, face=1, mood=-.25, eyes="open", blink=1 if 2.0 < t < 2.13 else 0, **HER)
        bubble(c, 370, 1185, t, pop(t, 0, .4) if t > 0 else 1)
        # him: turning red, steaming like the kettle behind him
        skin = mixc(HIM["skin"], "#e2483c", .45 + .25 * hit)
        p = pose(lean=-4 - 4 * hit, head=-8 + wob(t, .15, 1.5 * heat), arm=(12, 40), arm2=(-10, 36), leg=(4, 3), leg2=(-6, 3))
        j = person(c, 525, 1775, 560, p, face=-1, mood=-.55, eyes="wide", **{**HIM, "skin": skin})
        cross_brow(c, j, p, -1, 1)
        steam(c, tip, -1, heat, t, 210, top=1000)
        puffs(c, j, .55 + .45 * hit, t, big=1 + .6 * hit)


def breathe(c, t, T):
    toff, theat, tbr = T.at("off"), T.at("heat"), T.at("breath")
    lift = seg(t, toff - .25, toff + .35)
    down = seg(t, theat - .1, theat + .45)
    flame = 1 - seg(t, theat, theat + .4)
    calm = seg(t, tbr - .3, tbr + 1.1)
    heat = (1 - .55 * lift) * (1 - .9 * seg(t, theat - .1, tbr + .6))
    sky(c, [(0, mixc(HOT, WALL, .25 + .75 * calm)), (.6, mixc(HOT, WALL, .15 + .85 * calm)), (1, mixc(HOT, "#cfe0bf", calm))], tex=.1)
    with layer(c):
        cam(c, 560, 1180 - 20 * calm, 1.0 + .03 * seg(t, 0, T.dur))
        tiles(c, -60, 980, 1200, 1700, mixc("#ffd2b4", "#f1e6cf", .3 + .7 * calm), gap=96)
        glow(c, 800, 1640, 500, "#ff6a3c", .4 * heat)
        box(c, -60, 1690, 1260, 60, "#e9e0cc", shade=(0, 1, .25))
        box(c, -60, 1750, 1260, 600, "#6e8d68", tex=.2)
        box(c, 660, 1676, 330, 24, "#34323a", r=8)          # stove plate
        box(c, 520, 1666, 160, 26, "#b0794f", r=8, tex=.3)  # wooden trivet
        cx, cy = 905, 1830                                  # the knob turns off
        circle(c, cx, cy, 40, "#2c2a30")
        line(c, [(cx, cy), (cx + 30 * math.sin(math.radians(-90 * (1 - flame))), cy - 30 * math.cos(math.radians(-90 * (1 - flame))))], 10, "#e9e0cc")
        flames(c, 805, 1676, flame * (.9 + .25 * (1 - lift)), t, n=11, w=230)
        kx = lerp(805, 625, down)
        ky = 1668 - 150 * lift * (1 - down) - 4 * down
        jig = wob(t, .09, 3 * (1 - lift))
        rat = abs(math.sin(t * 22)) * 9 * (1 - lift)
        hdl, tip = kettle(c, kx + jig, ky, 290, heat, t, d=1, rattle=rat, tilt=wob(t, 1.3, 2 * lift * (1 - down)))
        steam(c, tip, 1, max(heat, .05), t, 290, top=860)
        # him, side-on, eyes closing, chest rising with the breath
        br = math.sin(math.pi * seg(t, tbr - .2, tbr + 1.3))
        p = pose(lean=lerp(16, 8, calm) - 5 * br, head=lerp(4, -10, calm) - 6 * br, arm=(20, 40), arm2=(10, 30), leg=(4, 3), leg2=(-6, 3))
        skin = mixc(HIM["skin"], "#e2483c", .5 * clamp(heat * 1.3))
        kw = dict(face=1, mood=lerp(-.5, .35, calm), eyes="closed" if t > tbr - .35 else "wide", wind=0, **{**HIM, "skin": skin})
        h = 1150
        j = person(c, 300, 2240, h, p, arms="none", **kw)
        cross_brow(c, j, p, 1, 1 - seg(t, theat, tbr + .3))
        puffs(c, j, 1 - seg(t, toff, theat + .5), t)
        if br > .05:                                        # the long breath out
            q = seg(t, tbr + .3, tbr + 1.6)
            mx, my = j["head"][0] + j["r"] * .9, j["head"][1] + j["r"] * .45
            for i in range(4):
                circle(c, mx + 40 + 120 * q + i * 26 * q, my + 20 * q - i * 8, 14 + 22 * q, (1, 1, 1, .35 * (1 - q) * seg(t, tbr + .2, tbr + .5)))
        arm_to(c, j, h, (hdl[0] - 6, hdl[1] + 4), mixc(HIM["coat"], "#ffffff", .05), skin)


def heart_half(cx, tipy, sc, side, n):
    """Half a heart from its bottom tip up to the top notch; side -1 left, 1 right."""
    out = []
    for i in range(n):
        th = math.pi * (1 - i / (n - 1))
        hx = 16 * math.sin(th) ** 3
        hy = 13 * math.cos(th) - 5 * math.cos(2 * th) - 2 * math.cos(3 * th) - math.cos(4 * th)
        out.append((cx + side * hx * sc, tipy - (hy + 17) * sc))
    return out


def kind(c, t, T):
    tk = T.at("kind")
    ts = T.at("something")
    sky(c, [(0, "#c3d8ab"), (.6, "#d4e2bd"), (1, "#e9d8bc")], tex=.1)
    glow(c, 860, 1000, 700, "#ffd9a8", .55)
    with layer(c):
        cam(c, 520, 1200, 1.08)
        box(c, 650, 910, 260, 320, "#f6e2c0", r=10)          # a window going gold
        glow(c, 780, 1070, 240, "#ffe2a8", .5)
        line(c, [(780, 910), (780, 1230)], 10, "#e9e0cc")
        line(c, [(650, 1070), (910, 1070)], 10, "#e9e0cc")
        box(c, 632, 896, 296, 20, "#e9e0cc", r=6)
        box(c, 632, 1222, 296, 24, "#e9e0cc", r=6)
        poly(c, [(-200, 1640), (1300, 1640), (1300, 2500), (-200, 2500)], "#a7765a", tex=.3)
        for i in range(7):
            line(c, [(-200 + i * 250, 1640), (-400 + i * 300, 2500)], 4, "#8a5e48")
        g = 1760
        chair(c, 270, g, 420, face=1, col="#7a5a4e")
        chair(c, 760, g, 420, face=-1, col="#7a5a4e")
        cat_t = seg(t, tk + .2, tk + 1.6)                   # the cat wanders in under the table
        cat(c, lerp(-140, 500, cat_t), g, 110, "#4a3c46", tail=wob(t, 1.8), face=1)
        # her: arms crossed, then open around the cup
        open_ = seg(t, tk - .15, tk + .6)
        hp = mixpose(pose(lean=-4, head=-2, arm=(36, 116), arm2=(42, 112), leg=(84, 82), leg2=(80, 76), seat=.175),
                     pose(lean=8, head=4, arm=(46, 46), arm2=(52, 42), leg=(84, 82), leg2=(80, 76), seat=.175), open_)
        hkw = dict(face=1, mood=lerp(-.2, 1, seg(t, tk + .3, tk + 1.1)), eyes="closed" if t > tk + .9 else "open", **HER)
        hj = joints(270, g, 620, hp, **hkw)
        top = 1505
        table(c, 515, g, 420, g - top, "#c08a62")
        # her cup: filled, nudged, then it glides over to her
        nudge = seg(t, tk - .5, tk - .1)
        glide = seg(t, tk - .1, tk + .7)
        cxA = lerp(lerp(482, 462, nudge), hj["hand"][0] + 16, glide)
        mug(c, cxA, top, 70, "#f4efe4", t, 0)
        put = seg(t, ts - .2, ts + .3)
        kx, ky = lerp(612, 628, put), lerp(top - 90, top, put)
        a_ = math.radians(lerp(-38, 0, put))
        tip = (kx - 103 * math.cos(a_) + 79 * math.sin(a_), ky - 103 * math.sin(a_) - 79 * math.cos(a_))
        # two steams, hers and the kettle's, meet in a heart
        heart = seg(t, tk + .7, tk + 1.7)
        fill = seg(t, 0, ts + .1)
        spx, spy = tip
        mx = (cxA + spx) / 2
        for i, (x0, y0, side) in enumerate(((cxA, top - 80, -1), (spx, spy - 10, 1))):
            n1, n2 = 4, 12
            tgt = [(x0, y0), (lerp(x0, mx, .6), lerp(y0, top - 70, .7)), (mx + side * 2, top - 80), (mx + side, top - 120)] + heart_half(mx, top - 150, 6.2, side, n2)
            free = [(x0 + wob(t + k * .2, 2.4, 3 * k, i), y0 - k * 26) for k in range(n1 + n2)]
            pts = [(lerp(f[0], q[0], heart), lerp(f[1], q[1], heart)) for f, q in zip(free, tgt)]
            a = .55 * ((.2 + .8 * fill) if i == 0 else put)
            if a > .01:
                line(c, pts, 11, (1, 1, 1, a))
        if heart > .9:
            glow(c, mx, top - 270, 170, "#ffe6d8", .45 * seg(t, tk + 1.5, tk + 2.2))
        person(c, 270, g, 620, hp, **hkw)
        # him: pours, sets the kettle down, nudges her cup over, then rests his hand
        pour = 1 - put
        reach = seg(t, ts + .3, tk - .5)
        p = pose(lean=lerp(0, 8, put) + 20 * nudge * (1 - glide), head=lerp(-4, 8, put), arm=(40, 40), arm2=(20, 40), leg=(84, 82), leg2=(80, 76), seat=.175)
        kw = dict(face=-1, mood=lerp(.2, .9, seg(t, tk, tk + .8)), eyes="down" if t < tk + .2 else "open", **HIM)
        j = person(c, 760, g, 690, p, arms="none", **kw)
        # the kettle, poured then set down
        put = seg(t, ts - .2, ts + .3)
        pour = 1 - put
        kx, ky = lerp(612, 628, put), lerp(top - 90, top, put)
        hdl, tip = kettle(c, kx, ky, 120, 0, t, d=-1, tilt=lerp(-38 + wob(t, .8, 2), 0, put))
        if pour > .05:
            sx, sy = tip
            line(c, [(sx, sy), (sx - 4, sy + 24), (cxA - 4, top - 58)], 9 * pour, (.78, .5, .3, .9))
        on_cup = (cxA + 38, top - 40)
        rest = (610, top - 10)
        a_ = math.radians(lerp(-38, 0, put))
        grip = (kx + 41 * math.cos(a_) + 72 * math.sin(a_), ky + 41 * math.sin(a_) - 72 * math.cos(a_))
        grip = (lerp(grip[0], hdl[0] + 2, put), lerp(grip[1], hdl[1] + 6, put))
        tg = (lerp(grip[0], on_cup[0], reach), lerp(grip[1], on_cup[1], reach))
        tg = (lerp(tg[0], rest[0], glide), lerp(tg[1], rest[1], glide))
        arm_to(c, j, 690, tg, mixc(HIM["coat"], "#ffffff", .05), HIM["skin"], bend=-1)


SHOTS = [Shot(boil, sents=(0,)), Shot(breathe, sents=(1,)), Shot(kind, sents=(2,))]
