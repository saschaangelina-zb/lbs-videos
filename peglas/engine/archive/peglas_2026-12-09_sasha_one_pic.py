"""Sasha selfie count (ep. 1): "Just one pic." The counter races to 200 while Ivy's cocoa goes cold and she falls asleep."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-09"
DUR = 11.0; S = 6
ST = stage.get("cafe")
SX, IX = 56, 146                     # set-x of Sasha / Ivy
PINKB = (255, 190, 220); GOLD = (255, 212, 71); ORANGE = (245, 150, 40)
END = 8.4                            # counter stops at 200


def count(t):
    """Pic counter: slow start, then explodes (ease-in) to 200."""
    if t < 0.6: return 0
    if t < 1.6: return 1
    p = min(1, (t - 1.6) / (END - 1.6)); return min(200, 1 + int(199 * p ** 2.2))


# flash moments: every time the counter changes
FLASH = sorted({round(t / 30, 3) for t in range(0, int(DUR * 30)) if count(t / 30) != count((t - 1) / 30)})
_F = []
for f in FLASH:
    if not _F or f - _F[-1] >= 0.22: _F.append(f)
FLASH = _F
MUG = pg.icon("mug", 2 * S)


def phone(im, x, y, flash):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x, y, x + 9 * S, y + 16 * S], 2 * S, fill=(255, 150, 200), outline=INK, width=S)
    d.rectangle([x + 2 * S, y + 2 * S, x + 4 * S - 1, y + 4 * S - 1], fill=INK)
    if flash: d.rectangle([x + 5 * S, y + 2 * S, x + 7 * S - 1, y + 4 * S - 1], fill=WHITE)


def render(t):
    cam = stage.cam(t, DUR, 14, 26); im = ST.back(t, cam)
    n = count(t)
    fl = max([0] + [1 - (t - f) / 0.1 for f in FLASH if 0 <= t - f < 0.1])
    # little bistro table between them with Ivy's cocoa
    d = ImageDraw.Draw(im); tx = ST.x(100, cam); ty = ST.feet - 46 * S
    d.rectangle([tx - 3 * S, ty, tx + 3 * S, ST.feet - S], fill=(110, 72, 52), outline=INK, width=S)
    d.rectangle([tx - 16 * S, ST.feet - 3 * S, tx + 16 * S, ST.feet], fill=(110, 72, 52), outline=INK, width=S)
    ST.put(im, "sasha", S, SX, cam, state=pg.blink_state(t, 1, t > END + 0.3 and t < END + 1.2), bob=int(abs(math.sin(t * 9)) * 6) if fl else 0)
    sleepy = t > 5.6
    ST.put(im, "ivy", S, IX, cam, state="blink" if sleepy else pg.blink_state(t, 4, 0.6 < t < 1.6))
    d = ImageDraw.Draw(im)
    d.ellipse([tx - 22 * S, ty - 3 * S, tx + 22 * S, ty + 3 * S], fill=(240, 228, 214), outline=INK, width=S)
    mx = tx - MUG.width // 2 + 2 * S; my = ty - MUG.height + S
    im.alpha_composite(MUG, (mx, my))
    heat = max(0, 1 - max(0, t - 2.5) / 3.0)                                # steam fades
    for k in range(3):
        if heat <= 0: break
        for j in range(4):
            y = my - 2 * S - j * 4 * S - ((t * 40) % (4 * S)); x = mx + (5 + k * 6) * S + int(math.sin(t * 3 + j + k) * S)
            d.rectangle([x, y, x + S * 2 - 1, y + S * 2 - 1], fill=(255, 255, 255, int(150 * heat)))
    if t > 6.0:                                                             # frost on the cocoa
        for k in range(6): d.rectangle([mx + (4 + k * 3) * S, my + 7 * S, mx + (6 + k * 3) * S - 1, my + (10 + k % 2 * 3) * S], fill=(190, 235, 250))
    phone(im, ST.x(SX, cam) - 4 * S, ST.feet - 156 * S - int(fl * 2 * S), fl > 0.3)
    if sleepy:                                                              # Zzz
        for k in range(3):
            ph = (t * 0.8 + k / 3) % 1; zx = ST.x(IX, cam) + 22 * S + int(ph * 12 * S); zy = ST.feet - 136 * S - int(ph * 16 * S)
            text_raw(d, zx, zy, "z", int(40 + ph * 30), WHITE, sh=INK, off=4)
    ST.front(im, t, cam)
    if fl:                                                                  # camera flash
        ov = Image.new("RGBA", (W, H), (255, 255, 255, int(110 * fl))); im.alpha_composite(ov)
    d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 120, "Sasha:", 80, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 210, "\"Just one pic.\"", 116, PINKB, sh=INK, off=9)
    # counter badge
    if n:
        z = 1 + 0.18 * fl; s = f"Pic {n}"; sz = int(84 * z); tw = pg.text_w(d, s, sz)
        col = GOLD if n < 200 else (255, 120, 120)
        d.rounded_rectangle([W / 2 - tw / 2 - 36, 380, W / 2 + tw / 2 + 36, 392 + sz + 28], 24, fill=INK, outline=col, width=6)
        text_raw(d, W / 2, 394, s, sz, col)
    if 0.6 < t < 1.6: bubble(d, W / 2 + 150, 560, "Ivy: Okay, quick!", 54, fill=(255, 220, 180))
    elif 3.0 < t < 5.4: bubble(d, W / 2 + 150, 560, "Ivy: My cocoa...", 54, fill=(255, 220, 180))
    elif 6.0 < t < END: bubble(d, W / 2, 560, "20 min later", 58, fill=(190, 235, 250))
    elif t >= END + 0.2:
        bubble(d, W / 2 - 120, 560, "Sasha: Okay. Last one!", int(40 + 22 * back_out(min(1, (t - END - 0.2) / .25))), fill=PINKB)
        if t > 9.4: pg.name_pill(d, W / 2, 740, "How many pics do you take?", (237, 74, 164), max(8, int(58 * back_out(min(1, (t - 9.4) / .25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.0, 2.5, 4.0, 5.0, 6.5, 7.8, 9.0, 10.6], os.path.join(out, OUT + "_sheet.png"))
        render(10.6).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=112, mood="cute", seed=12,
                 sfx=[(.05, "pop")] + [(f, "tick") for f in FLASH[::2]] + [(5.6, "sad"), (END, "ding"), (END + .2, "boing"), (9.4, "pop")],
                 duck=[(5.5, 6.3)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
