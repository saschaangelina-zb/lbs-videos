"""Maddie x Mateo (the ship that worked) - Christmas gift. Maddie gives Mateo a big gift, he says "k." (his running gag),
Maddie is furious... then Mateo hands her a tiny box: a pizza with NO pineapple (she hates pineapple pizza). "I listened."
Neutral background grid_maddie (white + red checker bands, alternates with yesterday's studio checker) + snow. Duo, scale 6."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-19"
DUR = 12.0; S = 6
ST = stage.get("grid_maddie"); ST.particles = "snow"
MX, TX = 62, 150                       # set-x Maddie / Mateo
RED = (214, 40, 52); REDB = (255, 205, 205); GREY = (91, 86, 90); GREYB = (225, 225, 232); GOLD = (255, 212, 71)
HEART = pg.icon("heart", 12); HEART_S = pg.icon("heart", 8); PIZZA = pg.icon("pizza", 10)
GIVE, K, MAD, BOX, OPEN, LOVE = 0.5, 2.6, 4.0, 5.8, 7.0, 8.4


def gift(d, cx, by, s, col=(220, 45, 60), rib=(255, 212, 71), lid=0):
    """Pixel gift box, centre-x cx, bottom by, size s (px per pixel unit, 12x10 units)."""
    w, h = 12 * s, 9 * s
    x0, y0 = cx - w / 2, by - h
    d.rectangle([x0, y0, x0 + w, by], fill=col, outline=INK, width=max(3, s // 2))
    d.rectangle([cx - s, y0, cx + s, by], fill=rib)
    ly = y0 - 3 * s - lid
    d.rectangle([x0 - s, ly, x0 + w + s, ly + 3 * s], fill=col, outline=INK, width=max(3, s // 2))
    d.rectangle([cx - s, ly, cx + s, ly + 3 * s], fill=rib)
    if not lid:
        d.ellipse([cx - 4 * s, ly - 3 * s, cx, ly + s], outline=rib, width=s)
        d.ellipse([cx, ly - 3 * s, cx + 4 * s, ly + s], outline=rib, width=s)


def hearts(im, t):
    if t < LOVE: return
    r = random.Random(3)
    for i in range(18):
        t0 = LOVE + i * 0.12
        if t < t0: continue
        a = t - t0; x = r.uniform(80, W - 260); y = r.uniform(900, 1450) - a * 120 + math.sin(a * 3 + i) * 14
        sp = HEART if i % 2 else HEART_S; q = back_out(min(1, a / 0.3))
        s2 = sp.resize((max(1, int(sp.width * q)), max(1, int(sp.height * q))), Image.NEAREST)
        im.alpha_composite(s2, (int(x), int(y)))


def render(t):
    cam = stage.cam(t, DUR, 16, 24); im = ST.back(t, cam)
    hearts(im, t)
    m_talk = any(a < t < a + 0.8 for a in (GIVE + 0.1, MAD + 0.1))
    t_talk = any(a < t < a + 0.6 for a in (K + 0.1, LOVE + 0.1))
    mst = pg.blink_state(t, 2, m_talk)
    if K + 0.5 < t < MAD: mst = "blink"                    # Maddie: deadpan stare
    ST.put(im, "maddie", S, MX, cam, state=mst, bob=abs(math.sin(t * 7)) * 14 if t > LOVE else 0)
    shake = int(math.sin(t * 50) * 8) if MAD < t < MAD + 0.6 else 0
    ST.put(im, "mateo", S, TX + shake / S, cam, state=pg.blink_state(t, 7, t_talk))
    d = ImageDraw.Draw(im)
    # big gift: appears at Maddie, slides to Mateo
    if GIVE < t < BOX + 0.4:
        p = pg.ease((t - GIVE - 0.6) / 0.7); sx = ST.x(MX + 34 + (TX - 38 - MX - 34) * p, cam)
        q = back_out(min(1, (t - GIVE) / 0.3)); s = max(2, int(14 * q))
        gift(d, sx, ST.feet - 4, s)
    # tiny box from Mateo, opens -> pizza without pineapple
    if t > BOX:
        p = back_out(min(1, (t - BOX) / 0.4)); bx = W / 2; by = 880 + int(60 * (1 - p))
        if t < OPEN: gift(d, bx, by, max(2, int(12 * p)), col=(70, 150, 90), rib=(255, 255, 255))
        else:
            q = pg.eout((t - OPEN) / 0.5)
            pz = PIZZA.resize((max(1, int(PIZZA.width * q)), max(1, int(PIZZA.height * q))), Image.NEAREST)
            im.alpha_composite(pz, (int(bx - pz.width / 2), int(by - 100 - pz.height * q)))
            d = ImageDraw.Draw(im); gw = 12 * 12
            d.rectangle([bx - gw / 2, by - 9 * 12, bx + gw / 2, by], fill=(70, 150, 90), outline=INK, width=6)
            d.rectangle([bx - 12, by - 9 * 12, bx + 12, by], fill=WHITE)
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    a = back_out(min(1, t / 0.25))
    text_raw(d, W / 2, 95 - int(25 * (1 - a)), "Maddie + Mateo", 80, INK, sh=WHITE, off=5)
    text_raw(d, W / 2, 190 - int(25 * (1 - a)), "Christmas gifts", 96, RED, sh=INK, off=8)
    if GIVE < t < K: bubble(d, W / 2, 400, "Maddie: Merry Christmas!", 60, fill=REDB, maxw=900)
    elif K < t < MAD: bubble(d, W / 2, 400, "Mateo: k.", 84, fill=GREYB)
    elif MAD < t < BOX: bubble(d, W / 2, 400, "Maddie: K?! That is it?!", 62, fill=REDB, maxw=900)
    elif BOX < t < LOVE: bubble(d, W / 2, 400, "Mateo: Wait. For you.", 62, fill=GREYB)
    elif LOVE < t < 10.6: bubble(d, W / 2, 400, "Mateo: No pineapple. I listened.", 56, fill=GREYB, maxw=900)
    if t > 10.6:
        q = max(8, int(64 * back_out(min(1, (t - 10.6) / 0.25))))
        pg.name_pill(d, W / 2, 420, "Rate his gift 1 to 10", RED, q)
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0.05, 1.5, 3.2, 4.4, 6.4, 7.6, 9.0, 10.0, 11.5], os.path.join(out, OUT + "_sheet.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=100, mood="cozy", seed=19,
                 sfx=[(.05, "pop"), (GIVE, "pop"), (GIVE + 0.6, "whoosh"), (K, "tick"), (MAD, "boing"), (BOX, "pop"),
                      (OPEN, "ding"), (LOVE, "coin")] + [(LOVE + i * 0.25, "pop") for i in range(5)] + [(10.6, "pop")],
                 duck=[(K, MAD)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
