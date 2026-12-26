"""Selbst erzeugte Soundeffekte für das Restaurant-Video (keine fremden Samples).

python scripts/kao_sfx.py <ordner>
pop.wav       Einblendung (weiches "Plopp")
click.wav     Wechsel zwischen zwei Bildern (Mausklick)
sparkle.wav   Glitzer-Glöckchen (Sushi, "lecker")
sizzle.wav    Brutzeln auf dem Grill (Wagyu)
sleigh.wav    Schlittenglöckchen (Weihnachten)
chime.wav     Weihnachtliche Glocke (Heiligabend)
ding.wav      Standort-Chip ("kommt vorbei")
swoosh.wav    leiser Luftzug beim Zoomsprung
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)
out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def t_(d):
    return np.arange(int(d * SR)) / SR


def bp(x, lo, hi, order=4):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def hp(x, f, order=4):
    return sosfilt(butter(order, f, btype="high", fs=SR, output="sos"), x)


def lp(x, f, order=4):
    return sosfilt(butter(order, f, btype="low", fs=SR, output="sos"), x)


def save(name, x, peak=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    sf.write(os.path.join(out, name), np.stack([x, x], 1).astype(np.float32), SR)


def bell(f0, d, partials=((1, 1), (2.76, 0.45), (5.4, 0.25), (8.93, 0.12)), decay=6.0):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * decay * (1 + 0.6 * r)) for r, a in partials)
    return x * np.minimum(1, t / 0.002)


# Plopp: Sinus mit schnellem Tonhöhenfall, runder Körper
t = t_(0.14)
f = 260 + 620 * np.exp(-t / 0.018)
pop = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.035) * np.minimum(1, t / 0.0015)
pop += 0.15 * hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / 0.004)
save("pop.wav", pop)

# Mausklick: zwei kurze Transienten (drücken, loslassen)
t = t_(0.09)
def tick(at, amp):
    x = np.zeros(len(t))
    n = int(at * SR)
    seg = len(t) - n
    tt = np.arange(seg) / SR
    x[n:] = amp * (bp(rng.standard_normal(seg), 1800, 7000) * np.exp(-tt / 0.0025) + 0.6 * np.sin(2 * np.pi * 3200 * tt) * np.exp(-tt / 0.003))
    return x
click = tick(0.0, 1.0) + tick(0.045, 0.55)
save("click.wav", click)

# Glitzer: vier helle Glöckchen nacheinander
d = 0.9
sp = np.zeros(int(d * SR))
for i, f0 in enumerate((2093, 2637, 3136, 4186)):
    b = bell(f0, d - i * 0.045, decay=5.5) * (0.9 - i * 0.12)
    n = int(i * 0.045 * SR)
    sp[n:n + len(b)] += b
save("sparkle.wav", hp(sp, 1500), peak=0.8)

# Brutzeln: Rauschen im Höhenband plus knisternde Einzelimpulse
d = 1.4
t = t_(d)
hiss = bp(rng.standard_normal(len(t)), 2500, 9000) * (0.5 + 0.5 * lp(np.abs(rng.standard_normal(len(t))), 8))
crk = np.zeros(len(t))
for at in rng.uniform(0, d - 0.01, 140):
    n = int(at * SR)
    m = int(0.004 * SR)
    crk[n:n + m] += rng.uniform(0.4, 1.0) * rng.standard_normal(m) * np.exp(-np.arange(m) / (0.0012 * SR))
sizzle = 0.55 * hiss + hp(crk, 1500)
env = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.5)
save("sizzle.wav", sizzle * env, peak=0.85)

# Schlittenglöckchen: viele kleine, unharmonische Glöckchen im Schüttelrhythmus
d = 1.1
sl = np.zeros(int(d * SR))
for k, at in enumerate(np.arange(0, 0.95, 0.105)):
    for _ in range(5):
        f0 = rng.uniform(2300, 3300)
        b = bell(f0, 0.25, partials=((1, 1), (1.51, 0.6), (2.43, 0.4), (3.1, 0.25)), decay=14) * rng.uniform(0.4, 1.0) * (1.0 if k % 2 == 0 else 0.7)
        n = int((at + rng.uniform(0, 0.02)) * SR)
        sl[n:n + len(b)] += b[: len(sl) - n]
sl = hp(sl, 1800) * np.minimum(1, (d - t_(d)) / 0.25)
save("sleigh.wav", sl, peak=0.8)

# Weihnachtsglocke: warmer Glockenschlag mit Oktave
chime = bell(1568, 1.6, decay=2.2) + 0.5 * bell(3136, 1.6, decay=3.0) + 0.25 * bell(2349, 1.6, decay=2.6)
save("chime.wav", chime, peak=0.8)

# Ding: zwei Töne aufwärts (Einladung)
ding = np.zeros(int(1.0 * SR))
b1 = bell(1318.5, 0.9, decay=4)
b2 = bell(1975.5, 0.85, decay=4)
ding[: len(b1)] += b1
n = int(0.09 * SR)
ding[n:n + len(b2)] += 0.9 * b2[: len(ding) - n]
save("ding.wav", ding, peak=0.8)

# Swoosh: gefiltertes Rauschen, das kurz anschwillt
d = 0.35
t = t_(d)
sw = bp(rng.standard_normal(len(t)), 500, 4000) * np.sin(np.pi * t / d) ** 2
save("swoosh.wav", sw, peak=0.7)
print("ok", sorted(os.listdir(out)))

# ---------- Zusatz für das Claypot-Video (Spannung und Info) ----------
# Spannung: tiefe Fläche, Herzschlag, ansteigendes Rauschen, 2,1 s
d = 2.1
t = t_(d)
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 110.5 * t)) * (0.3 + 0.7 * t / d)
fc = 300 * (10 ** (t / d))
noise = rng.standard_normal(len(t))
riser = np.zeros(len(t))
for k in range(0, len(t), 2400):  # Bandpass mit wanderndem Mittelpunkt, blockweise
    seg = noise[k:k + 2400]
    c = fc[k]
    riser[k:k + len(seg)] = bp(seg, c * 0.7, min(c * 1.4, 20000))
riser *= (t / d) ** 2.2
beat = np.zeros(len(t))
for at in (0.05, 0.27, 0.85, 1.05, 1.5, 1.66, 1.92):
    n = int(at * SR)
    tt = t_(0.18)
    th = np.sin(2 * np.pi * (48 + 40 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.06)
    beat[n:n + len(th)] += th[: len(beat) - n]
susp = 0.5 * lp(drone, 300) + 0.6 * riser + 1.0 * beat
save("suspense.wav", susp * np.minimum(1, t / 0.02), peak=0.9)

# Schlag: tiefer Boom mit Tonhöhenfall (Auflösung der Spannung)
t = t_(0.9)
f = 45 + 60 * np.exp(-t / 0.05)
boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22) + 0.4 * lp(rng.standard_normal(len(t)), 900) * np.exp(-t / 0.03)
save("boom.wav", boom * np.minimum(1, t / 0.001))

# Info-Plopp in drei Tonhöhen (aufsteigend, "aha")
for i, f0 in enumerate((659.3, 830.6, 987.8)):
    t = t_(0.35)
    x = (np.sin(2 * np.pi * f0 * t) + 0.35 * np.sin(2 * np.pi * f0 * 4.0 * t) * np.exp(-t / 0.02)) * np.exp(-t / 0.09) * np.minimum(1, t / 0.002)
    save(f"pluck{i + 1}.wav", x, peak=0.8)

# Köcheln: kleine Blasen mit steigender Tonhöhe plus leises Rauschen
d = 1.5
t = t_(d)
bub = np.zeros(len(t))
for at in np.sort(rng.uniform(0, d - 0.05, 38)):
    n = int(at * SR)
    tt = t_(0.035)
    f0 = rng.uniform(350, 900)
    b = np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.5 * tt / 0.035)) / SR) * np.exp(-tt / 0.012) * rng.uniform(0.3, 1.0)
    bub[n:n + len(b)] += b
bub = lp(bub, 2500) + 0.08 * bp(rng.standard_normal(len(t)), 200, 1200)
save("bubbles.wav", bub * np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.4), peak=0.8)
print("ok Zusatz")

# Spannung lang: baut sich bis 2,13 s auf und klingt im zweiten Take bis 4,2 s aus
d, cut = 4.2, 2.13
t = t_(d)
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 110.5 * t))
fc = 300 * (10 ** (np.minimum(t, cut) / cut))
noise = rng.standard_normal(len(t))
riser = np.zeros(len(t))
for k in range(0, len(t), 2400):
    seg = noise[k:k + 2400]
    c = fc[k]
    riser[k:k + len(seg)] = bp(seg, c * 0.7, min(c * 1.4, 20000))
build = np.minimum(t, cut) / cut
tail = np.where(t < cut, 1.0, np.exp(-(t - cut) / 0.55))
riser *= np.where(t < cut, build ** 2.2, 0.35 * np.exp(-(t - cut) / 0.25))
beat = np.zeros(len(t))
for at in (0.05, 0.27, 0.85, 1.05, 1.5, 1.66, 1.92, 2.45, 2.62, 3.15, 3.32):
    n = int(at * SR)
    tt = t_(0.18)
    th = np.sin(2 * np.pi * (48 + 40 * np.exp(-tt / 0.03)) * tt) * np.exp(-tt / 0.06)
    beat[n:n + len(th)] += th[: len(beat) - n]
susp = (0.5 * lp(drone, 300) * (0.3 + 0.7 * build) + 0.6 * riser + beat) * tail
save("suspense_long.wav", susp * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.3), peak=0.9)

# Tropfen: zwei tiefe Plopps (Soße kommt dazu)
dr_ = np.zeros(int(0.3 * SR))
for at, f_hi in ((0.0, 520), (0.07, 430)):
    tt = t_(0.12)
    f = 160 + (f_hi - 160) * np.exp(-tt / 0.015)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.03) * np.minimum(1, tt / 0.001)
    n = int(at * SR)
    dr_[n:n + len(x)] += x * (1.0 if at == 0 else 0.7)
save("drip.wav", dr_)
print("ok Zusatz 2")
