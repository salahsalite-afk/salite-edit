"""Ton für das LIVE-17:30-Video (src/bf/LiveTikTok.tsx): Originalstimme unverändert, Effekte dazu.

python scripts/live_mix.py <original.mov> <snd_dir> <out.wav>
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
TOTAL = 9.72
N = int(round(TOTAL * SR))
raw = "/dev/shm/rtmp/_lv_voice.wav"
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
    (0.02, "punch", -11),         # HEUTE
    (0.30, "pop", -16),           # LIVE
    (1.08, "swoosh", -16),        # Übergang nach dem Hook
    (1.50, "whoosh_soft", -26),   # LIVE-Karte
    (2.46, "pop", -25),           # 17:30
    (3.21, "click", -26), (3.24, "ding", -18),  # Erinnern angetippt
    (4.16, "whoosh_soft", -24),   # Longsleeves
    (4.62, "paper", -26),         # gesticktes S
    (5.00, "paper", -27),         # Patch
    (7.12, "stamp", -21),         # LETZTE CHANCE
    (7.66, "pop", -26),           # Trackie
    (8.34, "coin", -17),          # Free Longsleeve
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
