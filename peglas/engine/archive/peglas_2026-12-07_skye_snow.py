"""Skye: 5 min away (winter episode). Maddie + Sasha wait in the snow until they are snow-women."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, COL, text_raw, back_out, bubble

OUT = "peglas_2026-12-07"
DUR = 11.4; SC = 5
ST = stage.get("winter_street")
GREEN = (150, 220, 130)
BEATS = [(0, "7:00 PM"), (2.5, "7:45 PM"), (4.9, "9:30 PM"), (7.2, "11:58 PM")]
DEPTH = [2, 8, 16, 25]          # snow thickness on the heads (sprite pixels)
DRIFT = [0, 7, 16, 27]          # snow drift around the legs
SNOW = (244, 248, 255); SHADE = (186, 204, 236)


def beat(t): return max(i for i, b in enumerate(BEATS) if t >= b[0])


def amount(t, arr):
    i = beat(t); prev = arr[i - 1] if i else arr[0]
    return prev + (arr[i] - prev) * back_out(min(1, (t - BEATS[i][0]) / 0.35)) if i else arr[0]


_cap = {}
def cap(key, n):
    """Pixel snow overlay that follows the top of the hair (separate layer, the sprite stays untouched)."""
    n = int(round(n))
    if (key, n) in _cap: return _cap[(key, n)]
    al = np.array(pg.sprite(key, 1))[..., 3] > 128
    top = np.where(al.any(0), al.argmax(0), 999); pad = 30
    o = np.zeros((134 + pad, 94, 4), np.uint8)
    xs = [x for x in range(94) if top[x] < 52]; x0, x1 = min(xs), max(xs)
    for x in xs:
        q = (x - x0) / (x1 - x0); dome = math.sin(math.pi * q) ** 0.6
        up = int(round(n * 0.55 * dome)); dn = max(1, int(round(n * 0.45 * (0.6 + 0.4 * dome) + 1.6 * math.sin(x * 0.9) * min(1, n / 8))))
        a, b = top[x] - up + pad, top[x] + dn + pad
        o[a:b, x] = SNOW + (255,); o[max(a, b - 2):b, x] = SHADE + (255,)
        o[a - 1, x] = INK + (255,); o[b, x] = INK + (255,)
    m = o[..., 3] > 0                                   # close outline at the steps between columns
    white = (o[..., 0] > 100) & m
    for dx in (-1, 1):
        e = np.roll(white, dx, 1) & ~m; o[e] = INK + (255,)
    _cap[(key, n)] = Image.fromarray(o, "RGBA").resize((94 * SC, (134 + pad) * SC), Image.NEAREST), pad
    return _cap[(key, n)]


def drift(im, cx, h):
    if h < 1: return
    w = 72; lo = Image.new("RGBA", (w, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(lo)
    for x in range(w):
        y = int(round(h * math.sin(math.pi * (x + .5) / w) ** 0.7 + math.sin(x * 0.7)))
        if y < 1: continue
        d.line([(x, 38 - y), (x, 38)], fill=SNOW); d.line([(x, 38 - y // 3), (x, 38)], fill=SHADE); d.point((x, 37 - y), fill=INK)
    lo = lo.resize((w * SC, 40 * SC), Image.NEAREST); im.alpha_composite(lo, (int(cx - w * SC / 2), ST.feet - 37 * SC))


def girl(im, key, x, cam, t, state, shiver):
    sx = x + (shiver * math.sin(t * 46 + x) if shiver else 0)
    ST.put(im, key, SC, sx, cam, state=state)
    c, pad = cap(key, amount(t, DEPTH)); cx = ST.x(sx, cam)
    im.alpha_composite(c, (int(cx - 47 * SC), ST.feet - (134 + pad) * SC))
    drift(im, ST.x(x, cam), amount(t, DRIFT))


def render(t):
    cam = stage.cam(t, 9.0, 1, 23); im = ST.back(t, cam); i = beat(t)
    sh = [0, .25, .45, 0][i]
    girl(im, "maddie", 57, cam, t, pg.blink_state(t, 1, 2.9 < t < 3.7 or t > 10.1), sh)
    girl(im, "sasha", 111, cam, t, pg.blink_state(t, 2, 5.2 < t < 6.2), sh)
    if t > 8.3:
        q = pg.eout((t - 8.3) / 0.5)
        ST.put(im, "skye", SC, 255 - 90 * q, cam, state=pg.blink_state(t, 4, 8.8 < t < 9.8), bob=abs(math.sin((t - 8.3) * 12)) * 24 * (t < 8.8))
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    # hook + clock: readable from frame 1
    text_raw(d, W / 2, 130, "Skye said:", 76, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 215, "5 min away!", 124, (160, 235, 130), sh=INK, off=10)
    z = 1 + 0.25 * (1 - min(1, (t - BEATS[i][0]) / 0.25)) if i else 1
    s = BEATS[i][1]; sz = int(70 * z); tw = pg.text_w(d, s, sz)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, 390, W / 2 + tw / 2 + 34, 400 + sz + 26], 22, fill=INK, outline=(255, 212, 71), width=6)
    text_raw(d, W / 2, 402, s, sz, (255, 212, 71))
    if 0.7 < t < 2.5: bubble(d, W / 2, 540, "Maddie: We are here!", 54)
    if 1.4 < t < 2.5: bubble(d, W / 2, 665, "Skye: 5 min!!", 54, fill=GREEN)
    if 2.9 < t < 4.9: bubble(d, W / 2, 540, "Maddie: Where are you??", 54)
    if 3.7 < t < 4.9: bubble(d, W / 2, 665, "Skye: 5 min!!", 54, fill=GREEN)
    if 5.2 < t < 7.2: bubble(d, W / 2, 540, "Sasha: My selfies froze.", 54)
    if 6.1 < t < 7.2: bubble(d, W / 2, 665, "Skye: Literally 5 min!!", 54, fill=GREEN)
    if t > 8.8: bubble(d, W / 2, 540, "Skye: Omg, am I early?", 62, fill=GREEN)
    if t > 10.1: bubble(d, 330, 680, "SKYE.", 68, col=COL["maddie"])
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.8, 2.6, 4.2, 6.5, 7.8, 8.5, 9.4, 10.8], os.path.join(out, OUT + "_sheet.png"))
        render(10.8).resize((540, 960)).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=108, mood="cute", seed=12,
                 sfx=[(.7, "pop"), (1.4, "ding"), (2.5, "whoosh"), (2.9, "pop"), (3.7, "ding"), (4.9, "whoosh"), (5.2, "pop"), (6.1, "ding"),
                      (7.2, "whoosh"), (8.3, "swoosh_up"), (8.8, "pop"), (10.1, "boing")], duck=[(7.5, 8.3), (9.8, 10.9)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
