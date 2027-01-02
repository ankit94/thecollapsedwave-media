"""story_reel with the cine look: same arguments, same story.py format, same voice, music, text and loop.

usage: cine_reel.py story.py out.mp4 [--avoid m1,m2] [--sheet] [--frames 0.6,3,end] [--no-voice]
After a full render it prints a second JSON line: "glitches" lists times where one frame jumps; look at those frames and fix them.
Adds to every frame: cine.finish, a slow two-frame paint grain, motion blur where a draw function asks for it
(draw.fast = lambda t, T: True while something moves quickly), and correct HD colour tags in the file.
"""
import functools
import json
import os
import subprocess
import sys

import cairocffi as cairo
import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import story_reel as sr  # noqa: E402
import cine  # noqa: E402  (after this, storykit draws lit shapes)

W, H, FPS = sr.W, sr.H, sr.FPS
BT709 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
         "-color_trc", "bt709", "-color_range", "tv"]


@functools.lru_cache(None)
def grains():
    r = np.random.default_rng(3)
    return [cv2.GaussianBlur(r.normal(0, 6.0, (H, W)).astype(np.float32), (0, 0), .8)[..., None] for _ in range(3)]


class Reel(sr.Reel):
    def __init__(self, path, a):
        super().__init__(path, a)
        sr.CUTS = [s["b"] for s in self.shots[1:]]

    def art(self, k, t):
        """Draw the shot, then light and grade it; the words go on top afterwards."""
        s = self.shots[k]
        draw, u = s["sh"].draw, max(0.0, t - s["b"])
        fast = getattr(draw, "fast", None)
        n = 5 if fast and fast(u, s["clk"]) else 1
        acc = None
        for j in range(n):
            cine.light()
            sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            draw(cairo.Context(sf), max(0.0, u + (j - n // 2) * .5 / FPS / n), s["clk"])
            sf.flush()
            a = np.frombuffer(sf.get_data(), np.uint8).reshape(H, W, 4)[..., :3].astype(np.uint16)
            acc = a if acc is None else acc + a
        x = cine.finish((acc // n).astype(np.uint8)) + grains()[int(t * FPS) // 3 % 3]
        out = np.ascontiguousarray(np.dstack([x.clip(0, 255), np.full((H, W), 255, np.float32)]).astype(np.uint8))
        sf = cairo.ImageSurface.create_for_data(bytearray(out.tobytes()), cairo.FORMAT_ARGB32, W, H)
        return sf, cairo.Context(sf)

    def frame(self, t):
        z = self.gp * 0
        self.gp, self.gn = z, z                       # the old fixed grain is off; grains() replaces it
        return super().frame(t)


def encode(args):
    path, a, i0, i1, out = args
    r = Reel(path, a)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", *BT709, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "10M", "-bufsize", "16M",
                          "-threads", "1", out], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        p.stdin.write(np.ascontiguousarray(r.frame(i / FPS)).tobytes())
    p.stdin.close()
    if p.wait():
        raise RuntimeError("video encode failed")
    return out


def check(path, cuts):
    """Frames that jump away from both neighbours and back: almost always a drawing mistake in one or two frames."""
    v, f = cv2.VideoCapture(path), []
    while True:
        ok, a = v.read()
        if not ok:
            break
        f.append(cv2.resize(a, (108, 192), interpolation=cv2.INTER_AREA).astype(np.float32))
    f = np.array(f)
    d = np.abs(f[1:-1] - (f[:-2] + f[2:]) / 2).mean((1, 2, 3))
    far = lambda i: all(abs((i + 1) / FPS - c) > .1 for c in cuts)
    bad = [round((i + 1) / FPS, 2) for i in np.where(d > max(8, 5 * d.mean()))[0] if far(i)]
    print(json.dumps(dict(frames=len(f), glitches=bad, size_mb=round(os.path.getsize(path) / 1e6, 1))))


sr.Reel, sr.encode = Reel, encode

if __name__ == "__main__":
    sys.modules["cine_reel"] = sys.modules[__name__]
    sr.main()
    if not {"--sheet", "--frames"} & {x.split("=")[0] for x in sys.argv}:
        check(sys.argv[2], sr.CUTS)
