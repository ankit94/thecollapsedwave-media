"""You walk the same path every day... The routine IS a rut, worn into the ground.
Shot 1: cutaway of the earth; he walks the same few steps while days pass overhead, each day
scraping a new line in the wall and sinking the floor deeper. Shot 2: close, he stops, reaches
on tiptoe; the edge is far above his hand. Shot 3: his briefcase becomes the step; he climbs out,
and up top a morning world wakes that was there all along: a town, a kite, a dog running to him."""
from storykit import *
from story_reel import Shot

QUOTE = "You walk the same path every day. Now it’s too deep to see over. Climb out, and look around."
CREDITS = "Joe Dispenza|J. Krishnamurti"
MOOD = "reflective"
COVER = 0.6
HIM = dict(coat="#4c4f5c", pants="#2c2e38", skin="#a8714f", hair="#6e6a72", hairdo="short", shoes="#1e1a22", scarf="#7fd6b5")
CLAY, WALL, DEEP = "#c9a27a", "#a97f5c", "#6e4f3d"
BAG = "#7b4f33"


def bag(c, hand, w=92):
    """Briefcase hanging from a hand."""
    suitcase(c, hand[0], hand[1] + w * .68 * 1.2 - 4, w, BAG)


def wall_lines(c, top, floor, x0=-20, x1=W + 20, step=20, seed=3):
    """One scraped line for every day walked."""
    r = random.Random(seed)
    y = top + 26
    while y < floor - 10:
        pts = [(x, y + r.uniform(-3, 3)) for x in range(x0, x1 + 1, 135)]
        line(c, pts, 3, mixc(WALL, "#3a2418", .32))
        y += step + r.uniform(-4, 4)


def same_path(c, t, T):
    days = t / T.dur * 2                               # two days pass in this shot
    dusk = .5 - .5 * math.cos(TAU * days)              # 0 at noon, 1 at dusk
    sky(c, [(0, mixc("#d7dcd6", "#b9aab8", dusk * .7)), (.4, mixc("#e3ddcd", "#d3b3a8", dusk * .7)), (1, "#e3ddcd")])
    for d in range(3):                                  # the sun crossing, again and again
        k = days - d + .5
        if 0 < k < 1:
            sx, sy = lerp(-60, W + 60, k), 860 - 170 * math.sin(math.pi * k)
            glow(c, sx, sy, 170, "#fff3dc", .5)
            circle(c, sx, sy, 44, "#fbf1de")
    surf_y = 1000
    floor = 1345 + 220 * (seg(days, 0, 1) * .5 + seg(days, 1, 2) * .5)
    poly(c, [(-20, surf_y), (W + 20, surf_y), (W + 20, H + 20), (-20, H + 20)], WALL, tex=.32)
    shift = (t * 150) % 270
    for i in range(6):                                  # the same tufts on the edge, passing by again
        x = i * 270 - shift - 40
        for d in (-12, 0, 13):
            line(c, [(x + d, surf_y + 4), (x + d * 1.6, surf_y - 34)], 7, "#8e9a6a")
    line(c, [(-20, surf_y), (W + 20, surf_y)], 10, "#8e9a6a")
    wall_lines(c, surf_y, floor)
    poly(c, [(-20, floor), (W + 20, floor), (W + 20, H + 20), (-20, H + 20)], DEEP, tex=.35, shade=(0, -1, .3))
    blob(c, [(-40, floor - 6), (W + 40, floor - 6), (W + 40, floor + 26), (-40, floor + 26)], mixc(DEEP, CLAY, .45), k=.2)
    shift2 = (t * 150) % 135
    for i in range(10):                                 # worn footprints, the same ones every day
        x = i * 135 - shift2
        oval(c, x, floor + 10, 30, 8, mixc(DEEP, "#2a180e", .4))
    step = t * .78
    p = walk(step, .35)
    p.update(head=18, arm=(6 + 8 * math.sin(TAU * step), 8))
    x = 480
    g = floor + 6
    person(c, x, g, 400, p, mood=-.6, eyes="down", blink=0, **HIM)
    j = person(c, x, g, 400, p, arms="near", **HIM)
    bag(c, j["hand"])
    person(c, x, g, 400, p, arms="near", **HIM)
    sink = (days % 1)
    dust(c, x + 40, g + 4, (sink - .1) / .5, 120, "#d8b894", seed=int(days))


def too_deep(c, t, T):
    sky(c, [(0, "#c9cfcf"), (.35, "#dcd5c7"), (1, "#dcd5c7")])
    edge = 640
    floor = 1620
    poly(c, [(-20, edge), (W + 20, edge), (W + 20, H + 20), (-20, H + 20)], WALL, tex=.32)
    wall_lines(c, edge, floor, step=26, seed=8)
    for i in range(9):
        x = 20 + i * 135
        for d in (-16, 0, 18):
            line(c, [(x + d, edge + 6), (x + d * 1.6 + wob(t, 2.6, 5, i * .3), edge - 46)], 9, "#8e9a6a")
    line(c, [(-20, edge), (W + 20, edge)], 14, "#8e9a6a")
    bx = 900 + 30 * seg(t, 0, 1.5)                     # a bird hops along the edge, up where he can't see
    bird(c, bx, edge - 4 - 18 * abs(math.sin(t * 5)) * (t < 1.5), 34, col="#3e3446", face=1, sit=True)
    poly(c, [(-20, floor), (W + 20, floor), (W + 20, H + 20), (-20, H + 20)], DEEP, tex=.35)
    for i in range(8):
        oval(c, 40 + i * 140, floor + 14, 36, 9, mixc(DEEP, "#2a180e", .4))
    reach = seg(t, T.at("deep") - .3, T.at("deep") + .35)
    drop = seg(t, T.at("over") + .2, T.at("over") + .9)
    up = reach * (1 - .55 * drop)
    stand = pose(lean=2, head=-26, arm=(10, 6), arm2=(-8, 8), leg=(4, 4), leg2=(-6, 4))
    tip = pose(lean=-4, head=-40, arm=(170, 4), arm2=(160, 6), leg=(-4, 2), leg2=(4, 2))
    p = mixpose(mixpose(stand, tip, reach), pose(lean=8, head=6, arm=(4, 6), arm2=(-4, 6), leg=(4, 4), leg2=(-6, 4)), drop)
    lift = 26 * up                                      # up on his toes
    x = 470
    j = person(c, x, floor + 8 - lift, 700, p, mood=lerp(-.3, -.9, reach), eyes="wide" if reach > .3 and drop < .5 else "open",
               blink=1 if .9 < t < 1.05 else 0, **HIM)
    for i in range(4):                                  # crumbs falling from the edge
        k = (t * .8 + i / 4) % 1
        circle(c, 610 + i * 70, edge + 20 + 900 * k * k, 6, mixc(CLAY, WALL, .4))
    bag_x = 760
    suitcase(c, bag_x, floor + 10, 130, BAG)           # set down at his feet


def climb_out(c, t, T):
    tc, to, tl = T.at("climb"), T.at("out"), T.at("look")
    rise = seg(t, to - .15, to + .3)                    # from the briefcase up over the edge
    stand = seg(t, to + .35, tl)
    wake = seg(t, to + .2, tl + 1.6)                   # the morning wakes as his head clears the edge
    look = seg(t, tl, tl + 1.4)
    sky(c, [(0, mixc("#c9cfcf", "#8fc9d9", wake)), (.32, mixc("#dcd5c7", "#f6c9b8", wake)), (.55, mixc("#dcd5c7", "#ffe3b8", wake)), (1, "#ffe3b8")])
    z = lerp(1.15, 1.0, seg(t, tc, tl + 1.2))
    k = (z - 1) / .15
    c.save()
    cam(c, lerp(540, 470, k), lerp(960, 1250, k), z)
    glow(c, 230, 1060, 520, "#fff1c8", .15 + .55 * wake)
    circle(c, 230, 1080 - 70 * wake, 70, mixc("#efe8da", "#fff4d6", wake))
    surf_y = 1200
    # far hills and the town
    hill(c, 980, 40, 4, mixc("#b9b4a8", "#a8c7b2", wake))
    for i, hx in enumerate((620, 720, 820, 930)):
        house(c, hx, 990 + (i % 2) * 14, 70, mixc("#bdb3a5", ["#f2a7a0", "#f6d38c", "#9fd0c8", "#f2a7a0"][i], wake),
              mixc("#8f8a86", "#6a7c96", wake), lit=wake)
    f = hill(c, 1090, 30, 9, mixc("#a9ab95", "#86c79e", wake), slope=.03)
    for i, tx in enumerate((90, 980)):
        tree(c, tx, f(tx) + 6, 190, mixc("#8b9080", "#4f9c74", wake), "#5a4036", sway=wob(t, 3, .3, i), seed=tx)
    # the kite on the hill
    kk = pop(t, tl - .1, .8)
    if kk > 0:
        kx, ky = 760 + wob(t, 2.4, 30), lerp(1090, 720, kk) + wob(t, 1.7, 20)
        kid = (690, f(690) + 8)
        person(c, kid[0], kid[1], 150, pose(arm=(140, 10), head=-20), coat="#f08a8a", pants="#3d4a6a", skin="#7b5038",
               hair="#2b1d1d", hairdo="curly", mood=1, face=1)
        line(c, [(kid[0] + 26, kid[1] - 140), ((kid[0] + kx) / 2, (kid[1] + ky) / 2 - 20), (kx, ky + 60)], 3, (1, 1, 1, .9 * kk))
        c.save()
        c.translate(kx, ky)
        c.rotate(.3 + wob(t, 2.1, .15))
        poly(c, [(0, -60), (42, 0), (0, 70), (-42, 0)], "#ff8f7a")
        poly(c, [(0, -60), (42, 0), (0, 0)], "#7fd6b5")
        poly(c, [(0, 70), (-42, 0), (0, 0)], "#7fd6b5")
        c.restore()
    # the meadow surface and the cutaway trench
    ground = mixc("#b7b08e", "#7cc08e", wake)
    poly(c, [(-20, surf_y - 10), (W + 20, surf_y - 10), (W + 20, surf_y + 30), (-20, surf_y + 30)], ground)
    blob(c, [(-40, 1110), (300, 1095), (700, 1120), (1120, 1100), (1120, 1210), (-40, 1210)], ground, tex=.2, k=.4)
    floor = 1610
    poly(c, [(-20, surf_y + 20), (W + 20, surf_y + 20), (W + 20, H + 600), (-20, H + 600)], WALL, tex=.32)
    wall_lines(c, surf_y + 10, floor, step=16, seed=5)
    poly(c, [(-20, floor), (W + 20, floor), (W + 20, H + 600), (-20, H + 600)], DEEP, tex=.35)
    line(c, [(-20, surf_y + 16), (W + 20, surf_y + 16)], 12, ground)
    for i in range(14):                                 # flowers open along the edge
        fx = 30 + i * 78
        flower(c, fx, surf_y + 10, 44 + (i % 3) * 12, ["#ff9d8a", "#ffe08a", "#ffd0dc", "#ffffff"][i % 4],
               k=pop(t, to + .1 + abs(fx - 470) / 900, .6), sway=wob(t, 2.5, .5, i * .2), stem="#5d9a6c")
    # the briefcase, now a step
    bx = 470
    suitcase(c, bx, floor + 8, 120, BAG)
    step_top = floor + 8 - 120 * .68
    # him: on the case reaching up -> kneeling on the edge -> standing, looking around
    reachp = pose(lean=4, head=-30, arm=(168, 4), arm2=(160, 6), leg=(2, 4), leg2=(-8, 6))
    knee = POSES["kneel"]
    up = pose(lean=-6, head=-10, arm=(-30, 10), arm2=(30, 10), leg=(6, 4), leg2=(-8, 4))
    wide = pose(lean=-6, head=-14, arm=(120, 10), arm2=(-120, -10), leg=(6, 4), leg2=(-8, 4))
    if rise < 1:
        p = mixpose(reachp, knee, seg(rise, .6, 1))
        gy = lerp(step_top, surf_y + 8, rise ** 1.4)
    else:
        p = mixpose(mixpose(knee, up, stand), wide, seg(look, .3, 1))
        gy = surf_y + 8
    hx = lerp(470, 430, rise)
    face = 1
    if look > 0:
        face = -1 if .25 < look < .7 else 1            # he turns to look both ways
    person(c, hx, gy, 345, p, face=face, mood=lerp(-.3, 1, wake), eyes="wide" if .2 < look < .9 else "open",
           blink=1 if 3.0 < t - tl < 3.15 else 0, wind=.3 * wake, **HIM)
    if rise < .6:                                       # dirt kicked off the wall as he hauls himself up
        dust(c, hx + 20, surf_y + 30, (t - tc) / .8, 110, "#d8b894")
    # a dog runs to him
    dk = seg(t, tl - .2, tl + 1.6)
    if dk > 0:
        dx = lerp(1180, 640, dk)
        hop = 10 * abs(math.sin(t * 11)) * (dk < 1)
        dy = surf_y + 4 - hop
        oval(c, dx, dy - 52, 62, 30, "#c98a4e")
        circle(c, dx - 54, dy - 84, 26, "#c98a4e")
        oval(c, dx - 52, dy - 106, 10, 22, "#8a5630", rot=20)
        circle(c, dx - 64, dy - 88, 4, "#1e1a22")
        circle(c, dx - 80, dy - 78, 5, "#1e1a22")
        for lx in (-36, -20, 26, 40):
            line(c, [(dx + lx, dy - 40), (dx + lx + 6 * math.sin(t * 11 + lx), dy)], 11, "#b07a42")
        line(c, [(dx + 58, dy - 62), (dx + 86, dy - 92 + wob(t, .3, 14))], 9, "#c98a4e")
    # birds lift off as the morning wakes
    for i in range(5):
        bk = seg(t, tl + .2 + i * .15, tl + 2.6 + i * .15)
        if bk > 0:
            bird(c, 300 + i * 120 + 260 * bk, 1180 - 420 * bk - i * 20, 20, flap=t * 3 + i * .3, col="#4b4050")
    c.restore()


SHOTS = [Shot(same_path, sents=(0,)), Shot(too_deep, sents=(1,)), Shot(climb_out, sents=(2,))]
