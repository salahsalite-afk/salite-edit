"""Info-Video "So isst man Claypot richtig": Titel mit Spannung, Bild-Einblendungen mit Info-Labels, Untertitel beige/weiß.

python scripts/claypot_edit.py <haupt.mp4> <bilder_ordner> <fonts_ordner> <sfx_ordner> <ausgang.mp4> [vorschau_ordner] [nur_bilder...]
Bilder im Ordner: b1.jpg (drei Claypots), b2.jpg (Spareribs), b3.jpg (Ei und Wurst), b4.jpg (Pak Choi mit Deckel), b5.jpg (Gemüsebrühe).
Umgebung: LOC_NAME, LOC_ADDR (Standort-Karte), CAP_ADDR, CAP_NAME (Untertitel der letzten Wörter).
- Bild: 720p-Export sauber auf 1080x1920 (Lanczos, kein Schärfen, keine Farbänderung), 60 fps wie die Quelle.
- Ton: Original unverändert, Effekte relativ zur Stimme gepegelt, lokale Begrenzung nur auf den Effekten.
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MAIN, IMGS, FONTS, SFX, OUT = sys.argv[1:6]
PREV = sys.argv[6] if len(sys.argv) > 6 else None
ONLY = [int(x) for x in sys.argv[7:]]
W, H, FPS = 1080, 1920, 60
LOC_NAME = os.environ.get("LOC_NAME", "Mauzi Mami Dumpling")
LOC_ADDR = os.environ.get("LOC_ADDR", "Lange Reihe 2, Hamburg")

TAKES = [0.0, 2.133, 6.133, 9.467, 13.283]
END = 17.02

# ---------------- Titel (Hook) ----------------
TITLE = ["Hör auf, Claypot so zu essen!"]  # kompakte Überschrift im TikTok-Textstil (weißer Kasten), nicht gesprochen
TITLE_OUT = 2.86  # raus, bevor die erste Karte kommt
TITLE_Y = int(os.environ.get("TITLE_Y", "310"))

# ---------------- Untertitel ----------------
G = [
    [("SO", 0.0), ("ISST", 0.14), ("MAN", 0.40)],
    [("CLAYPOT,", 0.66)],
    [("RICHTIG.", 1.72)],
    [("VIELE", 2.22), ("KENNEN", 2.40), ("UNSER", 2.70)],
    [("PROTEINREICHES", 2.96)],
    [("CLAYPOT", 3.90), ("MIT", 4.40), ("EI,", 4.64)],
    [("FLEISCH", 5.08), ("UND", 5.34), ("GEMÜSE.", 5.74)],
    [("NATÜRLICH", 6.72), ("GIBT", 7.10), ("ES", 7.30)],
    [("AUCH", 7.44), ("EINE", 7.60), ("GESUNDE", 7.96)],
    [("GEMÜSEBRÜHE", 8.32), ("DAZU.", 8.92)],
    [("DU", 9.48), ("MUSST", 9.54), ("DIE", 9.72)],
    [("SPEZIALSOSSE", 9.94)],
    [("DAZUGEBEN", 10.60)],
    [("UND", 11.18), ("ALLES", 11.46), ("EINMAL", 11.72)],
    [("GRÜNDLICH", 11.98), ("UMRÜHREN.", 12.54)],
    [("TESTE", 13.34), ("DAS", 13.54), ("GANZE", 13.74)],
    [("SELBER", 14.00), ("AUS,", 14.36)],
]
G += [[("LANGE", 14.82), ("REIHE", 15.15), ("2,", 15.50)], [("BEIM", 15.68), ("MAUZI", 15.90)], [("IN", 16.40), ("HAMBURG.", 16.60)]]
G_END = {2: 2.133, 6: 6.4, 9: 9.35, 14: 13.15, len(G) - 1: END}
CAP_Y = int(os.environ.get("CAP_Y", "1430"))  # Kunde: einen Tick tiefer als im Kanal-Video
BEIGE_TOP, BEIGE_BOT = np.array([247, 232, 203]), np.array([214, 181, 134])

# ---------------- Einblendungen ----------------
# (start, ende, bild, art, crop_box im Original oder None für mittig 3:4)
CARDS = [
    (2.96, 3.90, "b1.jpg", "pop", None),
    (3.90, 4.62, "b2.jpg", "swap", None),
    (4.62, 6.13, "b3.jpg", "swap", (80, 0, 1116, 1381)),
    (7.96, 9.42, "b5.jpg", "pop", None),
    (13.34, 14.72, "b4.jpg", "pop", None),
]
CW, CH, CY = 994, 1325, 940
# Info-Labels auf Karte 3 (Zeit, Text, Spitze im Original x, y)
LABELS = [(4.70, "EI", (720, 600)), (5.10, "FLEISCH", (560, 930)), (5.76, "GEMÜSE", (190, 790))]
LABEL_CARD = 2

# Zoom: (start, ende, faktor, fokus_x, fokus_y)
ZOOMS = [(6.72, 7.96, 1.10, 0.5, 0.30), (9.94, 10.60, 1.10, 0.5, 0.30), (10.60, 13.283, 1.22, 0.54, 0.70),
         (14.72, 15.60, 1.10, 0.5, 0.30), (15.60, END + 1, 1.14, 0.5, 0.30)]
LOC_T = 14.82  # Karte poppt, wenn er die Adresse sagt
NAME_T = 15.90  # kleiner Puls auf "Mauzi"

# Ton: (datei, zeit, dB unter Stimme)
SOUNDS = [("suspense_long.wav", 0.0, 13), ("swoosh.wav", 0.0, 19), ("boom.wav", 2.133, 11), ("swoosh.wav", 2.80, 19),
          ("pop.wav", 2.96, 13), ("sizzle.wav", 3.00, 21), ("click.wav", 3.90, 14), ("click.wav", 4.62, 15),
          ("pluck1.wav", 4.70, 15), ("pluck2.wav", 5.10, 15), ("pluck3.wav", 5.76, 15), ("pop.wav", 7.96, 13), ("bubbles.wav", 8.02, 16),
          ("swoosh.wav", 9.90, 21), ("swoosh.wav", 10.56, 20), ("drip.wav", 11.05, 15), ("pop.wav", 13.34, 13), ("sparkle.wav", 13.37, 21), ("ding.wav", 14.82, 15), ("click.wav", 15.90, 17)]

N = int(json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries", "stream=nb_read_frames", "-of", "json", MAIN],
                                  capture_output=True, text=True, check=True).stdout)["streams"][0]["nb_read_frames"])


def ease_out_back(p, s=1.6):
    p = min(1.0, max(0.0, p)) - 1
    return 1 + p * p * ((s + 1) * p + s)


def ease_out_cubic(p):
    p = min(1.0, max(0.0, p))
    return 1 - (1 - p) ** 3


def with_alpha(im, a):
    if a >= 1:
        return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a))))
    return im


def paste_center(base, im, cx, cy, s=1.0, rot=0.0, a=1.0):
    if s != 1:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot:
        im = im.rotate(rot, Image.BICUBIC, expand=True)
    im = with_alpha(im, a)
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


# ---------------- Karten ----------------
CARD_SRC = []
for c in CARDS:
    im = Image.open(f"{IMGS}/{c[2]}").convert("RGB")
    w, h = im.size
    if c[4]:
        box = c[4]
    elif w / h > 0.75:
        cw = int(h * 0.75)
        box = ((w - cw) // 2, 0, (w - cw) // 2 + cw, h)
    else:
        ch = int(w / 0.75)
        box = (0, (h - ch) // 2, w, (h - ch) // 2 + ch)
    CARD_SRC.append((im, box))


def card_frame(ci, rel):
    im, (x0, y0, x1, y1) = CARD_SRC[ci]
    z = 1.0 + 0.06 * rel / (CARDS[ci][1] - CARDS[ci][0])  # langsames Hineinfahren
    cw, ch = (x1 - x0) / z, (y1 - y0) / z
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return im.resize((CW, CH), Image.LANCZOS, box=(cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)), z


MASK = Image.new("L", (CW, CH), 0)
ImageDraw.Draw(MASK).rounded_rectangle([0, 0, CW - 1, CH - 1], radius=42, fill=255)
B, SP = 8, 60
FRAME_BG = Image.new("RGBA", (CW + 2 * B, CH + 2 * B), (0, 0, 0, 0))
ImageDraw.Draw(FRAME_BG).rounded_rectangle([0, 0, CW + 2 * B - 1, CH + 2 * B - 1], radius=48, fill=(255, 255, 255, 255))
SHADOW = Image.new("RGBA", (CW + 2 * B + 2 * SP, CH + 2 * B + 2 * SP), (0, 0, 0, 0))
ImageDraw.Draw(SHADOW).rounded_rectangle([SP, SP + 14, SP + CW + 2 * B, SP + 14 + CH + 2 * B], radius=48, fill=(0, 0, 0, 150))
SHADOW = SHADOW.filter(ImageFilter.GaussianBlur(26))

LFONT = ImageFont.truetype(f"{FONTS}/poppins800.ttf", 54)


def label_img(txt):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = d.textlength(txt, font=LFONT)
    w, h = int(tw + 70), 90
    P = 24
    im = Image.new("RGBA", (w + 2 * P, h + 26 + 2 * P), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([P, P + 8, P + w, P + 8 + h], radius=h // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([P, P, P + w, P + h], radius=h // 2, fill=(255, 255, 255, 255))
    cx = P + w / 2
    dr.polygon([(cx - 16, P + h - 2), (cx + 16, P + h - 2), (cx, P + h + 22)], fill=(255, 255, 255, 255))
    dr.ellipse([P + 22, P + h / 2 - 9, P + 40, P + h / 2 + 9], fill=(214, 181, 134))
    dr.text((P + 52, P + (h - 68) / 2 - 4), txt, font=LFONT, fill=(30, 26, 22))
    return im, (cx, P + h + 22)  # Bild und Lage der Spitze


LABEL_IMGS = [label_img(t) for _, t, _ in LABELS]


def card_image(ci, rel, t):
    fr, z = card_frame(ci, rel)
    c = fr.convert("RGBA")
    if ci == LABEL_CARD:
        x0, y0, x1, y1 = CARD_SRC[ci][1]
        sx = CW / (x1 - x0) * z
        for (lt, _, (px, py)), (lim, (tx, ty)) in zip(LABELS, LABEL_IMGS):
            if t < lt:
                continue
            cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
            qx = CW / 2 + (px - cxm) * sx
            qy = CH / 2 + (py - cym) * sx
            p = (t - lt) / 0.16
            s = 0.4 + 0.6 * ease_out_back(p, 2.0)
            li = lim.resize((max(1, int(lim.width * s)), max(1, int(lim.height * s))), Image.BICUBIC) if s != 1 else lim
            li = with_alpha(li, min(1.0, p * 3))
            ox = qx - tx * s
            oy = qy - ty * s
            ox = min(max(ox, -20), CW - li.width + 20)
            c.alpha_composite(li, (int(ox), int(oy)))
    c.putalpha(MASK)
    im = SHADOW.copy()
    im.alpha_composite(FRAME_BG, (SP, SP))
    im.alpha_composite(c, (SP + B, SP + B))
    return im


# ---------------- Schrift ----------------
def word_row(words, active, font, stroke, gap=None):
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    sp = gap if gap is not None else d.textlength(" ", font=font)
    widths = [d.textlength(w, font=font) for w in words]
    total = sum(widths) + sp * (len(words) - 1)
    asc, desc = font.getmetrics()
    pad = 34
    im = Image.new("RGBA", (int(total) + 2 * pad, asc + desc + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sh)
    x = pad
    for w, wd in zip(words, widths):
        ds.text((x, pad + 5), w, font=font, fill=(0, 0, 0, 160), stroke_width=stroke + 2, stroke_fill=(0, 0, 0, 160))
        x += wd + sp
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    dr = ImageDraw.Draw(im)
    x = pad
    for i, (w, wd) in enumerate(zip(words, widths)):
        if i == active:
            m = Image.new("L", im.size, 0)
            ImageDraw.Draw(m).text((x, pad), w, font=font, fill=255)
            grad = np.zeros((im.size[1], im.size[0], 4), np.uint8)
            k = np.clip((np.arange(im.size[1]) - pad - asc * 0.25) / (asc * 0.8), 0, 1)[:, None]
            grad[..., :3] = (BEIGE_TOP * (1 - k) + BEIGE_BOT * k)[:, None, :].astype(np.uint8)
            grad[..., 3] = 255
            dr.text((x, pad), w, font=font, fill=(0, 0, 0, 0), stroke_width=stroke, stroke_fill=(30, 22, 16, 255))
            g = Image.fromarray(grad)
            g.putalpha(m)
            im.alpha_composite(g)
        else:
            dr.text((x, pad), w, font=font, fill=(255, 255, 255, 255), stroke_width=stroke, stroke_fill=(30, 22, 16, 255))
        x += wd + sp
    return im


CFONT = ImageFont.truetype(f"{FONTS}/poppins800.ttf", 60)
CAPS = [[word_row([w for w, _ in g], k, CFONT, 4) for k in range(len(g))] for g in G]
TFONT = ImageFont.truetype(f"{FONTS}/poppins800.ttf", 50)


def title_image():
    # jede Zeile in einem eigenen weißen, abgerundeten Kasten, Kästen berühren sich (wie TikTok-Text mit Hintergrund)
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    asc, desc = TFONT.getmetrics()
    lh, px, py = asc + desc, 26, 10
    widths = [d.textlength(l, font=TFONT) for l in TITLE]
    w = int(max(widths) + 2 * px) + 40
    h = len(TITLE) * (lh + 2 * py) + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dr, ds = ImageDraw.Draw(im), ImageDraw.Draw(sh)
    for i, (l, lw) in enumerate(zip(TITLE, widths)):
        x0 = (w - lw) / 2 - px
        y0 = 20 + i * (lh + 2 * py)
        ds.rounded_rectangle([x0, y0 + 6, x0 + lw + 2 * px, y0 + lh + 2 * py + 6], radius=18, fill=(0, 0, 0, 70))
        dr.rounded_rectangle([x0, y0, x0 + lw + 2 * px, y0 + lh + 2 * py + 1], radius=18, fill=(255, 255, 255, 255))
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    out.alpha_composite(im)
    dr = ImageDraw.Draw(out)
    for i, (l, lw) in enumerate(zip(TITLE, widths)):
        x, y = (w - lw) / 2, 20 + i * (lh + 2 * py) + py - 2
        if l.endswith("!"):  # Ausrufezeichen in Rot
            dr.text((x, y), l[:-1], font=TFONT, fill=(22, 22, 22))
            dr.text((x + d.textlength(l[:-1], font=TFONT), y), "!", font=TFONT, fill=(230, 30, 45))
        else:
            dr.text((x, y), l, font=TFONT, fill=(22, 22, 22))
    return out


TITLE_IMG = title_image()


def caption_state(t):
    for gi, g in enumerate(G):
        start = g[0][1]
        end = G_END.get(gi, G[gi + 1][0][1] if gi + 1 < len(G) else END)
        if start <= t < end:
            k = max(i for i in range(len(g)) if g[i][1] <= t)
            return gi, k, t - start
    return None


# ---------------- Standort-Karte ----------------
def loc_card(K=1.3):
    f1 = ImageFont.truetype(f"{FONTS}/poppins800.ttf", int(66 * K))
    f2 = ImageFont.truetype(f"{FONTS}/inter600.ttf", int(44 * K))
    d = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    tw = max(d.textlength(LOC_NAME, font=f1), d.textlength(LOC_ADDR, font=f2))
    w, h = int(tw + 200 * K), int(196 * K)
    P = 50
    im = Image.new("RGBA", (w + 2 * P, h + 2 * P), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([P, P + 14, P + w, P + 14 + h], radius=int(44 * K), fill=(0, 0, 0, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle([P, P, P + w, P + h], radius=int(44 * K), fill=(255, 255, 255, 255))
    cx, cy, r = P + 82 * K, P + h / 2 - 14 * K, 34 * K
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(254, 44, 85))
    dr.polygon([(cx - r * 0.86, cy + r * 0.5), (cx + r * 0.86, cy + r * 0.5), (cx, cy + r * 1.9)], fill=(254, 44, 85))
    dr.ellipse([cx - 13 * K, cy - 13 * K, cx + 13 * K, cy + 13 * K], fill=(255, 255, 255))
    dr.text((P + 158 * K, P + 22 * K), LOC_NAME, font=f1, fill=(22, 24, 35))
    dr.text((P + 160 * K, P + 112 * K), LOC_ADDR, font=f2, fill=(92, 96, 110))
    return im


LOC = loc_card()
if LOC.width > 1040:
    LOC = loc_card(1.3 * 1040 / LOC.width)


# ---------------- Kamera ----------------
def zoom_at(t):
    ts = max(x for x in TAKES if x <= t)
    te = min([x for x in TAKES if x > t] + [END])
    drift = 1.0 + 0.035 * (t - ts) / (te - ts)
    for t0, t1, z, fx, fy in ZOOMS:
        if t0 <= t < t1:
            return drift * (1 + (z - 1) * ease_out_cubic((t - t0) / 0.1)), fx, fy
    return drift, 0.5, 0.30


def apply_zoom(im, z, fx, fy):
    if z == 1.0:
        return im
    cw, ch = W / z, H / z
    x0 = min(max(fx * W - cw / 2, 0), W - cw)
    y0 = min(max(fy * H - ch * fy, 0), H - ch) if fy < 0.5 else min(max(fy * H - ch / 2, 0), H - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))


def active_card(t):
    for i, c in enumerate(CARDS):
        if c[0] <= t < c[1]:
            return i
    return None


AUDIO_ONLY = os.environ.get("AUDIO_ONLY") == "1" and os.path.exists(OUT + ".video.mp4")  # nur Ton neu mischen
if AUDIO_ONLY:
    N = 0
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", MAIN, "-vf", f"scale={W}:{H}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = None
if not ONLY and not AUDIO_ONLY:
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                            "-colorspace", "bt709", "-movflags", "+faststart", OUT + ".video.mp4"], stdin=subprocess.PIPE)
FB = W * H * 3
for i in range(N):
    buf = dec.stdout.read(FB)
    if len(buf) < FB:
        break
    t = i / FPS
    if ONLY and i not in ONLY:
        continue
    base = Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 3))
    z, fx, fy = zoom_at(t)
    base = apply_zoom(base, z, fx, fy).convert("RGBA")


    ci = active_card(t)
    if ci is not None:
        c = CARDS[ci]
        rel = t - c[0]
        dim = 0.5 + 0.5 * (1 - ease_out_cubic(rel / 0.1)) if c[3] == "pop" else 0.5
        arr = np.asarray(base).astype(np.float32)
        arr[..., :3] *= dim
        base = Image.fromarray(arr.astype(np.uint8), "RGBA")
        img = card_image(ci, rel, t)
        if c[3] == "pop":
            s, rot, a = 0.55 + 0.45 * ease_out_back(rel / 0.2), -5 * (1 - ease_out_cubic(rel / 0.2)), min(1.0, rel / 0.06)
        else:
            s, rot, a = 0.9 + 0.1 * ease_out_back(rel / 0.16), 0, 1.0
        nxt = CARDS[ci + 1][0] if ci + 1 < len(CARDS) else 99
        if abs(nxt - c[1]) > 0.02 and c[1] - t < 0.08:
            k = (c[1] - t) / 0.08
            s *= 0.9 + 0.1 * k
            a *= k
        paste_center(base, img, W / 2, CY, s, rot, a)

    if t < TITLE_OUT + 0.12:
        tim = TITLE_IMG
        if t < TITLE_OUT:
            paste_center(base, tim, W / 2, TITLE_Y, 0.8 + 0.2 * ease_out_back(t / 0.18, 1.4), 0, min(1.0, 0.5 + t / 0.06))
        else:
            p = (t - TITLE_OUT) / 0.12
            paste_center(base, tim, W / 2, TITLE_Y, 1 - 0.15 * p, 0, 1 - p)

    if t >= LOC_T:
        rel = t - LOC_T
        s = 0.4 + 0.6 * ease_out_back(rel / 0.22, 2.0)
        if t >= NAME_T:
            s *= 1 + 0.07 * np.sin(np.pi * min(1.0, (t - NAME_T) / 0.22))
        paste_center(base, LOC, W / 2, 1105, s, -6 * (1 - ease_out_cubic(rel / 0.22)), min(1.0, rel / 0.06))

    cs = caption_state(t)
    if cs:
        gi, k, rel = cs
        paste_center(base, CAPS[gi][k], W / 2, CAP_Y, 0.86 + 0.14 * ease_out_back(rel / 0.1))

    rgb = base.convert("RGB")
    if enc:
        enc.stdin.write(rgb.tobytes())
    if PREV and (ONLY or i % 120 == 0):
        rgb.resize((W // 2, H // 2), Image.LANCZOS).save(f"{PREV}/f_{i:04d}.jpg", quality=90)
    if i % 120 == 0:
        print("Bild", i, "/", N, flush=True)
dec.stdout.close()
dec.wait()
if ONLY:
    sys.exit(0)
if enc:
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
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", OUT + ".video.mp4", "-i", OUT + ".audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k",
                "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT], check=True)
print("fertig", OUT, "Stimme p70", round(20 * np.log10(ref), 1), "dBFS")
