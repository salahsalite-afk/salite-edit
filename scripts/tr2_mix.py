"""Ton für Trackie-Video 2 (src/bf/TrackieTikTok2.tsx, Garage): Originalstimme unverändert, Effekte dazu.

python scripts/tr2_mix.py <original.mov> <snd_dir> <out.wav>
Stimme ohne EQ, Rauschminderung, Schnitt oder Lautheitsanpassung (Kunde: Audioqualität nicht verändern).
Effekte einzeln gepegelt (Spitze 50 ms RMS gegen p70 der Stimme in 400 ms Fenstern): Hook plakativ,
danach leise und angenehm. Kassen-Sound selbst gebaut (kein Shopify-Original).
"""
import subprocess
import sys

import numpy as np
import soundfile as sf

src, snd, out = sys.argv[1:4]
SR = 48000
TOTAL = 28.3
N = int(round(TOTAL * SR))
raw = "/dev/shm/rtmp/_tr2_voice.wav"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:a:0", "-vn", "-ar", str(SR), "-c:a", "pcm_f32le", raw], check=True)
v, _ = sf.read(raw)
if v.ndim == 1:
    v = np.stack([v, v], 1)
mix = np.zeros((N, 2))
m = min(len(v), N)
mix[:m] = v[:m]
voice0 = mix.copy()


def mov_rms(x, k):
    c = np.concatenate([[0], np.cumsum(x**2)])
    return np.sqrt(np.maximum(c[k:] - c[:-k], 0) / k)


vr = mov_rms(v.mean(1), int(0.4 * SR))
ref = 20 * np.log10(np.percentile(vr[vr > 1e-4], 70))
FX = [
    (0.02, "punch", -11),         # FÜR JEDEN
    (0.98, "pop", -18),           # LONGSLEEVE
    (1.32, "strike", -20),        # 39 € gestrichen
    (1.66, "punch", -10),         # FOR FREE
    (1.90, "swoosh", -16),        # Übergang nach dem Hook
    (2.66, "hit_low", -24),       # Zoom "richtig gehört"
    (3.76, "pop", -26),           # bei uns bestellt
    (5.26, "pop", -27),           # im Livestream
    (6.64, "coin", -18),          # Longsleeve gratis
    (7.70, "pop", -24),           # nur noch heute
    (8.60, "hit_low", -22),       # Zoom "heute"
    (11.56, "pop", -27),          # 1 Order-Nummer
    (14.10, "pop", -26),          # 2 Livestream, LIVE
    (16.46, "whoosh_soft", -24),  # Poster, Zoom
    (18.22, "whoosh_soft", -25),  # 550 GSM
    (19.90, "strike", -19),       # Winterjacke gestrichen
    (20.72, "pop", -27),          # Puffprint
    (21.20, "pop", -28),          # Glitzersteine
    (22.76, "whoosh_soft", -26),  # Preis
    (23.90, "strike", -22),       # 144 € gestrichen
    (24.24, "coin", -15),         # 69 €
    (26.50, "pop", -27),          # Passwort sichern
    (27.30, "pop", -30), (27.83, "click", -28), (27.86, "ding", -15),  # Plus weg, Glocke
]
cache = {}
for at, name, target in FX:
    if name not in cache:
        x, r = sf.read(f"{snd}/{name}.wav")
        assert r == SR, (name, r)
        x = np.stack([x, x], 1) if x.ndim == 1 else x
        pk = 20 * np.log10(mov_rms(x.mean(1), min(len(x), int(0.05 * SR))).max() + 1e-12)
        cache[name] = (x, pk)
    x, pk = cache[name]
    i = int(round(at * SR))
    n = min(len(x), N - i)
    mix[i : i + n] += x[:n] * 10 ** ((ref + target - pk) / 20)
# Stimme bleibt unangetastet (Original erreicht schon 0 dBFS): nur die Effekte werden dort begrenzt, wo die Summe übersteuern würde
lim = np.maximum(np.abs(voice0), 0.99)
mix = np.clip(mix, -lim, lim)
peak = np.abs(mix).max()
sf.write(out, mix.astype(np.float32), SR)
print("Stimme p70", round(ref, 1), "dBFS, Spitze", round(float(peak), 3), "Effekte", len(FX))
