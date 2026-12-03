"""Last Ball Standing – original ring/gap format, glitter + face edition.
usage: python3 render4.py SEED OUT.mp4
"""
import sys, os, math, wave, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sim
sim.BR = int(os.environ.get("BALL_R", 60))
from sim import Sim, W, H, FPS, CX, CY, R, SUB, G, RING_W
BR = sim.BR
SEED = int(sys.argv[1]); OUT = sys.argv[2]
GG, G0 = float(os.environ.get("GG", 0.6)), float(os.environ.get("G0", 22))
import json
CFG = json.load(open(os.environ["THEME"]))
TITLE = ["WHO WINS?", CFG["title"]]
ITEMS = [tuple(x) for x in CFG["items"]]
PAL = {k: tuple(v) for k, v in CFG["pal"].items()}
from flags import ball_sprite, shine_sprite
SHINE = None
WIN_HOLD = 5.0
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = lambda n: ImageFont.truetype(FB, n)
GOLD = PAL["accent"]
SILVER = (225, 228, 240)
GLIT = [PAL["accent"], PAL["accent2"], (255, 255, 255), PAL["ring"]]


def text_c(d, xy, s, f, fill=(255, 255, 255), sw=6, stroke=(30, 20, 5)):
    d.text(xy, s, font=f, fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)


def emoji_ball(ch, r, outline):
    k = 4; S = 2 * r * k
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c1 = PAL["ballbg"]
    d.ellipse([0, 0, S - 1, S - 1], fill=c1 + (255,))
    g = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(g).text((68, 64), ch, font=EMO, embedded_color=True, anchor="mm")
    bb = g.getbbox() or (0, 0, 136, 128); g = g.crop(bb)
    sc = S * 0.68 / max(g.size); g = g.resize((max(1, int(g.size[0] * sc)), max(1, int(g.size[1] * sc))), Image.LANCZOS)
    im.alpha_composite(g, ((S - g.size[0]) // 2, (S - g.size[1]) // 2))
    ImageDraw.Draw(im).ellipse([0, 0, S - 1, S - 1], outline=outline, width=int(S * 0.07))
    return im.resize((2 * r, 2 * r), Image.LANCZOS)


def face_sprite(code, r, outline=(255, 255, 255)):
    global SHINE
    b = ball_sprite(code, r, outline) if (len(code) == 3 and code.isupper()) else emoji_ball(code, r, outline)
    sh = shine_sprite(r); b.alpha_composite(sh)
    return b


ROT_STEP = 3
base = {i: face_sprite(c, BR) for i, (c, _) in enumerate(ITEMS)}
rots = {i: {a: base[i].rotate(a, resample=Image.BICUBIC) for a in range(-21, 22, ROT_STEP)} for i in base}
fade = {i: base[i].copy() for i in base}
for i in fade:
    fade[i].putalpha(fade[i].getchannel("A").point(lambda v: int(v * 0.5)))

yy = np.linspace(0, 1, H)[:, None, None]
ys, xs = np.mgrid[0:H, 0:W]
bg = np.broadcast_to(np.array(PAL["top"], np.float32) * (1 - yy) + np.array(PAL["bottom"], np.float32) * yy, (H, W, 3)).copy()
rr_ = np.sqrt((xs - CX) ** 2 + (ys - CY) ** 2)
bg += (np.clip(1 - rr_ / 640, 0, 1) ** 2)[..., None] * np.array(PAL["glow"], np.float32)
grng = np.random.default_rng(CFG.get("bgseed", 7))
style = CFG.get("bg", "bokeh")
if style in ("bokeh", "both"):
    for _ in range(55):
        bx, by, br = grng.uniform(0, W), grng.uniform(380, H), grng.uniform(20, 70)
        if abs(by - CY) < R + 60 and abs(bx - CX) < R + 60: continue
        col = np.array([PAL["accent"], PAL["accent2"], PAL["ring"]][grng.integers(3)], np.float32)
        dd = np.sqrt((xs - bx) ** 2 + (ys - by) ** 2)
        bg += (np.clip(1 - dd / br, 0, 1) ** 1.5)[..., None] * col * 0.3
if style in ("stars", "both"):
    bg += (grng.random((H, W)) ** 150)[..., None] * np.array([255, 250, 235], np.float32)
if style == "dots":
    m = (((xs // 60) + (ys // 60)) % 2 == 0) & ((xs % 60 - 30) ** 2 + (ys % 60 - 30) ** 2 < 49)
    bg[m] += np.array(PAL["accent2"], np.float32) * 0.18
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))
FLOAT = CFG.get("floaters", [])
SPARK = [(grng.uniform(0, W), grng.uniform(0, H), grng.uniform(28, 46), grng.uniform(0, 6.28), grng.uniform(25, 60), FLOAT[k % len(FLOAT)] if FLOAT else None) for k in range(16)]
FLT = {}


def floater(ch, size):
    key = (ch, int(size))
    if key not in FLT:
        g = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(g).text((68, 64), ch, font=EMO, embedded_color=True, anchor="mm")
        g = g.resize((int(size), int(size * 128 / 136)), Image.LANCZOS)
        a = np.array(g); a[..., 3] = (a[..., 3] * 0.35).astype(np.uint8); FLT[key] = Image.fromarray(a)
    return FLT[key]


def lanterns(d, t):
    pass


def sparkle(d, x, y, s, a):
    c = (255, 230, 150, a)
    d.polygon([(x, y - s), (x + s * .15, y - s * .15), (x + s, y), (x + s * .15, y + s * .15), (x, y + s),
               (x - s * .15, y + s * .15), (x - s, y), (x - s * .15, y - s * .15)], fill=c)


sim_ = Sim(SEED, gap0=G0, gap_growth=GG, items=ITEMS)
dt = 1 / (FPS * SUB)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                       "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                       "-crf", "16", "-pix_fmt", "yuv420p", "video_" + os.path.basename(OUT) + ".mp4"], stdin=subprocess.PIPE)
total = len(ITEMS); eliminated = []; bursts = []
winner = None; win_frame_t = None
rng = random.Random(SEED)
confetti = [dict(x=rng.uniform(0, W), y=rng.uniform(-H, 0), vy=rng.uniform(250, 520), vx=rng.uniform(-60, 60),
                 c=rng.choice(GLIT), s=rng.randint(10, 18),
                 ph=rng.uniform(0, 6)) for _ in range(160)]
glitter = []
sparks = []; last_hit = -9; shake_until = -9; flash_t = -9
shock = []
frame = 0
while True:
    t = frame / FPS
    if winner is None:
        n_ev = len(sim_.events)
        for _ in range(SUB): sim_.step(dt)
        for e in sim_.events[n_ev:]:
            if e[1] == "bounce":
                b = next(b for b in sim_.balls if b["i"] == e[2])
                last_hit = e[0]
                for _ in range(10):
                    a = rng.uniform(0, 2 * math.pi); v = rng.uniform(200, 520)
                    sparks.append([b["x"] + (b["x"] - CX) * BR / R, b["y"] + (b["y"] - CY) * BR / R, math.cos(a) * v, math.sin(a) * v, e[0]])
            if e[1] == "elim":
                shake_until = e[0] + 0.35; flash_t = e[0]
                b = next(b for b in sim_.balls if b["i"] == e[2])
                eliminated.append((e[0], e[2])); bursts.append((e[0], b["x"], b["y"]))
                for _ in range(40):
                    a = rng.uniform(0, 2 * math.pi); v = rng.uniform(150, 600)
                    glitter.append([b["x"], b["y"], math.cos(a) * v, math.sin(a) * v - 250,
                                    rng.choice(GLIT), rng.randint(6, 14), e[0]])
        if len(sim_.alive()) == 1:
            winner = sim_.alive()[0]["i"]; win_frame_t = t + 0.6
    else:
        for _ in range(SUB):
            sim_.t += dt
            for b in sim_.balls:
                if b["state"] == "out":
                    b["vy"] += G * dt; b["x"] += b["vx"] * dt; b["y"] += b["vy"] * dt
    for p in sparks:
        p[2] *= 0.93; p[3] *= 0.93; p[0] += p[2] / FPS; p[1] += p[3] / FPS
    sparks = [p for p in sparks if sim_.t - p[4] < 0.35]
    for b in sim_.alive():
        b.setdefault("trail", []).append((b["x"], b["y"])); b["trail"] = b["trail"][-10:]
    for p in glitter:
        p[2] *= 0.985; p[3] += 1200 / FPS; p[0] += p[2] / FPS; p[1] += p[3] / FPS

    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    lanterns(d, t)
    for (sx, sy, ss, ph, sp, ch) in SPARK:
        if ch:
            ey = (sy + t * sp) % (H + 100) - 50; ex = sx + 20 * math.sin(t + ph)
            if math.hypot(ex - CX, ey - CY) > R + 70 and not (1380 < ey < 1700):
                f_ = floater(ch, ss * 2); im.paste(f_, (int(ex - f_.size[0] / 2), int(ey - f_.size[1] / 2)), f_)
        continue
        a_ = 0.5 + 0.5 * math.sin(t * sp + ph)
        if a_ > 0.3: sparkle(d, sx, sy, ss * a_, int(255 * a_))
    # ring with gap (gold glow)
    g = sim_.gap(); gc = sim_.gap_centre()
    a0, a1 = math.degrees(gc + g / 2), math.degrees(gc - g / 2) + 360
    box = lambda w_: [CX - R - RING_W / 2 - w_ / 2, CY - R - RING_W / 2 - w_ / 2, CX + R + RING_W / 2 + w_ / 2, CY + R + RING_W / 2 + w_ / 2]
    final = len(sim_.alive()) <= 2 and winner is None
    bpm = 4.0 if final else 2.0
    beat = max(0.0, math.sin(t * math.pi * bpm)) ** 4
    hit = max(0.0, 1 - (sim_.t - last_hit) / 0.18)
    pk = min(1.4, 0.35 + beat * 0.8 + hit * 0.5)
    rc = PAL["ringfinal"] if final else PAL["ring"]
    for w_, al in [(90, 18), (60, 32), (36, 60), (20, 110)]:
        d.arc(box(0), a0, a1, fill=rc + (int(min(255, al * (0.6 + pk))),), width=int(w_ * (0.7 + pk * 0.6)))
    # expanding echo ring on each beat
    ph_ = (t * bpm / 2) % 1
    er = R + RING_W / 2 + ph_ * 160
    d.arc([CX - er, CY - er, CX + er, CY + er], a0, a1, fill=rc + (int(120 * (1 - ph_)),), width=6)
    d.arc(box(0), a0, a1, fill=PAL["ring"] if not final else PAL["ringfinal"], width=RING_W)
    d.arc(box(-6), a0, a1, fill=(230, 255, 255), width=4)
    for e_ in (gc - g / 2, gc + g / 2):
        px, py = CX + (R + RING_W / 2) * math.cos(e_), CY + (R + RING_W / 2) * math.sin(e_)
        d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=(255, 255, 255), outline=PAL["accent"], width=5)
    for (bt, bx, by) in bursts:
        age = sim_.t - bt
        if 0 <= age < 0.5:
            rad = 30 + age * 700
            d.ellipse([bx - rad, by - rad, bx + rad, by + rad], outline=PAL["accent"] + (int(255 * (1 - age / 0.5)),), width=14)
            rad2 = 20 + age * 400
            d.ellipse([bx - rad2, by - rad2, bx + rad2, by + rad2], outline=(255, 255, 255, int(200 * (1 - age / 0.5))), width=6)
    show = winner is None or t < win_frame_t
    if show:
        for b in sim_.alive():
            tr = b.get("trail", [])
            for k in range(1, len(tr)):
                a = int(140 * k / len(tr)); d.line([tr[k - 1], tr[k]], fill=PAL["accent"] + (a,), width=int(4 + 30 * k / len(tr)))
        for p in sparks:
            a = int(255 * (1 - (sim_.t - p[4]) / 0.35))
            d.line([(p[0], p[1]), (p[0] - p[2] * 0.03, p[1] - p[3] * 0.03)], fill=(180, 250, 255, a), width=4)
    for b in sim_.balls:
        if not show and b["state"] == "in": continue
        if b["state"] == "out" and b["y"] > H + 150: continue
        x, y = int(b["x"]) - BR, int(b["y"]) - BR
        if b["state"] == "out":
            im.paste(fade[b["i"]], (x, y), fade[b["i"]]); continue
        wob = int(round(18 * math.sin(math.radians(b["ang"])) / ROT_STEP)) * ROT_STEP
        sp = rots[b["i"]][max(-21, min(21, wob))]
        im.paste(sp, (x, y), sp)
    d = ImageDraw.Draw(im, "RGBA")
    if show:
        for b in sim_.alive():
            text_c(d, (int(b["x"]), int(b["y"]) + BR + 20), ITEMS[b["i"]][1].upper(), font(24), sw=4)
    for p in glitter:
        if sim_.t - p[6] < 1.6:
            a = int(255 * max(0, 1 - (sim_.t - p[6]) / 1.6))
            sparkle(d, p[0], p[1], p[5], a) if p[5] > 11 else d.rectangle([p[0] - p[5] / 2, p[1] - p[5] / 2, p[0] + p[5] / 2, p[1] + p[5] / 2], fill=p[4] + (a,))
    # HUD
    text_c(d, (W // 2, 185), TITLE[0], font(110), fill=(255, 255, 255), sw=10, stroke=PAL["stroke"])
    text_c(d, (W // 2, 285), TITLE[1], font(50), fill=GOLD, sw=7)
    pulse = eliminated and sim_.t - eliminated[-1][0] < 0.25
    text_c(d, (W // 2, 370), f"{total - len(eliminated)} / {total} LEFT", font(56) if pulse else font(46), sw=6)
    if show:
        for k, (et, ei) in enumerate(reversed(eliminated[-3:])):
            col = GOLD if k == 0 and sim_.t - et < 1.5 else (220, 210, 190)
            text_c(d, (W // 2, 1440 + k * 58), f"✖ {ITEMS[ei][1].upper()} IS OUT", font(40) if k == 0 else font(32), fill=col, sw=5)
    if t < 5 and winner is None:
        text_c(d, (W // 2, 1640), CFG["hint"], font(46), sw=6)
    if final:
        fs = 1 + 0.08 * beat
        text_c(d, (W // 2, 1640), "FINAL BATTLE!", font(int(70 * fs)), fill=(255, 90, 40), sw=8)
    if winner is not None and t >= win_frame_t:
        p = min(1, (t - win_frame_t) / 0.5); e = 1 - (1 - p) ** 3
        im = Image.alpha_composite(im.convert("RGBA"), Image.new("RGBA", (W, H), PAL["bottom"] + (int(175 * e),))).convert("RGB")
        ct0 = t - win_frame_t
        rl_ = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr_ = ImageDraw.Draw(rl_)
        for k in range(16):
            a = ct0 * 0.6 + k * math.pi / 8
            dr_.polygon([(W // 2, CY), (W // 2 + 1400 * math.cos(a - .09), CY + 1400 * math.sin(a - .09)), (W // 2 + 1400 * math.cos(a + .09), CY + 1400 * math.sin(a + .09))], fill=PAL["accent"] + (int(50 * e),))
        im = Image.alpha_composite(im.convert("RGBA"), rl_).convert("RGB")
        r = int(BR + (170 - BR) * e)
        big = face_sprite(ITEMS[winner][0], r, outline=GOLD)
        im.paste(big, (W // 2 - r, CY - r), big)
        d = ImageDraw.Draw(im, "RGBA"); ct = t - win_frame_t
        for c in confetti:
            cy = (c["y"] + c["vy"] * ct) % (H + 40) - 20; cx = c["x"] + c["vx"] * ct + 30 * math.sin(ct * 3 + c["ph"])
            w_ = c["s"] * abs(math.cos(ct * 5 + c["ph"])) + 3
            d.rectangle([cx - w_ / 2, cy - c["s"] / 2, cx + w_ / 2, cy + c["s"] / 2], fill=c["c"])
        if p >= 1:
            s = 1 + 0.05 * math.sin(ct * 6)
            text_c(d, (W // 2, CY - 350), "WINNER!", font(int(120 * s)), fill=GOLD, sw=10)
            text_c(d, (W // 2, CY + 255), ITEMS[winner][1].upper(), font(60), sw=8)
            if ct > 1.2:
                text_c(d, (W // 2, CY + 380), CFG.get("next", "What should battle next?"), font(46), sw=6)
                text_c(d, (W // 2, CY + 445), "Comment below!", font(46), fill=GOLD, sw=6)
        if ct > WIN_HOLD: break
    fa = max(0.0, 1 - (sim_.t - flash_t) / 0.18)
    if fa > 0 and winner is None:
        im = Image.blend(im.convert("RGB"), Image.new("RGB", (W, H), (255, 120, 220)), 0.35 * fa)
    if sim_.t < shake_until and winner is None:
        k_ = (shake_until - sim_.t) / 0.35 * 18
        sh = Image.new("RGB", (W, H), (4, 4, 4)); sh.paste(im.convert("RGB"), (int(rng.uniform(-k_, k_)), int(rng.uniform(-k_, k_)))); im = sh
    if winner is not None and t >= win_frame_t:
        pass
    ff.stdin.write(im.convert("RGB").tobytes()); frame += 1
ff.stdin.close(); ff.wait()
dur = frame / FPS
sim = sim_
COUNTRIES = ITEMS
# ---------------------------------------------------------------- audio
SR = 44100
audio = np.zeros(int(SR * (dur + 3)), np.float32)


def add(sig, at):
    i = int(at * SR); j = min(len(audio), i + len(sig))
    if i < len(audio): audio[i:j] += sig[:j - i]


def tone(f, L=0.22, v=0.25, decay=14):
    tt = np.arange(int(SR * L)) / SR
    env = np.exp(-tt * decay) * np.minimum(1, tt * 400)
    return (v * env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)
                       + 0.12 * np.sin(6 * np.pi * f * tt))).astype(np.float32)


# public-domain melodies
N = {"G3": 196.0, "A3": 220.0, "A#3": 233.1, "B3": 246.9, "C4": 261.6, "C#4": 277.2, "D4": 293.7, "D#4": 311.1, "E4": 329.6,
     "F4": 349.2, "F#4": 370.0, "G4": 392.0, "G#4": 415.3, "A4": 440.0, "B4": 493.9, "C5": 523.3, "D5": 587.3, "E5": 659.3,
     "F5": 698.5, "F#5": 740.0, "G5": 784.0, "A5": 880.0, "B5": 987.8}
MELS = {
 "sakura": "A4 A4 B4 A4 A4 B4 A4 B4 C5 B4 A4 B4 A4 F4 E4 C4 E4 F4 E4 E4 C4 B3",
 "greensleeves": "A4 C5 D5 E5 F5 E5 D5 B4 G4 A4 B4 C5 A4 A4 G#4 A4 B4 G#4 E4 A4 C5 D5 E5 F5 E5 D5 B4 G4 A4 B4 C5 B4 A4 G#4 F#4 G#4 A4 A4",
 "ode": "E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 D4 D4 E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 D4 C4 C4",
 "mountain": "A3 B3 C4 D4 E4 C4 E4 D#4 B3 D#4 D4 A#3 D4 A3 B3 C4 D4 E4 C4 E4 A4 G4 E4 C4 E4 G4",
 "danube": "D4 D4 F#4 A4 A4 A5 A5 F#5 F#5 D4 D4 F#4 A4 A4 A5 A5 G5 G5 C#4 C#4 E4 B4 B4 B5 B5 G5 G5",
 "jingle": "E4 E4 E4 E4 E4 E4 E4 G4 C4 D4 E4 F4 F4 F4 F4 F4 E4 E4 E4 E4 D4 D4 E4 D4 G4",
 "twinkle": "C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4 G4 G4 F4 F4 E4 E4 D4 G4 G4 F4 F4 E4 E4 D4",
 "cancan": "D4 D4 E4 G4 F#4 E4 A4 A4 A4 B4 F#4 G4 E4 E4 E4 G4 F#4 E4 D4 D5 C#4 B3 A3 B3 E4 F#4 D4",
}
MEL = MELS[CFG.get("melody", "ode")].split()
last = -1; note = 0
win_sim_t = sim.t if winner is None else next(e[0] for e in reversed(sim.events) if e[1] == "elim")
for (et, kind, bi, mag) in sim.events:
    if et > win_sim_t + 0.01:
        continue
    if kind == "bounce":
        if et - last < 0.075:
            continue
        last = et
        f = N[MEL[note % len(MEL)]] * (2 if N[MEL[note % len(MEL)]] < 600 else 1)            # one octave up = brighter "pling"
        add(tone(f, 0.25, 0.22), et); note += 1
    elif kind == "clack":
        tt = np.arange(int(SR * 0.04)) / SR
        add((0.08 * np.exp(-tt * 120) * np.random.default_rng(int(et * 1000)).standard_normal(len(tt))).astype(np.float32), et)
    elif kind == "elim":
        L = 0.5; tt = np.arange(int(SR * L)) / SR
        f = 900 * np.exp(-tt * 4.5); ph = 2 * np.pi * np.cumsum(f) / SR
        add((0.28 * np.exp(-tt * 4) * np.sign(np.sin(ph))).astype(np.float32), et)
        add(tone(110, 0.35, 0.35, 9), et)
# fanfare
ft = win_frame_t
for k, f in enumerate([523.3, 659.3, 784.0]):
    add(tone(f, 0.3, 0.3, 6), ft + k * 0.13)
for f in [523.3, 659.3, 784.0, 1046.5]:
    add(tone(f, 2.2, 0.2, 1.6), ft + 0.45)
audio = audio[:int(SR * dur)]
audio /= max(1e-6, np.abs(audio).max()) / 0.85
with wave.open("audio_" + os.path.basename(OUT) + ".wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((audio * 32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "video_" + os.path.basename(OUT) + ".mp4", "-i", "audio_" + os.path.basename(OUT) + ".wav", "-c:v", "copy",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], check=True)
print("done", round(dur, 1), "s, winner", COUNTRIES[winner][1])
