"""Weihnachts-Hook für ein kurzes Intro (Restaurant, All you can eat, Hamburg).

python scripts/xmas_hook.py <eingang.mov> <fonts_dir> <ausgang.mp4> [vorschau_ordner]
Umgebung: LABEL=0 ohne "ALL YOU CAN EAT · HAMBURG", TEXT=0 ohne jeden Text (nur Schnee).
- Bild 1:1 aus der Quelle (gleiche Auflösung und Bildrate, keine Farbkorrektur), darüber:
  fallender Schnee mit Tiefe (vorne größer und weicher), oben ein Label "ALL YOU CAN EAT · HAMBURG",
  "HO HO HO!" springt Wort für Wort auf die Stimme (Zeiten aus dem Transkript), beim letzten "HO" ein kleiner Glitzer.
- Ton unverändert kopiert.
"""
import json
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

src, fonts, out = sys.argv[1:4]
prev_dir = sys.argv[4] if len(sys.argv) > 4 else None
SHOW_TEXT = os.environ.get("TEXT", "1") != "0"
SHOW_LABEL = SHOW_TEXT and os.environ.get("LABEL", "1") != "0"
info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "json", src], capture_output=True, text=True, check=True).stdout)["streams"][0]
W, H = info["width"], info["height"]
num, den = map(int, info["r_frame_rate"].split("/"))
FPS = num / den
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
frames = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
N = len(frames)
rng = np.random.default_rng(24)

anton = lambda s: ImageFont.truetype(f"{fonts}/anton-latin-400-normal.ttf", s)
inter = lambda s: ImageFont.truetype(f"{fonts}/inter-latin-800-normal.ttf", s)
RED = (200, 16, 46)
GOLD = (246, 205, 112)

# ---------- Schnee: 3 Ebenen, vor dem ersten Bild schon im Fallen ----------
flakes = []
for layer, (count, rmin, rmax, speed, blur, alpha) in enumerate(((140, 2, 4, 140, 0, 170), (90, 4, 7, 230, 1.2, 200), (26, 8, 14, 360, 3.0, 150))):
    for _ in range(count):
        flakes.append({"x": rng.uniform(0, W), "y": rng.uniform(-H * 0.2, H), "r": rng.uniform(rmin, rmax), "v": speed * rng.uniform(0.8, 1.2),
                       "drift": rng.uniform(-30, 30), "ph": rng.uniform(0, 6.3), "layer": layer, "blur": blur, "a": alpha})

def snow_layer(t):
    layers = [Image.new("RGBA", (W, H), (0, 0, 0, 0)) for _ in range(3)]
    draws = [ImageDraw.Draw(l) for l in layers]
    for fl in flakes:
        y = (fl["y"] + fl["v"] * t) % (H * 1.2) - H * 0.1
        x = (fl["x"] + fl["drift"] * t + 18 * np.sin(fl["ph"] + t * 2.2)) % W
        r = fl["r"]
        draws[fl["layer"]].ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(fl["a"])))
    out_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for l, b in zip(layers, (0, 1.2, 3.0)):
        out_l = Image.alpha_composite(out_l, l.filter(ImageFilter.GaussianBlur(b)) if b else l)
    return out_l

# ---------- Texte ----------
def text_img(txt, font, fill, stroke=0, stroke_fill=None, shadow=True):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    x0, y0, x1, y1 = d.textbbox((0, 0), txt, font=font, stroke_width=stroke)
    pad = 40
    im = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - x0, pad - y0 + 8), txt, font=font, fill=(0, 0, 0, 150), stroke_width=stroke, stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
        dr = ImageDraw.Draw(im)
    dr.text((pad - x0, pad - y0), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def label():
    t1 = text_img("ALL YOU CAN EAT", inter(52), (255, 255, 255), shadow=False)
    t2 = text_img("HAMBURG", inter(34), GOLD, shadow=False)
    w = max(t1.width, t2.width) + 40
    h = t1.height + t2.height - 70
    box = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(box).rounded_rectangle([0, 0, w - 1, h - 1], radius=34, fill=(*RED, 235))
    box.alpha_composite(t1, ((w - t1.width) // 2, -16))
    box.alpha_composite(t2, ((w - t2.width) // 2, t1.height - 66))
    sh = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([30, 38, w + 29, h + 37], radius=34, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(box, (30, 30))
    return sh

LABEL = label()
HO = text_img("HO", anton(210), (255, 255, 255), stroke=6, stroke_fill=RED)
HO_LAST = text_img("HO!", anton(210), (255, 255, 255), stroke=6, stroke_fill=RED)
WORDS = [0.0, 0.28, 0.58]  # "Ho", "ho", "ho" laut Transkript

def ease_back(p, s=1.8):
    p = min(1.0, max(0.0, p)) - 1
    return 1 + p * p * ((s + 1) * p + s)

def paste_scaled(base, im, cx, cy, scale, alpha=1.0):
    if scale <= 0.01 or alpha <= 0.01:
        return
    w, h = max(1, int(im.width * scale)), max(1, int(im.height * scale))
    s = im.resize((w, h), Image.LANCZOS)
    if alpha < 1:
        a = s.getchannel("A").point(lambda v: int(v * alpha))
        s.putalpha(a)
    base.alpha_composite(s, (int(cx - w / 2), int(cy - h / 2)))

def sparkle(base, cx, cy, t0, t):
    k = (t - t0) / 0.35
    if k < 0 or k > 1:
        return
    d = ImageDraw.Draw(base)
    for i in range(14):
        ang = i / 14 * 6.283 + 0.3
        r = 60 + 260 * k
        x, y = cx + np.cos(ang) * r * 1.4, cy + np.sin(ang) * r * 0.7
        s = 10 * (1 - k) + 2
        a = int(255 * (1 - k))
        d.polygon([(x, y - s * 2), (x + s * 0.5, y), (x, y + s * 2), (x - s * 0.5, y)], fill=(*GOLD, a))
        d.polygon([(x - s * 2, y), (x, y + s * 0.5), (x + s * 2, y), (x, y - s * 0.5)], fill=(*GOLD, a))

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", info["r_frame_rate"], "-i", "-", "-i", src,
                        "-map", "0:v:0", "-map", "1:a:0?", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p",
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
cy_ho = int(H * 0.69)  # über dem Pult, unter den Tellern, über der unteren App-Zone
xs = [W * 0.5 - 330, W * 0.5 - 40, W * 0.5 + 255]  # rechts frei für die TikTok-Leiste
for i in range(N):
    t = i / FPS
    base = Image.fromarray(frames[i]).convert("RGBA")
    base = Image.alpha_composite(base, snow_layer(t + 3.0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    la = 1.0  # ab dem ersten Bild lesbar (Hook ohne Ton verständlich)
    if SHOW_LABEL:
        paste_scaled(ov, LABEL, W / 2, int(H * 0.165), 0.92 + 0.08 * ease_back(t / 0.2), la)
    for j, t0 in enumerate(WORDS):
        if SHOW_TEXT and t >= t0:
            p = (t - t0) / 0.16
            paste_scaled(ov, HO_LAST if j == 2 else HO, xs[j], cy_ho, (1.6 - 0.6 * ease_back(p)) * (0.74 if j < 2 else 0.86), min(1.0, p * 2.5))
    if SHOW_TEXT:
        sparkle(ov, xs[2], cy_ho, WORDS[2] + 0.02, t)
    base = Image.alpha_composite(base, ov)
    rgb = base.convert("RGB")
    enc.stdin.write(rgb.tobytes())
    if prev_dir and i in (0, 9, 18, N - 1):
        rgb.resize((W // 3, H // 3)).save(f"{prev_dir}/hook_{i:02d}.jpg", quality=88)
enc.stdin.close()
enc.wait()
print("ok", N, "Bilder", round(FPS, 3), "fps")
