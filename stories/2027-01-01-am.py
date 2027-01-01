"""You still squeeze into a chair you outgrew... The old life is a tiny kids' schoolhouse. Shot 1: a grown
woman folded onto a lemon kindergarten chair, knees over the desk, head bent under the ceiling.
Shot 2: close; she looks up, grips the desk and on "up" rises; the chair tips, her head bulges the ceiling.
Shot 3: wide; the roof flies off, she stands taller than the house, the sun comes up and birds land
on her raised hands. The payoff is the open sky the little room was hiding."""
from storykit import *
from story_reel import Shot

QUOTE = "You still squeeze into a chair you outgrew. Stand up. Look how tall you’ve become."
CREDITS = "Joe Dispenza|Carl Jung"
MOOD = "bold"
COVER = 0.9

HER = dict(coat="#a98bd1", pants="#2b3358", skin="#a8714f", hair="#1f1622", hairdo="long", shoes="#3a2630")
PINK, GREEN, LEMON, CREAMW = "#e8a9a3", "#24553f", "#f2cf45", "#efe0c8"
GROUND, L, R, HX, HH = 1560, 150, 940, 470, 680
SQUEEZE = pose(lean=34, head=34, arm=(56, 14), arm2=(48, 20), leg=(122, 118), leg2=(116, 112), seat=0.02)
STAND = pose(lean=0, head=-6, arm=(6, 10), arm2=(-6, 10), leg=(3, 3), leg2=(-4, 3))
STRETCH = pose(lean=-6, head=-22, arm=(162, 8), arm2=(-158, -8), leg=(6, 4), leg2=(-8, 4))


def joints(p, h=HH):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, 10, 10)
    return person(cairo.Context(s), HX, GROUND, h, p, **HER)


J0 = joints(SQUEEZE)
CY = int(J0["head"][1] - J0["r"] - 12)
PITCH = 175
DX0, DX1, DTOP = int(J0["knee"][0]) + 90, int(J0["knee"][0]) + 270, int(J0["hand"][1]) + 10


def rise_pose(k):
    return mixpose(SQUEEZE, STAND, k)


def skyline(c, t, dawn):
    """Full-frame sky: pre-dawn lavender to a warm sunrise."""
    sky(c, [(0, mixc("#262b56", "#223d74", dawn)), (.3, mixc("#3c4275", "#3d5c98", dawn)),
            (.62, mixc("#8d86b0", "#f0a985", dawn)), (.8, mixc("#c3a2bd", "#ffd19a", dawn)), (1, mixc("#c3a2bd", "#ffe2b0", dawn))])


def outside(c, t, dawn):
    """Sun and hills behind the schoolhouse (world coordinates)."""
    if dawn > 0:
        sy = lerp(1560, 1330, dawn)
        glow(c, 1170, sy, 620, "#ffd9a0", .8 * dawn)
        circle(c, 1170, sy, 90, mixc("#ffb27a", "#fff3d6", dawn))
    hill(c, 1390, 46, 5, mixc("#6f6a9a", "#c98f9c", dawn), tex=.2)
    hill(c, 1470, 34, 11, mixc("#545785", "#9a7aa0", dawn), tex=.25)
    f = hill(c, GROUND + 34, 8, 17, mixc("#3c5a55", "#5f9a6e", dawn), tex=.3)
    for i in range(10):
        x = -400 + i * 230
        if L - 80 < x < R + 80:
            continue
        line(c, [(x, f(x) + 4), (x + 6 + wob(t, 2.3, 5, i * .3), f(x) - 30)], 7, mixc("#2f4a46", "#4c8a5e", dawn))
    return f


def room(c, t, dawn):
    """Back wall, chalkboard, window with a goldfish, bunting, floor and side walls."""
    box(c, L, CY, R - L, GROUND - CY, mixc(PINK, "#c9878f", .25 * (1 - dawn)), tex=.22)
    box(c, L, GROUND - 120, R - L, 120, mixc("#d98f8e", "#b8727e", .3 * (1 - dawn)), tex=.25)
    line(c, [(L, GROUND - 120), (R, GROUND - 120)], 8, "#c07a80", smooth=False)
    # chalkboard with a kid's doodle
    box(c, 190, CY + 70, 220, 150, "#8a5a44", r=6)
    box(c, 200, CY + 80, 200, 130, GREEN, r=4, tex=.2)
    chalk = (1, 1, 1, .75)
    c.save()
    c.arc(250, CY + 125, 22, 0, TAU)
    c.set_source_rgba(*chalk)
    c.set_line_width(4)
    c.stroke()
    c.restore()
    for a in range(0, 360, 45):
        q = math.radians(a)
        line(c, [(250 + 30 * math.cos(q), CY + 125 + 30 * math.sin(q)), (250 + 40 * math.cos(q), CY + 125 + 40 * math.sin(q))], 4, chalk)
    poly(c, [(310, CY + 190), (310, CY + 150), (340, CY + 125), (370, CY + 150), (370, CY + 190)], (1, 1, 1, .0))
    line(c, [(310, CY + 190), (310, CY + 150), (340, CY + 125), (370, CY + 150), (370, CY + 190), (310, CY + 190)], 4, chalk, smooth=False)
    # window onto the dawn
    box(c, 760, CY + 56, 150, 130, "#7a4a4e", r=6)
    box(c, 770, CY + 66, 130, 110, mixc("#8d86b0", "#ffd9a8", dawn), r=3)
    line(c, [(835, CY + 66), (835, CY + 176)], 6, "#7a4a4e", smooth=False)
    box(c, 750, CY + 184, 170, 14, "#7a4a4e", r=4)
    bx, by = 865, CY + 150                              # goldfish bowl on the sill
    circle(c, bx, by, 32, (.78, .9, 1, .55))
    fx = bx + 14 * math.sin(t * 1.6)
    oval(c, fx, by + 4, 11, 7, "#f08a3c")
    poly(c, [(fx - 10 * math.cos(t * 1.6), by + 4), (fx - 20 * math.cos(t * 1.6), by - 4), (fx - 20 * math.cos(t * 1.6), by + 12)], "#f08a3c")
    # bunting
    pts = [(L + 20 + i * (R - L - 40) / 9, CY + 26 + 22 * math.sin(math.pi * i / 9)) for i in range(10)]
    line(c, pts, 3, "#7a4a4e")
    for i, (x, y) in enumerate(pts[:-1]):
        nx = pts[i + 1][0]
        sw = wob(t, 2.2, 3, i * .4)
        poly(c, [(x + 8, y), (nx - 8, y + 2), ((x + nx) / 2 + sw, y + 44)], [LEMON, "#8fd1b5", "#a98bd1", "#f58f7c"][i % 4])
    # floor, side walls and foundation
    box(c, L - 30, GROUND, R - L + 60, 26, "#b9805a", tex=.3)
    for x in range(L, R, 70):
        line(c, [(x, GROUND + 2), (x, GROUND + 24)], 3, "#8d5d44", smooth=False)
    box(c, L - 40, GROUND + 26, R - L + 80, 40, "#8a7a8a", tex=.35)


def walls(c, dawn):
    wall = mixc(CREAMW, "#b9a9b8", .35 * (1 - dawn))
    box(c, L - 30, CY - 10, 30, GROUND - CY + 26, wall, tex=.3, shade=(1, 0, .4))
    box(c, R, CY - 10, 30, GROUND - CY + 26, wall, tex=.3, shade=(-1, 0, .4))


def lid(c, t, bump=0.0, bx=600, fly=0.0):
    """Ceiling beam and green roof. bump pushes the beam up at bx; fly sends the roof halves away."""
    rc = "#2a5e46"
    if fly <= 0:
        poly(c, [(L - 70, CY - 8), (545, CY - PITCH), (R + 70, CY - 8)], rc, tex=.2, shade=(1, 1, .35))
        line(c, [(L - 80, CY - 6), (545, CY - PITCH - 6), (R + 80, CY - 6)], 16, "#1c4433", smooth=False)
        pts = [(x, CY - bump * math.exp(-((x - bx) / 120) ** 2)) for x in range(L - 30, R + 31, 20)]
        line(c, pts, 22, "#d8c7b2")
        if bump > 8:                                   # cracks spread out from the bulge
            k = clamp(bump / 60)
            for a in (-150, -120, -60, -30, -95):
                q = math.radians(a)
                line(c, [(bx, CY - bump), (bx + 60 * k * math.cos(q) + 10, CY - bump + 40 * k * math.sin(q)),
                         (bx + 120 * k * math.cos(q), CY - bump + 90 * k * math.sin(q))], 4, "#10261c")
    else:
        e = fly ** 1.3
        if e < 1:
            for s in (-1, 1):                           # the two halves spin away
                with layer(c, 1 - seg(e, .6, 1)):
                    c.translate(545 + s * 1300 * e, CY - 8 - 700 * e + 300 * e * e)
                    c.rotate(math.radians(s * 80 * e))
                    poly(c, [(0, -PITCH + 8), (s * (395 + 70), 0), (0, 0)], rc, tex=.2, shade=(1, 1, .35))
                    line(c, [(0, -PITCH + 2), (s * (395 + 80), 2)], 16, "#1c4433", smooth=False)
            r = random.Random(9)
            for i in range(12):                         # tiles and plaster scatter, then are gone
                a = r.uniform(-2.9, -0.25)
                d = 1000 * e * r.uniform(.5, 1.2)
                x, y = 545 + math.cos(a) * d + r.uniform(-80, 80), CY - 60 + math.sin(a) * d + 500 * e * e
                box(c, x, y, 26, 14, (*rgba(["#2a5e46", "#d8c7b2"][i % 2])[:3], 1 - e), r=3)
        for s in (-1, 1):                               # broken beam stubs bent upward
            x0 = L - 30 if s < 0 else R + 30
            ang = math.radians(-18 * clamp(fly * 3))
            ln = 190
            line(c, [(x0, CY), (x0 - s * ln * math.cos(ang), CY + ln * math.sin(ang))], 22, "#d8c7b2", smooth=False)


def tiny_chair(c, hip, tip=0.0):
    """Lemon kindergarten chair under her hip; tip rotates it back onto the floor."""
    x, seat = J0["hip"][0] - 5, J0["hip"][1] + 8
    with layer(c):
        c.translate(x - 70, GROUND)
        c.rotate(math.radians(-82 * tip))
        c.translate(-(x - 70), -GROUND)
        for dx in (-60, 52):
            line(c, [(x + dx, seat), (x + dx * 1.08, GROUND)], 10, mixc(LEMON, "#6a4a20", .35), smooth=False)
        line(c, [(x - 60, seat), (x - 72, seat - 110)], 11, LEMON, smooth=False)
        box(c, x - 92, seat - 118, 42, 50, LEMON, r=10, tex=.2)
        box(c, x - 74, seat - 10, 140, 16, LEMON, r=6, tex=.2)


def tiny_desk(c, t):
    top = DTOP
    for dx in (DX0 + 16, DX1 - 16):
        line(c, [(dx, top), (dx, GROUND)], 10, "#8d5d44", smooth=False)
    box(c, DX0, top - 4, DX1 - DX0, 18, "#c98a5a", r=5, tex=.25)
    box(c, DX0 + 40, top - 10, 70, 8, "#fff6e8", r=2)             # open notebook
    for i, col in enumerate(("#e2574c", "#4f86c6", "#5fa67f")):  # crayons
        box(c, DX1 - 40 + i * 9, top - 20, 6, 18, col, r=2)


def her(c, t, p, mood, eyes="open", blink=0.0, wind=0.0, h=HH):
    return person(c, HX, GROUND, h, p, face=1, mood=mood, eyes=eyes, blink=blink, wind=wind, **HER)


# ---------- shots ----------
def squeeze(c, t, T):
    skyline(c, t, 0)
    z = 1.2 + .06 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 548, CY + 95 - 20 * seg(t, 0, T.dur), z)
        outside(c, t, 0)
        room(c, t, 0)
        tiny_desk(c, t)
        p = dict(SQUEEZE)
        p["lean"] = 34 + wob(t, 2.6, 2)
        p["arm"] = (56 + wob(t, .45, 5), 14 + wob(t, .3, 7, .2))   # scribbling with a stubby pencil
        shift = seg(t, 1.3, 1.6) - seg(t, 1.6, 1.9)
        p["leg"] = (122 + 5 * shift, 118)
        tiny_chair(c, (HX, 0))
        j = her(c, t, p, -.7, "down", blink=1 if 2.2 < t < 2.35 else 0)
        hx, hy = j["hand"]
        line(c, [(hx - 4, hy - 20), (hx + 14, hy + 16)], 7, "#f2a23c")
        walls(c, 0)
        lid(c, t)


def stand_up(c, t, T):
    tu = T.at("up")
    k = .42 * seg(t, tu - .15, tu + .8)
    skyline(c, t, 0)
    z = 1.85
    with layer(c):
        cam(c, 600, CY + 170 - 30 * k, z)
        outside(c, t, 0)
        room(c, t, 0)
        tiny_desk(c, t)
        tiny_chair(c, (HX, 0), tip=seg(t, tu, tu + .45))
        p = rise_pose(k)
        look = seg(t, 0, .35)
        p["head"] = lerp(34, -14, look) + 8 * k
        j = her(c, t, p, lerp(-.5, .35, look), "wide" if t < tu else "open", blink=1 if .9 < t - tu < 1.05 else 0)
        top = j["head"][1] - j["r"]
        bump = max(0, CY - 11 - top)
        walls(c, 0)
        lid(c, t, bump, j["head"][0])
        if bump > 4:
            for s in (-1, 1):                           # plaster puffs either side of the bulge
                dust(c, j["head"][0] + s * 150, CY - 4, (t - tu - .2) / 1.2, 90, "#f3e6d6")
            r = random.Random(3)
            for i in range(10):                         # plaster falls
                q = (t - tu - .2 - i * .06) / .9
                if 0 < q < 1:
                    circle(c, j["head"][0] + r.choice((-1, 1)) * r.uniform(110, 200), CY + 10 + 420 * q * q, 4, (.95, .9, .84, 1 - q))


def tall(c, t, T):
    tt = T.at("tall")
    dawn = seg(t, .15, 2.2)
    skyline(c, t, dawn)
    zk = seg(t, 0, T.dur * .85)
    with layer(c):
        cam(c, 545, lerp(CY - 40, 790, zk), lerp(.95, .6, zk))
        outside(c, t, dawn)
        room(c, t, dawn)
        tiny_desk(c, t)
        tiny_chair(c, (HX, 0), tip=1)
        k = lerp(.42, 1, seg(t, 0, .9))
        grow = lerp(HH, 1040, seg(t, .3, 1.9))
        p = rise_pose(k)
        s = seg(t, tt - .3, tt + .6)
        p = mixpose(p, STRETCH, s)
        if s > .9:
            p["arm"] = (162 + wob(t, 2.2, 3), 8)
            p["arm2"] = (-158 + wob(t, 2.2, 3, .5), -8)
        glow(c, HX + 60, GROUND - grow * .6, grow * .8, "#ffcf8a", .4 * dawn)
        j = her(c, t, p, lerp(.2, 1, seg(t, .4, tt)), "closed" if tt - .2 < t < tt + .9 else "open",
                blink=1 if 1.0 < t < 1.12 else 0, wind=.3 + .15 * dawn + .08 * wob(t, 2), h=grow)
        walls(c, dawn)
        lid(c, t, fly=seg(t, 0, 1.1))
        r = random.Random(5)
        for i in range(2):                             # two birds come to her hands
            b = seg(t, tt + .2 + i * .3, tt + 1.5 + i * .3)
            tx, ty = j["hand" if i == 0 else "hand2"]
            sx, sy = (1400, 700) if i == 0 else (-300, 760)
            bx, by = lerp(sx, tx, b), lerp(sy, ty - 30, b) - 160 * math.sin(math.pi * b)
            if b > 0:
                bird(c, bx, by, 60, flap=t * 5 + i, col="#fff1dc", face=-1 if i == 0 else 1, sit=b >= .98)


SHOTS = [Shot(squeeze, sents=(0,)), Shot(stand_up, sents=(1,)), Shot(tall, sents=(2,))]
