"""You each built half the bridge, then waited... Two old friends sit on the ends of their own half-bridges,
each clutching the last plank, glancing at each other in turns. Shot 2: close on the gap while days, nights,
autumn and winter pass over them; snow piles on their heads, the gap stays. Shot 3: he lays his plank across
on "plank", his friend lays his too, they meet in the middle and the bridge's lanterns light up."""
from storykit import *
from story_reel import Shot

QUOTE = "You each built half the bridge, then waited. Waiting never closed a gap. Lay the last plank yourself."
CREDITS = "Pema Chödrön|Thich Nhat Hanh"
MOOD = "tender"
COVER = 1.0

DECK = 1180                       # top of the deck
GL, GR = 430, 650                 # the gap
H_M = 330                         # height of the men
SITDROP = .262 * H_M              # hip above the "ground" in the sitting pose
A = dict(coat="#5f86d4", pants="#3a3d5a", hair="#c9c3c8", hairdo="short", skin="#e6b893", shoes="#2a2230")
B = dict(coat="#b0446c", pants="#4a3a3e", hair="#e8e2dc", hairdo="bald", skin="#7b4b34", shoes="#2a2230", scarf="#e8c46a")
SIT = pose(lean=4, head=20, arm=(52, 44), arm2=(58, 40), leg=(84, 82), leg2=(80, 76))
POSTS_L = [330, 220, 110, 0]
POSTS_R = [1080 - x for x in POSTS_L]
WOOD, WOOD_D = "#9a6440", "#6a4230"


def sky_day(c, k=0.0):
    sky(c, [(0, mixc("#f1d3c4", "#f3b68f", k)), (.42, mixc("#f6e6da", "#f8cf9e", k)), (.62, mixc("#d9e8dc", "#f6d9a8", k)), (1, "#cfe3d6")])


def plank(c, x, y, ang, L=250, col="#c28a5a"):
    """A board whose near end is at (x, y); ang in degrees, 0 = pointing right, -90 = up."""
    c.save()
    c.translate(x, y)
    c.rotate(math.radians(ang))
    box(c, 0, -15, L, 30, col, r=5, tex=.25, shade=(0, 1, .35))
    line(c, [(14, -3), (L * .45, 2), (L - 16, -2)], 3, mixc(col, "#3a2018", .35))
    c.restore()


def lantern(c, x, y, on, t, i):
    line(c, [(x, y), (x, y + 18)], 4, "#3a2830")
    box(c, x - 15, y + 18, 30, 40, mixc("#4a4058", "#ffe2a0", on), r=6)
    box(c, x - 19, y + 14, 38, 8, "#3a2830", r=3)
    if on > 0:
        glow(c, x, y + 38, 150 * (1 + wob(t, 1.1, .05, i)), "#ffc870", .75 * on)
        glow(c, x, y + 38, 40, "#fff3d0", .8 * on)


def duck(c, x, y, s, t, col="#f6efe2"):
    bob = wob(t, 1.3, s * .06)
    blob(c, [(x - s, y + bob), (x - s * .7, y - s * .45 + bob), (x + s * .3, y - s * .4 + bob), (x + s * .7, y + bob), (x, y + s * .2 + bob)], col)
    circle(c, x + s * .55, y - s * .7 + bob, s * .3, mixc(col, "#4f8a6e", .55))
    poly(c, [(x + s * .8, y - s * .72 + bob), (x + s * 1.15, y - s * .62 + bob), (x + s * .8, y - s * .58 + bob)], "#e79a3c")
    line(c, [(x - s * 1.2, y + s * .3), (x - s * 2.2, y + s * .28)], 3, (1, 1, 1, .45))


def world(c, t, lit=None, snowk=0.0, night=0.0, ice=0.0, warm=0.0, people=None):
    """The river, the two banks, the two half-bridges. lit(i, side) -> 0..1 per lantern."""
    # far hills and the two homes
    hill(c, 1060, 40, 4, mixc(mixc("#a9cbbd", "#d9a98c", warm), "#3a4a6a", night * .6), tex=.2)
    f2 = hill(c, 1130, 30, 9, mixc(mixc("#86b3a2", "#b98a78", warm), "#2f3d5c", night * .6), tex=.25)
    for x, s in ((150, 3), (300, 7), (790, 5), (960, 2)):
        tree(c, x, f2(x) + 10, 150, mixc(mixc("#5f9278", "#8f6a5a", warm), "#26334f", night * .6), "#4a3a40", sway=wob(t, 3, .3, x), seed=s,
             bare=snowk > .5)
    # river
    wcol = mixc(mixc("#5ea595", "#7a9e98", warm), "#24365a", night * .6)
    box(c, -20, 1430, W + 40, 1000, wcol, tex=.12)
    box(c, -20, 1430, W + 40, 40, mixc(wcol, "#ffffff", .18))
    for i in range(16):
        x = (i * 151 + t * 60 * (1 + i % 3 * .4)) % (W + 200) - 100
        y = 1500 + (i * 67) % 400
        line(c, [(x, y), (x + 60 + i % 4 * 20, y)], 4, (1, 1, 1, .28 * (1 - ice)))
    if ice > 0:
        box(c, -20, 1430, W + 40, 1000, (.9, .95, 1, .75 * ice))
    if warm > 0:                                       # the sun's path on the water
        for i in range(9):
            y = 1470 + i * 50
            line(c, [(540 - 30 - i * 14, y), (540 + 30 + i * 14, y)], 6, (1, .85, .6, .5 * warm * (1 - i / 10)))
    # banks
    bank = mixc("#7a5240", "#3a3048", night * .5)
    blob(c, [(-80, DECK + 30), (170, DECK + 30), (230, 1330), (300, 1450), (-80, 1500)], bank, tex=.3, k=.6)
    blob(c, [(W + 80, DECK + 30), (910, DECK + 30), (850, 1330), (780, 1450), (W + 80, 1500)], bank, tex=.3, k=.6)
    gcol = mixc("#5f8f6a", "#e9eef4", snowk)
    for x0, x1 in ((-60, 200), (880, 1140)):
        for i in range(8):
            x = x0 + (x1 - x0) * i / 8 + 10
            for d in (-6, 0, 7):
                line(c, [(x + d, DECK + 34), (x + d * 1.6 + wob(t, 3, 4, i), DECK + 6)], 5, gcol)
    # piers
    for x in (330, 750):
        box(c, x - 20, DECK + 30, 40, 1440 - DECK, mixc(WOOD_D, "#2a2438", night * .5), tex=.3)
        box(c, x - 28, 1420, 56, 30, mixc("#5a3a2c", "#2a2438", night * .5), r=6)
        line(c, [(x - 20, DECK + 40), (x - 140, DECK + 150)] if x < 540 else [(x + 20, DECK + 40), (x + 140, DECK + 150)], 14, mixc(WOOD_D, "#2a2438", night * .5))
    # the rail behind, posts, lanterns
    rail = mixc(WOOD_D, "#2a2438", night * .5)
    for posts, x0, x1 in ((POSTS_L, -40, GL - 8), (POSTS_R, GR + 8, W + 40)):
        line(c, [(x0, DECK - 118), (x1, DECK - 118)], 9, rail, smooth=False)
        line(c, [(x0, DECK - 62), (x1, DECK - 62)], 6, rail, smooth=False)
        for x in posts:
            line(c, [(x, DECK), (x, DECK - 130)], 10, rail, smooth=False)
    for side, posts in ((0, POSTS_L), (1, POSTS_R)):
        for i, x in enumerate(posts):
            lantern(c, x, DECK - 130, lit(i, side) if lit else 0, t, i + side * 5)
    # deck
    for x0, x1 in ((-40, GL), (GR, W + 40)):
        dc = mixc(WOOD, "#3a3048", night * .45)
        box(c, x0, DECK, x1 - x0, 34, dc, tex=.3)
        for x in range(int(x0), int(x1), 46):
            line(c, [(x, DECK + 3), (x, DECK + 31)], 3, mixc(dc, "#2a1810", .35), smooth=False)
        if snowk > 0:
            blob(c, [(x0, DECK + 4), (x0, DECK - 14 * snowk), ((x0 + x1) / 2, DECK - 18 * snowk), (x1 - 4, DECK - 12 * snowk), (x1, DECK + 4)], "#f4f7fb", k=.4)
    if snowk > .3:                                     # icicles under the two ends
        for xe, s in ((GL, -1), (GR, 1)):
            for i in range(5):
                x = xe + s * (8 + i * 22)
                L = (16 + (i * 37) % 30) * clamp((snowk - .3) / .7)
                poly(c, [(x - 6, DECK + 34), (x + 6, DECK + 34), (x, DECK + 34 + L)], (.92, .97, 1, .9))
    if people:
        people()


def seated(c, t, x, face, look, kit, snowk=0.0, breath=0.0, mood=-.5):
    """A man sitting on the end of his half, holding his plank upright. look 0 down .. 1 at his friend."""
    p = dict(SIT)
    p["head"] = lerp(24, -4, look) + wob(t, 3.1, 1.5, x)
    p["lean"] = lerp(8, 2, look) + wob(t, 3.6, 1.2, x)
    blink = 1 if (t + x * .003) % 3.3 < .13 else 0
    eyes = "open" if look > .5 else "down"
    j = person(c, x, DECK + SITDROP, H_M, p, face=face, mood=mood, eyes=eyes, blink=blink, arms="none", **kit)
    hx, hy = j["hand"]
    plank(c, hx + face * 4, DECK + 2, -90 + face * 4, 270)
    if snowk > 0:
        plank_top = (hx + face * 4 + math.cos(math.radians(-90 + face * 4)) * 270, DECK + 2 + math.sin(math.radians(-90 + face * 4)) * 270)
        oval(c, plank_top[0], plank_top[1] - 6 * snowk, 22 * snowk + 4, 12 * snowk, "#f4f7fb")
    person(c, x, DECK + SITDROP, H_M, p, face=face, mood=mood, eyes=eyes, blink=blink, arms="near", **kit)
    if snowk > 0:
        hxx, hyy, r = j["head"][0], j["head"][1], j["r"]
        blob(c, [(hxx - r * 1.0, hyy - r * .6), (hxx - r * .5, hyy - r * (1.05 + .6 * snowk)), (hxx + r * .5, hyy - r * (1.05 + .6 * snowk)),
                 (hxx + r * 1.0, hyy - r * .6), (hxx, hyy - r * .9)], "#f4f7fb", k=.6)
        bx, by = j["neck"]
        oval(c, bx - face * 10, by + 4, 34 * snowk, 10 * snowk, "#f4f7fb")
        oval(c, j["knee"][0], j["knee"][1] - 16, 26 * snowk, 8 * snowk, "#f4f7fb")
    if breath > 0:                                     # cold breath
        k = (t * .8 + x * .01) % 1
        hx2, hy2 = j["head"]
        circle(c, hx2 + face * (j["r"] * 1.3 + 50 * k), hy2 + j["r"] * .4 - 20 * k, 10 + 18 * k, (1, 1, 1, .5 * breath * (1 - k)))
    return j


def glances(t):
    """They take turns looking up, never at the same moment."""
    a = seg(t, .55, .85) - seg(t, 1.5, 1.8) + seg(t, 3.1, 3.4) - seg(t, 4.0, 4.3)
    b = seg(t, 1.85, 2.15) - seg(t, 2.8, 3.1)
    return clamp(a), clamp(b)


def waiting(c, t, T):
    sky_day(c)
    glow(c, 540, 1080, 520, "#fff2dc", .45)
    z = 1.34 + .07 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 540, DECK - 120, z)

        def ppl():
            la, lb = glances(t)
            seated(c, t, GL - 45, 1, la, A)
            seated(c, t, GR + 45, -1, lb, B)
        world(c, t, people=ppl)
        for i, s in enumerate((0, 1)):                 # two ducks paddle straight through the gap
            dx = (180 + t * 70 + i * 90) % 1400 - 200
            duck(c, dx, 1600 + i * 60, 34, t + i)


def seasons(c, t, T):
    d = T.dur
    cyc = .5 - .5 * math.cos(TAU * t / (d / 2.0))     # two days and nights
    night = .6 * cyc
    snowk = seg(t, d * .35, d * .95)
    sky(c, [(0, mixc(mixc("#f1d3c4", "#dfe6ee", snowk), "#6a7298", night * .45)), (.3, mixc(mixc("#f6e6da", "#eef2f6", snowk), "#6a7298", night * .5)),
            (.55, mixc("#cfe3d6", "#2a3462", night)), (1, mixc("#cfe3d6", "#3b4a78", night))])
    if night > .3:                                     # the moon crosses low, behind the hills
        circle(c, lerp(200, 880, (t / (d / 2.0)) % 1), 820, 34, (1, 1, .95, (night - .3) * 2))
    with layer(c):
        cam(c, 540, DECK - 120, 1.9)

        def ppl():
            la = .5 + .5 * math.sin(t * 2.6)
            lb = .5 - .5 * math.sin(t * 2.6)
            seated(c, t, GL - 45, 1, clamp(la * 1.4 - .4), A, snowk=snowk, breath=snowk, mood=-.8)
            seated(c, t, GR + 45, -1, clamp(lb * 1.4 - .4), B, snowk=snowk, breath=snowk, mood=-.8)
        world(c, t, snowk=snowk, night=night * .8, ice=seg(t, d * .5, d), people=ppl)
    with layer(c):                                     # autumn leaves, then snow, never behind the words
        c.rectangle(0, 700, W, H)
        c.clip()
        leaf = 1 - seg(t, d * .3, d * .45)
        if leaf > 0:
            snow(c, t, 26, .9 * leaf, 3, "#d9803e", 260)
        if snowk > 0:
            snow(c, t, 90, .85 * clamp(snowk * 3), 7, "#ffffff", 160)


def meet(c, t, T):
    tp, ty = T.at("plank"), T.at("yourself")
    warm = seg(t, 0, 1.5)
    sky_day(c, .6 + .4 * warm)
    sun_y = 1090
    glow(c, 540, sun_y, 700, "#ffd9a0", .6 + .3 * warm)
    circle(c, 540, sun_y, 70, "#fff0d2")
    up_a = seg(t, max(.05, tp - 1.5), tp - .8)         # A stands up with his plank
    up_b = seg(t, tp - 1.0, tp - .45)                  # his friend sees and rises too
    lay = seg(t, tp - .55, tp + .05) ** 1.6            # A lowers his across the gap first
    lay_b = seg(t, ty - .2, ty + .45) ** 1.4
    hit, hit_b = tp + .05, ty + .45
    walk_k = seg(t, ty + .55, ty + 1.6)
    hug = seg(t, ty + 1.45, ty + 1.9)
    lights = ty + 1.7
    zoom = lerp(1.55, 1.2, seg(t, ty + .2, T.dur))
    with layer(c):
        q = clamp((t - hit) / .35)
        jolt = 7 * (1 - q) * math.sin(q * 20) if 0 < q < 1 else 0
        cam(c, 540, lerp(DECK - 150, DECK - 185, seg(t, ty + .2, T.dur)), zoom)
        c.translate(0, jolt)

        def lit(i, side):
            return pop(t, lights + i * .14, .4)

        STAND = pose(lean=8, head=4, arm=(62, 30), arm2=(68, 26))
        LAYP = pose(lean=26, head=18, arm=(84, 4), arm2=(88, 2), leg=(18, 20), leg2=(-10, 6))

        def man(x, g, p, face, mood, eyes, kit, up, lay, base, ang1, col):
            j = person(c, x, g, H_M, p, face=face, mood=mood, eyes=eyes, arms="none" if lay < 1 else "both", **kit)
            if lay >= 1:
                return
            hx, hy = j["hand"]
            px, py = lerp(hx + face * 4, base[0], up), lerp(DECK + 2, base[1], up)
            ang = lerp(-90 + face * 4, -90 + face * 2, up)
            plank(c, px, py, lerp(ang, ang1, lay), lerp(270, 280, up), col)
            person(c, x, g, H_M, p, face=face, mood=mood, eyes=eyes, arms="near", **kit)

        def ppl():
            # planks already laid lie under everyone's feet
            if lay_b >= 1:
                plank(c, GR + 5, DECK - 30, -180, 280, "#b98258")
            if lay >= 1:
                plank(c, GL - 5, DECK - 14, 0, 280, "#c28a5a")
            xa = lerp(lerp(GL - 45, 360, up_a), 490, walk_k)
            xb = lerp(lerp(GR + 45, 735, up_b), 590, walk_k)
            if hug >= 1:
                pa, pb = dict(POSES["hug"]), dict(POSES["hug"])
                pa["head"], pb["head"] = 12 + wob(t, 2.4, 2), 10 + wob(t, 2.6, 2)
            elif walk_k > 0:
                pa = mixpose(walk(t * 1.1), POSES["hug"], hug)
                pb = mixpose(walk(t * 1.1 + .5), POSES["hug"], hug)
            else:
                pa = mixpose(mixpose(SIT, STAND, up_a), LAYP, lay * (1 - lay) * 4 if lay < 1 else 0)
                pb = mixpose(mixpose(SIT, STAND, up_b), LAYP, lay_b * (1 - lay_b) * 4 if lay_b < 1 else 0)
                pb["head"] += -14 * seg(t, tp - .6, tp)  # he watches it come down
            ga = lerp(DECK + SITDROP, DECK - (14 if lay >= 1 and walk_k > 0 else 0), up_a)
            gb = lerp(DECK + SITDROP, DECK, up_b)
            if walk_k > 0:                             # step up onto the two planks
                on = lambda x: DECK - 42 * clamp((x - 360) / 24) * clamp((740 - x) / 24)
                ga, gb = on(xa), on(xb)
            ma = lerp(-.4, 1, seg(t, tp, ty + .6))
            mb = lerp(-.4, 1, seg(t, hit, hit + .6))
            ea = "closed" if hug > .5 else "open"
            man(xb, gb, pb, -1, mb, ea, B, up_b, lay_b, (GR + 5, DECK - 30), -180, "#b98258")
            man(xa, ga, pa, 1, ma, ea, A, up_a, lay, (GL - 5, DECK - 14), 0, "#c28a5a")
        world(c, t, lit=lit, warm=warm, people=ppl)
        dust(c, GR + 60, DECK - 4, (t - hit) / .7, 120, "#f1d8bc")
        dust(c, GL - 60, DECK - 4, (t - hit_b) / .7, 120, "#f1d8bc")
        for i in range(10):                            # fireflies arrive with the lanterns
            a = pop(t, lights + .3 + i * .1, .5)
            if a > 0:
                fx = 120 + (i * 97) % 860 + wob(t, 2.3, 30, i)
                fy = 1260 + (i * 53) % 150 + wob(t, 1.7, 20, i * .4)
                glow(c, fx, fy, 30, "#fff0a0", .8 * a)
        for i in range(2):
            dx = (t * 70 + i * 90 + 500) % 1400 - 200
            duck(c, dx, 1600 + i * 60, 34, t + i)


SHOTS = [Shot(waiting, sents=(0,)), Shot(seasons, sents=(1,)), Shot(meet, sents=(2,))]
