"""Enzo falls in love every single day (ep. 2). POV: Enzo sees YOU. Love meter fills, he offers coffee,
you say you do not drink coffee -> hearts break -> "Then I will learn to make tea." -> meter 999 %.
Neutral background studio_enzo (pastel checker) with December snow, Enzo solo at scale 7 (one big face)."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-18"
DUR = 12.0; S = 7; EX = 110
ST = stage.get("studio_enzo"); ST.particles = "snow"
PINK = (237, 74, 164); PINKB = (255, 190, 220); GOLD = (255, 212, 71); BROWN = (112, 78, 70)
HEART = pg.icon("heart", 12); HEART_S = pg.icon("heart", 8); BROKEN = pg.icon("broken", 9); LATTE = pg.icon("latte", 10)
NO, TEA = 6.4, 8.6          # you say no / he answers


def meter_val(t):
    if t < 0.6: return 0
    if t < 2.4: return 35 * pg.eout((t - 0.6) / 1.0)
    if t < 4.4: return 35 + 30 * pg.eout((t - 2.4) / 0.8)
    if t < NO + 0.9: return 65 + 25 * pg.eout((t - 4.4) / 0.8)
    if t < TEA: return 90 * (1 - pg.eout((t - NO - 0.9) / 0.4))
    return 999 * pg.eout((t - TEA) / 1.2)


def meter(d, t):
    v = meter_val(t); x0, x1, y0, y1 = 150, W - 150, 400, 470
    shake = int(math.sin(t * 60) * 10) if NO + 0.9 < t < NO + 1.5 else 0
    x0 += shake; x1 += shake
    d.rounded_rectangle([x0, y0, x1, y1], 20, fill=WHITE, outline=INK, width=6)
    f = min(1, v / 100)
    if f > 0.02: d.rounded_rectangle([x0 + 10, y0 + 10, x0 + 10 + (x1 - x0 - 20) * f, y1 - 10], 12, fill=PINK)
    lab = "Love meter: 0%" if NO + 0.9 < t < TEA else ("Love meter: 999%" if t > TEA + 1.0 else "Love meter")
    text_raw(d, W / 2 + shake, y0 + 9, lab, 46, INK if f < 0.55 else WHITE, sh=None if f < 0.55 else INK, off=3)


def hearts(im, t):
    r = random.Random(4)
    for i in range(14):
        t0 = 0.6 + i * 0.5 if i < 10 else TEA + (i - 10) * 0.15
        if t < t0: continue
        if t0 < NO + 0.9 <= t and i < 10:       # hearts break at "no"
            if t > NO + 1.7: continue
            ang = r.uniform(0, 6.28); x = r.uniform(130, W - 260); y = r.uniform(720, 1300)
            im.alpha_composite(BROKEN, (int(x), int(y + (t - NO - 0.9) ** 2 * 900))); continue
        ang = r.uniform(0, 6.28); x = r.choice((r.uniform(60, 300), r.uniform(W - 400, W - 170))); y = r.uniform(760, 1500)
        a = t - t0; yy = y - a * 40 + math.sin(a * 3 + i) * 12
        sp = HEART if i % 2 else HEART_S
        q = back_out(min(1, a / 0.3)); s2 = sp.resize((max(1, int(sp.width * q)), max(1, int(sp.height * q))), Image.NEAREST)
        im.alpha_composite(s2, (int(x), int(yy)))
    if t > TEA:                                 # heart rain
        for i in range(26):
            x = (i * 97) % (W - 120); y = ((t - TEA) * 700 + i * 173) % (H + 200) - 200
            if y < 480: continue
            im.alpha_composite(HEART_S, (int(x), int(y)))


def render(t):
    cam = stage.cam(t, DUR, 14, 24); im = ST.back(t, cam)
    talking = any(a < t < a + 0.7 for a in (0.7, 2.5, 4.5, TEA + 0.1))
    st = pg.blink_state(t, 5, talking)
    if NO + 0.9 < t < NO + 1.6: st = "blink"     # heartbreak: eyes shut
    bob = abs(math.sin(t * 7)) * 14 if t > TEA else 0
    hearts(im, t)
    ST.put(im, "enzo", S, EX, cam, state=st, bob=bob)
    if 4.4 < t < NO + 0.9:                       # he holds out a coffee
        im.alpha_composite(LATTE, (ST.x(EX, cam) + 250, ST.feet - 520))
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    a = back_out(min(1, t / 0.25))
    text_raw(d, W / 2, 95 - int(25 * (1 - a)), "POV: Enzo sees you", 78, INK, sh=WHITE, off=5)
    text_raw(d, W / 2, 190 - int(25 * (1 - a)), "for the first time", 92, PINK, sh=INK, off=8)
    meter(d, t)
    if 0.7 < t < 2.4: bubble(d, W / 2, 530, "Wait.", 74)
    elif 2.4 < t < 4.4: bubble(d, W / 2, 530, "Hi. I am Enzo.", 66)
    elif 4.4 < t < NO: bubble(d, W / 2, 530, "Coffee? My treat.", 66)
    elif NO < t < TEA: bubble(d, W / 2, 530, "You: I do not drink coffee.", 60, fill=PINKB, maxw=820)
    elif t > TEA and t < 10.6: bubble(d, W / 2, 530, "Then I will learn to make tea.", 54, maxw=940)
    if t > 10.6:
        q = max(8, int(66 * back_out(min(1, (t - 10.6) / 0.25))))
        pg.name_pill(d, W / 2, 540, "Would you say yes?", PINK, q)
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.2, 3.0, 5.2, 7.0, 7.6, 9.2, 10.2, 11.5], os.path.join(out, OUT + "_sheet.png"))
        render(5.2).resize((540, 960)).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=96, mood="cozy", seed=18,
                 sfx=[(.05, "pop"), (0.7, "ding")] + [(0.6 + i * 0.5, "pop") for i in range(10)] + [(4.4, "coin"), (NO, "whoosh"),
                      (NO + 0.9, "boing"), (TEA, "ding"), (TEA + 0.3, "coin"), (10.6, "pop")], duck=[(NO + 0.8, TEA)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
