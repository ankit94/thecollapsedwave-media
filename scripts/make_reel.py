"""Render a theCollapsedWave Reel (1080x1920, 30fps, 12-16 s) with meditative audio.

usage:
  make_reel.py "quote" "Source A|Source B" out.mp4 --mood MOOD --share "Send this to ..."
      [--style S] [--duration SEC] [--seed N] [--avoid name,name] [--bg NAME] [--music NAME]
      [--frames t1,t2,...]      times in seconds, or the words hook, cover, cta

Prints one JSON line with what was chosen: duration, cover_ms (frame to use as the
thumbnail), background, palette, music, scrim strength and the measured text contrast.

Look: the fonts, gold quote mark and watermark stay the same every day (brand). The
background, colours and music change: the MOOD picks a colour palette and a set of
fitting tracks; the background style and the exact palette/track are picked at random
(seeded by the quote, so the preview and the final render match). A soft dark scrim is
tuned automatically behind the text so it always reaches at least 4.5:1 contrast.

--mood     calm | hopeful | reflective | bold | tender | playful | grounding
--style    how the quote is revealed:
             words    word by word, steady rhythm (default)
             lines    one full line at a time, with longer holds
             phrases  phrase by phrase, pausing at commas and full stops
             glow     whole quote appears faint, then each word brightens in turn
--share    the closing "pass it on" line shown on the final slide
--duration 12-16 s; by default it is set from the quote's length
--avoid    background or music names not to pick (e.g. yesterday's)

Timeline: the first line of the quote (the hook) is on screen from frame 0; the rest is
revealed; the credits fade in (this is the cover frame); then a final slide shows the
share line; in the last second it eases back to the opening frame so replays loop.

Music: six generated meditative tracks, each with a soft binaural beat (a slightly
different tone in each ear; it is heard best on headphones):
  theta_432           warm drone tuned to A=432, 6 Hz beat
  solfeggio_528       airy pad around 528 Hz, 10 Hz beat
  singing_bowls       struck singing bowls over a low drone, 4 Hz beat
  ocean_om            136.1 Hz "om" drone with slow ocean-like breaths, 7.83 Hz beat
  crystal_pentatonic  sparse crystal chimes over a soft pad, 8 Hz beat
  deep_delta          deep 111 Hz drone with a faint shimmer, 3 Hz beat
"""
import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
LW, LH = 270, 480  # backgrounds are computed at this size, then upscaled x4
ASPECT = LH / LW
FONT_DIR = "/home/claude/fonts"
SERIF = f"{FONT_DIR}/CormorantGaramond.ttf"
SERIF_IT = f"{FONT_DIR}/CormorantGaramond-Italic.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Light.otf"

INK = (244, 238, 226)
MUTED = (200, 190, 172)
GOLD = (222, 188, 124)
TAU = 2 * math.pi
WORD_FADE = 0.7
SLIDE = 3.2  # length of the closing share slide (s)

MOODS = {
    "calm": dict(
        palettes=[["#06121f", "#0f3d5c", "#1f7a8c", "#7fb7be", "#d9f0ee"],
                  ["#0b0f2a", "#23306b", "#4a6fa5", "#9ab8e0", "#e6ecff"],
                  ["#0a1a17", "#144d40", "#2f8f75", "#a3d9b1", "#effae6"]],
        music=["theta_432", "ocean_om", "solfeggio_528"]),
    "hopeful": dict(
        palettes=[["#1a0f2e", "#5b2a6e", "#d0605e", "#f4a259", "#fde8c8"],
                  ["#0d1b3a", "#2e4f9e", "#f08a5d", "#f9c74f", "#fff3d6"],
                  ["#0f2027", "#2c5364", "#66b2a0", "#f6d186", "#fff6e0"]],
        music=["solfeggio_528", "crystal_pentatonic", "theta_432"]),
    "reflective": dict(
        palettes=[["#0c0a1f", "#2b2462", "#5c4d9e", "#b39ddb", "#ede7f6"],
                  ["#0b1320", "#1c2541", "#3a506b", "#8fa6c1", "#e0e6ef"],
                  ["#140f1f", "#3d2c4e", "#7a5c8c", "#c9a7c7", "#f5e9f2"]],
        music=["singing_bowls", "deep_delta", "theta_432"]),
    "bold": dict(
        palettes=[["#1a0505", "#7a1020", "#e23e28", "#ff9f1c", "#ffe8a3"],
                  ["#12002b", "#5a00a8", "#e4007c", "#ff6b35", "#ffd23f"],
                  ["#0a0a0a", "#3a0ca3", "#f72585", "#4cc9f0", "#e9f7ff"]],
        music=["deep_delta", "singing_bowls", "solfeggio_528"]),
    "tender": dict(
        palettes=[["#1f0d16", "#6d2e46", "#c97b84", "#f2b5a0", "#fdeee6"],
                  ["#160f24", "#4b3869", "#a66fb5", "#f5b0cb", "#fff0f5"]],
        music=["crystal_pentatonic", "ocean_om", "solfeggio_528"]),
    "playful": dict(
        palettes=[["#14002e", "#ff2e88", "#2ee6d6", "#ffd60a", "#fff4d6"],
                  ["#001233", "#ff6b6b", "#4ecdc4", "#ffe66d", "#f7fff7"],
                  ["#1b0a3c", "#7b2ff7", "#f15bb5", "#00f5d4", "#fee440"]],
        music=["crystal_pentatonic", "solfeggio_528"]),
    "grounding": dict(
        palettes=[["#14110a", "#4a3f24", "#8a7442", "#b5a46b", "#ece4c8"],
                  ["#0e1512", "#2d4a3a", "#5e7f5a", "#b0a072", "#efe6cf"]],
        music=["ocean_om", "singing_bowls", "deep_delta"]),
}
BACKGROUNDS = ("plasma", "aurora", "ripples", "orbs", "nebula", "sunburst", "hills", "mesh")
STYLES = ("words", "lines", "phrases", "glow")

# low-res sampling grid: U across (0..1), V down (0..ASPECT), both in widths
_U, _V = np.meshgrid((np.arange(LW) + 0.5) / LW, (np.arange(LH) + 0.5) / LW)
_U = _U.astype(np.float32)
_V = _V.astype(np.float32)


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        try:
            f.set_variation_by_axes([weight])
        except Exception:
            pass
    return f


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def hex2rgb(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def cmap(x, pal):
    """Map values 0..1 through the palette (dark -> light)."""
    pos = np.linspace(0, 1, len(pal))
    x = np.clip(x, 0, 1)
    return np.stack([np.interp(x, pos, pal[:, c]) for c in range(3)], axis=-1).astype(np.float32)


def luminance(rgb):
    c = np.asarray(rgb, np.float32) / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return lin[..., 0] * 0.2126 + lin[..., 1] * 0.7152 + lin[..., 2] * 0.0722


# ---------- backgrounds (all repeat exactly every D seconds, so the video loops) ----------
def bg_plasma(pal, r, D):
    k = [r.uniform(4, 8), r.uniform(3, 7), r.uniform(3, 6), r.uniform(7, 13)]
    ph = [r.uniform(0, TAU) for _ in range(5)]
    m = [r.choice([1, 2]) for _ in range(4)]

    def f(t):
        th = TAU * t / D
        cx, cy = 0.5 + 0.25 * math.cos(th + ph[4]), 0.9 + 0.35 * math.sin(th + ph[4])
        s = (np.sin(k[0] * _U + m[0] * th + ph[0]) + np.sin(k[1] * _V - m[1] * th + ph[1])
             + np.sin(k[2] * (_U + _V) + m[2] * th + ph[2])
             + np.sin(k[3] * np.hypot(_U - cx, _V - cy) - m[3] * th + ph[3]))
        return cmap(0.5 + 0.3 * s / 2, pal)
    return f


def bg_aurora(pal, r, D):
    base = cmap(0.05 + 0.25 * (_V / ASPECT), pal[:3])
    bands = [dict(y=r.uniform(0.2, 1.6), w=r.uniform(0.07, 0.16), fq=r.choice([1, 2, 3]),
                  amp=r.uniform(0.05, 0.15), col=pal[r.choice([2, 3, 4])], m=r.choice([1, 2]),
                  ph=r.uniform(0, TAU), ph2=r.uniform(0, TAU)) for _ in range(r.choice([3, 4]))]

    def f(t):
        th = TAU * t / D
        img = base.copy()
        for b in bands:
            y = (b["y"] + b["amp"] * np.sin(TAU * b["fq"] * _U + b["m"] * th + b["ph"])
                 + 0.03 * np.sin(TAU * 3 * _U - th))
            g = np.exp(-((_V - y) / b["w"]) ** 2)
            curtain = 0.75 + 0.25 * np.sin(TAU * 5 * _U + 2 * th + b["ph2"])
            img += b["col"] * (g * curtain * 0.8)[..., None]
        return img
    return f


def bg_ripples(pal, r, D):
    k = r.uniform(25, 45)
    m = r.choice([2, 3])
    c = [(r.uniform(0.25, 0.75), r.uniform(0.4, 1.4), r.uniform(0.1, 0.25), r.uniform(0, TAU))
         for _ in range(2)]

    def f(t):
        th = TAU * t / D
        val = 0
        for i, (cx, cy, rad, ph) in enumerate(c):
            x, y = cx + rad * math.cos(th + ph), cy + rad * math.sin(th + ph)
            d = np.hypot(_U - x, _V - y)
            val = val + np.sin(k * d - m * th) * np.exp(-d * 1.2)
        return cmap(0.35 + 0.3 * val, pal)
    return f


def _blobs(pal, r, D, n, rad, amp, strength, dark):
    base = cmap(dark[0] + dark[1] * (_V / ASPECT), pal[:3])
    blobs = [dict(x=r.uniform(0, 1), y=r.uniform(0.1, ASPECT - 0.1), ax=r.uniform(*amp),
                  ay=r.uniform(*amp), fx=r.choice([1, 2]), fy=r.choice([1, 2]),
                  rad=r.uniform(*rad), col=pal[r.choice([1, 2, 3, 4])],
                  s=r.uniform(*strength), ph=r.uniform(0, TAU)) for _ in range(n)]

    def f(t):
        th = TAU * t / D
        img = base.copy()
        for b in blobs:
            x = b["x"] + b["ax"] * math.sin(b["fx"] * th + b["ph"])
            y = b["y"] + b["ay"] * math.cos(b["fy"] * th + b["ph"])
            g = np.exp(-((_U - x) ** 2 + (_V - y) ** 2) / (2 * b["rad"] ** 2))
            img += b["col"] * (g * b["s"])[..., None]
        return img
    return f


def bg_orbs(pal, r, D):
    return _blobs(pal, r, D, r.randint(6, 9), (0.08, 0.22), (0.1, 0.3), (0.5, 0.9), (0.02, 0.1))


def bg_nebula(pal, r, D):
    return _blobs(pal, r, D, 4, (0.3, 0.55), (0.03, 0.07), (0.3, 0.55), (0.05, 0.12))


def bg_sunburst(pal, r, D):
    cx, cy = r.uniform(0.3, 0.7), r.uniform(0.3, 0.9)
    n, sgn = r.choice([8, 10, 12, 16]), r.choice([-1, 1])
    ang = np.arctan2(_V - cy, _U - cx)
    rad = np.hypot(_U - cx, _V - cy)
    glow = np.exp(-rad * 1.6)

    def f(t):
        th = TAU * t / D
        rays = 0.5 + 0.5 * np.cos(n * ang - sgn * th)
        pulse = 0.08 * math.sin(2 * th)
        return cmap(0.12 + (0.5 + pulse) * glow + 0.25 * rays * (0.25 + 0.75 * glow), pal)
    return f


def bg_hills(pal, r, D):
    sky = cmap(0.05 + 0.45 * np.clip(_V / 1.2, 0, 1), pal[:4])
    sx, sy = r.uniform(0.25, 0.75), r.uniform(0.35, 0.75)
    sun = np.exp(-((_U - sx) ** 2 + (_V - sy) ** 2) / (2 * 0.12 ** 2))
    sky = sky + pal[4] * (0.6 * sun)[..., None]
    layers = []
    for k in range(5):
        layers.append(dict(y=1.05 + 0.15 * k + r.uniform(-0.03, 0.03), a=r.uniform(0.03, 0.08),
                           f=r.choice([1, 2, 3]), m=r.choice([1, -1]), ph=r.uniform(0, TAU),
                           col=pal[2] * (1 - k / 4.5) + pal[0] * (k / 4.5)))

    def f(t):
        th = TAU * t / D
        img = sky.copy()
        for L in layers:
            y = L["y"] + L["a"] * np.sin(TAU * L["f"] * _U + L["m"] * th + L["ph"])
            mask = np.clip((_V - y) * 150, 0, 1)[..., None]
            img = img * (1 - mask) + L["col"] * mask
        return img
    return f


def bg_mesh(pal, r, D):
    pts = [dict(x=r.uniform(0, 1), y=r.uniform(0, ASPECT), ax=r.uniform(0.15, 0.35),
                ay=r.uniform(0.2, 0.5), fx=r.choice([1, 2]), fy=r.choice([1, 2]),
                ph=r.uniform(0, TAU), col=pal[i]) for i in range(len(pal))]

    def f(t):
        th = TAU * t / D
        acc, ws = 0, 0
        for p in pts:
            x = p["x"] + p["ax"] * math.sin(p["fx"] * th + p["ph"])
            y = p["y"] + p["ay"] * math.cos(p["fy"] * th + p["ph"])
            w = 1.0 / ((_U - x) ** 2 + (_V - y) ** 2 + 0.03) ** 1.5
            acc = acc + w[..., None] * p["col"]
            ws = ws + w
        return acc / ws[..., None] * 0.92
    return f


BG_FUNCS = dict(plasma=bg_plasma, aurora=bg_aurora, ripples=bg_ripples, orbs=bg_orbs,
                nebula=bg_nebula, sunburst=bg_sunburst, hills=bg_hills, mesh=bg_mesh)


# ---------- text layers ----------
def glow_sprite(r, color):
    s = r * 6
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([s / 2 - r * 2, s / 2 - r * 2, s / 2 + r * 2, s / 2 + r * 2], fill=(*color, 60))
    im = im.filter(ImageFilter.GaussianBlur(r * 1.2))
    d = ImageDraw.Draw(im)
    d.ellipse([s / 2 - r / 2, s / 2 - r / 2, s / 2 + r / 2, s / 2 + r / 2], fill=(*color, 255))
    return im


def make_particles(pal, D, n=55):
    """Sparkles rise and fade in cycles that repeat exactly every D seconds."""
    rnd = random.Random(11)
    cols = [tuple(int(c) for c in pal[3]), tuple(int(c) for c in pal[4]), (255, 250, 240)]
    parts = []
    for _ in range(n):
        cycles = rnd.choice([1, 2, 2, 3])
        life = D / cycles
        parts.append(dict(
            x=rnd.uniform(0, W), y=rnd.uniform(0, H), cycles=cycles,
            dy=-rnd.uniform(8, 30) * life, dx=rnd.uniform(-6, 6) * life,
            off=rnd.uniform(0, 1), ph=rnd.uniform(0, TAU), tw=rnd.choice([2, 3, 4]),
            spr=glow_sprite(rnd.choice([3, 3, 4, 5, 6]), rnd.choice(cols))))
    return parts


def shadowed(layer, blur=9, alpha=0.7, dy=3):
    """Put a soft dark shadow under a layer so it stays readable on bright colours."""
    a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a)
    out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, dy))
    out.alpha_composite(layer)
    return out


def wrap(text, f, max_w, d):
    lines, cur = [], []
    for w in text.split():
        trial = " ".join(cur + [w])
        if cur and d.textlength(trial, font=f) > max_w:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    return lines


def wrap_balanced(text, f, max_w, d):
    """Wrap, then narrow the width (same number of lines) so the last line isn't one word."""
    lines = wrap(text, f, max_w, d)
    if len(lines) < 2 or len(lines[-1]) >= 2:
        return lines
    for mw in range(int(max_w) - 15, int(max_w * 0.65), -15):
        trial = wrap(text, f, mw, d)
        if len(trial) != len(lines):
            break
        if len(trial[-1]) >= 2:
            return trial
    return lines


def spaced(d, cx, y, text, f, fill, tr=5):
    ws = [d.textlength(c, font=f) for c in text]
    x = cx - (sum(ws) + tr * (len(text) - 1)) / 2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=f, fill=fill)
        x += w + tr


def layout_text(quote, sources, share):
    """Word tiles for the quote, plus credits, quote mark, watermark and share-slide layers."""
    quote = quote.replace("'", "’")
    share = share.replace("'", "’")
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    max_w = W - 2 * 130
    for size in range(76, 44, -2):
        qf = font(SERIF_IT, size, 500)
        lines = wrap_balanced(quote, qf, max_w, tmp)
        lh = int(size * 1.42)
        if lh * len(lines) <= 760:
            break
    block_h = lh * len(lines)
    top = (H - block_h) / 2 - 80
    space = tmp.textlength(" ", font=qf)
    words = []
    for i, line in enumerate(lines):
        widths = [tmp.textlength(w, font=qf) for w in line]
        x = (W - (sum(widths) + space * (len(line) - 1))) / 2
        y = top + i * lh
        for w, wd in zip(line, widths):
            pad = 40
            tile = Image.new("RGBA", (int(wd) + 2 * pad, lh + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(tile).text((pad, pad), w, font=qf, fill=(*INK, 255))
            glow = tile.filter(ImageFilter.GaussianBlur(14))
            glow.putalpha(glow.getchannel("A").point(lambda a: a * 0.25))
            tile = shadowed(Image.alpha_composite(glow, tile), blur=8, alpha=0.75)
            words.append(dict(tile=tile, x=int(x - pad), y=int(y - pad), line=i, text=w))
            x += wd + space

    # credits
    cred = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cred)
    y = top + block_h + 70
    cd.line([(W / 2 - 50, y), (W / 2 + 50, y)], fill=(*GOLD, 255), width=2)
    cd.ellipse([W / 2 - 4, y - 4, W / 2 + 4, y + 4], fill=(*GOLD, 255))
    spaced(cd, W / 2, y + 46, "INSPIRED BY THE TEACHINGS OF", font(SANS, 24), (*MUTED, 255))
    cd.text((W / 2, y + 96), " · ".join(sources), font=font(SERIF, 44, 500),
            fill=(*INK, 255), anchor="ma")
    cred_bottom = y + 160

    # opening quote mark
    mark = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(mark).text((W / 2, top + 10), "“", font=font(SERIF, 190, 400),
                              fill=(*GOLD, 255), anchor="ms")

    # watermark
    wm = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(wm).text((W / 2, H - 170), "theCollapsedWave", font=font(SERIF_IT, 40, 500),
                            fill=(*MUTED, 200), anchor="ms")

    # closing share slide: paper-plane icon, small label, the share line
    cta = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(cta)
    for size in range(66, 42, -2):
        sf = font(SERIF_IT, size, 500)
        slines = wrap_balanced(share, sf, W - 2 * 150, sd)
        if len(slines) <= 4:
            break
    slh = int(size * 1.4)
    center = top + block_h / 2
    stop = center - slh * len(slines) / 2 + 40
    px, py = W / 2, stop - 175
    plane = [(px - 40, py + 6), (px + 40, py - 26), (px + 6, py + 28), (px - 6, py + 10)]
    sd.line(plane + [plane[0]], fill=(*GOLD, 255), width=3, joint="curve")
    sd.line([(px + 40, py - 26), (px - 6, py + 10)], fill=(*GOLD, 255), width=3)
    spaced(sd, W / 2, stop - 95, "PASS IT ON", font(SANS, 26), (*GOLD, 255), tr=7)
    for i, line in enumerate(slines):
        sd.text((W / 2, stop + i * slh), " ".join(line), font=sf, fill=(*INK, 255), anchor="ma")
    cta_box = (stop - 220, stop + slh * len(slines) + 30)

    box = (min(top - 170, cta_box[0]), max(cred_bottom, cta_box[1]))  # area the scrim covers
    return words, shadowed(cred), shadowed(mark), shadowed(wm, alpha=0.6), shadowed(cta), box


def with_alpha(layer, a):
    if a >= 1:
        return layer
    l = layer.copy()
    l.putalpha(l.getchannel("A").point(lambda v: int(v * a)))
    return l


# ---------- timing ----------
def auto_duration(quote):
    n = len(quote.split())
    d = 0.8 + n / 3.8 + 3.3 + SLIDE
    return min(16.0, max(12.0, round(d * 2) / 2))


def timeline(D):
    main_end = D - SLIDE
    credits = main_end - 3.0
    return dict(D=D, rs=0.5, re=credits - 0.3, credits=credits, cover=credits + 1.5,
                quote_out=main_end - 0.3, cta_in=main_end, cta_out=D - 1.0, back_in=D - 0.75)


def build_schedule(all_words, style, T):
    """Start time, fade, resting alpha and rise for each word. Line 1 is the hook."""
    RS, RE = T["rs"], T["re"]
    for w in all_words:
        w["hook"] = w["line"] == 0
        if w["hook"]:
            w.update(start=-1.0, fade=0.5, base=0.0, rise=0)
    words = [w for w in all_words if not w["hook"]]
    n = len(words)
    if not words:
        return
    if style == "lines":
        first = RS + 0.3
        nl = words[-1]["line"] + 1
        step = (RE - 1.1 - first) / max(1, nl - 2)
        for w in words:
            w.update(start=first + (w["line"] - 1) * step, fade=1.1, base=0.0, rise=24)
    elif style == "phrases":
        chunks, cid, pause = [], 0, []
        for w in words:
            chunks.append(cid)
            if w["text"][-1] in ",.;:?!—–":
                pause.append(1.6 if w["text"][-1] in ".?!" else 1.0)
                cid += 1
        if chunks[-1] == cid:
            pause.append(1.0)
            cid += 1
        weights = [0.0] + pause[:-1]
        span, total = (RE - 1.4) - (RS + 0.1), sum(weights) or 1.0
        starts, acc = [], 0.0
        for wt in weights:
            acc += wt
            starts.append(RS + 0.1 + span * acc / total)
        for i, w in enumerate(words):
            first = chunks.index(chunks[i])
            w.update(start=starts[chunks[i]] + (i - first) * 0.07, fade=0.9, base=0.0, rise=14)
    elif style == "glow":
        step = (RE - 0.5 - (RS + 0.5)) / max(1, n - 1)
        for i, w in enumerate(words):
            w.update(start=RS + 0.5 + i * step, fade=0.5, base=0.22, rise=0)
    else:  # words
        step = (RE - RS - WORD_FADE) / max(1, n - 1)
        for i, w in enumerate(words):
            w.update(start=RS + i * step, fade=WORD_FADE, base=0.0, rise=18)


# ---------- frame ----------
def make_scrim(box):
    """Soft band (low-res) behind all text that fades out gently, plus an edge vignette."""
    px, py = _U * LW, _V * LW
    x0, x1 = 120 / 4, (W - 120) / 4
    y0, y1 = box[0] / 4, box[1] / 4
    fe = 55.0  # fade distance (low-res px; x4 on screen)
    dx = np.maximum(np.maximum(x0 - px, px - x1), 0)
    dy = np.maximum(np.maximum(y0 - py, py - y1), 0)
    a = np.clip(1 - np.hypot(dx, dy) / fe, 0, 1)
    # a smaller soft patch behind the watermark at the bottom
    wx = np.maximum(np.maximum(420 / 4 - px, px - (W - 420) / 4), 0)
    wy = np.maximum(np.maximum((H - 200) / 4 - py, py - (H - 165) / 4), 0)
    b = 0.55 * np.clip(1 - np.hypot(wx, wy) / 45.0, 0, 1)
    a = np.maximum(a, b)
    mask = a * a * (3 - 2 * a)
    vig = 1 - 0.35 * np.clip(((_U - 0.5) / 0.6) ** 2 + ((_V - ASPECT / 2) / (ASPECT * 0.62)) ** 2, 0, 1)
    return mask.astype(np.float32), vig.astype(np.float32)


def tune_scrim(bgf, pal, mask, vig, D):
    """Smallest scrim strength that gives the text >= 4.5:1 contrast at every sampled time."""
    l_ink = float(luminance(INK))
    region = mask > 0.5
    raws = [bgf(D * k / 10) * vig[..., None] for k in range(10)]
    for s in np.arange(0.3, 0.951, 0.05):
        lmax = 0.0
        for raw in raws:
            img = raw * (1 - s * mask[..., None]) + pal[0] * (0.5 * s * mask[..., None])
            lmax = max(lmax, float(np.percentile(luminance(np.clip(img, 0, 255))[region], 98)))
        if lmax <= 0.13:
            break
    return float(s), (l_ink + 0.05) / (lmax + 0.05)


def background_frame(t, S):
    raw = S["bgf"](t) * S["vig"][..., None]
    m = S["mask"][..., None] * S["scrim"]
    low = np.clip(raw * (1 - m) + S["pal"][0] * (0.5 * m), 0, 255).astype(np.uint8)
    big = np.asarray(Image.fromarray(low).resize((W, H), Image.BICUBIC), np.int16)
    return Image.fromarray(np.clip(big + S["grain"], 0, 255).astype(np.uint8)).convert("RGBA")


def render_frame(t, S):
    T, D = S["T"], S["T"]["D"]
    frame = background_frame(t, S)

    for p in S["parts"]:
        phase = (t / D * p["cycles"] + p["off"]) % 1.0
        x = (p["x"] + p["dx"] * phase) % W
        y = (p["y"] + p["dy"] * phase) % H
        life = math.sin(math.pi * phase)
        tw = 0.45 + 0.55 * (0.5 + 0.5 * math.sin(p["ph"] + TAU * p["tw"] * t / D))
        spr = p["spr"]
        frame.alpha_composite(with_alpha(spr, tw * life),
                              (int(x - spr.width / 2), int(y - spr.height / 2)))

    out_k = 1 - ease((t - T["quote_out"]) / 0.6)  # quote leaves for the share slide
    ret_k = ease((t - T["back_in"]) / 0.7)  # opening frame comes back for the loop
    frame.alpha_composite(with_alpha(S["mark"], max(out_k, ret_k)))
    for w in S["words"]:
        if w["hook"]:
            a = max(out_k, ret_k)
        else:
            a = max(ease((t - w["start"]) / w["fade"]), w["base"]) * out_k + w["base"] * ret_k
        if a <= 0:
            continue
        rise = int((1 - min(1, a)) * w["rise"])
        frame.alpha_composite(with_alpha(w["tile"], min(1, a)), (w["x"], w["y"] + rise))

    ca = ease((t - T["credits"]) / 1.2) * out_k
    if ca > 0:
        frame.alpha_composite(with_alpha(S["cred"], ca))
    sa = ease((t - T["cta_in"]) / 0.6) * (1 - ease((t - T["cta_out"]) / 0.6))
    if sa > 0:
        frame.alpha_composite(with_alpha(S["cta"], sa), (0, int((1 - sa) * 16)))
    frame.alpha_composite(S["wm"])
    return frame.convert("RGB")


# ---------- audio ----------
def _pad(t, D, freqs, gains, rnd, det=0.4):
    sig = np.zeros_like(t)
    for f, g in zip(freqs, gains):
        for d in (-det, det):
            lfo = 0.65 + 0.35 * np.sin(TAU * rnd.choice([1, 2, 3]) * t / D + rnd.uniform(0, TAU))
            sig += g * lfo * np.sin(TAU * (f + d) * t + rnd.uniform(0, TAU))
    return sig


def _binaural(t, carrier, beat):
    return np.sin(TAU * carrier * t), np.sin(TAU * (carrier + beat) * t)


def _strike(t, t0, partials):
    dt = np.clip(t - t0, 0, None)
    out = np.zeros_like(t)
    for f, g, dec in partials:
        out += g * np.exp(-dt / dec) * 0.5 * (np.sin(TAU * f * dt) + np.sin(TAU * (f + 0.8) * dt))
    return out * np.clip(dt / 0.01, 0, 1) * (t >= t0)


def _bowl(t, t0, f):
    return _strike(t, t0, [(f, 1, 6), (f * 2.76, .45, 3.8), (f * 5.4, .22, 2.4), (f * 8.93, .1, 1.5)])


def _chime(t, t0, f):
    return _strike(t, t0, [(f, 1, 2.2), (f * 2.01, .4, 1.2), (f * 3.0, .15, .8)])


def _wash(t, D, rnd, sr):
    rng = np.random.default_rng(rnd.randint(0, 10 ** 9))
    spec = np.fft.rfft(rng.normal(0, 1, len(t)))
    fr = np.fft.rfftfreq(len(t), 1 / sr)
    noise = np.fft.irfft(spec / (1 + (fr / 500.0) ** 2), len(t))
    noise /= np.max(np.abs(noise)) + 1e-9
    return noise * (0.55 + 0.45 * np.sin(TAU * 2 * t / D - math.pi / 2))


def tr_theta_432(t, D, rnd, sr):
    pad = _pad(t, D, [108, 162, 216, 270, 324], [.5, .35, .4, .18, .15], rnd)
    bl, br = _binaural(t, 216, 6.0)
    w = 0.08 * _wash(t, D, rnd, sr)
    return pad + .35 * bl + w, pad + .35 * br + w, 216.0


def tr_solfeggio_528(t, D, rnd, sr):
    pad = _pad(t, D, [132, 198, 264, 396, 528], [.45, .3, .35, .2, .12], rnd)
    shim = 0.05 * np.sin(TAU * 1056 * t) * (0.5 + 0.5 * np.sin(TAU * 3 * t / D))
    bl, br = _binaural(t, 132, 10.0)
    return pad + shim + .35 * bl, pad + shim + .35 * br, 264.0


def tr_singing_bowls(t, D, rnd, sr):
    f = rnd.choice([196.0, 220.0, 261.63])
    pad = _pad(t, D, [f / 2, f], [.25, .1], rnd)
    bowls = (_bowl(t, 0.1, f) + 0.8 * _bowl(t, D * 0.36, f * 1.5) + 0.9 * _bowl(t, D * 0.68, f)) * 0.5
    bl, br = _binaural(t, f / 2, 4.0)
    return pad + bowls + .3 * bl, pad + bowls + .3 * br, f


def tr_ocean_om(t, D, rnd, sr):
    pad = _pad(t, D, [68.05, 136.1, 204.15, 272.2], [.35, .5, .22, .12], rnd)
    w = 0.35 * _wash(t, D, rnd, sr)
    bl, br = _binaural(t, 136.1, 7.83)
    return pad + w + .35 * bl, pad + w + .35 * br, 272.2


def tr_crystal_pentatonic(t, D, rnd, sr):
    pad = _pad(t, D, [130.81, 196.0, 261.63], [.35, .25, .2], rnd)
    notes = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5]
    chimes, t0 = np.zeros_like(t), 0.4
    while t0 < D - 1.0:
        chimes += 0.18 * _chime(t, t0, rnd.choice(notes))
        t0 += rnd.uniform(1.0, 2.0)
    bl, br = _binaural(t, 200, 8.0)
    return pad + chimes + .3 * bl, pad + chimes + .3 * br, 261.63


def tr_deep_delta(t, D, rnd, sr):
    pad = _pad(t, D, [55.5, 111, 166.5, 222], [.45, .5, .25, .12], rnd)
    shim = 0.04 * np.sin(TAU * 888 * t) * (0.5 + 0.5 * np.sin(TAU * 4 * t / D))
    bl, br = _binaural(t, 111, 3.0)
    return pad + shim + .4 * bl, pad + shim + .4 * br, 222.0


TRACKS = dict(theta_432=tr_theta_432, solfeggio_528=tr_solfeggio_528,
              singing_bowls=tr_singing_bowls, ocean_om=tr_ocean_om,
              crystal_pentatonic=tr_crystal_pentatonic, deep_delta=tr_deep_delta)


def make_audio(path, music, T, rnd, sr=44100):
    D = T["D"]
    t = np.arange(int(sr * D)) / sr
    L, R, key = TRACKS[music](t, D, rnd, sr)
    scale = 0.12 / (np.sqrt(np.mean(((L + R) / 2) ** 2)) + 1e-9)
    L, R = L * scale, R * scale
    for t0 in (T["credits"], T["cta_in"]):  # soft chime when the credits and share slide appear
        c = 0.07 * _chime(t, t0, key * 4)
        L, R = L + c, R + c
    env = np.clip(t / 0.3, 0, 1) * np.clip((D - t) / 0.4, 0, 1)
    L, R = L * env, R * env
    peak = max(np.max(np.abs(L)), np.max(np.abs(R)))
    if peak > 0.7:
        L, R = L * 0.7 / peak, R * 0.7 / peak
    stereo = np.stack([L, R], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quote")
    ap.add_argument("sources")
    ap.add_argument("out")
    ap.add_argument("--mood", required=True, choices=sorted(MOODS))
    ap.add_argument("--share", required=True)
    ap.add_argument("--style", default="words", choices=STYLES)
    ap.add_argument("--duration", type=float)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--avoid", default="")
    ap.add_argument("--bg", choices=BACKGROUNDS)
    ap.add_argument("--music", choices=sorted(TRACKS))
    ap.add_argument("--frames")
    a = ap.parse_args()

    seed = a.seed if a.seed is not None else int(hashlib.sha256(a.quote.encode()).hexdigest()[:8], 16)
    rnd = random.Random(seed)
    avoid = {x.strip() for x in a.avoid.split(",") if x.strip()}
    mood = MOODS[a.mood]
    bg = a.bg or rnd.choice([b for b in BACKGROUNDS if b not in avoid] or list(BACKGROUNDS))
    pal_i = rnd.randrange(len(mood["palettes"]))
    pal = np.array([hex2rgb(h) for h in mood["palettes"][pal_i]], np.float32)
    music = a.music or rnd.choice([m for m in mood["music"] if m not in avoid] or mood["music"])
    D = min(16.0, max(12.0, a.duration)) if a.duration else auto_duration(a.quote)
    T = timeline(D)

    words, cred, mark, wm, cta, box = layout_text(a.quote, a.sources.split("|"), a.share)
    build_schedule(words, a.style, T)
    bgf = BG_FUNCS[bg](pal, random.Random(seed + 1), D)
    mask, vig = make_scrim(box)
    scrim, contrast = tune_scrim(bgf, pal, mask, vig, D)
    grain = np.random.default_rng(seed).normal(0, 2.2, (H, W, 1)).round().astype(np.int16)
    S = dict(T=T, bgf=bgf, pal=pal, mask=mask, vig=vig, scrim=scrim, grain=grain,
             parts=make_particles(pal, D), words=words, cred=cred, mark=mark, wm=wm, cta=cta)
    nframes = int(round(D * FPS))
    info = dict(duration=D, frames=nframes, cover_ms=int(T["cover"] * 1000), mood=a.mood,
                style=a.style, background=bg, palette=mood["palettes"][pal_i], music=music,
                scrim=round(scrim, 2), contrast=round(contrast, 2), seed=seed)

    if a.frames:
        named = dict(hook=0.0, cover=T["cover"], cta=T["cta_in"] + 1.2)
        for tok in a.frames.split(","):
            tok = tok.strip()
            ts = named[tok] if tok in named else float(tok)
            render_frame(ts, S).save(f"{a.out}_{tok}.jpg", quality=92)
        print(json.dumps(info))
        return

    tmp_v, tmp_a, tmp_out = a.out + ".video.tmp.mp4", a.out + ".wav", a.out + ".tmp.mp4"
    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "18", "-pix_fmt", "yuv420p", tmp_v], stdin=subprocess.PIPE)
    for i in range(nframes):
        p.stdin.write(render_frame(i / FPS, S).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("video encode failed")
    make_audio(tmp_a, music, T, random.Random(seed + 2))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", tmp_a,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", tmp_out], check=True)
    os.replace(tmp_out, a.out)
    os.remove(tmp_v)
    os.remove(tmp_a)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
