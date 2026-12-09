"""Soundtrack for tk_anime videos. Usage: tka_audio.py SEED  (reads tka_meta_SEED.json, writes tka_audio_SEED.wav)"""
import sys, json
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR = 44100
FPS = 30
seed = sys.argv[1]
m = json.load(open(f"tka_meta_{seed}.json"))
T = m["total"] / FPS
L = int(T * SR) + SR
out = np.zeros(L)
music = np.zeros(L)
rng = np.random.default_rng(int(seed))


def filt(x, f, kind="low", order=2):
    if isinstance(f, (list, tuple)):
        b, a = butter(order, [f[0] / (SR / 2), f[1] / (SR / 2)], "band")
    else:
        b, a = butter(order, f / (SR / 2), kind)
    return lfilter(b, a, x)


def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0:
        s = s[-i:]; i = 0
    if i >= L: return
    e = min(L, i + len(s)); buf[i:e] += g * s[:e - i]


def tt(d): return np.arange(int(d * SR)) / SR


def kick():
    t = tt(0.35); f = 50 + 110 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)


def snare():
    t = tt(0.25)
    return filt(rng.normal(size=len(t)), [1200, 7000]) * np.exp(-t * 18) * 0.8 + np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25) * 0.4


def hat(open_=False):
    t = tt(0.12 if not open_ else 0.3)
    return filt(rng.normal(size=len(t)), 7000, "high") * np.exp(-t * (60 if not open_ else 14)) * 0.35


def saw(f, d, cut=1800):
    t = tt(d); ph = (f * t) % 1.0
    s = 2 * ph - 1
    s = filt(s, cut)
    return s * np.minimum(1, t / 0.005) * np.exp(-t * 3)


def pluck(f, d=0.18):
    t = tt(d)
    s = np.sign(np.sin(2 * np.pi * f * t)) * 0.5 + np.sin(2 * np.pi * f * 2 * t) * 0.3
    return filt(s, 3500) * np.exp(-t * 14)


def boom():
    t = tt(1.6); f = 32 + 60 * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    s += filt(rng.normal(size=len(t)), 900) * np.exp(-t * 5) * 0.6
    return np.tanh(s * 1.8)


def crash():
    t = tt(1.4)
    return filt(rng.normal(size=len(t)), 4000, "high") * np.exp(-t * 3) * 0.5


def whoosh(d=0.45, up=True):
    t = tt(d); n = rng.normal(size=len(t))
    env = np.sin(np.pi * t / d) ** 2
    lo = filt(n, [400, 2500]); hi = filt(n, [2500, 9000])
    k = t / d if up else 1 - t / d
    return (lo * (1 - k) + hi * k) * env * 0.6


def riser(d):
    t = tt(d)
    f = 200 * (2 ** (t / d * 3))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25 + filt(rng.normal(size=len(t)), 3000, "high") * 0.35
    return s * (t / d) ** 2


def chord(fs, d):
    t = tt(d); s = np.zeros(len(t))
    for f in fs:
        for det in (-0.004, 0.004):
            ph = (f * (1 + det) * t) % 1.0; s += 2 * ph - 1
    s = filt(s, 2600)
    return s * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.4) * 0.12


main0 = m["main0"] / FPS
vs = m["vs"] / FPS if m["vs"] else None
win0 = m["win0"] / FPS
league0 = m["league0"] / FPS
loop0 = m["loop0"] / FPS

# ---------------- teaser
add(out, 0.0, boom(), 0.9)
add(out, 0.0, crash(), 0.6)
add(out, 0.55, riser(0.45), 0.8)
add(out, main0 - 0.05, whoosh(0.35), 0.8)

# ---------------- music (A minor: Am F C G)
roots = [110.0, 87.31, 130.81, 98.0]
arp = [[220, 261.6, 329.6, 440], [174.6, 220, 261.6, 349.2], [261.6, 329.6, 392, 523.3], [196, 246.9, 293.7, 392]]
t = main0
beat = 0
music_end = win0
while t < music_end:
    # tempo ramps 118 -> 146 towards the final, slow-mo half time inside VS window
    prog = min(1, (t - main0) / max(1, (vs or win0) - main0))
    bpm = 118 + 28 * prog
    in_vs = vs is not None and vs <= t < vs + 2.4
    if in_vs:
        bpm = 73
    spb = 60 / bpm
    bar = (beat // 4) % 4
    pos = beat % 4
    intensity = 0.6 + 0.4 * prog
    if not in_vs:
        add(music, t, kick(), 0.9)
        if pos in (1, 3):
            add(music, t, snare(), 0.55 * intensity)
        for h in range(2 if prog < 0.6 else 4):
            add(music, t + h * spb / (2 if prog < 0.6 else 4), hat(), 0.5 * intensity)
        for e in range(2):
            add(music, t + e * spb / 2, saw(roots[bar], spb / 2 * 0.95, 900 + 900 * prog), 0.35)
        if prog > 0.25:
            for e in range(2):
                add(music, t + e * spb / 2, pluck(arp[bar][(pos * 2 + e) % 4]), 0.16 * intensity)
    else:
        if pos == 0:
            add(music, t, kick(), 1.0)
        add(music, t, chord([110, 130.8, 164.8], spb), 1.2)
    t += spb
    beat += 1

# riser into VS + drop
if vs:
    add(out, vs - 1.6, riser(1.6), 0.9)
    add(out, vs, boom(), 1.2)
    add(out, vs, crash(), 0.8)
    add(out, vs + 2.4, boom(), 0.7)

# ---------------- events
for c in m["caps"]:
    ct = c / FPS
    add(out, ct - 0.35, whoosh(0.35), 0.7)
    add(out, ct, boom(), 1.0)
    add(out, ct, crash(), 0.55)
for b in m["banners"]:
    add(out, b / FPS, pluck(880, 0.3), 0.25)
    add(out, b / FPS + 0.08, pluck(1318, 0.3), 0.2)
for s in m["shots"]:
    add(out, s / FPS, whoosh(0.4), 0.35)
# battle crackle following captures
cap = np.array(m["captures"], float)
cr = np.zeros(L)
noise = filt(rng.normal(size=L), [600, 5000])
for fi, c in enumerate(cap):
    a = int(fi / FPS * SR); b = int((fi + 1) / FPS * SR)
    cr[a:b] = min(1, c / 400)
cr = filt(cr, 4)
out += noise * cr * 0.12

# ---------------- win + league + loop
add(out, win0, boom(), 1.0)
add(out, win0, crash(), 0.7)
for i, ch in enumerate([[261.6, 329.6, 392], [293.7, 370, 440], [392, 493.9, 587.3, 784]]):
    add(out, win0 + 0.1 + i * 0.25, chord(ch, 0.45 if i < 2 else 1.6), 2.2)
add(out, league0, whoosh(0.4), 0.5)
for j in range(6):
    add(out, league0 + (4 + j * 3) / FPS, pluck(523.3 * 2 ** (j / 12 * 2), 0.2), 0.25)
add(out, league0 + 26 / FPS, pluck(1046, 0.4), 0.35)
add(music, league0, chord([220, 261.6, 329.6], (loop0 - league0)), 1.0)
add(out, loop0, whoosh(0.4), 0.6)

mix = out + music * 0.8
mix = mix[:int(T * SR)]
mix = mix / (np.abs(mix).max() + 1e-9)
mix = np.tanh(mix * 1.6) / np.tanh(1.6) * 0.92
wavfile.write(f"tka_audio_{seed}.wav", SR, (mix * 32767).astype(np.int16))
print("ok", round(T, 1))
