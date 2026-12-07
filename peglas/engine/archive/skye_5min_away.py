"""Short (silent, for 'huss huss huss' sound): Skye running to girls' dinner, '5 min away'."""
import sys, math, random, subprocess
import numpy as np
from PIL import Image, ImageDraw
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from peglas_base import text_raw, text_w, back_out
import rig

W, H, FPS = 1080, 1920, 30
INK = (20, 12, 30); WHITE = (255, 255, 255); GREEN = (77, 141, 69)
COL = {"sasha": (237, 74, 164), "sienna": (215, 110, 245), "ivy": (246, 118, 66), "maddie": (214, 40, 52), "skye": GREEN}
RUN_END = 10.6; DUR = 15.0; GROUND = 1560
SK = {n: im.resize((94 * 6, 134 * 6), Image.NEAREST) for n, im in rig.build("skye")[0].items()}
GIRLS = {k: {n: im.resize((94 * 3, 134 * 3), Image.NEAREST) for n, im in rig.build(k)[0].items()} for k in ("sasha", "maddie", "ivy", "sienna")}
MSGS = [(1.3, "maddie", "where are you??"), (3.3, "skye", "5 min away!!"), (5.6, "sasha", "you said that 40 min ago"),
        (8.0, "ivy", "we ordered dessert")]
R = random.Random(5)
FAR = [(i * 170 + R.randint(0, 40), R.randint(380, 700), R.randint(130, 190)) for i in range(40)]
NEAR = [(i * 300 + R.randint(0, 60), R.randint(600, 900), R.randint(230, 290), R.choice([(70, 50, 100), (90, 60, 110), (60, 46, 90)])) for i in range(40)]


def speed(t):  # world scroll px (eased stop at RUN_END)
    v = 900
    if t < RUN_END: return v * t
    return v * RUN_END + v * 0.35 * (1 - math.exp(-(t - RUN_END) * 3))


def world(t):
    x = speed(t)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for y in range(0, GROUND, 8):  # evening sky
        q = y / GROUND; c = (int(40 + 200 * q ** 2), int(30 + 90 * q ** 2), int(80 + 60 * q))
        d.rectangle([0, y, W, y + 8], fill=c)
    for (bx, bh, bw) in FAR:
        sx = (bx - x * 0.25) % (40 * 170) - 200
        if -bw < sx < W: d.rectangle([sx, GROUND - bh - 300, sx + bw, GROUND], fill=(52, 38, 84))
    for (bx, bh, bw, c) in NEAR:
        sx = (bx - x * 0.6) % (40 * 300) - 300
        if -bw < sx < W:
            d.rectangle([sx, GROUND - bh, sx + bw, GROUND], fill=c)
            for wy in range(GROUND - bh + 40, GROUND - 60, 90):
                for wx in range(int(sx) + 30, int(sx + bw) - 50, 70):
                    if (wx // 70 + wy // 90 + int(bx)) % 3: d.rectangle([wx, wy, wx + 34, wy + 46], fill=(255, 212, 120))
    # restaurant (appears at the end)
    rx = 330 + (speed(DUR) - x)
    if rx < W:
        d.rectangle([rx, GROUND - 900, rx + 700, GROUND], fill=(200, 70, 60))
        d.rectangle([rx + 40, GROUND - 880, rx + 660, GROUND - 760], fill=(255, 240, 220), outline=INK, width=6)
        text_raw(d, rx + 350, GROUND - 860, "PIZZERIA", 76, (200, 70, 60), sh=INK, off=4)
        for k in range(7): d.rectangle([rx + k * 100, GROUND - 740, rx + k * 100 + 50, GROUND - 700], fill=(255, 255, 255))
        d.rectangle([rx + 240, GROUND - 540, rx + 460, GROUND], fill=(80, 40, 30), outline=INK, width=6)
        d.rectangle([rx + 270, GROUND - 470, rx + 430, GROUND - 400], fill=WHITE, outline=INK, width=4)
        text_raw(d, rx + 350, GROUND - 462, "CLOSED", 40, (200, 40, 40), sh=None, off=0)
    # lamps
    for i in range(30):
        lx = (i * 520 - x * 1.0) % (30 * 520) - 200
        if -50 < lx < W + 50 and x - 900 * RUN_END < 1:
            d.rectangle([lx, GROUND - 620, lx + 16, GROUND], fill=(30, 24, 40))
            d.rectangle([lx - 30, GROUND - 640, lx + 46, GROUND - 610], fill=(30, 24, 40))
            d.ellipse([lx - 60, GROUND - 620, lx + 76, GROUND - 560], fill=(255, 230, 150))
    # sidewalk
    d.rectangle([0, GROUND, W, H], fill=(120, 110, 130))
    for i in range(20):
        tx = (i * 160 - x * 1.0) % (20 * 160) - 160
        d.line([(tx, GROUND), (tx - 60, H)], fill=(100, 92, 112), width=5)
    d.rectangle([0, GROUND, W, GROUND + 12], fill=(150, 140, 160))
    return im


def bubble(im, y, who, text, age):
    d = ImageDraw.Draw(im); a = back_out(min(1, age / 0.25))
    me = who == "skye"; sz = 48; tw = text_w(d, text, sz)
    bw = max(tw, text_w(d, who.capitalize(), 34)) + 70; bh = 150
    x = W - 50 - bw if me else 50
    x += int((1 - a) * (200 if me else -200))
    fill = (120, 200, 110) if me else WHITE
    d.rounded_rectangle([x, y, x + bw, y + bh], 32, fill=fill, outline=INK, width=5)
    text_raw(d, x + 35 + text_w(d, who.capitalize(), 34) / 2, y + 16, who.capitalize(), 34, INK if me else COL[who], sh=None, off=0)
    text_raw(d, x + 35 + tw / 2, y + 70, text, sz, INK, sh=None, off=0)


def render(t):
    im = world(t); d = ImageDraw.Draw(im)
    running = t < RUN_END
    # header
    d.rectangle([0, 0, W, 230], fill=(16, 10, 28))
    text_raw(d, W / 2, 40, "Skye: 5 min away", 82, WHITE, sh=INK, off=6)
    text_raw(d, W / 2, 140, "(dinner started at 7)", 48, (255, 212, 71), sh=INK, off=4)
    # clock
    mins = 40 + int(min(t, RUN_END) * 3.3); text_raw(d, W - 130, 260, f"8:{mins - 60:02d}" if mins >= 60 else f"7:{mins:02d}", 56, WHITE, sh=INK, off=5)
    # skye
    if running:
        ph = (t * 4) % 1; bob = int(abs(math.sin(ph * math.pi)) * 46)
        fr = "open" if int(t * 6) % 2 else "half"
        fg = SK[fr]; tilt = 6 * math.sin(t * 8 * math.pi / 2)
        fgr = fg.rotate(tilt, resample=Image.NEAREST, expand=True)
        fx = 220 - (fgr.width - fg.width) // 2; fy = GROUND - fg.height - bob + 6
        d.ellipse([fx + 130, GROUND - 16, fx + 430, GROUND + 18], fill=(90, 82, 100))
        for k in range(4):  # speed lines
            yy = fy + 250 + k * 120; xl = fx - 40 - ((t * 900 + k * 70) % 200)
            d.rectangle([xl - 140, yy, xl, yy + 10], fill=(255, 255, 255))
        im.alpha_composite(fgr, (fx, fy))
        if int(t * 4) != int((t - 1 / FPS) * 4) or True:
            pass
        # dust
        for k in range(3):
            age = (t * 4 + k / 3) % 1
            px = fx + 200 - age * 260; py = GROUND - 20 - age * 40
            r = int(18 + age * 30); d = ImageDraw.Draw(im)
            d.ellipse([px - r, py - r, px + r, py + r], fill=(200, 195, 210))
        # huss
        n = int(t / 0.33)
        for m in range(max(0, n - 1), n + 1):
            age = t - m * 0.33
            if 0 <= age < 0.45:
                rr = random.Random(m)
                text_raw(d, 770 + rr.randint(-60, 60), 1150 + rr.randint(-80, 80) - int(age * 120), "huss", 70, WHITE, sh=INK, off=5)
        # messages (stack, newest at bottom)
        shown = [(mt, w, s) for (mt, w, s) in MSGS if mt <= t][-3:]
        for j, (mt, w, s) in enumerate(shown):
            bubble(im, 360 + j * 180, w, s, t - mt)
    else:
        lt = t - RUN_END
        fg = SK["blink" if 1.2 < lt < 1.4 else ("half" if lt < 0.6 else "base")]
        fx = int(220 - 220 * min(1, lt / 0.5)); fy = GROUND - fg.height + 6
        im.alpha_composite(fg, (fx, fy))
        # girls walking out of the restaurant with to-go boxes
        for j, k in enumerate(("sasha", "maddie", "ivy")):
            q = max(0, min(1, (lt - 0.4 - j * 0.15) / 0.6))
            g = GIRLS[k]["base"]
            gx = int(560 + j * 150 + (1 - q) * 300); gy = GROUND - g.height + 6 - int(abs(math.sin(lt * 6 + j)) * 8 * (1 - q))
            im.alpha_composite(g, (gx, gy))
        d = ImageDraw.Draw(im)
        if lt > 1.4:
            a = back_out(min(1, (lt - 1.4) / 0.3))
            s = "Bye Skye!"; tw = text_w(d, s, 60)
            d.rounded_rectangle([760 - tw / 2 - 40, 960, 760 + tw / 2 + 40, 1080], 30, fill=WHITE, outline=INK, width=5)
            text_raw(d, 760, 985, s, max(8, int(60 * a)), INK, sh=None, off=0)
        if lt > 2.6:
            s = "...am I late?"; tw = text_w(d, s, 60)
            d.rounded_rectangle([300 - tw / 2 - 40, 640, 300 + tw / 2 + 40, 760], 30, fill=(120, 200, 110), outline=INK, width=5)
            text_raw(d, 300, 665, s, 60, INK, sh=None, off=0)
    return im.convert("RGB")


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        ts = [0.5, 3.6, 6.0, 9.0, 12.2, 14.5]
        ims = [render(x).resize((270, 480)) for x in ts]
        sh = Image.new("RGB", (270 * len(ims), 480)); [sh.paste(m, (i * 270, 0)) for i, m in enumerate(ims)]
        sh.save("skye_sheet.png"); print(DUR)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "skye_5min.mp4")], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)): p.stdin.write(render(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print("ok", DUR)
