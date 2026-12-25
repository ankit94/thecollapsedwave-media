"""You stir your worries all night like muddy water... The worry IS the mud in a glass she can't stop
stirring. Shot 1: 3 a.m. kitchen, she stirs a murky glass full of tiny worries (clock, bill, phone) that
whirl and never clear; the wall clock races. Shot 2: close on the glass; her hand sets it down and lets go.
Shot 3: dawn, the mud has sunk to a thin line, the water is clear, the sun shines through it onto her face."""
from storykit import *
from story_reel import Shot

QUOTE = "You stir your worries all night like muddy water. Set the glass down. Watch it clear by itself."
CREDITS = "Lao Tzu|Thich Nhat Hanh"
MOOD = "calm"
COVER = 1.0
HER = dict(coat="#c8643e", pants="#e6d6bb", hair="#1e1418", hairdo="curly", skin="#7a4a32")
MUD, CLEAR = "#7a5532", "#d6ece4"
HH = 780                       # her height
PX, FLOOR, TOP = 300, 1760, 1475   # her x, floor, table top


def ik(s, h, L, bend=1):
    """Elbow for a two-part arm from shoulder s to hand h (each part L), bending downward."""
    dx, dy = h[0] - s[0], h[1] - s[1]
    d = max(1e-3, math.hypot(dx, dy))
    a = math.sqrt(max(0.0, L * L - (d / 2) ** 2))
    mx, my = (s[0] + h[0]) / 2, (s[1] + h[1]) / 2
    nx, ny = -dy / d * bend, dx / d * bend
    if ny < 0:
        nx, ny = -nx, -ny
    return mx + nx * a, my + ny * a


def arm(c, s, h, col, skin, w=46, L=None):
    e = ik(s, h, L or HH * .2)
    line(c, [s, e], w, col)
    line(c, [e, h], w * .86, col)
    circle(c, h[0], h[1], w * .5, skin, shade=(.5, .5, .3))


def worry_icons(c, cx, cy, s, t, spin, sink, base, a):
    """Little worries tumbling in the water: a clock, a bill, a phone, a calendar page."""
    if a <= 0:
        return
    for i in range(5):
        ang = spin + i * TAU / 5
        x = cx + math.cos(ang) * s * .9 * (1 - .3 * sink)
        y = lerp(cy + math.sin(ang * 1.3 + i) * s * .9, base - s * .22 - (i % 3) * s * .05, sink)
        rot = (spin * 1.7 + i) * (1 - sink) + i * .4 * sink
        k = s * .32
        with layer(c, a * (1 - .9 * sink)):
            c.translate(x, y)
            c.rotate(rot)
            ink = "#3b2516"
            if i % 4 == 0:                                       # clock
                circle(c, 0, 0, k, "#efe3c8")
                line(c, [(0, 0), (0, -k * .7)], k * .14, ink)
                line(c, [(0, 0), (k * .5, k * .1)], k * .14, ink)
            elif i % 4 == 1:                                     # envelope / bill
                box(c, -k * 1.1, -k * .7, k * 2.2, k * 1.4, "#f3ead6", r=3)
                line(c, [(-k * 1.1, -k * .7), (0, k * .15), (k * 1.1, -k * .7)], k * .12, ink, smooth=False)
            elif i % 4 == 2:                                     # phone
                box(c, -k * .6, -k, k * 1.2, k * 2, "#2a2330", r=k * .25)
                box(c, -k * .45, -k * .8, k * .9, k * 1.45, "#9fd0ff", r=k * .12)
                circle(c, k * .28, -k * .6, k * .2, "#e2574c")
            else:                                                # calendar page
                box(c, -k * .9, -k * .9, k * 1.8, k * 1.8, "#f3ead6", r=3)
                box(c, -k * .9, -k * .9, k * 1.8, k * .5, "#d0604a", r=3)
                for r in range(2):
                    for q in range(3):
                        circle(c, -k * .5 + q * k * .5, -k * .05 + r * k * .5, k * .11, ink)


def glass(c, x, base, w, h, t, mud=1.0, spin=0.0, sink=0.0, icons=1.0, light=0.0, spoon=None, floor=None):
    """A tumbler of water. mud 1 = murky, 0 = clear; sink 0..1 sends the dirt to the bottom."""
    bw = w * .8
    pts = [(x - w / 2, base - h), (x + w / 2, base - h), (x + bw / 2, base), (x - bw / 2, base)]
    lvl = base - h * .86
    wpts = [(x - lerp(bw, w, .86) / 2, lvl), (x + lerp(bw, w, .86) / 2, lvl), (x + bw / 2, base - 6), (x - bw / 2, base - 6)]
    fy = base if floor is None else floor
    lift = clamp((fy - base) / 200)
    oval(c, x + w * .1, fy + 6, w * .62 * (1 - .25 * lift), w * .08, (0, 0, 0, .25 * (1 - .6 * lift)))   # shadow on the table
    with layer(c):
        path(c, wpts, k=0)
        c.clip()
        blob(c, wpts, mixc(CLEAR, MUD, mud), k=0)
        cy = (lvl + base) / 2
        if mud > .02:
            for i in range(7):                                   # the swirl
                a0 = spin + i * TAU / 7
                arc = [(x + math.cos(a0 + q * .22) * w * (.12 + .05 * i), cy + math.sin(a0 + q * .22) * h * .22 + (i - 3) * 8) for q in range(6)]
                line(c, arc, 12 + i % 3 * 6, rgba(["#5a3c22", "#9a7550", "#6b4a2c"][i % 3], .8 * mud))
        silt = h * .10 * sink
        if silt > 1:
            blob(c, [(x - w, base), (x - w, base - silt), (x - w * .2, base - silt * 1.15), (x + w * .3, base - silt * .9), (x + w, base - silt), (x + w, base)], "#7a5a3a", tex=.4)
        worry_icons(c, x, cy, w * .34, t, spin, sink, base - silt * .3, icons)
        if light > 0:
            glow(c, x + w * .05, cy - h * .05, w * .9, "#fff2c8", .75 * light)
            circle(c, x + w * .05, cy - h * .05, w * .12 * light, (1, .97, .85, light))
    if spoon is not None:
        hx, hy, tx, ty = spoon
        line(c, [(hx, hy), (tx, ty)], 10, "#c9ccd6")
        oval(c, tx, ty, 18, 10, "#c9ccd6", rot=.3)
    line(c, pts + [pts[0]], 6, (1, 1, 1, .55), smooth=False)
    line(c, [(x - w * .36, base - h * .82), (x - bw * .36, base - h * .1)], 9, (1, 1, 1, .35), smooth=False)
    oval(c, x, base - h, w / 2, w * .07, (1, 1, 1, 0), )
    line(c, [(x - w / 2, base - h), (x + w / 2, base - h)], 7, (1, 1, 1, .6), smooth=False)


def kitchen(c, t, night, sun_up=0.0):
    """The same kitchen: night=1 at 3 a.m., night=0 at dawn."""
    wall = mixc("#93ad94", "#25393d", night)
    box(c, -10, -10, W + 20, FLOOR + 10, wall, tex=.12)
    glow(c, 560, 1240, 760, mixc("#ffe3b0", "#ffb46a", night), .18 + .12 * night)   # a warm little light
    # window
    wx, wy, ww, wh = 690, 700, 270, 360
    box(c, wx - 18, wy - 18, ww + 36, wh + 36, mixc("#e9dcc2", "#1a282c", night), r=8)
    with layer(c):
        box(c, wx, wy, ww, wh, "#000000")
        c.rectangle(wx, wy, ww, wh)
        c.clip()
        box(c, wx, wy, ww, wh, mixc("#ffc89a", "#0d1830", night))
        box(c, wx, wy + wh * .55, ww, wh * .45, mixc("#ffdcae", "#14203a", night))
        if night > .5:
            circle(c, wx + 190, wy + 90, 30, "#f3efd8")
            glow(c, wx + 190, wy + 90, 120, "#c9d6ff", .4)
            stars(c, 12, wy + wh, t, .8, 3)
        else:
            sy = wy + wh * .95 - 170 * sun_up
            glow(c, wx + ww * .45, sy, 240, "#fff0c0", .9)
            circle(c, wx + ww * .45, sy, 46, "#fff6dc")
        blob(c, [(wx - 10, wy + wh), (wx + 60, wy + wh * .74), (wx + 140, wy + wh * .82), (wx + 230, wy + wh * .7), (wx + ww + 10, wy + wh * .8), (wx + ww + 10, wy + wh)], mixc("#c98a7a", "#0a1222", night))
    line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 12, mixc("#e9dcc2", "#1a282c", night))
    line(c, [(wx, wy + wh / 2), (wx + ww, wy + wh / 2)], 12, mixc("#e9dcc2", "#1a282c", night))
    box(c, wx - 34, wy + wh + 10, ww + 68, 26, mixc("#d9c8a8", "#1a282c", night), r=6)       # sill
    if night < .5:
        glow(c, wx + ww * .45, wy + wh * .6, 520, "#ffcf9a", .35)
    # wall clock
    cx, cy = 165, 790
    circle(c, cx, cy, 64, mixc("#3a3038", "#141c20", night))
    circle(c, cx, cy, 54, mixc("#f6ecd6", "#cfc6ae", night))
    return wx, wy, ww, wh, cx, cy


def clock_hands(c, cx, cy, hour, minute):
    ink = "#2a2026"
    a = TAU * minute
    line(c, [(cx, cy), (cx + math.sin(a) * 44, cy - math.cos(a) * 44)], 5, ink)
    a = TAU * hour / 12
    line(c, [(cx, cy), (cx + math.sin(a) * 28, cy - math.cos(a) * 28)], 8, ink)
    circle(c, cx, cy, 6, ink)


def furniture(c, night):
    wood = mixc("#a8724e", "#4a3330", night)
    box(c, -10, FLOOR, W + 20, H - FLOOR + 10, mixc("#c9a882", "#1c2226", night), tex=.2)
    chair(c, PX - 40, FLOOR, 520, 1, mixc("#6d7f5a", "#2b3330", night))
    for x in (540, 1040):                                        # table legs
        line(c, [(x, TOP + 30), (x + 6, FLOOR)], 28, mixc(wood, "#160e12", .35))
    box(c, 440, TOP, 700, 40, wood, r=8, tex=.25)
    return wood


def stirring(c, t, T):
    sky(c, [(0, "#25393d"), (1, "#25393d")])
    z = 1 + .04 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, W / 2, H / 2 + 30 * (z - 1) * 20, z)
        wx, wy, ww, wh, cx, cy = kitchen(c, t, 1)
        clock_hands(c, cx, cy, 3 + t * .5, t * .6)               # the night races by
        furniture(c, 1)
        jit = wob(t, .23, 4)
        p = pose(lean=12, head=18 + wob(t, 2.6, 2), arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=.175)
        j = person(c, PX, FLOOR, HH, p, mood=-.9, eyes="down", blink=1 if 2.1 < t < 2.25 else 0, arms="none", **HER)
        sh = (j["neck"][0] + HH * .03, j["neck"][1] + HH * .07)
        gx, gb = 640, TOP + jit * .4
        w = t * 5.2                                              # she stirs fast
        arm(c, sh, (500 + wob(t, 1.3, 6), TOP - 16), mixc(HER["coat"], "#2a1a20", .4), HER["skin"])     # far hand, tense on the table
        hx, hy = gx - 52 + 22 * math.cos(w), gb - 300 + 9 * math.sin(w)
        glass(c, gx, gb, 230, 285, t, mud=1, spin=t * 4.2, sink=0, icons=1,
              spoon=(hx + 8, hy + 6, gx + 46 * math.cos(w + .6), gb - 110 + 18 * math.sin(w + .6)))
        arm(c, sh, (hx, hy), HER["coat"], HER["skin"], L=HH * .215)         # near hand stirs
        for i in range(3):                                       # drips flung from the spoon
            k = (t * 1.8 + i / 3) % 1
            circle(c, gx + 90 + 80 * k, gb - 280 - 80 * k + 200 * k * k, 7 * (1 - k * .5), rgba(MUD, .8 * (1 - k)))
    tint(c, "#0c1a2a", .12)


def set_down(c, t, T):
    td = T.at("down")
    land = seg(t, 0, td + .15)
    off = seg(t, td + .35, td + 1.2)
    calm = seg(t, td, T.dur + 1.5)
    sky(c, [(0, "#243a40"), (.7, "#2c4547"), (1, "#2c4547")])
    glow(c, 540, 1150, 900, "#ffb46a", .22)
    stars_x = 0
    box(c, -10, 1180, W + 20, 800, "#4a3330", tex=.3)
    line(c, [(-10, 1180), (W + 10, 1180)], 6, "#6a4a40")
    glow(c, 540, 1500, 520, "#ffb46a", .12)
    line(c, [(120, 1640), (330, 1600)], 14, "#c9ccd6")             # the spoon, put down
    oval(c, 345, 1597, 30, 16, "#c9ccd6", rot=-.2)
    base = lerp(1360, 1500, land ** 1.5)
    q = clamp((t - td - .1) / .5)
    if 0 < q < 1:
        base += 6 * (1 - q) * math.sin(q * 20)
    spin = 4.2 * t - 2.6 * calm * t
    glass(c, 540, base, 440, 590, t, mud=1, spin=spin, sink=.12 * calm, icons=1, floor=1500)
    if q > 0:                                                    # a ring of the bump on the table
        oval(c, 540, 1504, 260 + 140 * q, 26 + 10 * q, (1, .9, .7, .25 * (1 - q)))
    # her hand, from the lower right, holding and then letting go
    hx = lerp(770, 1000, off)
    hy = base - 250 + 240 * off
    line(c, [(hx + 260, hy + 620), (hx + 60, hy + 90)], 170, "#a04e32")
    blob(c, [(hx - 30, hy - 70), (hx + 70, hy - 90), (hx + 110, hy + 10), (hx + 80, hy + 110), (hx - 20, hy + 90)], HER["skin"], shade=(.6, .5, .3))
    grip = 1 - seg(t, td + .2, td + .55)
    for i in range(4):
        fy = hy - 46 + i * 36
        L = 96 - 10 * abs(i - 1.3)
        line(c, [(hx, fy), (hx - L * .7 * grip - 20, fy + 4), (hx - L * grip - 26 * (1 - grip), fy + 22 + 14 * (1 - grip))], 32, mixc(HER["skin"], "#5a321f", .12 * i))
    line(c, [(hx + 30, hy - 70), (hx - 30, hy - 110 + 30 * (1 - grip))], 32, HER["skin"])  # thumb
    tint(c, "#0c1a2a", .08)


def dawn(c, t, T):
    tc = T.at("clear")
    sink = seg(t, 0, tc + .4) ** .8
    mud = 1 - seg(t, .2, tc + .6)
    up = seg(t, 0, T.dur)
    shine = seg(t, tc, tc + 1.0)
    sky(c, [(0, "#93ad94"), (1, "#93ad94")])
    with layer(c):
        wx, wy, ww, wh, cx, cy = kitchen(c, t, .1 * (1 - up), sun_up=up)
        clock_hands(c, cx, cy, 7 + t * .01, t * .01)              # time is ordinary again
        furniture(c, 0)
        relax = seg(t, .3, 2.0)
        p = mixpose(pose(lean=12, head=18, arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=.175),
                    pose(lean=-6, head=-8 + wob(t, 3.5, 2), arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=.175), relax)
        j = person(c, PX, FLOOR, HH, p, mood=lerp(-.2, 1, seg(t, tc - .3, tc + .8)), eyes="closed" if t < tc + .1 else "open",
                   blink=1 if tc + 1.6 < t < tc + 1.75 else 0, arms="none", **{**HER, "coat": "#d8744a"})
        sh = (j["neck"][0] + HH * .02, j["neck"][1] + HH * .045)
        gx, gb = 670, TOP
        arm(c, sh, (lerp(560, 520, relax), TOP - 20), "#9a5236", HER["skin"])        # hands rest on the table
        glass(c, gx, gb, 230, 290, t, mud=mud, spin=1.2 * (1 - sink) * t, sink=sink, icons=1, light=shine)
        line(c, [(470, TOP + 12), (560, TOP + 4)], 9, "#c9ccd6")      # spoon left alone
        arm(c, sh, (lerp(600, 470, relax), TOP - 14), "#d8744a", HER["skin"])
        if shine > 0:                                          # sun through the clear glass, onto her face
            hx, hy = j["head"]
            with layer(c, .5 * shine):
                poly(c, [(wx + ww * .3, wy + wh * .75), (wx + ww * .6, wy + wh * .75), (gx + 70, gb - 150), (gx - 30, gb - 150)], (1, .92, .7, .28))
            glow(c, hx + 40, hy + 10, 190, "#ffe6b0", .45 * shine)
            for i in range(5):                                 # a small rainbow on the table
                oval(c, 820 + i * 12, TOP + 20, 50, 8, rgba(["#ff8a7a", "#ffd27a", "#9ae0a0", "#8ac8ff", "#c8a0ff"][i], .5 * shine))
        bk = seg(t, tc + .3, tc + 1.4)
        if bk > 0:                                             # a bird lands on the sill
            tx, ty = wx + ww * .7, wy + wh + 2
            bird(c, lerp(1100, tx, bk), lerp(760, ty, bk) - 60 * math.sin(math.pi * bk), 34, flap=t * 5, col="#4a3440", face=-1, sit=bk >= .98)
    with layer(c):                                             # specks in the sunlight, below the words
        c.rectangle(0, 680, W, H)
        c.clip()
        snow(c, -t, 26, .35 * up, 9, "#fff0c8", 30)


SHOTS = [Shot(stirring, sents=(0,), text="top"), Shot(set_down, sents=(1,), text="top"), Shot(dawn, sents=(2,), text="top")]
