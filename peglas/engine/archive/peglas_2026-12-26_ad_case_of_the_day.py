"""AD (ad phase 22 Dec 2026 - 4 Jan 2027): "Case of the day" - ONE character.
Frame 1 = the real case big in the centre (learning 25 Dec: a big case in frame 1 beats a white first frame).
Then the character hops out of the case and 3 reasons pop in (from the character's personality), end card peglas.com.
Built from assets/cases/<key>.png (unchanged).  Usage: render|sheet key"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg
from pg import W, H, INK, WHITE, text_raw, back_out

OUT = "peglas_2026-12-26_ad"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
K = sys.argv[2] if len(sys.argv) > 2 else "skye"
REASONS = {"skye": ["Loves new outfits", "Big shades only", "Always 5 min away"],
           "mateo": ["Iced matcha", "Hoodie season", "Replies k. 3 days later"],
           "sasha": ["Selfie queen", "Iced latte", "200 pics a day"]}[K]
COL = pg.COL[K]
HOOK, HOP, R = 2.0, 1.0, 1.7
REND = HOOK + HOP + R * 3
DUR = REND + 3.4
CELL = 44

CASE = Image.open(os.path.join(ROOT, "assets", "cases", K + ".png")).convert("RGBA")


def sc(im, f):
    return im.resize((int(im.width * f), int(im.height * f)), Image.LANCZOS)


BIG, MID, END = sc(CASE, 1.45), sc(CASE, 1.1), sc(CASE, 1.2)
SPR, SPR_B = pg.sprite(K, 5), pg.sprite(K, 5, "blink")


def bands(d, col, y0s=(1240, 1480)):
    for y in y0s:
        for r in range(2):
            for c in range(W // CELL + 1):
                if (c + r) % 2 == 0: d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=col)


def shadow(im, x, y, w):
    sh = Image.new("RGBA", (int(w), 50), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse([0, 0, int(w), 50], fill=(0, 0, 0, 40))
    im.alpha_composite(sh, (int(x - w / 2), int(y)))


def sparkles(d, cx, cy, t, n=10, r=330, col=pg.GOLD):
    for i in range(n):
        a = i * 2 * math.pi / n + t * 1.7; rr = r + math.sin(t * 5 + i) * 40
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.3; s = 10 + 8 * abs(math.sin(t * 6 + i))
        d.rectangle([x - s, y - 3, x + s, y + 3], fill=col); d.rectangle([x - 3, y - s, x + 3, y + s], fill=col)


def put(im, c, x, y, s=1.0):
    cs = sc(c, s) if abs(s - 1) > 0.002 else c
    im.alpha_composite(cs, (int(x - cs.width / 2), int(y + (c.height - cs.height) / 2)))


def render(t):
    im = Image.new("RGBA", (W, H), WHITE + (255,)); d = ImageDraw.Draw(im)
    if t < HOOK + HOP:                                    # hook + hop out
        bands(d, COL, (1500,))
        text_raw(d, W / 2, 130, "Case of the day", 96, INK)
        pg.name_pill(d, W / 2, 260, K.capitalize(), COL, 72)
        p = max(0, (t - HOOK) / HOP)                      # case slides left during the hop
        x = W / 2 - 230 * back_out(min(1, p * 1.6)) if p > 0 else W / 2
        y = 380 + math.sin(t * 3) * 10
        grow = 1 + 0.04 * math.sin(t * 6) * (1 - p)
        shadow(im, x, y + BIG.height - 40, BIG.width - 60)
        put(im, BIG, x, y, grow)
        d = ImageDraw.Draw(im)
        if t < HOOK: sparkles(d, x, y + BIG.height / 2, t, 10, 380)
        if p > 0.25:                                      # character hops out
            q = min(1, (p - 0.25) / 0.6); hop = math.sin(q * math.pi) * 200
            sx = x + 120 + 300 * q; sy = 1640 - SPR.height - hop + (1 - q) * 200
            shadow(im, sx, 1610, 220); im.alpha_composite(SPR, (int(sx - SPR.width / 2), int(sy)))
        return im.convert("RGB")
    if t < REND:                                          # 3 reasons
        lt = t - HOOK - HOP; n = min(2, int(lt // R))
        bands(d, COL)
        cx, cy = W / 2 - 230, 570 + math.sin(t * 2.4) * 10
        shadow(im, cx, cy + MID.height - 30, MID.width - 60); put(im, MID, cx, cy)
        s = SPR_B if (lt % 2.3) > 2.15 else SPR
        sx = W / 2 + 270; sy = 1640 - s.height - abs(math.sin(t * 4)) * 18
        shadow(im, sx, 1610, 220); im.alpha_composite(s, (int(sx - s.width / 2), int(sy)))
        d = ImageDraw.Draw(im)
        text_raw(d, W / 2, 110, "Why it is " + K.capitalize(), 76, INK, sh=WHITE, off=4)
        for i in range(n + 1):
            a = back_out(min(1, (lt - i * R) / 0.25))
            y = 235 + i * 105
            pg.name_pill(d, W / 2, y, str(i + 1) + ". " + REASONS[i], COL if i == n else (150, 150, 160), max(8, int(62 * a)))
        if lt % R < 0.3: sparkles(d, cx, cy + MID.height / 2, lt, 8, 300)
        return im.convert("RGB")
    lt = t - REND                                         # end card
    bands(d, COL, (1540,))
    a = back_out(min(1, lt / 0.3))
    text_raw(d, W / 2, 170, "Is this", max(8, int(100 * a)), INK)
    text_raw(d, W / 2, 300, "your case?", max(8, int(124 * a)), COL, sh=INK, off=8)
    y = max(460, 460 + (1 - a) * 900) + math.sin(t * 3) * 8
    shadow(im, W / 2, y + END.height - 40, END.width - 60); put(im, END, W / 2, y)
    d = ImageDraw.Draw(im)
    if lt > 0.6: pg.name_pill(d, W / 2, 1400, "peglas.com", INK, max(8, int(70 * back_out(min(1, (lt - 0.6) / 0.25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(ROOT, "out"); os.makedirs(out, exist_ok=True)
    name = OUT + "_" + K
    if sys.argv[1:2] == ["sheet"]:
        pg.sheet(render, [0.0, 1.0, HOOK + 0.4, HOOK + 0.8, HOOK + HOP + 0.5, HOOK + HOP + R + 0.5, HOOK + HOP + 2 * R + 0.8,
                          REND + 0.2, REND + 1.5, DUR - 0.1], os.path.join(out, name + "_sheet.png"))
    else:
        wav = os.path.join(out, name + ".wav")
        sfx = [(HOOK + 0.3, "swoosh_up"), (HOOK + 0.5, "boing")] + [(HOOK + HOP + i * R, "pop") for i in range(3)] \
            + [(REND, "swoosh_up"), (REND + 0.6, "ding")]
        pg.music(DUR, wav, bpm=120, mood="hype", seed=26, sfx=sfx)
        pg.encode(render, DUR, os.path.join(out, name + ".mp4"), audio=wav); os.remove(wav)
