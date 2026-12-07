"""Peglas version of the 'Huss Huss Huss' meme (22.7 s, silent; sync to original sound from 0:00)."""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from peglas_base import text_raw, text_w, back_out
import rig

W, H, FPS = 1080, 1920, 30
INK = (20, 12, 30); WHITE = (255, 255, 255)
DUR = 22.7
KEYS = "sasha sienna skye ivy maddie enzo jaylen blaze mateo kenzo".split()
RF = {k: rig.build(k)[0] for k in KEYS}
def spr(k, sc, st="base"): return RF[k][st].resize((94 * sc, 134 * sc), Image.NEAREST)
CACHE = {}
def S(k, sc, st="base"):
    key = (k, sc, st)
    if key not in CACHE: CACHE[key] = spr(k, sc, st)
    return CACHE[key]
HUSS = [2.7, 3.7, 20.2, 20.7, 21.2, 21.7]
HATC = [(237, 74, 164), (77, 170, 240), (255, 212, 71), (120, 200, 110), (215, 110, 245)]


def sky(d, top=0, bot=H, stars=True, t=0):
    for y in range(top, bot, 10):
        q = (y - top) / max(1, bot - top); d.rectangle([0, y, W, y + 10], fill=(int(14 + 30 * q), int(16 + 26 * q), int(44 + 40 * q)))
    if stars:
        r = random.Random(2)
        for _ in range(70):
            x, y = r.randint(0, W), r.randint(top, top + (bot - top) * 2 // 3)
            if (int(t * 2) + x) % 9: d.rectangle([x, y, x + 4, y + 4], fill=(230, 230, 255))


def hat(d, cx, top, s, col):
    d.polygon([(cx - 9 * s, top), (cx + 9 * s, top), (cx, top - 22 * s)], fill=col, outline=INK)
    d.line([(cx - 5 * s, top - 9 * s), (cx + 5 * s, top - 9 * s)], fill=WHITE, width=max(2, s * 2))
    d.ellipse([cx - 3 * s, top - 26 * s, cx + 3 * s, top - 20 * s], fill=(255, 212, 71))


def put(im, k, sc, x, base, st="base", bob=0.0, rot=0.0, hatcol=None):
    f = S(k, sc, st)
    if rot: f = f.rotate(rot, resample=Image.NEAREST, expand=True)
    y = int(base - f.height - bob); im.alpha_composite(f, (int(x - f.width / 2), y))
    if hatcol: hat(ImageDraw.Draw(im), x, y + 14 * sc, sc, hatcol)


def huss_text(im, t):
    d = ImageDraw.Draw(im)
    for h in HUSS:
        a = t - h
        if -0.02 < a < 0.42:
            s = int(150 * (0.7 + 0.3 * back_out(min(1, max(0, a) / 0.12))))
            text_raw(d, W / 2, 760 + (150 - s) // 2, "HUSS!", s, WHITE, sh=INK, off=12)


def court(t, close=False, wink=False, smile=False):
    im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    sky(d, 0, 1300, t=t)
    d.ellipse([800, 150, 940, 290], fill=(250, 250, 235))
    # houses far + fence
    for i in range(6): d.rectangle([i * 190 - 20, 820 - (i % 3) * 40, i * 190 + 150, 1300], fill=(40, 34, 70))
    for x in range(0, W, 60): d.rectangle([x, 1000, x + 8, 1300], fill=(70, 60, 90))
    d.rectangle([0, 1000, W, 1010], fill=(70, 60, 90))
    # hoop
    d.rectangle([150, 380, 470, 600], fill=(235, 235, 245), outline=INK, width=8)
    d.rectangle([250, 480, 370, 570], outline=(220, 60, 50), width=8)
    d.rectangle([255, 600, 365, 616], fill=(230, 90, 40))
    for i in range(6): d.line([(260 + i * 20, 616), (270 + i * 18, 700)], fill=WHITE, width=3)
    d.rectangle([300, 600, 320, 1300], fill=(90, 90, 110))
    d.rectangle([0, 1300, W, H], fill=(58, 60, 80))
    d.line([(0, 1420), (W, 1380)], fill=(230, 230, 240), width=6)
    if close:
        st = "blink" if wink else "base"
        f = S("jaylen", 14, st); cy = 1500 - f.height + 520
        im.alpha_composite(f, ((W - f.width) // 2, cy))
    else:
        # dribble: ground hits aligned to HUSS beats (period 0.5)
        ph = ((t - 0.2) % 0.5) / 0.5
        put(im, "jaylen", 8, W / 2 - 60, 1760, st="half" if ph < 0.3 else "base", bob=abs(math.sin(ph * math.pi)) * 18)
        d = ImageDraw.Draw(im)
        bx = W / 2 + 260; top, bot = 1220, 1690; by = bot - (bot - top) * abs(math.cos(ph * math.pi))
        d.ellipse([bx - 70, by - 70, bx + 70, by + 70], fill=(225, 120, 50), outline=INK, width=7)
        d.line([(bx - 70, by), (bx + 70, by)], fill=INK, width=5); d.line([(bx, by - 70), (bx, by + 70)], fill=INK, width=5)
        if t > 20:  # sweat
            for j in range(3):
                a = ((t * 2 + j / 3) % 1)
                sx = W / 2 - 300 + j * 90; sy = 820 + a * 160
                d.ellipse([sx, sy, sx + 22, sy + 34], fill=(150, 210, 255), outline=INK, width=3)
    return im


def town(t):
    lt = t - 5.0; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    sky(d, 0, 900, t=t)
    off = int(lt * 40)
    d.rectangle([0, 900, W, H], fill=(36, 70, 52))
    r = random.Random(9)
    for row in range(4):
        for c in range(5):
            x = c * 260 + (row % 2) * 120 - 60 - off * (0.5 + row * 0.2); y = 820 + row * 260
            party = (row, c) == (2, 2)
            col = r.choice([(170, 80, 80), (90, 110, 170), (200, 170, 120), (120, 90, 150)])
            d.rectangle([x, y, x + 200, y + 170], fill=col, outline=INK, width=4)
            d.polygon([(x - 20, y), (x + 220, y), (x + 100, y - 90)], fill=(60, 40, 50), outline=INK)
            for wx in (x + 25, x + 120):
                wc = [(255, 80, 170), (90, 200, 255), (255, 212, 71)][int(t * 6 + wx) % 3] if party else ((255, 212, 120) if r.random() > 0.4 else (40, 40, 60))
                d.rectangle([wx, y + 40, wx + 55, y + 95], fill=wc, outline=INK, width=3)
            if party:
                for k in range(14):
                    a = (t * 0.8 + k / 14) % 1
                    d.rectangle([x + 100 + math.sin(k * 3) * 160 * a, y - 100 - a * 200, x + 110 + math.sin(k * 3) * 160 * a, y - 90 - a * 200], fill=HATC[k % 5])
    d.rectangle([0, 1650, W, 1760], fill=(60, 60, 72)); 
    for x in range(-200, W, 160): d.rectangle([x + (-off * 2) % 160, 1700, x + (-off * 2) % 160 + 80, 1708], fill=(240, 220, 120))
    return im


def room(t, wall=(120, 70, 120)):
    im = Image.new("RGBA", (W, H), wall + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1450, W, H], fill=(90, 60, 70))
    for i in range(12):  # bunting
        x = i * 95 + 10; d.polygon([(x, 300), (x + 80, 300), (x + 40, 380)], fill=HATC[i % 5], outline=INK)
    d.line([(0, 300), (W, 300)], fill=INK, width=4)
    for k in range(30):
        a = (t * 0.5 + k / 30) % 1; r = random.Random(k)
        x = r.randint(0, W); y = 300 + a * 1300
        d.rectangle([x, y, x + 14, y + 14], fill=HATC[k % 5])
    return im


def pizza_party(t):
    lt = t - 7.0; im = room(t, (130, 70, 110)); d = ImageDraw.Draw(im)
    for j, k in enumerate(("sasha", "sienna", "ivy")):
        b = abs(math.sin(lt * 7 + j)) * 30
        put(im, k, 5, 220 + j * 320, 1500, bob=b, rot=math.sin(lt * 7 + j) * 6, hatcol=HATC[j])
    d = ImageDraw.Draw(im)
    cx, cy = W / 2, 1640  # giant pizza
    d.ellipse([cx - 330, cy - 120, cx + 330, cy + 120], fill=(230, 160, 60), outline=INK, width=8)
    d.ellipse([cx - 290, cy - 95, cx + 290, cy + 95], fill=(250, 210, 90))
    for i in range(9):
        a = i * 0.7; d.ellipse([cx + math.cos(a) * 200 - 28, cy + math.sin(a) * 60 - 18, cx + math.cos(a) * 200 + 28, cy + math.sin(a) * 60 + 18], fill=(200, 50, 50))
    return im


def fish_party(t):
    lt = t - 8.9; im = room(t, (70, 110, 150)); d = ImageDraw.Draw(im)
    d.rectangle([140, 1380, 940, 1450], fill=(150, 100, 70), outline=INK, width=6)
    bx, by = W / 2 - 140, 1100
    d.ellipse([bx - 230, by - 230, bx + 230, by + 230], fill=(170, 220, 255), outline=INK, width=8)
    d.rectangle([bx - 240, by - 240, bx + 240, by - 150], fill=(70, 110, 150))
    fx = bx + math.sin(lt * 3) * 80; fy = by + 40
    d.ellipse([fx - 80, fy - 50, fx + 80, fy + 50], fill=(255, 140, 40), outline=INK, width=6)
    d.polygon([(fx + 70, fy), (fx + 140, fy - 50), (fx + 140, fy + 50)], fill=(255, 140, 40), outline=INK)
    d.ellipse([fx - 45, fy - 20, fx - 25, fy], fill=INK)
    hat(d, fx - 10, fy - 45, 4, HATC[0])
    # cake
    cx = W / 2 + 270; d.rectangle([cx - 110, 1230, cx + 110, 1380], fill=(250, 200, 220), outline=INK, width=6)
    d.rectangle([cx - 110, 1230, cx + 110, 1270], fill=(255, 255, 255), outline=INK, width=6)
    d.rectangle([cx - 8, 1160, cx + 8, 1230], fill=(120, 200, 255), outline=INK, width=3)
    fl = 1 + 0.2 * math.sin(t * 30); d.ellipse([cx - 14 * fl, 1110, cx + 14 * fl, 1160], fill=(255, 212, 71))
    text_raw(d, W / 2, 560, "Happy birthday", 70, WHITE, sh=INK, off=6)
    text_raw(d, W / 2, 650, "Bubbles!", 90, (255, 212, 71), sh=INK, off=8)
    return im


def dance_party(t):
    lt = t - 10.4; im = room(t, (60, 40, 90)); d = ImageDraw.Draw(im)
    d.line([(W / 2, 300), (W / 2, 520)], fill=INK, width=4)
    d.ellipse([W / 2 - 90, 520, W / 2 + 90, 700], fill=(200, 200, 220), outline=INK, width=6)
    for k in range(8):
        a = t * 3 + k; d.line([(W / 2, 610), (W / 2 + math.cos(a) * 700, 610 + abs(math.sin(a)) * 900)], fill=HATC[k % 5], width=6)
    for j, k in enumerate(("blaze", "enzo")):
        put(im, k, 6, 300 + j * 480, 1560, bob=abs(math.sin(lt * 8 + j * 1.5)) * 40, rot=math.sin(lt * 8 + j * 1.5) * 10)
    return im


def house_party(t):
    lt = t - 13.0; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im)
    sky(d, 0, 1500, t=t)
    d.rectangle([90, 600, 990, 1500], fill=(170, 90, 80), outline=INK, width=8)
    d.polygon([(40, 600), (1040, 600), (540, 260)], fill=(70, 40, 50), outline=INK)
    d.rectangle([160, 760, 920, 1280], fill=[(255, 80, 170), (90, 200, 255), (255, 212, 71)][int(t * 4) % 3], outline=INK, width=8)
    for j, k in enumerate(("kenzo", "mateo", "skye")):
        put(im, k, 4, 300 + j * 240, 1290, bob=abs(math.sin(lt * 7 + j)) * 30, hatcol=HATC[j + 2])
    d = ImageDraw.Draw(im)
    d.rectangle([160, 1250, 920, 1290], fill=(170, 90, 80))
    d.rectangle([0, 1500, W, H], fill=(40, 70, 50))
    d.rounded_rectangle([290, 640, 790, 730], 20, fill=WHITE, outline=INK, width=6)
    text_raw(d, 540, 655, "Kenzo's party", 56, INK, sh=None, off=0)
    return im


def big_party(t):
    lt = t - 15.5; im = room(t, (150, 80, 130)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([170, 420, 910, 560], 24, fill=(255, 212, 71), outline=INK, width=8)
    text_raw(d, 540, 448, "TUESDAY PARTY", 72, INK, sh=None, off=0)
    crowd = [k for k in KEYS if k != "jaylen"]
    for j, k in enumerate(crowd):
        row = j // 5; c = j % 5 if row == 0 else j % 5 + 0.5
        x = 120 + c * 210; base = 1250 + row * 330
        put(im, k, 3 if row == 0 else 4, x, base, bob=abs(math.sin(lt * 8 + j)) * 24, rot=math.sin(lt * 8 + j) * 6, hatcol=HATC[j % 5])
    return im


SCENES = [(0.0, 2.0, lambda t: court(t, close=True, wink=0.6 < t < 1.1)), (2.0, 5.0, court), (5.0, 7.0, town),
          (7.0, 8.9, pizza_party), (8.9, 10.4, fish_party), (10.4, 11.4, dance_party),
          (11.4, 13.0, lambda t: court(t, close=True, smile=True)), (13.0, 15.5, house_party), (15.5, 19.4, big_party),
          (19.4, 20.0, lambda t: court(t, close=True)), (20.0, 22.7, court)]


def render(t):
    for (a, b, f) in SCENES:
        if a <= t < b or (b == DUR and t >= a):
            im = f(t); break
    huss_text(im, t)
    out = im.convert("RGB")
    return out


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        ts = [0.8, 2.75, 6.0, 8.0, 9.6, 10.9, 12.0, 14.2, 17.0, 20.25]
        ims = [render(x).resize((216, 384)) for x in ts]
        sh = Image.new("RGB", (216 * 5, 384 * 2)); [sh.paste(m, ((i % 5) * 216, (i // 5) * 384)) for i, m in enumerate(ims)]
        sh.save("huss2_sheet.png"); print(DUR)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "huss_jaylen.mp4")], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)): p.stdin.write(render(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print("ok", DUR)
