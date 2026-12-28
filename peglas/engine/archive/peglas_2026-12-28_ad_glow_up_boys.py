"""AD (ad phase 22 Dec 2026 - 4 Jan 2027): "POV: your phone gets a glow-up" - BOYS EDITION (28 Dec): Kenzo, Jaylen, Blaze, Mateo.
Frame 1 = strong thumbnail: plain grey phone (Before) next to a real Peglas case (After).
Then 4 glow-ups: a plain phone flashes into a Peglas case, the character hops out, one line.
End: all four cases + "Which glow-up is yours?" + peglas.com.
Built from assets/cases/<key>.png (unchanged; the plain phone is only the case silhouette filled grey)."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg
from pg import W, H, INK, WHITE, text_raw, back_out

OUT = "peglas_2026-12-28_ad"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
KEYS = sys.argv[2].split(",") if len(sys.argv) > 2 else ["kenzo", "jaylen", "blaze", "mateo"]
LINES = {"sasha": "For the selfie queen", "sienna": "For the dance floor girl", "skye": "For the always-late bestie",
         "ivy": "For the thrift addict", "maddie": "For the mom friend", "enzo": "For the hopeless romantic",
         "jaylen": "For the game day guy", "blaze": "For the chaos friend", "mateo": "For the one who replies k.",
         "kenzo": "For the sneakerhead"}
HOOK, SEG = 1.7, 1.9
END = HOOK + SEG * len(KEYS)
DUR = END + 3.0
CELL = 44
GREY = (200, 200, 206)


def load(k):
    return Image.open(os.path.join(ROOT, "assets", "cases", k + ".png")).convert("RGBA")


CASE = {k: load(k) for k in KEYS}


def sc(im, f):
    return im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)


def plain(im):
    """Plain phone = silhouette of the case, filled grey, with a dark camera block."""
    p = Image.new("RGBA", im.size, GREY + (255,)); p.putalpha(im.split()[-1])
    d = ImageDraw.Draw(p); d.rounded_rectangle([22, 22, 140, 150], 26, fill=(120, 120, 128, 255))
    for cx, cy in ((58, 58), (104, 58), (58, 112)): d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(40, 40, 48, 255))
    return p


BIG = {k: sc(im, 1.5) for k, im in CASE.items()}
MID = {k: sc(im, 1.2) for k, im in CASE.items()}
SMALL = {k: sc(im, 0.56) for k, im in CASE.items()}
PLAIN_BIG = sc(plain(CASE[KEYS[0]]), 1.5)
PLAIN_MID = sc(plain(CASE[KEYS[0]]), 1.2)
SPR = {k: pg.sprite(k, 5) for k in KEYS}
SPR_B = {k: pg.sprite(k, 5, "blink") for k in KEYS}


def bands(d, col, y0s=(1240, 1480)):
    for y in y0s:
        for r in range(2):
            for c in range(W // CELL + 1):
                if (c + r) % 2 == 0: d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=col)


def shadow(im, x, y, w):
    sh = Image.new("RGBA", (w, 50), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, w, 50], fill=(0, 0, 0, 40))
    im.alpha_composite(sh, (int(x - w / 2), int(y)))


def sparkles(d, cx, cy, t, n=10, r=330, col=pg.GOLD):
    for i in range(n):
        a = i * 2 * math.pi / n + t * 1.7; rr = r + math.sin(t * 5 + i) * 40
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.3; s = 10 + 8 * abs(math.sin(t * 6 + i))
        d.rectangle([x - s, y - 3, x + s, y + 3], fill=col); d.rectangle([x - 3, y - s, x + 3, y + s], fill=col)


def row(im, t0, t, y, keys):
    n = len(keys); gap = 225; x0 = W / 2 - gap * (n - 1) / 2
    for i, k in enumerate(keys):
        a = back_out(min(1, max(0, (t - t0 - i * 0.08) / 0.35)))
        c = SMALL[k]; x = x0 + i * gap; yy = y + (1 - a) * 1400 + math.sin(t * 3 + i) * 8
        im.alpha_composite(c, (int(x - c.width / 2), int(yy)))


def render(t):
    im = Image.new("RGBA", (W, H), WHITE + (255,)); d = ImageDraw.Draw(im)
    k0 = KEYS[0]
    if t < HOOK:                                          # hook: before / after, readable in frame 1
        bands(d, pg.COL[k0], (1500,))
        text_raw(d, W / 2, 150, "POV: his phone", 92, INK)
        text_raw(d, W / 2, 270, "gets a glow-up", 116, pg.COL[k0], sh=INK, off=8)
        bob = math.sin(t * 3) * 8
        p = PLAIN_MID; c = MID[k0]
        shadow(im, 270, 1270, p.width - 40); shadow(im, 810, 1270, c.width - 40)
        im.alpha_composite(p, (int(270 - p.width / 2), int(450 + bob)))
        grow = 1 + 0.05 * math.sin(t * 6)
        cc = sc(c, grow) if grow != 1 else c
        im.alpha_composite(cc, (int(810 - cc.width / 2), int(450 - bob - (cc.height - c.height) / 2)))
        d = ImageDraw.Draw(im)
        pg.name_pill(d, 270, 1340, "Before", (130, 130, 140), 52)
        pg.name_pill(d, 810, 1340, "After", pg.COL[k0], 52)
        sparkles(d, 810, 860, t, 8, 300)
        if t > HOOK - 0.15:                               # white flash into the glow-ups
            f = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * (t - HOOK + 0.15) / 0.15))); im.alpha_composite(f)
        return im.convert("RGB")
    if t < END:                                           # glow-up per character
        i = int((t - HOOK) // SEG); k = KEYS[i]; lt = t - HOOK - i * SEG; col = pg.COL[k]
        cx = W / 2 - 200; cy = 420 + math.sin(lt * 2.4) * 10
        if lt < 0.45:                                     # plain phone shakes, then flash
            bands(d, (225, 225, 230))
            p = PLAIN_BIG; sh = math.sin(lt * 70) * 10 * (lt / 0.45)
            shadow(im, cx, cy + p.height - 30, p.width - 60)
            im.alpha_composite(p, (int(cx - p.width / 2 + sh), int(cy)))
            d = ImageDraw.Draw(im)
            text_raw(d, W / 2, 150, "Glow-up #" + str(i + 1), 84, INK, sh=WHITE, off=4)
            if lt > 0.3: sparkles(d, cx, cy + p.height / 2, lt, 10, 260 + (lt - 0.3) * 600)
            if lt > 0.36:
                f = Image.new("RGBA", (W, H), (255, 255, 255, int(255 * min(1, (lt - 0.36) / 0.09)))); im.alpha_composite(f)
            return im.convert("RGB")
        lt2 = lt - 0.45
        bands(d, col)
        a = back_out(min(1, lt2 / 0.25)); out = max(0, (lt - SEG + 0.15) / 0.15)
        c = BIG[k]; s0 = 0.85 + 0.15 * a
        cs = sc(c, s0) if s0 < 0.999 else c
        x = cx - out * 1100
        shadow(im, x, cy + c.height - 30, c.width - 60)
        im.alpha_composite(cs, (int(x - cs.width / 2), int(cy + (c.height - cs.height) / 2)))
        if lt2 > 0.2:                                     # character hops out
            p = min(1, (lt2 - 0.2) / 0.3); hop = math.sin(p * math.pi) * 160
            s = SPR_B[k] if 0.95 < lt2 < 1.07 else SPR[k]
            sx = cx + 445 - out * 1100; sy = 1600 - s.height - hop + (1 - p) * 120
            shadow(im, sx, 1570, 220)
            im.alpha_composite(s, (int(sx - s.width / 2), int(sy)))
        d = ImageDraw.Draw(im)
        if lt2 < 0.35: sparkles(d, x, cy + c.height / 2, lt2, 10, 360 + lt2 * 500)
        q = back_out(min(1, lt2 / 0.25))
        text_raw(d, W / 2, 150, LINES[k], max(8, int(70 * q)), INK, sh=WHITE, off=4)
        pg.name_pill(d, W / 2, 280, k.capitalize(), col, max(8, int(64 * q)))
        return im.convert("RGB")
    lt = t - END                                          # end card
    bands(d, pg.COL[k0], (1540,))
    a = back_out(min(1, lt / 0.3))
    text_raw(d, W / 2, 220, "Which one is", max(8, int(100 * a)), INK)
    text_raw(d, W / 2, 350, "your type?", max(8, int(130 * a)), pg.COL[k0], sh=INK, off=8)
    row(im, END, t, 680, KEYS)
    d = ImageDraw.Draw(im)
    if lt > 0.6: pg.name_pill(d, W / 2, 1720, "peglas.com", INK, max(8, int(70 * back_out(min(1, (lt - 0.6) / 0.25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True)
    name = OUT + ("_" + sys.argv[3] if len(sys.argv) > 3 else "")
    if sys.argv[1:2] == ["sheet"]:
        pg.sheet(render, [0.0, 0.9, HOOK + 0.2, HOOK + 0.42, HOOK + 0.8, HOOK + 1.5, HOOK + SEG + 1.2, HOOK + 3 * SEG + 1.0,
                          END + 0.2, END + 1.5, DUR - 0.1], os.path.join(out, name + "_sheet.png"))
    else:
        wav = os.path.join(out, name + ".wav")
        sfx = [(HOOK - 0.15, "swoosh_up")] + [(HOOK + i * SEG + 0.36, "ding") for i in range(len(KEYS))] \
            + [(HOOK + i * SEG + 0.7, "boing") for i in range(len(KEYS))] \
            + [(END + i * 0.08, "pop") for i in range(len(KEYS))] + [(END + 0.6, "ding")]
        pg.music(DUR, wav, bpm=118, mood="hype", seed=28, sfx=sfx)
        pg.encode(render, DUR, os.path.join(out, name + ".mp4"), audio=wav); os.remove(wav)
