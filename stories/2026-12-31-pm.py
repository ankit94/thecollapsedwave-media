"""You stare at their garden so long, you water it... Comparison is a hose pointed over the fence.
Shot 1: she leans on the fence, dreamy, watering the neighbour's lush garden; her own side is cracked ochre.
Shot 2: close on her side: the bee leaves her wilting flower for theirs; on "dry" the soil cracks, the last petal falls.
Shot 3: on "turn" she swings round, water lands on her soil, a rainbow forms, sunflowers shoot up,
and the neighbour comes to the fence to admire HER garden."""
from storykit import *
from story_reel import Shot

QUOTE = "You stare at their garden so long, you water it. Yours is going dry. Turn the hose around."
CREDITS = "J. Krishnamurti|Thich Nhat Hanh"
MOOD = "hopeful"
COVER = 1.2
HER = dict(coat="#2f5fb8", pants="#23407e", skin="#e8c39e", hair="#1d1a24", hairdo="bob", shoes="#7a3a2a")
HOSE = "#e0452f"
DRY, DRY2, CRACK = "#dcb46a", "#c99d55", "#9c733c"
LUSH, LUSH2 = "#5dbb5a", "#3f9a4a"


def qb(p0, p1, p2, s):
    return ((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s * s * p2[0],
            (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s * s * p2[1])


def spray(c, p0, p1, p2, t, a=1.0, n=34, splash=True):
    """A water arc from p0 over p1 to p2, with running droplets and a splash."""
    if a <= 0:
        return
    line(c, [qb(p0, p1, p2, i / 12) for i in range(13)], 11, (0.82, 0.93, 1, .45 * a))
    line(c, [qb(p0, p1, p2, i / 12) for i in range(13)], 4, (1, 1, 1, .6 * a))
    r = random.Random(3)
    for j in range(n):
        s = (t * 1.5 + j / n) % 1
        x, y = qb(p0, p1, p2, s)
        circle(c, x + r.uniform(-9, 9) * s, y + r.uniform(-7, 7) * s, r.uniform(3.5, 7), (0.9, 0.97, 1, .85 * a))
    if splash:
        for j in range(12):
            k = (t * 2.2 + j / 12) % 1
            ang = math.radians(200 + j * 12)
            circle(c, p2[0] + math.cos(ang) * 60 * k, p2[1] + math.sin(ang) * 40 * k - 30 * math.sin(math.pi * k), 5 * (1 - k) + 1,
                   (0.92, 0.98, 1, .8 * a * (1 - k)))


def wilted(c, x, y, h, col, droop=1.0, petals=6, face=1, stem="#8a8a3c"):
    """A flower hanging its head: droop 0 upright .. 1 hanging."""
    f = face
    top = (x + f * h * (.05 + .2 * droop), y - h * (1 - .22 * droop))
    line(c, [(x, y), (x + f * h * .02, y - h * .45), (x + f * h * .08 * droop, y - h * .8), top], h * .045, stem)
    oval(c, x - f * h * .09, y - h * .3, h * .12, h * .035, stem, rot=f * (30 + 40 * droop))
    ang = math.radians(90 * droop) * f
    hx, hy = top[0] + math.sin(ang) * h * .05, top[1] + h * .05 * droop
    for i in range(petals):
        a = lerp(TAU * i / petals, math.radians(25 + 130 * i / max(1, petals - 1)), droop)
        L = h * lerp(.11, .13, droop)
        oval(c, hx + math.cos(a) * L, hy + math.sin(a) * L, h * .085, h * .042, col, rot=math.degrees(a))
    circle(c, hx, hy, h * .065, mixc("#ffd77a", "#8a5a2a", droop * .6))


def sunflower(c, x, y, h, k, sway=0.0):
    if k <= 0:
        return
    tx, ty = x + sway * h * .08, y - h * k
    line(c, [(x, y), (x + sway * h * .03, y - h * k * .5), (tx, ty)], h * .04, "#4e8a3a")
    for s in (-1, 1):
        oval(c, x + s * h * .09 * k, y - h * k * (.42 if s < 0 else .58), h * .1 * k, h * .04 * k, "#4e8a3a", rot=s * -25)
    for i in range(14):
        a = TAU * i / 14
        oval(c, tx + math.cos(a) * h * .11 * k, ty + math.sin(a) * h * .11 * k, h * .07 * k, h * .028 * k, "#ffc93a", rot=math.degrees(a))
    circle(c, tx, ty, h * .075 * k, "#6b3f22", tex=.4)


def hat(c, j, h):
    hx, hy = j["head"]
    r = j["r"]
    oval(c, hx - 6, hy - r * .62, r * 1.75, r * .32, "#e9cf8a", tex=.2, rot=-6)
    blob(c, [(hx - r * .8, hy - r * .68), (hx - r * .6, hy - r * 1.35), (hx + r * .5, hy - r * 1.4), (hx + r * .75, hy - r * .75)], "#e9cf8a", tex=.2)
    line(c, [(hx - r * .8, hy - r * .78), (hx + r * .76, hy - r * .85)], r * .2, HOSE)


def fence(c, base, vp, hgt, n=14, col="#f6f1e6", ds=0.33):
    """A picket fence running from base toward the vanishing point vp; returns x(y) of its line."""
    pts = []
    for i in range(n - 1, -1, -1):
        d = 1 / (1 + ds * i)
        bx, by = vp[0] + (base[0] - vp[0]) * d, vp[1] + (base[1] - vp[1]) * d
        pts.append((bx, by, d))
    rail = lambda fr: [(bx, by - hgt * d * fr) for bx, by, d in pts]
    line(c, rail(.35), 12 * pts[-1][2] + 2, mixc(col, "#8a7a6a", .3), smooth=False)
    line(c, rail(.72), 12 * pts[-1][2] + 2, mixc(col, "#8a7a6a", .3), smooth=False)
    for bx, by, d in pts:
        w, hh = 46 * d, hgt * d
        poly(c, [(bx - w / 2, by + 4 * d), (bx + w / 2, by + 4 * d), (bx + w / 2, by - hh), (bx, by - hh - w * .6), (bx - w / 2, by - hh)],
             col, shade=(1, 0, .35))
        line(c, [(bx - w / 2, by), (bx - w / 2, by - hh)], 3 * d + 1, "#a89c8a", smooth=False)
    return lambda y: vp[0] + (base[0] - vp[0]) * (y - vp[1]) / (base[1] - vp[1])


def backdrop(c, t, split_x, lush_right=True, green=0.0):
    sky(c, [(0, "#86c3ea"), (.36, "#bfe0f0"), (.5, "#fbe9c6"), (1, "#fbe9c6")])
    glow(c, 860, 840, 520, "#fff4d0", .55)
    cloud(c, 260 + t * 9, 690, 95, "#ffffff", .75, 3)
    # far side: her faded hedge left, their bright trees right
    blob(c, [(-60, 1010), (-40, 930), (160, 900), (380, 925), (split_x(1000) + 10, 940), (split_x(1000) + 10, 1010)], mixc("#b9a77a", "#7fb46a", green), tex=.25)
    house(c, 150, 1000, 230, col=mixc("#d8c9a8", "#f1e5cc", green), roof="#9a7a62", lit=0)
    for i, x in enumerate((650, 780, 930, 1060)):
        tree(c, x, 1005, 230 - i % 2 * 40, "#4fae56", "#5a4030", sway=wob(t, 3.4, .25, i * .2), seed=x)


def ground(c, split_x, y_top=1000, green=0.0):
    poly(c, [(-60, y_top), (W + 60, y_top), (W + 60, H + 60), (-60, H + 60)], mixc(DRY, "#8a6a40", green * .4), tex=.3)
    poly(c, [(split_x(y_top), y_top), (W + 60, y_top), (W + 60, H + 60), (split_x(H + 60), H + 60)], LUSH, tex=.25, shade=(0, -1, .3))


def cracks(c, seed, x0, x1, y0, y1, n, grow=1.0, col=CRACK):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        s = (y - 1000) / 900 + .3
        pts = [(x, y)]
        for k in range(4):
            pts.append((pts[-1][0] + r.uniform(18, 46) * s * r.choice((-1, 1)), pts[-1][1] + r.uniform(-8, 14) * s))
        m = max(2, int(len(pts) * grow + .5))
        line(c, pts[:m], 4 * s, col, smooth=False)


def staring(c, t, T):
    z = 1 + .035 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, W / 2, H / 2 + 60, z)
        fx = lambda y: 560 + (y - 1000) / 950 * 80
        backdrop(c, t, fx)
        ground(c, fx)
        cracks(c, 11, 20, 480, 1120, 1850, 16)
        for i, (x, y) in enumerate(((90, 1240), (200, 1500), (60, 1700), (300, 1790))):
            s = (y - 1000) / 700
            for d in (-10, 0, 12):
                line(c, [(x + d * s, y), (x + d * 2 * s + 8, y - 44 * s)], 5 * s, "#b08a4a")
        wilted(c, 150, 1380, 240, "#c98a6a", 1.0, face=1)
        wilted(c, 330, 1300, 180, "#c9a06a", .9, face=-1)
        # their garden: big wet flowers, sparkles
        for i, (x, y, h) in enumerate(((760, 1390, 190), (930, 1250, 150), (690, 1210, 120), (880, 1560, 230), (1000, 1420, 170), (720, 1700, 260))):
            flower(c, x, y, h, ["#ff7fa8", "#ffd34e", "#ffffff", "#ff8a5c", "#c98af0", "#ff5d73"][i], sway=wob(t, 2.6, .4, i * .21), stem=LUSH2)
        for i in range(10):
            k = (t * .8 + i / 10) % 1
            x, y = 650 + (i * 97) % 380, 1150 + (i * 151) % 600
            glow(c, x, y, 26, "#ffffff", .6 * math.sin(math.pi * k))
        bt = t * 1.3
        bird(c, 900 + wob(bt, 3, 60), 1130 + wob(bt, 2.1, 40), 18, flap=t * 6, col="#fffbe8")   # a butterfly over their side
        fence(c, (640, 1950), (560, 1000), 380)
        # her: dreamy, hose over the fence
        x, gy, h = 450, 1560, 520
        p = pose(lean=10 + wob(t, 3.2, 2), head=-12 + wob(t, 2.6, 3), arm=(112, -20), arm2=(62, 40), leg=(6, 4), leg2=(-10, 6))
        line(c, [(-40, 1800), (120, 1760), (260, 1830), (380, 1700), (430, 1480)], 13, HOSE)
        j = person(c, x, gy, h, p, mood=.7, eyes="open", blink=1 if 2.0 < t % 3.1 < 2.15 else 0, wind=.2, **HER)
        hat(c, j, h)
        hx, hy = j["hand"]
        line(c, [(430, 1480), (hx - 40, hy + 60), (hx, hy)], 13, HOSE)
        box(c, hx - 4, hy - 14, 46, 22, "#3a3a48", r=6)
        w = .8 + .2 * seg(t, T.at("water") - .3, T.at("water") + .2)
        spray(c, (hx + 46, hy - 6), (hx + 170, hy - 170 * w), (hx + 240 + 60 * w, 1380), t, w)


def drying(c, t, T):
    td = T.at("dry")
    dr = seg(t, td - .2, td + .5)
    sky(c, [(0, "#8cc6ea"), (.3, "#c8e3ef"), (.45, "#fae6c0"), (1, "#f3d9a8")])
    # beyond the fence: their garden, sunny and wet
    for i, x in enumerate(range(-40, 1200, 150)):
        circle(c, x, 930 + (i % 2) * 30, 150, mixc(LUSH, LUSH2, i % 2), tex=.2)
    for i, x in enumerate(range(20, 1100, 120)):
        flower(c, x, 1010, 110 + (i * 37) % 60, ["#ff7fa8", "#ffd34e", "#ffffff", "#ff8a5c"][i % 4], sway=wob(t, 2.5, .4, i * .2), stem=LUSH2)
    for i in range(12):
        k = (t * .9 + i / 12) % 1
        glow(c, 60 + (i * 89) % 980, 860 + (i * 57) % 180, 30, "#ffffff", .7 * math.sin(math.pi * k))
    spray(c, (-60, 700), (380, 600), (820, 940), t, 1, 40, splash=False)
    # the fence, close and front-on
    for i in range(12):
        x = -30 + i * 100
        poly(c, [(x, 1290), (x + 64, 1290), (x + 64, 990), (x + 32, 955), (x, 990)], "#f6f1e6", shade=(1, 0, .3))
    for y in (1060, 1220):
        box(c, -40, y, W + 80, 18, "#d8cfc0")
    # her side: dry, close
    poly(c, [(-40, 1270), (W + 40, 1270), (W + 40, H + 40), (-40, H + 40)], mixc(DRY, "#cfa35a", dr), tex=.35)
    cracks(c, 4, 0, 1040, 1320, 1880, 14)
    # the crack that opens on "dry"
    crk = [(560, 1640), (640, 1660), (700, 1720), (820, 1730), (880, 1800), (1000, 1810), (1090, 1870)]
    m = int(2 + 5 * dr)
    if dr > 0:
        line(c, crk[:m], 10, "#7a5428", smooth=False)
        line(c, [(560, 1640), (470, 1700), (380, 1690), (300, 1760)][:int(1 + 3 * dr)], 8, "#7a5428", smooth=False)
    for x, y in ((120, 1420), (900, 1400), (980, 1560)):
        for d in (-14, 0, 16):
            line(c, [(x + d, y), (x + d * 2 + 10, y - 70)], 7, "#b08a4a")
    # her legs and the hose at the edge of frame
    line(c, [(-40, 1880), (120, 1760), (90, 1500), (-10, 1180), (-60, 1000)], 22, HOSE)
    # the wilting flower
    droop = lerp(.55, 1.0, seg(t, 0, td + .6))
    wilted(c, 600, 1660, 700, mixc("#ff9a78", "#b98a64", .3 + .5 * dr), droop, petals=6 if t < td else 5)
    # the last petal falls on "dry"
    q = clamp((t - td) / 1.3)
    if q > 0:
        px, py = 760 + 60 * math.sin(q * 6), 1120 + 520 * q
        oval(c, px, py, 46, 26, "#c79a7a", rot=40 + 200 * q)
    dust(c, 760, 1650, (t - td - 1.1) / .8, 120, "#e8c98a")
    # the bee leaves her flower for their side
    k = seg(t, .3, 1.8)
    bx, by = lerp(700, 980, k) + wob(t, .5, 10), lerp(1120, 780, k) - 120 * math.sin(math.pi * k)
    oval(c, bx, by, 32, 22, "#f2c230")
    line(c, [(bx - 9, by - 20), (bx - 9, by + 20)], 7, "#2a1f1a")
    line(c, [(bx + 11, by - 19), (bx + 11, by + 19)], 7, "#2a1f1a")
    oval(c, bx - 5, by - 30 - abs(wob(t, .08, 8)), 20, 12, (1, 1, 1, .75))


def turning(c, t, T):
    tt, ta = T.at("turn"), T.at("around")
    sw = seg(t, tt - .05, tt + .35)                 # 0 facing their side, 1 facing her own
    wet = seg(t, ta - .15, ta + 1.2)
    fx = lambda y: 760 + (y - 1000) / 950 * 140
    sky(c, [(0, "#7fc0ec"), (.36, "#c2e3f2"), (.5, mixc("#fbe9c6", "#fff1cf", wet)), (1, "#fbe9c6")])
    glow(c, 300, 880, 560, "#fff4d0", .3 + .4 * wet)
    cloud(c, 820 - t * 8, 700, 90, "#ffffff", .75, 7)
    blob(c, [(-60, 1010), (-40, 930), (200, 905), (450, 925), (fx(1000) + 10, 940), (fx(1000) + 10, 1010)], mixc("#b9a77a", "#86bd6a", wet), tex=.25)
    for i, x in enumerate((840, 980)):
        tree(c, x, 1005, 210, "#4fae56", "#5a4030", sway=wob(t, 3.4, .25, i * .3), seed=x)
    poly(c, [(-60, 1000), (W + 60, 1000), (W + 60, H + 60), (-60, H + 60)], DRY, tex=.3)
    # the watered patch spreads out from where the water lands
    lx, ly = 330, 1500
    if wet > 0:
        oval(c, lx, ly + 30, 620 * wet, 330 * wet, "#8a5a36", tex=.35)
        oval(c, lx, ly + 20, 540 * wet, 280 * wet, mixc("#8a5a36", "#6fb85a", seg(t, ta + .3, ta + 1.6)), tex=.3)
    cracks(c, 11, 20, 650, 1120, 1850, 16, 1 - wet)
    poly(c, [(fx(1000), 1000), (W + 60, 1000), (W + 60, H + 60), (fx(H + 60), H + 60)], LUSH, tex=.25)
    for i, (x, y, h) in enumerate(((940, 1300, 130), (1010, 1560, 170))):
        flower(c, x, y, h, ["#ff7fa8", "#ffd34e"][i], sway=wob(t, 2.6, .4, i * .21), stem=LUSH2)
    # her garden wakes: old flowers lift, new ones pop
    wilted(c, 150, 1380, 240, mixc("#c98a6a", "#ff6f61", wet), 1 - wet, face=1, stem=mixc("#8a8a3c", "#4e8a3a", wet))
    wilted(c, 470, 1330, 180, mixc("#c9a06a", "#ffffff", wet), .9 * (1 - wet), face=-1, stem=mixc("#8a8a3c", "#4e8a3a", wet))
    for i, (x, y, h, col) in enumerate(((240, 1560, 150, "#ff5d5d"), (90, 1690, 170, "#ffd34e"), (420, 1640, 140, "#c98af0"),
                                         (520, 1780, 190, "#ff8a5c"), (300, 1830, 200, "#ffffff"), (40, 1450, 120, "#ff7fa8"))):
        flower(c, x, y, h, col, k=pop(t, ta + .25 + i * .14, .6), sway=wob(t, 2.5, .4, i * .2), stem="#4e8a3a")
    sunflower(c, 180, 1470, 460, pop(t, ta + .5, .9), wob(t, 3, .3))
    sunflower(c, 380, 1420, 360, pop(t, ta + .75, .9), wob(t, 3, .3, .4))
    grass(c, lambda x: 1480 + (x % 97) * 3, 0, 620, int(30 * wet), 60 * wet + .1, "#5aa84a", t)
    # the neighbour comes to the fence to look at HER garden
    nk = seg(t, ta + .8, ta + 1.8)
    if nk > 0:
        nx = lerp(1250, 880, nk)
        npz = mixpose(walk(t * 1.2), pose(lean=14, head=-4, arm=(60, 60), arm2=(70, 56)), seg(t, ta + 1.5, ta + 1.9))
        person(c, nx, 1400, 360, npz, face=-1, coat="#e0a030", pants="#3a3350", skin="#8d5a3b", hair="#e4e0d8", hairdo="short",
               mood=1, eyes="wide", blink=1 if 2.4 < t - ta < 2.55 else 0)
    fence(c, (900, 1950), (760, 1000), 380)
    # her, with the hose
    x, gy, h = 640, 1590, 520
    f = 1 if sw < .5 else -1
    sq = abs(1 - 2 * sw)
    with layer(c):
        c.translate(x, 0)
        c.scale(max(.08, sq), 1)
        c.translate(-x, 0)
        p = pose(lean=lerp(10, 4, sw), head=lerp(-12, -6, sw), arm=(112, -20) if sw < .5 else (96, -30), arm2=(62, 40), leg=(6, 4), leg2=(-10, 6))
        j = person(c, x, gy, h, p, face=f, mood=lerp(.4, 1, wet), eyes="open" if wet < .5 else "closed", blink=1 if 1.0 < t < 1.12 else 0, wind=.2, **HER)
        hat(c, j, h) if f == 1 else None
        if f == -1:
            c.save()
            c.translate(j["head"][0], 0)
            c.scale(-1, 1)
            c.translate(-j["head"][0], 0)
            hat(c, j, h)
            c.restore()
    hx = x + (j["hand"][0] - x) * (sq if f == 1 else sq)
    hy = j["hand"][1]
    line(c, [(-40, 1840), (200, 1800), (420, 1870), (560, 1720), (600, 1500), (hx, hy)], 13, HOSE)
    box(c, hx - 22, hy - 12, 44, 22, "#3a3a48", r=6)
    if sw < .5:
        spray(c, (hx + 40, hy - 6), (hx + 150, hy - 160), (fx(1300) + 120, 1300), t, 1 - 2 * sw)
    else:
        a = seg(t, tt + .2, tt + .45)
        p2 = (lerp(hx - 60, lx, a), lerp(hy + 40, ly, a))
        spray(c, (hx - 40, hy - 6), ((hx + p2[0]) / 2, hy - 190), p2, t, a)
        rb = seg(t, ta + .1, ta + 1.0) * (.85 + .15 * wob(t, 1.7, 1))
        if rb > 0:                                     # a rainbow in the mist
            for i, col in enumerate(("#ff5a5a", "#ffa03a", "#ffe14a", "#5fd06a", "#4aa8ff", "#9a6aff")):
                c.save()
                c.new_sub_path()
                c.arc(340, 1450, 215 - i * 13, math.pi * 1.05, math.pi * 1.95)
                c.set_line_width(14)
                c.set_source_rgba(*rgba(col, .38 * rb))
                c.stroke()
                c.restore()
    # the bee comes back
    bk = seg(t, ta + 1.2, ta + 2.2)
    if bk > 0:
        bx, by = lerp(1000, 390, bk) + wob(t, .5, 8), lerp(900, 1050, bk) - 90 * math.sin(math.pi * bk)
        oval(c, bx, by, 18, 12, "#f2c230")
        line(c, [(bx - 5, by - 11), (bx - 5, by + 11)], 4, "#2a1f1a")
        oval(c, bx - 3, by - 16 - abs(wob(t, .08, 5)), 11, 7, (1, 1, 1, .7))


SHOTS = [Shot(staring, sents=(0,)), Shot(drying, sents=(1,)), Shot(turning, sents=(2,))]
