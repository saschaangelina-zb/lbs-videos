"""Short loop: 'Be honest... which one is your type?' (girls or boys edition). usage: python type.py girls|boys [sheet]"""
import sys, math, subprocess
from PIL import Image, ImageDraw
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from peglas_base import text_raw, text_w, back_out
import rig
W, H, FPS = 1080, 1920, 30
INK = (20, 12, 30); WHITE = (255, 255, 255)
COL = {"sasha": (237, 74, 164), "sienna": (215, 110, 245), "skye": (77, 141, 69), "ivy": (246, 118, 66),
       "maddie": (214, 40, 52), "enzo": (112, 78, 70), "jaylen": (200, 66, 56), "blaze": (70, 84, 139),
       "mateo": (91, 86, 90), "kenzo": (78, 96, 61)}
ED = sys.argv[1]
KEYS = ["sasha", "sienna", "skye", "ivy", "maddie"] if ED == "girls" else ["enzo", "jaylen", "blaze", "mateo", "kenzo"]
BGC = (255, 226, 238) if ED == "girls" else (222, 232, 250)
ACC = (237, 74, 164) if ED == "girls" else (70, 110, 220)
SPOT = 1.25; DUR = 5 * SPOT + 1.0
# order: back row (2) then front row (3); numbering left->right per row
POS = [(300, 1180, 3), (780, 1180, 3), (190, 1620, 3), (540, 1620, 3), (890, 1620, 3)]
NUM = [1, 2, 3, 4, 5]
RF = {k: {n: rig.build(k)[0][n].resize((320, 456), Image.NEAREST) for n in ("base", "blink")} for k in KEYS}


def render(t):
    im = Image.new("RGBA", (W, H), BGC + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 80):
        for x in range(0, W, 80):
            if (x // 80 + y // 80) % 2 == 0: d.rectangle([x, y, x + 79, y + 79], fill=tuple(max(0, c - 8) for c in BGC))
    text_raw(d, W / 2, 110, "Be honest...", 70, INK)
    text_raw(d, W / 2, 205, "which one is", 104, ACC, sh=INK, off=8)
    text_raw(d, W / 2, 325, "your type?", 104, ACC, sh=INK, off=8)
    text_raw(d, W / 2, 470, "Comment the number", 50, INK)
    cur = int(t / SPOT) if t < 5 * SPOT else -1
    lt = t - cur * SPOT
    for j, k in enumerate(KEYS):
        x, base, _ = POS[j]; on = (j == cur)
        if on:  # spotlight
            sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sp)
            sd.polygon([(x - 40, 520), (x + 40, 520), (x + 200, base + 30), (x - 200, base + 30)], fill=(255, 255, 210, 90))
            sd.ellipse([x - 190, base - 20, x + 190, base + 40], fill=(255, 255, 210, 150)); im.alpha_composite(sp)
        d = ImageDraw.Draw(im)
        dim = cur >= 0 and not on
        f = RF[k]["blink" if on and 0.7 < lt < 0.8 else "base"]
        hop = int(math.sin(min(1, lt / 0.3) * math.pi) * 50) if on else 0
        sc = 1.12 if on else 1.0
        if sc != 1.0: f = f.resize((int(f.width * sc), int(f.height * sc)), Image.NEAREST)
        if dim:
            f = f.copy(); a = f.split()[3]; f = Image.blend(f, Image.new("RGBA", f.size, BGC + (255,)), 0.35); f.putalpha(a)
        d.ellipse([x - 110, base - 12, x + 110, base + 14], fill=tuple(max(0, c - 30) for c in BGC))
        im.alpha_composite(f, (int(x - f.width / 2), int(base - f.height - hop)))
        d = ImageDraw.Draw(im)
        r = 46 if on else 38
        d.ellipse([x - r, base + 30, x + r, base + 30 + 2 * r], fill=COL[k] if on else WHITE, outline=INK, width=6)
        text_raw(d, x, base + 30 + r - 30, str(NUM[j]), 60 if on else 50, WHITE if on else INK, sh=INK if on else None, off=4 if on else 0)
    if cur < 0:  # all lit at end
        q = back_out(min(1, (t - 5 * SPOT) / 0.3))
        text_raw(d, W / 2, 560, "1  2  3  4  5 ?", int(40 + 30 * q), INK)
    return im.convert("RGB")


if __name__ == "__main__":
    if sys.argv[2:] == ["sheet"]:
        ts = [0.5, 2.0, 4.5, 6.6]
        ims = [render(x).resize((270, 480)) for x in ts]
        sh = Image.new("RGB", (270 * len(ims), 480)); [sh.paste(m, (i * 270, 0)) for i, m in enumerate(ims)]
        sh.save(f"type_{ED}_sheet.png"); print(DUR)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", f"your_type_{ED}.mp4")], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)): p.stdin.write(render(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print("ok", DUR)
