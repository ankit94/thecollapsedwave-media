"""You keep testing the water with one toe... The fear is the edge itself. Shot 1: on a misty dawn dock
an old man dips one toe, yanks it back, shivers; his granddaughter already swims and waves him in.
Shot 2: split at the waterline: cold grey air above, warm gold water below; his toe finally goes in.
Shot 3: he cannonballs on "in", and under the surface it is warm, sunlit, full of fish, and she is there."""
from storykit import *
from story_reel import Shot

QUOTE = "You keep testing the water with one toe. It’s only cold from the edge. Jump in."
CREDITS = "Alan Watts|Pema Chödrön"
MOOD = "playful"
COVER = 0.6

HIM = dict(coat="#f0843a", pants="#c99372", skin="#c99372", shoes="#c99372", hair="#d8d4cc", hairdo="bald",
           coat_len=0.11, build=1.15)
HER = dict(coat="#2f6a52", pants="#8a5a3c", skin="#8a5a3c", shoes="#8a5a3c", hair="#22161c", hairdo="curly",
           skirt=False, build=.95)
TOWEL = "#f3ead8"
PINE = "#2f5a48"


def fish(c, x, y, s, col, face=1, flap=0.0):
    with layer(c):
        c.translate(x, y)
        c.scale(face, 1)
        oval(c, 0, 0, s, s * .45, col)
        poly(c, [(-s * .8, 0), (-s * 1.5, -s * .5 + flap * s * .2), (-s * 1.5, s * .5 + flap * s * .2)], col)
        circle(c, s * .55, -s * .08, s * .09, "#1b2230")


def ripple(c, x, y, k, col, n=3, s=120):
    for i in range(n):
        q = (k - i * .22)
        if 0 < q < 1:
            c.save()
            c.translate(x, y)
            c.scale(1, .22)
            c.arc(0, 0, s * q, 0, TAU)
            c.restore()
            c.set_source_rgba(*rgba(col, .75 * (1 - q))[:3], .75 * (1 - q))
            c.set_line_width(5)
            c.stroke()


def lake_far(c, t, warm=0.0):
    """Horizon, far pines and the open water in front of them."""
    with layer(c):
        c.identity_matrix()
        sky(c, [(0, mixc("#b9c3cc", "#f6d9b0", warm)), (.35, mixc("#d3d9dc", "#fbe6c4", warm)),
                (.6, mixc("#dfe1de", "#fff0d2", warm)), (1, "#dfe1de")])
    glow(c, 760, 1060, 520, mixc("#ffffff", "#ffd59a", warm), .35 + .4 * warm)
    f = hill(c, 1050, 24, 6, mixc("#8e9ea3", "#a98f86", warm), tex=.15)
    r = random.Random(3)
    for i in range(22):                                       # far pine line
        x = -40 + i * 56 + r.uniform(-14, 14)
        hgt = r.uniform(60, 130)
        poly(c, [(x - 24, f(x) + 30), (x, f(x) - hgt), (x + 24, f(x) + 30)], mixc("#6f8588", "#7d6e6e", warm))
    box(c, -400, 1120, W + 800, 1400, mixc("#7fa4aa", "#79b8b4", warm), tex=.12)
    for i in range(16):                                       # water streaks
        y = 1140 + i * i * 2.6
        x = (i * 173 + t * 18 * (1 + i % 3)) % (W + 300) - 150
        line(c, [(x, y), (x + 160 + i * 8, y)], 3 + i * .3, (1, 1, 1, .22))
    for k in range(3):                                        # drifting mist
        glow(c, (200 + k * 380 + t * 20) % (W + 400) - 200, 1130 + k * 40, 380, "#ffffff", .25 * (1 - warm))


def dock(c, x1, top, t, frost=1.0):
    wood, dark = "#8a6b58", "#4a3a36"
    for x in range(60, x1, 170):
        box(c, x - 14, top + 20, 28, 120, dark)
        ripple(c, x, top + 140, (t * .5 + x * .003) % 1, "#ffffff", 1, 60)
    box(c, -40, top, x1 + 40, 40, wood, tex=.35, shade=(0, 1, .4))
    for x in range(0, x1, 64):
        line(c, [(x, top + 2), (x, top + 38)], 3, dark)
    if frost > 0:
        for x in range(10, x1, 36):
            line(c, [(x, top + 2), (x + 14, top + 2)], 4, (1, 1, 1, .8 * frost))


def granddaughter(c, t, x, wl, h=300, wave=1.0):
    bob = wob(t, 1.7, 6)
    p = pose(lean=-4, head=-6, arm=(140 + wave * wob(t, .55, 18), 14), arm2=(20, 20), leg=(6, 4), leg2=(-6, 4))
    with layer(c):                                            # only what is above the surface
        c.rectangle(0, 0, W, wl + 2)
        c.clip()
        j = person(c, x, wl + h * .62 + bob, h, p, face=-1, view="front", mood=1, eyes="open", blink=1 if 2.2 < t % 3.1 < 2.35 else 0, **HER)
    oval(c, x, wl + 14, 70, 14, (.35, .5, .52, .35))
    ripple(c, x, wl + 4, (t * .7) % 1, "#ffffff", 3, 150)
    for i in range(5):                                        # splashes from the waving hand
        k = (t * 1.4 + i / 5) % 1
        hx, hy = j["hand"]
        circle(c, hx + (i - 2) * 22 * k, hy + 60 - 140 * k + 260 * k * k, 7 * (1 - k * .6), (1, 1, 1, .8 * (1 - k)))
    return j


def edge(c, t, T):
    """Wide: dawn mist, dock, him on the very end dipping a toe; her already in the lake."""
    z = 1.42 + .05 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 610, 1190, z)
        _edge(c, t, T)


def _edge(c, t, T):
    lake_far(c, t)
    top = 1320
    granddaughter(c, t, 830, 1300)
    dock(c, 560, top, t)
    blob(c, [(150, top + 4), (300, top - 14), (330, top + 6), (140, top + 10)], TOWEL)
    h = 480
    hip = top - 8
    # a dip every ~1.9 s, and one exactly on "toe"
    tt = T.at("toe")
    ph = (t % 1.9) / 1.9
    dip = max(clamp(1 - abs(ph - .45) / .12), clamp(1 - abs(t - tt) / .14))
    yank = max(seg(ph, .5, .62) * (1 - seg(ph, .8, 1.0)), seg(t, tt + .1, tt + .25) * (1 - seg(t, tt + .5, tt + .9)))
    hover = pose(lean=14, head=22, arm=(30, 112), arm2=(36, 104), leg=(100, 88), leg2=(95, 95), seat=.2)
    down = dict(hover, leg=(92, 80))
    up = dict(hover, leg=(118, 64), head=10, lean=6)
    p = mixpose(mixpose(hover, down, dip), up, yank)
    shiver = wob(t, .09, 3 * (.4 + yank))
    j = person(c, 470 + shiver, hip + .27 * h, h, p, face=1, mood=-.5 + .2 * dip, eyes="wide" if yank > .3 else "down",
               wind=.15, **HIM)
    fx, fy = j["foot"]
    ripple(c, fx + 18, 1412, (t % 1.9) / 1.9 * 1.6 - .6, "#ffffff", 2, 90)
    ripple(c, fx + 18, 1412, (t - tt) * 1.4, "#e8f6ff", 3, 110)
    if yank > .2:                                             # brrr
        for i in range(3):
            a = -60 + i * 50
            cx, cy = j["head"]
            line(c, [(cx + math.cos(math.radians(a)) * 80, cy + math.sin(math.radians(a)) * 80),
                     (cx + math.cos(math.radians(a)) * 110, cy + math.sin(math.radians(a)) * 110)], 6, (1, 1, 1, .9 * yank))


def split(c, t, T):
    """The waterline across the frame: grey cold air above, warm gold water below."""
    tc, te = T.at("cold"), T.at("edge")
    wl = 1020 + wob(t, 2.2, 6)
    inn = seg(t, te - .1, te + .6)
    sky(c, [(0, "#aeb9c2"), (.5, "#c9d1d6"), (1, "#c9d1d6")])
    for k in range(3):
        glow(c, (100 + k * 420 + t * 26) % (W + 400) - 200, 820 + k * 40, 300, "#ffffff", .3)
    # below the surface
    with layer(c):
        c.rectangle(0, wl, W, H)
        c.clip()
        sky(c, [(0, "#f2c46d"), (.55, "#f2c46d"), (.75, "#4fa7a2"), (1, "#1f5e6b")], tex=.08)
        for i in range(5):                                    # sun shafts
            x = 120 + i * 230 + wob(t, 3, 20, i)
            poly(c, [(x, wl), (x + 90, wl), (x + 260, H), (x + 80, H)], (1, .96, .8, .16))
        for i in range(9):                                    # weeds
            x = 60 + i * 120
            line(c, [(x, H + 20), (x + wob(t, 2.4, 30, i * .3), 1700), (x + wob(t, 2.0, 50, i * .2), 1560 + i % 3 * 40)], 16, PINE)
        # her kicking legs: she is in the water just to the right
        k1, k2 = wob(t, .8, 18), wob(t, .8, 18, .5)
        bx = 830
        box(c, bx - 60, wl - 20, 120, 170, HER["coat"], r=40)
        line(c, [(bx - 26, wl + 140), (bx - 40 + k1, 1290), (bx - 30 + k1 * 1.6, 1420)], 42, HER["skin"])
        line(c, [(bx + 26, wl + 140), (bx + 40 + k2, 1290), (bx + 30 + k2 * 1.6, 1420)], 42, HER["skin"])
        r = random.Random(5)
        for i in range(8):                                    # fish circling, then toward his toe
            a = t * .9 + i * TAU / 8
            cx, cy = lerp(520, 610, inn), lerp(1380, 1080, inn)
            rad = lerp(260, 120, inn)
            fish(c, cx + math.cos(a) * rad, cy + math.sin(a) * rad * .5, 30 + r.uniform(0, 10),
                 ["#f0843a", "#ffd36b", "#e9573f"][i % 3], face=-1 if math.sin(a) > 0 else 1, flap=wob(t, .3))
        for i in range(12):                                   # bubbles
            q = (t * .35 + i / 12) % 1
            circle(c, 200 + i * 71 + wob(t, 1, 10, i), lerp(1800, wl + 20, q), 6 + i % 3 * 3, (1, 1, 1, .6))
        glow(c, 600, wl + 60, 360 * inn + 1, "#fff1c4", .8 * inn)
    line(c, [(-20, wl), (W + 20, wl)], 6, (1, 1, 1, .85))
    # dock edge and his leg from above-left
    box(c, -40, 700, 520, 56, "#8a6b58", tex=.35, shade=(0, 1, .4))
    for x in range(10, 480, 36):
        line(c, [(x, 702), (x + 14, 702)], 4, (1, 1, 1, .8 * (1 - inn)))
    d1 = clamp(1 - abs(t - tc) / .18)
    fy = wl - 70 + 90 * d1 - 110 * seg(t, tc + .12, tc + .3) * (1 - seg(t, te - .4, te)) + lerp(0, 150, inn)
    fy = min(fy, wl + 150)
    fx = 600 + 10 * wob(t, .1, .4 * (1 - inn))
    line(c, [(360, 740), (500, 820), (fx - 10, fy - 90)], 92, HIM["skin"])
    line(c, [(250, 720), (360, 740)], 110, HIM["coat"])
    oval(c, fx + 24, fy - 30, 64, 30, HIM["skin"], rot=70)
    for i in range(4):
        circle(c, fx + 30 + i * 8, fy + 20 - i * 4, 12, mixc(HIM["skin"], "#b07a5e", .3))
    with layer(c):                                            # re-tint what is underwater
        c.rectangle(0, wl, W, H)
        c.clip()
        glow(c, fx + 20, wl + 40, 160 * inn + 1, "#ffd98a", .5 * inn)
    ripple(c, fx + 20, wl, (t - tc) * 1.5, "#e8f6ff", 3, 160)
    ripple(c, fx + 20, wl, (t - te) * .9, "#ffe2a8", 3, 200)
    if t < te:                                                # shiver marks around the cold toe
        for i in range(3):
            a = math.radians(-150 + i * 40)
            line(c, [(fx + 20 + math.cos(a) * 90, fy - 40 + math.sin(a) * 90), (fx + 20 + math.cos(a) * 120, fy - 40 + math.sin(a) * 120)],
                 6, (1, 1, 1, .85 * seg(t, tc, tc + .2)))


def jump(c, t, T):
    hit = T.at("in") + .12
    go = hit - .62
    under = t > hit + .32
    if not under:
        lake_far(c, t, .4)
        top = 1320
        granddaughter(c, t, 830, 1300, wave=.6)
        dock(c, 560, top, t, 0)
        h = 480
        if t < go:                                            # crouch, arms back, towel flung off
            k = seg(t, 0, go)
            p = mixpose(pose(lean=10, head=-6), pose(lean=30, head=-14, arm=(-60, 10), arm2=(-52, 14), leg=(44, 76), leg2=(34, 66)), k)
            person(c, 420, top + 6, h, p, face=1, mood=.6, eyes="open", **HIM)
            blob(c, [(140, top + 4), (280, top - 10), (300, top + 6), (130, top + 10)], TOWEL)
        else:
            q = clamp((t - go) / (hit - go))
            x = lerp(420, 700, q)
            y = lerp(top + 6, 1470, q) - 380 * math.sin(math.pi * q)
            blob(c, [(140, top + 4), (280, top - 10), (300, top + 6), (130, top + 10)], TOWEL)
            with layer(c):
                c.translate(x, y - 140)
                c.rotate(math.radians(-30 + 50 * q))
                person(c, 0, 140, h * .9, "hug_knees", face=1, mood=1, eyes="closed", **HIM)
        s = (t - hit) / .5
        if 0 < s < 1.4:                                       # splash crown
            for i in range(14):
                a = math.radians(-170 + i * 12)
                d = 240 * s
                circle(c, 700 + math.cos(a) * d, 1450 + math.sin(a) * d * 1.3 + 300 * s * s, 18 * (1.2 - s * .6), (1, 1, 1, clamp(1.2 - s)))
            oval(c, 700, 1460, 140 + 80 * s, 40, (1, 1, 1, clamp(1 - s * .8)))
        return
    u = t - (hit + .32)
    wl = 770 + wob(t, 2.4, 6)
    sky(c, [(0, "#f7cf96"), (.3, "#fde4bf"), (.34, "#fde4bf"), (1, "#fde4bf")])
    glow(c, 820, 560, 300, "#fff2d2", .6)
    with layer(c):
        c.rectangle(0, wl, W, H)
        c.clip()
        sky(c, [(0, "#ffd27a"), (.42, "#f2b85c"), (.7, "#4fa7a2"), (1, "#1f5e6b")], tex=.08)
        for i in range(6):
            x = 60 + i * 200 + wob(t, 3, 20, i)
            poly(c, [(x, wl), (x + 80, wl), (x + 280, H), (x + 100, H)], (1, .97, .82, .18))
        for x in (60, 230, 400):                             # dock posts from below
            box(c, x - 16, wl - 10, 32, 460, "#5a4236")
        for i in range(10):
            x = 40 + i * 118
            line(c, [(x, H + 20), (x + wob(t, 2.4, 30, i * .3), 1720), (x + wob(t, 2.0, 50, i * .2), 1590 + i % 3 * 40)], 16, PINE)
        kick = lambda ph: pose(lean=0, head=-4, arm=(72 + wob(t, .9, 14, ph), 26), arm2=(72 + wob(t, .9, 14, ph + .5), 26),
                               leg=(14 + wob(t, .7, 14, ph), 24), leg2=(14 + wob(t, .7, 14, ph + .5), 24))
        bob = wob(t, 2, 14)
        person(c, 430, 1560 + bob - 40 * (1 - seg(u, 0, .8)), 480, kick(0), face=1, view="front", mood=1, eyes="open",
               blink=1 if 1.2 < u < 1.33 else 0, wind=.6, **HIM)
        person(c, 770, 1440 - bob, 330, kick(.3), face=-1, view="front", mood=1, eyes="open", wind=.6, **HER)
        r = random.Random(9)
        for i in range(14):                                   # fish swirl around them both
            a = t * 1.1 + i * TAU / 14
            fish(c, 600 + math.cos(a) * 380, 1250 + math.sin(a) * 230 + r.uniform(-40, 40), 30 + r.uniform(0, 12),
                 ["#f0843a", "#ffd36b", "#e9573f"][i % 3], face=-1 if math.sin(a) > 0 else 1, flap=wob(t, .3, 1, i))
        for i in range(26):                                   # his bubbles, rising
            q = (u * .8 + i / 26) % 1 if u > .2 else 0
            circle(c, 470 + wob(t, 1, 30, i) + (i % 5 - 2) * 18, lerp(1100, wl + 10, q), 6 + i % 4 * 3, (1, 1, 1, .65 * (q > 0)))
        box(c, 0, wl, W, H - wl, (1, .85, .55, .1))
    line(c, [(-20, wl), (W + 20, wl)], 6, (1, 1, 1, .9))
    box(c, -40, wl - 42, 470, 40, "#8a6b58", tex=.35)          # the dock, his towel left on it
    blob(c, [(140, wl - 38), (280, wl - 52), (300, wl - 36), (130, wl - 32)], TOWEL)


SHOTS = [Shot(edge, sents=(0,), text="top"), Shot(split, sents=(1,), text="top"), Shot(jump, sents=(2,), text="top")]
