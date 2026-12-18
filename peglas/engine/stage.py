"""2.5D pixel stages for Peglas videos: layered pixel-art sets with parallax camera, depth blur,
pixel-quantised lighting and particles. One set pixel = 6 screen pixels = one sprite pixel at scale 6.

Usage in a video script:
    import stage, pg
    st = stage.get("cafe")                         # builds + caches the set (~1-3 s)
    cam = stage.cam(t, DUR, 0, 30)                 # camera x in set pixels (0..stage.PAN), eased
    im = st.back(t, cam)                           # RGBA 1080x1920: everything behind the characters
    pg.put(im, "sasha", 6, st.x(90, cam), st.feet) # stand a character at set-x 90 (0..220)
    st.front(im, t, cam)                           # foreground layer (blurred) + particles, in place
Sets: studio_<character> (neutral pastel checker in that character's colour, e.g. studio_sasha), studio_girls, studio_boys, bedroom, cafe, street_night, winter_street, park, classroom, party, shop, court_night, beach
Characters stand on st.feet (full-res y). Set width 220 px, screen shows 180 -> camera range 0..40.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 6; LW, LH = 220, 320; SW = 180; PAN = LW - SW
W, H = 1080, 1920
INK = (34, 22, 44)
BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
_YY, _XX = np.mgrid[0:LH, 0:LW].astype(np.float32)


def _mix(a, b, q): return tuple(int(a[i] + (b[i] - a[i]) * q) for i in range(3))
def ease(p): p = max(0.0, min(1.0, p)); return p * p * (3 - 2 * p)
def cam(t, dur, a=0, b=PAN): return a + (b - a) * ease(t / dur)


# ------------------------------------------------------------------ drawing helpers (low-res)
def new(): im = Image.new("RGBA", (LW, LH), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def box(d, x0, y0, x1, y1, fill, out=INK, hi=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=out)
    if hi: d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=hi)


def vgrad(d, x0, y0, x1, y1, c0, c1, steps=7):
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        q = (y - y0) / h * (steps - 1); lo = int(q); fr = q - lo
        a = _mix(c0, c1, lo / (steps - 1)); b = _mix(c0, c1, min(steps - 1, lo + 1) / (steps - 1))
        for x in range(x0, x1): d.point((x, y), fill=b if fr > BAY[y % 4][x % 4] else a)


def stars(d, x0, y0, x1, y1, n, seed=1):
    r = random.Random(seed)
    for _ in range(n): d.point((r.randint(x0, x1), r.randint(y0, y1)), fill=(235, 235, 255))


def skyline(d, x0, x1, base, hmin, hmax, cols, lit=0.5, seed=3, win=(255, 210, 120)):
    r = random.Random(seed); x = x0
    while x < x1:
        w = r.randint(10, 22); h = r.randint(hmin, hmax); c = r.choice(cols)
        d.rectangle([x, base - h, x + w, base], fill=c)
        if r.random() > 0.6: d.rectangle([x + w // 2, base - h - 6, x + w // 2 + 1, base - h], fill=c)
        for yy in range(base - h + 3, base - 2, 5):
            for xx in range(x + 2, x + w - 1, 4):
                if r.random() < lit: d.point((xx, yy), fill=win); d.point((xx, yy + 1), fill=win)
        x += w + r.randint(0, 2)


def planks(d, y0, y1, c1, c2, line, period=38, row=9):
    for y in range(y0, y1):
        for x in range(LW):
            k = x + (y // row) * 23
            d.point((x, y), fill=line if (k % period == 0 or y % row == 0) else (c1 if (k // period) % 2 else c2))


def tiles(d, y0, y1, c1, c2, s=12):
    for y in range(y0, y1):
        for x in range(LW): d.point((x, y), fill=c1 if ((x // s + y // s) % 2) else c2)


def plant(d, x, y, big=1.0, pot=(210, 116, 86)):
    d.polygon([(x, y), (x + 10, y), (x + 9, y + 10), (x + 1, y + 10)], fill=pot, outline=INK)
    r = random.Random(x * 3 + y)
    for i in range(int(9 * big)):
        a = r.uniform(-2.6, -0.5); L = r.uniform(6, 14) * big
        ex, ey = x + 5 + math.cos(a) * L, y + math.sin(a) * L
        d.line([(x + 5, y), (ex, ey)], fill=(50, 110, 60))
        d.ellipse([ex - 3, ey - 2, ex + 3, ey + 2], fill=(80, 170, 90) if i % 2 else (100, 190, 100), outline=(40, 100, 50))


def string_lights(d, x0, x1, y, sag=4):
    pts = []
    for x in range(x0, x1):
        yy = y + int(sag * math.sin((x - x0) / max(1, x1 - x0) * math.pi)); d.point((x, yy), fill=(80, 64, 84))
        if (x - x0) % 8 == 3: pts.append((x, yy + 1))
    return pts


def window(d, x0, y0, x1, y1, night=True, seed=2, frame=(250, 240, 245)):
    """Draws only the frame; the view is a separate (far) layer. Returns hole rect."""
    d.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 0))
    d.rectangle([x0 - 3, y0 - 3, x1 + 3, y1 + 3], outline=frame); d.rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], outline=INK)
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=frame)
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=frame, width=2); d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=frame)


# ------------------------------------------------------------------ lighting
def lightmap(lights, amb, tint=(1.0, 1.0, 1.0)):
    L = np.full((LH, LW), amb, np.float32); Lc = np.zeros((LH, LW, 3), np.float32)
    for (x, y, r, k, col) in lights:
        p = k * np.clip(1 - np.hypot(_XX - x, (_YY - y) * 0.9) / r, 0, 1) ** 1.6
        L += p; Lc += p[..., None] * (np.array(col, np.float32) / 255 - 0.5) * 0.6
    m = L[..., None] * np.array(tint, np.float32) + Lc
    return m


def lit(im, lmap, levels=18):
    a = np.asarray(im).astype(np.float32); rgb = a[..., :3] / 255 * lmap
    dth = BAY[_YY.astype(int) % 4, _XX.astype(int) % 4][..., None]
    a[..., :3] = np.clip(np.floor(rgb * levels + dth) / levels, 0, 1) * 255
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def up(im): return im.resize((LW * S, LH * S), Image.NEAREST)


# ------------------------------------------------------------------ the Stage object
class Stage:
    def __init__(self, name, layers, fg, feet, lights, amb, tint, glows=(), particles="dust", blink_lights=(), extra=None):
        """layers: list of (img_lowres, parallax, blur, use_light). fg: same or None."""
        self.name = name; self.feet = feet * S; self.particles = particles; self.extra = extra
        lm = lightmap(lights, amb, tint); self.lmap = lm
        self.layers = []
        for (img, par, blur, uselight) in layers:
            im = lit(img, lm) if uselight else img
            im = up(im)
            if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
            self.layers.append((im, par))
        self.fg = None
        if fg is not None:
            img, par, blur, uselight = fg
            im = up(lit(img, lightmap(lights, amb - 0.12, tint)) if uselight else img)
            self.fg = (im.filter(ImageFilter.GaussianBlur(blur)), par)
        self.glows = glows                     # (x, y, r, (r,g,b,a), parallax) soft additive glows
        self.blink = blink_lights              # (x, y, colour, parallax)

    def x(self, setx, cam): return int((setx - cam) * S)

    def put(self, im, key, scale, setx, cam, state="base", bob=0, rot=0, light=True):
        """Place a character at set-x (0..220) on the floor, lit like the scene (keeps faces readable)."""
        import pg
        f = pg.sprite(key, scale, state)
        if rot: f = f.rotate(rot, resample=Image.NEAREST, expand=True)
        if light:
            lx = int(max(0, min(LW - 1, setx))); ly0 = max(0, self.feet // S - 90); ly1 = self.feet // S
            k = self.lmap[ly0:ly1, max(0, lx - 10):lx + 10].mean(axis=(0, 1))
            k = np.clip(0.55 + 0.5 * k, 0.75, 1.08)
            a = np.asarray(f).astype(np.float32); a[..., :3] = np.clip(a[..., :3] * k, 0, 255); f = Image.fromarray(a.astype(np.uint8), "RGBA")
        cx = self.x(setx, cam)
        sh = Image.new("RGBA", (64 * scale, 10 * scale), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, 64 * scale - 1, 10 * scale - 1], fill=(20, 10, 30, 80))
        im.alpha_composite(sh, (int(cx - 32 * scale), int(self.feet - 5 * scale)))
        im.alpha_composite(f, (int(cx - f.width / 2), int(self.feet - f.height - bob)))
        return f

    def back(self, t, cam):
        im = Image.new("RGBA", (W, H), (16, 12, 26, 255))
        for (L, par) in self.layers: im.alpha_composite(L, (int(-cam * par * S), 0))
        if self.blink or self.glows:
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
            for i, (x, y, r, col, par) in enumerate(self.glows):
                cx = (x - cam * par) * S; cy = y * S; k = 0.85 + 0.15 * math.sin(t * 2 + i)
                od.ellipse([cx - r * S, cy - r * S, cx + r * S, cy + r * S], fill=col[:3] + (int(col[3] * k),))
            ov = ov.filter(ImageFilter.GaussianBlur(18)); od = ImageDraw.Draw(ov)
            for i, (x, y, col, par) in enumerate(self.blink):
                if (int(t * 3) + i) % 4:
                    cx = (x - cam * par) * S; od.rectangle([cx, y * S, cx + 2 * S - 1, y * S + 2 * S - 1], fill=col + (255,))
            im.alpha_composite(ov)
        if self.extra: self.extra(im, t, cam)
        return im

    def front(self, im, t, cam):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov); r = random.Random(7)
        p = self.particles
        if p in ("dust", "snow", "fireflies", "confetti", "petals"):
            n = {"dust": 36, "snow": 120, "fireflies": 22, "confetti": 70, "petals": 30}[p]
            for i in range(n):
                dep = r.choice((0.7, 1.0, 1.5)); x0 = r.uniform(0, LW * S); y0 = r.uniform(0, H); sp = r.uniform(0.6, 1.4)
                if p == "dust":
                    x = x0 + math.sin(t * 0.6 + i) * 30 - cam * dep * S; y = (y0 - t * 18 * dep * sp) % H
                    s = int(4 * dep); col = (255, 240, 210, int(70 * dep))
                elif p == "snow":
                    x = x0 + math.sin(t * 1.2 + i) * 20 - cam * dep * S; y = (y0 + t * 120 * dep * sp) % H
                    s = int(5 * dep); col = (255, 255, 255, int(150 * min(1, dep)))
                elif p == "fireflies":
                    x = x0 + math.sin(t * 0.9 + i) * 40 - cam * dep * S; y = 700 + (y0 % 900) + math.cos(t + i) * 30
                    s = int(5 * dep); col = (255, 240, 140, int(180 * (0.5 + 0.5 * math.sin(t * 3 + i))))
                elif p == "petals":
                    x = x0 + math.sin(t + i) * 50 - cam * dep * S; y = (y0 + t * 70 * dep * sp) % H
                    s = int(6 * dep); col = (255, 180, 210, 200)
                else:
                    x = x0 - cam * dep * S; y = (y0 + t * 160 * sp) % H; s = int(6 * dep)
                    col = [(255, 90, 170), (90, 200, 255), (255, 212, 71), (130, 230, 140)][i % 4] + (230,)
                x %= W + 60
                od.rectangle([x, y, x + s, y + s], fill=col)
            ov = ov.filter(ImageFilter.GaussianBlur(1.2))
            im.alpha_composite(ov)
        if self.fg is not None:
            L, par = self.fg; im.alpha_composite(L, (int(-cam * par * S), 0))
        return im


# ------------------------------------------------------------------ sets
def _bedroom():
    far, d = new()
    vgrad(d, 110, 30, 205, 160, (18, 18, 58), (64, 48, 116), 6); stars(d, 110, 30, 205, 80, 40)
    d.ellipse([172, 48, 186, 62], fill=(255, 250, 220)); d.ellipse([176, 46, 190, 60], fill=(22, 20, 62))
    skyline(d, 100, 210, 152, 18, 54, [(60, 44, 90), (74, 52, 100), (50, 40, 80)], seed=4)
    wall, d = new()
    d.rectangle([0, 0, LW, 250], fill=(196, 150, 196))
    for x in range(0, LW, 14): d.rectangle([x, 0, x + 6, 250], fill=(182, 136, 186))
    window(d, 116, 46, 186, 150)
    d.rectangle([108, 154, 194, 159], fill=(250, 240, 245), outline=INK)
    for cx0 in (100, 190):
        for i in range(12): d.line([(cx0 + i, 36), (cx0 + i, 180)], fill=(236, 140, 180) if i % 3 else (210, 110, 156))
        d.rectangle([cx0, 36, cx0 + 11, 180], outline=INK)
    d.rectangle([94, 32, 208, 35], fill=(200, 170, 120), outline=INK)
    plant(d, 120, 144, 0.8); plant(d, 172, 144, 0.7)
    box(d, 30, 40, 60, 82, (255, 230, 120)); d.rectangle([34, 44, 56, 70], fill=(240, 120, 170)); d.ellipse([38, 48, 52, 62], fill=(255, 230, 120))
    box(d, 66, 30, 90, 62, (140, 200, 240)); d.polygon([(70, 58), (78, 38), (86, 58)], fill=(255, 255, 255))
    pts = string_lights(d, 22, 96, 22)
    box(d, 26, 104, 90, 108, (170, 116, 84))
    for i, c in enumerate([(240, 110, 160), (110, 170, 230), (250, 210, 100), (150, 110, 200), (120, 200, 150)]):
        box(d, 29 + i * 5, 104 - 12 - (i * 5) % 6, 33 + i * 5, 103, c)
    d.rectangle([0, 236, LW, 250], fill=(236, 220, 236)); d.line([(0, 250), (LW, 250)], fill=INK)
    planks(d, 251, LH, (150, 100, 76), (140, 92, 70), (110, 70, 54))
    mid, d = new()
    box(d, 20, 186, 86, 192, (200, 150, 110), hi=(230, 180, 140))
    for x in (24, 79): box(d, x, 192, x + 3, 252, (160, 110, 80))
    box(d, 54, 168, 78, 184, (70, 70, 90)); d.rectangle([56, 170, 76, 182], fill=(150, 210, 250)); box(d, 50, 184, 82, 186, (200, 200, 210))
    d.line([(40, 184), (40, 162)], fill=(80, 60, 70)); d.polygon([(34, 162), (46, 162), (43, 154), (37, 154)], fill=(255, 220, 140), outline=INK)
    box(d, 132, 196, 220, 236, (250, 246, 250))
    for y in range(205, 236):
        for x in range(133, 220): d.point((x, y), fill=(244, 160, 196) if ((x // 4 + y // 4) % 2) else (250, 190, 214))
    d.line([(132, 204), (220, 204)], fill=INK); box(d, 128, 184, 135, 240, (200, 150, 110))
    box(d, 140, 190, 160, 202, (255, 255, 255)); box(d, 162, 192, 180, 202, (200, 230, 250))
    d.ellipse([184, 186, 196, 198], fill=(230, 190, 150), outline=INK)
    d.ellipse([44, 272, 176, 308], fill=(250, 200, 220), outline=(200, 120, 160)); d.ellipse([62, 278, 158, 302], fill=(255, 226, 238))
    fg, d = new(); plant(d, 8, 290, 2.4); d.rectangle([0, 300, 26, 320], fill=(200, 110, 86))
    lights = [(40, 160, 100, 0.8, (255, 210, 150)), (66, 178, 32, 0.35, (150, 210, 255)), (150, 100, 80, 0.22, (170, 180, 255)), (110, 290, 130, 0.15, (255, 220, 200))] + [(x, y, 14, 0.2, (255, 180, 220)) for x, y in pts]
    cols = [(255, 140, 190), (255, 230, 120), (140, 220, 255), (200, 150, 255)]
    return Stage("bedroom", [(far, 0.35, 4, False), (wall, 0.75, 1.0, True), (mid, 1.0, 0, True)], (fg, 1.7, 10, True), 286, lights, 0.58, (1.05, 0.97, 0.9),
                 glows=[(40, 158, 22, (255, 220, 150, 70), 1.0), (66, 176, 10, (160, 220, 255, 60), 1.0)],
                 blink_lights=[(x, y, cols[i % 4], 0.75) for i, (x, y) in enumerate(pts)])


def _cafe():
    far, d = new()
    vgrad(d, 0, 30, LW, 160, (250, 190, 150), (255, 230, 190), 6)
    skyline(d, 0, LW, 150, 20, 60, [(220, 150, 140), (200, 160, 170), (230, 180, 150)], lit=0.15, seed=6, win=(255, 240, 200))
    for i in range(5): d.ellipse([20 + i * 44, 148, 34 + i * 44, 160], fill=(120, 170, 110))
    wall, d = new()
    d.rectangle([0, 0, LW, 250], fill=(236, 206, 170))
    for x in range(0, LW, 10): d.line([(x, 0), (x, 30)], fill=(226, 194, 156))
    for y in range(0, 30, 6): d.line([(0, y), (LW, y)], fill=(226, 194, 156))
    d.rectangle([0, 30, LW, 34], fill=(150, 96, 64), outline=INK)
    window(d, 10, 50, 110, 150, frame=(120, 80, 54)); window(d, 120, 50, 160, 150, frame=(120, 80, 54))
    box(d, 168, 46, 216, 110, (40, 52, 46), out=(130, 86, 54))
    for i, w in enumerate((30, 22, 34, 18, 26)):
        d.line([(174, 56 + i * 10), (174 + w, 56 + i * 10)], fill=(240, 240, 230)); d.point((210, 56 + i * 10), fill=(255, 220, 120))
    for x in (40, 100, 160, 200):
        d.line([(x, 34), (x, 44)], fill=INK); d.polygon([(x - 7, 52), (x + 7, 52), (x + 3, 44), (x - 3, 44)], fill=(60, 60, 64), outline=INK)
    d.rectangle([0, 238, LW, 250], fill=(150, 96, 64)); planks(d, 251, LH, (120, 80, 60), (130, 88, 66), (96, 62, 46), period=30)
    mid, d = new()
    box(d, 0, 184, 120, 244, (150, 96, 64), hi=(186, 126, 86))
    for x in range(10, 120, 22): d.line([(x, 194), (x, 240)], fill=(130, 84, 56))
    box(d, -2, 178, 122, 184, (232, 222, 212))
    box(d, 70, 156, 104, 178, (200, 200, 210)); d.rectangle([74, 160, 100, 170], fill=(60, 60, 70)); d.rectangle([80, 170, 84, 178], fill=(40, 40, 50))
    for i, x in enumerate((10, 26, 44)):
        c = [(255, 255, 255), (250, 190, 200), (180, 220, 250)][i]; box(d, x, 168, x + 9, 178, c); d.arc([x + 8, 170, x + 13, 176], -90, 90, fill=INK)
    box(d, 4, 150, 54, 156, (170, 116, 84))
    for i in range(4): d.ellipse([8 + i * 12, 142, 18 + i * 12, 150], fill=[(230, 170, 110), (240, 200, 140), (190, 120, 90), (250, 220, 170)][i], outline=INK)
    box(d, 150, 214, 200, 220, (200, 150, 110)); box(d, 172, 220, 176, 250, (120, 80, 60))
    box(d, 160, 204, 168, 214, (255, 255, 255)); box(d, 184, 206, 192, 214, (250, 200, 210))
    plant(d, 204, 236, 1.6)
    fg, d = new(); box(d, -4, 286, 64, 320, (150, 96, 64), hi=(186, 126, 86)); box(d, 20, 272, 32, 286, (255, 255, 255))
    lights = [(x, 54, 60, 0.32, (255, 220, 160)) for x in (40, 100, 160, 200)] + [(60, 100, 90, 0.3, (255, 230, 200)), (140, 100, 50, 0.2, (255, 230, 200))]
    return Stage("cafe", [(far, 0.3, 4, False), (wall, 0.75, 1.0, True), (mid, 1.0, 0, True)], (fg, 1.7, 10, True), 292, lights, 0.78, (1.05, 0.98, 0.9),
                 glows=[(x, 54, 14, (255, 220, 150, 70), 0.75) for x in (40, 100, 160, 200)], particles="dust")


def _street(night=True, winter=False, name="street_night"):
    far, d = new()
    if night: vgrad(d, 0, 0, LW, 200, (14, 14, 44), (84, 54, 120), 7); stars(d, 0, 0, LW, 110, 70)
    else: vgrad(d, 0, 0, LW, 200, (110, 180, 245), (210, 236, 255), 7)
    if night: d.ellipse([160, 24, 178, 42], fill=(250, 248, 230)); d.ellipse([166, 22, 182, 38], fill=(16, 16, 46))
    skyline(d, -4, LW + 4, 206, 60, 140, [(50, 40, 84), (60, 46, 96), (44, 38, 76)] if night else [(180, 200, 230), (200, 210, 235)], lit=0.45 if night else 0.0, seed=9)
    wall, d = new()
    r = random.Random(13); x = -6
    while x < LW:
        w = r.randint(36, 52); h = r.randint(110, 170)
        c = r.choice([(122, 80, 120), (96, 72, 124), (150, 90, 100), (84, 92, 134)]) if night else r.choice([(240, 170, 150), (250, 220, 160), (170, 200, 230), (220, 170, 210)])
        box(d, x, 236 - h, x + w, 236, c)
        d.rectangle([x, 236 - h, x + w, 236 - h + 4], fill=_mix(c, (255, 255, 255), 0.2), outline=INK)
        for wy in range(236 - h + 12, 206, 14):
            for wx in range(x + 5, x + w - 8, 10):
                litw = r.random() > (0.35 if night else 1)
                box(d, wx, wy, wx + 5, wy + 8, (255, 214, 120) if litw else ((60, 52, 84) if night else (190, 225, 250)), out=_mix(c, INK, 0.5))
        dx = x + w // 2 - 6; box(d, dx, 214, dx + 12, 236, _mix(c, INK, 0.5))
        if r.random() > 0.5:
            ac = r.choice([(240, 110, 150), (90, 170, 230), (250, 190, 80)])
            for j in range(w // 6): d.rectangle([x + j * 6, 204, x + j * 6 + 5, 210], fill=ac if j % 2 == 0 else (255, 255, 255))
            d.rectangle([x, 204, x + w, 210], outline=INK)
        x += w + r.randint(0, 6)
    if winter:
        for y_ in range(0, 4):
            d.line([(0, 236 - y_), (LW, 236 - y_)], fill=(240, 244, 255))
    d.rectangle([0, 236, LW, 256], fill=(120, 114, 134) if not winter else (226, 232, 246)); d.line([(0, 236), (LW, 236)], fill=(170, 160, 180))
    for x in range(0, LW, 16): d.line([(x, 237), (x - 4, 256)], fill=(104, 98, 118) if not winter else (206, 214, 232))
    d.rectangle([0, 256, LW, LH], fill=(52, 50, 64) if not winter else (210, 218, 236))
    if not winter:
        for x in range(0, LW, 30): d.rectangle([x, 290, x + 14, 292], fill=(230, 210, 120))
    mid, d = new(); lamps = []
    for lx in (30, 130, 210):
        d.rectangle([lx, 150, lx + 2, 252], fill=(40, 34, 50)); d.rectangle([lx - 5, 144, lx + 7, 150], fill=(40, 34, 50))
        d.rectangle([lx - 3, 150, lx + 5, 152], fill=(255, 230, 150)); lamps.append(lx)
    if winter:
        tx = 176
        for j, w in enumerate((8, 13, 18, 23, 28)):
            d.polygon([(tx, 150 + j * 18 - 8), (tx - w, 150 + j * 18 + 14), (tx + w, 150 + j * 18 + 14)], fill=(40, 120, 70), outline=(20, 70, 40))
            d.line([(tx - w + 3, 150 + j * 18 + 13), (tx + w - 3, 150 + j * 18 + 13)], fill=(240, 244, 255))
        d.rectangle([tx - 3, 238, tx + 3, 248], fill=(110, 70, 40), outline=INK)
        d.polygon([(tx, 134), (tx - 4, 143), (tx + 4, 143)], fill=(255, 220, 80), outline=INK)
        for i, (gx, c) in enumerate(((150, (230, 70, 80)), (192, (90, 160, 230)), (166, (250, 200, 80)))):
            box(d, gx, 240, gx + 10, 250, c); d.line([(gx + 5, 240), (gx + 5, 250)], fill=(255, 255, 255))
    fg, d = new()
    if winter:
        d.ellipse([-30, 296, 70, 340], fill=(240, 244, 255)); d.ellipse([170, 300, 260, 340], fill=(236, 240, 252))
    else:
        d.ellipse([180, 296, 250, 336], fill=(60, 120, 70)); d.ellipse([-30, 300, 30, 336], fill=(70, 130, 80))
    lights = [(lx + 1, 156, 70, 0.55, (255, 220, 150)) for lx in lamps] + [(110, 120, 160, 0.12, (150, 150, 255))]
    blinks = []
    if winter:
        tree_pts = [(176 + random.Random(i).randint(-20, 20), 150 + random.Random(i * 7).randint(4, 80)) for i in range(14)]
        blinks = [(x_, y_, [(255, 80, 80), (255, 220, 90), (120, 220, 255)][i % 3], 1.0) for i, (x_, y_) in enumerate(tree_pts) if abs(x_ - 176) < (y_ - 140) * 0.85]
        lights.append((176, 200, 60, 0.35, (255, 200, 150)))
        for x in range(0, LW, 6):
            y = 118 + int(10 * math.sin(x / LW * math.pi)); blinks.append((x, y, [(255, 80, 80), (255, 220, 90), (120, 220, 255)][(x // 6) % 3], 0.75))
    amb = 0.62 if night else 1.0
    return Stage(name, [(far, 0.3, 3, False), (wall, 0.75, 0.8, True), (mid, 1.0, 0, True)], (fg, 1.7, 10, True), 252, lights, amb, (0.95, 0.95, 1.08) if night else (1, 1, 1),
                 glows=[(lx + 1, 152, 16, (255, 220, 150, 80), 1.0) for lx in lamps], particles="snow" if winter else "dust", blink_lights=blinks)


def _park():
    far, d = new()
    vgrad(d, 0, 0, LW, 190, (110, 180, 250), (220, 240, 255), 7)
    for i, (cx, cy) in enumerate(((20, 30), (90, 50), (160, 24), (200, 70))):
        for dx, dy, w in ((0, 3, 22), (6, 0, 14), (12, 4, 18)): d.ellipse([cx + dx, cy + dy, cx + dx + w, cy + dy + 9], fill=(255, 255, 255))
    d.ellipse([-60, 150, 120, 250], fill=(140, 200, 130)); d.ellipse([80, 160, 280, 260], fill=(120, 190, 120))
    wall, d = new()
    for tx, s in ((20, 1.2), (110, 0.9), (190, 1.3)):
        d.rectangle([tx, 140, tx + 6, 224], fill=(110, 74, 50), outline=INK)
        for dx, dy, r_ in ((-16, -30, 18), (0, -44, 20), (14, -30, 17), (-6, -18, 17), (8, -16, 15)):
            d.ellipse([tx + 3 + dx - r_ * s, 140 + dy - r_ * s, tx + 3 + dx + r_ * s, 140 + dy + r_ * s], fill=(80, 160, 80), outline=(40, 100, 50))
            d.ellipse([tx + 3 + dx - r_ * s * 0.6, 140 + dy - r_ * s * 0.8, tx + 3 + dx + r_ * s * 0.3, 140 + dy - r_ * s * 0.2], fill=(110, 190, 100))
    d.rectangle([0, 220, LW, LH], fill=(130, 200, 110))
    r = random.Random(3)
    for i in range(400): d.point((r.randint(0, LW), r.randint(222, LH)), fill=(100, 176, 90) if i % 3 else (160, 220, 130))
    d.polygon([(90, 220), (130, 220), (176, LH), (44, LH)], fill=(232, 212, 172))
    for i in range(30): d.point((r.randint(70, 150), r.randint(230, LH)), fill=(210, 190, 150))
    mid, d = new()
    box(d, 150, 236, 204, 242, (170, 110, 70), hi=(200, 140, 90)); box(d, 150, 222, 204, 228, (170, 110, 70))
    for x in (154, 198): d.rectangle([x, 242, x + 2, 256], fill=INK)
    for i in range(14):
        fx, fy = r.randint(0, LW), r.randint(250, 310); d.point((fx, fy), fill=[(250, 120, 160), (255, 220, 90), (180, 140, 250)][i % 3]); d.point((fx, fy + 1), fill=(60, 140, 60))
    fg, d = new()
    for i in range(40):
        x = r.randint(-10, 50) if i % 2 else r.randint(170, 230); d.line([(x, 320), (x + r.randint(-6, 6), 300 - r.randint(0, 20))], fill=(70, 150, 70), width=2)
    return Stage("park", [(far, 0.3, 3, False), (wall, 0.7, 1.0, True), (mid, 1.0, 0, True)], (fg, 1.7, 8, True), 292, [(60, 40, 260, 0.25, (255, 240, 200))], 0.95, (1.03, 1.0, 0.95), particles="petals")


def _classroom():
    far, d = new(); vgrad(d, 0, 40, LW, 150, (120, 190, 245), (210, 236, 255), 5)
    for i in range(3): d.ellipse([20 + i * 70, 120, 70 + i * 70, 170], fill=(100, 170, 100))
    wall, d = new()
    d.rectangle([0, 0, LW, 250], fill=(236, 230, 206)); d.rectangle([0, 200, LW, 250], fill=(150, 180, 170))
    d.line([(0, 200), (LW, 200)], fill=INK)
    window(d, 150, 50, 210, 140, frame=(255, 255, 255))
    box(d, 14, 40, 136, 118, (48, 90, 70), out=(150, 110, 70))
    for i, w in enumerate((60, 40, 80, 30)): d.line([(24, 54 + i * 14), (24 + w, 54 + i * 14)], fill=(230, 240, 230))
    d.text((92, 52), "A+B", fill=(230, 240, 230))
    box(d, 14, 118, 136, 122, (190, 150, 110))
    d.ellipse([60, 8, 80, 28], fill=(255, 255, 255), outline=INK)
    for i in range(6): box(d, 150 + i * 10, 160, 157 + i * 10, 186, [(240, 110, 160), (110, 170, 230), (250, 210, 100)][i % 3])
    box(d, 146, 186, 216, 190, (190, 150, 110))
    planks(d, 251, LH, (196, 156, 116), (186, 146, 108), (160, 120, 90), period=44)
    d.rectangle([0, 246, LW, 251], fill=(120, 150, 140))
    mid, d = new()
    for x in (6, 150):
        box(d, x, 220, x + 60, 228, (210, 170, 120), hi=(232, 196, 146))
        for lx in (x + 4, x + 54): d.rectangle([lx, 228, lx + 2, 262], fill=(80, 80, 90))
        box(d, x + 10, 210, x + 26, 220, (255, 255, 255)); box(d, x + 34, 214, x + 44, 220, (240, 120, 120))
    fg, d = new(); box(d, -10, 280, 80, 300, (210, 170, 120), hi=(232, 196, 146)); box(d, 20, 268, 40, 280, (250, 250, 250))
    return Stage("classroom", [(far, 0.3, 3, False), (wall, 0.75, 0.8, True), (mid, 1.0, 0, True)], (fg, 1.7, 10, True), 294, [(180, 90, 120, 0.3, (255, 250, 230))], 0.88, (1.0, 1.0, 0.97), particles="dust")


def _party():
    wall, d = new()
    d.rectangle([0, 0, LW, 250], fill=(84, 46, 116))
    for x in range(0, LW, 16): d.rectangle([x, 0, x + 7, 250], fill=(76, 40, 108))
    cols = [(255, 90, 170), (90, 200, 255), (255, 212, 71), (130, 230, 140), (200, 120, 255)]
    for i in range(20): x = i * 12 - 4; d.polygon([(x, 30), (x + 10, 30), (x + 5, 40)], fill=cols[i % 5], outline=INK)
    d.line([(0, 30), (LW, 30)], fill=INK)
    box(d, 60, 60, 160, 84, (255, 212, 71)); d.text((78, 66), "PARTY TIME", fill=INK)
    for i, (bx, by) in enumerate(((14, 90), (28, 80), (186, 92), (200, 82), (100, 100))):
        d.ellipse([bx, by, bx + 12, by + 15], fill=cols[(i + 1) % 5], outline=INK); d.line([(bx + 6, by + 15), (bx + 6, by + 45)], fill=(240, 240, 240))
    d.rectangle([0, 246, LW, 250], fill=(60, 30, 80))
    for y in range(251, LH):
        for x in range(LW): d.point((x, y), fill=_mix(cols[((x // 14) + (y // 14)) % 5], (40, 20, 60), 0.62) if ((x // 14 + y // 14) % 2) else (44, 22, 64))
    mid, d = new()
    box(d, 150, 206, 218, 214, (230, 230, 240)); box(d, 156, 214, 212, 250, (250, 250, 255))
    box(d, 166, 190, 186, 206, (250, 200, 220)); box(d, 166, 190, 186, 194, (255, 255, 255)); d.rectangle([175, 182, 177, 190], fill=(120, 200, 255))
    for i, x in enumerate((192, 200)): box(d, x, 196, x + 6, 206, cols[i])
    fg, d = new()
    for i in range(3): d.ellipse([-6 + i * 14, 250 - i * 16, 10 + i * 14, 270 - i * 16], fill=cols[i], outline=INK)
    def disco(im, t, cam):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        cx = (110 - cam * 0.75) * S; cy = 18 * S
        for i in range(7):
            a = t * 1.4 + i * 0.9; x1 = cx + math.cos(a) * 1400; y1 = cy + abs(math.sin(a)) * 1900
            od.polygon([(cx, cy), (x1 - 60, y1), (x1 + 60, y1)], fill=cols[i % 5] + (40,))
        ov = ov.filter(ImageFilter.GaussianBlur(10)); od = ImageDraw.Draw(ov)
        od.line([(cx, 0), (cx, cy - 40)], fill=INK + (255,), width=6)
        od.ellipse([cx - 50, cy - 50, cx + 50, cy + 50], fill=(220, 220, 236, 255), outline=INK + (255,), width=6)
        for k in range(16):
            if (k + int(t * 8)) % 3 == 0: ox, oy = (k % 4 - 1.5) * 22, (k // 4 - 1.5) * 22; od.rectangle([cx + ox - 6, cy + oy - 6, cx + ox + 6, cy + oy + 6], fill=(255, 255, 255, 255))
        im.alpha_composite(ov)
    return Stage("party", [(wall, 0.75, 0.6, True), (mid, 1.0, 0, True)], (fg, 1.7, 8, True), 292, [(110, 20, 160, 0.4, (255, 150, 220)), (176, 200, 50, 0.3, (255, 220, 160))], 0.7, (1.0, 0.95, 1.08),
                 particles="confetti", extra=disco)


def _shop():
    wall, d = new()
    d.rectangle([0, 0, LW, 250], fill=(250, 236, 242))
    for x in range(0, LW, 24): d.line([(x, 0), (x, 250)], fill=(244, 226, 234))
    d.rectangle([0, 20, LW, 26], fill=(240, 150, 190), outline=INK)
    for i in range(3):                       # shelves with folded clothes
        x0 = 8 + i * 72; box(d, x0, 40, x0 + 60, 44, (230, 200, 170))
        for j in range(4): box(d, x0 + 3 + j * 14, 32, x0 + 14 + j * 14, 40, [(250, 160, 200), (255, 220, 120), (180, 140, 240), (140, 210, 240)][(i + j) % 4])
        box(d, x0, 70, x0 + 60, 74, (230, 200, 170))
        for j in range(5): box(d, x0 + 2 + j * 11, 60, x0 + 11 + j * 11, 70, [(240, 120, 150), (250, 250, 250), (120, 180, 230), (250, 200, 120)][(i + j) % 4])
    box(d, 150, 90, 200, 200, (230, 240, 250), out=(200, 170, 120)); d.line([(156, 96), (170, 140)], fill=(255, 255, 255))
    d.rectangle([0, 246, LW, 250], fill=(220, 200, 214))
    tiles(d, 251, LH, (244, 236, 244), (232, 220, 232), 16)
    mid, d = new()
    d.line([(10, 120), (120, 120)], fill=(160, 160, 170), width=2)
    for x in (12, 118): d.line([(x, 120), (x, 250)], fill=(160, 160, 170), width=2)
    for i in range(8):
        cx = 20 + i * 13; c = [(250, 160, 200), (255, 220, 120), (180, 140, 240), (140, 210, 240), (240, 120, 150)][i % 5]
        d.line([(cx, 120), (cx, 126)], fill=INK); d.polygon([(cx - 6, 126), (cx + 6, 126), (cx + 8, 170 + (i % 3) * 8), (cx - 8, 170 + (i % 3) * 8)], fill=c, outline=INK)
    plant(d, 204, 236, 1.6)
    fg, d = new()
    for i in range(3): box(d, -8 + i * 18, 270 - i * 6, 10 + i * 18, 320, [(240, 140, 180), (200, 170, 240), (250, 220, 140)][i])
    lights = [(x, 6, 80, 0.3, (255, 240, 230)) for x in (40, 110, 180)]
    return Stage("shop", [(wall, 0.75, 0.8, True), (mid, 1.0, 0, True)], (fg, 1.7, 10, True), 292, lights, 0.85, (1.03, 0.99, 1.0), particles="dust")


def _court():
    far, d = new(); vgrad(d, 0, 0, LW, 200, (14, 14, 44), (70, 50, 110), 7); stars(d, 0, 0, LW, 120, 70, 5)
    d.ellipse([30, 24, 48, 42], fill=(250, 248, 230))
    skyline(d, -4, LW + 4, 196, 30, 90, [(50, 40, 84), (60, 46, 96)], lit=0.5, seed=21)
    wall, d = new()
    for x in range(0, LW, 6): d.line([(x, 150), (x, 220)], fill=(90, 80, 110))
    for y in range(150, 220, 6): d.line([(0, y), (LW, y)], fill=(80, 70, 100))
    d.line([(0, 150), (LW, 150)], fill=(120, 110, 140), width=2)
    box(d, 120, 70, 170, 100, (240, 240, 248)); d.rectangle([134, 82, 156, 98], outline=(230, 70, 60))
    d.rectangle([137, 100, 153, 102], fill=(240, 120, 50)); d.rectangle([144, 102, 146, 226], fill=(110, 110, 130))
    for i in range(6): d.line([(138 + i * 3, 103), (140 + i * 3, 114)], fill=(240, 240, 240))
    d.rectangle([0, 220, LW, LH], fill=(70, 74, 100)); d.line([(0, 246), (LW, 238)], fill=(220, 220, 230)); d.arc([70, 260, 230, 360], 180, 360, fill=(220, 220, 230))
    fg, d = new(); d.ellipse([-30, 300, 40, 340], fill=(40, 60, 50))
    lights = [(30, 120, 120, 0.5, (255, 230, 170)), (190, 120, 120, 0.4, (255, 230, 170))]
    return Stage("court_night", [(far, 0.3, 3, False), (wall, 0.75, 0.6, True)], (fg, 1.7, 8, True), 292, lights, 0.6, (0.95, 0.96, 1.1),
                 glows=[(30, 116, 14, (255, 230, 170, 80), 0.75), (190, 116, 14, (255, 230, 170, 80), 0.75)], particles="dust")


def _beach():
    far, d = new()
    vgrad(d, 0, 0, LW, 180, (80, 56, 140), (255, 176, 120), 8)
    d.ellipse([84, 130, 136, 182], fill=(255, 222, 130))
    for i in range(4): d.ellipse([10 + i * 60, 40 + (i % 2) * 20, 50 + i * 60, 48 + (i % 2) * 20], fill=(255, 190, 170))
    wall, d = new()
    d.rectangle([0, 172, LW, 232], fill=(90, 110, 180))
    for y in range(174, 232, 4):
        for x in range((y // 4) % 2 * 6, LW, 12): d.line([(x, y), (x + 5, y)], fill=(140, 150, 214))
    for y in range(174, 230, 5): d.line([(98 - (y - 174) // 5, y), (122 + (y - 174) // 5, y)], fill=(255, 200, 130))
    d.rectangle([0, 232, LW, LH], fill=(240, 212, 160))
    r = random.Random(2)
    for i in range(300): d.point((r.randint(0, LW), r.randint(234, LH)), fill=(220, 190, 140))
    mid, d = new()
    d.rectangle([186, 100, 190, 244], fill=(120, 80, 50), outline=INK)
    for a in range(0, 360, 45): d.line([(188, 100), (188 + 26 * math.cos(math.radians(a)), 100 + 12 * math.sin(math.radians(a)))], fill=(60, 130, 70), width=3)
    box(d, 14, 250, 60, 256, (250, 120, 150)); box(d, 14, 256, 60, 260, (255, 255, 255))
    fg, d = new(); d.ellipse([-20, 300, 70, 340], fill=(230, 200, 150))
    return Stage("beach", [(far, 0.25, 3, False), (wall, 0.6, 0.6, True), (mid, 1.0, 0, True)], (fg, 1.7, 8, True), 292, [(110, 160, 200, 0.4, (255, 190, 140))], 0.82, (1.1, 0.95, 0.9), particles="dust")



def _studio(bg=(255, 226, 238), acc=None, name="studio"):
    """Neutral Peglas background (like 'your type'): plain pastel checker, no props, no studio gear."""
    dk = tuple(max(0, c - 12) for c in bg)
    wall, d = new()
    d.rectangle([0, 0, LW, LH], fill=bg)
    for y in range(0, LH, 14):
        for x in range(0, LW, 14):
            if (x // 14 + y // 14) % 2 == 0: d.rectangle([x, y, x + 13, y + 13], fill=dk)
    return Stage(name, [(wall, 0.6, 0, False)], None, 272, [], 1.0, (1.0, 1.0, 1.0), particles="dust")


def _grid(col, name="grid"):
    """Peglas 'crew file' look (like 'Tag the friend'): almost white, tinted with the character colour,
    two horizontal checker bands (2 rows each) in the character's colour behind the body."""
    bg = _mix(col, (255, 255, 255), 0.88); sq = _mix(col, (255, 255, 255), 0.3); q = 13
    wall, d = new()
    d.rectangle([0, 0, LW, LH], fill=bg)
    for y0 in (166, 228):
        for r in range(2):
            for c in range(LW // q + 1):
                if (c + r) % 2 == 0: d.rectangle([c * q, y0 + r * q, c * q + q - 1, y0 + r * q + q - 1], fill=sq)
    return Stage(name, [(wall, 0.6, 0, False)], None, 272, [], 1.0, (1.0, 1.0, 1.0), particles="dust")

def _pastel(col, q=0.80): return _mix(col, (255, 255, 255), q)


# character colours (same as pg.COL) -> each character gets her/his own pastel background: studio_sasha, studio_enzo ...
_CHAR = {"sasha": (237, 74, 164), "sienna": (215, 110, 245), "skye": (77, 141, 69), "ivy": (246, 118, 66),
         "maddie": (214, 40, 52), "enzo": (112, 78, 70), "jaylen": (200, 66, 56), "blaze": (70, 84, 139),
         "mateo": (91, 86, 90), "kenzo": (78, 96, 61)}


BUILDERS = {"bedroom": _bedroom, "cafe": _cafe, "street_night": lambda: _street(True, False, "street_night"),
            "street_day": lambda: _street(False, False, "street_day"), "winter_street": lambda: _street(True, True, "winter_street"),
            "park": _park, "classroom": _classroom, "party": _party, "shop": _shop, "court_night": _court, "beach": _beach,
            "studio": _studio, "studio_girls": lambda: _studio(name="studio_girls"),
            "studio_boys": lambda: _studio((222, 232, 250), name="studio_boys")}
BUILDERS.update({"grid_" + k: (lambda k=k, c=c: _grid(c, "grid_" + k)) for k, c in _CHAR.items()})
BUILDERS.update({"grid_girls": lambda: _grid((237, 74, 164), "grid_girls"), "grid_boys": lambda: _grid((70, 110, 220), "grid_boys")})
BUILDERS.update({"studio_" + k: (lambda k=k, c=c: _studio(_pastel(c), name="studio_" + k)) for k, c in _CHAR.items()})
_CACHE = {}


def get(name):
    if name not in _CACHE: _CACHE[name] = BUILDERS[name]()
    return _CACHE[name]


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import pg
    names = list(BUILDERS); out = []
    for i, n in enumerate(names):
        st = get(n); c = 20; im = st.back(1.0, c)
        st.put(im, pg.KEYS[i % 10], 6, 110, c); st.front(im, 1.0, c)
        out.append(im.convert("RGB").resize((180, 320)))
    s = Image.new("RGB", (180 * 6, 320 * 2), "white")
    for i, m in enumerate(out): s.paste(m, ((i % 6) * 180, (i // 6) * 320))
    s.save(sys.argv[1] if len(sys.argv) > 1 else "/tmp/stages.png")
