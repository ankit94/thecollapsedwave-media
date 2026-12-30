"""You feed one worry all night... The worry is a real furry creature. Shot 1: at night he sits up in bed
tossing it snacks from a bowl while the clock spins; it gulps and grows. Shot 2: wide cutaway of the
apartment at dawn: it fills the whole room and squashes him in the corner. Shot 3: on "Stop" he turns
the bowl over; it shrinks to the size of a mouse, the window it hid lets the sunrise in, and he stretches."""
from storykit import *
from story_reel import Shot

QUOTE = "You feed one worry all night. By morning it fills the room. Stop feeding it, and watch it shrink."
CREDITS = "Ram Dass|Pema Chödrön"
MOOD = "calm"
COVER = 1.2
HIM = dict(coat="#c8552f", pants="#a84826", skin="#c99a6e", hair="#1d1720", hairdo="short", shoes="#c99a6e")
FUR, BELLY = "#5b6585", "#76819f"
CEIL, FLOOR, MAT = -100, 1650, 1330          # world: ceiling, floor, top of the mattress


def worry(c, x, base, s, t, look=(1, 0), mouth=0.0, shut=0.0, fear=1.0, col=FUR):
    """The worry: a round furry lump sitting on base, s tall."""
    br = 1 + wob(t, 2.6, .025)
    w = .5 * s * br
    pts = [(x - w, base), (x - w * 1.02, base - s * .45), (x - w * .78, base - s * .85), (x, base - s * br),
           (x + w * .78, base - s * .85), (x + w * 1.02, base - s * .45), (x + w, base)]
    r = random.Random(3)
    for i in range(46):                                 # fur tufts round the edge
        a = math.pi + math.pi * i / 45
        fx, fy = x + math.cos(a) * w * 1.0, base - s * .5 + math.sin(a) * s * .5 * br
        if fy > base - 4:
            continue
        L = s * r.uniform(.035, .06)
        line(c, [(fx, fy), (fx + math.cos(a) * L + wob(t, 1.7, L * .3, i * .1), fy + math.sin(a) * L)], max(3, s * .02), mixc(col, "#1b1238", .15))
    blob(c, pts, col, tex=.35, shade=(.6, -.3, .45), k=.9)
    oval(c, x + look[0] * s * .04, base - s * .3, w * .55, s * .26, BELLY, tex=.25)
    ey = base - s * .6
    for sx in (-1, 1):
        ex = x + sx * s * .17 + look[0] * s * .03
        oval(c, ex, ey, s * .1, s * .12 * (1 - .9 * shut), "#f6f1ea")
        if shut < .5:
            circle(c, ex + look[0] * s * .04, ey + look[1] * s * .04, s * .05, "#1c1626")
            circle(c, ex + look[0] * s * .04 + s * .015, ey + look[1] * s * .04 - s * .02, s * .015, "#ffffff")
        else:
            line(c, [(ex - s * .09, ey), (ex, ey + s * .03), (ex + s * .09, ey)], max(3, s * .02), "#1c1626")
        lift = s * .05 * fear                         # worried brows, high in the middle
        line(c, [(ex - sx * s * .1, ey - s * .17 - lift), (ex + sx * s * .1, ey - s * .14)], max(4, s * .025), "#2e2f4a")
    my = base - s * .42
    if mouth > .05:
        oval(c, x + look[0] * s * .03, my, s * .07 * (.6 + .4 * mouth), s * .07 * mouth, "#2a1a2a")
    else:
        line(c, [(x - s * .05, my + s * .01), (x, my - s * .01 * fear), (x + s * .05, my + s * .01)], max(3, s * .018), "#2a1a2a")


def room(c, t, day, behind_window, creature=None, hour=7.0, clk=(400, 850)):
    """The bedroom in world coordinates; day 0 night .. 1 sunrise."""
    wall = mixc("#2a2d5c", "#f0bf98", day)
    box(c, -400, CEIL, 1880, FLOOR - CEIL, wall, tex=.22)
    for x in range(-380, 1480, 92):                    # faint wallpaper stripes
        line(c, [(x, CEIL), (x, FLOOR)], 30, mixc(wall, "#1b1238", .06))
    # window on the right wall, the one the worry will hide
    wx, wy, ww, wh = 640, 730, 300, 320
    box(c, wx - 22, wy - 22, ww + 44, wh + 44, mixc("#1d1b3e", "#c98a6a", day), r=10)
    c.save()
    c.rectangle(wx, wy, ww, wh)
    c.clip()
    behind_window(c, wx, wy, ww, wh)
    c.restore()
    line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 12, mixc("#1d1b3e", "#c98a6a", day))
    line(c, [(wx, wy + wh * .5), (wx + ww, wy + wh * .5)], 12, mixc("#1d1b3e", "#c98a6a", day))
    box(c, wx - 40, wy + wh + 14, ww + 80, 26, mixc("#1d1b3e", "#b87658", day), r=6)
    clock(c, clk[0], clk[1], 62, hour, day)
    if creature:
        creature()
    box(c, -400, FLOOR - 30, 1880, 400, mixc("#1a1838", "#9a5d4a", day), tex=.3)
    # bed
    box(c, 40, 930, 70, 720, mixc("#3b2a3e", "#8a4f3e", day), r=20, tex=.25)      # headboard
    box(c, 60, MAT - 10, 990, 150, mixc("#d9cdb8", "#fff1dc", day * .7), r=26, tex=.2, shade=(0, 1, .3))
    box(c, 60, MAT + 120, 990, 70, mixc("#3b2a3e", "#8a4f3e", day), r=14, tex=.25)
    line(c, [(90, MAT + 190), (90, FLOOR - 10)], 26, mixc("#3b2a3e", "#8a4f3e", day))
    line(c, [(1020, MAT + 190), (1020, FLOOR - 10)], 26, mixc("#3b2a3e", "#8a4f3e", day))
    oval(c, 175, 1180, 95, 46, mixc("#c9bfae", "#fff6e6", day), tex=.15)          # pillow


def clock(c, x, y, r, hour, day):
    circle(c, x, y, r + 8, mixc("#1d1b3e", "#8a4f3e", day))
    circle(c, x, y, r, mixc("#d8d0e4", "#fff4e2", day))
    for i in range(12):
        a = TAU * i / 12
        circle(c, x + math.cos(a) * r * .8, y + math.sin(a) * r * .8, 3, "#3a3050")
    a = TAU * hour / 12 - math.pi / 2
    line(c, [(x, y), (x + math.cos(a) * r * .5, y + math.sin(a) * r * .5)], 7, "#2a2238")
    a = TAU * (hour % 1) - math.pi / 2
    line(c, [(x, y), (x + math.cos(a) * r * .75, y + math.sin(a) * r * .75)], 4, "#2a2238")


def blanket(c, x, day, knees=0.0):
    col = mixc("#3e6f8f", "#f2a65a", day)
    blob(c, [(x - 30, 1250), (x + 110, 1236 - 50 * knees), (x + 230, 1214 - 120 * knees), (x + 360, 1240 - 40 * knees),
             (1046, 1262), (1060, MAT + 110), (x - 50, MAT + 110)], col, tex=.3, shade=(0, 1, .4), k=.7)
    for i in range(5):
        xx = x + 60 + i * 130
        line(c, [(xx, 1262), (xx + 20, MAT + 100)], 6, mixc(col, "#1b1238", .18))


def bowl(c, x, y, s, col="#e8d6b0", snacks=1.0, flip=0.0):
    c.save()
    c.translate(x, y)
    c.rotate(math.pi * flip)
    if snacks > 0 and flip < .5:
        for i in range(6):
            circle(c, (i - 2.5) * s * .14, -s * .3 - (i % 2) * s * .08, s * .12, "#fff2c8")
    blob(c, [(-s * .55, -s * .28), (s * .55, -s * .28), (s * .38, s * .12), (-s * .38, s * .12)], col, tex=.15, shade=(-1, .4, .35), k=.6)
    c.restore()


def night_window(c, x, y, w, h, t):
    sky(c, [(0, "#0d1230"), (1, "#24305e")], tex=0)
    stars(c, 30, H, t, .8, 5)
    mx = x + 60 + 40 * t
    glow(c, mx, y + 90, 120, "#cfd8ff", .5)
    circle(c, mx, y + 90, 34, "#eef0ff")


def dawn_window(c, x, y, w, h, t, k=1.0):
    g = cairo.LinearGradient(0, y, 0, y + h)
    for p, col in ((0, mixc("#6a5c9a", "#ffb27a", k)), (.7, mixc("#d98a8a", "#ffe0a8", k)), (1, "#ffe9c0")):
        g.add_color_stop_rgba(p, *rgba(col))
    c.set_source(g)
    c.paint()
    sy = y + h - 70 * k
    glow(c, x + w * .55, sy, 260, "#fff0c0", .9 * k)
    circle(c, x + w * .55, sy, 52, "#fff6dc")
    for i in range(4):                                  # rooftops
        box(c, x - 20 + i * 90, y + h - 40 - (i * 37) % 50, 80, 120, mixc("#5a3a5c", "#c0705e", k))


def man_in_bed(c, t, p, mood, eyes, day, blink=0.0, x=250, h=540, under=None, over=None):
    j = person(c, x, MAT - 6, h, p, mood=mood, eyes=eyes, blink=blink, arms="both", **HIM)
    blanket(c, x, day, .2)
    if under:
        under(j)
    person(c, x, MAT - 6, h, p, mood=mood, eyes=eyes, blink=blink, arms="near", **HIM)
    if over:
        over(j)
    return j


def bed_pose(arm, arm2=(44, 64), lean=-4, head=4):
    return pose(lean=lean, head=head, arm=arm, arm2=arm2, leg=(90, 4), leg2=(92, 8))


def feeding(c, t, T):
    P = 1.05
    n, ph = int(t // P), (t % P) / P
    gulps = n + seg(ph, .72, .86)
    s = 300 + 62 * gulps + 18 * pop(ph, .74, .3) * (ph > .72)
    # near arm: dip in the bowl, toss, come back
    a = lerp(58, 128, seg(ph, .15, .36)) if ph < .5 else lerp(128, 58, seg(ph, .5, 1))
    e = lerp(60, 14, seg(ph, .15, .36)) if ph < .5 else lerp(14, 60, seg(ph, .5, 1))
    z = 1.04 + .02 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 540, 1010, z)
        cx, base = 790, 1268
        room(c, t, 0, lambda cc, x, y, w, h: night_window(cc, x, y, w, h, t), hour=11 + t * 1.6)
        glow(c, 120, 1060, 520, "#ffb868", .35)        # bedside lamp spill

        def over(j):
            worry(c, cx, base, s, t, look=(-1, .3), mouth=seg(ph, .45, .7) * (1 - seg(ph, .74, .82)), fear=1)
            bowl(c, j["hand2"][0] + 10, j["hand2"][1] - 6, 120, snacks=1)
            if .3 < ph < .76:                           # the snack flies into its mouth
                q = (ph - .3) / .46
                sx = lerp(j["hand2"][0] + 40, cx - 6, q)
                sy = lerp(j["hand2"][1] - 80, base - s * .42, q) - 260 * math.sin(math.pi * q)
                circle(c, sx, sy, 15, "#fff2c8")
                glow(c, sx, sy, 50, "#fff2c8", .4)
        man_in_bed(c, t, bed_pose((a, e)), -.5, "open", 0, blink=1 if 1.6 < t % 3.1 < 1.75 else 0, over=over)
    tint(c, "#1c1d4a", .12)


def big_worry(c, t, x, base, s, look, shut, fear):
    c.save()
    c.rectangle(-60, CEIL, 1200, FLOOR - CEIL)
    c.clip()
    worry(c, x, base, s, t, look=look, shut=shut, fear=fear)
    c.restore()


def crammed(c, t, T):
    f = T.at("fills")
    puff = seg(t, f - .2, f + .5)
    br = wob(t, 2.2, 1)
    sky(c, [(0, "#3d3a78"), (.25, "#6e5490"), (.36, "#b8808e"), (.5, "#f0b896"), (1, "#f6c79a")])
    glow(c, 860, 1120, 520, "#ffe2a8", .45)
    with layer(c):
        cam(c, 540, 464, .55)
        shake = wob(t, .18, 3 * puff * (1 - seg(t, f + .5, f + 1.2)))
        c.translate(shake, 0)
        # the building: our top-floor room cut open, the floor below
        box(c, -560, CEIL - 70, 2200, 3600, "#7a4a5c", tex=.35)
        box(c, -580, CEIL - 110, 2240, 60, "#5a3550", tex=.3)
        for i, x in enumerate((-430, 1250)):
            for k in range(2):
                window(c, x, 300 + k * 640, 170, 230, lit=.9 if (i + k) % 2 else .15)
        for k, x in enumerate((-300, 320, 940)):
            window(c, x, 1900, 220, 260, lit=.8 if k != 1 else .2)
        bw = 1 + .012 * br + .02 * puff                 # the walls bulge when it breathes in
        c.save()
        c.translate(540, 800)
        c.scale(bw, 1 + .006 * br)
        c.translate(-540, -800)
        room(c, t, .35, lambda cc, x, y, w, h: dawn_window(cc, x, y, w, h, t, .5),
             lambda: big_worry(c, t, 640, FLOOR - 20, 1750 + 70 * puff, (-1, .8), 1 if 1.4 < t % 3 < 1.55 else 0, 1.4),
             hour=7.0, clk=(300, 200))
        box(c, -60, CEIL - 6, 1200, 14, "#3a2238")
        line(c, [(-60, CEIL), (-60, FLOOR + 60)], 18, "#3a2238")
        line(c, [(1140, CEIL), (1140, FLOOR + 60)], 18, "#3a2238")
        p = pose(lean=22, head=-26, arm=(70, 34), arm2=(64, 30), leg=(132, 112), leg2=(128, 108))
        blanket(c, 330, .35, 0)
        person(c, 190, MAT - 6, 540, p, mood=-1, eyes="wide", **HIM)
        bowl(c, 360, 1244, 110, snacks=0, flip=.12)
        c.restore()
        for i in range(3):                              # pigeons on the roof jump up at "fills"
            k = seg(t, f + i * .08, f + 1.2 + i * .1)
            bx = 120 + i * 230 + 500 * k
            by = CEIL - 110 - 700 * k * k
            bird(c, bx, by, 46, flap=t * 3 + i * .3, col="#2d2440", sit=k < .02)
    tint(c, "#2a1f4a", .08)


def shrink(c, t, T):
    st, sh = T.at("stop"), T.at("shrink")
    k = seg(t, st + .35, sh + .45)                      # 0 huge .. 1 small, behind the bed
    s = lerp(1050, 150, k)
    hop = seg(t, sh + .5, sh + 1.0)                     # then it hops onto the blanket
    day = lerp(.4, 1, seg(t, st + .5, sh + .9))
    flip = seg(t, st - .2, st + .3)
    rest = seg(t, sh + .3, sh + 1.3)
    z = 1.0 + .03 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 540, 1010 - 20 * rest, z)
        behind = (lambda: big_worry(c, t, lerp(640, 860, k), FLOOR - 20 - 140 * k, s, (-1, .6 * (1 - k)), 0, lerp(1.4, .3, k))) if hop < .02 else None
        room(c, t, day, lambda cc, x, y, w, h: dawn_window(cc, x, y, w, h, t, day), behind, hour=7.2)
        if day > .45:                                   # the sun the worry was hiding
            with layer(c, seg(day, .45, 1)):
                c.set_operator(cairo.OPERATOR_SCREEN)
                poly(c, [(650, 740), (930, 730), (700, 1420), (90, 1480)], (1, .86, .6, .28))
                glow(c, 790, 900, 760, "#ffd9a0", .55)
        bk = seg(t, sh + .2, sh + 1.2)
        if bk > 0:
            bird(c, lerp(1100, 860, bk), lerp(620, 1070, bk) - 80 * math.sin(math.pi * bk), 34, flap=t * 4, col="#5a3550", face=-1, sit=bk > .98)
        p0 = bed_pose((50, 60))
        p1 = bed_pose((60, -30), arm2=(60, -30), lean=20, head=14)   # leaning in to turn the bowl over
        p2 = pose(lean=-8, head=-10, arm=(-140, -10), arm2=(-124, -10), leg=(90, 4), leg2=(92, 8))
        p = mixpose(mixpose(p0, p1, seg(t, st - .5, st)), p0, seg(t, st + .3, st + .8))
        p = mixpose(p, p2, rest)
        eyes = "wide" if t < st else ("closed" if t < sh + .2 else "open")
        mood = lerp(-.9, .2, seg(t, st, sh)) + .8 * rest

        def under(j):
            bowl(c, lerp(j["hand2"][0] + 10, 450, flip), lerp(j["hand2"][1] - 6, 1250, flip), 110, snacks=0, flip=flip)

        def over(j):
            if hop >= .02:                              # small now: hops up and curls up to sleep
                x = lerp(880, 800, hop)
                y = lerp(1420, 1262, hop) - 160 * math.sin(math.pi * hop)
                worry(c, x, y, 150 - 30 * rest, t, look=(-1, 0), shut=seg(t, sh + 1.1, sh + 1.5), fear=0)
        man_in_bed(c, t, p, mood, eyes, day, under=under, over=over)
    tint(c, "#2a1f4a", .06 * (1 - day))


SHOTS = [Shot(feeding, sents=(0,)), Shot(crammed, sents=(1,)), Shot(shrink, sents=(2,))]
