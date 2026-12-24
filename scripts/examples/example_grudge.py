"""You're still carrying that grudge... The grudge is a real boulder. Shot 1: she hauls it uphill.
Shot 2: he flies a kite in the sun, no idea; then we see her right underneath, and it grows heavier.
Shot 3: on "down" it rolls off and lands; by "rest" it is just something to lean on, and it blooms."""
from storykit import *
from story_reel import Shot

QUOTE = "You’re still carrying that grudge. They don’t feel its weight, but you do. Put it down, and rest."
CREDITS = "Marcus Aurelius|Pema Chödrön"
MOOD = "calm"
HER = dict(coat="#e8a531", pants="#3a3a63", hair="#4a2233", hairdo="bun", scarf="#c8402f")


def climb(c, t, T):
    sky(c, [(0, "#f0a27a"), (.45, "#f6c79a"), (.75, "#fbe3bd"), (1, "#fbe3bd")])
    glow(c, 860, 900, 620, "#fff0c0", .75)
    circle(c, 860, 900, 92, "#fff3d2")
    push = 210 * t                                     # the world slides past as she climbs
    with layer(c):
        c.translate(-push * .12, 0)
        hill(c, 1130, 60, 3, "#d98a78", slope=-.10)
    with layer(c):
        c.translate(-push * .3, 0)
        f = hill(c, 1300, 60, 9, "#a65d6c", slope=-.2)
        for x in (150, 520, 1010, 1330):
            tree(c, x, f(x), 210, "#8a4a62", "#5d3350", seed=x)
    slope = -.36
    g = lambda x: 1500 + slope * (x - W / 2)
    poly(c, [(-50, g(-50)), (W + 50, g(W + 50)), (W + 50, H + 50), (-50, H + 50)], "#4b2c4d", tex=.35)
    for i in range(16):                                # pebbles and tufts give the slope speed
        x = (i * 97 - push) % (W + 200) - 100
        if i % 3:
            oval(c, x, g(x) + 40 + (i * 61) % 260, 16 + i % 4 * 6, 10, "#6a4263")
        else:
            for d in (-10, 0, 12):
                line(c, [(x + d, g(x) + 6), (x + d * 1.8 + 4, g(x) - 34)], 6, "#7a4a5e")
    step = t * 1.15
    dip = 10 * abs(math.sin(TAU * step))
    x = 560
    p = walk(step, 1.0)
    p.update(lean=42, head=-18, arm=(-58, -70), arm2=(-50, -66))
    j = person(c, x, g(x) + 8, 470, p, mood=-1, eyes="closed" if (t % 2.2) < .9 else "down", wind=.35, arms="none", **HER)
    bx, by = j["back"][0] - 172, j["back"][1] - 196 + dip
    stone(c, bx, by, 265, "#4a4c70", rot=wob(t, 1.7, 2.5))
    person(c, x, g(x) + 8, 470, p, wind=.35, arms="near", **HER)
    for i in range(3):                                 # sweat
        k = (t * 1.3 + i / 3) % 1
        circle(c, j["head"][0] + 40 + 70 * k, j["head"][1] - 40 - 60 * k + 150 * k * k, 9 * (1 - k * .5), (1, 1, 1, .85 * (1 - k)))


def two_lives(c, t, T):
    b = T.at("but") - .15                              # cut from his world to both at once, then settle
    k = 0 if t < b else .95 + .05 * seg(t, b, b + .5)  # (a slow pan would drag him through the words)
    heavy = seg(t, T.at("you"), T.dur)
    sky(c, [(0, "#79bfd0"), (.5, "#c4e4d4"), (1, "#f7e6ba")] if k < .5 else [(0, "#c4e4d4"), (1, "#f7e6ba")])
    with layer(c):
        c.translate(0, -1010 * k)
        glow(c, 230, 760, 520, "#fff6cf", .8)
        cloud(c, 820 + t * 14, 800, 130, "#ffffff", .8, 2)
        cloud(c, 170 - t * 10, 950, 90, "#ffffff", .7, 5)
        hill(c, 1290, 50, 4, "#8fc39a")
        f = hill(c, 1420, 40, 12, "#5fa67f", slope=-.05)
        for i in range(12):
            flower(c, 60 + i * 90, f(60 + i * 90) + 4 + i % 3 * 13, 54, ["#ffd9e0", "#fff2c2", "#f49a8a"][i % 3], sway=wob(t, 2.4, .5, i * .2))
        hx = 330 + 40 * t
        p = walk(t * .95)
        p.update(arm=(128 + wob(t, 1.6, 8), 10), head=-20, lean=0)
        j = person(c, hx, f(hx) + 10, 330, p, coat="#4f86c6", pants="#f2ead8", hair="#2d2230", hairdo="curly", mood=1, eyes="closed", skin="#c68a62")
        kx, ky = 800 + wob(t, 2.6, 50), 860 + wob(t, 1.9, 40, .3)
        line(c, [j["hand"], ((j["hand"][0] + kx) / 2, (j["hand"][1] + ky) / 2 + 60), (kx, ky)], 3, "#fff8e8")
        c.save()
        c.translate(kx, ky)
        c.rotate(.35 + wob(t, 2.1, .16))
        poly(c, [(0, -105), (72, 0), (0, 125), (-72, 0)], "#ee5d4b", tex=.15)
        poly(c, [(0, -105), (72, 0), (0, 0)], "#ffd166")
        poly(c, [(0, 125), (-72, 0), (0, 0)], "#ffd166")
        c.restore()
        line(c, [(kx - 40, ky + 118), (kx - 80 + wob(t, 1, 14), ky + 180), (kx - 60, ky + 240 + wob(t, 1.2, 10))], 7, "#ffd166")
        # underneath: the same ground, in the dark, with her
        poly(c, [(-20, 1800), (W + 20, 1800), (W + 20, 3300), (-20, 3300)], "#3a2547", tex=.4)
        blob(c, [(-80, 2010), (250, 1890), (600, 1930), (1160, 1870), (1200, 2900), (-100, 2900)], "#7f86ab", tex=.25)
        glow(c, 640, 2300, 700, "#c4b9d8", .35)
        ground = 2660
        poly(c, [(-20, ground - 10), (W + 20, ground - 10), (W + 20, 3300), (-20, 3300)], "#2b1b3a", tex=.4)
        shake = wob(t, .13, 3.5 * heavy)
        p = mixpose(POSES["carry"], POSES["kneel"], heavy)
        p.update(lean=lerp(42, 56, heavy), head=lerp(-18, -8, heavy), arm=(-56, -66), arm2=(-50, -62))
        j = person(c, 620 + shake, ground + 6, 420, p, mood=-1, eyes="closed", arms="none", **HER)
        R = lerp(220, 285, heavy)
        stone(c, j["back"][0] - R * .66 + shake, j["back"][1] - R * .72, R, "#41436a")
        person(c, 620 + shake, ground + 6, 420, p, arms="near", **HER)
        for i in range(7):                             # cracks in the ground under her
            a = -20 + i * 36
            line(c, [(620, ground + 10), (620 + (a - 90) * 1.6 * heavy, ground + 60 * heavy), (620 + (a - 90) * 3 * heavy, ground + (90 + i % 3 * 40) * heavy)], 6 * heavy + .1, "#160d22")


def let_go(c, t, T):
    td, tr = T.at("down"), T.at("rest")
    dawn = seg(t, td, T.dur - .4)
    sky(c, [(0, mixc("#2c2a5e", "#3f4f92", dawn)), (.42, mixc("#7a4f86", "#c98aa8", dawn)), (.72, mixc("#d98078", "#ffd9a0", dawn)), (1, "#ffe3b0")])
    stars(c, 70, 900, t, .9 * (1 - .5 * dawn))
    glow(c, 800, 1290, 760, "#ffe9b0", .35 + .5 * dawn)
    circle(c, 800, 1330 - 90 * dawn, 84, "#fff4d8")
    hit = td + .34
    with layer(c):
        q = clamp((t - hit) / .45)
        if 0 < q < 1:                                  # the thud
            c.translate(0, 16 * (1 - q) * math.sin(q * 26))
        hill(c, 1340, 55, 5, "#8a5a86")
        hill(c, 1450, 40, 8, "#5d4478")
        f = hill(c, 1610, 10, 21, "#35305c", tex=.35)
        drop = seg(t, td - .25, td + .34) ** 1.6
        up = seg(t, td + .1, td + 1.0)
        sit = seg(t, tr - .55, tr + .35)
        hx = lerp(lerp(600, 640, up), 575, sit)
        p = mixpose(mixpose(POSES["carry"], pose(lean=-8, head=-22, arm=(-24, 8), arm2=(-20, 8)), up), POSES["sit_ground"], sit)
        if sit > .5:
            p["head"] = -10 + wob(t, 3.2, 2)
        R = 235
        sx, sy = lerp(485, 330, drop), lerp(f(600) - 555, f(330) - R + 34, drop)
        bloom = seg(t, tr - .1, tr + 1.3)
        stone(c, sx, sy, R, mixc("#4a4c70", "#7d7a9c", dawn * .8), rot=-70 * drop)
        for i, (a, h) in enumerate(((-128, 80), (-108, 110), (-88, 92), (-66, 120), (-146, 66))):
            fx, fy = sx + math.cos(math.radians(a)) * R * .93, sy + math.sin(math.radians(a)) * R * .93
            flower(c, fx, fy + 6, h, ["#ff9d8a", "#ffe08a", "#ffd0dc"][i % 3], k=pop(t, tr - .1 + i * .13, .6), sway=wob(t, 2.6, .5, i * .17), stem="#8fc39a")
        grass(c, f, 20, 1060, 26, 46, "#5f5a92", t)
        person(c, hx, f(hx) + 8, 470, p, mood=lerp(-.8, 1, up), eyes="closed", wind=.4 + .1 * wob(t, 2), **HER)
        dust(c, 330, f(330) + 10, (t - hit) / .9, 300, "#d9b9c8")
        bk = seg(t, tr + .1, tr + 1.1)
        if bk > 0:                                     # a bird moves in
            tx, ty = sx + 178, sy - R * .66
            bx, by = lerp(1150, tx, bk), lerp(980, ty, bk) - 90 * math.sin(math.pi * bk)
            bird(c, bx, by + (0 if bk < 1 else 6), 40, flap=t * 4, col="#fff1dc", face=-1, sit=bk >= .98)
    snow(c, -t, 34, .5 * dawn, 9, "#ffe9b0", 40)


SHOTS = [Shot(climb, sents=(0,)), Shot(two_lives, sents=(1,), text=602), Shot(let_go, sents=(2,))]
