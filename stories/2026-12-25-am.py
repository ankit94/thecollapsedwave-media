"""You're both waiting for the other to call... The silence IS a tin-can phone that nobody uses.
Shot 1: two old friends in facing windows across a snowy street, each staring at her can; the string
between them sags and fills with snow. Shot 2: close on her; she looks at the can, takes a breath and
on "first" lifts it to her mouth. Shot 3: her words run down the string, shaking the snow off; the other
can jumps, her friend lights up, and the string becomes a line of lights with birds on it."""
from storykit import *
from story_reel import Shot

QUOTE = "You’re both waiting for the other to call. Someone has to go first. Let it be you."
CREDITS = "David Bohm|Ram Dass"
MOOD = "hopeful"
COVER = 1.2
A = dict(coat="#e0a63a", pants="#4a3a5a", skin="#8a5a3c", hair="#ece8ee", hairdo="bun")      # mustard cardigan
B = dict(coat="#c23a52", pants="#3a3550", skin="#efc4a6", hair="#f2eef2", hairdo="bob")      # cranberry sweater
SLATE, PLUM, STONE, SNOW, GOLD = "#3a4670", "#5b4d70", "#7d8aa8", "#eef0f8", "#ffcf7e"
AH, AX, AG = 560, 170, 1692        # her height, x, hidden floor (wide shot)
BH, BX, BG = 470, 880, 1222


def ik(s, h, L, bend=1):
    dx, dy = h[0] - s[0], h[1] - s[1]
    d = max(1e-3, math.hypot(dx, dy))
    a = math.sqrt(max(0.0, L * L - (d / 2) ** 2))
    mx, my = (s[0] + h[0]) / 2, (s[1] + h[1]) / 2
    nx, ny = -dy / d * bend, dx / d * bend
    if ny < 0:
        nx, ny = -nx, -ny
    return mx + nx * a, my + ny * a


def arm(c, s, h, col, skin, w, L):
    e = ik(s, h, L)
    line(c, [s, e], w, col)
    line(c, [e, h], w * .86, col)
    circle(c, h[0], h[1], w * .5, skin, shade=(.5, .5, .3))


def tincan(c, x, y, s, ang, col="#cfd3de"):
    """A tin can centred on (x, y); open end toward -ang, string end toward +ang. Returns the string end."""
    with layer(c):
        c.translate(x, y)
        c.rotate(ang)
        box(c, -s * .6, -s * .42, s * 1.2, s * .84, col, r=s * .06, shade=(0, 1, .35))
        for xx in (-.25, .05, .35):
            line(c, [(s * xx, -s * .42), (s * xx, s * .42)], s * .05, rgba("#8a8fa0", .7), smooth=False)
        oval(c, -s * .6, 0, s * .13, s * .42, "#3a3d4c")
        oval(c, s * .6, 0, s * .1, s * .42, mixc(col, "#ffffff", .3))
    return x + math.cos(ang) * s * .66, y + math.sin(ang) * s * .66


def cord(c, p0, p1, sag, t, snowk=1.0, wave=-1.0, lights=0.0, w=5, col="#e8dcc2"):
    """The string. snowk 0..1 how much snow sits on it; wave = how far (0..1+) the voice has run;
    lights 0..1+ how far the little lights have come on."""
    N = 40
    pts = []
    for i in range(N + 1):
        u = i / N
        x, y = lerp(p0[0], p1[0], u), lerp(p0[1], p1[1], u) + sag * 4 * u * (1 - u)
        if wave > -1:
            d = u - wave
            y += 22 * math.exp(-d * d * 60) * math.sin(u * 50 - t * 30) * (1 if wave < 1.05 else 0)
        pts.append((x, y))
    line(c, pts, w, col)
    at = lambda u: pts[min(N, int(round(u * N)))]
    r = random.Random(5)
    for k in range(16):                              # snow lumps sitting on it
        u = (k + .5) / 16 + r.uniform(-.015, .015)
        if snowk <= k / 16 * .8:
            continue
        x, y = at(u)
        fall = (wave - u) * 1100 if wave > u else 0
        if fall > 0:
            x += r.uniform(-40, 40) * fall / 600
        a = 1 - clamp(fall / 700)
        if a > 0:
            yy = y - 8 + fall + .0012 * fall * fall
            rr = 15 * (1 + .35 * r.random())
            oval(c, x, yy, rr, rr * .55, rgba(SNOW, a))
            circle(c, x + rr * .3, yy - rr * .35, rr * .45, rgba(SNOW, a))
    if lights > 0:
        cols = [GOLD, "#ff9a7a", "#fff2c8", "#ffd36a"]
        for k in range(13):
            u = (k + .5) / 13
            a = pop(lights, u * .8, .35)
            if a > 0:
                x, y = at(u)
                glow(c, x, y + 10, 46 * a, cols[k % 4], .55 * clamp(a))
                circle(c, x, y + 10, 8 * a, cols[k % 4])
    return at


def facade(c, x0, x1, y0, col, warm, t, seed, wins):
    box(c, x0, y0, x1 - x0, H - y0 + 20, col, tex=.25, shade=(-1, 0, .3))
    box(c, x0 - 14, y0 - 22, x1 - x0 + 28, 34, mixc(col, "#1b1238", .35), r=6, tex=.2)
    blob(c, [(x0 - 18, y0 - 18), (x0 + 60, y0 - 40), (x1 - 80, y0 - 36), (x1 + 18, y0 - 18), (x1 + 18, y0 - 4), (x0 - 18, y0 - 4)], SNOW, tex=.1)
    for i, (wx, wy, ww, wh) in enumerate(wins):     # neighbours' windows, they wake up at the end
        on = clamp(warm * 2.2 - i * .35)
        box(c, wx - 8, wy - 8, ww + 16, wh + 16, mixc(col, "#1b1238", .3), r=4)
        box(c, wx, wy, ww, wh, mixc("#26304f", "#ffc879", on), r=3)
        if on > 0:
            glow(c, wx + ww / 2, wy + wh / 2, ww * 1.4, GOLD, .35 * on)
        line(c, [(wx + ww / 2, wy), (wx + ww / 2, wy + wh)], 6, mixc(col, "#1b1238", .3), smooth=False)
        blob(c, [(wx - 12, wy + wh + 8), (wx + ww / 2, wy + wh - 4), (wx + ww + 12, wy + wh + 8), (wx + ww + 12, wy + wh + 16), (wx - 12, wy + wh + 16)], SNOW)


def friend_window(c, wx, wy, ww, wh, warm, inner):
    """A window cut into the wall; inner() draws who sits inside. Returns nothing."""
    with layer(c):
        c.rectangle(wx, wy, ww, wh)
        c.clip()
        box(c, wx, wy, ww, wh, mixc("#28304e", "#7a4a4a", warm))
        glow(c, wx + ww / 2, wy + wh * .45, ww * .9, mixc("#8a9ad0", GOLD, warm), .18 + .5 * warm)
        inner()
    for x, w in ((wx - 14, 18), (wx + ww - 4, 18)):    # curtains
        box(c, x, wy - 10, w, wh + 10, mixc("#d9cbb0", "#ffe2b0", warm), r=6, tex=.2)
    box(c, wx - 22, wy - 24, ww + 44, 24, "#2b2440", r=4)


def sill(c, wx, wy, ww, wh, warm):
    box(c, wx - 30, wy + wh - 6, ww + 60, 40, mixc("#d8d2e0", "#f5e0c0", warm), r=6, tex=.2)
    blob(c, [(wx - 30, wy + wh - 4), (wx + 40, wy + wh - 18), (wx + ww * .6, wy + wh - 14), (wx + ww + 30, wy + wh - 4)], SNOW)


def street(c, t, T, warm, snowk, sag, a_can, b_can, a_mood, b_mood, wave=-1.0, lights=0.0, jump=0.0, a_eyes="down", b_eyes="down", birds=0.0):
    """The whole street, wide. a_can/b_can: 'lap' or 'mouth' (0..1 between them)."""
    sky(c, [(0, mixc(SLATE, "#3d3a6c", warm)), (.38, mixc("#4f5d8a", "#9a6f92", warm)), (.62, mixc("#7f88b0", "#e8a47e", warm)), (1, mixc("#8f97bb", "#f6c98a", warm))])
    if warm > 0:
        glow(c, 540, 1500, 700, "#ffd9a0", .5 * warm)
    # far street in the gap
    for i, (x, y, w) in enumerate([(400, 1260, 120), (500, 1180, 110), (590, 1300, 90)]):
        box(c, x, y, w, 800, mixc("#6f789e", "#c38a88", warm), tex=.2)
    for i in range(6):
        box(c, 420 + (i % 3) * 70, 1330 + (i // 3) * 110, 22, 30, mixc("#9aa4c8", GOLD, warm), r=3)
    line(c, [(540, 1900), (540, 1380), (565, 1360)], 10, "#262038", smooth=False)
    glow(c, 572, 1372, 120, GOLD, .55)
    circle(c, 572, 1372, 12, "#fff0c8")
    box(c, -20, 1840, W + 40, 100, SNOW, tex=.15)
    # buildings
    facade(c, -30, 440, 1080, STONE, warm, t, 1, [(70, 1660, 110, 140), (280, 1660, 110, 140)])
    facade(c, 640, 1110, 640, PLUM, warm, t, 2, [(700, 1260, 100, 130), (860, 1260, 100, 130), (700, 1560, 100, 130), (860, 1560, 100, 130)])
    # her window (lower left)
    awx, awy, aww, awh = 40, 1150, 370, 360
    bwx, bwy, bww, bwh = 680, 760, 290, 340
    pa, pb = {}, {}

    def her():
        lean = 14 + 4 * wob(t, 3.1) - 10 * a_can
        p = pose(lean=lean, head=16 - 26 * a_can + wob(t, 3.1, 2), arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=.175)
        j = person(c, AX, AG, AH, p, face=1, mood=a_mood, eyes=a_eyes, blink=1 if 1.9 < (t % 4.3) < 2.05 else 0, arms="none", **A)
        sh = (j["neck"][0] + AH * .03, j["neck"][1] + AH * .07)
        hx, hy = j["head"]
        cx, cy = lerp(sh[0] + 128, hx + 1.3 * j["r"], a_can), lerp(sh[1] + 8, hy + .55 * j["r"], a_can)
        pa.update(sh=sh, can=(cx, cy))
    def him_b():
        lean = 12 + 4 * wob(t, 3.7, 1, .4) - 10 * b_can
        p = pose(lean=lean, head=16 - 26 * b_can + wob(t, 3.7, 2), arm=(30, 50), arm2=(34, 46), leg=(84, 82), leg2=(80, 76), seat=.175)
        j = person(c, BX, BG, BH, p, face=-1, mood=b_mood, eyes=b_eyes, blink=1 if .8 < (t % 3.9) < .95 else 0, arms="none", **B)
        sh = (j["neck"][0] - BH * .03, j["neck"][1] + BH * .07)
        hx, hy = j["head"]
        bj = jump * abs(math.sin(t * 26)) * 18
        cx, cy = lerp(sh[0] - 112, hx - 1.3 * j["r"], b_can), lerp(sh[1] + 25, hy + .55 * j["r"], b_can) - bj
        pb.update(sh=sh, can=(cx, cy))
    friend_window(c, awx, awy, aww, awh, warm, her)
    friend_window(c, bwx, bwy, bww, bwh, warm, him_b)
    # the string, from can to can, drawn behind the cans
    a_ang = lerp(-.35, -.55, a_can)
    b_ang = math.pi + lerp(.35, .2, b_can)
    ae = (pa["can"][0] + math.cos(a_ang) * 50, pa["can"][1] + math.sin(a_ang) * 50)
    be = (pb["can"][0] + math.cos(b_ang) * 42, pb["can"][1] + math.sin(b_ang) * 42)
    cord(c, ae, be, sag, t, snowk, wave, lights)
    sill(c, awx, awy, aww, awh, warm)
    sill(c, bwx, bwy, bww, bwh, warm)
    # cans in hands, above the sills
    with layer(c):
        c.rectangle(awx - 40, awy, aww + 80, awh + 30)
        c.clip()
        arm(c, pa["sh"], (pa["can"][0] - 30, pa["can"][1] + 22), mixc(A["coat"], "#2a1a20", .35), A["skin"], 30, AH * .2)
        tincan(c, *pa["can"], 76, a_ang)
        arm(c, pa["sh"], (pa["can"][0] + 6, pa["can"][1] + 28), A["coat"], A["skin"], 32, AH * .21)
    with layer(c):
        c.rectangle(bwx - 40, bwy, bww + 80, bwh + 30)
        c.clip()
        arm(c, pb["sh"], (pb["can"][0] + 26, pb["can"][1] + 20), mixc(B["coat"], "#2a1a20", .35), B["skin"], 26, BH * .2)
        tincan(c, *pb["can"], 64, b_ang)
        arm(c, pb["sh"], (pb["can"][0] - 6, pb["can"][1] + 24), B["coat"], B["skin"], 28, BH * .21)
    cat(c, 930, bwy + bwh - 4, 70, "#2a2438", tail=wob(t, 1.8), face=-1)
    if birds > 0:                                   # two birds come to sit on the string
        for i, (u, sx, sy) in enumerate([(.42, -200, 900), (.58, 1300, 760)]):
            k = seg(birds, i * .25, .75 + i * .25)
            if k <= 0:
                continue
            tx, ty = lerp(ae[0], be[0], u), lerp(ae[1], be[1], u) + sag * 4 * u * (1 - u) - 4
            bird(c, lerp(sx, tx, k), lerp(sy, ty, k) - 80 * math.sin(math.pi * k), 26, flap=t * 6 + i, col="#2b2540",
                 face=1 if sx < tx else -1, sit=k >= .98)
    with layer(c):                                  # snow, kept out of the words
        c.rectangle(0, 660, W, H)
        c.clip()
        snow(c, t, 70, .75 - .35 * warm, 7, SNOW, 80)


def waiting(c, t, T):
    z = 1.08 + .05 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, W / 2, H / 2, z)
        street(c, t, T, 0, .35 + .65 * seg(t, 0, T.dur), 80 + 60 * seg(t, 0, T.dur), 0, 0, -.8, -.8)
    tint(c, "#1a2040", .10)


def first(c, t, T):
    """Close on her. Looks at the can, breathes, and on 'first' lifts it to her mouth."""
    tf = T.at("first")
    look = seg(t, 0, .9)
    lift = seg(t, tf - .35, tf + .25)
    breath = seg(t, tf - 1.1, tf - .4) * (1 - lift)
    sky(c, [(0, "#2e3658"), (1, "#3a4468")])
    glow(c, 820, 1100, 900, "#8a9ad0", .18)
    # window behind her: the street and her friend's window far away
    wx, wy, ww, wh = 640, 660, 440, 900
    with layer(c):
        c.rectangle(wx, wy, ww, wh)
        c.clip()
        sky(c, [(0, "#4f5d8a"), (1, "#8f97bb")])
        box(c, 760, 700, 400, 1000, PLUM, tex=.25)
        box(c, 880, 760, 120, 150, "#2a2a48", r=4)
        glow(c, 940, 835, 120, "#9aa8d8", .25)
        person(c, 945, 920, 150, "sit_chair", face=-1, mood=-.6, eyes="down", **B)
        box(c, 866, 905, 148, 18, "#d8d2e0", r=3)
        snow(c, t, 40, .7, 3, SNOW, 70)
    box(c, wx - 20, wy - 20, 24, wh + 40, "#1e2238")
    line(c, [(wx + ww / 2 + 60, wy), (wx + ww / 2 + 60, wy + wh)], 14, "#1e2238", smooth=False)
    # a photo on the wall: the two of them, little girls
    box(c, 90, 700, 190, 160, "#c9a66a", r=6)
    box(c, 104, 714, 162, 132, "#e9d7b0", r=3)
    person(c, 150, 836, 96, "stand", face=1, mood=1, coat=A["coat"], skin=A["skin"], hair="#1e1418", hairdo="bun")
    person(c, 220, 836, 92, "stand", face=-1, mood=1, coat=B["coat"], skin=B["skin"], hair="#c08a4a", hairdo="bob")
    # her
    hh, gx, gy = 1300, 290, 1944
    lean = lerp(18, 8, look) - 10 * lift + 6 * breath
    p = pose(lean=lean, head=lerp(22, 26, look) - 40 * lift - 10 * breath + wob(t, 3, 1.5), arm=(30, 50), arm2=(34, 46),
             leg=(84, 82), leg2=(80, 76), seat=.175)
    mood = lerp(-.7, -.4, look) + 1.0 * lift
    eyes = "down" if lift < .5 else "open"
    j = person(c, gx, gy, hh, p, face=1, mood=mood, eyes=eyes, blink=1 if .9 < t < 1.05 else 0, arms="none", **A)
    sh = (j["neck"][0] + hh * .03, j["neck"][1] + hh * .07)
    hx, hy = j["head"]
    r = j["r"]
    cx, cy = lerp(sh[0] + 190, hx + 1.32 * r, lift), lerp(sh[1] + 200 - 20 * look, hy + .5 * r, lift)
    ang = lerp(-.25, -.45, lift)
    end = (cx + math.cos(ang) * 125, cy + math.sin(ang) * 125)
    cord(c, end, (915, 905), 90 - 40 * lift, t, .9, wave=(t - tf) * .5 if t > tf else -1.0, w=7)
    arm(c, sh, (cx - 60, cy + 50), mixc(A["coat"], "#2a1a20", .35), A["skin"], 70, hh * .2)
    tincan(c, cx, cy, 190, ang)
    arm(c, sh, (cx + 10, cy + 64), A["coat"], A["skin"], 76, hh * .215)
    if lift > .6:                                  # her voice going into the can
        for i in range(3):
            k = ((t - tf) * 1.6 + i / 3) % 1
            with layer(c, (1 - k) * clamp((t - tf) * 3)):
                c.arc(end[0], end[1], 30 + 110 * k, -1.2, .4)
                c.set_line_width(6)
                c.set_source_rgba(1, .9, .7, 1)
                c.stroke()
    tint(c, "#1a2040", .06)


def answer(c, t, T):
    ty = T.at("you")
    tw = ty + .25                                   # the voice reaches her friend
    wave = seg(t, 0, tw) * 1.08 if t < tw else 1.08
    warm = seg(t, tw, tw + 1.6)
    z = 1 - .06 * seg(t, 0, T.dur)
    with layer(c):
        cam(c, W / 2, H / 2 - 40 * seg(t, 0, T.dur), z)
        street(c, t, T, warm, 1, lerp(140, 70, seg(t, 0, tw)), 1, seg(t, tw + .3, tw + .9),
               lerp(.2, 1, warm), lerp(-.6, 1, seg(t, tw + .1, tw + .7)), wave=wave,
               lights=clamp((t - tw - .2) / 1.1) * 1.3, jump=1 if tw - .05 < t < tw + .4 else 0,
               a_eyes="open", b_eyes="wide" if tw - .05 < t < tw + .5 else ("open" if t > tw else "down"),
               birds=clamp((t - tw - .5) / 1.4))


SHOTS = [Shot(waiting, sents=(0,), text="top"), Shot(first, sents=(1,), text="top"), Shot(answer, sents=(2,), text="top")]
