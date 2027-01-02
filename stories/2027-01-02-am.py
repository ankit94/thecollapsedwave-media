"""You hold the umbrella over everyone else. The umbrella IS the care she gives: held out at arm's length over her dad
and her son at a rainy bus stop, tilted so the rain falls on her. 1: wide, cold blue rain, she is soaked, they are dry.
2: closer on her, shivering; on "wet" water drips from her chin and her breath steams. 3: she steps under and sits;
her dad takes the handle and holds it over all three, and warm evening sun breaks through the rain."""
from cine import *
from story_reel import Shot

QUOTE = "You hold the umbrella over everyone else. You’re the only one soaking wet. Step under it too."
CREDITS = "Eckhart Tolle|Pema Chödrön"
MOOD = "tender"
COVER = 1.0

RED, STEEL = "#c8323c", "#2a2228"
HER = dict(coat="#6f7d3c", pants="#3b3f58", skin="#b07850", hair="#24161a", hairdo="long", shoes="#2a2026", coat_len=.09)
WET = dict(HER, coat=mixc("#6f7d3c", "#182030", .30), pants=mixc("#3b3f58", "#101624", .3))
GRAMPS = dict(coat="#cdb68c", pants="#4a4656", skin="#a8704c", hair="#ebe6dc", hairdo="fringe", beard="#ebe6dc", shoes="#3a2a26", build=1.08)
BOY = dict(coat="#4f9fd0", pants="#34405a", skin="#b07850", hair="#24161a", hairdo="curly", shoes="#efe9e0", build=.95)
GY, SLANT = 1560, -0.13
HH, GH, BH = 720, 660, 400


def W2(c, x, y):
    return c.user_to_device(x, y)


# ---------- the street ----------
def street(c, t, warm=0.0):
    sky(c, [(0, mixc("#34425a", "#6b5a7c", warm)), (.22, mixc("#4f6078", "#c98f84", warm)), (.36, mixc("#74839a", "#f4bd8e", warm)),
            (1, mixc("#74839a", "#f4bd8e", warm))])
    if warm > 0:
        with layer(c, warm):
            sun_disc(c, 170, 760, 56, "#fff6e2", "#ffc98e", .7)
    clouds(c, t, 0, 720, mixc("#8d99ac", "#f7d2ae", warm), mixc("#3a465c", "#8a607c", warm), .88 - .4 * warm, .85, seed=3, speed=16)
    r = random.Random(11)
    with solid(c, rim=.25, haze=(mixc("#74839a", "#eab08e", warm), .42)) as g:
        x = -40
        while x < W + 40:
            w, top = r.uniform(120, 200), r.uniform(690, 800)
            col = mixc(mixc("#46516a", "#6c5266", warm), "#10141e", r.uniform(0, .2))
            box(g, x, top, w, 1290 - top, col, 3, tex=.2)
            for wy in range(int(top) + 34, 1230, 58):
                for wx in range(int(x) + 20, int(x + w) - 30, 42):
                    lit = r.random() < .42
                    box(g, wx, wy, 20, 30, mixc("#ffcf84", "#ffe6b0", r.random()) if lit else mixc(col, "#0c1018", .35), 2)
            x += w + r.uniform(6, 22)
    # road, wet, with passing car lights
    box(c, -60, 1270, W + 120, 170, mixc("#262e3c", "#3c3040", warm), tex=.2)
    for i in range(18):
        x = (i * 71 + 30) % (W + 40)
        line(c, [(x, 1280), (x + 4, 1420)], 10, (*rgba(mixc("#ffcf84", "#ffd9a8", warm))[:3], .10 + .06 * (i % 3)))
    for i in range(4):
        d = 1 if i % 2 else -1
        x = (t * 300 * d + i * 420) % (W + 700) - 350
        glow(c, x, 1322 + (i % 2) * 36, 80, "#fff0c8" if d > 0 else "#ff5a4e", .55)
        glow(c, x + 90 * d, 1322 + (i % 2) * 36, 60, "#fff0c8" if d > 0 else "#ff5a4e", .4)
    box(c, -60, 1432, W + 120, 26, mixc("#8e98a8", "#e0b89a", warm), 3, tex=.2)          # curb
    box(c, -60, 1456, W + 120, H, mixc("#4e5a6c", "#7a6270", warm), tex=.25)              # pavement
    for k in range(1, 9):
        y = 1456 + 12 * k ** 1.55
        line(c, [(-60, y), (W + 60, y)], 3, (*rgba("#1a2030")[:3], .22))
    for k in range(-6, 8):
        line(c, [(540 + k * 120, 1458), (540 + k * 260, H + 40)], 3, (*rgba("#1a2030")[:3], .18))
    for x, y, rx in ((190, 1700, 210), (760, 1790, 240), (980, 1640, 120)):              # puddles
        oval(c, x, y, rx, rx * .16, (*rgba(mixc("#9fb0c8", "#ffc890", warm))[:3], .30 + .2 * warm))
    # bus stop sign and street lamp
    with solid(c, rim=.6, shadow=(-14, 8, 10, .3), reflect=(GY + 2, .22)) as g:
        line(g, [(112, GY), (112, 930)], 16, "#59606e")
        circle(g, 112, 900, 58, "#e6e2d8")
        circle(g, 112, 900, 46, "#2f6f8f")
        box(g, 84, 880, 56, 34, "#e6e2d8", 8)
        for q in (94, 130):
            circle(g, q, 916, 7, "#2f6f8f")
        line(g, [(1000, GY), (1000, 820)], 22, "#3f4656")
        line(g, [(1000, 830), (1000, 790), (960, 772)], 12, "#3f4656")
        oval(g, 950, 776, 34, 14, "#2c3240")
    glow(c, 948, 792, 240, mixc("#d6e6ff", "#ffd79c", warm), .45)


def puddle_rain(c, t, spots, a=.8):
    for i, (x, y) in enumerate(spots):
        ring(c, x, y, (t * .9 + i * .37) % 1.2, 70, "#ffffff", a, 2, .2)


def rainfall(c, t, dry=(), a=.45, top=620, n=170):
    """Rain everywhere except under the umbrella; fades out above `top` so the words stay clear."""
    c.save()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    c.rectangle(-400, -400, W + 800, H + 800)
    for pts in dry:
        c.move_to(*pts[0])
        for p in pts[1:]:
            c.line_to(*p)
        c.close_path()
    c.clip()
    c.set_fill_rule(cairo.FILL_RULE_WINDING)
    c.push_group()
    rain(c, t, n, a, SLANT, 1900, col="#dfe8f4")
    rain(c, t + .37, n // 2, a * .7, SLANT, 1500, seed=9, col="#ffffff")
    pat = c.pop_group()
    m = cairo.LinearGradient(0, top, 0, top + 200)
    m.add_color_stop_rgba(0, 0, 0, 0, 0)
    m.add_color_stop_rgba(1, 0, 0, 0, 1)
    c.set_source(pat)
    c.mask(m)
    c.restore()


# ---------- props ----------
def umbrella(c, hx, hy, ang, t, L=270, R=300):
    """Handle in the hand at (hx, hy), shaft leaning ang degrees right. Returns rim ends and apex in the same coordinates."""
    a = math.radians(ang)
    wp = lambda lx, ly: (hx + lx * math.cos(a) - ly * math.sin(a), hy + lx * math.sin(a) + ly * math.cos(a))
    with layer(c):
        c.translate(hx, hy)
        c.rotate(a)
        line(c, [(0, 0), (0, 26), (-18, 44), (-34, 30)], 11, "#3a2a26")
        line(c, [(0, 4), (0, -L - R * .62)], 9, STEEL)
        oval(c, 0, -L + 4, R * .98, 30, mixc(RED, "#2a0a14", .45))
        pts = [(-R, -L)]
        for i in range(1, 8):
            u = -1 + i * 2 / 8
            pts.append((u * R * .96, -L - R * (.10 + .50 * (1 - u * u) ** .7)))
        pts += [(R, -L)]
        for i in range(7, 0, -1):
            u = -1 + i * 2 / 8
            pts.append((u * R, -L - 20))
            pts.append(((u - .125) * R, -L + 4))
        blob(c, pts, RED, .25)
        for i in range(9):
            u = -1 + i * 2 / 8
            line(c, [(0, -L - R * .6), (u * R * .55, -L - R * .50 * (1 - (u * .55) ** 2) ** .7), (u * R, -L)], 3, (*rgba("#6a1420")[:3], .5))
        line(c, [(0, -L - R * .6), (0, -L - R * .6 - 30)], 8, STEEL)
    r = random.Random(4)
    for i in range(12):                                   # rain bouncing off the top
        u = r.uniform(-.9, .9)
        k = (t * 2.4 + i / 12) % 1
        x, y = wp(u * R * .95, -L - R * .6 * (1 - u * u) ** .7 - 6)
        circle(c, x + (u * 30 + r.uniform(-14, 14)) * k, y - 34 * math.sin(math.pi * k), 4 * (1 - k * .5), (1, 1, 1, .75 * (1 - k)))
    return wp(-R, -L), wp(R, -L), wp(0, -L - R * .6)


def dry_zone(lft, rgt, ground=GY + 40):
    """The patch the umbrella keeps dry: from its rim down to the ground, along the slant of the rain."""
    d = lambda p: (p[0] - SLANT * (ground - p[1]), ground)
    return [lft, rgt, d(rgt), d(lft)]


def drips(c, pts, t, a=.9, fall=240):
    for i, (x, y) in enumerate(pts):
        k = (t * 1.3 + i * .29) % 1
        oval(c, x, y + fall * k * k, 4.5, 7.5, (.9, .95, 1, a * (1 - k)))


def bench(c, x0, x1, seat):
    box(c, x0, seat, x1 - x0, 18, "#7a5a44", 4, tex=.3)
    for y in (seat - 130, seat - 80):
        box(c, x0 + 6, y, x1 - x0 - 12, 30, "#8a6a50", 5, tex=.3)
    for x in (x0 + 24, x1 - 40):
        box(c, x, seat + 14, 18, GY - seat - 14, "#3a3440", 3)
        box(c, x, seat - 150, 14, 150, "#3a3440", 3)


def gramps_and_boy(c, t, reach=0.0, warm=0.0, cheer=0.0):
    """reach 0 holding his tea .. 1 arm up holding the umbrella. Returns his joints."""
    seat = GY - 138
    contact(c, 650, GY + 6, 250, 22, .45)
    with solid(c, rim=.55, shadow=(-20, 10, 14, .35), reflect=(GY + 2, .2)) as g:
        bench(g, 390, 830, seat)
    sip = wob(t, 3.2, 1)
    tea = pose(lean=6, head=4 + 3 * sip, arm=(48, 86), arm2=(54, 80), leg=(84, 82), leg2=(80, 76), seat=.175)
    up = pose(lean=2, head=-8, arm=(48, 86), arm2=(172, 4), leg=(84, 82), leg2=(80, 76), seat=.175)
    with solid(c, rim=.8, rimw=8, shadow=(-26, 12, 18, .35), reflect=(GY + 2, .2)) as g:
        j = person(g, 690, GY, GH, mixpose(tea, up, reach), face=-1, mood=.55 + .4 * reach, hands="fist",
                   blink=1 if 2.2 < t % 3.7 < 2.35 else 0, **GRAMPS)
        hx, hy = j["hand"]
        mug(g, hx - 6, hy - 10, 34, "#e9e2d4", t, 1)
    bob = abs(wob(t, .9, 12))
    bp = mixpose(pose(lean=-4, head=-18, arm=(30 + wob(t, 1.8, 20), 20), arm2=(-20, 16), leg=(6, 4), leg2=(-8, 4)),
                 pose(lean=-6, head=-22, arm=(160 + wob(t, .5, 12), 10), arm2=(-150, -10), leg=(6, 4), leg2=(-8, 4)), cheer)
    contact(c, 860, GY + 4, 70, 12, .5)
    with solid(c, rim=.8, rimw=7, shadow=(-18, 8, 12, .35), reflect=(GY + 2, .2)) as g:
        person(g, 860, GY - bob * (.3 + cheer), BH, bp, face=-1, mood=.8 + .2 * cheer, hands="open",
               blink=1 if 1.1 < t % 2.9 < 1.24 else 0, **BOY)
    return j


def her(c, t, x, p, wet=1.0, mood=-.5, eyes="open", blink=0.0):
    contact(c, x, GY + 4, 110, 16, .5)
    d = dict(WET if wet > .5 else HER)
    with solid(c, rim=.9, rimw=9, shadow=(-28, 12, 18, .4), reflect=(GY + 2, .22)) as g:
        j = person(g, x, GY, HH, p, face=1, mood=mood, eyes=eyes, blink=blink, hands="fist", **d)
    if wet > 0:
        hx, hy = j["head"]
        r = j["r"]
        drips(c, [(hx - r * .9, hy + r * 1.4), (hx + r * .55, hy + r * .95), (hx - r * .4, hy + r * 2.2), j["elbow"], (j["hand2"][0], j["hand2"][1] + 10)],
              t, .9 * wet)
        rr = random.Random(2)
        for i in range(6):                                # rain hitting her head and shoulders
            k = (t * 2.6 + i / 6) % 1
            x0, y0 = hx + rr.uniform(-.9, .9) * r, hy - r * .95 + rr.uniform(0, .3) * r
            circle(c, x0 + rr.uniform(-20, 20) * k, y0 - 26 * math.sin(math.pi * k), 4, (1, 1, 1, .8 * (1 - k) * wet))
    return j


# ---------- shots ----------
def scene(c, t, gust=0.0, zoom=(1.0, 1.045), focus=(540, 1000), T=None, droop=0.0):
    """Shots 1 and 2: she holds the umbrella out over them and takes the rain."""
    z = lerp(zoom[0], zoom[1], seg(t, 0, T.dur))
    cam(c, focus[0], focus[1], z)
    c.translate(focus[0] - W / 2, focus[1] - H / 2)
    light(.62, -.75, "#d8e4f4", "#1a2234")
    street(c, t)
    puddle_rain(c, t, [(140, 1690), (260, 1720), (380, 1660), (120, 1800), (330, 1850), (70, 1600), (960, 1400), (220, 1350), (640, 1380)])
    gramps_and_boy(c, t)
    sh = wob(t, .09, 2.5 + 3 * gust)
    p = pose(lean=3 + 3 * droop, head=8 + 14 * droop, arm=(100 + wob(t, .13, 1.5 + 2 * gust), 2), arm2=(34, 112), leg=(4, 4), leg2=(-6, 4))
    j = her(c, t, 250 + sh, p, 1, -.45 - .4 * droop, "down" if droop > .5 else "open", 1 if 1.6 < t % 3.3 < 1.75 else 0)
    hx, hy = j["hand"]
    lft, rgt, top = umbrella(c, hx, hy, 34 + wob(t, .13, .8 + gust), t, 270, 285)
    drips(c, [(rgt[0] - i * 60, rgt[1] - i * 26) for i in range(5)], t * 1.4, .8, 180)
    # near the lens: wet leaves, out of focus
    with solid(c, rim=.5, blur=8) as g:
        for i in range(8):
            s = -1 if i < 4 else 1
            bx = -30 if s < 0 else W + 30
            a = math.radians((-40 - i * 12) if s < 0 else (-140 + (i - 4) * 12)) + math.radians(wob(t, 3, 2, i * .3))
            tube(g, [(bx, H + 20), (bx + math.cos(a) * 150, H - 90 + math.sin(a) * 120), (bx + math.cos(a) * 280, H - 110 + math.sin(a) * 230)], [20, 50, 8], "#2e4a44")
    return j, lft, rgt, top, z


def hold(c, t, T):
    j, lft, rgt, top, z = scene(c, t, T=T)
    rainfall(c, t, [dry_zone(lft, rgt)], .5)


def soaked(c, t, T):
    tw = T.at("wet")
    droop = seg(t, tw - .5, tw + .1)
    gust = seg(t, tw - .4, tw) * (1 - seg(t, tw + .8, tw + 1.6))
    j, lft, rgt, top, z = scene(c, t, gust, (1.42, 1.49), (440, 900), T, droop)
    rainfall(c, t, [dry_zone(lft, rgt)], .5 + .2 * gust, top=640)
    hx, hy = j["head"]
    r = j["r"]
    k = seg(t, tw, tw + .7)                              # the big drop from her chin
    if 0 < k < 1:
        oval(c, hx + r * .55, hy + r * 1.0 + 300 * k * k, 7, 11, (.92, .96, 1, .95))
    for i in range(3):                                   # breath in the cold air
        b = (t * .55 + i / 3) % 1
        glow(c, hx + r * (1.3 + 1.4 * b), hy + r * (.4 - .5 * b), 24 + 60 * b, "#e8eef8", .22 * (1 - b))


def together(c, t, T):
    tu = T.at("under")
    tt = T.at("too")
    walk_k = seg(t, 0, tu)
    sitk = seg(t, tu - .05, tu + .6)
    take = seg(t, tu + .05, tu + .55)
    warm = seg(t, tu, tu + 1.8)
    z = 1.02 + .04 * seg(t, 0, T.dur)
    cam(c, 580, 1000, z)
    c.translate(580 - W / 2, 1000 - H / 2)
    light(lerp(.62, -.75, warm), lerp(-.75, -.55, warm), mixc("#d8e4f4", "#ffd9a2", warm), mixc("#1a2234", "#3a2840", warm))
    street(c, t, warm)
    puddle_rain(c, t, [(140, 1690), (260, 1720), (380, 1660), (120, 1800), (330, 1850), (70, 1600), (960, 1400), (220, 1350)], .8 * (1 - .8 * warm))
    jg = gramps_and_boy(c, t, take, warm, seg(t, tt - .2, tt + .3))
    x = lerp(250, 415, walk_k) if sitk < 1 else 415
    wk = walk(t * .9, .2)
    stand = pose(lean=3, head=6, arm=(96, 2), arm2=(34, 112), leg=wk["leg"], leg2=wk["leg2"])
    sit = pose(lean=5, head=-6, arm=(22, 58), arm2=(26, 54), leg=(84, 82), leg2=(80, 76), seat=.175)
    p = mixpose(stand, sit, sitk)
    if walk_k >= 1:
        p["leg"], p["leg2"] = mixpose(pose(leg=(4, 4), leg2=(-6, 4)), sit, sitk)["leg"], mixpose(pose(leg=(4, 4), leg2=(-6, 4)), sit, sitk)["leg2"]
    wet = 1 - seg(t, tu + .3, tu + 1.6)
    j = her(c, t, x, p, wet, lerp(-.3, 1, seg(t, tu, tu + .8)), "closed" if tu + .5 < t < tu + 1.3 else "open")
    if take < 1:
        hx, hy = j["hand"]
    else:
        hx, hy = jg["hand2"]
    if 0 < take < 1:
        hx, hy = lerp(j["hand"][0], jg["hand2"][0], take), lerp(j["hand"][1], jg["hand2"][1], take)
    hy -= 40 * take
    ang = lerp(34, 0, max(walk_k * .6, take))
    lft, rgt, top = umbrella(c, hx, hy, ang, t, lerp(270, 170, take), lerp(285, 320, take))
    drips(c, [(rgt[0] - i * 60, rgt[1] - i * 20 * (1 - take)) for i in range(4)], t * 1.4, .8 * (1 - .6 * warm), 180)
    if warm > 0:
        shafts(c, t, 640, -300, 500, "#ffe2b0", .28 * warm, n=4)
        motes(c, t, 30, "#ffe8c0", .5 * warm, 700, 1700, 8)
    with solid(c, rim=.5, blur=8) as g:
        for i in range(8):
            s = -1 if i < 4 else 1
            bx = -30 if s < 0 else W + 30
            a = math.radians((-40 - i * 12) if s < 0 else (-140 + (i - 4) * 12)) + math.radians(wob(t, 3, 2, i * .3))
            tube(g, [(bx, H + 20), (bx + math.cos(a) * 150, H - 90 + math.sin(a) * 120), (bx + math.cos(a) * 280, H - 110 + math.sin(a) * 230)], [20, 50, 8],
                 mixc("#2e4a44", "#5a6a3a", warm))
    rainfall(c, t, [dry_zone(lft, rgt)], .42 * (1 - .75 * warm), n=int(170 - 90 * warm))


SHOTS = [Shot(hold, sents=(0,), text="top"), Shot(soaked, sents=(1,), text=300), Shot(together, sents=(2,), text="top")]
