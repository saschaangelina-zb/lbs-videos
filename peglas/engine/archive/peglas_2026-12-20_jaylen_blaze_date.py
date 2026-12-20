"""Jaylen vs Blaze - who is your Christmas date? Boys duo, POV (viewer picks). Jaylen makes everything a competition
(brings a trophy he won 'for you'), Blaze is chaos (fireworks) and steals food (brought you pizza... ate half of it).
Neutral background studio_boys (pastel checker, alternates with yesterday's grid) + snow. Duo, scale 6."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-20"
DUR = 12.0; S = 6
ST = stage.get("studio_boys"); ST.particles = "snow"
JX, BX = 62, 150                       # set-x Jaylen / Blaze
RED = (200, 66, 56); REDB = (255, 214, 208); BLUE = (70, 84, 139); BLUEB = (214, 222, 250); GOLD = (255, 212, 71)
TROPHY = pg.icon("trophy", 14); FIRE = pg.icon("firework", 14); PIZZA = pg.icon("pizza", 16); SPARK = pg.icon("sparkle", 8)
J1, B1, J2, B2, J3, B3, ASK = 0.6, 2.4, 4.2, 5.6, 7.0, 8.4, 10.3


def pop_icon(im, ic, cx, by, t0, t, grow=1.0, wob=0):
    if t < t0: return
    q = back_out(min(1, (t - t0) / 0.3)) * grow
    s = ic.resize((max(1, int(ic.width * q)), max(1, int(ic.height * q))), Image.NEAREST)
    if wob: s = s.rotate(math.sin(t * 18) * wob, resample=Image.NEAREST, expand=True)
    im.alpha_composite(s, (int(cx - s.width / 2), int(by - s.height)))


def sparks(im, cx, cy, t0, t, n=14, seed=1):
    if t < t0: return
    r = random.Random(seed); a = t - t0
    for i in range(n):
        ang = r.uniform(0, 6.28); sp = r.uniform(260, 520); x = cx + math.cos(ang) * sp * a; y = cy + math.sin(ang) * sp * a + 200 * a * a
        if a > 1.4: continue
        im.alpha_composite(SPARK, (int(x), int(y)))


def render(t):
    cam = stage.cam(t, DUR, 16, 24); im = ST.back(t, cam)
    jx, bx = ST.x(JX, cam), ST.x(BX, cam)
    # props above heads (drawn behind text, in front of background)
    head = ST.feet - 100 * S - 130
    if B3 - 0.2 > t > J1:      # Jaylen's trophy, grows at J2 ("bigger one")
        pop_icon(im, TROPHY, jx, head, J1 + 0.2, t, 1.0 if t < J2 else 1.0 + 0.6 * back_out(min(1, (t - J2) / 0.3)))
    if B3 - 0.2 > t > B1:      # Blaze's firework, bursts
        pop_icon(im, FIRE, bx, head, B1 + 0.2, t, 1.0 if t < B2 else 1.6, wob=6 if t > B2 else 0)
        sparks(im, bx, head - 200, B1 + 0.5, t, seed=2); sparks(im, bx, head - 260, B2 + 0.2, t, n=24, seed=5)
    if t > B3:                 # Blaze's pizza ... half eaten
        pz = PIZZA.copy()
        if t > B3 + 0.9:
            d0 = ImageDraw.Draw(pz); d0.rectangle([pz.width // 2, 0, pz.width, pz.height], fill=(0, 0, 0, 0))
        pop_icon(im, pz, bx, head, B3 + 0.1, t)
    if J3 < t < B3:            # Jaylen hearts
        pop_icon(im, pg.icon("heart", 12), jx + 170, head + 60, J3 + 0.1, t); pop_icon(im, pg.icon("heart", 8), jx - 160, head + 120, J3 + 0.3, t)
    jt = any(a < t < a + 0.9 for a in (J1 + 0.1, J2 + 0.1, J3 + 0.1))
    bt = any(a < t < a + 0.9 for a in (B1 + 0.1, B2 + 0.1, B3 + 0.1))
    jst = pg.blink_state(t, 3, jt); bst = pg.blink_state(t, 8, bt)
    if B3 + 1.0 < t < ASK: jst = "blink"                     # Jaylen deadpan at the half pizza
    shake = int(math.sin(t * 50) * 6) if (J2 < t < J2 + 0.4 or B2 < t < B2 + 0.4) else 0
    ST.put(im, "jaylen", S, JX + (shake / S if J2 < t < J2 + 0.4 else 0), cam, state=jst,
           bob=abs(math.sin(t * 8)) * 12 if J2 < t < B2 else 0)
    ST.put(im, "blaze", S, BX + (shake / S if B2 < t < B2 + 0.4 else 0), cam, state=bst,
           bob=abs(math.sin(t * 9)) * 16 if B2 < t < J3 else 0)
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    a = back_out(min(1, t / 0.25))
    text_raw(d, W / 2, 95 - int(25 * (1 - a)), "Your Christmas date:", 72, INK, sh=WHITE, off=5)
    text_raw(d, W / 2, 185 - int(25 * (1 - a)), "Jaylen or Blaze?", 100, RED, sh=INK, off=8)
    lines = [(J1, B1, "Jaylen: I won this. For you.", REDB), (B1, J2, "Blaze: I got you fireworks!", BLUEB),
             (J2, B2, "Jaylen: Mine is bigger.", REDB), (B2, J3, "Blaze: MINE IS LOUDER!", BLUEB),
             (J3, B3, "Jaylen: Pick me. I never lose.", REDB), (B3, B3 + 0.9, "Blaze: Pick me. I brought pizza.", BLUEB),
             (B3 + 0.9, ASK, "Blaze: ...Half a pizza.", BLUEB)]
    for (t0, t1, s, col) in lines:
        if t0 < t < t1: bubble(d, W / 2, 360, s, 58, fill=col, maxw=900)
    if t > ASK:
        q = max(8, int(60 * back_out(min(1, (t - ASK) / 0.25))))
        pg.name_pill(d, W / 2, 380, "Jaylen or Blaze? Comment!", RED, q)
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0.05, 1.5, 3.2, 4.6, 6.2, 7.6, 8.8, 9.8, 11.5], os.path.join(out, OUT + "_sheet.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=112, mood="hype", seed=20,
                 sfx=[(.05, "pop"), (J1 + 0.2, "ding"), (B1 + 0.2, "pop"), (B1 + 0.5, "swoosh_up"), (J2, "boing"),
                      (B2, "swoosh_up"), (B2 + 0.2, "pop"), (J3, "coin"), (B3 + 0.1, "pop"), (B3 + 0.9, "sad"), (ASK, "pop")])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
