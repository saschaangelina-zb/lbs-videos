"""Short (silent, for music): Tag the friend who ... (Peglas crew)."""
import sys, math, subprocess
from PIL import Image, ImageDraw
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from peglas_base import text_raw, text_w, back_out
from make_profile import icon
import rig

W, H, FPS = 1080, 1920, 30
INK = (20, 12, 30); WHITE = (255, 255, 255)
COL = {"sasha": (237, 74, 164), "sienna": (215, 110, 245), "skye": (77, 141, 69), "ivy": (246, 118, 66),
       "maddie": (214, 40, 52), "enzo": (112, 78, 70), "jaylen": (200, 66, 56), "blaze": (70, 84, 139),
       "mateo": (91, 86, 90), "kenzo": (78, 96, 61)}
ITEMS = [("skye", "is always 5 min away", "clock"), ("blaze", "steals your food", "pizza"),
         ("mateo", "replies 3 days later", "chat"), ("maddie", "is the mom of the group", "umbrella"),
         ("sasha", "takes 200 selfies", "phone"), ("kenzo", "rates your outfit", "shades"),
         ("sienna", "dances everywhere", "disco"), ("jaylen", "makes everything a competition", "trophy"),
         ("ivy", "spends all the money", "bag"), ("enzo", "falls in love every week", "heart")]
SEG = 1.15; END = 1.3; DUR = len(ITEMS) * SEG + END
CELL = 40
RIG = {k: {n: im.resize((94 * 7, 134 * 7), Image.NEAREST) for n, im in rig.build(k)[0].items() if n in ("base", "blink")} for k, _, _ in ITEMS}
ICO = {ic: icon(ic, 15) for _, _, ic in ITEMS}


def tint(c, a): return tuple(int(255 - (255 - v) * a) for v in c)


def wrap(d, s, sz, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if text_w(d, t, sz) <= maxw: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out


def card(i, lt):
    k, line, ic = ITEMS[i]; col = COL[k]
    im = Image.new("RGBA", (W, H), tint(col, 0.14) + (255,)); d = ImageDraw.Draw(im)
    for y in (1060, 1320):
        for r in range(2):
            for c in range(27):
                if (c + r) % 2 == 0: d.rectangle([c * CELL, y + r * CELL, c * CELL + CELL - 1, y + r * CELL + CELL - 1], fill=tint(col, 0.55))
    text_raw(d, W / 2, 140, "Tag the friend who...", 76, INK)
    p = back_out(min(1, lt / 0.22))
    sz = 112 if len(line) < 22 else 96
    lines = wrap(d, line, sz, 1000); y = 260
    for ln in lines:
        s2 = int(sz * (0.6 + 0.4 * p))
        text_raw(d, W / 2, y + (sz - s2) // 2, ln, s2, col, sh=INK, off=8); y += sz + 22
    # figure bounce
    st = "blink" if 0.75 < lt < 0.84 else "base"
    fg = RIG[k][st]; q = back_out(min(1, lt / 0.28))
    fx = (W - fg.width) // 2 - 70; base = 1470
    fy = int(base - fg.height + (1 - q) * 500)
    d.ellipse([fx + 90, base - 18, fx + fg.width - 90, base + 18], fill=tint(col, 0.35))
    im.alpha_composite(fg, (fx, fy))
    # icon pop next to figure
    ii = ICO[ic]; qi = back_out(min(1, max(0, lt - 0.15) / 0.25))
    if qi > 0:
        s = max(1, int(ii.width * qi)); iv = ii.resize((s, int(ii.height * qi) or 1), Image.NEAREST)
        cx, cy = fx + fg.width + 40, fy + 300 + int(10 * math.sin(lt * 8))
        im.alpha_composite(iv, (int(cx - iv.width / 2), int(cy - iv.height / 2)))
    d = ImageDraw.Draw(im)
    nm = k.capitalize(); tw = text_w(d, nm, 56)
    d.rounded_rectangle([fx + fg.width / 2 - tw / 2 - 28, base + 34, fx + fg.width / 2 + tw / 2 + 28, base + 108], 22, fill=col, outline=INK, width=5)
    text_raw(d, fx + fg.width / 2, base + 40, nm, 56, WHITE, sh=INK, off=4)
    text_raw(d, W - 90, 1060, f"{i + 1}/10", 40, tint(INK, 0.5), sh=None, off=0) if False else None
    out = im.convert("RGB")
    if lt < 0.06: out = Image.blend(out, Image.new("RGB", out.size, WHITE), 0.5 * (1 - lt / 0.06))
    return out


def endcard(lt):
    im = Image.new("RGBA", (W, H), (250, 248, 248, 255)); d = ImageDraw.Draw(im)
    p = back_out(min(1, lt / 0.25))
    text_raw(d, W / 2, 520 - int(40 * (1 - p)), "Tag them", 150, (237, 74, 164), sh=INK, off=12)
    text_raw(d, W / 2, 720 - int(40 * (1 - p)), "in the comments", 76, INK)
    for j, (k, _, _) in enumerate(ITEMS):
        fg = RIG[k]["base"].resize((94 * 2, 134 * 2), Image.NEAREST)
        q = back_out(min(1, max(0, lt - j * 0.03) / 0.25))
        im.alpha_composite(fg, (40 + (j % 5) * 202, int(900 + (j // 5) * 300 + (1 - q) * 120)))
    return im.convert("RGB")


def render(t):
    i = int(t // SEG)
    if i < len(ITEMS): return card(i, t - i * SEG)
    return endcard(t - len(ITEMS) * SEG)


if __name__ == "__main__":
    if sys.argv[1:] == ["sheet"]:
        ts = [0.05, 0.6, 1.2 + 0.5, 3 * SEG + 0.6, 7 * SEG + 0.6, DUR - 0.5]
        ims = [render(x).resize((270, 480)) for x in ts]
        sh = Image.new("RGB", (270 * len(ims), 480)); [sh.paste(m, (i * 270, 0)) for i, m in enumerate(ims)]
        sh.save("tag_sheet.png"); print(DUR)
    else:
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "18", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "out", "tag_the_friend.mp4")], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)): p.stdin.write(render(f / FPS).tobytes())
        p.stdin.close(); p.wait(); print("ok", DUR)
