"""You keep testing the water with one toe. Example film for the cine look, outdoors (the 2027-01-01-pm Reel, staged again).
1: cold dawn, he dips a toe off the dock while his granddaughter waves him in. 2: at the waterline, cold air above, warm light
below. 3: he cannonballs in, and under the surface it is golden; she takes his hand."""
from cine import *
from story_reel import Shot

QUOTE = "You keep testing the water with one toe. It’s only cold from the edge. Jump in."
CREDITS = "Alan Watts|Pema Chödrön"
MOOD = "playful"
COVER = 0.6

SKIN = "#c68c69"
HIM = dict(coat="#ee7f35", skin=SKIN, shoes=SKIN, hair="#efe9e0", beard="#efe9e0", hairdo="fringe", shorts="#27456f", build=1.12, coat_len=.075)
HER = dict(coat="#2c7a5b", skin="#8a583a", shoes="#8a583a", hair="#2b1b1d", hairdo="curly", shorts="#1f3c4a", build=.95)
FISH = ("#f2913d", "#ffd069", "#ea5c41")


def lerpc(a, b, k):
    return mixc(a, b, k)


def fish(c, x, y, s, col, face=1, t=0.0):
    with layer(c):
        c.translate(x, y)
        c.scale(face, 1)
        w = math.sin(TAU * t * 2.2 + x * .01) * .28
        poly(c, [(-s * .75, 0), (-s * 1.5, -s * (.50 - w)), (-s * 1.28, w * s * .4), (-s * 1.5, s * (.50 + w))], mixc(col, "#7a2a20", .18))
        blob(c, [(s * 1.0, .02 * s), (s * .45, -s * .42), (-s * .35, -s * .36), (-s * .92, 0), (-s * .35, s * .36), (s * .45, s * .42)], col, .1)
        poly(c, [(s * .1, -s * .38), (-s * .1, -s * .64), (-s * .42, -s * .34)], mixc(col, "#7a2a20", .15))
        circle(c, s * .58, -s * .08, s * .10, "#ffffff")
        circle(c, s * .60, -s * .08, s * .065, "#1b2230")


def reeds(c, t, x0, x1, n, h, col, seed=4):
    r = random.Random(seed)
    for i in range(n):
        x, hh = lerp(x0, x1, i / max(1, n - 1)) + r.uniform(-16, 16), h * r.uniform(.55, 1.1)
        s = (wob(t, 3.4, .10, x / 900) + r.uniform(-.14, .14)) * hh
        tube(c, [(x, H + 30), (x + s * .35, H - hh * .55), (x + s, H - hh)], [14, 11, 3], mixc(col, "#d9c07a", r.uniform(0, .3)))
        if i % 3 == 1:
            tube(c, [(x + s * .9, H - hh * .93), (x + s * 1.08, H - hh * 1.10)], [24, 20], "#6b4630")


def splash(c, x, y, k, n=70, seed=8):
    """Water thrown up from (x, y); k 0..1."""
    if not 0 < k < 1:
        return
    r = random.Random(seed)
    for i in range(16):                                   # torn sheets
        u = r.uniform(-1, 1)
        hh = (360 - 230 * u * u) * r.uniform(.45, 1.1) * math.sin(math.pi * min(1, k * 1.15 + .04))
        x0, lean = x + u * 105, u * r.uniform(60, 200) * (.4 + k)
        if hh > 14:
            tube(c, [(x0, y + 14), (x0 + lean * .35, y - hh * .55), (x0 + lean, y - hh)], [r.uniform(34, 64), r.uniform(16, 34), 4],
                 (*mixc("#cfe6e6", "#ffffff", r.random())[:3], .66 * (1 - k * .9)), 0)
    for i in range(n):                                    # drops
        a, v, s = math.radians(r.gauss(-90, 34)), r.uniform(.35, 1.15), r.uniform(3, 15) * r.uniform(.5, 1)
        d = lambda q: (x + r0 + math.cos(a) * 620 * v * q, y + math.sin(a) * 900 * v * q + 900 * q * q)
        r0 = r.uniform(-90, 90)
        p, q = d(k), d(max(0, k - .045))
        if p[1] < y + 20:
            tube(c, [q, p], [s * .5, s * 1.5 * (1.1 - k * .5)], (1, 1, 1, .92 * (1 - k * .6)), 0)
    for i in range(14):                                   # foam
        u = (i - 6.5) / 6.5
        oval(c, x + u * (130 + 160 * k), y + 10 + r.uniform(-8, 10), r.uniform(22, 48), r.uniform(8, 15), (1, 1, 1, .58 * (1 - k)))


# ---------- the lake ----------
HZ = 858


def lake(c, t, warm):
    """Everything behind the people. warm 0 = cold first light, 1 = the sun is up."""
    light(.62, -.78, lerpc("#ffeeda", "#ffdc9c", warm), lerpc("#2c3a5c", "#4a2f55", warm))
    sky(c, [(0, lerpc("#9fb3c6", "#f3c48c", warm)), (.24, lerpc("#c6d2da", "#fbdcab", warm)), (.445, lerpc("#f0dccb", "#ffecc4", warm)), (1, "#f0dccb")])
    clouds(c, t, 0, 640, lerpc("#f4f1ee", "#fff3da", warm), lerpc("#a9b9c8", "#edb98a", warm), .62, .8, seed=5)
    sx = 800
    sun_disc(c, sx, HZ - 70 - 150 * warm, 46, "#fffaf0", lerpc("#ffd9b0", "#ffd584", warm), .55 + .3 * warm)
    ridge(c, HZ, 250, 3, lerpc("#a3b3c2", "#d9a68f", warm))
    ridge(c, HZ, 150, 8, lerpc("#869cab", "#bd8b84", warm))
    mist(c, t, HZ - 60, 190, lerpc("#eef1f2", "#ffe9c6", warm), .8, 14, 9)
    r = random.Random(3)
    for i in range(19):
        h = r.uniform(95, 205) * (1.15 if i < 6 or i > 15 else .8)
        pine(c, -30 + i * 64 + r.uniform(-18, 18), HZ + 8, h, lerpc("#5b7a80", "#7d6a66", warm), wob(t, 4, .5, i * .13), i + 2, 7)
    mist(c, t, HZ - 4, 130, lerpc("#f1f4f4", "#ffeccb", warm), .9, 20, 11)
    water(c, HZ, t, lerpc("#33616e", "#3f7d79", warm), clear=.66, chop=1.0, sun=sx, glint=.85 + .3 * warm, glintcol=lerpc("#fff1dc", "#ffe7ae", warm))
    mist(c, t, HZ + 46, 190, lerpc("#f3f5f4", "#fff0d4", warm), .62 - .25 * warm, 26, 13)


def dock(c, x1, top, t):
    wood, dk = "#9a7860", "#5a4138"
    with solid(c, rim=.5, reflect=(top + 196, .62), t=t) as g:
        for x in (70, 300, x1 - 36):
            box(g, x - 20, top + 60, 40, 140, dk, tex=.3)
        poly(g, [(-60, top), (x1 - 26, top), (x1 + 14, top + 44), (-60, top + 44)], mixc(wood, "#ffffff", .10), tex=.3)
        for i in range(12):
            x = -40 + i * 66
            if x < x1 - 50:
                line(g, [(x, top + 2), (x + 30, top + 43)], 3.5, (*mixc(dk, "#1a1020", .3)[:3], .75))
        box(g, -60, top + 42, x1 + 76, 40, wood, 5, tex=.35)
        for i in range(12):
            x = -10 + i * 66
            if x < x1 - 20:
                line(g, [(x, top + 45), (x, top + 79)], 3.5, (*mixc(dk, "#1a1020", .3)[:3], .75))
                circle(g, x + 12, top + 60, 3, "#3a2a2a")
    for x in (70, 300, x1 - 36):
        ring(c, x, top + 198, (t * .45 + x * .003) % 1.3, 64, "#ffffff", .5, 2)


def girl(c, t, x, wl, h, wave=1.0):
    bob = wob(t, 1.7, 7)
    p = pose(lean=-3, head=-6, arm=(146 + wave * wob(t, .62, 17), 12), arm2=(44 + wob(t, 1.3, 8), 30), leg=(6, 4), leg2=(-6, 4))
    with solid(c, rim=.95, reflect=(wl, .6), t=t) as g:
        g.rectangle(0, 0, W, wl)
        g.clip()
        j = person(g, x, wl + h * .575 + bob, h, p, face=-1, view="front", mood=1, blink=1 if 1.9 < t % 3.1 < 2.05 else 0, hands="open", look=-.8, **HER)
    c.save()                                             # water closing round her
    c.rectangle(0, wl - 5, W, 60)
    c.clip()
    for k in (0, .5):
        ring(c, x, wl + 2, (t * .55 + k) % 1.25, 170, "#ffffff", .75, 2)
    oval(c, x, wl + 1, 74, 9, (1, 1, 1, .35))
    c.restore()
    hx, hy = j["hand"]
    for i in range(7):
        k = (t * 1.3 + i / 7) % 1
        circle(c, hx + (i - 3) * 26 * k, hy + 40 - 150 * k + 330 * k * k, 7 * (1 - k * .6), (1, 1, 1, .85 * (1 - k)))
    return j


TOP = 1318


def edge(c, t, T):
    z = 1.0 + .045 * seg(t, 0, T.dur)
    cam(c, 560, 1130, z)
    c.translate(560 - W / 2, 1130 - H / 2)
    lake(c, t, .0 + .12 * seg(t, 0, T.dur))
    girl(c, t, 872, 1150, 430)
    dock(c, 500, TOP, t)
    tt = T.at("toe")
    ph = (t % 1.9) / 1.9
    dip = max(seg(ph, .22, .42) * (1 - seg(ph, .48, .56)), seg(t, tt - .2, tt) * (1 - seg(t, tt + .08, tt + .18)))
    yank = max(seg(ph, .5, .6) * (1 - seg(ph, .78, 1.0)), seg(t, tt + .1, tt + .22) * (1 - seg(t, tt + .55, tt + .95)))
    hover = pose(lean=12, head=6, arm=(26, 96), arm2=(32, 90), leg=(92, 70), leg2=(86, 88), seat=.2)
    down = dict(hover, leg=(80, 62), lean=18, head=10)
    up = dict(hover, leg=(116, 78), lean=-2, head=2, arm=(40, 112), arm2=(46, 106))
    p = mixpose(mixpose(hover, down, dip), up, yank)
    sh = wob(t, .085, 3.2 * (.25 + yank))
    contact(c, 372, TOP + 24, 170, 26, .6)
    with solid(c, rim=1.0, reflect=(TOP + 176, .5), t=t, rimw=9) as g:
        blob(g, [(90, TOP + 22), (110, TOP - 8), (210, TOP - 16), (262, TOP + 4), (268, TOP + 24)], "#f4ead6", .2)      # towel
        for q in (0, 1):
            line(g, [(104, TOP - 2 + q * 11), (262, TOP + 6 + q * 8)], 5, "#d9573f")
        j = person(g, 384 + sh, TOP + 10 + .27 * 700, 700, p, face=1, mood=-.55 + .2 * dip, eyes="wide" if yank > .3 else "down",
                   hands="fist", blink=1 if .5 < yank < .8 else 0, **HIM)
    fx = j["foot"][0] + 52
    wy = TOP + 172
    ring(c, fx, wy, (ph - .42) * 2.1, 150, "#ffffff", .95, 3)
    ring(c, fx, wy, (t - tt) * 1.3, 190, "#ffffff", .95, 3)
    if yank > .15:                                        # brr
        hx, hy = j["head"]
        for i in range(3):
            a = math.radians(-64 + i * 34)
            line(c, [(hx + math.cos(a) * 112, hy + math.sin(a) * 112), (hx + math.cos(a) * 146, hy + math.sin(a) * 146)], 8, (1, 1, 1, .95 * yank))
        for i in range(4):
            k = clamp(yank * 1.2 - .1 * i)
            circle(c, fx - 30 + i * 22, wy - 60 * k - i * 9, 6, (1, 1, 1, .8 * (1 - k * .5)))
    with solid(c, rim=.5, blur=6) as g:
        reeds(g, t, -50, 190, 8, 430, "#35523f", 4)
        reeds(g, t, 930, 1130, 7, 330, "#35523f", 9)


# ---------- at the waterline ----------
def foot(c, x, y, ang, s, skin):
    """Side view of a bare foot at the ankle (x, y), toes toward ang (0 right, 90 down)."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(ang))
    P = lambda *q: [(a * s, b * s) for a, b in q]
    for i in range(3):                                    # the other toes, just showing behind
        blob(c, P((.96, -.02 - i * .05), (1.20 - i * .06, .00 - i * .06), (1.25 - i * .07, .08 - i * .06), (1.0, .10)), mixc(skin, LIGHT["shade"], .10 + .06 * i), .08)
    blob(c, P((-.20, -.22), (-.38, -.02), (-.42, .18), (-.28, .34), (-.02, .35), (.22, .25), (.50, .21), (.76, .31), (.98, .34), (1.10, .27),
              (1.08, .07), (.84, .00), (.52, -.11), (.24, -.22), (.02, -.27)), skin, .14)
    blob(c, P((.96, .05), (1.20, .05), (1.39, .13), (1.40, .25), (1.24, .33), (1.00, .32)), mixc(skin, "#ffffff", .05), .12)
    blob(c, P((1.24, .07), (1.36, .12), (1.37, .18), (1.25, .15)), mixc(skin, "#fff0e6", .6), 0)
    line(c, P((.02, -.08), (-.09, .0), (-.03, .09)), s * .025, (*mixc(skin, LIGHT["shade"], .5)[:3], .3))
    c.restore()


def surface(c, wl, t, a=.95):
    """The lit edge where air meets water."""
    pts = [(x, wl + wob(t, 2.1, 8, x / 620) + wob(t, 1.3, 4, x / 260)) for x in range(-40, W + 60, 40)]
    line(c, [(x, y + 15) for x, y in pts], 30, (1, 1, 1, .16))
    line(c, [(x, y + 6) for x, y in pts], 12, (1, 1, 1, .32))
    line(c, pts, 6, (1, 1, 1, a))
    return pts


def under(c, t, wl, top, mid, deep, beam=.55):
    """Lit water below wl: depth, beams, hazy weeds, specks."""
    g = cairo.LinearGradient(0, wl, 0, H)
    for p, col in ((0, top), (.42, mid), (1, deep)):
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.rectangle(0, wl, W, H - wl)
    c.fill()
    shafts(c, t, wl, 760, wl - 900, "#fff3cf", beam, n=5.5)
    with solid(c, rim=0, blur=11, haze=(mid, .55)) as q:
        for i in range(12):
            x = -20 + i * 100
            tube(q, [(x, H + 30), (x + wob(t, 3.1, 24, i * .3), H - 170), (x + wob(t, 2.7, 52, i * .21), H - 330 - (i * 97 % 120))], [30, 24, 8], "#2b6a5d")
    shafts(c, t + 9, wl, 420, wl - 1100, "#ffe9b0", beam * .6, n=4, seed=6)
    motes(c, t, 46, "#fff4d8", .6, wl + 20, H)


def split(c, t, T):
    tc, te = T.at("cold"), T.at("edge")
    inn = seg(t, te - .12, te + .55)
    z = 1 + .05 * seg(t, 0, T.dur)
    cam(c, 600, 980, z)
    c.translate(600 - W / 2, 980 - H / 2)
    wl = 1092
    light(.5, -.85, "#f2f4f6", "#2c3a5c")
    sky(c, [(0, "#9db0c2"), (.3, "#c3cfd8"), (.55, "#dfe1e0"), (1, "#dfe1e0")])
    clouds(c, t, 0, 700, "#eef0f2", "#a6b6c6", .62, .8, seed=5)
    with solid(c, rim=0, blur=10, haze=("#dfe4e6", .35)) as g:
        ridge(g, wl - 6, 190, 3, "#8fa3b2")
        for i in range(9):
            pine(g, 30 + i * 140, wl, 190 + (i * 53 % 90), "#5b7a80", 0, i + 4, 6)
    mist(c, t, wl - 40, 200, "#f3f5f5", .85, 30, 9)
    with layer(c):
        c.rectangle(-100, wl, W + 200, H)
        c.clip()
        light(.35, -.94, "#fff0c4", "#123f56")
        under(c, t, wl, mixc("#e9c983", "#ffdc8c", inn), mixc("#4b9f9c", "#62b3a4", inn), "#154b5c", .5 + .35 * inn)
        with solid(c, rim=.7, haze=("#5fa9a2", .30), dapple=.5, t=t) as g:                 # her legs, treading water
            k1, k2 = wob(t, .9, 42), wob(t, .9, 42, .5)
            bx = 896
            for s, k in ((-1, -abs(k1)), (1, abs(k2))):
                tube(g, [(bx + s * 38, wl + 60), (bx + s * 62 + k * .7, wl + 220), (bx + s * 54 + k * 1.9, wl + 370)], [66, 50, 32], HER["skin"])
                blob(g, [(bx + s * 54 + k * 1.9 - 16, wl + 360), (bx + s * 54 + k * 1.9 + 16, wl + 360), (bx + s * 62 + k * 2.2 + 20, wl + 432), (bx + s * 62 + k * 2.2 - 14, wl + 436)], HER["skin"], .1)
                tube(g, [(bx + s * 34, wl + 60), (bx + s * 54 + k * .45, wl + 168)], [84, 84], HER["shorts"])
            blob(g, [(bx - 74, wl - 40), (bx + 74, wl - 40), (bx + 86, wl + 100), (bx, wl + 114), (bx - 86, wl + 100)], HER["coat"], .2)
        r = random.Random(5)
        for i in range(8):                                # fish come to look
            a = t * .8 + i * TAU / 8
            cx, cy, rad = lerp(470, 560, inn), lerp(1490, 1450, inn), lerp(330, 250, inn) + r.uniform(-40, 40)
            far = math.sin(a) < -.1
            with solid(c, rim=.6, haze=("#5fa9a2", .5 if far else .05), blur=3 if far else 0) as g:
                fish(g, cx + math.cos(a) * rad, cy + math.sin(a) * rad * .42, (26 if far else 40) + r.uniform(0, 10), FISH[i % 3], -1 if math.sin(a) > 0 else 1, t)
        glow(c, 660, wl + 90, 460 * inn + 1, "#ffe7a6", .75 * inn)
    # his leg: touches on "cold", jerks back, then goes in on "edge"
    touch = seg(t, tc - .22, tc) * (1 - seg(t, tc + .06, tc + .16))
    back = seg(t, tc + .06, tc + .18) * (1 - seg(t, te - .34, te - .05))
    drop = -8 + 56 * touch - 58 * back + 232 * inn
    sh = wob(t, .08, 4 * (1 - inn) * (.3 + back))
    light(.5, -.85, "#fff6ea", "#2c3a5c")

    def leg(tone=SKIN, **kw):
        ax, ay = 548 + sh + 26 * inn, 884 + drop
        with solid(c, rim=.7, rimw=8, puff=64, t=t, **kw) as g, flat():
            tube(g, [(236, 668 + drop * .10), (330 + sh * .5, 694 + drop * .28), (450 + sh, 796 + drop * .66), (ax, ay)], [146, 142, 116, 76], tone, .14)
            foot(g, ax + 6, ay + 10, 52 - 22 * back + 8 * inn, 152, tone)
    with layer(c):
        c.rectangle(-100, -100, W + 200, wl + 100)
        c.clip()
        leg()
    with layer(c):                                        # below the line it is lit by the warm water
        c.rectangle(-100, wl, W + 200, H)
        c.clip()
        light(.35, -.94, "#fff0c4", "#2b4a5c")
        c.translate(9, 0)
        leg(dapple=.6, haze=("#ffd98a", .16))
    light(.5, -.85, "#fff6ea", "#2c3a5c")
    with solid(c, rim=.7, rimw=8) as g:
        tube(g, [(-140, 652), (110, 652 + drop * .04), (262 + sh * .4, 672 + drop * .12)], [176, 170, 164], HIM["shorts"], .2)
        band(g, (252 + sh * .4, 670 + drop * .11), (276 + sh * .4, 675 + drop * .13), 166, 164, mixc(HIM["shorts"], "#ffffff", .12))
    if inn > 0:
        for i in range(16):
            k = clamp((t - te - i * .02) / .9)
            if 0 < k < 1:
                circle(c, 640 + (i * 53 % 190) - 60, wl + 190 - 180 * k + (i * 31 % 60), 5 + i % 4 * 3, (1, 1, 1, .7 * (1 - k)))
    with solid(c, rim=0) as g:                            # dock plank he sits on
        poly(g, [(-60, 726), (196, 726), (230, 754), (-60, 754)], "#a98570", .3)
        box(g, -60, 752, 292, 50, "#8d6c58", 6, tex=.35)
    surface(c, wl, t)
    tx = 684 + sh
    ring(c, tx, wl + 2, (t - tc) * 1.5, 200, "#ffffff", .95, 3, .14)
    ring(c, tx - 20, wl + 2, (t - te) * 1.0, 300, "#fff2c8", .95, 4, .14)


# ---------- jump ----------
def jump(c, t, T):
    hit = T.at("in") + .10
    go = hit - .60
    if t < hit + .30:
        k0 = 1 + .03 * seg(t, 0, hit)
        cam(c, 560, 1100, k0)
        c.translate(560 - W / 2, 1100 - H / 2)
        lake(c, t + 3, .8)
        girl(c, t, 884, 1150, 430, wave=.5)
        dock(c, 500, TOP, t)
        h = 640
        with solid(c, rim=1, reflect=(TOP + 176, .45), t=t, rimw=9) as g:
            if t < go:
                k = seg(t, 0, go)
                p = mixpose(pose(lean=8, head=-4, arm=(20, 30), arm2=(10, 30)), pose(lean=34, head=-18, arm=(-62, 14), arm2=(-52, 18), leg=(52, 84), leg2=(42, 74)), k)
                contact(c, 330, TOP + 30, 130, 20, .5)
                person(g, 330, TOP + 30, h, p, face=1, mood=.7, hands="open", **HIM)
            elif t < hit + .10:
                q = clamp((t - go) / (hit - go), 0, 1.2)
                x, y = lerp(330, 640, q), lerp(TOP - 120, 1480, q) - 560 * math.sin(math.pi * min(q, 1)) * (1 - .25 * q)
                g.rectangle(-200, -200, W + 400, 1492 + 200)     # the water closes over him
                g.clip()
                g.translate(x, y)
                g.rotate(math.radians(-26 + 44 * q))
                person(g, 0, .36 * h, h, "hug_knees", face=1, mood=1, eyes="closed", hands="fist", **HIM)
        with solid(c, rim=.4) as g:
            splash(g, 650, 1500, (t - hit + .03) / .62)
        ring(c, 650, 1500, (t - hit) * 1.4, 330, "#ffffff", .9, 4)
        a = seg(t, hit + .16, hit + .30)                  # the wave covers the lens
        if a > 0:
            over(c, "#fff6df", np.full((H // 8, W // 8), a * .9, np.float32), 0, 0, 8)
        return
    u = t - (hit + .30)
    end = T.dur - hit - .30
    cam(c, 560, 1180, 1.06 - .06 * seg(u, 0, end))
    c.translate(560 - W / 2, 1180 - H / 2)
    light(.25, -.97, "#fff1c6", "#154a58")
    under(c, t, -40, "#ffeebb", "#f0c878", "#1d5f68", .75)
    g = cairo.LinearGradient(0, 760, 0, H)                # golden above, clear teal below
    for p, col, al in ((0, "#8fc4a4", 0), (.34, "#63b0a2", .75), (.7, "#2f8088", .9), (1, "#164f5f", .95)):
        g.add_color_stop_rgba(p, *rgba(col)[:3], al)
    c.set_source(g)
    c.rectangle(-100, 700, W + 200, H)
    c.fill()
    with solid(c, rim=0, blur=10, haze=("#3f8f90", .45)) as q:
        for i in range(12):
            x = -30 + i * 104
            tube(q, [(x, H + 60), (x + wob(t, 3.1, 24, i * .3), H - 130), (x + wob(t, 2.7, 56, i * .21), H - 260 - (i * 97 % 130))], [32, 26, 8], "#23604f")
    shafts(c, t, -40, 700, -1300, "#fff6d8", .55, n=5)
    yy, xx = np.mgrid[0:58, 0:W // 4].astype(np.float32)       # the surface from below
    over(c, "#ffffff", caustic(xx * 4 / 800, (yy * 4 + 60) ** 1.25 / 900, t * 1.6, 7) * np.clip(1 - yy / 50, 0, 1) * .85, 0, 0, 4)
    r = random.Random(9)
    fishes = []
    for i in range(15):
        a = t * .95 + i * TAU / 15
        fishes.append((math.sin(a), 560 + math.cos(a) * 470, 1230 + math.sin(a) * 215 + r.uniform(-50, 50), r.uniform(0, 12), i))
    for s, x, y, q, i in sorted(fishes):
        if s < .15:
            with solid(c, rim=.6, haze=("#7fb9a0", .45), blur=2.5) as g:
                fish(g, x, y, 26 + q, FISH[i % 3], 1, t)
    bob = wob(t, 2.3, 12)
    sink = 70 * (1 - seg(u, 0, 1.0))
    ph = lambda q: wob(t, 1.5, 9, q)
    come = seg(u, .1, 1.05)
    him = pose(lean=0, head=-3, arm=(74 + ph(0) * .5, 20), arm2=(98 + ph(.4), 26), leg=(16 + ph(.1), 30), leg2=(-16 + ph(.6), -30))
    her = pose(lean=0, head=-4, arm=(78 + ph(.2) * .5, 14), arm2=(112 + ph(.5), 24), leg=(18 + ph(.3), 30), leg2=(-16 + ph(.8), -34))
    light(.25, -.97, "#fff1c6", "#1b4a5a")
    hh, gh = 640, 440
    hx, hy = 356, 1500 + .36 * hh + bob - 262 - sink
    k0 = LIGHT["k"]
    LIGHT["k"] = 0                                        # dry run: where are their hands?
    tmp = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 8, 8))
    a = person(tmp, hx, hy, hh, him, face=1, view="front", **HIM)["hand"]
    b = person(tmp, 0, 0, gh, her, face=-1, view="front", **HER)["hand"]
    LIGHT["k"] = k0
    gx, gy = a[0] - b[0] + 46 + 150 * (1 - come), a[1] - b[1] + 4 - 50 * (1 - come)
    with solid(c, rim=1, dapple=.4, haze=("#ffd98a", .08), t=t, rimw=8) as g:
        person(g, hx, hy, hh, him, face=1, view="front", mood=1, hands="open", look=.9, blink=1 if 1.25 < u < 1.38 else 0, wind=.6, **HIM)
    with solid(c, rim=1, dapple=.4, haze=("#ffd98a", .10), t=t, rimw=7) as g:
        person(g, gx, gy, gh, her, face=-1, view="front", mood=1, hands="relaxed", look=-.9, blink=1 if .7 < u < .82 else 0, wind=.6, **HER)
    for s, x, y, q, i in sorted(fishes):
        if s >= .15:
            with solid(c, rim=.8) as g:
                fish(g, x, y + 205, 42 + q, FISH[i % 3], -1, t)
    for i in range(44):                                   # bubbles pour off him, then thin out
        life = (u * .62 + i / 44 * 1.0)
        k = life % 1
        if u < .12 or (life >= 1 and i % 4):
            continue
        x = hx + (i * 67 % 300) - 150 + wob(t, .9, 16, i * .37)
        y = lerp(hy - 120 - (i * 41 % 330), 120, k ** .8)
        s = 5 + (i * 13 % 11)
        circle(c, x, y, s, (1, 1, .96, .30 * (1 - k * .4)))
        c.new_sub_path()
        c.arc(x, y, s, 0, TAU)
        c.set_source_rgba(1, 1, 1, .8 * (1 - k * .5))
        c.set_line_width(2)
        c.stroke()
        circle(c, x - s * .3, y - s * .35, s * .22, (1, 1, 1, .9))
    motes(c, t, 26, "#fff6dc", .8, 300, H, size=4)
    if u < .30:
        over(c, "#fff6df", np.full((H // 8, W // 8), (1 - seg(u, 0, .30)) * .9, np.float32), 0, 0, 8)


jump.fast = lambda t, T: T.at("in") - .50 < t < T.at("in") + .22
SHOTS = [Shot(edge, sents=(0,), text="top"), Shot(split, sents=(1,), text="top"), Shot(jump, sents=(2,), text="top")]
