"""Blaze steals your food (ep. 1): "I'm not hungry." Every time Kenzo checks his phone, a pizza slice vanishes."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-10"
DUR = 11.5; S = 6
ST = stage.get("winter_street")
KX, BX, CX = 52, 150, 102            # set-x of Kenzo / Blaze / crate with the pizza
BLUE = (150, 205, 255); GOLD = (255, 212, 71); OLIVE = (170, 210, 120)
STEAL = [3.0, 4.4, 5.7, 6.9]          # a slice vanishes at each of these
END = 7.9                             # Kenzo looks up
PIZZA = pg.icon("pizza", 2 * S)
PHONE = pg.icon("phone", 3 * S)


def slices(t): return 4 - sum(1 for s in STEAL if t >= s)


def dash(t):
    """0..1..0 while Blaze dashes to the crate around each steal."""
    v = 0
    for s in STEAL:
        p = (t - (s - 0.25)) / 0.5
        if 0 <= p <= 1: v = max(v, math.sin(p * math.pi))
    return v


def render(t):
    cam = stage.cam(t, DUR, 8, 20); im = ST.back(t, cam)
    n = slices(t); dv = dash(t)
    d = ImageDraw.Draw(im)
    # crate + open pizza box
    cx = ST.x(CX, cam); top = ST.feet - 40 * S
    d.rectangle([cx - 22 * S, top, cx + 22 * S, ST.feet], fill=(150, 100, 60), outline=INK, width=S)
    for k in range(1, 4): d.line([(cx - 22 * S, top + k * 10 * S), (cx + 22 * S, top + k * 10 * S)], fill=(110, 70, 40), width=S)
    d.rectangle([cx - 26 * S, top - 4 * S, cx + 26 * S, top], fill=(235, 215, 180), outline=INK, width=S)
    d.polygon([(cx - 26 * S, top - 4 * S), (cx - 22 * S, top - 24 * S), (cx + 22 * S, top - 24 * S), (cx + 26 * S, top - 4 * S)], fill=(225, 200, 160), outline=INK)
    for k in range(n):
        im.alpha_composite(PIZZA, (cx - 22 * S + k * 11 * S, top - 4 * S - PIZZA.height + S))
    # Kenzo: phone up while slices vanish
    on_phone = 2.4 < t < END
    ST.put(im, "kenzo", S, KX, cam, state="blink" if on_phone else pg.blink_state(t, 2, (0.3 < t < 1.3) or (END + .1 < t < END + .9)))
    if on_phone:
        im.alpha_composite(PHONE, (ST.x(KX, cam) - PHONE.width // 2, ST.feet - 52 * S))
    # Blaze: dashes to the crate and back
    bx = BX - (BX - CX - 14) * dv
    ST.put(im, "blaze", S, bx, cam, state=pg.blink_state(t, 5, (1.3 < t < 2.2) or t > END + 1.0), bob=int(dv * 10 * S))
    d = ImageDraw.Draw(im)
    if t > STEAL[0]:                                       # cheese crumbs on Blaze
        for k in range(min(6, 2 + (4 - n) * 2)):
            px = ST.x(bx, cam) + (-10 + k * 5) * S; py = ST.feet - (50 + (k % 3) * 4) * S
            d.rectangle([px, py, px + 2 * S - 1, py + 2 * S - 1], fill=(255, 200, 70))
    if dv > 0.2:                                           # speed lines
        for k in range(5):
            y = ST.feet - (30 + k * 18) * S; x0 = ST.x(bx, cam) + 30 * S
            d.rectangle([x0, y, x0 + int(dv * 40 * S), y + S], fill=(255, 255, 255, 200))
    ST.front(im, t, cam)
    d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 120, "Blaze:", 80, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 210, "\"Not hungry.\"", 116, BLUE, sh=INK, off=9)
    # slices badge
    pop = max([0] + [1 - (t - s) / 0.25 for s in STEAL if 0 <= t - s < 0.25])
    z = 1 + 0.2 * pop; s = f"Slices left: {n}"; sz = int(76 * z); tw = pg.text_w(d, s, sz)
    col = GOLD if n else (255, 120, 120)
    d.rounded_rectangle([W / 2 - tw / 2 - 36, 380, W / 2 + tw / 2 + 36, 392 + sz + 28], 24, fill=INK, outline=col, width=6)
    text_raw(d, W / 2, 394, s, sz, col)
    if 0.3 < t < 1.3: bubble(d, W / 2 - 140, 560, "Kenzo: Want some?", 54, fill=OLIVE)
    elif 1.3 < t < 2.4: bubble(d, W / 2 + 120, 560, "Blaze: Nah, I'm good.", 54, fill=BLUE)
    elif 2.4 < t < END: bubble(d, W / 2 - 140, 560, "*checks phone*", 52, fill=(240, 240, 250))
    elif END < t < END + 1.0:
        bubble(d, W / 2 - 140, 560, "Kenzo: Bro?!", int(40 + 24 * back_out(min(1, (t - END) / .25))), fill=OLIVE)
    elif t >= END + 1.0:
        bubble(d, W / 2 + 60, 560, "Blaze: I said I'm not hungry.", int(30 + 22 * back_out(min(1, (t - END - 1.0) / .25))), fill=BLUE)
        if t > 10.0: pg.name_pill(d, W / 2, 820, "Who is the Blaze in your group?", (70, 140, 230), max(8, int(52 * back_out(min(1, (t - 10.0) / .25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 0.8, 1.8, 3.0, 4.2, 6.9, 8.3, 9.5, 11.2], os.path.join(out, OUT + "_sheet.png"))
        render(11.2).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=116, mood="cute", seed=21,
                 sfx=[(.05, "pop"), (2.4, "tick")] + [(s - .25, "whoosh") for s in STEAL] + [(s, "coin") for s in STEAL]
                     + [(END, "sad"), (END + 1.0, "boing"), (10.0, "pop")],
                 duck=[(END, END + 1.0)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
