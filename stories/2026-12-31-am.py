"""You drink your tea while planning tomorrow... The planning is a swarm of sticky notes that he keeps
writing and that blocks the sunrise right in front of him. Shot 1: balcony at dawn, mug forgotten in one
hand, pen racing, notes piling up between him and the view. Shot 2: close on the mug: the steam dies,
the tea dulls, frost creeps up. Shot 3: on "down" he shuts the notebook, the wind takes the notes, the sun
breaks through; on "taste" he sips, the steam comes back, windows light and a bird lands beside him."""
from storykit import *
from story_reel import Shot

QUOTE = "You drink your tea while planning tomorrow. It goes cold in your hand. Put the list down, and taste today."
CREDITS = "Thich Nhat Hanh|Eckhart Tolle"
MOOD = "grounding"
COVER = 1.2
HIM = dict(coat="#7a3e6e", pants="#3c4258", skin="#7a4b34", hair="#1c1418", hairdo="short", shoes="#2a2030")
PLUM, GOLD, STEEL, CREAM = "#7a3e6e", "#f2b63c", "#5f7891", "#f4ecd8"
FLOOR = 1640
SX = 400                     # where he sits


def notes_field(c, t, n, gone=0.0, seed=5, pre=22):
    """Sticky notes orbiting in front of the view; gone 0..1 = the wind takes them off to the right."""
    r = random.Random(seed)
    for i in range(n):
        born = (i - pre) * 0.1
        a0 = r.uniform(0, TAU)
        cx, cy = r.uniform(600, 800), r.uniform(1190, 1320)
        rad = r.uniform(25, 75)
        k = pop(t, born, .45) if born > 0 else 1
        if k <= 0:
            continue
        sp = r.uniform(.35, .7)
        x = cx + math.cos(a0 + t * sp) * rad
        y = cy + math.sin(a0 + t * sp) * rad * .45
        # fly out of the pen first
        fly = clamp((t - born) / .5) if born > 0 else 1
        x, y = lerp(520, x, fly), lerp(1440, y, fly)
        g = clamp(gone * 1.6 - r.uniform(0, .6))
        x += g * (900 + r.uniform(0, 500))
        y -= g * r.uniform(150, 600) - 80 * math.sin(g * 6 + i)
        if x > W + 120:
            continue
        s = 50 * k
        rot = r.uniform(-30, 30) + t * r.uniform(-25, 25) + g * 300
        c.save()
        c.translate(x, y)
        c.rotate(math.radians(rot))
        col = ["#fbe38a", "#f8f1dc", "#f6c98e", "#fbe38a"][i % 4]
        box(c, -s / 2 + 4, -s / 2 + 6, s, s, (.1, .08, .15, .25), r=3)
        box(c, -s / 2, -s / 2, s, s, col, r=3, tex=.1)
        for L in range(3):
            line(c, [(-s * .34, -s * .22 + L * s * .2), (s * (.3 - .12 * (L % 2)), -s * .22 + L * s * .2)], 3.2, "#6a5a70", smooth=False)
        c.restore()


def balcony(c, t, warm, sun):
    """Sky, rooftops, railing and floor. warm 0 grey dawn .. 1 honey morning; sun 0 hidden .. 1 up."""
    sky(c, [(0, mixc("#4d5f7a", "#e9a85a", warm * .55)), (.35, mixc("#7d8ea3", "#f6c47a", warm)),
            (.6, mixc("#a7aebb", "#fbe2a6", warm)), (1, mixc("#a7aebb", "#fbe2a6", warm))], tex=.08)
    sy = lerp(1235, 1120, sun)
    glow(c, 720, sy, 600, "#ffd98a", .25 + .6 * sun)
    circle(c, 720, sy, 70, mixc("#d9d2c4", "#fff1c8", sun))
    r = random.Random(3)
    x = -40
    while x < W + 40:                              # rooftops
        w, h = r.uniform(110, 190), r.uniform(150, 330)
        col = mixc(mixc("#56607a", "#b5735e", warm * .6), "#3d4560", r.uniform(0, .3))
        box(c, x, 1440 - h, w, h + 40, col, tex=.2)
        if r.random() < .5:
            poly(c, [(x - 6, 1440 - h + 2), (x + w / 2, 1440 - h - 60), (x + w + 6, 1440 - h + 2)], mixc(col, "#1b1238", .25))
        for wy in range(int(1440 - h + 40), 1420, 60):  # windows light up one by one as the day starts
            for wx in (x + w * .25, x + w * .62):
                on = clamp((warm - r.uniform(.2, .95)) * 6)
                box(c, wx, wy, 22, 30, mixc(mixc(col, "#2b3048", .4), "#ffd98a", on), r=3)
        x += w + r.uniform(4, 20)
    box(c, -40, 1430, W + 80, 30, mixc("#3c4560", "#8a5a50", warm * .5))


def railing(c, warm):
    rail = mixc("#2b3046", "#5b3a3e", warm * .4)
    box(c, -40, FLOOR, W + 80, 900, mixc("#4a4252", "#8a6250", warm * .6), tex=.3)
    for y in range(FLOOR + 40, FLOOR + 700, 70):
        line(c, [(-40, y), (W + 40, y)], 3, mixc("#2b2433", "#5a3c36", warm * .5))
    for xx in range(20, W, 70):
        line(c, [(xx, 1400), (xx, FLOOR)], 9, rail, smooth=False)
    box(c, -40, 1380, W + 80, 26, rail, r=6)
    plant(c, 815, FLOOR, warm)


def plant(c, x, y, warm):
    box(c, x - 50, y - 90, 100, 90, mixc("#a0563e", "#c66d48", warm), r=10, tex=.2)
    for i in range(7):
        a = math.radians(-160 + i * 23)
        line(c, [(x, y - 90), (x + math.cos(a) * 80, y - 90 + math.sin(a) * 130)], 14, mixc("#3f5a4a", "#5d8a56", warm))


def seat(c, t=0.0, perk=0.0):
    cat(c, 610, FLOOR + 4, 120, "#3a3446", tail=wob(t, 1.8) + perk, face=1)
    box(c, SX - 120, FLOOR - 120, 210, 26, "#3a2e3c", r=6, tex=.2)
    for dx in (-100, 70):
        line(c, [(SX + dx, FLOOR - 100), (SX + dx - 6, FLOOR)], 14, "#2c2230", smooth=False)


def teacup(c, x, y, s, t, steam, warm=1.0):
    """Mug centred on its base (x, y), in his hand."""
    mug(c, x, y, s, mixc("#c9cdd6", CREAM, warm), t, 0)
    box(c, x - s * .45, y - s * .62, s * .95, s * .16, mixc("#8aa0b8", GOLD, warm))      # a band
    for i in (-1, 0, 1):
        if steam > 0:
            line(c, [(x + i * s * .2 + wob(t, 2.2, s * .1, k * .3 + i), y - s * (1.1 + .32 * k)) for k in range(6)],
                 s * .08, (1, 1, 1, .45 * steam * (1 - abs(i) * .3)))


def planning(c, t, T):
    with layer(c):
        cam(c, 560, 1295, 1.5 + .04 * seg(t, 0, T.dur))
        planning_world(c, t, T)


def planning_world(c, t, T):
    balcony(c, t, 0, .0)
    railing(c, 0)
    seat(c, t)
    n = 22 + int(clamp(t / T.dur) * 22)
    notes_field(c, t, n)
    write = wob(t, .28, 1)
    p = pose(lean=22, head=26, arm=(58 + 6 * write, 52), arm2=(26, 72), leg=(84, 84), leg2=(80, 78), seat=.18)
    j = person(c, SX, FLOOR, 520, p, mood=-.45, eyes="down", blink=0, **HIM)
    # notebook on his lap, pen racing
    kx, ky = j["knee"]
    book_x, book_y = lerp(j["hip"][0], kx, .6), lerp(j["hip"][1], ky, .6) - 30
    c.save()
    c.translate(book_x, book_y)
    c.rotate(math.radians(-8))
    box(c, -70, -18, 150, 26, "#e9e0c8", r=4)
    box(c, -74, 6, 158, 10, "#2f4a6a", r=3)
    c.restore()
    hx, hy = j["hand"]
    line(c, [(hx, hy), (hx + 34 + 8 * write, hy - 44)], 7, "#2a2a3a")
    circle(c, hx, hy, 15, HIM["skin"])
    # the forgotten mug in the far hand
    mx, my = j["hand2"]
    teacup(c, mx + 12, my + 30, 74, t, lerp(1, .55, clamp(t / T.dur)))
    circle(c, mx, my, 15, mixc(HIM["skin"], "#1b1238", .2))


def going_cold(c, t, T):
    k = seg(t, T.at("cold") - .4, T.at("cold") + .6)
    sky(c, [(0, mixc("#8e8f9e", "#5f7891", k)), (1, mixc("#c9c2b6", "#9fb0c2", k))], tex=.1)
    # behind: the notebook, the pen still going
    with layer(c, .85):
        c.save()
        c.translate(250, 1500)
        c.rotate(math.radians(-14))
        box(c, -260, -170, 520, 340, "#f1e9d2", r=10, tex=.15)
        for L in range(7):
            ln = 380 * clamp((t * 1.2 + 2.5 - L * .5) / 1.2)
            if ln > 4:
                line(c, [(-200, -120 + L * 42), (-200 + ln, -120 + L * 42 + wob(L, 1, 3))], 5, "#6a5a70")
        c.restore()
        w = wob(t, .25, 14)
        line(c, [(420 + w, 1440), (520 + w, 1340)], 12, "#2a2a3a")
    r = random.Random(8)
    for i in range(6):                              # a few notes still drifting past
        x = (r.uniform(0, W) + t * 40) % (W + 100) - 50
        y = r.uniform(1480, 1620) + wob(t, 3, 12, i)
        c.save()
        c.translate(x, y)
        c.rotate(math.radians(r.uniform(-30, 30)))
        box(c, -34, -34, 68, 68, "#fbe38a", r=3)
        c.restore()
    # sleeve and hand from the lower right
    sleeve = mixc(PLUM, "#4a4a6a", k * .5)
    line(c, [(1200, 1900), (900, 1500), (760, 1330)], 220, sleeve)
    cx, cy, s = 540, 1360, 420
    # the mug
    col = mixc(CREAM, "#c8d2de", k)
    c.save()
    c.set_line_width(s * .13)
    c.set_source_rgba(*rgba(col))
    c.arc(cx - s * .55, cy - s * .5, s * .24, 0, TAU)
    c.stroke()
    c.restore()
    box(c, cx - s * .47, cy - s, s * .94, s, col, r=s * .12, shade=(-1, .3, .3), tex=.08)
    box(c, cx - s * .47, cy - s * .62, s * .94, s * .14, mixc(GOLD, "#8aa0b8", k))
    oval(c, cx, cy - s, s * .47, s * .1, mixc("#efe4c6", "#b8c4d2", k))
    oval(c, cx, cy - s + 6, s * .4, s * .075, mixc("#b8742e", "#6e6a64", k))       # the tea itself
    if k > .5:                                      # a dull skin forms
        line(c, [(cx - s * .25, cy - s + 4), (cx - s * .05, cy - s + 12), (cx + s * .2, cy - s + 2)], 4, (.85, .88, .92, (k - .5) * 1.4))
    # frost creeping up from the base
    fr = seg(t, T.at("cold") + .1, T.dur)
    if fr > 0:
        rr = random.Random(4)
        top = cy - s * .7 * fr
        pts = [(cx - s * .47, cy)]
        for i in range(13):
            x = cx - s * .47 + s * .94 * i / 12
            pts.append((x, top + rr.uniform(-30, 30) * fr))
        pts.append((cx + s * .47, cy))
        with layer(c, .55):
            poly(c, pts, "#eef6ff")
        for i in range(10):
            x = cx - s * .4 + rr.uniform(0, s * .8)
            y = cy - rr.uniform(10, s * .7 * fr)
            for a in (0, 60, 120):
                q = math.radians(a)
                line(c, [(x - math.cos(q) * 12, y - math.sin(q) * 12), (x + math.cos(q) * 12, y + math.sin(q) * 12)], 3, (1, 1, 1, .8 * fr), smooth=False)
    # steam: strong, then thinner, then gone on "cold"
    st = 1 - seg(t, T.at("cold") - .9, T.at("cold") + .1)
    for i in (-1, 0, 1):
        if st > 0:
            line(c, [(cx + i * 90 + wob(t, 2.0, 30, q * .3 + i), cy - s - 30 - q * 70) for q in range(5)],
                 26, (1, 1, 1, .45 * st))
    # his fingers wrap the mug
    sk = mixc(HIM["skin"], "#5a5a7a", k * .35)
    blob(c, [(cx + s * .3, cy - s * .78), (cx + s * .62, cy - s * .7), (cx + s * .7, cy - s * .2), (cx + s * .4, cy - s * .08), (cx + s * .32, cy - s * .4)], sk)
    for i in range(4):
        y = cy - s * (.72 - i * .16)
        line(c, [(cx + s * .42, y), (cx + s * .05, y + 8), (cx - s * .12 + i * 10, y + 22)], 58, sk)
        oval(c, cx - s * .12 + i * 10, y + 22, 16, 12, mixc(sk, "#f0d0c0", .3))
    line(c, [(cx + s * .55, cy - s * .78), (cx + s * .25, cy - s * .92), (cx + s * .05, cy - s * .9)], 60, sk)   # thumb
    tint(c, "#9fb6d0", .25 * k, "multiply")


def today(c, t, T):
    with layer(c):
        cam(c, 560, 1295, 1.5)
        today_world(c, t, T)


def today_world(c, t, T):
    td, tt = T.at("down"), T.at("taste")
    gone = seg(t, td - .1, td + 1.4)
    warm = seg(t, td, tt + 1.0)
    sun = seg(t, td + .2, T.dur - .3)
    balcony(c, t, warm, .08 + .92 * sun)
    railing(c, warm)
    seat(c, t, warm)
    notes_field(c, t + 3.2, 44, gone)
    # pose: writing -> notebook set down -> both hands on the mug -> sip
    put = seg(t, td - .35, td + .25)
    hold = seg(t, td + .3, tt - .4)
    sip = seg(t, tt - .35, tt + .25) * (1 - seg(t, tt + 1.6, tt + 2.1))
    write = pose(lean=22, head=26, arm=(58, 52), arm2=(26, 72), leg=(84, 84), leg2=(80, 78), seat=.18)
    down = pose(lean=30, head=16, arm=(30, 4), arm2=(26, 72), leg=(84, 84), leg2=(80, 78), seat=.18)
    both = pose(lean=4, head=-6, arm=(26, 76), arm2=(30, 78), leg=(84, 84), leg2=(80, 78), seat=.18)
    drink = pose(lean=-2, head=-12, arm=(60, 110), arm2=(64, 112), leg=(84, 84), leg2=(80, 78), seat=.18)
    p = mixpose(mixpose(mixpose(write, down, put), both, hold), drink, sip)
    look = seg(t, tt + 1.4, tt + 2.2)
    if look > 0:
        p["head"] = lerp(p["head"], -16, look)
    # the notebook: on his lap, then on the floor by the seat
    bx = lerp(SX + 120, SX + 160, put)
    by = lerp(FLOOR - 190, FLOOR - 12, put)
    j = person(c, SX, FLOOR, 520, p, mood=lerp(-.4, 1, seg(t, td + .2, tt + .6)),
               eyes="closed" if (sip > .6 and t < tt + 1.5) else ("down" if put < .5 else "open"),
               blink=1 if abs(t - (tt + 2.6)) < .08 else 0, **HIM)
    lap = (lerp(j["hip"][0], j["knee"][0], .6), lerp(j["hip"][1], j["knee"][1], .6) - 30)
    c.save()
    c.translate(lerp(lap[0], bx, put), lerp(lap[1], by, put))
    c.rotate(math.radians(-8 * (1 - put)))
    box(c, -70, -18, 150, 26, "#e9e0c8", r=4)
    box(c, -74, 6, 158, 10, "#2f4a6a", r=3)
    c.restore()
    # the mug, between both hands once he holds it
    h1, h2 = j["hand"], j["hand2"]
    mx = lerp(h2[0] + 12, (h1[0] + h2[0]) / 2, hold)
    my = lerp(h2[1] + 30, (h1[1] + h2[1]) / 2 + 30, hold)
    steam = .2 + .8 * seg(t, tt - .6, tt + .6)
    teacup(c, mx, my, 74, t, steam, .4 + .6 * warm)
    circle(c, h2[0], h2[1], 15, mixc(HIM["skin"], "#1b1238", .2))
    if hold > .3:
        circle(c, h1[0], h1[1], 15, HIM["skin"])
    # a small bird lands on the rail beside him
    bk = seg(t, tt + .6, tt + 1.8)
    if bk > 0:
        tx, ty = 690, 1382
        x, y = lerp(1000, tx, bk), lerp(1150, ty, bk) - 120 * math.sin(math.pi * bk)
        bird(c, x, y, 34, flap=t * 4, col="#3a2e44", face=-1, sit=bk >= .98)
    glow(c, 720, 1100, 800, "#ffcf7a", .18 * sun)


SHOTS = [Shot(planning, sents=(0,)), Shot(going_cold, sents=(1,)), Shot(today, sents=(2,))]
