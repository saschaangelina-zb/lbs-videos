"""Mateo replies 3 days later (ep. 1). POV: your messages pile up around him until he answers: k. Then the sweet twist."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-08"
DUR = 12.0; S = 6; MX = 110
ST = stage.get("bedroom"); FLOOR = ST.feet // S + 6
PINKB = (255, 190, 220); GOLD = (255, 212, 71)
BEATS = [(0, "Day 1"), (2.4, "Day 2"), (4.7, "Day 3")]
TURN = 8.8                                   # playlist reveal: every message becomes a heart

GLYPH = {"?": ["011110", "110011", "000110", "001100", "000000", "001100"],
         "!": ["001100", "001100", "001100", "001100", "000000", "001100"],
         "h": ["110110", "111110", "111110", "011100", "001000", "000000"]}


def msg(kind, fill, ink):
    im = Image.new("RGBA", (18, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([1, 0, 16, 12], fill=fill, outline=INK); d.rectangle([0, 1, 17, 11], fill=fill)
    d.line([(0, 1), (0, 11)], fill=INK); d.line([(17, 1), (17, 11)], fill=INK)
    d.polygon([(4, 12), (8, 12), (4, 15)], fill=fill); d.line([(3, 12), (3, 15)], fill=INK); d.line([(4, 15), (8, 12)], fill=INK)
    d.line([(2, 1), (15, 1)], fill=WHITE)
    for y, r in enumerate(GLYPH[kind]):
        for x, c in enumerate(r):
            if c == "1": d.point((6 + x, 3 + y), fill=ink)
    return im.resize((18 * S, 16 * S), Image.NEAREST)


MS = [msg("?", PINKB, (200, 30, 110)), msg("!", (255, 240, 248), (200, 30, 110)), msg("?", (250, 150, 200), WHITE)]
HE = msg("h", WHITE, (230, 50, 90))


def pile():
    """Columns fill up bottom to top; high at the sides, low in front of him so the face stays free."""
    r = random.Random(5); out = []
    for row in range(8):
        cols = []
        for c in range(-1, 14):
            x = c * 17 + (row % 2) * 8; dist = abs(x + 9 - MX)
            top = 40 + max(0, dist - 24) * 0.85
            y = row * 12
            if y + 13 <= min(top, 98): cols.append((x + r.randint(-1, 1), FLOOR - 14 - y + r.randint(-1, 1), dist > 34 and row > 2))
        r.shuffle(cols); out += cols
    n = len(out); n1 = int(n * .12); n2 = int(n * .48); res = []
    for i, (x, y, back) in enumerate(out):
        if i < n1: t = 0.9 + i / n1 * 1.2
        elif i < n2: t = 2.5 + (i - n1) / (n2 - n1) * 1.7
        else: t = 4.8 + (i - n2) / (n - n2) * 1.5
        res.append((t, x, y, back, r.randrange(3)))
    return res


PILE = pile()


def draw_pile(im, t, cam, back):
    for j, (t0, x, y, b, k) in enumerate(PILE):
        if b != back or t < t0: continue
        q = min(1, (t - t0) / 0.32); yy = y * S - (1 - q * q) * 1100
        hop = max(0, math.sin(min(1, max(0, (t - TURN - (j % 9) * .03) / .4)) * math.pi)) * 50
        sp = HE if t > TURN + (j % 9) * .03 else MS[k]
        im.paste(sp, (ST.x(x, cam), int(yy - hop)), sp)


def render(t):
    cam = stage.cam(t, DUR, 10, 30); im = ST.back(t, cam)
    draw_pile(im, t, cam, True)
    ST.put(im, "mateo", S, MX, cam, state=pg.blink_state(t, 3, 7.35 < t < 7.7 or 9.0 < t < 10.0))
    draw_pile(im, t, cam, False)
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 130, "POV: You text", 76, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 215, "Mateo", 140, (255, 190, 220), sh=INK, off=10)
    i = max(k for k, b in enumerate(BEATS) if t >= b[0]); s = BEATS[i][1]
    z = 1 + 0.25 * (1 - min(1, (t - BEATS[i][0]) / 0.25)) if i else 1
    sz = int(66 * z); tw = pg.text_w(d, s, sz)
    d.rounded_rectangle([W / 2 - tw / 2 - 34, 400, W / 2 + tw / 2 + 34, 410 + sz + 24], 22, fill=INK, outline=GOLD, width=6)
    text_raw(d, W / 2, 412, s, sz, GOLD)
    if t < 2.4: bubble(d, W / 2, 550, "You: Hey! What are you up to?", 54, fill=PINKB)
    elif t < 4.7: bubble(d, W / 2, 550, "You: Hello?? Are you alive?", 54, fill=PINKB)
    elif t < 6.4: bubble(d, W / 2, 550, "You: MATEO!!!", 78, fill=PINKB)
    elif t < 7.35: bubble(d, W / 2, 550, "Mateo is typing" + "." * (1 + int((t - 6.4) / .22) % 3), 54)
    elif t < TURN: bubble(d, W / 2, 550, "k", int(60 + 80 * back_out(min(1, (t - 7.35) / .25))))
    else:
        bubble(d, W / 2, 550, "Sorry. I was making you a playlist.", 62, maxw=760)
        if t > 10.2: pg.name_pill(d, W / 2, 775, "Forgive him?", (237, 74, 164), max(8, int(76 * back_out(min(1, (t - 10.2) / .25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.8, 3.6, 5.2, 6.35, 7.0, 8.0, 9.0, 11.2], os.path.join(out, OUT + "_sheet.png"))
        render(11.2).resize((540, 960)).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=92, mood="chill", seed=8,
                 sfx=[(.05, "pop"), (2.4, "whoosh"), (4.7, "whoosh")] + [(p[0] + .3, "tick") for p in PILE[::3]] + [(6.4 + k * .22, "tick") for k in range(4)]
                 + [(7.35, "boing"), (TURN, "ding"), (TURN + .15, "coin"), (10.2, "pop")], duck=[(6.4, 8.7)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
