"""You hold the edge, scared of the deep end... Fear is a white-knuckle grip on the pool's edge.
Shot 1 (cutaway pool): she clings to the wall in the shallow end while her grandson floats happily
over the dark deep end. Shot 2 (close on her hands): on "go" her fingers open and slide off the tiles.
Shot 3: she lies back over the deep end at sunset and the water's light gathers under her like a cradle."""
import storykit
from storykit import *
from story_reel import Shot

QUOTE = "You hold the edge, scared of the deep end. Let go. The water was ready to hold you."
CREDITS = "Joseph Campbell|Alan Watts"
MOOD = "hopeful"
COVER = 0.6

PINK, TURQ, DEEP, TILE, NAVY = "#ff5d8f", "#3cc6c4", "#0e3a66", "#f3ead8", "#1f3f73"
SKIN = "#a8714f"
HER = dict(coat=NAVY, pants=SKIN, skin=SKIN, hair=PINK, hairdo="beanie", shoes=mixc(SKIN, "#1b1238", .2), build=1.12, coat_len=.09)
KID = dict(coat="#2fae7a", pants=SKIN, skin=SKIN, hair="#241a22", hairdo="curly", shoes=mixc(SKIN, "#1b1238", .2))
_PS = cairo.ImageSurface(cairo.FORMAT_ARGB32, 2, 2)


def joints(*a, **k):
    """Where a person's joints would land, without drawing them."""
    return person(cairo.Context(_PS), *a, **k)


def placed(x, neck_y, h, p, **k):
    """Ground value that puts the neck at neck_y whatever the legs are doing (people in water)."""
    j = joints(x, 0, h, p, **k)
    return -j["neck"][1] + neck_y


def cap_flower(c, j, f, s=1.0):
    hx, hy, r = j["head"][0], j["head"][1], j["r"]
    x, y = hx - f * .45 * r, hy - .78 * r
    for i in range(5):
        a = TAU * i / 5
        circle(c, x + math.cos(a) * r * .17 * s, y + math.sin(a) * r * .17 * s, r * .14 * s, "#fff6ec")
    circle(c, x, y, r * .09 * s, "#ffd166")


def surface(t, wl, amp=1.0):
    return lambda x: wl + amp * (5 * math.sin(x / 80 + t * 2.2) + 3 * math.sin(x / 37 - t * 3.1))


def water(c, t, wl, top=TURQ, bot=DEEP, a0=.38, a1=.8, bottom=H + 60, amp=1.0, x0=-60, x1=W + 60):
    wy = surface(t, wl, amp)
    c.move_to(x0, wy(x0))
    for x in range(x0, x1 + 1, 12):
        c.line_to(x, wy(x))
    c.line_to(x1, bottom)
    c.line_to(x0, bottom)
    c.close_path()
    g = cairo.LinearGradient(0, wl, 0, bottom)
    g.add_color_stop_rgba(0, *rgba(top)[:3], a0)
    g.add_color_stop_rgba(1, *rgba(bot)[:3], a1)
    c.set_source(g)
    c.fill()
    return wy


def ripples_line(c, wy, x0, x1, col=(1, 1, 1, .75), w=5):
    line(c, [(x, wy(x)) for x in range(x0, x1 + 1, 24)], w, col)


def caustics(c, t, y0, y1, x0=-40, x1=W + 40, a=.13, n=7, col="#e9fffb", seed=3):
    r = random.Random(seed)
    c.save()
    c.set_operator(cairo.OPERATOR_SCREEN)
    for i in range(n):
        y = lerp(y0, y1, (i + .5) / n)
        ph = r.uniform(0, TAU)
        pts = [(x, y + 16 * math.sin(x / 70 + t * 1.3 + ph) + 8 * math.sin(x / 23 - t * 2 + ph)) for x in range(int(x0), int(x1) + 1, 30)]
        line(c, pts, 3 + 2 * (i % 2), rgba(col, a * (1 - .5 * i / n)))
    c.restore()


def bubbles(c, t, x, y, n=5, s=1.0, seed=1):
    r = random.Random(seed)
    for i in range(n):
        k = (t * r.uniform(.5, .9) + i / n) % 1
        bx = x + r.uniform(-30, 30) * s + wob(t, 1.2, 8 * s, i * .3)
        by = y - k * 260 * s
        c.save()
        c.set_line_width(2.5)
        c.set_source_rgba(1, 1, 1, .7 * (1 - k))
        c.arc(bx, by, (5 + 5 * r.random()) * s, 0, TAU)
        c.stroke()
        c.restore()


def back_tiles(c, x0, x1, y0, y1, col="#c6ece6", step=70):
    box(c, x0, y0, x1 - x0, y1 - y0, col)
    for x in range(int(x0), int(x1), step):
        line(c, [(x, y0), (x, y1)], 2, mixc(col, "#5a8fa0", .3), smooth=False)
    for y in range(int(y0), int(y1), step):
        line(c, [(x0, y), (x1, y)], 2, mixc(col, "#5a8fa0", .3), smooth=False)


# ---------- shot 1: clinging in the shallow end ----------
WL1 = 1110


def floor1(x):
    if x < 470:
        return 1720
    if x > 1000:
        return 2200
    k = (x - 470) / 530
    return 1720 + 480 * k * k * (3 - 2 * k)


HX1, HY1 = 192, WL1 - 58                                    # where her hands grip the deck
BODY1 = 282
ARM1 = {}


def cling_pose(t, fear):
    kick = 1.6 + 1.4 * fear
    p = pose(lean=-6, head=4, arm=(-150, 10), arm2=(-150, 10),
             leg=(10 + wob(t, 1 / kick, 16), 30 + wob(t, 1 / kick, 14, .25)), leg2=(-6 + wob(t, 1 / kick, 16, .5), 34 + wob(t, 1 / kick, 14, .75)))
    return p


def solve_arm(neck_y):
    """Arm angles that land her hand on the deck lip (solved once)."""
    if "a" in ARM1:
        return ARM1["a"]
    best = None
    p = cling_pose(0, 0)
    for a in range(-180, -59, 4):
        for e in range(-100, 61, 6):
            q = dict(p, arm=(a, e), arm2=(a, e))
            g = placed(BODY1, neck_y, 640, q, face=1, **HER)
            hd = joints(BODY1, g, 640, q, face=1, **HER)["hand"]
            d = math.hypot(hd[0] - HX1, hd[1] - HY1)
            if best is None or d < best[0]:
                best = (d, (a, e))
    ARM1["a"] = best[1]
    return best[1]


def her_clinging(c, t, fear):
    neck_y = WL1 + 20 + wob(t, 1.3, 3)
    p = cling_pose(t, fear)
    a = solve_arm(WL1 + 20)
    p["arm"], p["arm2"] = a, (a[0] + 6, a[1] - 6)
    p["lean"] = -6 - 4 * fear                           # pressing her back to the wall
    p["head"] = 6 + wob(t, 2.6, 3)
    g = placed(BODY1, neck_y, 640, p, face=1, **HER)
    j = person(c, BODY1, g, 640, p, face=1, mood=-.4 - .6 * fear, eyes="wide" if fear > .4 else "open",
               blink=1 if 2.2 < t % 3.4 < 2.35 else 0, **HER)
    cap_flower(c, j, 1)
    return j


def kid_floating(c, t, x, wl, wave=True, face=-1, h=250, mood=1.0):
    p = pose(lean=-4, head=-8, arm=(150 + wob(t, .8, 22), 10) if wave else (60, 30), arm2=(-30, 20),
             leg=(20 + wob(t, .7, 22), 40), leg2=(-10 + wob(t, .7, 22, .5), 40))
    g = placed(x, wl + 18 + wob(t, 1.6, 4), h, p, face=face, **KID)
    j0 = joints(x, g, h, p, face=face, **KID)
    rx, ry = lerp(j0["hip"][0], j0["neck"][0], .55), wl + 14
    oval(c, rx, ry, .27 * h, .08 * h, mixc("#ffd23f", "#1b1238", .3))      # swim ring, back half
    j = person(c, x, g, h, p, face=face, mood=mood, eyes="open", blink=1 if 1.1 < t % 2.9 < 1.25 else 0, **KID)
    line(c, [(rx + .27 * h * math.cos(a), ry + .08 * h * math.sin(a)) for a in [i * math.pi / 10 for i in range(11)]], .09 * h, "#ffd23f")
    for a in (.5, 1.57, 2.64):
        circle(c, rx + .27 * h * math.cos(a), ry + .08 * h * math.sin(a), .045 * h, PINK)
    return j


def pool_cutaway(c, t, sky_stops, sun=None, deep_dark=1.0, floor=floor1, wl=WL1, warm=0.0):
    sky(c, sky_stops)
    if sun:
        glow(c, sun[0], sun[1], 520, "#ffe2a8", .7)
        circle(c, sun[0], sun[1], 70, "#fff1d2")
    # far side: deck, fence, trees and a striped umbrella (all below the words)
    far = wl - 26
    for x, hh, s in ((120, 300, 3), (930, 340, 7), (760, 250, 9)):
        tree(c, x, far, hh, mixc("#3f8f7a", "#c07a5a", warm * .5), "#4a3140", sway=wob(t, 3.5, .15, x / 900), seed=s)
    for i in range(14):
        x = 20 + i * 80
        line(c, [(x, far + 4), (x, far - 92)], 7, mixc("#f3ead8", "#ffd9a8", warm))
    line(c, [(0, far - 70), (W, far - 70)], 6, mixc("#f3ead8", "#ffd9a8", warm))
    line(c, [(560, far), (575, far - 210)], 7, "#5a4050")
    for i in range(6):
        a0, a1 = math.radians(195 + i * 25), math.radians(195 + (i + 1) * 25)
        poly(c, [(575, far - 210), (575 + math.cos(a0) * 150, far - 210 - math.sin(a0) * -60 - 20),
                 (575 + math.cos(a1) * 150, far - 210 - math.sin(a1) * -60 - 20)], [PINK, "#fff6ec"][i % 2])
    box(c, -60, far - 8, W + 120, 40, mixc("#e9dcc6", "#f4c99a", warm), tex=.2)
    # inside the pool: far wall tiles and the floor, then the cut ground
    back_tiles(c, 200, W + 60, wl - 10, 1960, mixc("#c6ece6", "#f2e1b8", warm * .6))
    pts = [(200, floor(200))] + [(x, floor(x)) for x in range(200, W + 81, 20)] + [(W + 80, H + 60), (200, H + 60)]
    poly(c, pts, mixc("#9fd8d2", "#e8c890", warm * .5), tex=.15)
    line(c, [(x, floor(x) + 6) for x in range(240, W + 81, 20)], 16, NAVY)
    return far


def near_block(c, wl, warm=0.0):
    """The cut-away deck and wall on the left, and the ground under the floor."""
    d = wl - 54
    cut = mixc("#e6d6bb", "#f0c99a", warm * .4)
    poly(c, [(-60, d), (200, d), (200, H + 60), (-60, H + 60)], cut, tex=.3)
    box(c, -60, d - 14, 270, 30, TILE, r=12, tex=.15, shade=(0, 1, .3))
    box(c, 170, d - 14, 40, 30, NAVY, r=10)
    for y in range(int(wl) - 20, H, 60):
        line(c, [(186, y), (200, y)], 3, mixc(cut, "#1b1238", .3))
    box(c, 186, wl - 24, 18, 50, NAVY)
    for i in range(3):
        oval(c, 40 + i * 50, d - 14, 18, 8, "#e86a8e" if i == 1 else "#c9b49a")  # her flip-flops and towel on the deck
    box(c, 20, d - 36, 120, 24, "#ffd23f", r=10, tex=.2)


def clinging(c, t, T):
    fear = seg(t, T.at("scared") - .2, T.at("scared") + .4)
    pan = 50 * seg(t, T.at("deep") - .3, T.dur)
    with layer(c):
        cam(c, W / 2 + pan, H / 2, 1.0 + .025 * seg(t, 0, T.dur))
        pool_cutaway(c, t, [(0, "#b9a9df"), (.32, "#e3c3dc"), (.5, "#ffd9c4"), (1, "#ffd9c4")])
        kid_floating(c, t, 780, WL1, h=310)
        j = her_clinging(c, t, fear)
        bubbles(c, t, j["foot"][0], j["foot"][1], 4, .8)
        wy = water(c, t, WL1)
        with layer(c):                                  # the deep end goes dark
            g = cairo.LinearGradient(420, 1500, 1100, 1950)
            g.add_color_stop_rgba(0, *rgba(DEEP)[:3], 0)
            g.add_color_stop_rgba(1, *rgba("#081a3a")[:3], .75)
            c.rectangle(200, WL1 + 20, W + 200, H + 400)
            c.set_source(g)
            c.fill()
        caustics(c, t, WL1 + 60, 1650, 200, W + 80)
        ripples_line(c, wy, 200, W + 80)
        for i in range(3):                              # nervous little rings where she kicks
            k = (t * .8 + i / 3) % 1
            c.save()
            c.translate(BODY1 + 20, wy(BODY1 + 20) + 4)
            c.scale(1, .22)
            c.set_line_width(5)
            c.set_source_rgba(1, 1, 1, .5 * (1 - k))
            c.arc(0, 0, 60 + 170 * k, 0, TAU)
            c.stroke()
            c.restore()
        near_block(c, WL1)
        for hd in (j["hand2"], j["hand"]):              # her hands gripping the lip behind her
            for i in range(4):
                line(c, [(hd[0] + 6, hd[1] - 8 + i * 9), (hd[0] - 24, hd[1] - 14 + i * 9)], 11, mixc(SKIN, "#1b1238", .12 if hd is j["hand"] else .3))
            circle(c, hd[0] + 6, hd[1], 20, SKIN if hd is j["hand"] else mixc(SKIN, "#1b1238", .25))


# ---------- shot 2: close on her hands ----------
WL2, LIP = 1215, 985


def face_front(c, x, y, r, mood, eyes, blink=0.0):
    dark = lambda col, k=.32: mixc(col, "#1b1238", k)
    c.save()
    c.translate(x, y)
    c.scale(r, r)
    storykit._head(c, "front", SKIN, PINK, "bald", mood, eyes, blink, dark, 0, 0)
    blob(c, [(-.98, -.05), (-.9, -.65), (0, -1.12), (.9, -.65), (.98, -.05), (.6, -.4), (0, -.48), (-.6, -.4)], PINK, tex=.15)
    for i in range(5):
        a = TAU * i / 5
        circle(c, .55 + math.cos(a) * .15, -.68 + math.sin(a) * .15, .12, "#fff6ec")
    circle(c, .55, -.68, .08, "#ffd166")
    c.restore()


def hand(c, x, k, drop, side, t, shake):
    """Back of a hand gripping the edge; k = 0 gripping .. 1 open; drop slides it down."""
    y = LIP + drop
    sx = x + shake
    line(c, [(sx, y + 70), (sx + side * 150, y + 520), (sx + side * 230, y + 1100)], 118, NAVY)
    line(c, [(sx, y + 40), (sx + side * 10, y + 90)], 96, SKIN)
    blob(c, [(sx - 70, y + 10), (sx - 50, y - 26), (sx + 50, y - 26), (sx + 72, y + 10), (sx + 56, y + 76), (sx - 56, y + 76)], SKIN,
         shade=(0, .8, .35))
    for i, dx in enumerate((-48, -16, 16, 48)):         # fingers over the edge, curling up as they let go
        L = (40 + (8 if i in (1, 2) else 0)) * (1 - .6 * k)
        tip = (sx + dx * 1.08, y - 22 - L)
        line(c, [(sx + dx, y - 10), (sx + dx * 1.05, y - 22 - L * .6), tip], 30, mixc(SKIN, "#ffffff", .04))
        if k < .3:
            circle(c, tip[0], tip[1] + 4, 13, mixc(SKIN, "#f7c0a8", .35))   # white-knuckle fingertips pressing
            line(c, [(sx + dx - 9, y - 4), (sx + dx + 9, y - 4)], 3, mixc(SKIN, "#1b1238", .4))
    th = (sx - side * 78, y + 6 - 30 * (1 - k))
    line(c, [(sx - side * 52, y + 44), th], 32, SKIN)


def letting_go(c, t, T):
    go = T.at("go")
    k = seg(t, T.at("let") - .05, go + .12)
    drop = 620 * seg(t, go + .02, go + .42) ** 1.3
    shake = wob(t, .11, 4) * (1 - k)
    # soft bright background above the edge
    sky(c, [(0, "#c3b2e3"), (.3, "#efc8dc"), (.5, "#ffdcc6"), (1, "#ffdcc6")])
    with layer(c, .45):
        for i, (bx, by, br, col) in enumerate(((150, 760, 120, "#3f8f7a"), (420, 740, 90, "#ffffff"), (760, 770, 140, "#3f8f7a"),
                                               (980, 720, 80, PINK), (600, 800, 70, "#ffd23f"))):
            glow(c, bx + wob(t, 4, 6, i * .2), by, br * 1.6, col, .9)
    # deck top (foreshortened tiles), then the navy coping
    poly(c, [(-40, 830), (W + 40, 830), (W + 40, LIP), (-40, LIP)], TILE, tex=.12)
    for i in range(-6, 16):
        x = i * 110
        line(c, [(540 + (x - 540) * .7, 830), (x, LIP)], 3, "#d5c7ae", smooth=False)
    line(c, [(-40, 900), (W + 40, 900)], 3, "#d5c7ae")
    for hx in (330, 750):                               # wet handprints that stay a moment after she lets go
        a = .32 * seg(t, go + .05, go + .2)
        if a > 0:
            for dx in (-48, -16, 16, 48):
                oval(c, hx + dx * 1.08, LIP - 70, 14, 36, (0.6, .55, .5, a))
    box(c, -40, LIP - 8, W + 80, 56, NAVY, r=20, shade=(0, 1, .4))
    back_tiles(c, -40, W + 40, LIP + 48, H + 40, "#d4f1ec", 120)
    # her face between her arms, chin at the water
    lean = seg(t, go + .05, T.dur)
    face_front(c, 540 + wob(t, 2.4, 4), 1100 + 45 * lean, 118 * (1 - .3 * lean), mood=lerp(-1, .5, seg(t, go + .1, T.dur)),
               eyes="closed" if t < go - .1 else ("wide" if t < go + .25 else "open"))
    for side, hx in ((-1, 330), (1, 750)):
        hand(c, hx, k, drop, side, t, shake * side)
    wy = water(c, t, WL2, a0=.45, a1=.85, amp=1.4)
    caustics(c, t, WL2 + 60, 1700, a=.16, n=6)
    ripples_line(c, wy, -40, W + 40, w=6)
    for hx in (330, 750):                               # the splash rings
        q = (t - go - .2) / .8
        if 0 < q < 1:
            c.save()
            c.translate(hx, wy(hx) + 6)
            c.scale(1, .2)
            for d in (0, .3):
                qq = clamp(q - d)
                c.set_line_width(7)
                c.set_source_rgba(1, 1, 1, .7 * (1 - qq))
                c.arc(0, 0, 40 + 300 * qq, 0, TAU)
                c.stroke()
            c.restore()
            for i in range(7):
                a = math.radians(200 + i * 22)
                dd = 120 * q
                circle(c, hx + math.cos(a) * dd * 1.4, wy(hx) + math.sin(a) * dd - 160 * q * (1 - q) * 2, 9 * (1 - q), (1, 1, 1, .8 * (1 - q)))


# ---------- shot 3: held ----------
WL3 = 1110


def floor3(x):
    return 1880


def floating(c, t, T):
    rd, hd = T.at("ready"), T.at("hold")
    rise = seg(t, 0, rd + .2)
    cradle = seg(t, hd - .2, hd + .8)
    sky(c, [(0, "#9c8fd6"), (.3, "#f2b7c4"), (.47, "#ffd59a"), (1, "#ffd59a")])
    pool_cutaway(c, t, [(0, "#9c8fd6"), (.3, "#f2b7c4"), (.47, "#ffd59a"), (1, "#ffd59a")], sun=(860, 905), floor=floor3, wl=WL3, warm=1.0)
    # golden light reaches the deep floor now
    glow(c, 560, 1850, 560, "#ffd59a", .35 + .3 * cradle)
    # her, lying back: she settles from tilted to flat and still
    x = 610
    lean = lerp(-66, -88, rise)
    p = pose(lean=lean, head=lerp(-10, 4, rise), arm=(lerp(125, 120, rise) + wob(t, 3, 4), lerp(20, 4, rise)),
             arm2=(lerp(118, 110, rise) + wob(t, 3, 4, .4), lerp(20, 6, rise)), leg=(lerp(40, 88, rise), lerp(30, 6, rise)), leg2=(lerp(10, 92, rise), lerp(40, 14, rise)))
    breathe = wob(t, 3.0, 4)
    g = placed(x, WL3 + lerp(36, 16, rise) + breathe, 560, p, face=1, **HER)
    j = person(c, x, g, 560, p, face=1, mood=lerp(.1, 1, rise), eyes="open" if t < hd else "closed", **HER)
    cap_flower(c, j, 1)
    # the grandson paddles over to her
    kx = lerp(1200, 935, seg(t, .2, hd + .4))
    kid_floating(c, t, kx, WL3, wave=t > hd, face=-1, h=290)
    wy = water(c, t, WL3, top="#4fd0c6", bot="#1d5d86", a0=.32, a1=.72, amp=.6)
    caustics(c, t, WL3 + 60, 1700, 200, W + 80, a=.14, col="#fff3d0")
    # the water's light gathers under her like two open hands
    if cradle > 0:
        hx0, hx1 = j["head"][0] - 60, j["foot"][0] + 50
        for layer_i, (dy, wd, aa) in enumerate(((80, 30, .7), (140, 22, .45), (200, 14, .3))):
            pts = [(lerp(hx0, hx1, u), WL3 + 30 + dy * math.sin(math.pi * u) + wob(t, 2.2, 4, u)) for u in [i / 12 for i in range(13)]]
            c.save()
            c.set_operator(cairo.OPERATOR_SCREEN)
            line(c, pts, wd, rgba("#fff0c4", aa * cradle))
            c.restore()
            for u in (.25, .5, .75):
                glow(c, lerp(hx0, hx1, u), WL3 + 30 + dy * math.sin(math.pi * u), 90, "#ffe7a8", .25 * cradle)
    for i in range(3):                                  # calm wide rings around her now
        k = (t * .35 + i / 3) % 1
        c.save()
        c.translate(j["hip"][0], wy(j["hip"][0]) + 4)
        c.scale(1, .16)
        c.set_line_width(4)
        c.set_source_rgba(1, .97, .88, .45 * (1 - k))
        c.arc(0, 0, 220 + 380 * k, 0, TAU)
        c.stroke()
        c.restore()
    for i in range(9):                                  # sun glitter on the surface
        sx = 860 + (i - 4) * 34 + wob(t, 1.3, 10, i * .2)
        if abs(sx - j["hip"][0]) > 160:
            line(c, [(sx - 14, wy(sx) + 6 + i % 3 * 10), (sx + 14, wy(sx) + 6 + i % 3 * 10)], 5, (1, .96, .8, .7 + wob(t, .7, .25, i * .3)))
    ripples_line(c, wy, 200, W + 80, col=(1, .97, .9, .8))
    near_block(c, WL3, warm=1.0)


SHOTS = [Shot(clinging, sents=(0,), text="top"), Shot(letting_go, sents=(1,), text="top"), Shot(floating, sents=(2,), text="top")]
