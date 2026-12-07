"""Short: Pause the video to see your 2027 (Peglas crew + real cases)."""
import sys, math, random, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from peglas_base import text_raw, text_w, back_out
import rig

W, H, FPS = 1080, 1920, 30
INK = (20, 12, 30); PINK = (237, 74, 164); WHITE = (255, 255, 255)
COL = {"sasha": (237, 74, 164), "sienna": (215, 110, 245), "skye": (77, 141, 69), "ivy": (246, 118, 66),
       "maddie": (214, 40, 52), "enzo": (112, 78, 70), "jaylen": (200, 66, 56), "blaze": (70, 84, 139),
       "mateo": (91, 86, 90), "kenzo": (78, 96, 61)}
VIBE = {"sasha": ["Your glow-up", "year"], "sienna": ["Creative chaos", "era"], "skye": ["Late but", "iconic"],
        "ivy": ["No rules,", "big wins"], "maddie": ["Real friends,", "zero drama"], "enzo": ["Smooth", "all year"],
        "jaylen": ["Winning", "streak"], "blaze": ["Unstoppable", "energy"], "mateo": ["Calm and", "rich"],
        "kenzo": ["Pure drip", "season"]}
KEYS = list(COL)
HOOK, CARD, NCARD, ENDL = 3.8, 6, 54, 3.4
T_CYC = HOOK + NCARD * CARD / FPS; DUR = T_CYC + ENDL
r = random.Random(7); SEQ = []
while len(SEQ) < NCARD:
    k = r.choice(KEYS)
    if not SEQ or SEQ[-1] != k: SEQ.append(k)

FIG = {k: rig.build(k)[0]["base"].resize((94 * 4, 134 * 4), Image.NEAREST) for k in KEYS}
CASE = {}; THUMB = {}
for k in KEYS:
    c = Image.open(fos.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cases") + "/"+ "{k}.png").convert("RGBA")
    c = c.resize((int(c.width * 860 / c.height), 860), Image.LANCZOS)
    sa = Image.new("L", (c.width + 140, c.height + 140), 0); sa.paste(c.split()[3], (70, 70))
    sa = sa.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.45))
    sh = Image.new("RGBA", sa.size, (30, 10, 40, 255)); sh.putalpha(sa)
    CASE[k] = (c, sh)
    THUMB[k] = c.resize((c.width * 290 // c.height, 290), Image.LANCZOS)
CELL = 40


def tint(c, a): return tuple(int(255 - (255 - v) * a) for v in c)


def checker(d, y, col, rows=2):
    for rr in range(rows):
        for cc in range(27):
            if (cc + rr) % 2 == 0: d.rectangle([cc * CELL, y + rr * CELL, cc * CELL + CELL - 1, y + rr * CELL + CELL - 1], fill=col)


def card(k, idx):
    col = COL[k]
    im = Image.new("RGBA", (W, H), tint(col, 0.16) + (255,)); d = ImageDraw.Draw(im)
    checker(d, 860, col); checker(d, 1160, col)
    text_raw(d, W / 2, 95, "Your 2027:", 60, INK)
    text_raw(d, W / 2, 175, VIBE[k][0], 92, col, sh=INK, off=8)
    text_raw(d, W / 2, 285, VIBE[k][1], 92, col, sh=INK, off=8)
    c, sh = CASE[k]; cx = W - c.width - 90; cy = 430
    im.alpha_composite(sh, (cx - 52, cy - 44)); im.alpha_composite(c, (cx, cy))
    f = FIG[k]; fx = 40; fy = 1290 - f.height
    d = ImageDraw.Draw(im); d.ellipse([fx + 50, 1276, fx + 330, 1304], fill=tint(col, 0.35))
    im.alpha_composite(f, (fx, fy)); d = ImageDraw.Draw(im)
    nm = k.capitalize(); tw = text_w(d, nm, 58)
    d.rounded_rectangle([fx + 188 - tw / 2 - 30, 1316, fx + 188 + tw / 2 + 30, 1392], 22, fill=col, outline=INK, width=5)
    text_raw(d, fx + 188, 1322, nm, 58, WHITE, sh=INK, off=4)
    # pause hint badge (top-left corner of case area)
    return im


CARDS = {k: card(k, 0).convert("RGB") for k in KEYS}


def pause_badge(d, x, y, s=1.0):
    d.rounded_rectangle([x, y, x + 64 * s, y + 64 * s], 14 * s, fill=INK)
    d.rectangle([x + 18 * s, y + 14 * s, x + 28 * s, y + 50 * s], fill=WHITE); d.rectangle([x + 36 * s, y + 14 * s, x + 46 * s, y + 50 * s], fill=WHITE)


def hook(t):
    im = Image.new("RGBA", (W, H), (250, 248, 248, 255)); d = ImageDraw.Draw(im)
    checker(d, 1020, PINK); checker(d, 1300, PINK)
    a = back_out(min(1, t / 0.3))
    text_raw(d, W / 2, 150 - int(50 * (1 - a)), "PAUSE", 190, PINK, sh=INK, off=14)
    text_raw(d, W / 2, 380 - int(50 * (1 - a)), "the video to see", 70, INK)
    text_raw(d, W / 2, 470 - int(50 * (1 - a)), "your 2027", 104, INK)
    n = 3 - int(t / (HOOK / 3)); q = (t % (HOOK / 3)) / (HOOK / 3)
    sz = int(260 * (1.25 - 0.25 * back_out(min(1, q / 0.4))))
    text_raw(d, W / 2, 660 + (260 - sz) // 2, str(max(1, n)), sz, INK)
    for j, k in enumerate(KEYS):
        th = THUMB[k].resize((THUMB[k].width * 200 // 290, 200), Image.LANCZOS)
        x = 40 + (j % 5) * 205 + (200 - th.width) // 2; y = 1460 + (j // 5) * 0
        if j >= 5: continue
        im.alpha_composite(th, (x, y))
    return im.convert("RGB")


def endcard(t):
    lt = t - T_CYC
    im = Image.new("RGBA", (W, H), (250, 248, 248, 255)); d = ImageDraw.Draw(im)
    for j, k in enumerate(KEYS):
        if lt < j * 0.05: continue
        q = back_out(min(1, (lt - j * 0.05) / 0.3)); th = THUMB[k]
        x = 30 + (j % 5) * 206 + (200 - th.width) // 2; y = 760 + (j // 5) * 330
        im.alpha_composite(th, (x, int(y + (1 - q) * 80)))
    d = ImageDraw.Draw(im); p = back_out(min(1, lt / 0.35))
    text_raw(d, W / 2, 260 - int(40 * (1 - p)), "What did", 100, INK)
    text_raw(d, W / 2, 380 - int(40 * (1 - p)), "you get?", 120, PINK, sh=INK, off=10)
    if lt > 0.8: text_raw(d, W / 2, 560, "Comment your character", 52, INK)
    if lt > 1.3: text_raw(d, W / 2, 1460, "peglas.com", 50, PINK)
    return im.convert("RGB")


def render(t):
    if t < HOOK: return hook(t)
    if t < T_CYC:
        i = min(NCARD - 1, int(round((t - HOOK) * FPS)) // CARD); im = CARDS[SEQ[i]].copy()
        return im
    return endcard(t)


def audio():
    SR = 44100; N = int((DUR + 0.3) * SR); a = np.zeros(N)
    tt = lambda d: np.arange(int(d * SR)) / SR
    def add(sig, t, g=1.0):
        i = int(t * SR); n = min(len(sig), N - i); a[i:i + n] += sig[:n] * g
    rng = np.random.default_rng(5)
    def kick():
        x = tt(0.3); return np.sin(2 * np.pi * np.cumsum(50 + 100 * np.exp(-x / 0.03)) / SR) * np.exp(-x / 0.14)
    def snare():
        x = tt(0.2); return rng.standard_normal(len(x)) * np.exp(-x / 0.05) * 0.25
    def hat():
        x = tt(0.04); n = rng.standard_normal(len(x)); return np.diff(np.r_[0, n]) * np.exp(-x / 0.01) * 0.08
    def blip(m, d=0.06, g=0.07):
        x = tt(d); f = 440 * 2 ** ((m - 69) / 12); return np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x / (d / 2)) * g
    def coin(m):
        x = tt(0.25); f = 440 * 2 ** ((np.where(x < 0.07, m, m + 5) - 69) / 12)
        return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-x / 0.1) * 0.09
    for i, s in enumerate((0, 1, 2)): add(blip(72, 0.18, 0.12), s * HOOK / 3)
    beat = 60 / 120
    for b in range(int(HOOK / beat) + 1, int(DUR / beat)):
        add(kick() * 0.45, b * beat); add(hat(), b * beat + beat / 2)
        if b % 2: add(snare(), b * beat)
    for b in range(0, int(DUR / beat), 4):
        x = tt(beat * 4); ch = [[57, 60, 64], [53, 57, 60], [60, 64, 67], [55, 59, 62]][(b // 4) % 4]
        add(sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * x) for m in ch) * np.exp(-x / 2) * 0.035, b * beat)
    scale = [72, 74, 76, 79, 81, 84]
    for i in range(NCARD): add(blip(scale[KEYS.index(SEQ[i]) % 6] + 12 * (i % 2 == 1) * 0, 0.05, 0.05), HOOK + i * CARD / FPS)
    for i in range(6): add(coin(84 + i * 2), T_CYC + 0.05 + i * 0.09)
    a = np.tanh(a * 1.2); a /= np.abs(a).max() / 0.92
    sf.write("pause_audio.wav", np.stack([a, a], 1), SR)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        ts = [0.2, 1.3, HOOK + 0.1, HOOK + 3.0, HOOK + 7.1, T_CYC + 1.6]
        ims = [render(x).resize((270, 480)) for x in ts]
        sh = Image.new("RGB", (270 * len(ims), 480)); [sh.paste(m, (i * 270, 0)) for i, m in enumerate(ims)]
        sh.save("pause_sheet.png"); print(DUR)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", "pause_silent.mp4"], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)): p.stdin.write(render(f / FPS).tobytes())
        p.stdin.close(); p.wait(); audio()
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "pause_silent.mp4", "-i", "pause_audio.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "pause_2027.mp4")], check=True)
        print("ok", DUR)
