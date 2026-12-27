"""AD (ad phase 22 Dec 2026 - 4 Jan 2027): "Tag your bestie" - girl DUOS.
Frame 1 = two real cases big side by side (learning: big real case in frame 1 wins).
3 duos (1, 2, 3) -> easy number comment + tag a friend. End card: all 5 girl cases + peglas.com.
Built from assets/cases/<key>.png (unchanged).  Usage: render|sheet"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg
from pg import W, H, INK, WHITE, text_raw, back_out

OUT = "peglas_2026-12-27_ad_tag_your_bestie"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
DUOS = [("sasha", "skye", "The selfie one + the late one"),
        ("ivy", "sienna", "The artist + the dancer"),
        ("maddie", "sasha", "The honest one + the iconic one")]
SEG = 3.2
END_T = SEG * len(DUOS)
DUR = END_T + 2.8
CELL = 44
GIRLS = ["sasha", "sienna", "skye", "ivy", "maddie"]


def sc(im, f):
    return im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)


CASES = {k: Image.open(os.path.join(ROOT, "assets", "cases", k + ".png")).convert("RGBA") for k in GIRLS}
BIG = {k: sc(v, 1.12) for k, v in CASES.items()}
SMALL = {k: sc(v, 0.52) for k, v in CASES.items()}
SPR = {k: pg.sprite(k, 3) for k in GIRLS}
SPRB = {k: pg.sprite(k, 3, "blink") for k in GIRLS}


def bands(d, cols, y0s=(1290, 1530)):
    for y in y0s:
        for r in range(2):
            for c in range(W // CELL + 1):
                if (c + r) % 2 == 0:
                    col = cols[0] if c * CELL < W / 2 or len(cols) == 1 else cols[1]
                    d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=col)


def shadow(im, x, y, w):
    sh = Image.new("RGBA", (int(w), 46), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, int(w), 46], fill=(0, 0, 0, 40))
    im.alpha_composite(sh, (int(x - w / 2), int(y)))


def sparkles(d, cx, cy, t, n=8, r=300, col=pg.GOLD):
    for i in range(n):
        a = i * 2 * math.pi / n + t * 1.7; rr = r + math.sin(t * 5 + i) * 30
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.4; s = 9 + 7 * abs(math.sin(t * 6 + i))
        d.rectangle([x - s, y - 3, x + s, y + 3], fill=col); d.rectangle([x - 3, y - s, x + 3, y + s], fill=col)


def render(t):
    im = Image.new("RGBA", (W, H), WHITE + (255,)); d = ImageDraw.Draw(im)
    if t < END_T:
        i = int(t // SEG); lt = t - i * SEG
        a, b, line = DUOS[i]
        bands(d, (pg.COL[a], pg.COL[b]))
        text_raw(d, W / 2, 110, "Tag your bestie", 92, INK, sh=WHITE, off=4)
        # first duo is fully visible in frame 1 (hook); later duos pop in
        p = 1.0 if i == 0 else back_out(min(1, lt / 0.3))
        pg.name_pill(d, W / 2, 235, str(i + 1) + ". " + line, pg.COL[a], max(8, int(48 * p)))
        for j, (k, cx) in enumerate(((a, 285), (b, 795))):
            cs = BIG[k]
            y = 400 + (1 - p) * (900 if j == 0 else 1100) + math.sin(t * 3 + j * 1.6) * 9
            shadow(im, cx, y + cs.height - 34, cs.width - 70)
            im.alpha_composite(cs, (int(cx - cs.width / 2), int(y)))
            hop = abs(math.sin(t * 4 + j * 1.3)) * 14
            s = SPRB[k] if ((t + j * 0.7) % 2.4) > 2.25 else SPR[k]
            sx = cx + (-125 if j == 0 else 125)
            shadow(im, sx, 1640, 160)
            im.alpha_composite(s, (int(sx - s.width / 2), int(1660 - s.height - hop)))
        d = ImageDraw.Draw(im)
        for j, (k, cx) in enumerate(((a, 285), (b, 795))):
            pg.name_pill(d, cx, 345, k.capitalize(), pg.COL[k], max(8, int(46 * p)))
        if lt < 0.45 and i > 0: sparkles(d, W / 2, 800, lt, 10, 380)
        return im.convert("RGB")
    lt = t - END_T                                         # end card: all 5 girl cases
    bands(d, (pg.COL["sasha"], pg.COL["sienna"]), (1530,))
    a = back_out(min(1, lt / 0.3))
    text_raw(d, W / 2, 170, "Which duo", max(8, int(96 * a)), INK)
    text_raw(d, W / 2, 290, "are you?", max(8, int(120 * a)), pg.COL["sasha"], sh=INK, off=8)
    text_raw(d, W / 2, 420, "Comment a number", max(8, int(52 * a)), INK)
    for j, k in enumerate(GIRLS):
        cs = SMALL[k]; q = back_out(max(0, min(1, (lt - 0.15 - j * 0.08) / 0.3)))
        cx = 120 + j * 210; y = 560 + (1 - q) * 1300 + math.sin(t * 3 + j) * 8
        shadow(im, cx, y + cs.height - 20, cs.width - 40)
        im.alpha_composite(cs, (int(cx - cs.width / 2), int(y)))
    d = ImageDraw.Draw(im)
    if lt > 0.7: pg.name_pill(d, W / 2, 1150, "peglas.com", INK, max(8, int(76 * back_out(min(1, (lt - 0.7) / 0.25)))))
    if lt > 0.9: text_raw(d, W / 2, 1290, "Link in bio", max(8, int(56 * back_out(min(1, (lt - 0.9) / 0.25)))), INK)
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:2] == ["sheet"]:
        pg.sheet(render, [0.0, 1.5, SEG + 0.1, SEG + 1.0, 2 * SEG + 0.15, 2 * SEG + 2.0, END_T + 0.1, END_T + 0.5,
                          END_T + 1.2, DUR - 0.1], os.path.join(out, OUT + "_sheet.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        sfx = [(0.05, "ding")] + [(i * SEG, "pop") for i in range(1, len(DUOS))] + [(END_T, "swoosh_up"), (END_T + 0.7, "ding")]
        pg.music(DUR, wav, bpm=118, mood="cute", seed=27, sfx=sfx)
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
