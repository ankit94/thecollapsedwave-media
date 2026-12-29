"""You scroll past a hundred lives a day... The phone is a stream of other people's little glowing lives
flying up past his face, while his own daughter waves from a cardboard rocket across the dark room.
Shot 1: he scrolls on the couch, cards streaming out of the screen; she waves, unseen. Shot 2: close on
his cyan-lit face; on "up" his eyes lift and warm light reaches him. Shot 3: the phone lies face down,
the room glows with the paper stars she hung, and he waves back and goes to her rocket."""
from storykit import *
from story_reel import Shot
import cairocffi as _cairo

QUOTE = "You scroll past a hundred lives a day. Look up once. Your own life is waving at you."
CREDITS = "Eckhart Tolle|Thich Nhat Hanh"
MOOD = "playful"
COVER = 1.2

DAD = dict(coat="#4f6a8f", pants="#3a3446", hair="#b5522a", hairdo="short", skin="#f0c3a0", shoes="#2a2232")
KID = dict(coat="#f5c43a", pants="#b4483a", hair="#1f1418", hairdo="curly", skin="#a8714f", shoes="#2a2232")
CYAN, SUN, KRAFT, BRICK = "#7fe8ff", "#f5c43a", "#c49a6c", "#b4483a"
FLOOR = 1640
_dummy = _cairo.Context(_cairo.ImageSurface(_cairo.FORMAT_ARGB32, 4, 4))


def room(c, t, warm):
    """Back wall, window, rug and floor; warm 0 = lit only by the phone, 1 = her paper stars glowing."""
    sky(c, [(0, mixc("#2b2436", "#5c3f4e", warm)), (.55, mixc("#3d3349", "#8a5a5a", warm)), (1, mixc("#463a52", "#a06a58", warm))])
    # window, night outside
    box(c, 300, 820, 300, 330, mixc("#1d2140", "#2a2e58", warm), r=8)
    for x in (300, 450, 600):
        line(c, [(x, 820), (x, 1150)], 12, mixc("#2a2236", "#5a3a40", warm))
    for y in (820, 985, 1150):
        line(c, [(300, y), (600, y)], 12, mixc("#2a2236", "#5a3a40", warm))
    circle(c, 530, 890, 22, mixc("#8a90b8", "#e9e0c8", warm))
    poly(c, [(-40, FLOOR - 30), (W + 40, FLOOR - 30), (W + 40, H + 40), (-40, H + 40)], mixc("#2a2230", "#5a3a3a", warm), tex=.3)
    oval(c, 520, FLOOR + 120, 520, 70, mixc("#3a2e44", "#b4483a", warm * .8), tex=.25)


def rocket(c, t, x, dim, k_lit=0.0):
    """The cardboard rocket she built: a box with fins, a porthole and paper flames."""
    col = lambda q: mixc(q, "#2b2436", dim)
    flick = wob(t, .35, 10) + wob(t, .21, 6)
    for i, dx in enumerate((-60, 0, 60)):            # paper flames
        h = 90 + 30 * (i == 1) + flick * (1 if i % 2 else -1)
        poly(c, [(x + dx - 34, FLOOR - 8), (x + dx, FLOOR - 8 + h * .1 + h), (x + dx + 34, FLOOR - 8)], col(BRICK if i != 1 else SUN))
    poly(c, [(x - 120, FLOOR - 160), (x - 190, FLOOR + 4), (x - 120, FLOOR - 30)], col(BRICK), tex=.2)
    poly(c, [(x + 120, FLOOR - 160), (x + 190, FLOOR + 4), (x + 120, FLOOR - 30)], col(BRICK), tex=.2)
    box(c, x - 125, 1330, 250, FLOOR - 1330, col(KRAFT), r=10, tex=.35, shade=(1, 0, .45))
    line(c, [(x - 125, 1376), (x + 125, 1376)], 16, col(BRICK))
    circle(c, x, 1478, 52, col("#3a3046"))
    circle(c, x, 1478, 40, col(mixc("#5a6aa0", "#ffe9a8", k_lit)))
    line(c, [(x - 90, 1580), (x + 90, 1580)], 6, col("#8a6a4a"))
    for i in range(5):                                # drawn-on stars in crayon
        sx, sy = x - 85 + i * 42, 1420 + (i % 2) * 140
        if abs(sx - x) > 60 or abs(sy - 1478) > 60:
            circle(c, sx, sy, 7, col(SUN))


def kid(c, t, x, dim, wave=1.0, big=0.0):
    """Her, standing in the rocket with a paper cone hat, waving."""
    sw = wob(t, .55, 18 * wave)
    p = pose(lean=-4, head=-8 - 6 * big, arm=(136 + sw + 8 * big, -14 + .4 * sw), arm2=(-20, 30), leg=(4, 4), leg2=(-6, 4))
    k = {n: (mixc(v, "#2b2436", dim) if n in ("coat", "pants", "skin", "hair") else v) for n, v in KID.items()}
    j = person(c, x, 1480, 370, p, face=1, view="front", mood=.6 + .4 * big, eyes="closed" if (t % 2.6) < .12 else "open", **k)
    hx, hy = j["head"]
    r = j["r"]
    c.save()
    c.translate(hx, hy - r * .6)
    c.rotate(math.radians(-12 + wob(t, 1.3, 3)))
    poly(c, [(-r * .9, 0), (0, -r * 2.0), (r * .9, 0)], mixc(BRICK, "#2b2436", dim))
    circle(c, 0, -r * 2.0, r * .22, mixc(SUN, "#2b2436", dim))
    c.restore()
    return j


def card(c, x, y, s, a, kind, rot):
    """One little glowing post: someone else's life."""
    if a <= 0:
        return
    with layer(c, a):
        c.translate(x, y)
        c.rotate(math.radians(rot))
        box(c, -s * .5, -s * .62, s, s * 1.24, "#dff8ff", r=s * .1)
        box(c, -s * .42, -s * .52, s * .84, s * .72, ["#79c7e8", "#f2a0b8", "#a8e6c8", "#ffd27a"][kind % 4], r=s * .06)
        if kind % 4 == 0:   # a sunset
            circle(c, 0, -s * .1, s * .18, "#fff3c8")
        elif kind % 4 == 1:  # a cake
            box(c, -s * .22, -s * .2, s * .44, s * .26, "#ffffff", r=s * .04)
            line(c, [(0, -s * .2), (0, -s * .34)], s * .04, "#ff6a5a")
        elif kind % 4 == 2:  # someone dancing
            circle(c, 0, -s * .34, s * .08, "#2b2436")
            line(c, [(0, -s * .26), (0, -s * .02)], s * .06, "#2b2436")
            line(c, [(-s * .2, -s * .34), (0, -s * .2), (s * .2, -s * .3)], s * .05, "#2b2436")
        else:               # a beach
            poly(c, [(-s * .42, s * .2), (-s * .42, 0), (s * .42, -s * .06), (s * .42, s * .2)], "#f7e2a8")
        for i in range(2):
            line(c, [(-s * .36, s * .32 + i * s * .12), (s * (.3 - .3 * i), s * .32 + i * s * .12)], s * .05, "#9ab8c8")


def scroll_cards(c, t, px, py, speed=1.0, fade=1.0, top=720, spread=(-1, .15), lean=-120):
    r = random.Random(3)
    for i in range(26):
        ph = (t * .55 * speed + i / 26) % 1
        x = px + r.uniform(-40, 20) + (r.uniform(*spread) * 300 + lean) * ph
        y = py - 40 - ph * (py - top)
        a = fade * clamp(ph / .1) * clamp((1 - ph) / .35)
        card(c, x, y, 70 + 50 * ph, a * .95, i, r.uniform(-20, 20) + 40 * ph * r.choice((-1, 1)))


def couch(c, x0, x1, warm):
    col = mixc("#4a4560", "#7a5a6a", warm)
    box(c, x0, 1190, x1 - x0, 300, mixc(col, "#1b1238", .15), r=40, tex=.3)
    box(c, x0 - 10, 1450, x1 - x0 + 20, 130, col, r=24, tex=.3, shade=(0, 1, .35))
    for x in (x0 - 30, x1 - 50):
        box(c, x, 1330, 80, 250, mixc(col, "#ffffff", .05), r=34, tex=.3)
    for x in (x0 + 10, x1 - 10):
        line(c, [(x, 1580), (x, FLOOR - 6)], 16, "#1f1828")


def scrolling(c, t, T):
    room(c, t, 0)
    glow(c, 205, 1200, 300, "#ffd98a", .22)
    kid(c, t, 205, .3, wave=1.0)
    rocket(c, t, 210, .45)
    couch(c, 440, 990, 0)
    # him, slumped, head down into the phone
    thumb = (t * 2.2) % 1
    p = pose(lean=14, head=30, arm=(46, 74), arm2=(50, 70), leg=(84, 82), leg2=(80, 76), seat=.175)
    j = person(c, 720, FLOOR, 520, p, face=-1, mood=-.15, eyes="down", blink=0, **DAD)
    hx, hy = (j["hand"][0] + j["hand2"][0]) / 2 - 8, (j["hand"][1] + j["hand2"][1]) / 2 - 18
    glow(c, hx - 10, hy - 40, 420, CYAN, .55 + wob(t, .7, .05))
    c.save()
    c.translate(hx, hy)
    c.rotate(math.radians(-28))
    box(c, -30, -52, 60, 104, "#1a1824", r=10)
    box(c, -24, -44, 48, 88, "#bff4ff", r=6)
    c.restore()
    circle(c, j["hand"][0], j["hand"][1] - 6 * math.sin(TAU * thumb), 16, DAD["skin"])
    scroll_cards(c, t, hx - 70, hy - 50, 1.3)


def close_face(c, t, T):
    tu = T.at("up")
    up = seg(t, tu - .15, tu + .45)
    warm = seg(t, tu, tu + 1.0)
    sky(c, [(0, mixc("#2b2436", "#4a3448", warm)), (.6, mixc("#352c42", "#6a4450", warm)), (1, "#3a2e46")])
    glow(c, 60, 1150, 900, SUN, .55 * warm)        # her light, from across the room
    h = 1900
    p = mixpose(pose(lean=14, head=34), pose(lean=4, head=-6), up)
    j0 = person(_dummy, 0, 0, h, p, face=-1)
    with layer(c):
        c.translate(600 - j0["head"][0] - 30 * up, 1120 - j0["head"][1] + 60 * (1 - up))
        person(c, 0, 0, h, p, face=-1, mood=lerp(-.2, .7, warm), eyes="down" if up < .5 else ("wide" if warm < .7 else "open"),
               blink=1 if abs(t - (tu + 1.5)) < .07 else 0, arms="none", **DAD)
    # the phone, lighting him from below, drops away as he looks up
    drop = seg(t, tu, tu + .7)
    px, py = 470, 1640 + 420 * drop
    glow(c, px, py - 160, 700, CYAN, .6 * (1 - drop * .8))
    c.save()
    c.translate(px, py)
    c.rotate(math.radians(-22 + 30 * drop))
    box(c, -110, -190, 220, 380, "#1a1824", r=30)
    box(c, -94, -170, 188, 340, mixc("#bff4ff", "#3a4a60", drop), r=20)
    c.restore()
    line(c, [(px + 260, py + 420), (px + 120, py + 60)], 130, mixc(DAD["coat"], "#2b2436", .2))
    circle(c, px + 110, py + 40, 62, DAD["skin"])
    scroll_cards(c, t, px - 140, py - 200, .9, 1 - up, top=800, spread=(-1, 0), lean=-150)
    # warm light catching his eye
    if warm > 0:
        glow(c, 240, 1100, 260, "#ffe6a8", .4 * warm)


def waving(c, t, T):
    tw, ty = T.at("waving"), T.at("you")
    warm = seg(t, 0, 1.2)
    room(c, t, .55 + .45 * warm)
    # her paper stars, hung on threads, switching on one by one
    r = random.Random(8)
    for i in range(9):
        x = 90 + i * 112 + r.uniform(-20, 20)
        y = 800 + r.uniform(0, 230)
        sw = wob(t, 2.4 + i * .2, 6, i * .3)
        line(c, [(x, 690), (x + sw, y)], 3, (1, .9, .75, .5))
        on = pop(t, .1 + i * .12, .4)
        c.save()
        c.translate(x + sw, y + 30)
        c.rotate(math.radians(sw * 2))
        s = 34 * max(on, .4)
        poly(c, [(s * math.cos(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else .45),
                  s * math.sin(math.radians(-90 + k * 36)) * (1 if k % 2 == 0 else .45)) for k in range(10)],
             mixc("#7a6a5a", SUN, on))
        c.restore()
        if on > .2:
            glow(c, x + sw, y + 30, 140, "#ffd98a", .45 * clamp(on))
    # the phone, face down and dark on the couch
    couch(c, 440, 990, 1)
    box(c, 840, 1424, 100, 24, "#1a1824", r=8)
    big = seg(t, tw - .3, tw + .2)
    kid(c, t, 205, 0, wave=.6 + .9 * big, big=big)
    rocket(c, t, 210, 0, 1)
    glow(c, 210, 1460, 260, "#ffe9a8", .4)
    # he gets up and goes to her, waving back on "you"
    s_up = seg(t, .2, 1.1)
    go = seg(t, 1.0, ty + .4)
    back = seg(t, ty - .35, ty + .15)
    x = lerp(700, 470, go)
    step = t * 1.1
    sitp = pose(lean=18, head=26, arm=(26, 112), arm2=(30, 106), leg=(84, 82), leg2=(80, 76), seat=.175)
    p = mixpose(sitp, walk(step) if 0 < go < 1 else pose(), s_up)
    if back > 0:
        p = mixpose(p, pose(lean=-2, head=-10, arm=(-6, 14), arm2=(156 + wob(t, .5, 22), 14)), back)
    person(c, x, FLOOR, 520, p, face=-1, mood=lerp(.2, 1, s_up), eyes="open", blink=1 if (t % 3.1) < .1 else 0, **DAD)


SHOTS = [Shot(scrolling, sents=(0,)), Shot(close_face, sents=(1,)), Shot(waving, sents=(2,))]
