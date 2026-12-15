"""'POV: The girls hear this song' – silent beat-synced edit for an Albanian trend sound (~92 BPM, 22 s).
Beat grid measured from Sascha's reference clip: first beat 0.337 s, period 0.65 s, louder drop from ~14.3 s.
Add the sound in TikTok starting at 0:00."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw, ImageFilter
import pg, stage
from pg import W, H, INK, WHITE, COL, text_raw, back_out

DUR = 22.0; B0, BP = 0.337, 0.65
RED = (214, 30, 46); BLK = (16, 10, 18)
GIRLS = ["sasha", "sienna", "skye", "ivy", "maddie"]
ST = stage.get("street_night")
DROP = B0 + 22 * BP            # ~14.64 s


def beat(t): return (t - B0) / BP
def pulse(t, k=0.18):          # 1 on the beat, decays
    b = beat(t)
    if b < 0: return 0.0
    return math.exp(-((b - math.floor(b)) * BP) / k)


def shades(im, cx, top, scale, drop=1.0):
    """Pixel sunglasses over the eyes (source eye boxes y55-70, x16-79)."""
    d = ImageDraw.Draw(im); s = scale
    y = top + 54 * s - int((1 - drop) * 260)
    x0 = cx - 47 * s
    for (a, b) in ((16, 45), (49, 78)):
        d.rounded_rectangle([x0 + a * s, y, x0 + b * s, y + 15 * s], 4 * s, fill=BLK, outline=INK, width=s)
        d.rectangle([x0 + (a + 4) * s, y + 3 * s, x0 + (a + 8) * s, y + 5 * s], fill=(255, 255, 255))
    d.rectangle([x0 + 45 * s, y + 3 * s, x0 + 49 * s, y + 5 * s], fill=BLK)


def car(im, x, y, t):
    """Pixel sports car (own design, no brand) drawn on a low-res grid and scaled x6."""
    lo = Image.new("RGBA", (120, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lo)
    d.polygon([(6, 24), (18, 14), (40, 8), (70, 8), (92, 16), (114, 20), (116, 30), (4, 30)], fill=RED, outline=INK)
    d.polygon([(42, 10), (68, 10), (82, 17), (34, 17)], fill=(40, 30, 50), outline=INK)
    d.line([(8, 24), (114, 24)], fill=(255, 90, 100))
    for wx in (24, 94):
        d.ellipse([wx - 9, 22, wx + 9, 39], fill=BLK, outline=INK); d.ellipse([wx - 4, 27, wx + 4, 34], fill=(200, 200, 210))
    d.rectangle([108, 20, 115, 23], fill=(255, 250, 200)); d.rectangle([4, 21, 9, 24], fill=(255, 60, 60))
    big = lo.resize((720, 240), Image.NEAREST)
    im.alpha_composite(big, (int(x), int(y)))
    if pulse(t) > 0.4:   # headlight flash on beat
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.polygon([(x + 690, y + 130), (W + 200, y - 120), (W + 200, y + 380)], fill=(255, 250, 210, int(80 * pulse(t))))
        im.alpha_composite(ov.filter(ImageFilter.GaussianBlur(20)))


def redwash(im, k):
    if k <= 0: return
    ov = Image.new("RGBA", (W, H), RED + (int(110 * k),)); im.alpha_composite(ov)


def header(d, t, l1, l2, col=WHITE):
    a = back_out(min(1, t / 0.3))
    d.rectangle([0, 0, W, 270], fill=(14, 8, 16))
    text_raw(d, W / 2, 50 - int(30 * (1 - a)), l1, 64, WHITE, sh=INK)
    text_raw(d, W / 2, 140 - int(30 * (1 - a)), l2, 92, col, sh=INK, off=8)


def render(t):
    cam = stage.cam(t, DUR, 30, 4)
    im = ST.back(t, cam)
    p = pulse(t)
    if t < B0 + 8 * BP:                                     # intro: Sasha walks in, slow, cool
        q = pg.eout((t) / (B0 + 6 * BP))
        x = 210 - 100 * q
        f = ST.put(im, "sasha", 6, x, cam, state=pg.blink_state(t, 1), bob=int(abs(math.sin(beat(t) * math.pi)) * 14))
        if t > B0 + 5 * BP:
            sq = pg.eout((t - (B0 + 5 * BP)) / (BP * 0.6))
            shades(im, ST.x(x, cam), ST.feet - f.height - int(abs(math.sin(beat(t) * math.pi)) * 14), 6, sq)
    elif t < B0 + 18 * BP:                                  # one girl per 2 beats, shades drop on the beat
        i = int((beat(t) - 8) // 2) % 5; k = GIRLS[i]; lt = (beat(t) - 8) % 2 * BP
        bob = int(abs(math.sin(beat(t) * math.pi)) * 18)
        f = ST.put(im, k, 7, 110, cam, state=pg.blink_state(t, i), bob=bob)
        shades(im, ST.x(110, cam), ST.feet - f.height - bob, 7, pg.eout(lt / (BP * 0.5)))
        d = ImageDraw.Draw(im); pg.name_pill(d, W / 2, ST.feet + 40, k.capitalize(), COL[k])
        if lt < 0.08: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 120)))
    else:                                                   # all five + car; drop goes red and flashes on every beat
        if t > DROP: redwash(im, 0.35 + 0.45 * p)
        pos = [40, 75, 110, 145, 180]
        for j, k in enumerate(GIRLS):
            jump = int(p * (70 if t > DROP else 22))
            sc = 5
            f = ST.put(im, k, sc, pos[j], cam, state=pg.blink_state(t, j), bob=jump)
            shades(im, ST.x(pos[j], cam), ST.feet - f.height - jump, sc)
        if t > DROP:                                        # confetti in red/black/white on beats
            d = ImageDraw.Draw(im); r = random.Random(int(beat(t)))
            for c in range(60):
                x = r.randint(0, W); y = (r.randint(0, H) + (t - DROP) * 600) % H
                d.rectangle([x, y, x + 14, y + 14], fill=[RED, BLK, WHITE][c % 3])
    ST.front(im, t, cam)
    d = ImageDraw.Draw(im)
    if t < DROP:
        header(d, t, "POV: The girls", "hear this song")
    else:
        header(d, t - DROP, "Which one is", "your bestie?", col=(255, 120, 130))
    if t > DROP and p > 0.6: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(60 * p))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0.5, 3.8, 5.6, 7.0, 9.5, 12.0, 14.7, 17.5, 21.5], os.path.join(out, "albanian_sheet.png"))
    else:
        pg.encode(render, DUR, os.path.join(out, "peglas_albanian_song_silent.mp4"))
