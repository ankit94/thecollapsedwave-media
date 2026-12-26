"""You call yourself lazy... He and his houseplant wilt side by side in the dark corner of a small flat,
a sunny window three steps away. Shot 1: both slumped, a leaf falls on "lazy". Shot 2: close on the plant:
every stem strains toward a thin beam; one reaches into it and lights up. His hand finds the pot.
Shot 3: he sets it on the sunny sill; it lifts, unfurls and blooms, and he stands in the light too."""
from storykit import *
from story_reel import Shot

QUOTE = "You call yourself lazy. A plant in a dark corner isn’t lazy. Move it to the window."
CREDITS = "Bruce Lipton|Thich Nhat Hanh"
MOOD = "grounding"
COVER = 1.2
HIM = dict(coat="#3557c9", pants="#6b7a96", skin="#b97f58", hair="#1e1820", hairdo="curly", shoes="#e8e2d6")
SUN = "#ffe39a"
STEMS = ((-50, .92), (-24, 1.12), (-2, 1.28), (22, 1.08), (48, .9))


def leafy(c, x, y, ang, size, col, side):
    """A leaf hanging off a stem point; ang = direction in degrees (0 up, + right)."""
    a = math.radians(ang + side * 38)
    dx, dy = math.sin(a), -math.cos(a)
    rot = math.degrees(math.atan2(dy, dx))
    oval(c, x + dx * size * .9, y + dy * size * .9, size, size * .42, col, tex=.12, shade=(-dx, -dy, .35), rot=rot)
    line(c, [(x + dx * size * .2, y + dy * size * .2), (x + dx * size * 1.6, y + dy * size * 1.6)], size * .06, mixc(col, "#1b2a1a", .35))


def plant(c, x, y, s, droop, lean, t, lit=0.0, bloom=0.0, dark=0.0, skip=()):
    """Pot standing on (x, y), s wide. droop 1 wilted .. 0 perky; lean in degrees toward the light."""
    ph = s * .78
    health = 1 - droop
    stem = mixc(mixc("#7a7a3e", "#4f9a4c", health), "#1c2430", dark)
    leaf = mixc(mixc("#9a9448", "#5fbf5a", health), "#22303a", dark)
    leaf = mixc(leaf, "#ffe9a0", lit * .35)
    tips = []
    for k, (a0, L) in enumerate(STEMS):
        if k in skip:
            continue
        sign = 1 if a0 + lean * .6 >= 0 else -1
        bend = droop * sign * 125 - health * sign * 6
        px, py = x + a0 * s * .002, y - ph + 4
        pts = [(px, py)]
        n = 9
        L = L * s * (1.0 + .06 * health)
        ang = a0 + lean
        for i in range(1, n + 1):
            ang = a0 + lean + bend * (i / n) ** 1.6 + wob(t, 3.1, 2.5, k * .7)
            px += math.sin(math.radians(ang)) * L / n
            py -= math.cos(math.radians(ang)) * L / n
            pts.append((px, py))
        line(c, pts, s * .032, stem)
        for j, (fi, sz) in enumerate(((4, .15), (6, .17), (9, .2))):
            qx, qy = pts[fi]
            sa = a0 + lean + bend * (fi / n) ** 1.6
            hang = droop * 40 * (1 if j % 2 else -1)
            leafy(c, qx, qy, sa + hang, s * sz, leaf, 1 if j % 2 else -1)
        tips.append((pts[-1], ang))
    if bloom > 0:                                      # the bud on the tallest stem opens
        (bx, by), _ = tips[min(2, len(tips) - 1)]
        k = pop(bloom, 0, 1)
        for i in range(6):
            a = TAU * i / 6 + .3
            oval(c, bx + math.cos(a) * s * .09 * k, by + math.sin(a) * s * .09 * k, s * .085 * k, s * .05 * k, "#f28fb0", rot=math.degrees(a))
        circle(c, bx, by, s * .045 * k, "#ffd36a")
    # pot
    pc = mixc("#e6dac2", "#2a3440", dark * .8)
    poly(c, [(x - s * .45, y - ph), (x + s * .45, y - ph), (x + s * .34, y), (x - s * .34, y)], pc, tex=.2, shade=(-1, .2, .45))
    box(c, x - s * .5, y - ph - s * .02, s, s * .11, mixc(pc, "#ffffff", .08), r=s * .03, shade=(-1, .2, .3))
    line(c, [(x - s * .4, y - ph * .45), (x + s * .4, y - ph * .45)], s * .03, mixc(pc, "#6a8fb0", .5))
    return tips


def corner(c, t, T):
    """The dark corner: he and the plant wilt side by side; the sun lands three steps away."""
    lz = T.at("lazy")
    drop = seg(t, lz - .1, lz + .5)
    sky(c, [(0, "#2e3a44"), (.6, "#3b4a52"), (1, "#3b4a52")], tex=.12)
    z = 1.12 + .05 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, 540, 1230, z)
        poly(c, [(-60, -200), (170, -200), (170, 1400), (-60, 1560)], "#26313a", tex=.2)   # side wall
        poly(c, [(-60, 1560), (170, 1400), (1200, 1400), (1200, 2400), (-60, 2400)], "#252630", tex=.3)  # floor
        line(c, [(170, 1400), (1200, 1400)], 14, "#1d2129")
        line(c, [(-60, 1556), (170, 1398)], 12, "#1d2129")
        line(c, [(170, -200), (170, 1400)], 4, "#222c34")
        # the window, bright, out of reach
        wx, wy, ww, wh = 760, 860, 230, 380
        box(c, wx - 16, wy - 16, ww + 32, wh + 32, "#20272e", r=6)
        with layer(c):
            c.rectangle(wx, wy, ww, wh)
            c.clip()
            box(c, wx, wy, ww, wh, "#fff3c8")
            glow(c, wx + ww * .7, wy + wh * .3, 260, "#ffffff", .8)
            hill(c, wy + wh * .72, 18, 3, "#bcd9a8", x0=wx - 40, x1=wx + ww + 40, tex=.1)
        line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 10, "#20272e")
        line(c, [(wx, wy + wh * .45), (wx + ww, wy + wh * .45)], 10, "#20272e")
        box(c, wx - 30, wy + wh + 10, ww + 60, 22, "#2a323a")
        with layer(c, .55):                            # the sun patch on the floor
            poly(c, [(wx, wy + wh + 30), (wx + ww, wy + wh + 30), (wx + ww + 230, 1760), (wx + 60, 1760)], (1, .89, .6, .5))
        glow(c, wx + ww * .6 + 70, 1560, 330, SUN, .45)
        r = random.Random(4)
        for i in range(16):                            # dust turning in the light only
            q = (t * .05 + r.random()) % 1
            dx, dy = lerp(wx + 20, wx + 160, q) + r.uniform(0, 140), lerp(wy + wh + 40, 1700, q) + wob(t, 3, 12, i)
            circle(c, dx + 80 * q, dy, r.uniform(2, 4), (1, .95, .8, .55))
        # the plant, wilting in the dark beside him
        plant(c, 660, 1590, 220, .9 + .1 * drop, -6 + wob(t, 4, 2), t, dark=.35, skip=(4,) if drop > 0 else ())
        if drop > 0:                                   # one leaf lets go on "lazy"
            q = drop
            fx, fy = lerp(760, 710, q) + wob(t, .8, 22 * q), lerp(1440, 1600, q ** 1.5)
            oval(c, fx, fy, 22, 10, mixc("#9a9448", "#3a4040", .3), rot=40 + 260 * q)
        # him, knees up, thumb on the phone
        hd = seg(t, lz - .2, lz + .4)
        p = mixpose(pose(lean=18, head=18, arm=(58, 52), arm2=(62, 50), leg=(128, 110), leg2=(124, 104)),
                    pose(lean=26, head=34, arm=(62, 40), arm2=(66, 36), leg=(132, 112), leg2=(128, 108)), hd)
        p["lean"] += wob(t, 3.6, 1.5)
        j = person(c, 300, 1600, 500, p, face=1, mood=-.85, eyes="down" if hd < .5 else "closed",
                   blink=1 if .9 < t < 1.03 else 0, **HIM)
        hx, hy = j["hand"]
        lit = 1 - .7 * hd
        phone(c, hx + 6, hy - 10, 56, lit=lit * (.85 + .15 * wob(t, .7, 1)), rot=-28, screen="#9fc8ff")
        glow(c, j["head"][0] + 20, j["head"][1] + 30, 150, "#7fb0ff", .3 * lit)


def reaching(c, t, T):
    """Close on the plant: everything leans toward the light. One stem reaches into it."""
    ti, lz = T.at("isn’t"), T.at("lazy")
    reach = seg(t, 0, ti + .6)
    touch = seg(t, ti + .2, ti + .9)
    sky(c, [(0, "#283039"), (.7, "#323e47"), (1, "#323e47")], tex=.12)
    with layer(c):
        poly(c, [(-60, 1560), (1200, 1560), (1200, 2000), (-60, 2000)], "#22232c", tex=.3)
        line(c, [(-60, 1560), (1200, 1560)], 12, "#1b1f26")
        with layer(c, .8):                             # a thin beam from the window off frame
            poly(c, [(1180, 640), (1180, 900), (900, 1760), (640, 1760)], (1, .9, .62, .32))
        glow(c, 900, 1500, 420, SUN, .45)
        r = random.Random(9)
        for i in range(22):
            q = (t * .06 + r.random()) % 1
            x0 = lerp(1100, 700, q) + r.uniform(-30, 90)
            circle(c, x0, lerp(760, 1700, q) + wob(t, 3, 10, i), r.uniform(2, 4.5), (1, .95, .82, .6))
        x, y, s = 400, 1720, 430
        plant(c, x, y, s, .72, 12 + 3 * reach, t, dark=.25)
        # the reaching stem: long, thin, all the way to the light
        L = lerp(.55, 1.0, reach)
        pts = [(x + 60, y - s * .78)]
        for i in range(1, 11):
            k = i / 10 * L
            pts.append((x + 60 + 470 * k, y - s * .78 - 300 * math.sin(k * 1.9) + 70 * k + wob(t, 2.6, 6, i * .2)))
        line(c, pts, s * .036, mixc("#7a7a3e", "#6fb35a", touch))
        tip = pts[-1]
        leafy(c, *pts[5], 40, s * .14, mixc("#8a8a46", "#7dbf5a", touch * .6), -1)
        leafy(c, *tip, 70 - 30 * touch, s * .21, mixc("#8a8a46", "#a6e06a", touch), -1)
        if touch > 0:
            glow(c, tip[0] + 30, tip[1] + 10, 160, "#fff2b0", .7 * touch)
        # his hand comes into frame and takes the pot
        hk = seg(t, lz - .2, lz + .5)
        if hk > 0:
            hx, hy = lerp(-120, x - s * .46, hk), lerp(1560, y - s * .7, hk)
            line(c, [(-200, hy + 260), (hx - 70, hy + 40)], 120, HIM["coat"])
            line(c, [(-200, hy + 260), (hx - 70, hy + 40)], 120, (0, 0, 0, .25))
            circle(c, hx - 6, hy, 52, HIM["skin"], shade=(-1, .4, .4))
            for i in range(4):
                line(c, [(hx + 4, hy - 26 + i * 18), (hx + 46, hy - 20 + i * 18)], 22, mixc(HIM["skin"], "#000000", .08))


def window_light(c, t, T):
    """He sets it on the sunny sill. It lifts, unfurls and blooms; he stands in the light too."""
    tw = T.at("window")
    place = seg(t, tw - .7, tw)
    after = seg(t, tw + .1, tw + 1.6)
    bloom = clamp((t - tw - 1.1) / .9)
    sky(c, [(0, "#f2dcae"), (.5, "#f6e3b8"), (1, "#e7cf9c")], tex=.1)
    with layer(c):
        poly(c, [(-60, 1720), (1200, 1720), (1200, 2000), (-60, 2000)], "#c79a6a", tex=.3)
        line(c, [(-60, 1720), (1200, 1720)], 12, "#a97c54")
        wx, wy, ww, wh = 330, 700, 560, 590
        box(c, wx - 26, wy - 26, ww + 52, wh + 52, "#fbf4e6", r=8, shade=(-1, .3, .2))
        with layer(c):
            c.rectangle(wx, wy, ww, wh)
            c.clip()
            sky(c, [(0, "#bfe4f2"), (.5, "#fff4cf"), (1, "#fff4cf")], tex=0)
            glow(c, wx + ww * .78, wy + 150, 360, "#ffffff", .9)
            for i, (bx, bw, bh) in enumerate(((330, 160, 260), (500, 120, 200), (630, 190, 300), (820, 110, 170))):
                box(c, bx, wy + wh - bh, bw, bh + 10, ["#e9b9a6", "#d6c7e6", "#f0cfa0", "#c9dcc6"][i], tex=.15)
            tree(c, 560, wy + wh + 20, 300, "#8cc47a", "#6a5040", sway=wob(t, 3, .4), seed=6)
            for i in range(2):                         # birds crossing the morning
                bx = (wx + 80 + t * 90 + i * 210) % (ww + 200) + wx - 100
                bird(c, bx, wy + 200 + i * 60 + wob(t, 1.3, 8, i), 16, flap=t * 6 + i, col="#5a6a8a")
        line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 16, "#fbf4e6")
        line(c, [(wx, wy + wh * .45), (wx + ww, wy + wh * .45)], 16, "#fbf4e6")
        sill = wy + wh + 30
        box(c, wx - 60, sill - 10, ww + 120, 40, "#fff8ec", r=6, shade=(0, 1, .3))
        box(c, wx - 40, sill + 30, ww + 80, 420, "#efd3a0", tex=.15)
        with layer(c, .5):                             # sun pouring in over him
            poly(c, [(wx, wy), (wx + ww, wy), (wx + ww + 300, 1900), (wx - 380, 1900)], (1, .95, .7, .35))
        # him
        walkin = seg(t, 0, tw - .6)
        x = lerp(70, 140, walkin) + 50 * after
        hold = pose(lean=6, head=4, arm=(70, 36), arm2=(66, 40))
        put = pose(lean=14, head=12, arm=(84, 40), arm2=(80, 44))
        free = pose(lean=-6, head=-24 + wob(t, 3.2, 3), arm=(14, 18), arm2=(-10, 16))
        if place < 1:
            p = mixpose(walk(t * .9) if walkin < 1 else pose(), hold, .85)
            p = mixpose(p, put, place)
        else:
            p = mixpose(put, free, after)
        j = person(c.__class__(cairo.ImageSurface(cairo.FORMAT_A8, 4, 4)), x, 1726, 600, p, face=1, arms="none", **HIM)
        px_hold, py_hold = (j["hand"][0] + j["hand2"][0]) / 2 + 130, (j["hand"][1] + j["hand2"][1]) / 2 + 110
        sx, sy = 540, sill - 8
        if place < 1:
            pxx, pyy = lerp(px_hold, sx, place ** 2), lerp(py_hold, sy, place ** 2)
        else:
            pxx, pyy = sx, sy
        plant(c, pxx, pyy, 240, lerp(.85, 0, after), lerp(-4, 0, after), t, lit=after, bloom=bloom)
        if after > 0:                                  # a fresh leaf unrolls
            nl = seg(t, tw + .6, tw + 1.8)
            leafy(c, sx + 40, sy - 300, 30, 50 * nl, "#8ee06a", 1)
        j = person(c, x, 1726, 600, p, face=1, mood=lerp(-.3, 1, after), eyes="closed" if after > .6 else "open",
                   blink=1 if .5 < t < .62 else 0, **HIM)
        glow(c, j["head"][0] + 40, j["head"][1], 260, SUN, .35 + .3 * after)
        glow(c, sx, sy - 260, 300, "#fff6c8", .35 * after)


SHOTS = [Shot(corner, sents=(0,)), Shot(reaching, sents=(1,)), Shot(window_light, sents=(2,))]
