"""Skye: 5 min away, ep. 2 - Secret Santa. Girls only: Sasha, Sienna, Ivy, Maddie wait at the gift exchange; Skye arrives at 11:59 PM.
Punchline: her Secret Santa gift is a watch. On-screen either/or question at the end."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from PIL import Image, ImageDraw
import pg, stage
from pg import W, H, INK, WHITE, COL, text_raw, back_out, bubble

OUT = "peglas_2026-12-14"
DUR = 12.0; SC = 4
ST = stage.get("party")
GREEN = (160, 235, 130); GOLD = (255, 212, 71)
BEATS = [(0, "7:00 PM"), (2.6, "8:15 PM"), (5.0, "9:40 PM"), (7.3, "11:59 PM")]
GIFTS = [(46, (255, 90, 170), (255, 212, 71)), (78, (90, 200, 255), (255, 255, 255)), (110, (130, 230, 140), (255, 90, 170)),
         (142, (200, 120, 255), (255, 212, 71))]


def beat(t): return max(i for i, b in enumerate(BEATS) if t >= b[0])


def gift(im, x, cam, c, rib, w=16, h=12, lift=0):
    lo = Image.new("RGBA", (w + 6, h + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(lo)
    d.rectangle([1, 5, w, h + 5], fill=c, outline=INK); d.rectangle([0, 3, w + 1, 7], fill=pg.tint(c, 0.7), outline=INK)
    m = (w + 1) // 2; d.rectangle([m - 1, 3, m + 1, h + 5], fill=rib)
    d.line([(m - 4, 0), (m - 1, 3)], fill=rib, width=2); d.line([(m + 4, 0), (m + 1, 3)], fill=rib, width=2)
    lo = lo.resize((lo.width * 6, lo.height * 6), Image.NEAREST)
    im.alpha_composite(lo, (int(ST.x(x, cam) - lo.width / 2), int(ST.feet - lo.height + 6 - lift)))


def asleep(t, i, start):  # closed eyes once they fall asleep
    return "blink" if t > start else None


def render(t):
    cam = stage.cam(t, 10.0, 12, 20); im = ST.back(t, cam); i = beat(t)
    # the gifts under the girls' feet (one per girl, Skye's spot stays empty)
    for gx, c, rib in GIFTS: gift(im, gx + 16, cam, c, rib)
    sl = [9.9, 7.4, 7.6, 7.8]   # Maddie wakes up for the punchline; the others sleep at 11:59
    girls = [("maddie", 46), ("sasha", 78), ("sienna", 110), ("ivy", 142)]
    for k, (key, x) in enumerate(girls):
        talk = {"maddie": (0.6 < t < 1.6) or (10.0 < t < 11.0), "sasha": 2.9 < t < 3.9, "sienna": 0, "ivy": 5.3 < t < 6.3}[key]
        st = pg.blink_state(t, k + 1, talk)
        if key == "maddie" and 7.5 < t < 9.9: st = "blink"
        elif key != "maddie" and t > sl[k]: st = "blink"
        bob = 0; dx = 0
        if key == "sienna" and 2.6 < t < 7.3:            # Sienna dances alone (her running gag)
            bob = abs(math.sin(t * 9)) * 26; dx = 3 * math.sin(t * 4.5)
        if key == "ivy" and 5.0 < t < 7.3: dx = 0
        ST.put(im, key, SC, x + dx, cam, state=st, bob=bob)
    if i >= 2:   # Ivy opened her own gift: torn box
        pass
    if t > 8.4:   # Skye rushes in with a tiny gift
        q = pg.eout((t - 8.4) / 0.5); sx = 250 - 76 * q
        ST.put(im, "skye", SC, sx, cam, state=pg.blink_state(t, 5, 8.9 < t < 9.9), bob=abs(math.sin((t - 8.4) * 12)) * 24 * (t < 8.9))
        gift(im, sx - 10, cam, (255, 90, 90), GOLD, w=10, h=8, lift=30)
    if i >= 1:
        for k in range(min(i, 3)):   # zzz over sleeping heads at 11:59
            pass
    ST.front(im, t, cam); d = ImageDraw.Draw(im)
    if t > 7.6 and t < 9.9:
        z = pg.icon("zzz", 9)
        for k, (key, x) in enumerate(girls):
            if t > sl[k] or key == "maddie":
                im.alpha_composite(z, (ST.x(x, cam) + 30, int(ST.feet - 134 * SC + 10 + 12 * math.sin(t * 3 + k))))
    # hook: readable from frame 1
    d.rounded_rectangle([W / 2 - 300, 52, W / 2 + 300, 128], 26, fill=(255, 90, 90), outline=INK, width=5)
    text_raw(d, W / 2, 70, "Secret Santa edition", 50, WHITE)
    text_raw(d, W / 2, 150, "Skye said:", 72, WHITE, sh=INK, off=7)
    text_raw(d, W / 2, 232, "5 min away!", 120, GREEN, sh=INK, off=10)
    if t < 10.6:
        z = 1 + 0.25 * (1 - min(1, (t - BEATS[i][0]) / 0.25)) if i else 1
        s = BEATS[i][1]; sz = int(68 * z); tw = pg.text_w(d, s, sz)
        d.rounded_rectangle([W / 2 - tw / 2 - 34, 520, W / 2 + tw / 2 + 34, 530 + sz + 26], 22, fill=INK, outline=GOLD, width=6)
        text_raw(d, W / 2, 532, s, sz, GOLD)
    else:   # concrete either/or question on screen (comment hook)
        d.rounded_rectangle([90, 515, W - 90, 680], 26, fill=INK, outline=GOLD, width=6)
        text_raw(d, W / 2, 530, "Are you early or late?", 58, WHITE)
        text_raw(d, W / 2, 600, "Be honest!", 52, GOLD)
    if 0.5 < t < 2.6: bubble(d, W / 2, 690, "Maddie: Gifts at 7. Be on time!", 50)
    if 1.3 < t < 2.6: bubble(d, W / 2, 810, "Skye: 5 min!!", 54, fill=GREEN)
    if 2.9 < t < 5.0: bubble(d, W / 2, 690, "Sasha: Selfie number 87...", 50)
    if 3.8 < t < 5.0: bubble(d, W / 2, 810, "Skye: Almost there!!", 54, fill=GREEN)
    if 5.3 < t < 7.3: bubble(d, W / 2, 690, "Ivy: I opened my own gift.", 50)
    if 6.2 < t < 7.3: bubble(d, W / 2, 810, "Skye: Literally 5 min!!", 54, fill=GREEN)
    if 8.9 < t < 10.6: bubble(d, W / 2, 700, "Skye: Merry Christmas! Am I early?", 50, fill=GREEN)
    if t > 10.0: bubble(d, W / 2, 820 if t < 10.6 else 740, "Maddie: Your gift is a watch.", 56, col=COL["maddie"])
    return im.convert("RGB")


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out"); os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0, 1.8, 3.2, 4.4, 5.8, 6.8, 8.0, 8.7, 9.4, 10.3, 11.0, 11.8], os.path.join(out, OUT + "_sheet.png"))
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=112, mood="cute", seed=14,
                 sfx=[(.5, "pop"), (1.3, "ding"), (2.6, "whoosh"), (2.9, "pop"), (3.8, "ding"), (5.0, "whoosh"), (5.3, "pop"), (6.2, "ding"),
                      (7.3, "whoosh"), (8.4, "swoosh_up"), (8.9, "pop"), (10.0, "boing"), (10.6, "ding")], duck=[(7.5, 8.4), (9.8, 11.0)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
