"""AD (ad phase 22 Dec 2026 - 4 Jan 2027): "Name a better phone case. I will wait." (29 Dec).
Frame 1 = ONE big real case (Mateo) + challenge text + ticking clock.
Then a fast carousel of all 10 real cases (0.72 s each), character pops in beside the case, "Still waiting..." on top.
End: all 10 cases in a 2x5 grid + "You cannot." + peglas.com.
Built from assets/cases/<key>.png (unchanged)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg
from pg import W, H, INK, WHITE, text_raw, back_out

OUT = "peglas_2026-12-29_ad"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
KEYS = ["mateo", "sasha", "kenzo", "skye", "enzo", "ivy", "jaylen", "sienna", "blaze", "maddie"]
HOOK, SEG = 2.0, 0.72
CAR = KEYS[1:]                                     # Mateo is the hook, carousel shows the other 9
END = HOOK + SEG * len(CAR)
DUR = END + 3.0
CELL = 44


def sc(im, f):
    return im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)


CASE = {k: Image.open(os.path.join(ROOT, "assets", "cases", k + ".png")).convert("RGBA") for k in KEYS}
HERO = sc(CASE["mateo"], 1.6)
BIG = {k: sc(im, 1.45) for k, im in CASE.items()}
SMALL = {k: sc(im, 0.5) for k, im in CASE.items()}
SPR = {k: pg.sprite(k, 5) for k in KEYS}


def bands(d, col, y0s=(1240, 1480)):
    for y in y0s:
        for r in range(2):
            for c in range(W // CELL + 1):
                if (c + r) % 2 == 0: d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=col)


def shadow(im, x, y, w):
    sh = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, w, 50], fill=(0, 0, 0, 40))
    im.alpha_composite(sh, (int(x - w / 2), int(y)))


def clock(d, cx, cy, r, t):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=INK, width=10)
    a = t * 2 * math.pi * 1.2 - math.pi / 2
    d.line([cx, cy, cx + math.cos(a) * r * 0.75, cy + math.sin(a) * r * 0.75], fill=INK, width=10)
    d.line([cx, cy, cx, cy - r * 0.45], fill=INK, width=10)
    d.ellipse([cx - 10, cy - 10, cx + 10, cy + 10], fill=INK)


def render(t):
    im = Image.new("RGBA", (W, H), WHITE + (255,)); d = ImageDraw.Draw(im)
    if t < HOOK:                                           # hook: one big case + challenge, readable in frame 1
        col = pg.COL["mateo"]
        bands(d, col, (1440,))
        text_raw(d, W / 2, 130, "Name a better", 100, INK)
        text_raw(d, W / 2, 250, "phone case", 124, col, sh=INK, off=8)
        bob = math.sin(t * 3) * 10; c = HERO
        shadow(im, 430, 410 + c.height - 30, c.width - 60)
        im.alpha_composite(c, (int(430 - c.width / 2), int(410 + bob)))
        d = ImageDraw.Draw(im)
        clock(d, 860, 640, 95, t)
        text_raw(d, 860, 780, "I will", 64, INK, sh=WHITE, off=4)
        text_raw(d, 860, 850, "wait.", 64, INK, sh=WHITE, off=4)
        if t > HOOK - 0.12:
            f = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (t - HOOK + 0.12) / 0.12))); im.alpha_composite(f)
        return im.convert("RGB")
    if t < END:                                            # fast carousel of all 10 cases
        i = int((t - HOOK) // SEG); k = CAR[i]; lt = t - HOOK - i * SEG; col = pg.COL[k]
        bands(d, col)
        a = back_out(min(1, lt / 0.18)); c = BIG[k]
        x = 400 + (1 - a) * 900; y = 420 + math.sin(t * 3) * 8
        shadow(im, x, y + c.height - 30, c.width - 60)
        im.alpha_composite(c, (int(x - c.width / 2), int(y)))
        p = min(1, max(0, (lt - 0.1) / 0.25)); hop = math.sin(p * math.pi) * 120
        s = SPR[k]; sx = 870; sy = 1600 - s.height - hop + (1 - p) * 200
        if p > 0:
            shadow(im, sx, 1570, 200); im.alpha_composite(s, (int(sx - s.width / 2), int(sy)))
        d = ImageDraw.Draw(im)
        text_raw(d, W / 2, 140, "Still waiting" + "." * (1 + int(t * 3) % 3), 84, INK, sh=WHITE, off=4)
        pg.name_pill(d, W / 2, 270, k.capitalize(), col, 60)
        clock(d, 900, 520, 60, t)
        return im.convert("RGB")
    lt = t - END                                           # end card: all 10 cases
    bands(d, pg.COL["mateo"], (1560,))
    a = back_out(min(1, lt / 0.3))
    text_raw(d, W / 2, 150, "You cannot.", max(8, int(120 * a)), pg.COL["mateo"], sh=INK, off=8)
    text_raw(d, W / 2, 290, "Which one is you?", max(8, int(72 * a)), INK)
    gap = 200; x0 = W / 2 - gap * 2
    for j, k in enumerate(KEYS):
        r, cidx = divmod(j, 5); q = back_out(min(1, max(0, (lt - j * 0.05) / 0.3)))
        c = SMALL[k]; x = x0 + cidx * gap; y = 420 + r * 380 + (1 - q) * 1500 + math.sin(t * 3 + j) * 6
        im.alpha_composite(c, (int(x - c.width / 2), int(y)))
    d = ImageDraw.Draw(im)
    if lt > 0.6: pg.name_pill(d, W / 2, 1300, "peglas.com", INK, max(8, int(76 * back_out(min(1, (lt - 0.6) / 0.25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True)
    name = OUT
    if sys.argv[1:2] == ["sheet"]:
        pg.sheet(render, [0.0, 1.0, HOOK + 0.05, HOOK + 0.3, HOOK + SEG * 3 + 0.4, HOOK + SEG * 7 + 0.5,
                          END + 0.1, END + 0.5, END + 1.2, DUR - 0.1], os.path.join(out, name + "_sheet.png"))
    else:
        wav = os.path.join(out, name + ".wav")
        sfx = [(0.3, "ding"), (HOOK - 0.12, "swoosh_up")] + [(HOOK + i * SEG, "pop") for i in range(len(CAR))] \
            + [(END + 0.05, "boing"), (END + 0.6, "ding")]
        pg.music(DUR, wav, bpm=124, mood="hype", seed=29, sfx=sfx)
        pg.encode(render, DUR, os.path.join(out, name + ".mp4"), audio=wav); os.remove(wav)
