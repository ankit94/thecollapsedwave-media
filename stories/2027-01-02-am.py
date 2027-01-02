"""You save the good plates for guests. The good plates ARE the care he saves for others. 1: late at night he eats cold
leftovers straight from the pot at the counter, while the good plates sit behind glass and the table stands bare.
2: he sets a good plate on the table on "set", and on "one" a candle lights and warms his face.
3: he sits at his own set table, candle, flower, food, smiling; the cat hops onto the other chair like a guest."""
from cine import *
from story_reel import Shot

QUOTE = "You save the good plates for guests. Tonight, set the table for one. You count too."
CREDITS = "Eckhart Tolle|Thich Nhat Hanh"
MOOD = "hopeful"
COVER = 0.8

HIM = dict(coat="#b85a3c", pants="#3d3a4a", skin="#c08a66", hair="#c9c4bc", hairdo="short", shoes="#2a2026", beard="#c9c4bc", build=1.05, coat_len=.08)
GY, FLOOR, HH = 1660, 1430, 720
CREAM, RIM, SAGE = "#f3ecdc", "#3f6f8a", "#6f8a72"
TX, TOP = 430, GY - 285            # table centre, table top


def plate(c, x, y, r, tilt=.28, food=0.0):
    oval(c, x, y + r * tilt * .25, r * 1.02, r * tilt * 1.05, (0, 0, 0, .18))
    oval(c, x, y, r, r * tilt, CREAM, .05)
    c.save(); c.translate(x, y); c.scale(1, tilt)
    c.arc(0, 0, r * .86, 0, TAU); c.set_source_rgba(*rgba(RIM)); c.set_line_width(r * .06); c.stroke()
    c.restore()
    oval(c, x, y, r * .6, r * tilt * .6, mixc(CREAM, "#d8cfbc", .5))
    if food > 0:
        k = food
        blob(c, [(x - r * .45 * k, y), (x - r * .2, y - r * .22 * k), (x + r * .25, y - r * .2 * k), (x + r * .45 * k, y)], "#e59a4a", .2)
        for dx, col in ((-.25, "#6f9a4a"), (.1, "#8ab04e"), (.3, "#c8453a")):
            circle(c, x + r * dx, y - r * .12 * k, r * .13 * k, col)


def candle(c, x, y, lit, t):
    box(c, x - 14, y - 110, 28, 110, "#f6efe0", 6)
    box(c, x - 30, y - 8, 60, 12, "#c9a24a", 4)
    line(c, [(x, y - 110), (x, y - 122)], 3, "#2a2020")
    if lit > 0:
        f = lit * (1 + .06 * wob(t, .23, 1))
        glow(c, x, y - 140, 520 * lit, "#ffc46e", .55 * lit)
        blob(c, [(x, y - 122), (x - 11 * f, y - 136 * 1), (x + wob(t, .31, 3), y - 122 - 46 * f), (x + 11 * f, y - 136)], "#ffd27a")
        blob(c, [(x, y - 124), (x - 5 * f, y - 134), (x, y - 122 - 26 * f), (x + 5 * f, y - 134)], "#fff6d8")


def cabinet(c, t, warm):
    """Glass-front cabinet on the left wall with the good plates on display."""
    x0, y0, w, h = 90, 700, 330, 470
    with solid(c, rim=.5, shadow=(18, 12, 18, .35)) as g:
        box(g, x0 - 20, y0 - 30, w + 40, h + 50, mixc("#5a4032", "#8a5e40", warm), 8, tex=.3)
        box(g, x0, y0, w, h, mixc("#2a2e3c", "#4a3a34", warm), 4)
        for sy in (y0 + 150, y0 + 310, y0 + h - 6):
            box(g, x0, sy, w, 10, mixc("#6a4c3a", "#a0704c", warm), 2)
        for i, sy in enumerate((y0 + 150, y0 + 310)):
            for k in range(3):
                px = x0 + 60 + k * 105
                circle(g, px, sy - 52, 48, CREAM, .05)
                c2 = g
                c2.new_sub_path(); c2.arc(px, sy - 52, 40, 0, TAU); c2.set_source_rgba(*rgba(RIM)); c2.set_line_width(4); c2.stroke()
                circle(g, px, sy - 52, 26, mixc(CREAM, "#d8cfbc", .5))
        for k in range(4):                                   # glasses on the bottom shelf
            gx = x0 + 50 + k * 75
            blob(g, [(gx - 22, y0 + h - 110), (gx + 22, y0 + h - 110), (gx + 16, y0 + h - 60), (gx - 16, y0 + h - 60)], (.85, .9, 1, .45))
            line(g, [(gx, y0 + h - 60), (gx, y0 + h - 14)], 5, (.85, .9, 1, .6))
            oval(g, gx, y0 + h - 12, 20, 5, (.85, .9, 1, .6))
        line(g, [(x0 + w / 2, y0), (x0 + w / 2, y0 + h)], 10, mixc("#5a4032", "#8a5e40", warm))
    for k in range(3):                                       # glass sheen
        line(c, [(x0 + 30 + k * 110, y0 + 20), (x0 + 90 + k * 110, y0 + h - 30)], 14, (1, 1, 1, .07))


def kitchen(c, t, warm):
    light(lerp(.62, -.35, warm), lerp(-.6, -.75, warm), mixc("#b9c8ea", "#ffd79a", warm), mixc("#151a2c", "#3a2433", warm))
    room(c, FLOOR, mixc("#3f5458", "#7f8a6a", warm), mixc("#3a3034", "#6a4636", warm))
    # window on the right: the city at night
    wx, wy, ww, wh = 730, 700, 260, 330
    box(c, wx - 22, wy - 22, ww + 44, wh + 56, mixc("#2c3442", "#7a6248", warm), 8)
    c.save(); c.rectangle(wx, wy, ww, wh); c.clip()
    sky(c, [(0, "#121a36"), (1, "#2e3c6a")])
    sun_disc(c, wx + 170, wy + 80, 26, "#f4f2e6", "#9fb2e8", .5)
    r = random.Random(5)
    for i in range(6):
        bx, bh = wx + i * 48 - 10, r.uniform(90, 200)
        box(c, bx, wy + wh - bh, 44, bh, "#1a2240")
        for yy in range(int(wy + wh - bh + 14), wy + wh - 10, 26):
            if r.random() < .5:
                box(c, bx + 10, yy, 10, 12, "#ffd48a")
    c.restore()
    line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 12, mixc("#2c3442", "#7a6248", warm))
    window_light(c, 470, FLOOR + 40, 360, 160, -1.0, mixc("#a9bcff", "#ffe0a8", warm), .30)
    cabinet(c, t, warm)
    # counter along the back, right side
    with solid(c, rim=.5, shadow=(-16, 10, 14, .3)) as g:
        box(g, 540, 1150, 560, 30, mixc("#c9c2b4", "#f0dcc0", warm), 6, tex=.2)
        box(g, 555, 1178, 530, FLOOR + 30 - 1178, mixc("#4c5a5c", "#8a6a50", warm), 4, tex=.25)
        for dx in (0, 180, 360):
            box(g, 575 + dx, 1205, 160, FLOOR - 1215, mixc("#566668", "#9a7a5a", warm), 6, tex=.2)
            circle(g, 655 + dx, 1230, 7, "#c9a24a")
        box(g, 620, 1120, 200, 32, "#2a2a30", 4)            # stove top
        for q in (660, 780):
            oval(g, q, 1126, 40, 8, "#4a4a52")


def cat(c, t, x, y, s, face=1, hop=0.0):
    """An orange cat sitting at (x, y); hop lifts it."""
    y -= hop
    br = 1 + .03 * wob(t, 2.4, 1)
    with solid(c, rim=.8, shadow=(-14 * face, 8, 10, .3)) as g:
        tube(g, [(x - face * s * .35, y - s * .05), (x - face * s * .75, y - s * .2), (x - face * s * (.7 + .08 * wob(t, 1.7, 1)), y - s * .6)], [s * .14, s * .12, s * .08], "#d9823e")
        blob(g, [(x - face * s * .42, y), (x - face * s * .38, y - s * .45 * br), (x, y - s * .78 * br), (x + face * s * .26, y - s * .45), (x + face * s * .3, y)], "#e08a4a", .25)
        circle(g, x + face * s * .12, y - s * .88 * br, s * .27, "#e08a4a", .2)
        for d in (-.08, .28):
            poly(g, [(x + face * s * (d - .07), y - s * 1.02), (x + face * s * (d + .02), y - s * 1.28), (x + face * s * (d + .11), y - s * 1.02)], "#d47c3e")
        bl = 1 if 1.2 < t % 3.4 < 1.34 else 0
        for d in (.08, .26):
            if bl:
                line(g, [(x + face * s * (d - .04), y - s * .9), (x + face * s * (d + .04), y - s * .9)], 3, "#3a2024")
            else:
                oval(g, x + face * s * d, y - s * .91, s * .035, s * .05, "#2a1a1c")
        poly(g, [(x + face * s * .33, y - s * .84), (x + face * s * .37, y - s * .8), (x + face * s * .30, y - s * .8)], "#c65a5a")


def chair_at(c, x, face, col="#7a5540"):
    with solid(c, rim=.6, shadow=(-14, 8, 12, .3)) as g:
        chair(g, x, GY, 420, face, col)


def bare_table(c, warm, things=0.0, t=0.0, food=0.0, lit=0.0, flower_k=0.0, plate_k=1.0, plate_xy=None):
    contact(c, TX, GY + 4, 200, 20, .45)
    with solid(c, rim=.7, shadow=(-16, 10, 14, .35)) as g:
        table(g, TX, GY, 330, 285, mixc("#6a4634", "#9a6a48", warm))
    if plate_k > 0:
        px, py = plate_xy or (TX - 30, TOP + 2)
        with solid(c, rim=.6) as g:
            plate(g, px, py, 80, .26, food)
            if food > 0:
                line(g, [(px + 100, py + 2), (px + 104, py - 10)], 0, (0, 0, 0, 0))
    if flower_k > 0:
        with solid(c, rim=.6) as g:
            blob(g, [(TX + 92, TOP + 2), (TX + 88, TOP - 60), (TX + 118, TOP - 60), (TX + 114, TOP + 2)], (.8, .9, 1, .5))
            flower(g, TX + 103, TOP - 40, 120, "#f2b24a", flower_k, wob(t, 3, .3), "#5a7a4a")
    if lit >= 0:
        candle(c, TX + 45, TOP + 2, lit, t)


def counter_night(c, t, T):
    """He eats cold leftovers from the pot at the counter; the good plates sit behind glass."""
    z = 1.0 + .045 * seg(t, 0, T.dur)
    cam(c, 560, 1080, z)
    c.translate(560 - W / 2, 1080 - H / 2)
    kitchen(c, t, 0)
    glow(c, 990, 1160, 300, "#a9c4ff", .25)                 # cold light from the window
    cat(c, t, 1000, 1152, 110, -1)
    chair_at(c, TX - 190, 1)
    chair_at(c, TX + 190, -1)
    bare_table(c, 0, plate_k=0, lit=-1)
    ph = (t % 2.2) / 2.2                                     # fork to mouth, chew, back to the pot
    up = seg(ph, .05, .28) * (1 - seg(ph, .45, .7))
    p = pose(lean=14, head=16 - 8 * up, arm=(lerp(30, 20, up), lerp(60, 140, up)), arm2=(48, 76), leg=(4, 4), leg2=(-6, 4))
    x = 760
    contact(c, x, GY + 4, 120, 16, .5)
    with solid(c, rim=.9, rimw=9, shadow=(-30, 12, 18, .4)) as g:
        j = person(g, x, GY, HH, p, face=1, mood=-.55, eyes="down", blink=1 if 1.7 < t % 3.1 < 1.85 else 0, hands="fist", **HIM)
        hx, hy = j["hand2"]                                  # the pot
        box(g, hx - 10, hy - 70, 160, 96, "#a8aeb8", 12, tex=.2, shade=(.5, .5, .5))
        oval(g, hx + 70, hy - 70, 80, 14, "#5a5e66")
        oval(g, hx + 70, hy - 70, 68, 10, "#c9a062")
        line(g, [(hx - 10, hy - 30), (hx - 60, hy - 24)], 12, "#2a2a30")
        fx, fy = j["hand"]
        line(g, [(fx, fy), (fx + 26, fy - 40 - 20 * (1 - up))], 6, "#c9ccd4")
    with solid(c, rim=.4, blur=8) as g:                      # a plant close to the lens
        for i in range(7):
            a = math.radians(-130 + i * 16 + wob(t, 4, 2, i * .2))
            tube(g, [(W + 20, H + 20), (W + 20 + math.cos(a) * 160, H - 100 + math.sin(a) * 150), (W + 20 + math.cos(a) * 320, H - 120 + math.sin(a) * 260)], [22, 56, 8], "#2f4a3e")
    motes(c, t, 18, "#c9d6ff", .35, 700, 1600, 8)


def setting(c, t, T):
    """He sets a good plate on the table on "set"; on "one" the candle lights and warms his face."""
    ts, to = T.at("set"), T.at("one")
    lit = seg(t, to - .05, to + .35)
    warm = .55 * lit
    z = 1.32 + .05 * seg(t, 0, T.dur)
    cam(c, 420, 1180, z)
    c.translate(420 - W / 2, 1180 - H / 2)
    kitchen(c, t, warm)
    chair_at(c, TX + 190, -1)
    down = seg(t, ts - .5, ts + .1)
    strike = seg(t, to - .6, to - .1)
    rel, rel2 = seg(t, ts + .25, ts + .8), seg(t, to + .35, to + .9)
    p = pose(lean=lerp(8, 24, down) - 10 * strike, head=lerp(4, 22, max(down * (1 - strike), .6 * strike)) - 10 * rel2,
             arm=(lerp(lerp(70, 62, down), 18, rel), lerp(lerp(50, 20, down), 30, rel)),
             arm2=(lerp(lerp(30, 50, strike), 60, rel2), lerp(lerp(40, 80, strike), 90, rel2)), leg=(4, 4), leg2=(-6, 4))
    x = TX - 120
    with solid(c, rim=.95, rimw=9, shadow=(-30, 12, 18, .4)) as g:
        j = person(g, x, GY, HH, p, face=1, mood=lerp(-.2, .8, lit), eyes="open", blink=1 if 1.0 < t < 1.14 else 0, hands="open", **HIM)
    hx, hy = j["hand"]
    pl = (lerp(hx + 40, TX - 30, down), lerp(hy - 6, TOP + 2, down))
    bare_table(c, warm, t=t, lit=lit, plate_xy=pl)
    with solid(c, rim=.95, rimw=9) as g:                     # near arm again, over the plate
        person(g, x, GY, HH, p, face=1, mood=lerp(-.2, .8, lit), arms="near", hands="open", **HIM)
    mx, my = j["hand2"]
    if strike > 0 and lit < 1:                               # the match
        wx_, wy_ = TX + 45, TOP - 122
        ex, ey = lerp(mx + 32, wx_ - 4, strike), lerp(my - 30, wy_ - 6, strike)
        line(c, [(mx, my), (ex, ey)], 5, "#e9d8b0")
        glow(c, ex, ey, 90, "#ffb860", .7 * strike)
        circle(c, ex, ey, 8 * strike, "#ffe4a0")
    motes(c, t, 20, mixc("#c9d6ff", "#ffe0b0", lit), .4, 700, 1600, 8)


def dinner(c, t, T):
    """He sits at his own set table and eats, smiling; the cat hops onto the other chair like a guest."""
    tc = T.at("count")
    warm = .55 + .45 * seg(t, 0, 1.2)
    z = 1.2 + .06 * seg(t, 0, T.dur)
    cam(c, 440, 1270, z)
    c.translate(440 - W / 2, 1270 - H / 2)
    kitchen(c, t, warm)
    hop = seg(t, tc - .35, tc + .05)
    arc = math.sin(math.pi * hop) * 160
    cx = lerp(900, TX + 200, hop)
    cy = lerp(1152, GY - 190, hop)
    chair_at(c, TX + 190, -1)
    chair_at(c, TX - 190, 1)
    ph = (t % 2.6) / 2.6
    up = seg(ph, .1, .3) * (1 - seg(ph, .5, .75))
    p = pose(lean=2, head=4 - 6 * up, arm=(lerp(50, 30, up), lerp(60, 130, up)), arm2=(60, 40), leg=(84, 82), leg2=(80, 76), seat=.24)
    x = TX - 200
    with solid(c, rim=1, rimw=9, shadow=(-30, 12, 18, .35)) as g:
        j = person(g, x, GY, HH, p, face=1, mood=1, eyes="closed" if up > .6 else "open", blink=1 if .9 < t % 3.3 < 1.04 else 0, hands="fist", **HIM)
    bare_table(c, warm, t=t, food=1, lit=1, flower_k=1)
    with solid(c, rim=1, rimw=9) as g:
        j = person(g, x, GY, HH, p, face=1, mood=1, arms="near", hands="fist", **HIM)
        fx, fy = j["hand"]
        line(g, [(fx, fy), (fx + 24, fy - 36 - 14 * (1 - up))], 6, "#c9ccd4")
    cat(c, t, cx, cy - arc, 110, -1)
    shafts(c, t, 700, 1300, -400, "#ffe4b8", .12 * warm, n=3, soft=220)
    motes(c, t, 30, "#ffe8c0", .5, 700, 1700, 9)


dinner.fast = lambda t, T: T.at("count") - .35 < t < T.at("count") + .05
SHOTS = [Shot(counter_night, sents=(0,), text="top"), Shot(setting, sents=(1,), text="top"), Shot(dinner, sents=(2,), text="top")]
