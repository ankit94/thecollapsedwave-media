"""Render a theCollapsedWave STORY Reel (1080x1920, 30 fps): the quote told as a tiny film.

usage:
  story_reel.py story.py out.mp4 [--avoid music1,music2] [--voice auto] [--no-voice]
  story_reel.py story.py out     --sheet            contact sheet: 18 frames across the Reel
  story_reel.py story.py out     --frames 0,3.2,end full-size stills at those times

story.py is written fresh for each quote. It defines:
  QUOTE, CREDITS ("A|B"), MOOD (see make_reel.MOODS)
  SHOTS = [Shot(draw, sents=(0,)), Shot(draw2, sents=(1,), text="top", enter="fade"), ...]
     draw(c, t, T)  paints the FULL frame with storykit at t seconds into the shot
        T.dur = shot length, T.at("word", n=1) = when that word is spoken (seconds into the shot),
        T.end = True on the last shot, T.said = when the shot's last word has been spoken
     sents   which sentences (0-based) are on screen in this shot; every sentence in order, once
     text    "top" | "middle" | "bottom" or a y in pixels for the centre of the words
     ink     "auto" | "light" | "dark"        enter  "cut" | "fade" (0.4 s dissolve into the shot)
  COVER (optional) seconds for the cover frame; default 0.6
Each shot starts just before its first sentence is spoken. The hook is on screen from frame 0; each later phrase
appears as the voice reaches it. The last 0.5 s dissolves back to frame 0, so the Reel loops.
No box is ever drawn behind the words: leave them a calm area. If contrast is under 4.5:1 a soft
wash in the picture's own colours is added; "wash" in the JSON should stay under 0.5.
"""
import argparse
import hashlib
import importlib.util
import json
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool

import cairocffi as cairo
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_reel as mr  # noqa: E402  (voice, binaural music, fonts)

W, H, FPS = 1080, 1920, 30
CREAM, NAVY, GOLD = (252, 246, 234), (34, 24, 48), (240, 200, 128)
YPOS = dict(top=430, middle=900, bottom=1400)
FADE, LOOP = 0.4, 0.5


class Shot:
    def __init__(self, draw, sents=(0,), text="top", ink="auto", enter="cut"):
        self.draw, self.sents, self.text, self.ink, self.enter = draw, tuple(sents), text, ink, enter


class Clock:
    def __init__(self, start, dur, words, end):
        self.start, self.dur, self.words, self.end = start, dur, words, end
        self.said = words[-1][2] if words else dur

    def at(self, word, n=1):
        key = lambda s: "".join(ch for ch in s.lower().replace("’", "'") if ch.isalnum() or ch == "'")
        hits = [s for w, s, _ in self.words if key(w) == key(word)]
        if len(hits) < n:
            raise ValueError(f"'{word}' (n={n}) isn't spoken in this shot: {[w for w, _, _ in self.words]}")
        return hits[n - 1]


def load(path):
    sys.modules.setdefault("story_reel", sys.modules[__name__])
    sp = importlib.util.spec_from_file_location("story", path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def surf(im):
    """PIL RGBA -> cairo surface."""
    a = np.asarray(im, np.uint16)
    al = a[..., 3:]
    b = np.dstack([a[..., 2::-1] * al // 255, al]).astype(np.uint8)
    return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_ARGB32, im.width, im.height)


def phrase_tiles(lines, y0, lh, font, ink, starts):
    """One full-width tile per phrase. lines = [[(word, index)]]; starts[i] = phrase start time."""
    d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    sp = d0.textlength(" ", font=font)
    pad = 60
    tiles = {}
    for li, ln in enumerate(lines):
        ws = [d0.textlength(w, font=font) for w, _ in ln]
        x = (W - sum(ws) - sp * (len(ln) - 1)) / 2
        for (w, i), wd in zip(ln, ws):
            im = tiles.setdefault(starts[i], Image.new("RGBA", (W, lh * len(lines) + 2 * pad), (*ink, 0)))
            ImageDraw.Draw(im).text((x, pad + li * lh), w, font=font, fill=(*ink, 255))
            x += wd + sp
    out = []
    dark = sum(ink) > 380
    for s, im in tiles.items():
        a = im.getchannel("A").filter(ImageFilter.GaussianBlur(12)).point(lambda v: min(255, int(v * 1.1)))
        sh = Image.new("RGBA", im.size, (18, 10, 34, 0) if dark else (255, 248, 236, 0))
        sh.putalpha(a.point(lambda v: int(v * .6)))
        out.append((s, surf(Image.alpha_composite(sh, im)), y0 - pad))
    return out


class Reel:
    def __init__(self, path, a):
        st = self.st = load(path)
        q = self.quote = st.QUOTE.replace("'", "’")
        self.seed = int(hashlib.sha256(q.encode()).hexdigest()[:8], 16)
        rnd = random.Random(self.seed)
        avoid = {x.strip() for x in a.avoid.split(",") if x.strip()}
        opts = mr.MOODS[st.MOOD]["music"]
        self.music = rnd.choice([m for m in opts if m not in avoid] or opts)
        if a.no_voice:
            self.voice, self.vname, (times, vdur) = None, None, mr.fallback_times(q)
        else:
            self.vname = mr.pick_voice(a.voice, st.MOOD, q)
            self.voice, times, vdur = mr.cached_voice(q, self.vname, None, mr.TTS_DIR, 1.0, st.MOOD)
        self.vdur = vdur
        self.D = round(min(16.0, max(6.0, mr.LEAD + vdur + mr.TAIL)) * FPS) / FPS
        words = q.split()
        times = [mr.LEAD + x for x in times]
        ends = times[1:] + [mr.LEAD + vdur]
        sid = [k for k, s in enumerate(mr._sentences(q)) for _ in s]
        order = [s for sh in st.SHOTS for s in sh.sents]
        if order != list(range(max(sid) + 1)):
            sys.exit(f"SHOTS must cover sentences 0..{max(sid)} once each, in order; got {order}")
        self.shots, idx = [], [[i for i in range(len(words)) if sid[i] in sh.sents] for sh in st.SHOTS]
        begins = [0.0] + [round((times[ix[0]] - 0.3) * FPS) / FPS for ix in idx[1:]] + [self.D]
        for k, (sh, ix) in enumerate(zip(st.SHOTS, idx)):
            b, e = begins[k], begins[k + 1]
            clk = Clock(b, e - b, [(words[i], times[i] - b, ends[i] - b) for i in ix], k == len(idx) - 1)
            starts, cur = {}, None
            for n, i in enumerate(ix):
                if cur is None:
                    cur = times[i] - 0.12
                starts[i] = -9.0 if (k == 0 and sid[i] == 0) else round(cur, 3)
                if words[i].rstrip("’”")[-1:] in ",;:.?!—–":
                    cur = None
            self.shots.append(dict(sh=sh, b=b, e=e, clk=clk, ix=ix, starts=starts))
        self.cover = getattr(st, "COVER", 0.6)
        self.grain = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 5, (H, W, 1)).astype(np.float32), (0, 0), .7)
        g = np.clip(np.round(self.grain * 1.4), -8, 8).astype(np.int16)
        self.gp = np.repeat(np.maximum(g, 0).astype(np.uint8)[..., None], 3, 2)
        self.gn = np.repeat(np.maximum(-g, 0).astype(np.uint8)[..., None], 3, 2)
        self.words = words
        self.wash_max, self.contrast_min = 0.0, 99
        for s in self.shots:
            self._set_text(s)
        self.wm = self._watermark()

    # ---- picture ----
    def art(self, k, t):
        s = self.shots[k]
        sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        c = cairo.Context(sf)
        s["sh"].draw(c, max(0.0, t - s["b"]), s["clk"])
        return sf, c

    @staticmethod
    def arr(sf):
        sf.flush()
        return np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4)[..., :3].copy()  # copy: the surface is freed

    # ---- words ----
    def _set_text(self, s):
        sh = s["sh"]
        d0 = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        sents, phr = {}, {}
        for i in s["ix"]:
            sents.setdefault(self._sid(i), []).append(i)
            phr.setdefault((self._sid(i), s["starts"][i]), []).append(i)
        # each phrase on its own line(s) if that fits at a good size, else wrap whole sentences
        for size, sents in [(z, phr) for z in range(104, 80, -4)] + [(z, sents) for z in range(104, 56, -4)]:
            f = mr.font(mr.SERIF_IT, size, 600)
            lines = []
            for ix in sents.values():
                n = 0
                for ln in mr.wrap_balanced(" ".join(self.words[i] for i in ix), f, W - 200, d0):
                    lines.append([(w, ix[n + j]) for j, w in enumerate(ln)])
                    n += len(ln)
            if len(lines) <= 4:
                break
        lh = int(size * 1.22)
        yc = YPOS.get(sh.text, sh.text)
        y0 = int(yc - lh * len(lines) / 2)
        s["box"] = (y0, y0 + lh * len(lines))
        # ink and wash from the real picture, sampled through the shot
        x0, x1, ya, yb = 110, W - 110, max(0, y0), min(H, y0 + lh * len(lines) + 20)
        lum, avg = [], []
        for q in (.05, .3, .55, .8, .97):
            a = self.arr(self.art(self.shots.index(s), s["b"] + q * (s["e"] - s["b"]))[0])[ya:yb, x0:x1]
            a = cv2.resize(a, None, fx=.1, fy=.1, interpolation=cv2.INTER_AREA)[..., ::-1].astype(np.float32)
            lum.append(mr.luminance(a).ravel())
            avg.append(a.reshape(-1, 3))
        lum, avg = np.concatenate(lum), np.concatenate(avg)
        cr = lambda x, y: (max(x, y) + .05) / (min(x, y) + .05)
        LI, DI = float(mr.luminance(CREAM)), float(mr.luminance(NAVY))
        best = {}
        for name, ink, L in (("light", CREAM, LI), ("dark", NAVY, DI)):
            target = np.array([20, 12, 36] if name == "light" else [255, 246, 232], np.float32)
            base = avg.mean(0) * .35 + target * .65
            for w in np.arange(0, .91, .05):
                m = mr.luminance(np.clip(avg * (1 - w) + base * w, 0, 255))
                c_ = cr(L, float(np.percentile(m, 96 if name == "light" else 4)))
                if c_ >= 4.5:
                    break
            best[name] = (w, c_, ink, base)
        pick = sh.ink if sh.ink != "auto" else min(best, key=lambda n: (best[n][0], n == "dark"))
        w, c_, ink, base = best[pick]
        s.update(wash=float(w), washcol=base, ink=ink)
        self.wash_max, self.contrast_min = max(self.wash_max, float(w)), min(self.contrast_min, c_)
        s["tiles"] = phrase_tiles(lines, y0, lh, f, ink, s["starts"])
        if s["clk"].end:
            im = Image.new("RGBA", (W, 120), (*ink, 0))
            d = ImageDraw.Draw(im)
            d.text((W / 2, 20), "after " + " · ".join(self.st.CREDITS.split("|")), font=mr.font(mr.SERIF_IT, 42, 600),
                   fill=(*ink, 235), anchor="ma")
            s["cred"] = (surf(mr.shadowed(im, 8, .6) if ink == CREAM else im), y0 + lh * len(lines) + 34)

    def _sid(self, i):
        n = 0
        for k, x in enumerate(mr._sentences(self.quote)):
            n += len(x)
            if i < n:
                return k

    def _watermark(self):
        im = Image.new("RGBA", (W, 90), (*CREAM, 0))
        ImageDraw.Draw(im).text((W / 2, 60), "theCollapsedWave", font=mr.font(mr.SERIF_IT, 40, 600), fill=(*CREAM, 215), anchor="ms")
        return surf(mr.shadowed(im, 6, .8))

    def shot_frame(self, k, t):
        s = self.shots[k]
        sf, c = self.art(k, t)
        c.identity_matrix()
        c.reset_clip()
        c.set_operator(cairo.OPERATOR_OVER)
        if s["wash"] > 0:
            y0, y1 = s["box"]
            g = cairo.LinearGradient(0, y0 - 420, 0, y1 + 380)
            n = y1 - y0 + 800
            col = s["washcol"] / 255
            for p, a in ((0, .55 if y0 < 700 else 0), (400 / n, 1), ((n - 360) / n, 1), ((n - 160) / n, .4), (1, 0)):
                g.add_color_stop_rgba(p, *col, a * s["wash"])
            c.set_source(g)
            c.paint()
        for st, tile, y in s["tiles"]:
            a = mr.ease((t - st) / .5)
            if a > 0:
                c.set_source_surface(tile, 0, y + (1 - a) * 16)
                c.paint_with_alpha(a)
        if "cred" in s:
            a = mr.ease((t - (s["b"] + s["clk"].said + .3)) / .7)
            if a > 0:
                c.set_source_surface(s["cred"][0], 0, s["cred"][1])
                c.paint_with_alpha(a)
        c.set_source_surface(self.wm, 0, H - 230)
        c.paint()
        return self.arr(sf)

    def frame(self, t):
        k = max(i for i, s in enumerate(self.shots) if t >= s["b"] - 1e-6)
        s = self.shots[k]
        a = self.shot_frame(k, t)
        if k and s["sh"].enter == "fade" and t < s["b"] + FADE:
            m = mr.ease((t - s["b"]) / FADE)
            a = cv2.addWeighted(a, m, self.shot_frame(k - 1, t), 1 - m, 0)
        if t > self.D - LOOP:
            m = mr.ease((t - (self.D - LOOP)) / (LOOP - 1 / FPS))
            a = cv2.addWeighted(self.shot_frame(0, 0.0), m, a, 1 - m, 0)
        return cv2.subtract(cv2.add(a, self.gp), self.gn)[..., ::-1]


def encode(args):
    path, a, i0, i1, out = args
    r = Reel(path, a)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-threads", "1",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(np.ascontiguousarray(r.frame(i / FPS)).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("video encode failed")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("out")
    ap.add_argument("--avoid", default="")
    ap.add_argument("--voice", default="auto")
    ap.add_argument("--no-voice", action="store_true")
    ap.add_argument("--sheet", action="store_true")
    ap.add_argument("--frames")
    a = ap.parse_args()
    r = Reel(a.story, a)
    info = dict(duration=r.D, cover_ms=int(r.cover * 1000), mood=r.st.MOOD, music=r.music, voice=r.vname, voice_sec=round(r.vdur, 2),
                shots=[round(s["b"], 2) for s in r.shots], wash=round(r.wash_max, 2), contrast=round(r.contrast_min, 2))
    if a.sheet or a.frames:
        if a.sheet:
            ts = [r.D * (i + .15) / 18 for i in range(18)]
            ims = [cv2.resize(np.ascontiguousarray(r.frame(t)), (330, 587), interpolation=cv2.INTER_AREA) for t in ts]
            Image.fromarray(np.vstack([np.hstack(ims[i:i + 6]) for i in (0, 6, 12)])).save(f"{a.out}_sheet.jpg", quality=90)
        for tok in (a.frames or "").split(","):
            if tok:
                t = r.D - 1 / FPS if tok == "end" else float(tok)
                Image.fromarray(np.ascontiguousarray(r.frame(t))).save(f"{a.out}_{tok}.jpg", quality=90)
        print(json.dumps(info))
        return
    n = int(round(r.D * FPS))
    k = max(1, min(4, os.cpu_count() or 1))
    cuts = [n * i // k for i in range(k + 1)]
    parts = [f"{a.out}.part{i}.mp4" for i in range(k)]
    with Pool(k) as pool:
        pool.map(encode, [(a.story, a, cuts[i], cuts[i + 1], parts[i]) for i in range(k)])
    lst, wav, tmp = a.out + ".txt", a.out + ".wav", a.out + ".tmp.mp4"
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(p)}'\n" for p in parts)
    mr.make_audio(wav, r.music, dict(D=r.D, credits=mr.LEAD + r.vdur + .25), random.Random(r.seed + 2), r.voice)
    m = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    j = json.loads(m[m.rfind("{"):m.rfind("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", ln, "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, a.out)
    for p in parts + [lst, wav]:
        os.remove(p)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
