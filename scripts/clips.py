"""Flow clip library for the story films.

clips.py add raw.mp4 NAME --kind plate|element --tags water,dawn [--paint 3]   prepare a downloaded Flow clip (30 fps, seamless loop, painted look)
clips.py pick TAG [TAG ...] [--kind plate] [--rest 14]    print the least recently used clip with these tags; nothing if all ran in the last REST Reels
clips.py used REEL_TAG NAME [NAME ...]                    note that a Reel used them
In a story file:  plate(c, NAME, t)  a place, painted under everything | element(c, NAME, t)  light or weather shot on black, added on top
Library folder: $CLIPS, else clips/ in the media repo: NAME.mp4, clips.json (kind, tags), used.csv (reel,name; newest last)
"""
import argparse
import csv
import functools
import json
import os
import subprocess
import sys

import cv2
import numpy as np

_HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "clips")
LIB = os.environ.get("CLIPS") or (_HERE if os.path.isdir(_HERE) else "/home/claude/thecollapsedwave-media/clips")
CW, CH, FPS = 720, 1280, 30


def meta():
    p = os.path.join(LIB, "clips.json")
    return json.load(open(p)) if os.path.exists(p) else {}


def history():
    p = os.path.join(LIB, "used.csv")
    return [r for r in csv.reader(open(p)) if len(r) == 2] if os.path.exists(p) else []


def pick(tags, kind=None, rest=14):
    """Least recently used clip that has every tag. Clips from the last `rest` Reels are off limits, so nothing repeats within a week."""
    h = history()
    last = {n: i for i, (_, n) in enumerate(h)}
    recent = set(list(dict.fromkeys(r for r, _ in reversed(h)))[:rest])
    blocked = {n for r, n in h if r in recent}
    ok = [n for n, m in sorted(meta().items()) if set(tags) <= set(m["tags"]) and kind in (None, m["kind"]) and n not in blocked]
    return min(ok, key=lambda n: last.get(n, -1), default=None)


def used(reel, names):
    bad = [n for n in names if n not in meta()]
    if bad:
        sys.exit(f"not in the library: {bad}")
    with open(os.path.join(LIB, "used.csv"), "a", newline="") as f:
        csv.writer(f).writerows([reel, n] for n in names)


def paint(a, r):
    """Kuwahara filter: flattens camera detail into brush-sized patches so the clip sits with the drawn characters."""
    f = a.astype(np.float32)
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
    k, best, out = (r + 1, r + 1), None, None
    for ax in (0, r):
        for ay in (0, r):
            m, v = cv2.blur(g, k, anchor=(ax, ay)), cv2.blur(g * g, k, anchor=(ax, ay))
            v -= m * m
            c = cv2.blur(f, k, anchor=(ax, ay))
            if best is None:
                best, out = v, c
            else:
                w = v < best
                best, out = np.where(w, v, best), np.where(w[..., None], c, out)
    return out.clip(0, 255).astype(np.uint8)


def add(src, name, kind, tags, pr, fade=1.0):
    os.makedirs(LIB, exist_ok=True)
    vf = f"scale={CW}:{CH}:force_original_aspect_ratio=increase:flags=lanczos,crop={CW}:{CH},minterpolate=fps={FPS}:mi_mode=blend"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", src, "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3)
    n = int(fade * FPS)
    if len(v) < 3 * n:
        sys.exit("clip is too short")
    out = os.path.join(LIB, name + ".mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{CW}x{CH}", "-r", str(FPS), "-i", "-",
                          "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                          "-color_trc", "bt709", "-c:v", "libx264", "-crf", "19", "-g", "15", out], stdin=subprocess.PIPE)
    for i in range(len(v) - n):                            # the tail dissolves into the head, so it loops
        f = v[i]
        if i < n:
            f = cv2.addWeighted(f, i / n, v[len(v) - n + i], 1 - i / n, 0)
        p.stdin.write((paint(f, pr) if pr else f).tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("could not write the clip")
    m = meta()
    m[name] = dict(kind=kind, tags=tags, seconds=round((len(v) - n) / FPS, 2))
    json.dump(m, open(os.path.join(LIB, "clips.json"), "w"), indent=1, sort_keys=True)
    print(json.dumps({name: m[name]}))


class _Clip:
    def __init__(self, name):
        p = os.path.join(LIB, name + ".mp4")
        self.v, self.n, self.at = cv2.VideoCapture(p), 0, -1
        self.n = int(self.v.get(cv2.CAP_PROP_FRAME_COUNT))
        if not self.n:
            raise FileNotFoundError(p)
        self.img = None

    def frame(self, t):
        i = int(round(t * FPS)) % self.n
        if i != self.at:
            if i != self.at + 1:
                self.v.set(cv2.CAP_PROP_POS_FRAMES, i)
            ok, f = self.v.read()
            if ok:
                self.img = f
            self.at = i
        return self.img


@functools.lru_cache(6)
def _open(name):
    return _Clip(name)


def _put(c, im, op, alpha, zoom, dx, dy):
    import cairocffi as cairo
    from storykit import H, W
    b = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    s = cairo.ImageSurface.create_for_data(bytearray(b.tobytes()), cairo.FORMAT_ARGB32, im.shape[1], im.shape[0])
    k = W / im.shape[1] * zoom
    c.save()
    c.identity_matrix()
    c.translate(W / 2 + dx, H / 2 + dy)
    c.scale(k, k)
    c.translate(-im.shape[1] / 2, -im.shape[0] / 2)
    c.set_operator(op)
    c.set_source_surface(s)
    c.get_source().set_extend(cairo.EXTEND_PAD)
    c.get_source().set_filter(cairo.FILTER_BEST)
    c.paint_with_alpha(alpha)
    c.restore()


def plate(c, name, t, alpha=1.0, zoom=1.0, dx=0, dy=0, tint=None):
    """A Flow place filling the frame. tint=(colour, k) pulls it toward the film's palette."""
    import cairocffi as cairo
    from storykit import rgba
    im = _open(name).frame(t)
    if tint:
        g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[..., None].astype(np.float32) / 128
        im = (im * (1 - tint[1]) + g * np.array(rgba(tint[0])[2::-1], np.float32) * 255 * tint[1]).clip(0, 255).astype(np.uint8)
    _put(c, im, cairo.OPERATOR_OVER, alpha, zoom, dx, dy)


def element(c, name, t, alpha=.8, zoom=1.0, dx=0, dy=0):
    """Light, rain, snow, steam or dust shot on black, added over the drawing."""
    import cairocffi as cairo
    im = _open(name).frame(t).astype(np.float32)
    im = ((im - 14).clip(0) * 255 / 241).astype(np.uint8)          # video black is never quite black
    _put(c, im, cairo.OPERATOR_SCREEN, alpha, zoom, dx, dy)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    q = sp.add_parser("add")
    q.add_argument("src"), q.add_argument("name"), q.add_argument("--kind", choices=["plate", "element"], required=True)
    q.add_argument("--tags", required=True), q.add_argument("--paint", type=int)
    q = sp.add_parser("pick")
    q.add_argument("tags", nargs="+"), q.add_argument("--kind"), q.add_argument("--rest", type=int, default=14)
    q = sp.add_parser("used")
    q.add_argument("reel"), q.add_argument("names", nargs="+")
    a = ap.parse_args()
    if a.cmd == "add":
        add(a.src, a.name, a.kind, a.tags.split(","), a.paint if a.paint is not None else (4 if a.kind == "plate" else 0))
    elif a.cmd == "pick":
        print(pick(a.tags, a.kind, a.rest) or "")
    else:
        used(a.reel, a.names)
