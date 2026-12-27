"""You keep trying on other people's shoes... Comparing yourself = literally wearing other people's shoes.
Shot 1: in a dim hallway full of strangers' shoes she wobbles in a giant brown shoe and a red stiletto,
her own orange sneakers ignored by the closed door. Shot 2: close, she tugs at a tiny pink shoe; on
"pinch" it squeezes. Shot 3: sun falls on her sneakers, they wiggle, she steps in, the door swings open
to a spring morning and she hops; flowers come up round her feet."""
from storykit import *
from story_reel import Shot

QUOTE = "You keep trying on other people’s shoes, hoping one fits. They pinch. Yours are waiting by the door."
CREDITS = "Carl Jung|Alan Watts"
MOOD = "playful"
COVER = 1.0
ORANGE, CREAM = "#f28a2e", "#f6ecd9"
HER = dict(coat="#2f6b4f", pants="#474f6e", skin="#f0c4a2", hair="#a8452a", hairdo="bob")
NONE = (0, 0, 0, 0)


def joints(*a, **k):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2, 2)
    return person(cairo.Context(s), *a, **k)


def ik(S, Hd, a, b, bend=1):
    dx, dy = Hd[0] - S[0], Hd[1] - S[1]
    d = min(math.hypot(dx, dy), a + b - 1)
    ang = math.atan2(dy, dx)
    cosA = clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1)
    e = ang + bend * math.acos(cosA)
    E = (S[0] + math.cos(e) * a, S[1] + math.sin(e) * a)
    return E, (S[0] + math.cos(ang) * d, S[1] + math.sin(ang) * d)


def arm_to(c, j, h, target, col, skin, bend=1, far=False):
    P, N = j["hip"], j["neck"]
    S = (lerp(P[0], N[0], .9), lerp(P[1], N[1], .9) + .012 * h)
    E, Hd = ik(S, target, .15 * h, .14 * h, bend)
    w = .062 * h
    col = mixc(col, "#1b1238", .3) if far else col
    line(c, [S, E, Hd], w, col, smooth=False)
    circle(c, Hd[0], Hd[1], w * .5, skin)


def shoe(c, x, y, L, kind="sneaker", col=ORANGE, face=1, rot=0.0, squeeze=0.0, a=1.0):
    """A shoe in profile standing on (x, y): heel at x - face*L/2, toe at x + face*L/2."""
    if a <= 0:
        return
    with layer(c, a if a < 1 else None):
        c.translate(x, y)
        c.rotate(math.radians(rot))
        c.scale(face * L, L * (1 - .14 * squeeze))
        dk = mixc(col, "#1b1238", .45)
        if kind == "sneaker":
            box(c, -.5, -.1, 1.0, .1, CREAM, r=.04)
            blob(c, [(-.47, -.09), (-.49, -.3), (-.3, -.42), (-.08, -.38), (.2, -.24), (.45, -.17), (.5, -.1)], col, k=.7)
            line(c, [(-.46, -.15), (-.1, -.2), (.3, -.13)], .035, CREAM)
            for i in range(3):
                line(c, [(-.12 + i * .12, -.36 + i * .04), (-.02 + i * .12, -.31 + i * .04)], .03, CREAM)
            box(c, -.5, -.42, .14, .05, dk, r=.02)
        elif kind == "oxford":
            box(c, -.5, -.07, 1.0, .07, "#2a1c1c", r=.03)
            blob(c, [(-.48, -.06), (-.5, -.22), (-.34, -.29), (.0, -.27), (.3, -.24), (.48, -.17), (.5, -.07)], col, k=.7)
            oval(c, .3, -.21, .1, .04, (1, 1, 1, .25), rot=-10)
            for i in range(3):
                line(c, [(-.1 + i * .07, -.29), (-.04 + i * .07, -.24)], .02, "#e9d9b5")
            line(c, [(-.48, -.12), (.46, -.1)], .015, dk)
        elif kind == "heel":
            blob(c, [(-.42, -.5), (-.2, -.42), (.15, -.18), (.5, -.03), (.5, 0), (.1, -.04), (-.3, -.3), (-.46, -.38)], col, k=.5)
            line(c, [(-.38, -.38), (-.4, 0)], .05, dk, smooth=False)
            oval(c, .2, -.12, .1, .03, (1, 1, 1, .35), rot=25)
        elif kind == "pump":
            blob(c, [(-.46, -.34), (-.2, -.2), (.2, -.14), (.52, -.03), (.52, 0), (-.1, -.02), (-.46, -.08)], col, k=.6)
            line(c, [(-.42, -.08), (-.44, 0)], .06, dk, smooth=False)
            circle(c, .05, -.15, .05, mixc(col, "#ffffff", .5))
        elif kind == "boot":
            box(c, -.5, -.08, 1.0, .08, "#2a1c1c", r=.03)
            blob(c, [(-.47, -.07), (-.46, -.95), (-.12, -.97), (-.1, -.38), (.2, -.28), (.47, -.18), (.5, -.08)], col, k=.5)
            line(c, [(-.46, -.85), (-.1, -.86)], .04, dk)
        elif kind == "slipper":
            blob(c, [(-.5, -.04), (-.45, -.22), (-.1, -.28), (.3, -.3), (.5, -.15), (.5, -.03)], col, k=.9)
            for i in range(6):
                circle(c, -.3 + i * .14, -.26 + .06 * math.sin(i * 2), .07, mixc(col, "#ffffff", .3))
        elif kind == "flipflop":
            box(c, -.5, -.06, 1.0, .06, col, r=.03)
            line(c, [(-.05, -.06), (.15, -.2), (.3, -.06)], .03, dk)


def front_sneaker(c, x, y, s, col=ORANGE):
    blob(c, [(x - s, y - s * .2), (x - s * .8, y - s * .85), (x, y - s * 1.0), (x + s * .8, y - s * .85), (x + s, y - s * .2)], col, k=.8)
    box(c, x - s * 1.05, y - s * .32, s * 2.1, s * .34, CREAM, r=s * .14)
    line(c, [(x - s * .3, y - s * .75), (x + s * .3, y - s * .75)], s * .1, CREAM)


def hall(c, t, warm=0.0, open_k=0.0):
    """The same hallway: cool and closed (warm 0) to sunny with the front door open (1)."""
    wt, wb = mixc("#9188ad", "#cdb9d3", warm), mixc("#a297b8", "#e8d2cb", warm)
    sky(c, [(0, wt), (.7, wb), (1, wb)])
    box(c, -40, 1180, W + 80, 310, mixc("#776d92", "#bba4c0", warm), tex=.15)
    line(c, [(-40, 1180), (W + 40, 1180)], 14, mixc("#5f5579", "#9d84a6", warm))
    for x in range(30, W, 120):
        box(c, x, 1215, 84, 230, (1, 1, 1, .05 + .03 * warm), r=6)
    floor = mixc("#4f4058", "#8d6b63", warm)
    poly(c, [(-40, 1480), (W + 40, 1480), (W + 40, H + 40), (-40, H + 40)], floor, tex=.25)
    for i, y in enumerate((1530, 1600, 1690, 1800)):
        line(c, [(-40, y), (W + 40, y)], 3, mixc(floor, "#1b1238", .25))
    # door
    box(c, 628, 700, 324, 790, mixc("#4a3e5e", "#7a5a6a", warm), r=8)
    ox0, ox1, oy0, oy1 = 650, 930, 720, 1480
    if open_k > 0:
        with layer(c):
            c.rectangle(ox0, oy0, ox1 - ox0, oy1 - oy0)
            c.clip()
            g = cairo.LinearGradient(0, oy0, 0, oy1)
            for p, col in ((0, "#9fd6e6"), (.55, "#fff1cf"), (1, "#fff1cf")):
                g.add_color_stop_rgba(p, *rgba(col))
            c.set_source(g)
            c.paint()
            glow(c, 860, 900, 300, "#fff6d8", .9)
            f = hill(c, 1250, 18, 4, "#7cc46a", x0=600, x1=1000, tex=.15)
            hill(c, 1330, 10, 7, "#4f9e57", x0=600, x1=1000, tex=.15)
            blob(c, [(700, 1490), (760, 1330), (800, 1300), (830, 1330), (880, 1490)], "#e9d3a6")
            for i in range(9):
                flower(c, 668 + i * 32, 1320 + (i * 37) % 120, 40, ["#ff8fa3", "#fff1a8", "#ffffff"][i % 3],
                       k=pop(t, 0, .4) if True else 1, sway=wob(t, 2.2, .4, i * .2), stem="#3f8a4a")
    w = 280 * (1 - .84 * open_k)
    sk = 46 * open_k
    panel = mixc(mixc("#d9cdb6", "#f3e6cc", warm), "#9c8a7a", .5 * open_k)
    poly(c, [(ox0, oy0), (ox0 + w, oy0 - sk), (ox0 + w, oy1 + sk), (ox0, oy1)], panel, tex=.12)
    if open_k < .6:
        a = 1 - open_k / .6
        with layer(c, a):
            kx = ox0 + w * .5
            box(c, ox0 + w * .3, 780, w * .4, 150, mixc("#4a4060", "#ffe6a8", .55 + .45 * warm), r=w * .2)
            glow(c, kx, 855, 130, "#ffd98a", .35 + .4 * warm)
            for yy in (980, 1180):
                box(c, ox0 + w * .14, yy, w * .72, 150, (0, 0, 0, .06), r=6)
            circle(c, ox0 + w * .86, 1110, 13, "#c89a4a")
    if open_k < .05:
        line(c, [(ox0 + 6, 1478), (ox1 - 6, 1478)], 5, mixc("#ffd98a", "#fff4d0", warm))
        glow(c, 790, 1482, 220, "#ffd38a", .4 + .4 * warm)
    oval(c, 790, 1512, 150, 26, mixc("#3a4e46", "#5e8a6c", warm), tex=.3)
    if open_k > 0:
        with layer(c, open_k):
            g = cairo.LinearGradient(0, 1480, 0, H)
            g.add_color_stop_rgba(0, 1, .95, .78, .55)
            g.add_color_stop_rgba(1, 1, .95, .78, 0)
            c.save()
            c.set_operator(cairo.OPERATOR_SCREEN)
            c.move_to(ox0, 1480)
            c.line_to(ox1, 1480)
            c.line_to(1080, H)
            c.line_to(420, H)
            c.close_path()
            c.set_source(g)
            c.fill()
            c.restore()


def rack(c, t, fall=0.0):
    col = "#5a4250"
    for x in (40, 300):
        line(c, [(x, 1150), (x, 1490)], 14, col)
    for y in (1160, 1320, 1480):
        line(c, [(30, y), (310, y)], 12, col)
    shoe(c, 110, 1154, 120, "boot", "#7a5236", 1)
    shoe(c, 230, 1154, 110, "heel", "#3c63b8", -1)
    shoe(c, 100, 1314, 110, "sneaker", "#cfd6e6", 1)
    shoe(c, 225, 1314, 110, "slipper", "#f2a6c0", -1)
    k = seg(t, fall, fall + .45) ** 2 if fall else 0
    shoe(c, lerp(240, 330, k), lerp(1154, 1640, k), 110, "oxford", "#2c2a3a", 1, rot=lerp(0, 160, k))


def pile(c):
    shoe(c, 150, 1620, 130, "boot", "#4b6a8a", -1, rot=-80)
    shoe(c, 260, 1700, 120, "flipflop", "#3fb0a8", 1, rot=12)
    shoe(c, 90, 1760, 130, "heel", "#d4b24a", 1, rot=-20)
    shoe(c, 300, 1810, 120, "slipper", "#c9b6e8", -1, rot=6)
    shoe(c, 640, 1760, 130, "sneaker", "#8a8fa0", -1, rot=170)
    shoe(c, 600, 1600, 110, "pump", "#ff9ab0", 1, rot=-30)


def own_pair(c, x, y, t, glow_k=0.0, hop=0.0, a=1.0):
    if glow_k > 0:
        glow(c, x, y - 30, 200, "#ffe2a0", .6 * glow_k)
    for i, dx in enumerate((-48, 40)):
        jump = hop * max(0, math.sin(TAU * (t * 2.2 + i * .5))) * 34
        shoe(c, x + dx, y + i * 10 - jump, 118, "sneaker", ORANGE, 1, rot=-6 * hop * math.sin(TAU * (t * 2.2 + i * .5)), a=a)


def wobbling(c, t, T):
    tf = T.at("fits")
    tip = 1 + 1.4 * seg(t, tf - .2, tf + .3) * (1 - seg(t, tf + .8, tf + 1.6))
    lean = wob(t, 1.25, 7 * tip)
    gx, gy, h = 470, 1580, 760
    with layer(c):
        z = 1.1 + .03 * seg(t, 0, T.dur)
        cam(c, 520, 930 + 20 * z, z)
        hall(c, t, 0.0, 0.0)
        own_pair(c, 790, 1520, t)
        rack(c, t, tf)
        with layer(c):
            c.translate(gx, gy)
            c.rotate(math.radians(lean * .6))
            c.translate(-gx, -gy)
            p = pose(lean=lean, head=-6 - lean * .5, arm=(98 + wob(t, .9, 18), -20), arm2=(-96 + wob(t, .9, 18, .5), 22),
                     leg=(20, 4), leg2=(-18, 6))
            j = person(c, gx, gy, h, p, face=-1, mood=-.6, eyes="wide", blink=1 if 2.1 < t % 3.3 < 2.25 else 0,
                       shoes=NONE, **HER)
            fn, fa = j["foot"], j["foot2"]
            shoe(c, fa[0] + 10, gy + 4, 270, "oxford", "#8a5232", -1)
            shoe(c, fn[0] - 30, gy - 2, 170, "heel", "#d8343c", -1)
        pile(c)


def pinch(c, t, T):
    tp = T.at("pinch")
    sq = pop(t, tp - .05, .25) * (1 - seg(t, tp + .45, tp + .9)) + .2 * (1 + wob(t, .45, 1))
    sky(c, [(0, "#9188ad"), (.55, "#a297b8"), (1, "#a297b8")])
    box(c, -40, 1060, W + 80, 300, "#776d92", tex=.15)
    line(c, [(-40, 1060), (W + 40, 1060)], 18, "#5f5579")
    poly(c, [(-40, 1360), (W + 40, 1360), (W + 40, H + 40), (-40, H + 40)], "#4f4058", tex=.25)
    for y in (1460, 1600, 1790):
        line(c, [(-40, y), (W + 40, y)], 3, "#3e3248")
    shoe(c, 140, 1420, 200, "oxford", "#8a5232", -1, rot=8)
    shoe(c, 90, 1820, 170, "heel", "#d8343c", 1, rot=-60)
    h, x, g = 1350, 250, 1660
    tug = 12 * math.sin(TAU * t * 1.8)
    p = pose(lean=38 + tug * .2, head=16, arm=(60, 40), arm2=(60, 40), leg=(125, 95), leg2=(96, 12))
    j = joints(x, g, h, p, face=1, **HER)
    fo = j["foot"]
    sx, sy = fo[0] + 34, g - 6
    arm_to(c, j, h, (sx + 70, sy - 70 - sq * 14), HER["coat"], HER["skin"], bend=-1, far=True)
    person(c, x, g, h, p, face=1, mood=-1, eyes="closed", arms="none", shoes=NONE, **HER)
    oval(c, sx - 128, sy - 78, 40, 34, HER["skin"])               # heel squeezed out the back
    shoe(c, sx, sy, 290, "pump", "#ff8fb0", 1, squeeze=sq)
    arm_to(c, j, h, (sx - 110 + tug, sy - 82), HER["coat"], HER["skin"], bend=-1)
    k = pop(t, tp - .05, .25) * (1 - seg(t, tp + .5, tp + .9))
    if k > 0:
        for i, a in enumerate((-110, -65, -20)):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            ox, oy = sx + 70, sy - 20
            line(c, [(ox + ca * 60, oy + sa * 60), (ox + ca * (60 + 90 * k), oy + sa * (60 + 90 * k))], 14, "#e2364a")
    hd = j["head"]
    q = (t * 1.2) % 1
    circle(c, hd[0] - 90 - 30 * q, hd[1] - 150 + 110 * q * q, 15 * (1 - .4 * q), (1, 1, 1, .8 * (1 - q)))


def own_shoes(c, t, T):
    ty, tw, td = T.at("yours"), T.at("waiting"), T.at("door")
    arrive = td - .2
    sun = seg(t, ty - .1, ty + .3)
    opn = seg(t, td + .05, td + .6)
    hall(c, t - td - .3, .25 + .75 * max(sun * .4, opn), opn)
    rack(c, 0)
    pile(c)
    walk_k = seg(t, ty + .35, arrive)
    x = lerp(470, 790, walk_k)
    gy = lerp(1580, 1528, walk_k)
    on = seg(t, arrive - .05, arrive + .2)
    hop_t = td + .55
    hk = clamp((t - hop_t) / .55)
    lift = 90 * math.sin(math.pi * hk) if 0 < hk < 1 else 0
    front = hk >= .5
    wiggle = seg(t, tw - .2, tw) * (1 - on)
    if on < 1:
        own_pair(c, 790, 1528, t, sun, wiggle, a=1 - on)
    walking = 0 < walk_k < 1
    if front:
        p = POSES["cheer"] if hk < 1 else mixpose(POSES["cheer"], pose(arm=(150, 10), arm2=(-150, -10)), .5 + .5 * wob(t, 1.6))
        j = person(c, x, gy - lift, 700, p, face=1, view="front", mood=1, eyes="open", shoes=NONE, **HER)
        for fx in (j["foot"], j["foot2"]):
            front_sneaker(c, fx[0], gy - lift + 10, 44)
    else:
        if walking:
            p = walk(t * 1.6)
        elif t < ty:
            p = pose(lean=4, head=6, arm=(30, 40), arm2=(-6, 8))
        else:
            p = pose(lean=-2, head=-4, arm=(20, 30), arm2=(-10, 8))
        if 0 < hk < .5:
            p = mixpose(p, POSES["cheer"], hk * 2)
        mood = lerp(-.4, 1, seg(t, ty, ty + .5))
        j = person(c, x, gy - lift, 700, p, face=1, mood=mood, eyes="wide" if ty < t < tw else "open",
                   shoes=NONE if on > 0 else HER["skin"], **HER)
        if t < ty + .1:                                          # the pink shoe, dropped on "Yours"
            hd = j["hand"]
            shoe(c, hd[0] + 10, hd[1] + 60, 120, "pump", "#ff8fb0", 1, rot=-70)
        else:
            k = seg(t, ty + .1, ty + .45)
            shoe(c, lerp(x + 30, 560, k), lerp(gy - 260, 1660, k ** 2), 120, "pump", "#ff8fb0", 1, rot=lerp(-70, -30, k))
        if on > 0:
            for fx, dy in ((j["foot2"], 0), (j["foot"], 4)):
                shoe(c, fx[0] + 20, gy - lift + 8 + dy, 112, "sneaker", ORANGE, 1, a=on)
    if hk > .9:                                                  # spring follows her in
        for i in range(10):
            fx = 520 + i * 58
            flower(c, fx, 1560 + (i * 37) % 110, 70, ["#ff8fa3", "#fff1a8", "#ffffff", ORANGE][i % 4],
                   k=pop(t, hop_t + .55 + i * .08, .45), sway=wob(t, 2.4, .4, i * .2), stem="#3f8a4a")
        bk = seg(t, hop_t + .6, hop_t + 1.6)
        bird(c, lerp(1000, 640, bk), lerp(900, 760, bk) - 60 * math.sin(math.pi * bk), 22, flap=t * 4, col="#3a3a5a")


SHOTS = [Shot(wobbling, sents=(0,), text="top"), Shot(pinch, sents=(1,), text="top"), Shot(own_shoes, sents=(2,), text="top")]
