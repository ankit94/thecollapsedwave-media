"""You knock and wait for someone to let you in... The door IS the permission she is waiting for.
Shot 1: in a cool slate alley she knocks on a petrol-teal door, paint box in hand; nobody comes, a
pigeon strolls past. Shot 2: close on the brass handle; her hand presses it and warm light cracks
through. Shot 3: from inside, the door swings wide onto a sunny studio where an easel was already
waiting; she walks in and her first strokes bloom across the canvas."""
from storykit import *
from story_reel import Shot

QUOTE = "You knock and wait for someone to let you in. Try the handle. It was never locked."
CREDITS = "Rumi|Neville Goddard"
MOOD = "bold"
COVER = 1.2
HER = dict(coat="#e8664f", pants="#3d2f4f", skin="#7a4a33", hair="#dcd8e2", hairdo="curly", shoes="#2a2030")
TEAL, BRASS = "#1f6b6e", "#d9a441"
GROUND = 1600
_probe = cairo.Context(cairo.ImageSurface(cairo.FORMAT_ARGB32, 4, 4))


def knock_pose(tap, sag):
    a = lerp(70, 84, tap)
    p = pose(lean=4 + 4 * sag, head=8 + 16 * sag, arm=(lerp(a, 12, sag), lerp(62, 10, sag)), arm2=(-4, 6), leg=(4, 4), leg2=(-8, 4))
    return p


DOOR_X = person(_probe, 400, GROUND, 500, knock_pose(1, 0), **HER)["hand"][0] + 14


def door(c, x0, y0, w, h, col=TEAL, lever=0.0):
    box(c, x0 - 34, y0 - 34, w + 68, h + 34, "#3c3f58", r=6, tex=.3)
    box(c, x0, y0, w, h, col, tex=.22, shade=(-1, .2, .35))
    dk = mixc(col, "#0c1430", .35)
    for (py, ph) in ((.06, .4), (.52, .42)):
        box(c, x0 + w * .14, y0 + h * py, w * .72, h * ph, mixc(col, "#ffffff", .06), r=6)
        line(c, [(x0 + w * .14, y0 + h * (py + ph)), (x0 + w * .86, y0 + h * (py + ph))], 6, dk, smooth=False)
        line(c, [(x0 + w * .86, y0 + h * py), (x0 + w * .86, y0 + h * (py + ph))], 6, dk, smooth=False)
    # brass handle near the free edge
    hx, hy = x0 + w * .86, y0 + h * .5
    box(c, hx - 14, hy - 40, 28, 110, BRASS, r=12, shade=(-1, -.5, .4))
    c.save()
    c.translate(hx, hy - 12)
    c.rotate(math.radians(180 - 30 * lever))
    line(c, [(0, 0), (60, 0)], 16, BRASS)
    c.restore()
    circle(c, hx, hy - 12, 13, mixc(BRASS, "#ffffff", .2))
    oval(c, hx, hy + 44, 6, 11, "#1a1626")


def knocking(c, t, T):
    sky(c, [(0, "#5d647e"), (.45, "#737a94"), (.8, "#868ba3"), (1, "#868ba3")])
    glow(c, 140, 820, 520, "#b7bdd6", .25)
    for y in range(720, GROUND, 58):                    # faint brick courses, kept below the words
        line(c, [(-20, y), (W + 20, y)], 3, (0.25, 0.28, 0.42, .25), smooth=False)
        for i in range(10):
            x = ((y // 58) % 2) * 60 + i * 120
            line(c, [(x, y), (x, y + 58)], 3, (0.25, 0.28, 0.42, .2), smooth=False)
    dw, dh = 300, 780
    z = lerp(1.24, 1.32, seg(t, 0, T.dur))
    c.save()
    cam(c, 600, GROUND - 680 / z, z)
    door(c, DOOR_X, GROUND - dh, dw, dh)
    box(c, -40, GROUND, W + 80, H - GROUND + 40, "#3e3a52", tex=.35)
    line(c, [(-20, GROUND + 4), (W + 20, GROUND + 4)], 8, "#2c2940", smooth=False)
    box(c, DOOR_X - 10, GROUND + 6, dw + 20, 30, "#8a5a48", r=6, tex=.4)   # doormat
    # a drooping potted plant beside the door
    px = DOOR_X + dw + 80
    poly(c, [(px - 44, GROUND), (px - 54, GROUND - 78), (px + 54, GROUND - 78), (px + 44, GROUND)], "#b5604a", tex=.25)
    for i, a in enumerate((-50, -20, 15, 45)):
        tip = (px + a * 2.2, GROUND - 120 + abs(a) * 1.3 + wob(t, 3, 4, i * .3))
        line(c, [(px, GROUND - 78), (px + a * .9, GROUND - 160), tip], 9, "#6c8a5c")
    # timing: three knocks before "wait", then her arm drops
    tw = T.at("wait")
    sag = seg(t, tw, tw + .7)
    ph = (t / .42) % 1 if t < tw else 1.0
    tap = math.sin(math.pi * clamp(ph / .5)) if ph < .5 else 0.0
    tap = tap * (1 - sag)
    p = knock_pose(tap, sag)
    breath = wob(t, 3.2, 1.5)
    p["lean"] += breath
    x = 400
    # paint box in the far hand (behind her)
    j = person(_probe, x, GROUND, 500, p, **HER)
    hx, hy = j["hand2"]
    bw = 130
    suitcase(c, hx, hy + bw * .68 * 1.2 + 4, bw, "#9a6a42")
    for k, col in enumerate(("#f2b84b", "#e8664f", "#3f9aa0")):
        circle(c, hx - 30 + k * 30, hy + 70, 9, col)
    j = person(c, x, GROUND, 500, p, mood=lerp(-.3, -.85, sag), eyes="down" if sag > .6 else "open",
               blink=1 if 1.0 < t < 1.12 else 0, **HER)
    if tap > .6:                                        # knock rings on the door
        kx, ky = DOOR_X + 6, j["hand"][1]
        for r in (26, 46):
            c.save()
            c.set_line_width(5)
            c.set_source_rgba(1, .95, .8, .7 * (tap - .6) / .4)
            c.arc(kx, ky, r, -.9, .9)
            c.stroke()
            c.restore()
    # a pigeon strolls by, unbothered
    bx = 1000 - 90 * t
    bird(c, bx, GROUND + 4 + abs(math.sin(t * 6)) * -4, 40, col="#55546e", face=-1, sit=True)
    # a few leaves blowing low across the alley
    for i in range(5):
        lx = (i * 260 + 180 * t) % (W + 120) - 60
        oval(c, lx, 1640 + (i * 47) % 100 + wob(t, 1.6, 12, i * .4), 14, 6, "#c98a5a", rot=70 * math.sin(t * 2 + i))
    c.restore()


def handle(c, t, T):
    th = T.at("handle")
    press = seg(t, th - .35, th + .05)
    crack = seg(t, th, th + .9)
    sky(c, [(0, "#16585b"), (1, "#1f6b6e")], tex=.2)
    edge = 830
    box(c, -40, -40, edge + 40, H + 80, TEAL, tex=.22, shade=(-1, .1, .4))
    box(c, edge, -40, W - edge + 40, H + 80, "#2e3148", tex=.3)
    dk = mixc(TEAL, "#0c1430", .38)
    box(c, 90, -60, 600, 660, mixc(TEAL, "#ffffff", .05), r=10)
    line(c, [(90, 600), (690, 600)], 10, dk, smooth=False)
    line(c, [(690, -60), (690, 600)], 10, dk, smooth=False)
    box(c, 90, 1330, 600, 700, mixc(TEAL, "#ffffff", .05), r=10)
    for i in range(6):                                  # wood grain on the middle rail
        y = 760 + i * 95
        line(c, [(30, y + wob(i, 3, 8)), (300, y + 12), (560, y - 6), (800, y + 10)], 3, (0.07, 0.25, 0.27, .4))
    # the light leaking through the gap
    gap = 4 + 40 * crack
    if crack > 0:
        glow(c, edge + gap / 2, 1000, 900 * crack + 60, "#ffcf7a", .9 * crack)
        glow(c, edge + gap / 2, 1100, 300, "#fff0c8", .7 * crack)
        box(c, edge, -40, gap, H + 80, mixc("#ffd98c", "#fff6dc", crack))
        for i in range(10):                             # dust motes in the beam
            mx = edge + 60 + (i * 53 + t * 40) % 260
            my = 700 + (i * 137) % 700 + wob(t, 2.5, 20, i * .3)
            circle(c, mx, my, 4, (1, .93, .7, .7 * crack))
    # handle plate and lever (big, close)
    hx, hy = 640, 1040
    box(c, hx - 46, hy - 130, 92, 360, BRASS, r=40, tex=.15, shade=(-1, -.4, .45))
    oval(c, hx, hy + 150, 18, 34, "#1a1626")
    ang = math.radians(180 - 34 * press)
    c.save()
    c.translate(hx, hy)
    c.rotate(ang)
    line(c, [(0, 0), (250, 0), (285, 18)], 54, mixc(BRASS, "#ffffff", .08))
    line(c, [(10, -14), (240, -14)], 8, (1, 1, 1, .35))
    c.restore()
    circle(c, hx, hy, 46, mixc(BRASS, "#fff0c8", .25), shade=(-1, -1, .4))
    end = (hx + math.cos(ang) * 210, hy + math.sin(ang) * 210)
    # her hand arrives and wraps the lever
    reach = seg(t, 0, th - .45)
    gx, gy = lerp(end[0] - 260, end[0], reach), lerp(end[1] + 520, end[1], reach)
    line(c, [(gx - 520, gy + 900), (gx - 120, gy + 140)], 190, HER["coat"])
    for i in range(4):
        line(c, [(gx - 150, gy + 120 - i * 6), (gx - 70 + i * 4, gy + 40)], 28, mixc(HER["coat"], "#1b1238", .08 * i))
    blob(c, [(gx - 120, gy + 110), (gx - 70, gy - 30), (gx + 50, gy - 50), (gx + 110, gy - 10), (gx + 90, gy + 70), (gx - 20, gy + 130)],
         HER["skin"], shade=(-.6, -.6, .35))
    for i in range(4):                                  # fingers curl over the top of the lever
        fx = gx - 40 + i * 42
        line(c, [(fx, gy - 30), (fx + 14, gy - 60), (fx + 30, gy - 40)], 30, mixc(HER["skin"], "#2a1418", .06 * i))


def studio(c, t, T):
    tn, tl = T.at("never"), T.at("locked")
    sw = seg(t, 0, tn - .1)                             # the door swings in
    walk_k = seg(t, .25, tn + .35)
    paint = seg(t, tl - .15, T.dur - .6)
    sky(c, [(0, "#f2dcb4"), (.5, "#f7e7c9"), (1, "#f4dcb2")])
    z = lerp(1.06, 1.1, seg(t, 0, T.dur))
    c.save()
    cam(c, 540, GROUND - 640 / z, z)
    # tall window at the right, sun pouring in
    box(c, 820, 700, 170, 560, "#fff2cc", r=6)
    line(c, [(905, 700), (905, 1260)], 10, "#c99a6a", smooth=False)
    line(c, [(820, 980), (990, 980)], 10, "#c99a6a", smooth=False)
    glow(c, 900, 980, 700, "#ffd27a", .55)
    poly(c, [(820, 1260), (990, 1260), (700, GROUND), (260, GROUND)], (1, .86, .5, .28))
    # floorboards
    box(c, -40, GROUND, W + 80, H - GROUND + 40, "#b97f57", tex=.3)
    for i in range(9):
        line(c, [(540 + (i - 4) * 60, GROUND), (540 + (i - 4) * 260, H + 20)], 3, (0.45, .26, .17, .45), smooth=False)
    line(c, [(-20, GROUND), (W + 20, GROUND)], 10, "#8c5a3c", smooth=False)
    # doorway on the left showing the grey alley outside
    dx0, dx1, dy = 90, 400, GROUND - 780
    box(c, dx0 - 30, dy - 30, dx1 - dx0 + 60, 810, "#c99a6a", r=4)
    box(c, dx0, dy, dx1 - dx0, 780, mixc("#737a94", "#a7abc0", walk_k * .5), tex=.2)
    for y in range(dy + 40, GROUND, 58):
        line(c, [(dx0, y), (dx1, y)], 3, (0.25, 0.28, 0.42, .25), smooth=False)
    poly(c, [(dx0, GROUND), (dx1, GROUND), (dx1 + 60, GROUND + 80), (dx0 - 30, GROUND + 80)], (1, .86, .5, .3 * sw))
    # easel with a canvas that was already waiting
    ex, ey = 760, GROUND
    line(c, [(ex - 110, ey), (ex - 10, 940)], 14, "#7a4f34")
    line(c, [(ex + 110, ey), (ex + 10, 940)], 14, "#7a4f34")
    line(c, [(ex, ey - 20), (ex + 6, 940)], 12, "#6a432c")
    cx0, cy0, cw, ch = ex - 150, 1000, 300, 320
    box(c, cx0, cy0, cw, ch, "#fbf7ee", r=4, shade=(-1, .2, .2))
    line(c, [(ex - 160, cy0 + ch + 8), (ex + 160, cy0 + ch + 8)], 14, "#7a4f34", smooth=False)
    # her painting: strokes bloom one after another
    strokes = [("#e8664f", [(.1, .75), (.35, .55), (.6, .62), (.9, .4)], 40),
               ("#f2b84b", [(.12, .3), (.4, .22), (.7, .28), (.88, .2)], 34),
               ("#1f6b6e", [(.08, .9), (.4, .86), (.9, .9)], 36),
               ("#f49ac1", [(.2, .5), (.5, .42), (.8, .5)], 26),
               ("#5f8f5a", [(.15, .62), (.3, .7), (.55, .76)], 22)]
    for i, (col, pts, w) in enumerate(strokes):
        k = seg(paint, i * .14, i * .14 + .3)
        if k <= 0:
            continue
        n = max(2, int(2 + (len(pts) - 2) * k + .999))
        sub = [(cx0 + cw * px, cy0 + ch * py) for px, py in pts[:n]]
        if n < len(pts) or k < 1:
            a, b = sub[-2], (cx0 + cw * pts[min(n, len(pts)) - 1][0], cy0 + ch * pts[min(n, len(pts)) - 1][1])
            sub[-1] = (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
        line(c, sub, w, col)
    circle(c, cx0 + cw * .72, cy0 + ch * .2, 34 * seg(paint, .5, .8), "#fff0b0")
    # potted plant on the floor, perking up
    px = 970 - 30
    poly(c, [(px - 40, GROUND), (px - 50, GROUND - 70), (px + 50, GROUND - 70), (px + 40, GROUND)], "#b5604a", tex=.25)
    for i, a in enumerate((-40, -14, 12, 38)):
        line(c, [(px, GROUND - 70), (px + a * .6, GROUND - 160), (px + a * 1.2, GROUND - 210 + wob(t, 3, 5, i * .3))], 9, "#5f8f5a")
    # her: from the doorway to the easel
    x = lerp(250, 520, walk_k)
    if walk_k < 1:
        p = walk(t * 1.1)
        p["arm2"] = (-6, 8)
    else:
        p = mixpose(pose(lean=2, head=-4), pose(lean=8, head=-6, arm=(118 + wob(t, .5, 10 * clamp(paint * 3)), 8), arm2=(-6, 8)),
                    seg(t, tl - .4, tl))
    light_k = .55 + .45 * walk_k
    her = {**HER, "coat": mixc("#9a7a86", HER["coat"], light_k), "skin": mixc("#5a4048", HER["skin"], light_k)}
    j = person(_probe, x, GROUND, 500, p, **her)
    hx, hy = j["hand2"]
    if walk_k < .98:
        suitcase(c, hx, hy + 130 * .68 * 1.2 + 4, 130, "#9a6a42")
    else:
        suitcase(c, 440, GROUND, 130, "#9a6a42")
    j = person(c, x, GROUND, 500, p, mood=lerp(.1, 1, walk_k), eyes="open", blink=1 if 2.6 < t < 2.72 else 0, **her)
    if walk_k >= 1:
        hx, hy = j["hand"]
        ang = math.atan2(hy - j["neck"][1], hx - j["neck"][0])
        tip = (hx + math.cos(ang) * 70, hy + math.sin(ang) * 70)
        line(c, [(hx - math.cos(ang) * 30, hy - math.sin(ang) * 30), tip], 9, "#7a4f34")
        circle(c, tip[0], tip[1], 9, "#e8664f")
    # the door leaf swinging toward us, hinged at the left of the doorway
    fx = lerp(dx1, -70, sw)
    d = 70 * sw
    if abs(fx - dx0) > 4:
        poly(c, [(dx0, dy), (fx, dy - d), (fx, GROUND + 14 + d * .6), (dx0, GROUND + 14)], mixc(TEAL, "#2a8a8c", sw * .4), tex=.22)
        line(c, [(fx, dy - d), (fx, GROUND + d * .6)], 8, mixc(TEAL, "#0c1430", .3), smooth=False)
    c.restore()
    # warm motes in the sun
    snow(c, t * .3, 26, .45, 5, "#fff1c0", 30)


SHOTS = [Shot(knocking, sents=(0,)), Shot(handle, sents=(1,)), Shot(studio, sents=(2,))]
