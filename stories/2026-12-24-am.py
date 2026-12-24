"""You leave the light on for someone who left... The porch light IS the hope. Shot 1: he waits by it,
the road stays empty and the sky looks blank. Shot 2: close on the lantern, his hand, dark.
Shot 3: with the light off, the sky was full all along. The payoff is something only the dark shows."""
from storykit import *
from story_reel import Shot

QUOTE = "You leave the light on for someone who left. Turn it off. Look how many stars were waiting."
CREDITS = "Rumi|Ram Dass"
MOOD = "tender"
HIM = dict(coat="#5b8f8a", pants="#3b3350", hair="#8d8a98", hairdo="short", skin="#d9a27e", scarf="#e0b04a")


def yard(c, t, on, person_fn):
    """The same porch, lit (on=1) or dark (on=0)."""
    k = 1 - on
    f = hill(c, 1500, 26, 14, mixc("#5a4a5e", "#1d2547", k), tex=.3, slope=.05)
    path_col = mixc("#8a6f70", "#2d3862", k)            # the empty road, winding off to nowhere
    blob(c, [(1000, 2000), (640, 1980), (700, 1720), (930, 1600), (820, 1530), (880, 1526), (1010, 1600), (900, 1730)], path_col, tex=.2)
    for i in range(4):                                 # fence
        x = 700 + i * 120
        line(c, [(x, f(x) + 14), (x, f(x) - 74)], 12, mixc("#7a5d62", "#28305a", k))
    line(c, [(690, f(690) - 48), (1100, f(1100) - 48)], 8, mixc("#7a5d62", "#28305a", k))
    wall, dark = mixc("#c98f6a", "#2c3260", k), mixc("#6d4450", "#1b2148", k)
    box(c, -60, 930, 500, 700, wall, tex=.28, shade=(-1, 0, .5))
    for y in range(1000, 1620, 62):
        line(c, [(-60, y), (438, y)], 3, mixc(wall, "#1b1238", .28))
    poly(c, [(-80, 950), (-80, 780), (520, 950)], dark, tex=.3)
    box(c, 90, 1130, 210, 480, mixc("#7d3f46", "#20264f", k), r=14, tex=.25)
    circle(c, 270, 1390, 10, "#e8c27a")
    box(c, -60, 1590, 580, 60, dark, tex=.3)
    box(c, -60, 1640, 660, 60, mixc(dark, "#120a24", .25), tex=.3)
    lx, ly = 372, 1130
    line(c, [(438, 1060), (lx, 1060), (lx, ly - 40)], 9, "#241c30")
    box(c, lx - 28, ly - 40, 56, 78, mixc("#38406e", "#ffe6a8", on), r=8)
    line(c, [(lx - 34, ly - 42), (lx + 34, ly - 42)], 10, "#241c30")
    line(c, [(lx - 34, ly + 40), (lx + 34, ly + 40)], 10, "#241c30")
    if on > 0:
        fl = 1 + wob(t, .9, .03) + wob(t, .37, .02)
        glow(c, lx, ly, 640 * fl, "#ffc46b", .85 * on)
        glow(c, lx, ly, 170, "#fff0c8", .8 * on)
        for i in range(4):                             # moths, the only visitors
            a = t * (1.6 + i * .5) + i * 1.7
            bird(c, lx + math.cos(a) * (70 + 22 * i), ly + math.sin(a * 1.4) * (46 + 12 * i), 9, flap=t * 7 + i, col="#fff1d0")
    person_fn(f)


def waiting(c, t, T):
    sky(c, [(0, "#3a3350"), (.5, "#574560"), (.8, "#77566a"), (1, "#77566a")])
    z = 1 + .05 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, W / 2, H / 2 + 20 * z, z)

        def him(f):
            p = pose(lean=16, head=wob(t, 3.4, 3) + 4, arm=(34, 40), arm2=(40, 36), leg=(88, 84), leg2=(82, 74), seat=.10)
            person(c, 480, 1702, 440, p, mood=-.9, eyes="open", blink=1 if 1.5 < t < 1.65 else 0, wind=.3 + .1 * wob(t, 2.2), **HIM)
        yard(c, t, 1, him)
    line_t = t * .16
    for i in range(7):                                 # leaves crossing the empty road
        x = (i * 190 + 900 * line_t) % (W + 100) - 50
        oval(c, x, 1640 + (i * 53) % 190 + wob(t, 1.4, 16, i * .3), 13, 6, "#d98a58", rot=60 * math.sin(t * 2 + i))


def click(c, t, T):
    off = seg(t, T.at("off") + .1, T.at("off") + .3)
    on = 1 - off
    sky(c, [(0, mixc("#4b3a50", "#0f1736", off)), (.6, mixc("#9a6a5c", "#18224c", off)), (1, mixc("#7a5058", "#1c2858", off))])
    stars(c, 60, 1500, t, off * .8, 11)
    sw = wob(t, 1.5, 3)
    with layer(c):
        c.translate(540, 560)
        c.rotate(math.radians(sw))
        line(c, [(-60, 180), (-46, 96), (0, 70), (46, 96), (60, 180)], 14, "#1d1628")  # carry handle
        poly(c, [(-190, 330), (-90, 180), (90, 180), (190, 330)], "#2a2036", tex=.3)
        box(c, -160, 330, 320, 430, mixc("#2a3568", "#ffd98c", on), r=22)
        if on > .02:                                   # the flame
            blob(c, [(0, 430 + wob(t, .5, 8)), (46, 560), (30, 640), (-30, 640), (-46, 560)], (1, .97, .85, on))
        for x in (-160, -54, 54, 160):
            line(c, [(x, 330), (x, 760)], 12, "#2a2036")
        box(c, -195, 755, 390, 56, "#2a2036", r=12, tex=.3)
        glow(c, 0, 550, 760, "#ffb95e", .9 * on)
    k = seg(t, 0, T.at("off"))                         # his hand finds the little wheel
    hx, hy = lerp(1010, 772, k), lerp(1560, 1372, k)
    line(c, [(hx + 420, hy + 330), (hx + 60, hy + 40)], 150, mixc("#22335a", HIM["coat"], .35 + .65 * on))
    circle(c, hx, hy, 74, mixc("#4a4668", HIM["skin"], .35 + .65 * on), shade=(.6, .6, .4))
    for i in range(3):
        line(c, [(hx - 20, hy - 34 + i * 34), (hx - 92, hy - 40 + i * 28)], 34, mixc("#4a4668", HIM["skin"], .35 + .65 * on))


def stars_waiting(c, t, T):
    k = seg(t, 0, 1.8)
    sky(c, [(0, "#070d2b"), (.45, "#15245c"), (.75, "#3b4c93"), (1, "#5a68ae")])
    up = 150 * seg(t, 0, T.dur * .8)
    with layer(c):
        c.translate(0, up * .5)
        with layer(c, .5 * k):                         # the milky way
            for i in range(9):
                glow(c, 80 + i * 125, 1130 - i * 105 + wob(i, 3, 40), 300, ["#8fa4ff", "#d9b8ff", "#ffd9c8"][i % 3], .5)
        r = random.Random(12)
        for i in range(330):                           # stars arrive in a wave, from the hill upward
            x, y = r.uniform(0, W), r.uniform(-100, 1420)
            a = pop(t, .05 + (1420 - y) / 1500 * 1.3 + r.uniform(0, .3), .5)
            if 130 < x < 950 and 250 < y < 610:        # keep the words clean
                continue
            s = r.choice([2, 2.6, 3.2, 4.2, 6]) * (1 + wob(t, r.uniform(1.4, 3), .25, r.random()))
            if a > 0:
                circle(c, x, y, s * a, ["#ffffff", "#ffe9c4", "#cfe0ff"][i % 3])
                if i % 23 == 0:
                    glow(c, x, y, 44, "#dfe8ff", .7 * clamp(a))
        q = clamp((t - T.at("waiting")) / .7)          # and one falls
        if 0 < q < 1:
            x, y = 960 - 520 * q, 660 + 300 * q
            line(c, [(x + 170 * (1 - q), y - 98 * (1 - q)), (x, y)], 6, (1, 1, 1, 1 - q))
    with layer(c):
        c.translate(0, up)

        def him(f):
            s = seg(t, .1, 1.2)
            p = mixpose(pose(lean=14, head=8), pose(lean=-8, head=-30, arm=(14, 10), arm2=(-12, 10)), s)
            person(c, 660, f(660) + 40, 440, p, mood=lerp(-.4, 1, s), eyes="wide" if t < 2.4 else "open", wind=.5 + .12 * wob(t, 2),
                   **{**HIM, "coat": "#4a7a8c", "skin": "#b98a86", "hair": "#8d92b4"})
            cat(c, 850, f(850) + 44, 118, "#141a3c", tail=wob(t, 2), face=-1)
        yard(c, t, 0, him)


SHOTS = [Shot(waiting, sents=(0,)), Shot(click, sents=(1,)), Shot(stars_waiting, sents=(2,))]
