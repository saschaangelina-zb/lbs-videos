"""Skye: 5 min away - ep. 3, Christmas dinner. Maddie waits in the cafe, the clock runs 7:00 PM -> 11:59 PM,
Skye keeps texting excuses, Maddie's cocoa goes cold and she falls asleep. Skye finally slides in: "Am I early?"
Experiment: back to a story set (cafe) after 6 days of neutral backgrounds at ~250 views; best series (Skye); girls duo."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-21"
DUR = 12.0; S = 6
ST = stage.get("cafe")
MX, KX = 64, 142                     # set-x Maddie / Skye (final)
GREEN = (120, 200, 110); GREENB = (205, 240, 190); REDB = (255, 205, 200); GOLD = (255, 212, 71)
ARR = 9.0                            # Skye arrives
ASK = 10.6
CLOCK = [(0.0, "7:00 PM"), (1.9, "7:30 PM"), (3.6, "8:45 PM"), (5.3, "10:15 PM"), (7.0, "11:59 PM")]
TEXTS = [(0.7, 1.9, "Skye: 5 min away!"), (2.1, 3.6, "Skye: On the bus!"), (3.8, 5.3, "Skye: Almost there!"),
         (5.5, 7.0, "Skye: Choosing shoes.")]
MUG = pg.icon("mug", 2 * S); SPARK = pg.icon("sparkle", 6)


def clock(t):
    s = CLOCK[0][1]
    for (t0, v) in CLOCK:
        if t >= t0: s = v
    return s


def render(t):
    cam = stage.cam(t, DUR, 6, 14); im = ST.back(t, cam)
    d = ImageDraw.Draw(im); tx = ST.x(103, cam); ty = ST.feet - 46 * S
    d.rectangle([tx - 3 * S, ty, tx + 3 * S, ST.feet - S], fill=(110, 72, 52), outline=INK, width=S)
    d.rectangle([tx - 16 * S, ST.feet - 3 * S, tx + 16 * S, ST.feet], fill=(110, 72, 52), outline=INK, width=S)
    asleep = 7.2 < t < ARR + 0.3
    talk_m = 0.2 < t < 0.7 or ARR + 0.5 < t < ARR + 1.3
    mst = "blink" if asleep else pg.blink_state(t, 5, talk_m)
    shake = int(math.sin(t * 50) * 5) if ARR + 0.3 < t < ARR + 0.7 else 0
    ST.put(im, "maddie", S, MX + shake / S, cam, state=mst, bob=10 if ARR + 0.3 < t < ARR + 0.6 else 0)
    if t > ARR:                                                             # Skye slides in from the right
        p = min(1, (t - ARR) / 0.45); sx = 250 - (250 - KX) * back_out(p)
        ST.put(im, "skye", S, sx, cam, state=pg.blink_state(t, 9, ARR + 0.4 < t < ARR + 1.4),
               bob=abs(math.sin(t * 10)) * 10 if p < 1 else 0)
    d = ImageDraw.Draw(im)
    d.ellipse([tx - 22 * S, ty - 3 * S, tx + 22 * S, ty + 3 * S], fill=(240, 228, 214), outline=INK, width=S)
    mx = tx - MUG.width // 2 + 2 * S; my = ty - MUG.height + S
    im.alpha_composite(MUG, (mx, my))
    heat = max(0, 1 - max(0, t - 2.0) / 3.0)
    for k in range(3):
        if heat <= 0: break
        for j in range(4):
            y = my - 2 * S - j * 4 * S - ((t * 40) % (4 * S)); x = mx + (5 + k * 6) * S + int(math.sin(t * 3 + j + k) * S)
            d.rectangle([x, y, x + S * 2 - 1, y + S * 2 - 1], fill=(255, 255, 255, int(150 * heat)))
    if t > 5.5:
        for k in range(6): d.rectangle([mx + (4 + k * 3) * S, my + 7 * S, mx + (6 + k * 3) * S - 1, my + (10 + k % 2 * 3) * S], fill=(190, 235, 250))
    if asleep:
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1; zx = ST.x(MX, cam) + 22 * S + int(ph * 12 * S); zy = ST.feet - 136 * S - int(ph * 16 * S)
            text_raw(d, zx, zy, "z", int(40 + ph * 30), WHITE, sh=INK, off=4)
    if t > ARR + 0.3:                                                       # sparkles around Skye's new look
        for k in range(5):
            a = t * 2 + k * 1.26; r = 60 * S
            im.alpha_composite(SPARK, (int(ST.x(KX, cam) + math.cos(a) * r * 0.6), int(ST.feet - 70 * S + math.sin(a) * r * 0.7)))
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    a = back_out(min(1, t / 0.25))
    text_raw(d, W / 2, 95 - int(25 * (1 - a)), "Skye said:", 76, WHITE, sh=INK, off=6)
    text_raw(d, W / 2, 185 - int(25 * (1 - a)), "5 min away!", 116, GREENB, sh=INK, off=9)
    # clock badge
    if t < ARR + 0.3:
        s = clock(t); jump = max([0] + [1 - (t - c) / 0.2 for (c, _) in CLOCK[1:] if 0 <= t - c < 0.2])
        sz = int(76 * (1 + 0.2 * jump)); tw = pg.text_w(d, s, sz); col = GOLD if t < 7.0 else (255, 120, 120)
        d.rounded_rectangle([W / 2 - tw / 2 - 36, 350, W / 2 + tw / 2 + 36, 362 + sz + 28], 24, fill=INK, outline=col, width=6)
        text_raw(d, W / 2, 364, s, sz, col)
    if 0.2 < t < 0.7: bubble(d, W / 2 - 120, 520, "Maddie: Where are you?", 54, fill=REDB)
    for (t0, t1, s) in TEXTS:
        if t0 < t < t1: bubble(d, W / 2 + 80, 520, s, int(40 + 16 * back_out(min(1, (t - t0) / 0.2))), fill=GREENB)
    if 7.0 < t < ARR: bubble(d, W / 2, 520, "Christmas dinner: cancelled.", 52, fill=REDB)
    if t > ARR + 0.3: bubble(d, W / 2 + 60, 360, "Skye: Am I early?", int(44 + 18 * back_out(min(1, (t - ARR - 0.3) / 0.2))), fill=GREENB)
    if t > ASK: pg.name_pill(d, W / 2, 540, "Are you Skye or Maddie?", (200, 66, 56), max(8, int(58 * back_out(min(1, (t - ASK) / 0.25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0.05, 1.0, 2.6, 4.2, 6.0, 7.8, 9.2, 10.0, 11.5], os.path.join(out, OUT + "_sheet.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=108, mood="cute", seed=21,
                 sfx=[(.05, "pop")] + [(c, "tick") for (c, _) in CLOCK[1:]] + [(t0, "pop") for (t0, _, _) in TEXTS] +
                     [(7.0, "sad"), (ARR, "swoosh_up"), (ARR + 0.3, "boing"), (ARR + 0.35, "ding"), (ASK, "pop")],
                 duck=[(7.0, 8.4)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
