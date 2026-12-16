"""Maddie: the mom friend (ep. 1). Night out, everything goes wrong, Maddie pulls the fix out of her bag every time.
Punchline: "Text me when you get home." Big single face (scale 6) after Mateo ep. 2 proved it."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-16"
DUR = 12.0; S = 7; MX = 100
ST = stage.get("street_night")
RED = (226, 62, 62); PINKB = (255, 190, 220); GOLD = (255, 212, 71); PINK = (237, 74, 164)
# (start, your problem, icon, Maddie's line)
BEATS = [(0.0, "I am cold.", "jacket", "Here."),
         (2.1, "My phone is dead.", "phone", "Charger."),
         (4.2, "I am starving.", "pizza", "Snack."),
         (6.3, "Now it is raining!", "umbrella", "Obviously.")]
END = 8.4; ASK = 10.0
ICON = {k: pg.icon(k, 9) for _, _, k, _ in BEATS}
BAG = pg.icon("bag", 12)
SLOT_Y = 760


def slot(i): return 130, 900 + i * 165


def render(t):
    cam = stage.cam(t, DUR, 8, 16); im = ST.back(t, cam)
    talking = any(b + 0.75 < t < b + 1.4 for b, *_ in BEATS) or END + 0.9 < t < ASK
    ST.put(im, "maddie", S, MX, cam, state=pg.blink_state(t, 2, talking))
    bx = ST.x(MX + 22, cam); by = ST.feet - 380
    q0 = 0.12 * math.sin(t * 9) if any(b + .5 < t < b + .8 for b, *_ in BEATS) else 0
    im.alpha_composite(BAG, (int(bx - BAG.width / 2), int(by - BAG.height / 2 + q0 * 60)))
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    # collected items fly out of the bag into a row
    for i, (b, _, k, _) in enumerate(BEATS):
        if t < b + 0.6: continue
        q = back_out(min(1, (t - b - 0.6) / 0.45)); ic = ICON[k]
        x0, y0 = bx, by; x1, y1 = slot(i)
        x = x0 + (x1 - x0) * min(1, q); y = y0 + (y1 - y0) * min(1, q) - math.sin(min(1, q) * math.pi) * 220
        im.alpha_composite(ic, (int(x - ic.width / 2), int(y - ic.height / 2)))
    d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 120, "Maddie:", 76, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 205, "The mom friend", 112, PINKB, sh=INK, off=9)
    if t < END:
        i = max(k for k, b in enumerate(BEATS) if t >= b[0]); b, you, k, said = BEATS[i]
        z = int(58 * (1 + 0.2 * (1 - min(1, (t - b) / 0.2))))
        bubble(d, W / 2, 390, "You: " + you, z, fill=PINKB, maxw=860)
        if t > b + 0.7: pg.name_pill(d, W / 2, 560, "Maddie: " + said, RED, int(60 * back_out(min(1, (t - b - 0.7) / 0.25))))
    elif t < ASK:
        bubble(d, W / 2, 390, "You: How does it all fit??", 58, fill=PINKB, maxw=860)
        if t > END + 0.9: bubble(d, W / 2, 560, "Text me when you get home.", 58, maxw=820)
    else:
        q = back_out(min(1, (t - ASK) / 0.3))
        bubble(d, W / 2, 390, "Text me when you get home.", 58, maxw=820)
        pg.name_pill(d, W / 2, 560, "Who is the Maddie in your group?", PINK, max(8, int(54 * q)))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.3, 3.2, 5.3, 7.4, 8.8, 9.6, 10.6, 11.9], os.path.join(out, OUT + "_sheet.png"))
        render(0).save(os.path.join(out, "f0.png")); render(11.5).save(os.path.join(out, "f1.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        sfx = [(.05, "pop")]
        for b, *_ in BEATS: sfx += [(b, "whoosh"), (b + .6, "boing"), (b + 1.0, "coin")]
        sfx += [(END, "whoosh"), (END + .9, "ding"), (ASK, "pop")]
        pg.music(DUR, wav, bpm=100, mood="cute", seed=16, sfx=sfx, duck=[])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
