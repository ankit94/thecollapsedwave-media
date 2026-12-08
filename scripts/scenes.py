"""Lo-fi illustrated scenes for theCollapsedWave Reels, drawn in code (no image files, no AI).

Each run describes one scene (or two, cut at the second sentence) as a small JSON spec chosen
to show the quote's message, e.g. letting go -> a paper boat drifting off a lake at dusk:

  {"sky": "dusk", "place": "lake",
   "figures": [{"pose": "sit", "facing": "right", "x": 0.3, "size": 1.0, "hair": "long"}],
   "objects": [{"kind": "paper_boat", "x": 0.62}, {"kind": "fireflies"}],
   "motion": "push_in"}

sky     dusk | night | dawn | golden | blue_hour | overcast | storm
place   lake | sea | field | hills | mountains | city | forest | road | window
figures 0-3 rim-lit silhouettes (back to the viewer or side-on), each:
        pose   stand | walk | sit | reach        facing  away | left | right
        x      0-1 across the frame              size    0.4 (far away) .. 1.3 (close)
        hair   short | long | bun                dress   true / false
        seat   ground | bench | ledge (sitting)  hold    true = holds hands with the next figure
        umbrella / phone / kite   true / false
objects (each may take x, y (0-1 of the height), size, count):
        tree (bare / blossom true), lamp, bench, boat, paper_boat, flower, sprout, path,
        moon, sun, stars, clouds, birds, fireflies, rain, snow, petals, lanterns, mist
motion  push_in | drift | still
Everything that moves repeats exactly every D seconds, so the Reel loops.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TAU = 2 * math.pi
SS = 2  # supersampling for shapes

SKIES = {
    "dusk": dict(top="#15172b", mid="#4c2338", hor="#c9523b", glow="#ff9d60", ground="#0f0a10",
                 rim="#ff8f5c", light="sun", stars=0.12),
    "night": dict(top="#03070f", mid="#0a1b2c", hor="#18404f", glow="#d8edff", ground="#03070a",
                  rim="#94c9e0", light="moon", stars=1.0),
    "dawn": dict(top="#222955", mid="#77508a", hor="#eea19b", glow="#ffe4c8", ground="#161126",
                 rim="#ffc6ae", light="sun", stars=0.3),
    "golden": dict(top="#2d2446", mid="#b05848", hor="#f2ab5c", glow="#fff1c6", ground="#1b110b",
                   rim="#ffd07a", light="sun", stars=0.0),
    "blue_hour": dict(top="#070c26", mid="#1f3271", hor="#6a87c8", glow="#ffdaa4", ground="#070a17",
                      rim="#a8beff", light="moon", stars=0.6),
    "overcast": dict(top="#161c21", mid="#35434b", hor="#77898d", glow="#e0e9e7", ground="#0e1315",
                     rim="#c6d5d5", light="none", stars=0.0),
    "storm": dict(top="#0a0a10", mid="#261e34", hor="#5f4563", glow="#e7d3ff", ground="#070609",
                  rim="#cfb8ff", light="moon", stars=0.0),
}
PLACES = ("lake", "sea", "field", "hills", "mountains", "city", "forest", "road", "window")
HORIZON = dict(lake=1190, sea=1160, field=1250, hills=1120, mountains=1230, city=1330,
               forest=1300, road=1210, window=1200)
NEAR = dict(lake=1650, sea=1690, field=1680, hills=1640, mountains=1650, city=1585,
            forest=1680, road=1720, window=1820)


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    return a * (1 - t) + b * t


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Mask:
    """A supersampled greyscale canvas covering the frame plus a margin for parallax."""

    def __init__(self, W, H, m):
        self.W, self.H, self.m = W, H, m
        self.im = Image.new("L", ((W + 2 * m) * SS, (H + 2 * m) * SS), 0)
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return ((x + self.m) * SS, (y + self.m) * SS)

    def poly(self, pts, v=255):
        self.d.polygon([self.p(x, y) for x, y in pts], fill=v)

    def ellipse(self, x, y, rx, ry, v=255):
        a, b = self.p(x - rx, y - ry)
        c, d = self.p(x + rx, y + ry)
        self.d.ellipse([a, b, c, d], fill=v)

    def line(self, pts, w, v=255):
        self.d.line([self.p(x, y) for x, y in pts], fill=v, width=max(1, int(w * SS)), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.ellipse(x, y, w / 2, w / 2, v)

    def limb(self, a, b, w0, w1, v=255):
        """A tapered limb from a to b (round ends)."""
        (x0, y0), (x1, y1) = a, b
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        self.poly([(x0 + nx * w0 / 2, y0 + ny * w0 / 2), (x1 + nx * w1 / 2, y1 + ny * w1 / 2),
                   (x1 - nx * w1 / 2, y1 - ny * w1 / 2), (x0 - nx * w0 / 2, y0 - ny * w0 / 2)], v)
        self.ellipse(x0, y0, w0 / 2, w0 / 2, v)
        self.ellipse(x1, y1, w1 / 2, w1 / 2, v)

    def alpha(self):
        a = self.im.resize((self.W + 2 * self.m, self.H + 2 * self.m), Image.LANCZOS)
        return np.asarray(a, np.float32) / 255.0


def rim_light(a, light_dir, width=3.0):
    """Edge of mask a that faces the light: a minus a shifted toward the light."""
    lx, ly = light_dir
    sx, sy = int(round(-lx * width)), int(round(-ly * width))
    shifted = np.roll(np.roll(a, sy, axis=0), sx, axis=1)
    r = np.clip(a - shifted, 0, 1)
    return np.asarray(Image.fromarray((r * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)),
                      np.float32) / 255.0


def to_layer(a, color, rim=None, rim_col=None, rim_k=0.0, top=None, bottom=None):
    """RGBA layer from an alpha mask; optional vertical colour gradient and a rim light."""
    h, w = a.shape
    if top is not None:
        y = np.linspace(0, 1, h, dtype=np.float32)[:, None, None]
        col = mix(top, bottom, y) * np.ones((1, w, 1), np.float32)
    else:
        col = np.ones((h, w, 3), np.float32) * color
    if rim is not None and rim_k > 0:
        col = mix(col, rim_col * np.ones_like(col), np.clip(rim * rim_k, 0, 1)[..., None])
    out = np.dstack([np.clip(col, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# ---------------- figures ----------------
def _hair(M, hx, hy, r, hair, side, s):
    if hair == "long":
        if side:
            M.poly([(hx - s * r * 0.1, hy - r * 0.95), (hx - s * r * 1.1, hy - r * 0.2),
                    (hx - s * r * 1.22, hy + r * 2.4), (hx - s * r * 0.45, hy + r * 2.55),
                    (hx - s * r * 0.3, hy + r * 0.9)])
            M.ellipse(hx - s * r * 0.12, hy - r * 0.1, r * 1.06, r * 1.04)
        else:
            M.poly([(hx - r * 1.05, hy), (hx - r * 1.18, hy + r * 2.5), (hx + r * 1.18, hy + r * 2.5),
                    (hx + r * 1.05, hy)])
            M.ellipse(hx, hy + r * 2.45, r * 1.18, r * 0.35)
            M.ellipse(hx, hy - r * 0.05, r * 1.08, r * 1.06)
    elif hair == "bun":
        M.ellipse(hx - (s * r * 0.8 if side else 0), hy - r * (0.7 if side else 1.05), r * 0.52, r * 0.5)
        M.ellipse(hx - (s * r * 0.08 if side else 0), hy - r * 0.05, r * 1.05, r * 1.03)
    else:
        M.ellipse(hx - (s * r * 0.1 if side else 0), hy - r * 0.16, r * 1.06, r * 0.96)


def _head(M, hx, hy, r, side, s, hair):
    M.ellipse(hx, hy, r * (0.92 if side else 0.95), r * 1.06)
    if side:
        M.ellipse(hx + s * r * 0.9, hy + r * 0.1, r * 0.2, r * 0.17)        # nose
        M.ellipse(hx + s * r * 0.55, hy + r * 0.75, r * 0.35, r * 0.3)      # chin/jaw
    _hair(M, hx, hy, r, hair, side, s)


def person(M, bx, by, h, f):
    """Draw one silhouette with feet centred at (bx, by), standing height h (capsule anatomy,
    smoothed afterwards). Returns head/hand positions for props."""
    pose, facing = f.get("pose", "stand"), f.get("facing", "away")
    hair, dress, seat = f.get("hair", "short"), bool(f.get("dress", False)), f.get("seat", "ground")
    phone = bool(f.get("phone"))
    side = facing in ("left", "right")
    s = -1 if facing == "left" else 1
    r = 0.062 * h
    L = M.limb
    if pose == "sit" and not side:
        hip = by - (0.03 * h if seat == "ground" else 0.0)
        ys = hip - 0.36 * h
        M.ellipse(bx, hip - 0.01 * h, 0.13 * h, 0.05 * h)
        if seat == "ground":
            for k in (-1, 1):
                M.ellipse(bx + k * 0.16 * h, hip + 0.005 * h, 0.065 * h, 0.032 * h)
        M.poly([(bx - 0.105 * h, ys + 0.01 * h), (bx + 0.105 * h, ys + 0.01 * h), (bx + 0.09 * h, ys + 0.2 * h),
                (bx + 0.12 * h, hip), (bx - 0.12 * h, hip), (bx - 0.09 * h, ys + 0.2 * h)])
        M.ellipse(bx, ys + 0.03 * h, 0.105 * h, 0.035 * h)
        hands = {}
        for k, name in ((-1, "left"), (1, "right")):
            sh = (bx + k * 0.1 * h, ys + 0.035 * h)
            el = (bx + k * 0.125 * h, ys + 0.17 * h)
            wr = (bx + k * 0.13 * h, hip - 0.04 * h)
            if phone and k == 1:
                wr = (bx + 0.03 * h, ys + 0.14 * h)
            L(sh, el, 0.05 * h, 0.042 * h)
            L(el, wr, 0.042 * h, 0.03 * h)
            hands[name] = wr
        hx, hy = bx, ys - 0.1 * h + (0.012 * h if phone else 0)
        L((bx, ys + 0.02 * h), (hx, hy + r * 0.7), 0.05 * h, 0.045 * h)
        _head(M, hx, hy, r, False, s, hair)
        glow = (bx + 0.02 * h, ys + 0.1 * h) if phone else None
        return dict(head=(hx, hy), hands=hands, top=hy - r, r=r, glow=glow)
    if pose == "sit":
        if seat == "ground":           # hugging the knees
            hip = (bx, by - 0.07 * h)
            M.ellipse(bx - s * 0.02 * h, by - 0.05 * h, 0.085 * h, 0.055 * h)
            sh = (bx + s * 0.055 * h, by - 0.4 * h)
            L(hip, sh, 0.15 * h, 0.125 * h)
            knee = (bx + s * 0.19 * h, by - 0.25 * h)
            ank = (bx + s * 0.245 * h, by - 0.025 * h)
            L((bx, by - 0.075 * h), knee, 0.095 * h, 0.068 * h)
            L(knee, ank, 0.066 * h, 0.045 * h)
            M.ellipse(ank[0] + s * 0.025 * h, by - 0.012 * h, 0.04 * h, 0.014 * h)
            el = (bx + s * 0.12 * h, by - 0.27 * h)
            wr = (bx + s * 0.215 * h, by - 0.19 * h)
            if phone:
                el, wr = (bx + s * 0.13 * h, by - 0.27 * h), (bx + s * 0.17 * h, by - 0.36 * h)
            L((sh[0], sh[1] + 0.03 * h), el, 0.05 * h, 0.04 * h)
            L(el, wr, 0.04 * h, 0.03 * h)
            hx, hy = bx + s * 0.095 * h, by - 0.5 * h
        else:
            seat_y = by - 0.25 * h if seat == "bench" else by
            M.ellipse(bx - s * 0.01 * h, seat_y - 0.035 * h, 0.08 * h, 0.045 * h)
            sh = (bx + s * 0.02 * h, seat_y - 0.36 * h)
            L((bx, seat_y - 0.05 * h), sh, 0.145 * h, 0.125 * h)
            M.ellipse(bx + s * 0.04 * h, seat_y - 0.27 * h, 0.06 * h, 0.075 * h)
            knee = (bx + s * 0.2 * h, seat_y - 0.05 * h)
            ank = (bx + s * 0.215 * h, seat_y + 0.23 * h)
            L((bx, seat_y - 0.045 * h), knee, 0.095 * h, 0.07 * h)
            L(knee, ank, 0.066 * h, 0.045 * h)
            M.ellipse(ank[0] + s * 0.03 * h, ank[1] + 0.008 * h, 0.04 * h, 0.014 * h)
            el = (bx + s * 0.04 * h, seat_y - 0.2 * h)
            wr = (bx + s * 0.13 * h, seat_y - 0.08 * h)
            if phone:
                wr = (bx + s * 0.12 * h, seat_y - 0.26 * h)
            L((sh[0], sh[1] + 0.03 * h), el, 0.05 * h, 0.04 * h)
            L(el, wr, 0.04 * h, 0.03 * h)
            hx, hy = bx + s * 0.035 * h, seat_y - 0.46 * h + (0.012 * h if phone else 0)
        L((sh[0], sh[1] + 0.02 * h), (hx - s * 0.01 * h, hy + r * 0.6), 0.05 * h, 0.045 * h)
        _head(M, hx, hy, r, True, s, hair)
        glow = (wr[0] + s * 0.01 * h, wr[1] - 0.01 * h) if phone else None
        return dict(head=(hx, hy), hands=dict(left=wr, right=wr), top=hy - r, r=r, glow=glow)
    # standing / walking / reaching
    ys, hip = by - 0.815 * h, by - 0.47 * h
    if side:
        hx, hy = bx + s * 0.012 * h, by - h + r * 1.05
        L((bx, ys + 0.04 * h), (bx - s * 0.005 * h, hip), 0.14 * h, 0.12 * h)
        M.ellipse(bx + s * 0.022 * h, ys + 0.11 * h, 0.06 * h, 0.08 * h)
        if pose == "walk":
            legs = [((bx - s * 0.03 * h, by - 0.25 * h), (bx - s * 0.11 * h, by - 0.045 * h)),
                    ((bx + s * 0.07 * h, by - 0.26 * h), (bx + s * 0.12 * h, by - 0.02 * h))]
        else:
            legs = [((bx - s * 0.005 * h, by - 0.25 * h), (bx - s * 0.018 * h, by - 0.02 * h)),
                    ((bx + s * 0.015 * h, by - 0.25 * h), (bx + s * 0.02 * h, by - 0.02 * h))]
        for knee, ank in legs:
            L((bx, hip), knee, 0.09 * h, 0.064 * h)
            L(knee, ank, 0.062 * h, 0.042 * h)
            M.ellipse(ank[0] + s * 0.025 * h, ank[1] + 0.008 * h, 0.04 * h, 0.014 * h)
        if dress:
            M.poly([(bx - s * 0.065 * h, hip - 0.1 * h), (bx + s * 0.065 * h, hip - 0.1 * h),
                    (bx + s * 0.13 * h, by - 0.2 * h), (bx - s * 0.12 * h, by - 0.2 * h)])
        sh = (bx, ys + 0.045 * h)
        if pose == "reach":
            el, wr = (bx + s * 0.12 * h, ys - 0.02 * h), (bx + s * 0.25 * h, ys - 0.11 * h)
        elif phone:
            el, wr = (bx + s * 0.01 * h, ys + 0.17 * h), (bx + s * 0.09 * h, ys + 0.08 * h)
            hx, hy = hx + s * 0.012 * h, hy + 0.012 * h
        elif pose == "walk":
            el, wr = (bx - s * 0.03 * h, ys + 0.17 * h), (bx - s * 0.075 * h, hip + 0.01 * h)
        else:
            el, wr = (bx + s * 0.005 * h, ys + 0.18 * h), (bx + s * 0.025 * h, hip + 0.03 * h)
        L(sh, el, 0.05 * h, 0.042 * h)
        L(el, wr, 0.042 * h, 0.03 * h)
        hands = dict(left=wr, right=wr)
    else:
        hx, hy = bx, by - h + r * 1.05
        M.poly([(bx - 0.11 * h, ys + 0.01 * h), (bx + 0.11 * h, ys + 0.01 * h), (bx + 0.085 * h, by - 0.6 * h),
                (bx + 0.093 * h, hip), (bx - 0.093 * h, hip), (bx - 0.085 * h, by - 0.6 * h)])
        M.ellipse(bx, ys + 0.03 * h, 0.108 * h, 0.036 * h)
        if dress:
            M.poly([(bx - 0.08 * h, by - 0.58 * h), (bx + 0.08 * h, by - 0.58 * h),
                    (bx + 0.15 * h, by - 0.2 * h), (bx - 0.15 * h, by - 0.2 * h)])
            M.ellipse(bx, by - 0.2 * h, 0.15 * h, 0.018 * h)
            for k in (-1, 1):
                L((bx + k * 0.045 * h, by - 0.22 * h), (bx + k * 0.045 * h, by - 0.02 * h), 0.042 * h, 0.034 * h)
        else:
            for k in (-1, 1):
                knee = (bx + k * 0.047 * h, by - 0.25 * h)
                L((bx + k * 0.046 * h, hip - 0.01 * h), knee, 0.088 * h, 0.064 * h)
                L(knee, (bx + k * 0.044 * h, by - 0.02 * h), 0.062 * h, 0.042 * h)
        for k in (-1, 1):
            M.ellipse(bx + k * 0.046 * h, by - 0.01 * h, 0.032 * h, 0.014 * h)
        hands = {}
        for k, name in ((-1, "left"), (1, "right")):
            sh = (bx + k * 0.1 * h, ys + 0.035 * h)
            el = (bx + k * 0.118 * h, ys + 0.18 * h)
            wr = (bx + k * 0.112 * h, hip + 0.02 * h)
            if pose == "reach" and k == 1:
                el, wr = (bx + 0.17 * h, ys - 0.06 * h), (bx + 0.25 * h, ys - 0.2 * h)
            if phone and k == 1:
                el, wr = (bx + 0.12 * h, ys + 0.17 * h), (bx + 0.04 * h, ys + 0.1 * h)
            L(sh, el, 0.05 * h, 0.042 * h)
            L(el, wr, 0.042 * h, 0.03 * h)
            M.ellipse(wr[0], wr[1] + 0.012 * h, 0.017 * h, 0.026 * h)
            hands[name] = wr
        if phone:
            hy += 0.012 * h
    L((bx + (s * 0.004 * h if side else 0), ys + 0.02 * h), (hx, hy + r * 0.7), 0.05 * h, 0.045 * h)
    _head(M, hx, hy, r, side, s, hair)
    glow = None
    if phone:
        wr = hands["right"]
        glow = (wr[0] + (s * 0.01 * h if side else 0), wr[1] - 0.012 * h)
    return dict(head=(hx, hy), hands=hands, top=hy - r, r=r, glow=glow)


def smooth_mask(M, radius):
    """Blur + threshold the supersampled mask so the shapes merge with soft, organic joints."""
    im = M.im.filter(ImageFilter.GaussianBlur(radius * SS))
    M.im = im.point(lambda v: 0 if v < 110 else (255 if v > 146 else int((v - 110) / 36 * 255)))
    M.d = ImageDraw.Draw(M.im)


# ---------------- scene ----------------
class Scene:
    def __init__(self, spec, W, H, D, seed=0, m=60):
        self.W, self.H, self.D, self.m = W, H, D, m
        self.spec = spec
        self.rnd = random.Random(seed)
        sky = spec.get("sky", "dusk")
        if sky not in SKIES:
            sky = "dusk"
        place = spec.get("place", "lake")
        if place not in PLACES:
            place = "lake"
        self.sky_name, self.place = sky, place
        P = {k: (rgb(v) if isinstance(v, str) and v.startswith("#") else v) for k, v in SKIES[sky].items()}
        if spec.get("accent"):
            P["rim"] = rgb(spec["accent"])
        self.P = P
        self.hz = HORIZON[place]
        self.near = NEAR[place]
        self.objs = [o if isinstance(o, dict) else {"kind": o} for o in spec.get("objects", [])]
        self.kinds = {o.get("kind") for o in self.objs}
        self.motion = spec.get("motion", "push_in")
        self.layers = []    # (RGBA image with margin, depth)
        self.glow = np.zeros((H, W, 3), np.float32)
        self.anims = []
        self._light()
        self._sky()
        self._terrain()
        self._figures_and_objects()
        self._animated()

    # ---- light source ----
    def _light(self):
        P, r = self.P, self.rnd
        kind = P["light"]
        for o in self.objs:
            if o.get("kind") in ("sun", "moon"):
                kind = o["kind"]
        self.light_kind = kind
        o = next((o for o in self.objs if o.get("kind") == kind), {})
        if kind == "sun":
            dy = {"dusk": -25, "dawn": -70, "golden": -230}.get(self.sky_name, -120)
            lx, ly = o.get("x", r.uniform(0.32, 0.68)) * self.W, o.get("y", (self.hz + dy) / self.H) * self.H
        elif kind == "moon":
            lx, ly = o.get("x", r.choice([r.uniform(0.18, 0.3), r.uniform(0.7, 0.82)])) * self.W, \
                o.get("y", 0.2 if self.place == "window" else 0.062) * self.H
        else:
            lx, ly = 0.5 * self.W, self.hz - 200
        self.lpos = (lx, ly)

    def light_dir(self, x, y):
        dx, dy = self.lpos[0] - x, self.lpos[1] - y
        L = math.hypot(dx, dy) or 1
        return dx / L, dy / L

    # ---- sky ----
    def _sky(self):
        W, H, m, P, r = self.W, self.H, self.m, self.P, self.rnd
        h, w = H + 2 * m, W + 2 * m
        y = (np.arange(h, dtype=np.float32) - m)[:, None]
        x = (np.arange(w, dtype=np.float32) - m)[None, :]
        t = np.clip(y / self.hz, 0, 1.2)
        a = smooth(t / 0.55)
        b = smooth((t - 0.55) / 0.45)
        col = mix(mix(P["top"], P["mid"], a[..., None]), P["hor"], b[..., None]) * np.ones((1, w, 1))
        # painterly low-frequency texture
        noise = np.zeros((h, w), np.float32)
        rng = np.random.default_rng(r.randint(0, 10 ** 6))
        for scale, amp in ((40, 0.05), (12, 0.03)):
            n = rng.normal(0, 1, (h // scale + 2, w // scale + 2)).astype(np.float32)
            n = np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
            noise += amp * n
        col = col * (1 + noise[..., None])
        lx, ly = self.lpos
        d = np.hypot(x - lx, y - ly)
        if self.light_kind == "sun":
            col = col + P["glow"] * (0.55 * np.exp(-(d / 420) ** 2) + 0.35 * np.exp(-(d / 150) ** 2))[..., None]
            core = np.clip((60 - d) / 3, 0, 1)
            col = mix(col, P["glow"] * 1.05 + 30, core[..., None])
        elif self.light_kind == "moon":
            col = col + P["glow"] * (0.16 * np.exp(-(d / 300) ** 2) + 0.25 * np.exp(-(d / 90) ** 2))[..., None]
            disc = np.clip((44 - d) / 2, 0, 1)
            if self.sky_name in ("night", "blue_hour") and r.random() < 0.6:  # crescent
                d2 = np.hypot(x - lx - 18, y - ly + 10)
                disc = disc * np.clip((d2 - 40) / 2, 0, 1)
            col = mix(col, rgb("#f3efe2"), (disc * 0.96)[..., None])
        else:
            col = col + P["glow"] * (0.08 * np.exp(-((y - self.hz) / 260) ** 2))[..., None]
        # stars
        dens = max(P["stars"], 1.0 if "stars" in self.kinds else 0.0)
        if dens > 0:
            n = int(260 * dens)
            for _ in range(n):
                sx, sy = r.uniform(0, w), r.uniform(0, self.hz * 0.85 + m)
                v = r.uniform(0.25, 1.0) * (1 - sy / (self.hz + m)) ** 0.7
                rr = r.choice([0.7, 0.9, 1.1, 1.5])
                yy, xx = int(sy), int(sx)
                y0, y1, x0, x1 = max(0, yy - 3), min(h, yy + 4), max(0, xx - 3), min(w, xx + 4)
                gy, gx = np.mgrid[y0:y1, x0:x1]
                g = np.exp(-((gx - sx) ** 2 + (gy - sy) ** 2) / (2 * rr ** 2))
                col[y0:y1, x0:x1] += (245 * v * g)[..., None]
        self.sky = np.clip(col, 0, 255).astype(np.uint8)
        # clouds as their own slow layer
        if "clouds" in self.kinds or self.sky_name in ("overcast", "storm"):
            M = Mask(W, H, m)
            n = 12 if self.sky_name in ("overcast", "storm") else 5
            for _ in range(n):
                cx, cy = r.uniform(-0.1, 1.1) * W, r.uniform(0.05, 0.6) * self.hz
                cw = r.uniform(180, 420)
                for _ in range(7):
                    M.ellipse(cx + r.uniform(-cw, cw), cy + r.uniform(-20, 20), r.uniform(70, 160),
                              r.uniform(28, 60), 150)
            a = M.alpha()
            a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(18)),
                           np.float32) / 255
            ccol = mix(P["mid"], P["glow"], 0.25) if self.light_kind != "none" else mix(P["mid"], P["hor"], 0.4)
            low = mix(P["top"], P["mid"], 0.5)
            self.layers.append((to_layer(a * 0.85, None, top=ccol, bottom=low * 0.9 + ccol * 0.1), 0.3))

    # ---- ground layers ----
    def _ridge(self, base, amp, freqs, jag=0.0):
        r = self.rnd
        comps = [(r.uniform(0.6, 1.4) * f, r.uniform(0, TAU), amp / (i + 1)) for i, f in enumerate(freqs)]

        def y(x):
            v = base
            for f, ph, a in comps:
                v -= a * math.sin(f * x / self.W * TAU + ph) if not jag else a * abs(math.sin(f * x / self.W * TAU + ph))
            return v
        return y

    def _band(self, M, yfun, bottom=None):
        xs = np.arange(-self.m, self.W + self.m + 6, 6)
        pts = [(x, yfun(x)) for x in xs]
        bottom = bottom if bottom is not None else self.H + self.m
        M.poly(pts + [(xs[-1], bottom), (xs[0], bottom)])

    def _treeline(self, M, base, height, conifer=True):
        r = self.rnd
        x = -self.m
        while x < self.W + self.m:
            th = height * r.uniform(0.55, 1.1)
            tw = th * r.uniform(0.28, 0.4)
            if conifer:
                tiers = r.randint(4, 6)
                for k in range(tiers):
                    ty = base - th + k * th / tiers
                    ww = tw * (0.35 + 0.65 * (k + 1) / tiers)
                    M.poly([(x, ty), (x - ww / 2, ty + th / tiers * 1.6), (x + ww / 2, ty + th / tiers * 1.6)])
            else:
                for _ in range(5):
                    M.ellipse(x + r.uniform(-tw / 3, tw / 3), base - th * r.uniform(0.45, 0.8),
                              tw * r.uniform(0.35, 0.55), th * r.uniform(0.25, 0.4))
            M.poly([(x - 3, base - th * 0.3), (x + 3, base - th * 0.3), (x + 3, base + 4), (x - 3, base + 4)])
            x += tw * r.uniform(0.45, 0.8)
        M.poly([(-self.m, base), (self.W + self.m, base), (self.W + self.m, base + 30), (-self.m, base + 30)])

    def _add(self, M, depth, shade, rim_k=0.0, grad=True):
        P = self.P
        a = M.alpha()
        col = mix(P["ground"], P["hor"], shade)
        rim = rim_light(a, self.light_dir(self.W / 2, self.hz), 3.0) if rim_k else None
        if grad:
            lay = to_layer(a, None, rim, P["rim"], rim_k, top=col, bottom=P["ground"] * 0.9 + col * 0.1)
        else:
            lay = to_layer(a, col, rim, P["rim"], rim_k)
        self.layers.append((lay, depth))
        return a

    def _terrain(self):
        W, H, hz, r, P = self.W, self.H, self.hz, self.rnd, self.P
        pl = self.place
        if pl in ("lake", "sea"):
            far = Mask(W, H, self.m)
            if pl == "lake":
                self._band(far, self._ridge(hz - 70, 60, [1.2, 3.1, 7.3]), hz + 2)
                self._add(far, 0.35, 0.5)
                tl = Mask(W, H, self.m)
                self._treeline(tl, hz + 2, 85, conifer=r.random() < 0.6)
                self._add(tl, 0.45, 0.28, rim_k=0.35, grad=False)
            else:
                self._band(far, self._ridge(hz - 18, 22, [0.6, 2.2]), hz + 2)
                far.poly([(0.55 * W, hz + 2), (W + self.m, hz + 2), (W + self.m, hz - 30)], 0)
                self._add(far, 0.35, 0.5)
            self._water(hz, self.near - 50)
            shore = Mask(W, H, self.m)
            self._band(shore, self._ridge(self.near - 30, 25, [0.7, 2.5]))
            for _ in range(90):  # grass tufts along the shore
                gx = r.uniform(-self.m, W + self.m)
                gy = self.near - 30 + r.uniform(-8, 40)
                for _ in range(r.randint(2, 5)):
                    M_h = r.uniform(18, 60)
                    shore.limb((gx, gy), (gx + r.uniform(-14, 14), gy - M_h), 3.5, 1.0)
            self.near_mask = shore
        elif pl in ("field", "hills", "mountains", "forest", "road"):
            if pl == "mountains":
                for k, (base, amp) in enumerate([(hz - 250, 230), (hz - 120, 170), (hz - 10, 110)]):
                    M = Mask(W, H, self.m)
                    self._band(M, self._ridge(base, amp, [0.9, 2.3, 5.1, 11.0], jag=1.0))
                    self._add(M, 0.25 + 0.12 * k, 0.62 - 0.17 * k, rim_k=0.25 * (k + 1))
            elif pl == "hills":
                for k in range(4):
                    M = Mask(W, H, self.m)
                    self._band(M, self._ridge(hz + k * 110, 70 - k * 8, [0.8, 1.9]))
                    self._add(M, 0.25 + 0.12 * k, 0.6 - 0.15 * k, rim_k=0.3)
            elif pl == "forest":
                for k in range(3):
                    M = Mask(W, H, self.m)
                    self._treeline(M, hz + k * 60, 260 + 140 * k, conifer=True)
                    self._band(M, lambda x, b=hz + k * 60: b + 10)
                    self._add(M, 0.3 + 0.15 * k, 0.55 - 0.18 * k, rim_k=0.2, grad=False)
            else:
                M = Mask(W, H, self.m)
                self._band(M, self._ridge(hz - 30, 45, [1.1, 2.7]))
                self._add(M, 0.35, 0.5)
                M = Mask(W, H, self.m)
                self._treeline(M, hz + 6, 60, conifer=r.random() < 0.5)
                self._band(M, lambda x: hz + 8)
                self._add(M, 0.45, 0.35, rim_k=0.25, grad=False)
            near = Mask(W, H, self.m)
            if pl == "hills":
                crest = self._ridge(self.near - 20, 55, [0.5, 1.1])
                self._band(near, crest)
                self.crest = crest
            else:
                self._band(near, self._ridge(self.near - 40, 18, [0.8, 2.1]))
            if pl in ("field", "hills"):
                for _ in range(220):
                    gx = r.uniform(-self.m, W + self.m)
                    gy = r.uniform(self.near - 20, H + 20)
                    near.limb((gx, gy), (gx + r.uniform(-25, 25), gy - r.uniform(30, 110)), 4, 1.2)
            if pl == "road":
                self._road(near)
            self.near_mask = near
        elif pl == "city":
            for k in range(2):
                M = Mask(W, H, self.m)
                x = -self.m
                while x < W + self.m:
                    bw = r.uniform(50, 130)
                    bh = r.uniform(120, 420) * (0.7 + 0.5 * k)
                    M.poly([(x, hz - bh), (x + bw, hz - bh), (x + bw, hz + 40), (x, hz + 40)])
                    if r.random() < 0.25:
                        M.line([(x + bw / 2, hz - bh), (x + bw / 2, hz - bh - r.uniform(20, 70))], 3)
                    x += bw + r.uniform(0, 14)
                self._band(M, lambda x: hz + 30)
                a = self._add(M, 0.3 + 0.15 * k, 0.45 - 0.25 * k, grad=False)
                if k == 1:
                    self._windows(a)
            ledge = Mask(W, H, self.m)
            self._band(ledge, lambda x: self.near - 5)
            for x in np.arange(-self.m, W + self.m, 160):
                ledge.poly([(x, self.near - 5), (x + 6, self.near - 5), (x + 6, H + self.m), (x, H + self.m)], 200)
            self.near_mask = ledge
        elif pl == "window":
            self._window_room()

    def _road(self, M):
        """Lighter road surface converging to the horizon (drawn as a lit overlay)."""
        W, hz, near = self.W, self.hz, self.H + self.m
        vx = W * self.rnd.uniform(0.42, 0.58)
        road = Mask(W, self.H, self.m)
        road.poly([(vx - 6, hz + 8), (vx + 6, hz + 8), (W * 0.95, near), (W * 0.05, near)])
        self.road_alpha = road.alpha()

    def _windows(self, a):
        r, W, H, m = self.rnd, self.W, self.H, self.m
        win = np.zeros_like(a)
        for _ in range(420):
            x, y = int(r.uniform(0, W + 2 * m)), int(r.uniform(self.hz - 520 + m, self.hz + m))
            if a[y, x] > 0.9 and a[max(0, y - 8), x] > 0.9:
                win[y:y + 7, x:x + 5] = r.uniform(0.35, 1.0)
        warm = rgb("#ffcf86")
        lay = to_layer(win * a, warm)
        self.layers.append((lay, 0.45))

    def _water(self, y0, y1):
        """Water: the sky reflected, rippled and darkened, with a glitter path under the light."""
        W, H, m, P, r = self.W, self.H, self.m, self.P, self.rnd
        sky = self.sky.astype(np.float32)
        h, w = sky.shape[:2]
        top, bot = int(y0 + m), int(min(h, y1 + m + 120))
        rows = np.arange(top, bot)
        src = np.clip(2 * top - rows, 0, h - 1)
        refl = sky[src]
        for i in range(len(rows)):
            sh = int(5 * math.sin(i * 0.35 + r.uniform(0, 0.3)) * (1 + i / 120))
            refl[i] = np.roll(refl[i], sh, axis=0)
        depth = np.linspace(0, 1, len(rows), dtype=np.float32)[:, None, None]
        refl = mix(refl * 0.62, P["ground"] + 8, np.clip(depth * 0.9, 0, 0.85))
        streak = np.random.default_rng(3).normal(0, 1, (len(rows), 1, 1)).astype(np.float32)
        refl = refl * (1 + 0.06 * streak)
        a = np.zeros((h, w), np.float32)
        a[top:bot] = 1
        img = np.zeros((h, w, 3), np.float32)
        img[top:bot] = refl
        out = np.dstack([np.clip(img, 0, 255), a * 255]).astype(np.uint8)
        self.layers.append((Image.fromarray(out, "RGBA"), 0.5))
        # shoreline highlight on the horizon
        self.water = (y0, y1)

    def _window_room(self):
        W, H, m, P, r = self.W, self.H, self.m, self.P, self.rnd
        # distant view through the window: soft hills / city
        M = Mask(W, H, m)
        self._band(M, self._ridge(self.hz - 40, 40, [1.0, 2.6]))
        self._add(M, 0.3, 0.45)
        wall = Mask(W, H, m)
        wall.poly([(-m, -m), (W + m, -m), (W + m, H + m), (-m, H + m)])
        x0, x1, y0, y1 = 110, W - 110, 200, 1420
        wall.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0)
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        for pts in ([(cx - 7, y0), (cx + 7, y0), (cx + 7, y1), (cx - 7, y1)],
                    [(x0, cy - 7), (x1, cy - 7), (x1, cy + 7), (x0, cy + 7)]):
            wall.poly(pts)
        wall.poly([(x0 - 40, y1), (x1 + 40, y1), (x1 + 40, y1 + 46), (x0 - 40, y1 + 46)])
        # a plant and a cup on the sill
        px = x1 - 150
        wall.poly([(px - 34, y1), (px + 34, y1), (px + 26, y1 - 60), (px - 26, y1 - 60)])
        for k in range(7):
            ang = -math.pi / 2 + r.uniform(-1.0, 1.0)
            L = r.uniform(70, 130)
            wall.limb((px, y1 - 60), (px + L * math.cos(ang), y1 - 60 + L * math.sin(ang)), 14, 4)
        wall.poly([(x0 + 120, y1), (x0 + 168, y1), (x0 + 172, y1 - 52), (x0 + 116, y1 - 52)])
        a = wall.alpha()
        rim = rim_light(a, (0, -1), 4)
        dark = P["ground"] * 0.8 + 4
        lay = to_layer(a, None, rim, mix(P["rim"], P["hor"], 0.3), 0.6, top=dark + 6, bottom=dark)
        self.layers.append((lay, 1.0))
        self.window_rect = (x0, x1, y0, y1)
        self.near_mask = None
        self.near_alpha_extra = None

    # ---- figures and objects on the near layer ----
    def _ground_y(self, x):
        if hasattr(self, "crest"):
            return self.crest(x) + 6
        return self.near

    def _figures_and_objects(self):
        W, H, m, P, r = self.W, self.H, self.m, self.P, self.rnd
        M = self.near_mask if self.near_mask is not None else Mask(W, H, m)
        figs = self.spec.get("figures", [])[:3]
        objs = self.objs
        bench = next((o for o in objs if o.get("kind") == "bench"), None)
        # objects behind the figures
        for o in objs:
            k = o.get("kind")
            x = o.get("x", r.uniform(0.15, 0.85)) * W
            sz = o.get("size", 1.0)
            if k == "tree":
                self._tree(M, x, self._ground_y(x), 520 * sz, o)
            elif k == "lamp":
                self._lamp(M, x, self._ground_y(x), 560 * sz)
            elif k == "bench":
                gy = self._ground_y(x)
                bw = 230 * sz
                M.poly([(x - bw / 2, gy - 120 * sz), (x + bw / 2, gy - 120 * sz),
                        (x + bw / 2, gy - 108 * sz), (x - bw / 2, gy - 108 * sz)])
                M.poly([(x - bw / 2, gy - 200 * sz), (x + bw / 2, gy - 200 * sz),
                        (x + bw / 2, gy - 186 * sz), (x - bw / 2, gy - 186 * sz)])
                for lx in (x - bw / 2 + 14, x + bw / 2 - 14):
                    M.limb((lx, gy - 205 * sz), (lx, gy), 9 * sz, 9 * sz)
            elif k == "boat" and hasattr(self, "water"):
                by = self.water[0] + 70 * sz
                bw = 120 * sz
                M.poly([(x - bw, by - 16 * sz), (x + bw, by - 16 * sz), (x + bw * 0.7, by + 8 * sz),
                        (x - bw * 0.75, by + 8 * sz)])
                M.limb((x - 10 * sz, by - 16 * sz), (x - 14 * sz, by - 60 * sz), 12 * sz, 11 * sz)
                M.ellipse(x - 14 * sz, by - 68 * sz, 9 * sz, 9 * sz)
            elif k == "sprout":
                gy = self._ground_y(x)
                M.limb((x, gy), (x + 3, gy - 70 * sz), 6 * sz, 4 * sz)
                for s in (-1, 1):
                    M.poly([(x + 2, gy - 60 * sz), (x + s * 42 * sz, gy - 92 * sz), (x + s * 50 * sz, gy - 76 * sz),
                            (x + s * 10 * sz, gy - 52 * sz)])
            elif k == "path" and self.place in ("field", "hills", "forest", "mountains"):
                self._path(x)
        # near ground + objects behind the figures
        na = M.alpha()
        rim = rim_light(na, self.light_dir(W / 2, self.near - 200), 3.5)
        rim2 = rim_light(na, (0, -1), 2.0) * 0.4
        self.layers.append((to_layer(na, None, np.maximum(rim, rim2), P["rim"], 0.9,
                                     top=P["ground"] * 1.15 + 6, bottom=P["ground"] * 0.75), 1.0))
        if hasattr(self, "road_alpha"):
            ra = self.road_alpha * (na > 0.5)
            self.layers.append((to_layer(ra * 0.5, mix(P["ground"], P["hor"], 0.5)), 1.0))
        # figures on their own smoothed mask
        FM, T = Mask(W, H, m), Mask(W, H, m)   # T: thin lines that must not be smoothed away
        self.fig_info = []
        for i, f in enumerate(figs):
            sz = float(f.get("size", 1.0))
            x = float(f.get("x", (i + 1) / (len(figs) + 1))) * W
            h = 470 * sz
            if self.place == "window":
                gy, h = 1830, 640 * sz
            elif sz < 0.8 and self.place != "city":
                gy = self.hz + (self._ground_y(x) - self.hz) * max(0.15, (sz - 0.3) / 0.5)
            else:
                gy = self._ground_y(x)
            ff = dict(f)
            if ff.get("pose") == "sit":
                if bench and abs(x - bench.get("x", 0.5) * W) < 160:
                    ff["seat"] = "bench"
                elif self.place == "city":
                    ff.setdefault("seat", "ledge")
                elif self.place == "window":
                    ff.setdefault("seat", "bench")
            info = person(FM, x, gy, h, ff)
            info.update(f=ff, x=x, gy=gy, h=h)
            self.fig_info.append(info)
            if ff.get("umbrella"):
                hx, hy = info["head"]
                fs = {"right": 1, "left": -1}.get(ff.get("facing"), 0)
                cx, cy, rw = hx + fs * 0.05 * h, info["top"] - 0.1 * h, 0.34 * h
                pts = [(cx + rw * t, cy - 0.16 * h * math.sqrt(max(0, 1 - t * t))) for t in np.linspace(-1, 1, 40)]
                for j in range(6, -1, -1):
                    pts.append((cx + rw * (-1 + 2 * j / 6), cy + (0.014 * h if j % 2 else -0.004 * h)))
                FM.poly(pts)
                hand = info["hands"]["right"]
                T.line([(cx, cy), (cx, hand[1] - 0.05 * h), hand], 0.012 * h)
            if ff.get("kite"):
                hand = info["hands"]["right"]
                kx, ky = min(W - 120, hand[0] + 0.9 * h), info["top"] - 1.2 * h
                FM.poly([(kx, ky - 46), (kx + 32, ky), (kx, ky + 56), (kx - 32, ky)])
                T.line([hand, ((hand[0] + kx) / 2 + 40, (hand[1] + ky) / 2 + 60), (kx, ky + 56)], 2)
                for j in range(5):
                    T.ellipse(kx - 10 - j * 16, ky + 80 + j * 22 + (j % 2) * 6, 7, 5)
            if info.get("glow"):
                gx, gy2 = info["glow"]
                T.poly([(gx - 0.012 * h, gy2 - 0.02 * h), (gx + 0.012 * h, gy2 - 0.02 * h),
                        (gx + 0.012 * h, gy2 + 0.02 * h), (gx - 0.012 * h, gy2 + 0.02 * h)])
                yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
                d = np.hypot(xx - gx, yy - gy2)
                self.glow += (0.75 * np.exp(-(d / (0.05 * h)) ** 2) + 0.3 * np.exp(-(d / (0.2 * h)) ** 2))[..., None] \
                    * rgb("#bfe0ff")
        for i, info in enumerate(self.fig_info[:-1]):
            if info["f"].get("hold"):
                other = self.fig_info[i + 1]
                left, right = (info, other) if info["x"] < other["x"] else (other, info)
                pa, pb = left["hands"]["right"], right["hands"]["left"]
                mid = ((pa[0] + pb[0]) / 2, max(pa[1], pb[1]) + 0.025 * info["h"])
                FM.line([pa, mid, pb], 0.034 * info["h"])
        if self.fig_info:
            smooth_mask(FM, 0.009 * max(i["h"] for i in self.fig_info))
            fa = np.maximum(FM.alpha(), T.alpha())
            ldir = self.light_dir(self.fig_info[0]["x"], self.fig_info[0]["gy"] - 250)
            frim = rim_light(fa, ldir, 3.0)
            dark = P["ground"] * 0.55
            self.layers.append((to_layer(fa, dark, frim, P["rim"], 0.9), 1.0))
        # objects in front of everything
        front = Mask(W, H, m)
        has_front = False
        for o in objs:
            if o.get("kind") == "flower":
                x = o.get("x", r.choice([0.15, 0.85])) * W
                self._flower(front, x, H + 20, 760 * o.get("size", 1.0), o)
                has_front = True
        if has_front:
            fa = front.alpha()
            self.layers.append((to_layer(fa, P["ground"] * 0.6, rim_light(fa, ldir if self.fig_info else (0, -1), 3),
                                         P["rim"], 0.8), 1.15))

    def _tree(self, M, x, gy, h, o):
        r = self.rnd
        bare = o.get("bare", False)
        tips = []

        def branch(x0, y0, ang, L, w, depth):
            x1, y1 = x0 + L * math.cos(ang), y0 + L * math.sin(ang)
            M.limb((x0, y0), (x1, y1), w, w * 0.68)
            if depth == 0 or L < 14:
                tips.append((x1, y1))
                return
            for da in (r.uniform(-0.65, -0.25), r.uniform(0.25, 0.65)):
                branch(x1, y1, ang + da, L * r.uniform(0.66, 0.8), w * 0.66, depth - 1)
            if r.random() < 0.4:
                branch(x1, y1, ang + r.uniform(-0.15, 0.15), L * 0.7, w * 0.6, depth - 1)
        branch(x, gy + 4, -math.pi / 2 + r.uniform(-0.08, 0.08), h * 0.36, h * 0.07, 6 if bare else 5)
        if not bare:
            for tx, ty in tips:
                for _ in range(2):
                    M.ellipse(tx + r.uniform(-20, 20), ty + r.uniform(-14, 10), h * r.uniform(0.05, 0.09),
                              h * r.uniform(0.04, 0.07))
        if o.get("blossom"):
            self.blossom = [(tx + r.uniform(-30, 30), ty + r.uniform(-24, 20)) for tx, ty in tips for _ in range(3)]

    def _lamp(self, M, x, gy, h):
        M.limb((x, gy), (x, gy - h), 12, 8)
        M.line([(x, gy - h), (x + 38, gy - h - 16), (x + 66, gy - h + 6)], 6)
        M.poly([(x + 50, gy - h + 6), (x + 82, gy - h + 6), (x + 74, gy - h + 26), (x + 58, gy - h + 26)])
        self.lamp = (x + 66, gy - h + 30, gy)
        W, H = self.W, self.H
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        lx, ly, gy0 = self.lamp
        d = np.hypot(xx - lx, yy - ly)
        g = 0.85 * np.exp(-(d / 70) ** 2) + 0.35 * np.exp(-(d / 260) ** 2)
        pool = 0.35 * np.exp(-(((xx - lx) / 230) ** 2 + ((yy - gy0) / 40) ** 2))
        warm = rgb("#ffd58f")
        self.glow += (g + pool)[..., None] * warm

    def _flower(self, M, x, base, h, o):
        r = self.rnd
        top = (x + r.uniform(-60, 60), base - h)
        mid = ((x + top[0]) / 2 + r.uniform(-50, 50), base - h / 2)
        pts = [(mix(mix(x, mid[0], t), mix(mid[0], top[0], t), t), mix(mix(base, mid[1], t), mix(mid[1], top[1], t), t))
               for t in np.linspace(0, 1, 30)]
        M.line(pts, 8)
        for s in (-1, 1):
            lx, ly = pts[12]
            M.poly([(lx, ly), (lx + s * 70, ly - 50), (lx + s * 90, ly - 20), (lx + s * 20, ly + 8)])
        self.flower_head = top

    def _path(self, x):
        W, hz, near = self.W, self.hz, self.H + self.m
        M = Mask(W, self.H, self.m)
        pts_l, pts_r = [], []
        for t in np.linspace(0, 1, 40):
            y = hz + 15 + (near - hz) * t ** 1.6
            cx = x + 120 * math.sin(t * 5) * t + (W / 2 - x) * (1 - t) * 0.3
            wdt = 6 + 260 * t ** 1.8
            pts_l.append((cx - wdt, y))
            pts_r.append((cx + wdt, y))
        M.poly(pts_l + pts_r[::-1])
        self.path_alpha = M.alpha()

    # ---- animated extras ----
    def _animated(self):
        r, W, H, D = self.rnd, self.W, self.H, self.D
        P = self.P
        if hasattr(self, "path_alpha"):
            a = self.path_alpha
            self.layers.append((to_layer(a * 0.4, mix(P["ground"], P["hor"], 0.45)), 1.0))
        self.parts = []

        def cycles():
            return r.choice([1, 1, 2])
        if "fireflies" in self.kinds:
            for _ in range(22):
                c = cycles()
                self.parts.append(dict(kind="dot", x=r.uniform(0, W), y=r.uniform(self.hz - 150, H - 120),
                                       dx=r.uniform(-30, 30), dy=r.uniform(-60, 10), c=c, off=r.random(),
                                       rad=r.uniform(1.8, 3.2), col=rgb("#f6e27a"), a=r.uniform(0.6, 1)))
        if "lanterns" in self.kinds:
            for _ in range(14):
                s = r.uniform(0.4, 1.0)
                self.parts.append(dict(kind="lantern", x=r.uniform(40, W - 40), y=self.hz - r.uniform(-100, 200),
                                       dx=r.uniform(-30, 30), dy=-r.uniform(500, 1100) * s, c=1, off=r.random(),
                                       rad=10 * s, col=rgb("#ffb35c"), a=1.0))
        if "petals" in self.kinds:
            for _ in range(40):
                self.parts.append(dict(kind="petal", x=r.uniform(0, W), y=r.uniform(-100, H), dx=r.uniform(40, 160),
                                       dy=r.uniform(500, 1100), c=1, off=r.random(), rad=r.uniform(5, 9),
                                       col=rgb("#f7b7c5"), a=0.9))
        if "snow" in self.kinds:
            for _ in range(140):
                self.parts.append(dict(kind="dot", x=r.uniform(0, W), y=r.uniform(0, H), dx=r.uniform(-40, 40),
                                       dy=r.uniform(300, 700), c=1, off=r.random(), rad=r.uniform(1.5, 3.5),
                                       col=rgb("#f2f6ff"), a=0.85, fall=True))
        self.rain = "rain" in self.kinds or self.sky_name == "storm"
        if self.rain:
            self.drops = [(r.uniform(-100, W + 100), r.uniform(0, H), r.uniform(1400, 2200), r.uniform(30, 70),
                           r.uniform(0.15, 0.4)) for _ in range(260)]
        if "birds" in self.kinds:
            o = next(o for o in self.objs if o.get("kind") == "birds")
            n = int(o.get("count", 5))
            y0 = o.get("y", 0.12) * H
            d = r.choice([-1, 1])
            self.birds = [(r.uniform(-140, 140), y0 + r.uniform(-60, 60), r.uniform(0.7, 1.2), r.uniform(0, TAU), d)
                          for _ in range(n)]
        if "mist" in self.kinds:
            M = Mask(W, H, self.m)
            for _ in range(10):
                M.ellipse(r.uniform(-100, W + 100), self.hz + r.uniform(-20, 160), r.uniform(200, 420),
                          r.uniform(25, 50), 120)
            a = np.asarray(Image.fromarray((M.alpha() * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(26)),
                           np.float32) / 255
            self.layers.append((to_layer(a * 0.7, mix(P["hor"], P["glow"], 0.3)), 0.7))
        if "paper_boat" in self.kinds and hasattr(self, "water"):
            o = next(o for o in self.objs if o.get("kind") == "paper_boat")
            self.pboat = (o.get("x", 0.6) * W, self.water[0] + (self.water[1] - self.water[0]) * o.get("depth", 0.45),
                          o.get("size", 1.0))
        if hasattr(self, "water"):
            lx = self.lpos[0]
            y0, y1 = self.water
            self.glints = [(lx + r.gauss(0, 18 + (yy - y0) * 0.35), yy, r.uniform(10, 46), r.random(), r.choice([2, 3]))
                           for yy in np.linspace(y0 + 6, y1, 70)] if self.light_kind != "none" else []
        if hasattr(self, "blossom"):
            pass
        # bloom around the light over the silhouettes
        if self.light_kind == "sun":
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
            d = np.hypot(xx - self.lpos[0], yy - self.lpos[1])
            self.glow += (0.22 * np.exp(-(d / 340) ** 2))[..., None] * P["glow"]

    # ---- per-frame ----
    def offsets(self, t):
        th = TAU * t / self.D
        if self.motion == "still":
            return 0.0, 0.0, 1.0
        if self.motion == "drift":
            return 26 * math.sin(th), 6 * math.sin(2 * th), 1.02
        return 12 * math.sin(th), 4 * math.sin(2 * th), 1.0 + 0.045 * (0.5 - 0.5 * math.cos(th))

    def frame(self, t):
        W, H, m, D = self.W, self.H, self.m, self.D
        ox, oy, z = self.offsets(t)
        th = TAU * t / D
        img = Image.fromarray(self.sky[m:m + H, m:m + W].copy()).convert("RGBA")
        def put(sel):
            for lay, depth in self.layers:
                if sel(depth):
                    x = int(round(m + ox * depth))
                    y = int(round(m + oy * depth))
                    img.alpha_composite(lay.crop((x, y, x + W, y + H)))
        put(lambda dp: dp < 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        sx = ox  # foreground shift for animated bits
        P = self.P
        # water glints
        for gx, gy, L, ph, c in getattr(self, "glints", []):
            v = 0.5 + 0.5 * math.sin(TAU * (c * t / D + ph))
            if v > 0.35:
                a = int(170 * (v - 0.35) / 0.65)
                col = tuple(int(q) for q in P["glow"])
                d.line([(gx + sx * 0.5 - L / 2, gy), (gx + sx * 0.5 + L / 2, gy)], fill=(*col, a), width=2)
        if hasattr(self, "pboat"):
            bx, by, s = self.pboat
            bx += sx * 0.6 + 14 * math.sin(th)
            by += 4 * math.sin(2 * th)
            col = tuple(int(q) for q in mix(P["glow"], np.array([240, 236, 225], np.float32), 0.5))
            d.polygon([(bx - 44 * s, by - 10 * s), (bx + 44 * s, by - 10 * s), (bx + 30 * s, by + 8 * s),
                       (bx - 30 * s, by + 8 * s)], fill=(*col, 235))
            d.polygon([(bx - 26 * s, by - 10 * s), (bx + 4 * s, by - 52 * s), (bx + 22 * s, by - 10 * s)],
                      fill=(*tuple(int(q * 0.8) for q in col), 235))
            d.line([(bx - 34 * s, by + 12 * s), (bx + 34 * s, by + 12 * s)], fill=(*col, 70), width=2)
        put(lambda dp: dp >= 1.0)
        d = ImageDraw.Draw(img, "RGBA")
        if hasattr(self, "birds"):
            for bx0, by0, sc, ph, dr in self.birds:
                u = t / D
                bx = (-160 + (W + 320) * u) if dr > 0 else (W + 160 - (W + 320) * u)
                bx += bx0
                by = by0 + 10 * math.sin(TAU * u + ph)
                flap = math.sin(TAU * 6 * u * 3 + ph)
                wy = 10 * sc * flap
                col = tuple(int(q * 0.6) for q in P["ground"] + 10)
                d.line([(bx - 16 * sc, by - wy), (bx, by + 3 * sc), (bx + 16 * sc, by - wy)], fill=(*col, 230),
                       width=max(2, int(3 * sc)))
        if hasattr(self, "flower_head"):
            fx, fy = self.flower_head
            fx += sx
            sway = 6 * math.sin(th)
            pc = tuple(int(q) for q in mix(P["rim"], np.array([250, 230, 215], np.float32), 0.35))
            for k in range(12):
                a = k / 12 * TAU + 0.05 * math.sin(th)
                px, py = fx + sway + 52 * math.cos(a), fy + 52 * math.sin(a) * 0.8
                d.ellipse([px - 26, py - 13, px + 26, py + 13], fill=(*pc, 235))
            d.ellipse([fx + sway - 20, fy - 18, fx + sway + 20, fy + 18],
                      fill=(*tuple(int(q * 0.5) for q in pc), 255))
        if hasattr(self, "blossom"):
            pc = (247, 183, 197)
            for i, (bx, by) in enumerate(self.blossom):
                d.ellipse([bx + sx - 5, by - 5, bx + sx + 5, by + 5], fill=(*pc, 200))
        for p in self.parts:
            ph = (t / D * p["c"] + p["off"]) % 1.0
            if p.get("fall") or p["kind"] == "petal":
                x = (p["x"] + p["dx"] * ph) % W
                y = (p["y"] + p["dy"] * ph) % (H + 40) - 20
                life = 1.0
            else:
                x = p["x"] + p["dx"] * math.sin(TAU * ph)
                y = p["y"] + p["dy"] * ph
                life = math.sin(math.pi * ph)
            col = tuple(int(q) for q in p["col"])
            a = int(255 * p["a"] * life)
            rad = p["rad"]
            if p["kind"] == "lantern":
                d.ellipse([x - rad * 3.5, y - rad * 3.5, x + rad * 3.5, y + rad * 3.5], fill=(*col, int(a * 0.18)))
                d.rounded_rectangle([x - rad, y - rad * 1.3, x + rad, y + rad * 1.3], radius=rad * 0.4,
                                    fill=(*col, a))
            elif p["kind"] == "petal":
                d.ellipse([x - rad, y - rad * 0.55, x + rad, y + rad * 0.55], fill=(*col, a))
            else:
                if p.get("fall"):
                    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(*col, a))
                else:
                    tw = 0.5 + 0.5 * math.sin(TAU * 3 * ph)
                    d.ellipse([x - rad * 3, y - rad * 3, x + rad * 3, y + rad * 3], fill=(*col, int(a * 0.15 * tw)))
                    d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=(*col, int(a * (0.5 + 0.5 * tw))))
        if self.rain:
            for rx, ry, sp, L, al in self.drops:
                y = (ry + sp * t) % (H + 100) - 50
                x = rx - 0.18 * (y - ry)
                d.line([(x, y), (x - 0.18 * L, y + L)], fill=(205, 215, 230, int(255 * al)), width=2)
        arr = np.asarray(img.convert("RGB"), np.float32)
        if self.glow.any():
            flick = 1.0 + 0.04 * math.sin(TAU * 3 * t / D) + 0.02 * math.sin(TAU * 7 * t / D)
            arr = 255 - (255 - arr) * np.clip(1 - self.glow * flick / 255, 0, 1)   # screen blend
        if z != 1.0:
            im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
            cw, ch = W / z, H / z
            x0, y0 = (W - cw) / 2, (H - ch) * 0.45
            im = im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
            arr = np.asarray(im, np.float32)
        return arr

    def describe(self):
        figs = ",".join(f.get("pose", "stand") for f in self.spec.get("figures", []))
        objs = ",".join(o.get("kind") for o in self.objs)
        return f"{self.sky_name}/{self.place}" + (f"/{figs}" if figs else "") + (f"/{objs}" if objs else "")
