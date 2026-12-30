"""Render a theCollapsedWave Reel (1080x1920, 30fps, ~9-13 s) with a spoken voiceover.

usage:
  make_reel.py "quote" "Source A|Source B" out.mp4 --mood MOOD --share "Send this to ..."
      [--style S] [--voice V] [--speed X] [--pitch P] [--no-voice] [--seed N] [--avoid a,b]
      [--bg NAME] [--music NAME] [--frames t1,t2,...]   (hook, cover, end, or seconds)

Prints one JSON line with what was chosen: duration, cover_ms (frame to use as the
thumbnail), background, palette, music, voice, voice_sec, scrim strength and contrast.

Voiceover: the quote is read aloud by Kokoro, a natural neural voice that runs locally
(no account, no cost). Model files are looked for in --tts-dir (default /home/claude/tts):
  kokoro-v1.0.onnx and voices-v1.0.bin from
  https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
The whole quote is read in ONE continuous take (no sentence-by-sentence joins, no added
breath sounds), slow and soothing, and the flow follows the MOOD (VOICE_FLOW): calm and
tender reads are slower with longer pauses, bold and playful ones keep moving. Speed comes
from the mood (0.76-0.8); --speed may lower it but never above 0.8. --pitch 0.94 lowers the
voice about one semitone (needs ffmpeg's rubberband filter; skipped if missing). The music
dips gently once under the voice and stays down through its pauses; the mix is normalised
with one fixed gain (two-pass linear loudnorm) to about -14 LUFS.
--voice auto (default) tosses up the voice by mood: female af_heart+af_bella (warm, soft)
or male am_michael+am_onyx (calm, deep); tender/calm/hopeful/playful lean female,
grounding/bold lean male. Or name one: am_michael, am_onyx, bm_george, bm_lewis, af_heart,
af_bella, af_nicole ..., or blend two with a plus sign, e.g. --voice bm_george+bm_lewis.

Look: fonts, gold quote mark and watermark are the brand and stay fixed. The MOOD picks a
palette and fitting tracks; background, palette and track are picked at random (seeded by
the quote, so preview and render match). A dark scrim keeps text at >= 4.5:1 contrast.

--mood   calm | hopeful | reflective | bold | tender | playful | grounding
--style  how the words follow the voice (all are synced to the speech):
           glow     whole quote faint from frame 0, each word brightens as it is spoken
           words    each word appears as it is spoken
           lines    each line appears when the voice reaches it
           phrases  each phrase appears when the voice reaches it
--share  short "pass it on" line shown under the credits at the end (no separate slide)

Timeline: the hook (the first sentence if it is 10 words or less, else the first line)
is bright from frame 0 and the voice starts at
0.3 s; after the last word the credits fade in (cover frame) with the share line under
them; in the last 0.6 s everything eases back to the opening frame so replays loop.
Length = voice + ~2.3 s (clamped 6-15 s), so keep quotes to about 12-20 words.

Music: six generated meditative tracks with a soft binaural beat (best on headphones):
  theta_432, solfeggio_528, singing_bowls, ocean_om, crystal_pentatonic, deep_delta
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scenes  # noqa: E402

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
LEAD = 0.3  # voice starts here (s)
TAIL = 2.3  # after the last word: credits + share line, then loop back (s)
TTS_DIR = "/home/claude/tts"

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
VOICES = ("am_michael", "am_onyx", "bm_george", "bm_lewis", "am_michael+am_onyx", "af_heart")
MALE_VOICE, FEMALE_VOICE = "am_michael+am_onyx", "af_heart+af_bella"
# How the read flows for each mood: chance of the female voice, speaking speed (never above
# 0.8), and the silence wanted after a full stop / after a comma (s). Calm, tender moods
# breathe longer; bold and playful ones keep moving.
VOICE_FLOW = {
    "calm":       dict(female=0.6,  speed=0.76, stop=0.80, comma=0.32),
    "tender":     dict(female=0.7,  speed=0.76, stop=0.75, comma=0.30),
    "reflective": dict(female=0.45, speed=0.78, stop=0.70, comma=0.28),
    "grounding":  dict(female=0.4,  speed=0.78, stop=0.65, comma=0.26),
    "hopeful":    dict(female=0.6,  speed=0.80, stop=0.55, comma=0.22),
    "playful":    dict(female=0.6,  speed=0.80, stop=0.45, comma=0.18),
    "bold":       dict(female=0.3,  speed=0.80, stop=0.45, comma=0.18),
}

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


def layout_text(quote, sources, share, scene=False):
    """Word tiles for the quote, plus credits, quote mark, watermark and share-line layers."""
    quote = quote.replace("'", "’")
    share = share.replace("'", "’")
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    max_w = W - 2 * 130
    sents = [" ".join(x) for x in _sentences(quote)]
    for size in range(86, 44, -2):  # each sentence starts on its own line when it fits
        qf = font(SERIF_IT, size, 500)
        lh = int(size * 1.42)
        lines, sid = [], []
        for k, sent in enumerate(sents):
            for ln in wrap_balanced(sent, qf, max_w, tmp):
                lines.append(ln)
                sid.append(k)
        if lh * len(lines) <= 800 and len(lines) <= 7:
            break
    else:
        lines = wrap_balanced(quote, qf, max_w, tmp)
        sid = [0] * len(lines)
    block_h = lh * len(lines)
    top = (H - block_h) / 2 - 150
    if scene:  # keep the middle/lower frame free for the illustration
        top = max(300, 300 + (700 - block_h) / 2)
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
            words.append(dict(tile=tile, x=int(x - pad), y=int(y - pad), line=i, sent=sid[i],
                              text=w))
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

    # share line under the credits: small gold label + the line (no separate slide)
    cta = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(cta)
    for size in range(46, 32, -2):
        sf = font(SERIF_IT, size, 500)
        slines = wrap_balanced(share, sf, W - 2 * 170, sd)
        if len(slines) <= 2:
            break
    slh = int(size * 1.35)
    stop = cred_bottom + 50
    spaced(sd, W / 2, stop, "PASS IT ON", font(SANS, 22), (*GOLD, 255), tr=7)
    for i, line in enumerate(slines):
        sd.text((W / 2, stop + 44 + i * slh), " ".join(line), font=sf, fill=(*INK, 255), anchor="ma")
    cta_bottom = stop + 44 + slh * len(slines) + 20

    box = (top - 170, cta_bottom)  # area the scrim covers
    qbox = (top - 170, top + block_h + 20)
    return words, shadowed(cred), shadowed(mark), shadowed(wm, alpha=0.6), shadowed(cta), box, qbox


def with_alpha(layer, a):
    if a >= 1:
        return layer
    l = layer.copy()
    l.putalpha(l.getchannel("A").point(lambda v: int(v * a)))
    return l


# ---------- voice ----------
def _sentences(text):
    """Split into sentences, keeping the words of each (so word i maps to its sentence)."""
    out, cur = [], []
    for w in text.split():
        cur.append(w)
        if w.rstrip("’”\"')")[-1:] in ".?!":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _trim(x, sr, thr=0.012):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx):
        return x
    a, b = max(0, idx[0] - int(0.02 * sr)), min(len(x), idx[-1] + int(0.06 * sr))
    return x[a:b]


def _word_weights(words):
    out = []
    for w in words:
        core = sum(c.isalnum() for c in w)
        wt = 1.6 + core * 0.55          # a base cost per word plus its length
        if w[-1:] in ",;:—–":
            wt += 5.0                   # the pause after a comma
        out.append(wt)
    return out


def _deepen(v, sr, pitch):
    """Lower the pitch a little (tempo unchanged) for a deeper, fuller voice. Uses ffmpeg's
    rubberband filter; if it is missing, the voice is returned unchanged."""
    if not pitch or abs(pitch - 1) < 1e-3:
        return v
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        i, o = f"{d}/in.wav", f"{d}/out.raw"
        with wave.open(i, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(v, -1, 1) * 32767).astype(np.int16).tobytes())
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", i, "-af", f"rubberband=pitch={pitch}",
                            "-f", "f32le", "-ac", "1", "-ar", str(sr), o])
        if r.returncode != 0 or not os.path.exists(o):
            return v
        out = np.fromfile(o, np.float32)
    return out if len(out) else v


def _voice_style(k, voice):
    """'am_michael', 'am_michael+am_onyx' (equal blend) or 'am_michael:0.7+am_onyx:0.3'."""
    parts = []
    for p in voice.split("+"):
        name, _, wt = p.strip().partition(":")
        parts.append((name, float(wt) if wt else 1.0))
    if len(parts) == 1:
        return parts[0][0], parts[0][0]
    tot = sum(w for _, w in parts)
    return sum(k.get_voice_style(n) * (w / tot) for n, w in parts), parts[0][0]


def pick_voice(voice, mood, quote):
    """'auto' tosses up a female or male voice, weighted by the mood (seeded by the quote)."""
    if voice != "auto":
        return voice
    r = int(hashlib.sha256(f"voice|{quote}".encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    return FEMALE_VOICE if r < VOICE_FLOW[mood]["female"] else MALE_VOICE


def _quiet_runs(x, sr, frame=0.01, min_len=0.07):
    """(start, end) seconds of the pauses the model left inside one continuous take."""
    n = int(frame * sr)
    m = len(x) // n
    rms = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1))
    q = rms < max(0.004, 0.06 * np.percentile(rms, 90))
    runs, i = [], 0
    while i < m:
        if q[i]:
            j = i
            while j < m and q[j]:
                j += 1
            if (j - i) * frame >= min_len and i > 0 and j < m:
                runs.append((i * frame, j * frame))
            i = j
        else:
            i += 1
    return runs


def _polish(v, sr):
    """Studio-style chain for a warm, close, natural read: rumble cut, a little low warmth,
    softer harsh 3 kHz, gentle compression, a touch of small-room air."""
    from scipy.signal import butter, sosfilt, lfilter
    v = sosfilt(butter(2, 70, btype="high", fs=sr, output="sos"), v)

    def biquad(kind, f0, gain_db, q=0.8):
        A = 10 ** (gain_db / 40)
        w = 2 * np.pi * f0 / sr
        al = np.sin(w) / (2 * q)
        c = np.cos(w)
        if kind == "peak":
            b_ = [1 + al * A, -2 * c, 1 - al * A]
            a_ = [1 + al / A, -2 * c, 1 - al / A]
        else:  # low shelf
            sA = 2 * np.sqrt(A) * al
            b_ = [A * ((A + 1) - (A - 1) * c + sA), 2 * A * ((A - 1) - (A + 1) * c), A * ((A + 1) - (A - 1) * c - sA)]
            a_ = [(A + 1) + (A - 1) * c + sA, -2 * ((A - 1) + (A + 1) * c), (A + 1) + (A - 1) * c - sA]
        return np.array(b_) / a_[0], np.array(a_) / a_[0]
    for kind, f0, g, q in (("shelf", 200, 3.0, 0.7), ("peak", 3200, -3.5, 1.0), ("peak", 6800, -3.0, 1.2)):
        bb, aa = biquad(kind, f0, g, q)
        v = lfilter(bb, aa, v)
    # gentle compression (2.5:1 above -24 dBFS-ish), 10 ms attack / 120 ms release
    env = np.abs(v)
    att, rel = np.exp(-1 / (0.01 * sr)), np.exp(-1 / (0.12 * sr))
    e = np.zeros_like(env)
    prev = 0.0
    for i in range(0, len(env), 64):          # block-wise follower (fast enough in numpy)
        blk = env[i:i + 64].max()
        prev = att * prev + (1 - att) * blk if blk > prev else rel * prev + (1 - rel) * blk
        e[i:i + 64] = prev
    thr = 0.06
    g = np.where(e > thr, (e / thr) ** (1 / 2.5 - 1), 1.0)
    v = v * g
    # small warm room: decaying, low-passed noise impulse response, mixed low
    rng = np.random.default_rng(7)
    n = int(0.5 * sr)
    ir = rng.normal(0, 1, n) * np.exp(-np.arange(n) / (0.1 * sr))
    ir = sosfilt(butter(2, 3500, btype="low", fs=sr, output="sos"), ir)
    ir[: int(0.015 * sr)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.convolve(v, ir)[: len(v)]
    return (v + 0.08 * wet).astype(np.float32)


def _match_pauses(marks, words, runs, dur, wts):
    """{word index: (start, end)}: which silence belongs to which comma or full stop.
    All marks are matched together, in order, preferring long silences near the expected place.
    The tiny closures inside words and between them ("let|go", "look|back", 0.07-0.1 s) are
    never taken for a sentence break, so a two-word sentence is not torn apart."""
    merged = []
    for s, e in runs:                             # a click can split one pause in two
        if merged and s - merged[-1][1] <= 0.05:
            merged[-1] = (merged[-1][0], e)
        else:
            merged.append((s, e))
    stop = {i: words[i].rstrip("'\")")[-1:] in ".?!" for i in marks}
    speech = max(0.1, dur - sum(e - s for s, e in merged if e - s >= 0.14))
    tot, cum = sum(wts), np.cumsum([0.0] + list(wts))

    def gain(i, j):
        s, e = merged[j]
        if e - s < 0.14:
            return None
        before = s - sum(y - x for x, y in merged[:j] if y - x >= 0.14)   # speech time so far
        off = abs(before - speech * cum[i + 1] / tot)
        return None if off > (1.0 if stop[i] else 0.6) else 1.0 + 2.0 * min(e - s, 0.5) - off
    best = {(0, 0): (0.0, {})}                    # (marks done, pauses used) -> (score, matches)
    for m in range(len(marks) + 1):
        for j in range(len(merged) + 1):
            if (m, j) not in best:
                continue
            sc, got = best[(m, j)]
            nxt = [((m + 1, j), sc, got), ((m, j + 1), sc, got)]
            if m < len(marks) and j < len(merged) and gain(marks[m], j) is not None:
                nxt.append(((m + 1, j + 1), sc + gain(marks[m], j), {**got, marks[m]: merged[j]}))
            for k, v, g in nxt:
                if k[0] <= len(marks) and k[1] <= len(merged) and (k not in best or v > best[k][0]):
                    best[k] = (v, g)
    return best[(len(marks), len(merged))][1]


def synth_voice(quote, voice, speed, tts_dir, pitch=1.0, mood="calm", sr_out=44100):
    """Speak the whole quote in ONE continuous take, so the melody runs across sentences the
    way a person reads, then let the pauses the model chose breathe to the mood (longer for
    calm/tender, shorter for bold/playful) by widening the silence it already left. No added
    breath or other sounds. Word times come from those pauses (each comma/full stop is matched
    to the nearest pause) and are spread inside each phrase by word length.
    Returns (mono float32 at sr_out, word start times relative to the voice start, length in s).
    voice may blend styles: "am_michael+am_onyx" or "am_michael:0.7+am_onyx:0.3"."""
    from kokoro_onnx import Kokoro
    from scipy.signal import resample_poly
    k = Kokoro(f"{tts_dir}/kokoro-v1.0.onnx", f"{tts_dir}/voices-v1.0.bin")
    style, first = _voice_style(k, voice)
    lang = "en-gb" if first.startswith("b") else "en-us"
    flow = VOICE_FLOW.get(mood, VOICE_FLOW["calm"])
    speed = speed or flow["speed"]
    words = quote.replace("’", "'").split()
    audio, sr = k.create(" ".join(words), voice=style, speed=speed, lang=lang,
                         sentence_pause=0.0, clause_pause=0.0)
    a = _trim(np.asarray(audio, np.float32), sr)
    dur = len(a) / sr
    wts = _word_weights(words)
    # the pause after each punctuated word (not the last): match it to a real pause in the take
    marks = [i for i, w in enumerate(words[:-1]) if w.rstrip("'\")")[-1:] in ",;:—–.?!"]
    gaps = _match_pauses(marks, words, _quiet_runs(a, sr), dur, wts)
    # widen each matched pause to the mood's length (silence is spliced into its middle)
    parts, cut, shift, moved = [], 0, 0.0, {}
    for i in marks:
        if i not in gaps:
            continue
        s, e = gaps[i]
        want = flow["stop"] if words[i].rstrip("'\")")[-1:] in ".?!" else flow["comma"]
        extra = want - (e - s)
        moved[i] = (s + shift, e + shift + max(0.0, extra))
        if extra > 0.02:
            mid = int((s + e) / 2 * sr)
            parts += [a[cut:mid], np.zeros(int(extra * sr), np.float32)]
            cut, shift = mid, shift + extra
    parts.append(a[cut:])
    v = np.concatenate(parts)
    dur = len(v) / sr
    # phrases = spoken spans between matched pauses; spread their words by weight
    bounds, start, times = [], 0, []
    for i in sorted(moved):                       # (first word, last word, pause start, pause end)
        bounds.append((start, i, *moved[i]))
        start = i + 1
    bounds.append((start, len(words) - 1, dur, dur))
    t0 = 0.0
    for b0, b1, s, e in bounds:
        span, w = wts[b0:b1 + 1], sum(wts[b0:b1 + 1])
        acc = 0.0
        for wt in span:
            times.append(t0 + 0.03 + (s - t0 - 0.08) * acc / w)
            acc += wt
        t0 = e
    v = resample_poly(v, 147, 80).astype(np.float32) if sr == 24000 else \
        np.interp(np.arange(int(len(v) * sr_out / sr)) * sr / sr_out, np.arange(len(v)), v).astype(np.float32)
    v = _deepen(v, sr_out, pitch)
    v = _polish(v, sr_out)
    v = v / (np.sqrt(np.mean(v ** 2)) + 1e-9) * 0.16
    return v, times, len(v) / sr_out


# ---------- timing ----------
def timeline(D, voice_end):
    credits = voice_end + 0.25
    return dict(D=D, credits=credits, cover=min(credits + 1.1, D - 0.7),
                share=credits + 0.5, back_in=D - 0.6)


def fallback_times(quote):
    """Word times when there is no voice: a calm reading pace of ~2.6 words/s."""
    t, out = 0.0, []
    for wt in _word_weights(quote.split()):
        out.append(t)
        t += wt * 0.075
    return out, t + 0.3


def build_schedule(all_words, style, times):
    """Start time, fade, resting alpha and rise for each word, synced to the voice.
    The hook is bright from frame 0."""
    for w, ts in zip(all_words, times):
        w["spoken"] = LEAD + ts
    first_sent = sum(1 for w in all_words if w["sent"] == 0)
    for w in all_words:  # hook = the whole first sentence if it is short, else line 1
        w["hook"] = (w["sent"] == 0) if first_sent <= 10 else (w["line"] == 0)
        if w["hook"]:
            w.update(start=-1.0, fade=0.5, base=0.0, rise=0)
    words = [w for w in all_words if not w["hook"]]
    if not words:
        return
    if style == "lines":
        first = {}
        for w in words:
            first.setdefault(w["line"], w["spoken"])
        for w in words:
            w.update(start=first[w["line"]] - 0.15, fade=0.7, base=0.0, rise=22)
    elif style == "phrases":
        start = None
        prev_end = True
        for w in words:
            if prev_end:
                start = w["spoken"]
            w.update(start=start - 0.12, fade=0.6, base=0.0, rise=14)
            prev_end = w["text"][-1] in ",.;:?!—–"
    elif style == "glow":
        for w in words:
            w.update(start=w["spoken"] - 0.05, fade=0.35, base=0.24, rise=0)
    else:  # words
        for w in words:
            w.update(start=w["spoken"] - 0.08, fade=0.4, base=0.0, rise=16)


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


def scene_frame(t, S, back, ca):
    """Illustrated background: active scene (crossfade at the cut, and back to scene 1 for the
    loop), quote scrim, a darker band + slight dim as the credits come in, vignette, grain."""
    sc = S["scenes"]
    arr = sc[0].frame(t)
    if len(sc) > 1:
        k = ease((t - S["cut"]) / 0.35) * (1 - back)
        if k > 0:
            arr = arr * (1 - k) + sc[1].frame(t) * k
    m = np.maximum(S["qmask"] * S["scrim"], S["cmask"] * (S["cscrim"] * ca))[..., None]
    arr = arr * (1 - m) + S["dark"] * (0.5 * m)
    arr = arr * (1 - 0.18 * ca) * S["vig_full"][..., None]
    return Image.fromarray(np.clip(arr + S["grain"], 0, 255).astype(np.uint8)).convert("RGBA")


def render_frame(t, S):
    T, D = S["T"], S["T"]["D"]
    back = ease((t - T["back_in"]) / 0.55)
    if S.get("scenes"):
        frame = scene_frame(t, S, back, ease((t - T["credits"]) / 0.9) * (1 - back))
    else:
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

    frame.alpha_composite(S["mark"])
    for w in S["words"]:
        if w["hook"]:
            a = 1.0
        else:
            on = max(ease((t - w["start"]) / w["fade"]), w["base"])
            a = on * (1 - back) + w["base"] * back
        if a <= 0:
            continue
        rise = int((1 - min(1, a)) * w["rise"])
        frame.alpha_composite(with_alpha(w["tile"], min(1, a)), (w["x"], w["y"] + rise))

    ca = ease((t - T["credits"]) / 0.7) * (1 - back)
    if ca > 0:
        frame.alpha_composite(with_alpha(S["cred"], ca))
    sa = ease((t - T["share"]) / 0.6) * (1 - back)
    if sa > 0:
        frame.alpha_composite(with_alpha(S["cta"], sa), (0, int((1 - sa) * 12)))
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


def make_audio(path, music, T, rnd, voice=None, sr=44100):
    """Music bed (ducked under the voice) + the voice starting at LEAD seconds."""
    D = T["D"]
    t = np.arange(int(sr * D)) / sr
    L, R, key = TRACKS[music](t, D, rnd, sr)
    level = 0.07 if voice is not None else 0.12
    scale = level / (np.sqrt(np.mean(((L + R) / 2) ** 2)) + 1e-9)
    L, R = L * scale, R * scale
    c = 0.06 * _chime(t, T["credits"], key * 4)  # soft chime as the credits appear
    L, R = L + c, R + c
    if voice is not None:
        v = np.zeros_like(t)
        i0 = int(LEAD * sr)
        n = min(len(voice), len(t) - i0)
        v[i0:i0 + n] = voice[:n]
        # Gentle duck that holds through the pauses: the music dips once when the voice comes
        # in and rises once after it ends, instead of swelling up in every pause (that swell
        # was heard as a "swoosh").
        on = np.zeros_like(t)
        idx = np.where(np.abs(v) > 0.02)[0]
        if len(idx):
            on[idx[0]:idx[-1]] = 1.0
        a_in, a_out = int(0.4 * sr), int(1.2 * sr)
        ramp = np.convolve(on, np.ones(a_in) / a_in, mode="same")
        ramp = np.maximum(ramp, np.convolve(on, np.ones(a_out) / a_out, mode="full")[:len(on)])
        g = 1 - 0.4 * np.clip(ramp, 0, 1)
        L, R = L * g + v, R * g + v
    env = np.clip(t / 0.15, 0, 1) * np.clip((D - t) / 0.3, 0, 1)
    L, R = L * env, R * env
    peak = max(np.max(np.abs(L)), np.max(np.abs(R)))
    if peak > 0.9:
        L, R = L * 0.9 / peak, R * 0.9 / peak
    stereo = np.stack([L, R], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())


def cached_voice(quote, voice, speed, tts_dir, pitch, mood):
    key = hashlib.sha256(f"{quote}|{voice}|{speed}|{pitch}|{mood}|v6".encode()).hexdigest()[:16]
    npz = f"/tmp/reel_voice_{key}.npz"
    if os.path.exists(npz):
        z = np.load(npz)
        return z["v"], list(z["times"]), float(z["dur"])
    v, times, dur = synth_voice(quote, voice, speed, tts_dir, pitch, mood)
    np.savez(npz, v=v, times=np.array(times), dur=dur)
    return v, times, dur


# ---------- main ----------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("quote")
    ap.add_argument("sources")
    ap.add_argument("out")
    ap.add_argument("--mood", required=True, choices=sorted(MOODS))
    ap.add_argument("--share", required=True)
    ap.add_argument("--style", default="words", choices=STYLES)
    ap.add_argument("--voice", default="auto")
    ap.add_argument("--speed", type=float, default=None)
    ap.add_argument("--pitch", type=float, default=1.0)
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--tts-dir", default=TTS_DIR)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--avoid", default="")
    ap.add_argument("--bg", choices=BACKGROUNDS)
    ap.add_argument("--music", choices=sorted(TRACKS))
    ap.add_argument("--scene", help="illustration spec: JSON text or a .json file (see scenes.py)")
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
    quote = a.quote.replace("'", "’")
    if a.no_voice:
        voice, (times, vdur) = None, fallback_times(quote)
    else:
        if a.speed is not None and a.speed > 0.8:
            sys.exit("--speed above 0.8 is not allowed (the read must stay slow)")
        a.voice = pick_voice(a.voice, a.mood, quote)
        voice, times, vdur = cached_voice(quote, a.voice, a.speed, a.tts_dir, a.pitch, a.mood)
    D = min(15.0, max(6.0, math.ceil((LEAD + vdur + TAIL) * FPS) / FPS))
    T = timeline(D, LEAD + vdur)

    spec = None
    if a.scene:
        spec = json.load(open(a.scene)) if os.path.exists(a.scene) else json.loads(a.scene)
        spec = spec.get("scenes", [spec])[:2] if isinstance(spec, dict) else spec[:2]
    words, cred, mark, wm, cta, box, qbox = layout_text(a.quote, a.sources.split("|"), a.share,
                                                       scene=spec is not None)
    if len(times) != len(words):
        sys.exit(f"word count mismatch: {len(times)} spoken vs {len(words)} on screen")
    build_schedule(words, a.style, times)
    grain = np.random.default_rng(seed).normal(0, 2.2, (H, W, 1)).round().astype(np.int16)
    if spec:
        scs = [scenes.Scene(sp, W, H, D, seed=seed + 7 * k) for k, sp in enumerate(spec)]
        bg = "scene:" + " + ".join(s.describe() for s in scs)
        dark = scs[0].P["ground"] * 0.6
        qmask, vig = make_scrim((qbox[0] + 60, qbox[1]))
        cmask, _ = make_scrim((qbox[1] - 60, box[1]))
        if len(scs) > 1:
            n1 = sum(1 for w in words if w["sent"] == 0)
            cut = (words[n1]["spoken"] if n1 < len(words) else D / 2) - 0.25
        else:
            cut = D

        def low(t):
            f = scs[0].frame(t) if t < cut or len(scs) == 1 else scs[1].frame(t)
            return np.asarray(Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((LW, LH), Image.BOX),
                              np.float32)
        scrim, contrast = tune_scrim(low, np.array([dark] * 5), qmask, np.ones_like(vig), D)
        up = lambda a_: np.asarray(Image.fromarray((a_ * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC),
                                   np.float32) / 255
        S = dict(T=T, scenes=scs, cut=cut, qmask=up(qmask), cmask=up(cmask), scrim=scrim,
                 cscrim=max(scrim, 0.45), dark=dark, vig_full=up(vig), grain=grain, parts=[],
                 words=words, cred=cred, mark=mark, wm=wm, cta=cta)
    else:
        bgf = BG_FUNCS[bg](pal, random.Random(seed + 1), D)
        mask, vig = make_scrim(box)
        scrim, contrast = tune_scrim(bgf, pal, mask, vig, D)
        S = dict(T=T, bgf=bgf, pal=pal, mask=mask, vig=vig, scrim=scrim, grain=grain,
                 parts=make_particles(pal, D), words=words, cred=cred, mark=mark, wm=wm, cta=cta)
    nframes = int(round(D * FPS))
    info = dict(duration=D, frames=nframes, cover_ms=int(T["cover"] * 1000), mood=a.mood,
                style=a.style, background=bg, palette=mood["palettes"][pal_i], music=music,
                voice=None if voice is None else a.voice, voice_sec=round(vdur, 2),
                scrim=round(scrim, 2), contrast=round(contrast, 2), seed=seed)

    if a.frames:
        mid = LEAD + vdur * 0.55
        named = dict(hook=0.0, mid=mid, cover=T["cover"], end=D - 1.0 / FPS)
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
    make_audio(tmp_a, music, T, random.Random(seed + 2), voice)
    # two-pass, linear loudness normalisation: one fixed gain for the whole clip, so quiet
    # pauses are not pumped up (single-pass loudnorm rides the gain and makes the bed swell)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp_a, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    mj = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={mj['input_i']}:measured_TP={mj['input_tp']}"
          f":measured_LRA={mj['input_lra']}:measured_thresh={mj['input_thresh']}"
          f":offset={mj['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp_v, "-i", tmp_a,
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", ln, "-ar", "44100",
                    "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", tmp_out], check=True)
    os.replace(tmp_out, a.out)
    os.remove(tmp_v)
    os.remove(tmp_a)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
