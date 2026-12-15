"""Mateo replies 3 days later (ep. 2, Christmas). POV: you invite him to the party, messages pile up in the snow,
he answers "k" ... then the twist: he built you a snowman."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, text_raw, back_out, bubble

OUT = "peglas_2026-12-15"
DUR = 12.0; S = 6; MX = 92; SX = 148
ST = stage.get("winter_street"); FLOOR = ST.feet // S + 6
PINKB = (255, 190, 220); GOLD = (255, 212, 71); PINK = (237, 74, 164)
BEATS = [(0, "Day 1"), (2.4, "Next day"), (4.7, "Day 3")]
TURN = 8.6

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


def snowman_img():
    """Own pixel snowman with a pink scarf and a little bow, low-res then x6."""
    lo = Image.new("RGBA", (40, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(lo)
    SN = (244, 246, 255); SH = (200, 210, 236)
    d.ellipse([4, 26, 36, 55], fill=SN, outline=INK); d.arc([6, 30, 34, 54], 20, 160, fill=SH)
    d.ellipse([9, 8, 31, 30], fill=SN, outline=INK); d.arc([11, 11, 29, 29], 30, 150, fill=SH)
    d.rectangle([15, 16, 16, 17], fill=INK); d.rectangle([23, 16, 24, 17], fill=INK)
    d.polygon([(19, 19), (21, 19), (27, 21), (20, 21)], fill=(245, 140, 40), outline=(160, 80, 20))
    for x in (16, 18, 20, 22, 24): d.point((x, 24 + (1 if x in (18, 22) else 0) + (1 if x == 20 else 0)), fill=INK)
    d.ellipse([13, 18, 15, 20], fill=(255, 170, 200)); d.ellipse([25, 18, 27, 20], fill=(255, 170, 200))
    d.rectangle([9, 28, 31, 32], fill=PINK, outline=INK); d.rectangle([24, 30, 28, 42], fill=PINK, outline=INK)
    for x in range(11, 30, 3): d.point((x, 30), fill=(255, 190, 220))
    d.polygon([(14, 6), (20, 9), (14, 12)], fill=PINK, outline=INK); d.polygon([(26, 6), (20, 9), (26, 12)], fill=PINK, outline=INK)
    d.rectangle([19, 8, 21, 10], fill=(255, 190, 220), outline=INK)
    for y in (37, 43, 49): d.rectangle([19, y, 21, y + 2], fill=(60, 40, 50))
    d.line([(5, 36), (0, 30)], fill=(110, 70, 40), width=1); d.line([(35, 36), (40, 29)], fill=(110, 70, 40), width=1)
    return lo.resize((40 * 9, 56 * 9), Image.NEAREST)


SNOW = snowman_img()


def pile():
    r = random.Random(5); out = []
    for row in range(8):
        for c in range(-1, 14):
            x = c * 17 + (row % 2) * 8; dist = abs(x + 9 - MX)
            top = 40 + max(0, dist - 24) * 0.85
            y = row * 12
            if y + 13 <= min(top, 98): out.append((x + r.randint(-1, 1), FLOOR - 14 - y + r.randint(-1, 1), dist > 34 and row > 2))
    r.shuffle(out); n = len(out); n1 = int(n * .12); n2 = int(n * .48); res = []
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
        tt = t - TURN - (j % 11) * .03
        if tt > 0:                                  # every message becomes a heart and floats away
            if tt > 1.6: continue
            sp = HE; yy -= tt * tt * 900; xx = ST.x(x, cam) + math.sin(j + tt * 4) * 30
            im.paste(sp, (int(xx), int(yy)), sp); continue
        im.paste(MS[k], (ST.x(x, cam), int(yy)), MS[k])


def render(t):
    cam = stage.cam(t, DUR, 8, 22); im = ST.back(t, cam)
    draw_pile(im, t, cam, True)
    if t > TURN + 0.2:                               # snowman pops out of the snow
        q = back_out(min(1, (t - TURN - 0.2) / 0.45)); h = max(1, int(SNOW.height * q))
        sm = SNOW.resize((SNOW.width, h), Image.NEAREST)
        im.alpha_composite(sm, (ST.x(SX, cam) - SNOW.width // 2, ST.feet + 12 - h))
    ST.put(im, "mateo", S, MX, cam, state=pg.blink_state(t, 3, 7.2 < t < 7.55 or 8.9 < t < 9.9))
    draw_pile(im, t, cam, False)
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    text_raw(d, W / 2, 130, "POV: You text", 76, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 215, "Mateo", 140, PINKB, sh=INK, off=10)
    i = max(k for k, b in enumerate(BEATS) if t >= b[0]); s = BEATS[i][1]
    z = 1 + 0.25 * (1 - min(1, (t - BEATS[i][0]) / 0.25)) if i else 1
    sz = int(66 * z); tw = pg.text_w(d, s, sz)
    if t <= 10.1:
        d.rounded_rectangle([W / 2 - tw / 2 - 34, 400, W / 2 + tw / 2 + 34, 410 + sz + 24], 22, fill=INK, outline=GOLD, width=6)
        text_raw(d, W / 2, 412, s, sz, GOLD)
    if t < 2.4: bubble(d, W / 2, 550, "You: Coming to the Christmas party?", 54, fill=PINKB, maxw=760)
    elif t < 4.7: bubble(d, W / 2, 550, "You: Hello?? It is TONIGHT", 54, fill=PINKB)
    elif t < 6.3: bubble(d, W / 2, 550, "You: MATEO!!!", 78, fill=PINKB)
    elif t < 7.2: bubble(d, W / 2, 550, "Mateo is typing" + "." * (1 + int((t - 6.3) / .22) % 3), 54)
    elif t < TURN: bubble(d, W / 2, 550, "k", int(60 + 80 * back_out(min(1, (t - 7.2) / .25))))
    else:
        bubble(d, W / 2, 550, "Sorry. I was building you a snowman.", 60, maxw=760)
        if t > 10.1: pg.name_pill(d, W / 2, 398, "Forgive him? Yes or no?", PINK, max(8, int(64 * back_out(min(1, (t - 10.1) / .25)))))
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.8, 3.6, 5.2, 6.6, 7.6, 8.9, 9.6, 11.5], os.path.join(out, OUT + "_sheet.png"))
        render(11.5).resize((540, 960)).save(os.path.join(out, "f.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=92, mood="cozy", seed=15,
                 sfx=[(.05, "pop"), (2.4, "whoosh"), (4.7, "whoosh")] + [(p[0] + .3, "tick") for p in PILE[::3]] + [(6.3 + k * .22, "tick") for k in range(4)]
                 + [(7.2, "boing"), (TURN, "ding"), (TURN + .3, "coin"), (10.1, "pop")], duck=[(6.3, 8.5)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
