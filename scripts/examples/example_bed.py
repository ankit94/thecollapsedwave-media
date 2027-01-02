"""Example film for the cine look, indoors: night to morning in one bedroom.
She sits up in bed hugging a heavy sack (yesterday); she sets it down by the door; morning light crosses the wall and she stretches,
with a cat asleep on the sack. Cold moonlight from the right, then warm sun from the right: light() changes, so does everything."""
from cine import *
from story_reel import Shot

QUOTE = "You carry yesterday into bed with you. Set it down by the door. Morning has room for you."
CREDITS = "Eckhart Tolle|Thich Nhat Hanh"
MOOD = "tender"
COVER = 1.0

HER = dict(coat="#c9a24a", pants="#5a4a78", skin="#a86f4c", hair="#2c1a1e", hairdo="long", shoes="#a86f4c", coat_len=.08)
SACK, FLOOR_Y = "#7d6a62", 1330


def window(c, x, y, w, h, k, t):
    """k 0 night .. 1 morning."""
    box(c, x - 26, y - 26, w + 52, h + 60, mixc("#4a5276", "#f3e6d2", k), 8)
    c.save()
    c.rectangle(x, y, w, h)
    c.clip()
    g = cairo.LinearGradient(0, y, 0, y + h)
    for p, a, b in ((0, "#16204a", "#9fd0ea"), (1, "#3b4d86", "#ffe3b0")):
        g.add_color_stop_rgba(p, *mixc(a, b, k))
    c.set_source(g)
    c.paint()
    if k < .5:
        sun_disc(c, x + w * .66, y + h * .28, 30, "#f6f3e4", "#9fb4ea", .5)
    for i, (dx, r) in enumerate(((.05, 90), (.42, 120), (.9, 100))):
        oval(c, x + w * dx, y + h + 10, r, r * .9, mixc("#1c2a4a", "#7fae74", k))
    c.restore()
    for a, b in (((x + w / 2, y), (x + w / 2, y + h)), ((x, y + h * .5), (x + w, y + h * .5))):
        line(c, [a, b], 14, mixc("#4a5276", "#f3e6d2", k))
    box(c, x - 40, y + h + 22, w + 80, 24, mixc("#59628a", "#fff3e0", k), 5)


def sack(c, x, y, s, squash=0.0, tie=0.0):
    """A lumpy, heavy sack resting on (x, y)."""
    w, h = s * (1 + .10 * squash), s * (1.08 - .16 * squash)
    blob(c, [(x - w * .52, y), (x - w * .62, y - h * .36), (x - w * .40, y - h * .74), (x - w * .12, y - h * .90), (x + w * .14, y - h * .90),
             (x + w * .44, y - h * .70), (x + w * .60, y - h * .34), (x + w * .50, y)], SACK, .5)
    for a, b, d in ((-.30, .55, .2), (.10, .48, -.2), (.34, .30, .1)):
        line(c, [(x + w * a, y - h * b), (x + w * (a + .10), y - h * (b - .12)), (x + w * (a + d * .5), y - h * (b - .26))], s * .016, (.16, .10, .16, .45))
    blob(c, [(x - w * .13, y - h * .88), (x - w * .24, y - h * 1.10), (x + wob(tie, 2, s * .01), y - h * 1.02), (x + w * .22, y - h * 1.12), (x + w * .13, y - h * .88)], mixc(SACK, "#ffffff", .08), .4)
    tube(c, [(x - w * .15, y - h * .88), (x, y - h * .85), (x + w * .15, y - h * .88)], [s * .06] * 3, "#c8553d")


def bed(c, x, y, k, back=True):
    """Headboard on the left, feet to the right. back: the parts behind her; otherwise the blanket over her legs."""
    wood, sheet, quilt = mixc("#5d4656", "#b98560", k), mixc("#8f9cc4", "#fff6e8", k), mixc("#3f5590", "#6fa0c0", k)
    if back:
        box(c, x - 40, y - 420, 54, 560, wood, 18, tex=.35)
        box(c, x + 640, y - 150, 44, 290, wood, 14, tex=.35)
        box(c, x, y + 6, 660, 76, wood, 8, tex=.35)
        blob(c, [(x + 10, y + 14), (x + 6, y - 80), (x + 60, y - 112), (x + 600, y - 112), (x + 640, y - 84), (x + 640, y + 14)], sheet, .15)
        blob(c, [(x + 18, y - 104), (x + 30, y - 196), (x + 96, y - 232), (x + 190, y - 196), (x + 200, y - 120), (x + 120, y - 96)], mixc(sheet, "#ffffff", .15), .1)
    else:
        blob(c, [(x + 218, y + 40), (x + 200, y - 120), (x + 268, y - 196), (x + 420, y - 176), (x + 560, y - 168), (x + 640, y - 134), (x + 662, y + 52),
                 (x + 440, y + 62)], quilt, .3)
        for a in (.30, .55, .78):
            line(c, [(x + 660 * a + 30, y - 150), (x + 660 * a + 14, y - 50), (x + 660 * a + 40, y + 48)], 5, (*mixc(quilt, "#101020", .5)[:3], .4))
        blob(c, [(x + 200, y - 118), (x + 262, y - 204), (x + 330, y - 200), (x + 300, y - 116), (x + 290, y + 48), (x + 218, y + 42)], mixc(quilt, "#ffffff", .35), .15)


def night(c, t, T):
    k0 = 1 + .05 * seg(t, 0, T.dur)
    cam(c, 560, 1120, k0)
    c.translate(560 - W / 2, 1120 - H / 2)
    light(.75, -.6, "#b9cbff", "#141a3c")
    room(c, FLOOR_Y, "#4a5687", "#3c3350")
    window(c, 690, 715, 270, 330, 0, t)
    window_light(c, 120, 760, 330, 330, -.45, "#a9bcff", .42)
    glow(c, 825, 880, 620, "#8fa6ff", .25)
    contact(c, 500, FLOOR_Y + 160, 470, 46, .8)
    with solid(c, rim=.6) as g:
        bed(g, 130, FLOOR_Y + 20, 0)
    sigh = wob(t, 2.4, 1)
    p = pose(lean=-6 + 2 * sigh, head=14 + 2 * sigh, arm=(58 + sigh, 50), arm2=(64 + sigh, 44), leg=(72, 2), leg2=(74, 3))
    x, gy, h = 330, FLOOR_Y - 92, 690
    with solid(c, rim=.95, rimw=9, shadow=(-46, 20, 26, .5)) as g:
        person(g, x, gy, h, p, mood=-.8, eyes="open", blink=1 if 1.5 < t < 1.64 else 0, hands="open", **HER)
        sack(g, x + 196, gy - 30 + 3 * sigh, 300, .5 + .2 * sigh, t)
        person(g, x, gy, h, p, mood=-.8, arms="near", hands="open", **HER)
    with solid(c, rim=.6) as g:
        bed(g, 130, FLOOR_Y + 20, 0, back=False)
    with solid(c, rim=.7, blur=7) as g:                    # bedside plant close to the lens
        for i in range(7):
            a = math.radians(-150 + i * 22 + wob(t, 4, 2, i * .2))
            tube(g, [(1010, H - 40), (1010 + math.cos(a) * 130, H - 150 + math.sin(a) * 130), (1010 + math.cos(a) * 270, H - 170 + math.sin(a) * 210)], [18, 44, 6], "#2f5a58")
    motes(c, t, 22, "#c9d6ff", .45, 600, 1700, 8)


def door_shot(c, t, T):
    """Low, by the door: the sack comes down on "down", dust jumps, her hand lets go."""
    td = T.at("down") + .12
    k = seg(t, td - .55, td)
    thud = max(0, 1 - abs(t - td - .06) / .16) if t > td - .05 else 0
    cam(c, 540, 1100 + 5 * thud, 1.0 + .04 * seg(t, 0, T.dur))
    c.translate(540 - W / 2, 1100 - H / 2)
    light(-.55, -.6, "#ffd9a0", "#141a3c")
    y = 1420
    room(c, y, "#46517f", "#43364e")
    with solid(c, rim=.5, shadow=(26, 10, 24, .5)) as g:    # the door
        box(g, 250, 620, 470, y - 620 + 4, "#39436e", 6)
        box(g, 276, 646, 418, y - 642, "#5d6aa0", 4, tex=.3)
        for q in (690, 1060):
            box(g, 330, q, 310, 300 if q < 1000 else 310, "#54609a", 8, tex=.25, shade=(.5, .5, .5))
        circle(g, 640, 1034, 24, "#e2b65c")
    over(c, "#ffcf8a", np.pad(np.full((3, 52), .95, np.float32), ((12, 12), (8, 8))), 242, y - 110, 7)   # hall light under the door
    glow(c, 485, y + 6, 420, "#ffbf70", .55)
    sx, sy = 560, lerp(y - 190, y + 120, k * k)
    contact(c, sx, y + 122, 250 * (.5 + .5 * k), 34, .35 + .45 * k)
    go = seg(t, td + .25, td + .8)
    with solid(c, rim=.95, rimw=9, shadow=(40, 14, 24, .5)) as g:
        sack(g, sx, sy, 380, .9 * thud + .25 * k, t)
        hx, hy = sx + 6 + 330 * go, sy - 410 - 190 * go
        tube(g, [(1200, hy - 250), (hx + 210, hy - 190), (hx + 40, hy - 34)], [150, 116, 78], HER["coat"], .25)
        hand(g, hx + 44, hy - 30, 128 - 24 * go, 78, HER["skin"], "open" if go > .1 else "fist")
    for i in range(16):                                     # dust from the thud
        q = clamp((t - td) / .9)
        if 0 < q < 1:
            s = -1 if i % 2 else 1
            circle(c, sx + s * (200 + (i * 37 % 120) * q * 2.2), y + 110 - (i * 53 % 90) * q, 10 + 16 * q * (i % 3), (1, .9, .78, .30 * (1 - q)))
    motes(c, t, 24, "#ffdca8", .5, 700, 1600, 10)


def morning(c, t, T):
    tr = T.at("room")
    k = seg(t, 0, 1.1)
    cam(c, 540, 1100, 1.07 - .07 * seg(t, 0, T.dur))
    c.translate(540 - W / 2, 1100 - H / 2)
    light(.75, -.6, "#ffe9bd", "#5a3f6a")
    room(c, FLOOR_Y, mixc("#b9b3c4", "#f0dcc4", k), "#b07f5e")
    window(c, 690, 715, 270, 330, .55 + .45 * k, t)
    window_light(c, 330 - 190 * k, 720, 360, 360, -.45, "#fff0c0", .35 + .55 * k, sway=wob(t, 6, 1))
    window_light(c, 560, FLOOR_Y + 210, 420, 190, -1.1, "#fff0c0", .7 * k, sway=wob(t, 6, 1, .3))
    shafts(c, t, 560, 1500, -500, "#fff0cc", .30 * k, n=3, soft=220)
    contact(c, 500, FLOOR_Y + 160, 470, 46, .5)
    with solid(c, rim=.6) as g:
        bed(g, 130, FLOOR_Y + 20, k)
    up = seg(t, .25, tr)
    s = wob(t, 2.2, 1.5)
    p = mixpose(pose(lean=2, head=4, arm=(40, 60), arm2=(46, 56), leg=(72, 2), leg2=(74, 3)),
                pose(lean=-9, head=-20 + s, arm=(204 + s, 14), arm2=(168 - s, -10), leg=(72, 2), leg2=(74, 3)), up)
    with solid(c, rim=1, rimw=9, shadow=(-40, 18, 26, .32)) as g:
        person(g, 330, FLOOR_Y - 92, 690, p, mood=.6 + .4 * up, eyes="closed" if .35 < t < tr + .3 else "open", hands="open", **HER)
    with solid(c, rim=.6) as g:
        bed(g, 130, FLOOR_Y + 20, k, back=False)
    contact(c, 905, 1712, 150, 24, .5)
    with solid(c, rim=.9, shadow=(-22, 8, 16, .35)) as g:   # yesterday, smaller, with the cat asleep on it
        sack(g, 905, 1710, 190, .9, 0)
        br = 1 + .03 * wob(t, 2.6, 1)
        oval(g, 905, 1534, 92, 46 * br, "#e08a4a", .25)
        circle(g, 840, 1530, 34, "#e08a4a", .2)
        for d in (-20, 12):
            poly(g, [(840 + d - 8, 1508), (840 + d + 2, 1480), (840 + d + 14, 1506)], "#d47c3e")
        tube(g, [(988, 1548), (1000 + wob(t, 2.6, 5), 1580), (960, 1596)], [26, 22, 12], "#d47c3e")
        line(g, [(824, 1532), (832, 1537), (840, 1532)], 4, "#3a2024")
    motes(c, t, 40, "#fff2cf", .75, 560, 1700, 10, size=3.6)


door_shot.fast = lambda t, T: T.at("down") - .30 < t < T.at("down") + .14
SHOTS = [Shot(night, sents=(0,), text="top"), Shot(door_shot, sents=(1,), text="top"), Shot(morning, sents=(2,), text="top")]
