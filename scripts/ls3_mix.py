"""Ton für Longsleeve-Video 3 (src/bf/LongsleeveTikTok3.tsx): Originalstimme unverändert, Effekte dazu.

python scripts/ls3_mix.py <original.mov> <snd_dir> <out.wav>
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
TOTAL = 14.86
N = int(round(TOTAL * SR))
raw = "/dev/shm/rtmp/_ls3_voice.wav"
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
    (0.03, "punch", -12),         # LONGSLEEVE
    (0.70, "strike", -20),        # 39 € gestrichen
    (1.08, "punch", -11),          # FOR FREE
    (1.50, "swoosh", -16),        # Übergang nach dem Hook
    (2.00, "pop", -26),           # schon bestellt
    (2.90, "pop", -27),           # bestellst noch
    (3.74, "hit_low", -25),       # Zoom auf "aufgepasst"
    (4.60, "coin", -18),          # Longsleeve gratis
    (6.10, "whoosh_soft", -25),   # Details
    (6.72, "pop", -29),
    (7.30, "pop", -29),
    (7.80, "pop", -27),           # LIVE
    (9.84, "whoosh_soft", -25),   # LIVE-Karte
    (10.60, "pop", -26),          # 19:15
    (11.85, "click", -24), (11.88, "ding", -18),  # Erinnern angetippt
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
