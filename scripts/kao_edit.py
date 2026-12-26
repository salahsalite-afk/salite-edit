"""Restaurant-Video (All you can eat, Hamburg, Weihnachten): Effekte, Einblendungen, Untertitel, Ton.

python scripts/kao_edit.py <haupt.mp4> <hook_original.mov> <clips_ordner> <fonts_ordner> <sfx_ordner> <ausgang.mp4> [vorschau_ordner] [nur_bilder...]

- Bild: Hauptvideo (720x1280, 60 fps) sauber auf 1080x1920 gebracht, ohne Schärfen und ohne Farbänderung.
  Die erste Sekunde (Hook) kommt aus der 1080er Originaldatei, ohne Label.
- Einblendungen: Clips aus dem Drive (iPhone HDR, mit Hable auf SDR gebracht) als große Karten mit Pop.
- Untertitel im Stil des Kanals (CapCut-Look): Poppins 800, weiß mit dunkler Kontur, gesprochenes Wort orange.
- Schnee über allem, im Hook dicht, danach dezent.
- Ton: Original unverändert, Effekte relativ zur Stimme gepegelt, lokale Begrenzung nur auf den Effekten.
"""
import json
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAIN, HOOK, CLIPS, FONTS, SFX, OUT = sys.argv[1:7]
PREV = sys.argv[7] if len(sys.argv) > 7 else None
ONLY = [int(x) for x in sys.argv[8:]]
W, H, FPS = 1080, 1920, 60
HOOK_END = 59  # erster Frame der zweiten Einstellung (Szenenwechsel bei 0,983 s)

# ---------------- Wörter (Whisper medium, geprüft) ----------------
WORDS = [("HO", 0.0), ("HO", 0.40), ("HO!", 0.66),
         ("DAS", 1.08), ("SAGT", 1.24), ("IHR,", 1.50), ("WENN", 1.64), ("IHR", 1.74), ("NACH", 1.90), ("HEILIGABEND", 2.04),
         ("ZU", 2.88), ("UNS", 2.95), ("GEKOMMEN", 3.04), ("SEID.", 3.34),
         ("HOCHWERTIGES", 4.06), ("SUSHI,", 4.44), ("WAS", 4.82), ("VON", 5.02), ("PROFIS", 5.20), ("ZUBEREITET", 5.74), ("WIRD.", 6.30),
         ("QUALITATIVES", 6.92), ("FLEISCH,", 7.30), ("WAS", 7.72), ("TÄGLICH", 7.90), ("FRISCH", 8.34), ("GELIEFERT", 8.68), ("WIRD.", 9.20),
         ("IHR", 9.68), ("SEHT,", 9.70), ("IHR", 10.06), ("KÖNNT", 10.10), ("EUCH", 10.28), ("RUND", 10.46), ("UM", 10.70), ("DIE", 10.88), ("UHR", 11.06),
         ("AN", 11.22), ("UNSEREM", 11.36), ("BUFFET", 11.54), ("BEDIENEN.", 11.94),
         ("KOMMT", 12.54), ("VORBEI", 12.84), ("ZU", 13.16), ("MR.", 13.34), ("KAO", 13.84), ("IN", 14.00), ("DER", 14.10), ("NESS 1.", 14.26)]
GROUPS = [(0, 3), (3, 6), (6, 9), (9, 10), (10, 12), (12, 14), (14, 15), (15, 16), (16, 19), (19, 21), (21, 22), (22, 23), (23, 25), (25, 27), (27, 28),
          (28, 30), (30, 33), (33, 37), (37, 40), (40, 41), (41, 43), (43, 46), (46, 49)]
GROUP_END = {2: 0.95, 4: 2.88, 5: 3.62, 13: 9.2, 14: 9.5, 22: 14.9}  # sonst bis zum nächsten Block
CAP_Y = int(H * 0.705)  # wie im Kanal (70 % Bildhöhe)

# ---------------- Einblendungen ----------------
# (start, ende, datei, quelle_start, crop_y0 im 2160x3840 Bild, art)
CARDS = [
    (4.40, 5.20, "sushi.jpg", 0.0, None, "pop"),
    (5.20, 6.45, "sushi.mov", 0.0, 960, "swap"),
    (7.28, 8.32, "wagyu1.mov", 1.45, 400, "pop"),
    (8.32, 9.42, "fleisch2.mov", 0.30, 290, "swap"),
    (10.04, 11.30, "selbst.mov", 0.40, 100, "pop"),
    (12.54, 13.34, "fleisch1.mov", 0.50, 0, "pop"),
]
CW, CH = 994, 1325  # 92 % Breite, 3:4
CY = 940
# Zoomsprünge: (start, ende, faktor, fokus_y)
ZOOMS = [(0.66, 0.983, 1.10, 0.33), (2.04, 3.70, 1.12, 0.33), (4.06, 4.40, 1.10, 0.33), (6.92, 7.28, 1.10, 0.33), (9.68, 10.04, 1.10, 0.33),
         (11.54, 12.483, 1.12, 0.33), (13.34, 15.0, 1.10, 0.33)]
TAKES = [0.0, 0.983, 3.70, 6.583, 9.533, 12.483]  # harte Schnitte im Hauptvideo
CHIP_T = 13.34  # Standort-Karte poppt auf "Mr."
ADDR_T = 14.26  # kurzer Puls auf "Neß 1"
SNOW_FADE = (0.983, 2.8)  # Schnee nur im Hook, im zweiten Take ausblenden

# ---------------- Ton ----------------
# (datei, zeit, dB unter Stimme)
SOUNDS = [("sleigh.wav", 0.0, 17), ("chime.wav", 2.04, 19), ("pop.wav", 4.40, 13), ("sparkle.wav", 4.43, 21),
          ("click.wav", 5.20, 14), ("pop.wav", 7.28, 13), ("sizzle.wav", 7.30, 17), ("click.wav", 8.32, 14),
          ("pop.wav", 10.04, 13), ("swoosh.wav", 11.47, 22), ("pop.wav", 12.54, 13), ("ding.wav", 13.34, 15), ("click.wav", 14.26, 17)]

probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "json", MAIN], capture_output=True, text=True, check=True).stdout)
N = int(probe["streams"][0]["nb_read_frames"])

# ---------------- Hilfen ----------------
def ease_out_back(p, s=1.6):
    p = min(1.0, max(0.0, p)) - 1
    return 1 + p * p * ((s + 1) * p + s)


def ease_out_cubic(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def rounded_mask(w, h, r):
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius=r, fill=255)
    return m


HDR = "zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=rgb24"


def load_card(c):
    t0, t1, name, s0, y0, _ = c
    n = int(round((t1 - t0) * FPS)) + 2
    path = f"{CLIPS}/{name}"
    if name.endswith(".jpg"):
        im = Image.open(path).convert("RGB")
        w, h = im.size
        ch = int(w * 4 / 3)
        im = im.crop((0, (h - ch) // 2, w, (h - ch) // 2 + ch))
        frames = []
        for i in range(n):
            z = 1.0 + 0.06 * i / n  # langsames Hineinfahren
            cw, chh = w / z, ch / z
            box = ((w - cw) / 2, (ch - chh) / 2, (w + cw) / 2, (ch + chh) / 2)
            frames.append(np.asarray(im.resize((CW, CH), Image.LANCZOS, box=box)))
        return frames
    vf = f"{HDR},crop=2160:2880:0:{y0},scale={CW}:{CH}:flags=lanczos,fps={FPS}"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(s0), "-i", path, "-t", f"{(t1 - t0) + 0.1:.3f}", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    arr = np.frombuffer(raw, np.uint8).reshape(-1, CH, CW, 3)
    return [arr[min(i, len(arr) - 1)] for i in range(n)]


print("lade Einblendungen ...", flush=True)
CARD_FRAMES = [load_card(c) for c in CARDS]
MASK = rounded_mask(CW, CH, 42)
BORDER = 8
FRAME_BG = Image.new("RGBA", (CW + 2 * BORDER, CH + 2 * BORDER), (0, 0, 0, 0))
ImageDraw.Draw(FRAME_BG).rounded_rectangle([0, 0, CW + 2 * BORDER - 1, CH + 2 * BORDER - 1], radius=48, fill=(255, 255, 255, 255))
SH_PAD = 60
SHADOW = Image.new("RGBA", (CW + 2 * BORDER + 2 * SH_PAD, CH + 2 * BORDER + 2 * SH_PAD), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).rounded_rectangle([SH_PAD, SH_PAD + 14, SH_PAD + CW + 2 * BORDER, SH_PAD + 14 + CH + 2 * BORDER], radius=48, fill=(0, 0, 0, 150))
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(26))


def card_image(frame):
    im = SHADOW.copy()
    im.alpha_composite(FRAME_BG, (SH_PAD, SH_PAD))
    c = Image.fromarray(frame).convert("RGBA")
    c.putalpha(MASK)
    im.alpha_composite(c, (SH_PAD + BORDER, SH_PAD + BORDER))
    return im


# ---------------- Untertitel ----------------
FONT = ImageFont.truetype(f"{FONTS}/poppins800.ttf", 60)
ORANGE_TOP, ORANGE_BOT = np.array([255, 196, 40]), np.array([255, 120, 0])


def caption_image(words, active):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    sp = d.textlength(" ", font=FONT)
    widths = [d.textlength(w, font=FONT) for w in words]
    total = sum(widths) + sp * (len(words) - 1)
    asc, desc = FONT.getmetrics()
    pad = 30
    im = Image.new("RGBA", (int(total) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    # weicher dunkler Schatten
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    x = pad
    for w, wd in zip(words, widths):
        ds.text((x, pad + 4), w, font=FONT, fill=(0, 0, 0, 160), stroke_width=6, stroke_fill=(0, 0, 0, 160))
        x += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
    dr = ImageDraw.Draw(im)
    x = pad
    for i, (w, wd) in enumerate(zip(words, widths)):
        if i == active:
            # orange Verlauf von oben nach unten
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).text((x, pad), w, font=FONT, fill=255)
            grad = np.zeros((im.size[1], im.size[0], 4), np.uint8)
            k = np.clip((np.arange(im.size[1]) - pad - asc * 0.25) / (asc * 0.8), 0, 1)[:, None]
            grad[..., :3] = (ORANGE_TOP * (1 - k) + ORANGE_BOT * k)[:, None, :].astype(np.uint8)
            grad[..., 3] = 255
            dr.text((x, pad), w, font=FONT, fill=(0, 0, 0, 0), stroke_width=4, stroke_fill=(24, 18, 14, 255))
            g = Image.fromarray(grad)
            g.putalpha(m)
            im.alpha_composite(g)
        else:
            dr.text((x, pad), w, font=FONT, fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(24, 18, 14, 255))
        x += wd + sp
    return im


CAPS = {}
for gi, (a, b) in enumerate(GROUPS):
    ws = [w for w, _ in WORDS[a:b]]
    CAPS[gi] = [caption_image(ws, k) for k in range(len(ws))]


def caption_state(t):
    for gi, (a, b) in enumerate(GROUPS):
        start = WORDS[a][1]
        end = GROUP_END.get(gi, WORDS[GROUPS[gi + 1][0]][1] if gi + 1 < len(GROUPS) else 99)
        if start <= t < end:
            k = max(i for i in range(b - a) if WORDS[a + i][1] <= t)
            return gi, k, t - start
    return None


# ---------------- Standort-Karte ----------------
def chip(K=1.3):
    f1 = ImageFont.truetype(f"{FONTS}/poppins800.ttf", int(66 * K))
    f2 = ImageFont.truetype(f"{FONTS}/inter600.ttf", int(44 * K))
    l1, l2 = "Mr. Kao", "Neß 1, Hamburg"
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = max(d.textlength(l1, font=f1), d.textlength(l2, font=f2))
    w, h = int(tw + 200 * K), int(196 * K)
    P = 50
    im = Image.new("RGBA", (w + 2 * P, h + 2 * P), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([P, P + 14, P + w, P + 14 + h], radius=int(44 * K), fill=(0, 0, 0, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([P, P, P + w, P + h], radius=int(44 * K), fill=(255, 255, 255, 255))
    # Standort-Nadel in TikTok-Rot
    cx, cy, r = P + 82 * K, P + h / 2 - 14 * K, 34 * K
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(254, 44, 85))
    dr.polygon([(cx - r * 0.86, cy + r * 0.5), (cx + r * 0.86, cy + r * 0.5), (cx, cy + r * 1.9)], fill=(254, 44, 85))
    dr.ellipse([cx - 13 * K, cy - 13 * K, cx + 13 * K, cy + 13 * K], fill=(255, 255, 255))
    dr.text((P + 158 * K, P + 22 * K), l1, font=f1, fill=(22, 24, 35))
    dr.text((P + 160 * K, P + 112 * K), l2, font=f2, fill=(92, 96, 110))
    return im


CHIP = chip()

# ---------------- Schnee ----------------
rng = np.random.default_rng(24)
SPRITES = {}


def sprite(r, blur, a):
    key = (r, blur, a)
    if key not in SPRITES:
        s = int(r * 2 + blur * 4 + 4)
        im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=(255, 255, 255, a))
        SPRITES[key] = im.filter(ImageFilter.GaussianBlur(blur)) if blur else im
    return SPRITES[key]


FLAKES = []
for layer, (count, rmin, rmax, speed, blur, alpha) in enumerate(((150, 2, 4, 140, 0, 170), (90, 4, 7, 230, 1, 200), (24, 8, 13, 360, 3, 150))):
    for _ in range(count):
        FLAKES.append((rng.uniform(0, W), rng.uniform(0, H * 1.2), int(rng.integers(rmin, rmax + 1)), speed * rng.uniform(0.8, 1.2), rng.uniform(-30, 30), rng.uniform(0, 6.3), blur, alpha, rng.uniform()))


def draw_snow(base, t, fade):
    for x0, y0, r, v, drift, ph, blur, a, keep in FLAKES:
        a = int(a * fade / 12) * 12
        if a <= 0:
            continue
        y = (y0 + v * (t + 3.0)) % (H * 1.2) - H * 0.1
        x = (x0 + drift * t + 18 * np.sin(ph + t * 2.2)) % W
        s = sprite(r, blur, a)
        base.alpha_composite(s, (int(x - s.width / 2), int(y - s.height / 2)))


# ---------------- Bild für Bild ----------------
def zoom_at(t):
    # leichtes Hineinfahren in jedem Take, darauf schnelle Zoomsprünge auf betonte Wörter
    ts = max(x for x in TAKES if x <= t)
    te = min([x for x in TAKES if x > t] + [15.0])
    drift = 1.0 + 0.035 * (t - ts) / (te - ts)
    for t0, t1, z, fy in ZOOMS:
        if t0 <= t < t1:
            return drift * (1 + (z - 1) * ease_out_cubic((t - t0) / 0.09)), fy
    return drift, 0.33


def apply_zoom(im, z, fy):
    if z == 1.0:
        return im
    cw, ch = W / z, H / z
    x0 = (W - cw) / 2
    y0 = min(max(fy * H - ch * fy, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def active_card(t):
    for i, c in enumerate(CARDS):
        if c[0] <= t < c[1]:
            return i
    return None


hook_raw = subprocess.run(["ffmpeg", "-v", "error", "-i", HOOK, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
HOOKF = np.frombuffer(hook_raw, np.uint8).reshape(-1, H, W, 3)

dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", MAIN, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = None
if not ONLY:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                            "-movflags", "+faststart", OUT + ".video.mp4"], stdin=subprocess.PIPE)
FB = W * H * 3
for i in range(N):
    buf = dec.stdout.read(FB)
    if len(buf) < FB:
        break
    t = i / FPS
    if ONLY and i not in ONLY:
        continue
    src = HOOKF[min(len(HOOKF) - 1, int(t * 30))] if i < HOOK_END else np.frombuffer(buf, np.uint8).reshape(H, W, 3)
    base = Image.fromarray(src)
    z, fy = zoom_at(t)
    base = apply_zoom(base, z, fy).convert("RGBA")

    ci = active_card(t)
    if ci is not None:
        c = CARDS[ci]
        rel = t - c[0]
        # Hintergrund abdunkeln (schnell rein)
        dim = 0.5 + 0.5 * (1 - ease_out_cubic(rel / 0.1)) if c[5] == "pop" else 0.5
        arr = np.asarray(base).astype(np.float32)
        arr[..., :3] *= dim
        base = Image.fromarray(arr.astype(np.uint8), "RGBA")
        fr = CARD_FRAMES[ci][min(int(rel * FPS), len(CARD_FRAMES[ci]) - 1)]
        img = card_image(fr)
        if c[5] == "pop":
            s = 0.55 + 0.45 * ease_out_back(rel / 0.2)
            rot = -5 * (1 - ease_out_cubic(rel / 0.2))
            alpha = min(1.0, rel / 0.06)
        else:
            s = 0.9 + 0.1 * ease_out_back(rel / 0.16)
            rot = 0
            alpha = 1.0
        # kurzes Verkleinern am Ende, wenn danach wieder der Sprecher kommt
        nxt = CARDS[ci + 1][0] if ci + 1 < len(CARDS) else 99
        if abs(nxt - c[1]) > 0.02 and c[1] - t < 0.08:
            k = (c[1] - t) / 0.08
            s *= 0.9 + 0.1 * k
            alpha *= k
        if s != 1 or rot:
            img = img.resize((int(img.width * s), int(img.height * s)), Image.BICUBIC)
            if rot:
                img = img.rotate(rot, Image.BICUBIC, expand=True)
        if alpha < 1:
            img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
        base.alpha_composite(img, (int(W / 2 - img.width / 2), int(CY - img.height / 2)))

    if t < SNOW_FADE[1]:
        draw_snow(base, t, 1.0 if t < SNOW_FADE[0] else 1 - ease_out_cubic((t - SNOW_FADE[0]) / (SNOW_FADE[1] - SNOW_FADE[0])))

    if t >= CHIP_T:
        rel = t - CHIP_T
        s = 0.4 + 0.6 * ease_out_back(rel / 0.22, 2.0)
        if t >= ADDR_T:  # kleiner Puls, wenn die Adresse gesagt wird
            s *= 1 + 0.07 * np.sin(np.pi * min(1.0, (t - ADDR_T) / 0.22))
        rot = -6 * (1 - ease_out_cubic(rel / 0.22))
        im = CHIP.resize((int(CHIP.width * s), int(CHIP.height * s)), Image.BICUBIC) if s != 1 else CHIP
        if rot:
            im = im.rotate(rot, Image.BICUBIC, expand=True)
        if rel < 0.06:
            im = im.copy()
            im.putalpha(im.getchannel("A").point(lambda v: int(v * rel / 0.06)))
        base.alpha_composite(im, (int(W / 2 - im.width / 2), int(1105 - im.height / 2)))

    cs = caption_state(t)
    if cs:
        gi, k, rel = cs
        im = CAPS[gi][k]
        s = 0.86 + 0.14 * ease_out_back(rel / 0.1)
        if s != 1:
            im = im.resize((int(im.width * s), int(im.height * s)), Image.BICUBIC)
        base.alpha_composite(im, (int(W / 2 - im.width / 2), int(CAP_Y - im.height / 2)))

    rgb = base.convert("RGB")
    if enc:
        enc.stdin.write(rgb.tobytes())
    if PREV and (ONLY or i % 120 == 0):
        rgb.resize((W // 2, H // 2), Image.LANCZOS).save(f"{PREV}/f_{i:04d}.jpg", quality=90)
    if i % 120 == 0:
        print("Bild", i, "/", N, flush=True)
dec.stdout.close()
dec.wait()
if not enc:
    sys.exit(0)
enc.stdin.close()
enc.wait()

# ---------------- Ton ----------------
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", MAIN, "-map", "0:a:0", "-ar", "48000", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
voice = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
mono = voice.mean(1)
win = int(0.4 * 48000)
rms = np.array([np.sqrt(np.mean(mono[j:j + win] ** 2)) for j in range(0, len(mono) - win, win // 2)])
ref = np.percentile(rms[rms > 1e-4], 70)
mix = voice.copy()
for name, at, db in SOUNDS:
    x, sr = sf.read(f"{SFX}/{name}", dtype="float32")
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    w50 = int(0.05 * sr)
    peak = max(np.sqrt(np.mean(x[j:j + w50, 0] ** 2)) for j in range(0, max(1, len(x) - w50), w50 // 2))
    g = ref * 10 ** (-db / 20) / (peak + 1e-9)
    n = int(at * 48000)
    m = min(len(x), len(mix) - n)
    mix[n:n + m] += x[:m] * g
lim = np.maximum(np.abs(voice), 0.99)
mix = np.clip(mix, -lim, lim)
sf.write(OUT + ".audio.wav", mix, 48000, subtype="FLOAT")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".video.mp4", "-i", OUT + ".audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", OUT], check=True)
print("fertig", OUT, "Stimme p70", round(20 * np.log10(ref), 1), "dBFS")
