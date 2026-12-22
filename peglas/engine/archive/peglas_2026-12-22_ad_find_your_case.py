"""AD (2-week sales test from 22 Dec 2026): "Find your Peglas case" - girls edition.
Hook: five cases fly in. Then one case per girl on a white background with her checker bands (same look as the
case itself), the character hops out of the case, one relatable line. End: all five cases + peglas.com."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg
from pg import W, H, INK, WHITE, text_raw, back_out

OUT = "peglas_2026-12-22_ad"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
KEYS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["sasha", "sienna", "skye", "ivy", "maddie"]
LINES = {"sasha": "For the selfie queen", "sienna": "For the dance floor girl", "skye": "For the always-late bestie",
         "ivy": "For the thrift addict", "maddie": "For the mom friend", "enzo": "For the hopeless romantic",
         "jaylen": "For the game day guy", "blaze": "For the chaos friend", "mateo": "For the one who replies k.",
         "kenzo": "For the sneakerhead"}
HOOK, SEG = 1.4, 1.8
END = HOOK + SEG * len(KEYS)
DUR = END + 3.0

CASE = {k: Image.open(os.path.join(ROOT, "assets", "cases", k + ".png")).convert("RGBA") for k in KEYS}
BIG = {k: im.resize((int(im.width * 1.75), int(im.height * 1.75)), Image.LANCZOS) for k, im in CASE.items()}
SMALL = {k: im.resize((int(im.width * 0.56), int(im.height * 0.56)), Image.LANCZOS) for k, im in CASE.items()}
SPR = {k: pg.sprite(k, 5) for k in KEYS}
SPR_B = {k: pg.sprite(k, 5, "blink") for k in KEYS}
CELL = 44


def bands(d, col, y0s=(1180, 1440)):
    for y in y0s:
        for r in range(2):
            for c in range(W // CELL + 1):
                if (c + r) % 2 == 0: d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=col)


def shadow(im, x, y, w):
    sh = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, w, 50], fill=(0, 0, 0, 40))
    im.alpha_composite(sh, (int(x - w / 2), int(y)))


def row(im, t0, t, y, keys):
    n = len(keys); gap = 205; x0 = W / 2 - gap * (n - 1) / 2
    for i, k in enumerate(keys):
        a = back_out(min(1, max(0, (t - t0 - i * 0.08) / 0.35)))
        c = SMALL[k]; x = x0 + i * gap; yy = y + (1 - a) * 1400 + math.sin(t * 3 + i) * 8
        im.alpha_composite(c, (int(x - c.width / 2), int(yy)))


def render(t):
    im = Image.new("RGBA", (W, H), WHITE + (255,)); d = ImageDraw.Draw(im)
    if t < HOOK:                                          # hook: cases fly in
        a = back_out(min(1, t / 0.3))
        text_raw(d, W / 2, 260, "Find your", int(90 * a) + 1, INK)
        text_raw(d, W / 2, 380, "Peglas case", int(130 * a) + 1, pg.COL["sasha"], sh=INK, off=8)
        row(im, 0.15, t, 820, KEYS)
        return im.convert("RGB")
    if t < END:                                           # one case per character
        i = int((t - HOOK) // SEG); k = KEYS[i]; lt = t - HOOK - i * SEG; col = pg.COL[k]
        bands(d, col)
        a = back_out(min(1, lt / 0.32)); out = max(0, (lt - SEG + 0.18) / 0.18)
        c = BIG[k]; cx = W / 2 - 215 + (1 - a) * 900 - out * 1100; cy = 470 + math.sin(lt * 2.4) * 10
        shadow(im, cx, cy + c.height - 30, c.width - 60)
        im.alpha_composite(c, (int(cx - c.width / 2), int(cy)))
        if lt > 0.35:                                     # the character hops out of the case
            p = min(1, (lt - 0.35) / 0.3); hop = math.sin(min(1, p) * math.pi) * 160
            s = SPR_B[k] if 1.2 < lt < 1.32 else SPR[k]
            sx = cx + 480 - out * 1100; sy = 1560 - s.height - hop * (1 if p < 1 else 0) + (1 - p) * 120
            shadow(im, sx, 1530, 220)
            im.alpha_composite(s, (int(sx - s.width / 2), int(sy)))
        d = ImageDraw.Draw(im)
        q = back_out(min(1, lt / 0.25))
        text_raw(d, W / 2, 150, LINES[k], max(8, int(70 * q)), INK, sh=WHITE, off=4)
        pg.name_pill(d, W / 2, 285, k.capitalize(), col, max(8, int(64 * q)))
        return im.convert("RGB")
    lt = t - END                                          # end card
    bands(d, pg.COL[KEYS[0]], (1540,))
    a = back_out(min(1, lt / 0.3))
    text_raw(d, W / 2, 240, "Which one", max(8, int(110 * a)), INK)
    text_raw(d, W / 2, 370, "is yours?", max(8, int(130 * a)), pg.COL[KEYS[0]], sh=INK, off=8)
    row(im, END, t, 700, KEYS)
    d = ImageDraw.Draw(im)
    if lt > 0.6: pg.name_pill(d, W / 2, 1720, "peglas.com", INK, max(8, int(70 * back_out(min(1, (lt - 0.6) / 0.25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True)
    name = OUT + ("_" + sys.argv[3] if len(sys.argv) > 3 else "")
    if sys.argv[1:2] == ["sheet"]:
        pg.sheet(render, [0.1, 0.8, HOOK + 0.15, HOOK + 0.9, HOOK + SEG + 0.5, HOOK + 3 * SEG + 1.0, END + 0.2, END + 1.5, DUR - 0.1],
                 os.path.join(out, name + "_sheet.png"))
    else:
        wav = os.path.join(out, name + ".wav")
        sfx = [(0.15 + i * 0.08, "pop") for i in range(len(KEYS))] + [(HOOK + i * SEG, "whoosh") for i in range(len(KEYS))] \
            + [(HOOK + i * SEG + 0.45, "boing") for i in range(len(KEYS))] + [(END, "swoosh_up"), (END + 0.6, "ding")]
        pg.music(DUR, wav, bpm=116, mood="hype", seed=22, sfx=sfx)
        pg.encode(render, DUR, os.path.join(out, name + ".mp4"), audio=wav); os.remove(wav)
