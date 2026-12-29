"""You hold the umbrella over everyone else... The umbrella IS her care. Shot 1: at a rainy bus stop
she holds her big fuchsia umbrella out over a stranger and a child; they are dry, she is soaked.
Shot 2: close on her, dripping, looking at her own wet sleeve. Shot 3: the man folds his paper and
takes the handle, the child pulls her in; on "too" the rain eases and the street turns warm."""
from storykit import *
from story_reel import Shot

QUOTE = "You hold the umbrella over everyone else. Look how wet you are. You’re allowed under it too."
CREDITS = "Alan Watts|Pema Chödrön"
MOOD = "tender"
COVER = 1.2

HER = dict(coat="#6d7a3c", pants="#3a2d45", skin="#c98e68", hair="#24161c", hairdo="bun", shoes="#2a1e26")
MAN = dict(coat="#8b8797", pants="#3b3a4c", skin="#e8bf9f", hair="#d8d2da", hairdo="short", shoes="#231c28")
KID = dict(coat="#4f9cc4", pants="#2c3456", skin="#8a5a40", hair="#1e1418", hairdo="curly", shoes="#c8463c")
FUCHSIA = "#d4387c"
GROUND = 1560
SLANT = -0.15


def rot(a, x, y):
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def umbrella(c, base, top, R, col=FUCHSIA, t=0.0):
    """Pole from the hand (base) to the canopy centre (top); canopy faces along the pole."""
    a = math.atan2(top[0] - base[0], base[1] - top[1])
    hx, hy = rot(a, -26, 40)
    line(c, [base, (base[0] + rot(a, 0, 28)[0], base[1] + rot(a, 0, 28)[1]), (base[0] + hx, base[1] + hy)], 11, "#2a1e2c")
    line(c, [base, top], 9, "#2a1e2c", smooth=False)
    c.save()
    c.translate(*top)
    c.rotate(a)
    dome = [(-R, 0), (-.86 * R, -.36 * R), (-.5 * R, -.58 * R), (0, -.66 * R), (.5 * R, -.58 * R), (.86 * R, -.36 * R), (R, 0)]
    bottom = []
    for i in range(1, 8):
        x = R - i * R / 4
        bottom.append((x, 0 if i % 2 == 0 else -.07 * R))
    blob(c, dome + bottom[:-1], col, tex=.16, shade=(-.6, .8, .45), k=.7)
    for x in (-R * .5, 0, R * .5):
        line(c, [(0, -.66 * R), (x * .6, -.5 * R), (x, -.02 * R)], 4, mixc(col, "#1b1238", .35))
    line(c, [(0, -.66 * R), (0, -.66 * R - 34)], 8, "#2a1e2c")
    for i in range(5):                                  # shine of water running off the edge
        oval(c, -R * .7 + i * R * .35, -.5 * R + abs(i - 2) * .12 * R, 26, 8, (1, 1, 1, .16), rot=-20 + i * 10)
    c.restore()
    L = (top[0] + rot(a, -R, 0)[0], top[1] + rot(a, -R, 0)[1])
    Rt = (top[0] + rot(a, R, 0)[0], top[1] + rot(a, R, 0)[1])
    return L, Rt


def shelter(L, Rt, g=GROUND + 40):
    """The dry patch under a canopy, following the slant of the rain."""
    return [L, Rt, (Rt[0] - SLANT * (g - Rt[1]), g), (L[0] - SLANT * (g - L[1]), g)]


def rainfall(c, t, a, holes=(), n=170):
    with layer(c):
        c.rectangle(-200, -200, W + 400, H + 400)
        for pts in holes:
            c.move_to(*pts[0])
            for p in pts[1:]:
                c.line_to(*p)
            c.close_path()
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        c.clip()
        rain(c, t, n, a, slant=SLANT, speed=1500, seed=6, col="#d9dcff")


def drip(c, x, y, t, period=.7, phase=0.0, fall=150, s=9, col=(.85, .9, 1, .9)):
    k = ((t + phase) % period) / period
    yy = y + fall * k * k
    oval(c, x, yy, s * .7, s, (col[0], col[1], col[2], col[3] * (1 - k * .6)))


def ripples(c, x, y, t, n=3, s=60, a=.35):
    for i in range(n):
        k = ((t * .8 + i / n) % 1)
        c.save()
        c.translate(x + i * 23, y + (i % 2) * 10)
        c.scale(1, .25)
        c.arc(0, 0, s * k + 4, 0, TAU)
        c.restore()
        c.set_source_rgba(.85, .88, 1, a * (1 - k))
        c.set_line_width(3)
        c.stroke()


def street(c, t, warm=0.0):
    """Rainy bus stop at dusk; warm 0 cold violet .. 1 amber after the rain."""
    sky(c, [(0, mixc("#272a4a", "#3c3a68", warm)), (.38, mixc("#3a3a62", "#8a5a7e", warm)),
            (.62, mixc("#4b4670", "#e09a7a", warm)), (1, mixc("#4b4670", "#e8a87e", warm))])
    if warm > 0:
        glow(c, 700, 1000, 700, "#ffc98a", .5 * warm)
    # buildings
    bcol = mixc("#2e2c4c", "#4a3552", warm)
    for i, (x, w, top) in enumerate(((-40, 300, 820), (250, 260, 900), (500, 330, 790), (820, 320, 860))):
        box(c, x, top, w, GROUND - top + 10, mixc(bcol, "#1c1a34", .12 * (i % 2)), tex=.25)
        r = random.Random(i + 3)
        for yy in range(top + 50, GROUND - 200, 105):
            for xx in range(x + 30, x + w - 50, 78):
                lit = r.random() < .3
                box(c, xx, yy, 40, 58, mixc("#3b3a60", "#ffcf8a", (.75 + .25 * warm) if lit else .05 * warm), r=3)
    # streetlamp
    line(c, [(960, GROUND), (960, 880), (930, 850)], 14, "#1d1a30", smooth=False)
    box(c, 880, 836, 70, 26, "#1d1a30", r=8)
    glow(c, 915, 880, 330, "#ffd59a", .55 + .2 * warm)
    poly(c, [(890, 862), (940, 862), (1020, GROUND), (800, GROUND)], (1, .86, .6, .07))
    # bus stop sign
    line(c, [(840, GROUND), (840, 1080)], 10, "#26223a", smooth=False)
    circle(c, 840, 1060, 42, mixc("#c9cde0", "#ffe9cf", warm))
    box(c, 822, 1046, 36, 28, "#2f4a7a", r=4)
    # wet pavement with reflections
    box(c, -20, GROUND, W + 40, H - GROUND + 20, mixc("#24223c", "#3a2a40", warm), tex=.3)
    box(c, -20, GROUND, W + 40, 16, mixc("#56527a", "#9a6a74", warm))
    for x, col, a in ((915, "#ffd59a", .45), (520, FUCHSIA, .35), (120, "#ffcf8a", .2), (650, "#ffcf8a", .2)):
        for k in range(6):
            yy = GROUND + 50 + k * 50
            w = 70 - k * 8 + wob(t + k * .3, 1.1, 12)
            box(c, x - w / 2 + wob(t, .9, 6, k * .2), yy, w, 12, rgba(col, a * (1 - k / 7)), r=6)


def newspaper(c, h1, h2, fold=0.0):
    x, y = (h1[0] + h2[0]) / 2, (h1[1] + h2[1]) / 2
    if fold > .6:                                       # folded under his arm
        box(c, x - 60, y - 22, 120, 40, "#ece6d8", r=6, shade=(1, 0, .3))
        line(c, [(x - 44, y - 2), (x + 44, y - 2)], 4, "#a8a2a0", smooth=False)
        return
    w = lerp(150, 90, fold)
    box(c, x - w / 2, y - 30, w, 130, "#ece6d8", r=4, shade=(1, 0, .3))
    for i in range(4):
        line(c, [(x - w / 2 + 14, y - 6 + i * 26), (x + w / 2 - 14, y - 6 + i * 26)], 4, "#a8a2a0", smooth=False)


def bus_stop(c, t, T):
    z = 1.25 + .04 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 430, 990, z)
        street(c, t)
        # the child, dry, looking up at the drumming umbrella
        kp = pose(lean=-4, head=-22, arm=(-20 + wob(t, 1.3, 14), 20), arm2=(24 + wob(t, 1.3, 14, .5), 20), leg=(6, 4), leg2=(-8, 4))
        person(c, 700, GROUND + 6, 300, kp, face=-1, mood=.8, eyes="open", blink=1 if 2.1 < t < 2.25 else 0, **KID)
        # the man, dry, reading, unaware
        mp = pose(lean=4, head=22 + wob(t, 3.5, 3), arm=(30, 104), arm2=(26, 100), leg=(4, 4), leg2=(-6, 4))
        j = person(c, 545, GROUND + 6, 450, mp, face=-1, mood=.4, eyes="down", **MAN)
        phone(c, j["hand"][0] - 6, j["hand"][1] - 16, 70, lit=1, rot=-25)
        circle(c, j["hand"][0], j["hand"][1], 13, MAN["skin"])
        # her, soaked, arm out, holding it for them
        sh = wob(t, .11, 2.2)
        hp = pose(lean=10, head=-6 + wob(t, 3, 2), arm=(112, 2), arm2=(-12, 22), leg=(6, 4), leg2=(-8, 4))
        jh = person(c, 175 + sh, GROUND + 6, 470, hp, face=1, mood=-.75, eyes="open",
                    blink=1 if 1.5 < t < 1.65 else 0, **HER)
        L, Rt = umbrella(c, jh["hand"], (505, 945), 300, t=t)
        circle(c, jh["hand"][0], jh["hand"][1], 15, HER["skin"])
        rainfall(c, t, .42, [shelter(L, Rt)])
        hx, hy = jh["head"]
        for i, (dx, dy, per) in enumerate(((-30, 50, .62), (30, 55, .8), (-55, -30, .9))):
            drip(c, hx + dx, hy + dy, t, per, i * .3, 160)
        drip(c, jh["hand"][0] - 10, jh["hand"][1] + 40, t, .5, .2, 220)
        for i in range(4):                              # water running off the canopy edge onto her
            drip(c, L[0] + 8 + i * 12, L[1] + 14, t, .45, i * .11, 260, 8)
        ripples(c, 150, GROUND + 40, t)
        ripples(c, 30, GROUND + 120, t + .4, 2, 50)


def soaked(c, t, T):
    look, wet = T.at("look"), T.at("wet")
    lift = seg(t, look - .2, look + .5)
    down = seg(t, wet - .5, wet + .3)
    # blurred street behind her
    sky(c, [(0, "#25284a"), (.5, "#383860"), (1, "#4a4570")])
    for i, (x, y, r, col) in enumerate(((150, 1150, 90, "#ffcf8a"), (930, 980, 120, "#ffd59a"), (760, 1300, 70, "#ffcf8a"),
                                        (330, 1500, 80, FUCHSIA), (980, 1560, 60, "#ffcf8a"))):
        glow(c, x + wob(t, 4, 8, i), y, r * 2.2, col, .35)
        circle(c, x + wob(t, 4, 8, i), y, r, rgba(col, .16))
    rainfall(c, t * .8, .3, (), 120)
    # her, big and close
    sh = wob(t, .11, 4)
    p = pose(lean=8, head=lerp(-4, 26, down), arm=(lerp(-8, 34, lift), lerp(14, 118, lift)), arm2=(-14, 18), leg=(4, 4), leg2=(-6, 4))
    j = person(c, 420 + sh, 2290, 1500, p, face=1, mood=lerp(-.6, -1, down), eyes="down" if down > .5 else "open",
               blink=1 if .8 < t < .95 else 0, **{**HER, "coat": "#5d6a34"})
    hx, hy = j["head"]
    hand = j["hand"]
    for i, (dx, dy, per) in enumerate(((60, 150, .7), (-90, 120, .9), (150, 60, .6), (-150, -60, 1.1))):
        drip(c, hx + dx, hy + dy, t, per, i * .27, 300, 15)
    if lift > .3:                                       # water pours off her sleeve and fingers
        for i in range(5):
            drip(c, hand[0] - 30 + i * 16, hand[1] + 40, t, .42, i * .09, 380, 13)
    for i in range(3):                                  # wet streaks on the coat
        line(c, [(j["hip"][0] + 60 + i * 50, j["hip"][1] - 280), (j["hip"][0] + 70 + i * 50, j["hip"][1] - 120)], 10, (.1, .12, .2, .2))


def under_it(c, t, T):
    al, un, too = T.at("allowed"), T.at("under"), T.at("too")
    take = seg(t, .1, al)                               # he notices, folds the paper, reaches
    step = seg(t, al - .1, un + .3)                     # she steps in
    hug = seg(t, un, too + .2)
    warm = seg(t, too - .2, T.dur - .2)
    with layer(c):
        cam(c, 470, 930 - 10 * seg(t, 0, T.dur), 1.35)
        street(c, t, warm)
        # the man turns, folds the paper under his arm, takes the handle
        mp = mixpose(pose(lean=4, head=22, arm=(30, 104), arm2=(26, 100)), pose(lean=-2, head=-10, arm=(152, 8), arm2=(-6, 16)), take)
        mx = 600
        hand_her_x = lerp(175, 330, step)
        # her
        hp = mixpose(pose(lean=10, head=-6, arm=(112, 2), arm2=(-12, 22)),
                     mixpose(pose(lean=2, head=-14, arm=(-6, 14), arm2=(-10, 16)), pose(lean=0, head=-18, arm=(48, 60), arm2=(-8, 14)), hug), take)
        if 0 < step < 1:
            w = walk(step * 1.2)
            hp.update(leg=w["leg"], leg2=w["leg2"])
        jh = person(c, hand_her_x, GROUND + 6, 470, hp, face=1, mood=lerp(-.75, 1, seg(t, un, too + .3)),
                    eyes="closed" if hug > .8 else "open", blink=1 if .6 < t < .75 else 0, **HER)
        # the child comes to her side and hugs her
        kx = lerp(700, hand_her_x + 120, hug)
        kp = mixpose(pose(lean=-4, head=-22), pose(lean=16, head=4, arm=(80, 30), arm2=(70, 30)), hug)
        if 0 < hug < 1:
            w = walk(hug * 1.6)
            kp.update(leg=w["leg"], leg2=w["leg2"])
        person(c, kx, GROUND + 6, 300, kp, face=-1, mood=lerp(.6, 1, hug), eyes="closed" if hug > .9 else "open", **KID)
        jm = person(c, mx, GROUND + 6, 450, mp, face=-1, mood=lerp(.2, .9, take), eyes="open", **MAN)
        if take < .45:                                   # phone goes away
            phone(c, jm["hand"][0] - 6, jm["hand"][1] - 16, 70, lit=1 - take * 2, rot=-25)
            circle(c, jm["hand"][0], jm["hand"][1], 13, MAN["skin"])
        # umbrella: her hand hands over to his; it straightens over all three
        base = (lerp(jh["hand"][0], jm["hand"][0], take), lerp(jh["hand"][1], jm["hand"][1], take)) if take < 1 else jm["hand"]
        top = (lerp(505, 470, take), lerp(945, 925, take))
        L, Rt = umbrella(c, base, top, 300 + 20 * take, t=t)
        circle(c, base[0], base[1], 15, MAN["skin"] if take > .5 else HER["skin"])
        rainfall(c, t, .42 * (1 - .85 * warm), [shelter(L, Rt)])
        if step < .6:
            hx, hy = jh["head"]
            for i, (dx, dy, per) in enumerate(((-30, 50, .62), (30, 55, .8))):
                drip(c, hx + dx, hy + dy, t, per, i * .3, 160)
        ripples(c, 120, GROUND + 50, t, a=.35 * (1 - warm))
    if warm > 0:
        glow(c, 540, 1200, 900, "#ffb98a", .25 * warm)


SHOTS = [Shot(bus_stop, sents=(0,)), Shot(soaked, sents=(1,)), Shot(under_it, sents=(2,), text=365)]
