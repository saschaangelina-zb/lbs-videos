"""Enzo falls in love every week (ep. 1): "Every day." Mon-Fri a new girl walks into the cafe, Enzo: "She is the one."
Weekend punchline: he falls in love with his black coffee."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-11"
DUR = 11.5; S = 6
ST = stage.get("cafe")
EX, GX, OFF = 62, 150, 236            # set-x of Enzo / the girl / off-screen right
PINK = (255, 120, 180); BROWN = (205, 150, 100); GOLD = (255, 212, 71)
T0, STEP = 1.0, 1.25                  # Monday starts at T0, one day per STEP
DAYS = [("Monday", "sasha", "She is the one."), ("Tuesday", "sienna", "No, SHE is the one."),
        ("Wednesday", "skye", "Okay. This time for real."), ("Thursday", "ivy", "Marry me?"),
        ("Friday", "maddie", "Soulmate. 100 %.")]
WK = T0 + STEP * len(DAYS)            # weekend starts (7.25)
HEART = pg.icon("heart", 3 * S); HEART_S = pg.icon("heart", 2 * S)
MUG = pg.icon("mug", 3 * S)


def day(t):
    i = int((t - T0) // STEP)
    return i if T0 <= t < WK else (-1 if t < T0 else len(DAYS))


def render(t):
    cam = stage.cam(t, DUR, 16, 30); im = ST.back(t, cam)
    i = day(t)
    # the girl of the day slides in from the right and out again
    if 0 <= i < len(DAYS):
        p = (t - T0 - i * STEP) / STEP
        if p < 0.2: gx = OFF + (GX - OFF) * pg.eout(p / 0.2)
        elif p > 0.86: gx = GX + (OFF - GX) * pg.ease((p - 0.86) / 0.14)
        else: gx = GX
        ST.put(im, DAYS[i][1], S, gx, cam, state=pg.blink_state(t, 3 + i))
    # Enzo: talks at the start of each day
    talking = (0 <= i < len(DAYS) and 0.25 < (t - T0 - i * STEP) / STEP < 0.8) or (WK + 0.5 < t < WK + 2.0)
    smitten = 0 <= i < len(DAYS) or t >= WK
    bob = int(abs(math.sin(t * 7)) * 3 * S) if smitten and not talking else 0
    ST.put(im, "enzo", S, EX, cam, state=pg.blink_state(t, 1, talking), bob=bob)
    ex = ST.x(EX, cam)
    # weekend: his coffee, held up like a treasure
    if t >= WK:
        q = back_out(min(1, (t - WK) / 0.35))
        m = MUG.resize((max(1, int(MUG.width * q)), max(1, int(MUG.height * q))), Image.NEAREST)
        im.alpha_composite(m, (ex + 46 * S - m.width // 2, ST.feet - 46 * S - m.height // 2))
    # hearts pop above Enzo's head on every crush
    if smitten:
        base = T0 + i * STEP if i < len(DAYS) else WK
        k = min(1, (t - base) / 0.3); z = back_out(k) * (1 + 0.08 * math.sin(t * 12))
        hh = HEART.resize((max(1, int(HEART.width * z)), max(1, int(HEART.height * z))), Image.NEAREST)
        hx = ex + (46 * S if t >= WK else 0); hy = ST.feet - (76 if t >= WK else 136) * S
        im.alpha_composite(hh, (hx - hh.width // 2, hy - hh.height // 2))
        for j in range(4):                                   # small floating hearts
            ph = ((t - base) * 0.9 + j * 0.25) % 1.0
            x = hx + int(math.sin(j * 2.1 + t * 3) * (10 if t >= WK else 22) * S); y = hy - int(ph * 40 * S)
            if ph < 0.85: im.alpha_composite(HEART_S, (x - HEART_S.width // 2, y))
    ST.front(im, t, cam)
    d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 120, "Enzo falls in love", 80, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 210, "every. single. day.", 100, PINK, sh=INK, off=8)
    # day badge
    if i >= 0:
        lab = DAYS[i][0] if i < len(DAYS) else "The weekend"
        st0 = T0 + i * STEP if i < len(DAYS) else WK
        z = 1 + 0.2 * max(0, 1 - (t - st0) / 0.25); sz = int(76 * z); tw = pg.text_w(d, lab, sz)
        col = GOLD if i < len(DAYS) else BROWN
        d.rounded_rectangle([W / 2 - tw / 2 - 36, 370, W / 2 + tw / 2 + 36, 382 + sz + 28], 24, fill=INK, outline=col, width=6)
        text_raw(d, W / 2, 384, lab, sz, col)
    if t < T0:
        bubble(d, W / 2 - 120, 560, "Enzo: I am done with love.", int(30 + 22 * back_out(min(1, (t - .1) / .25))), fill=BROWN)
    elif i < len(DAYS):
        p = (t - T0 - i * STEP) / STEP
        if 0.2 < p < 0.95: bubble(d, W / 2 - 120, 560, "Enzo: " + DAYS[i][2], 54, fill=BROWN)
    else:
        bubble(d, W / 2 - 60, 560, "Enzo: You never leave me.", int(30 + 24 * back_out(min(1, (t - WK - .3) / .25))), fill=BROWN)
        if t > WK + 2.2:
            pg.name_pill(d, W / 2, 800, "Which day are you?", (225, 90, 150), max(8, int(56 * back_out(min(1, (t - WK - 2.2) / .25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 0.6, 1.1, 1.8, 3.0, 4.3, 5.6, 6.9, 7.5, 8.3, 9.8, 11.3], os.path.join(out, OUT + "_sheet.png"))
        render(11.3).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=104, mood="cozy", seed=31,
                 sfx=[(.1, "pop")] + [(T0 + k * STEP, "whoosh") for k in range(len(DAYS))]
                     + [(T0 + k * STEP + .25, "ding") for k in range(len(DAYS))]
                     + [(WK, "swoosh_up"), (WK + .3, "ding"), (WK + 2.2, "pop")],
                 duck=[(WK, WK + 0.6)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
