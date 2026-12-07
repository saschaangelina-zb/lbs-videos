"""Pixel-art backdrops for Peglas videos.

Every scene is drawn on a small canvas (180 x 320) and scaled up x6 with NEAREST, so one backdrop pixel
is exactly as big as one sprite pixel at sprite scale 6. That keeps the set and the characters in the
same pixel-art style. Use characters at scale 6 (or 5/7) in front of these scenes.

    import scenes
    im = scenes.render("cafe", t)          # RGBA 1080x1920
    feet = scenes.FLOOR["cafe"]            # y (full res) where characters stand

Scenes: bedroom, cafe, street_night, street_day, park, classroom, party, court_night, winter_street,
        beach_sunset, mall, kitchen
Options: render(name, t, night=None, snow=False, seed=0)
"""
import math, random
from PIL import Image, ImageDraw

LW, LH, S = 180, 320, 6
INK = (24, 16, 36)
FLOOR = {}          # feet line in full resolution per scene

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def _mix(a, b, q): return tuple(int(a[i] + (b[i] - a[i]) * q) for i in range(3))


def vgrad(d, x0, y0, x1, y1, c0, c1, steps=6):
    """Banded + dithered vertical gradient (pixel-art style)."""
    h = max(1, y1 - y0)
    for y in range(y0, y1):
        q = (y - y0) / h * (steps - 1)
        lo = int(q); fr = q - lo
        a = _mix(c0, c1, lo / (steps - 1)); b = _mix(c0, c1, min(steps - 1, lo + 1) / (steps - 1))
        for x in range(x0, x1):
            d.point((x, y), fill=b if fr * 16 > BAYER[y % 4][x % 4] else a)


def box(d, x0, y0, x1, y1, fill, outline=INK, hi=None, lo=None):
    d.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)
    if hi: d.line([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1)], fill=hi)
    if lo: d.line([(x0 + 1, y1 - 1), (x1 - 1, y1 - 1)], fill=lo)


def window(d, x0, y0, x1, y1, night, t, frame=(120, 90, 70), stars=True):
    sky0, sky1 = ((20, 24, 60), (60, 50, 110)) if night else ((120, 190, 245), (200, 230, 255))
    vgrad(d, x0, y0, x1, y1, sky0, sky1, 4)
    if night and stars:
        r = random.Random(x0 * 7 + y0)
        for _ in range((x1 - x0) * (y1 - y0) // 60):
            x, y = r.randint(x0 + 1, x1 - 1), r.randint(y0 + 1, y1 - 1)
            if (int(t * 2) + x + y) % 5: d.point((x, y), fill=(240, 240, 255))
    elif not night:
        cx = x0 + int((t * 3) % (x1 - x0 + 20)) - 10
        d.rectangle([cx, y0 + 4, cx + 9, y0 + 6], fill=(255, 255, 255)); d.rectangle([cx + 2, y0 + 3, cx + 7, y0 + 3], fill=(255, 255, 255))
    d.rectangle([x0, y0, x1, y1], outline=frame)
    d.line([((x0 + x1) // 2, y0), ((x0 + x1) // 2, y1)], fill=frame); d.line([(x0, (y0 + y1) // 2), (x1, (y0 + y1) // 2)], fill=frame)
    d.rectangle([x0 - 2, y0 - 2, x1 + 2, y1 + 2], outline=INK)


def plant(d, x, y, big=False):
    box(d, x, y, x + 8, y + 9, (200, 110, 80), hi=(230, 140, 100))
    for i, (dx, dy) in enumerate([(-3, -6), (2, -10), (6, -6), (0, -3), (4, -4), (-1, -9), (7, -10)] + ([(-5, -12), (9, -13), (3, -15)] if big else [])):
        d.ellipse([x + dx, y + dy, x + dx + 5, y + dy + 4], fill=(70, 150, 80) if i % 2 else (100, 180, 90), outline=(30, 80, 50))


def fairy_lights(d, x0, x1, y, t, n=9):
    cols = [(255, 120, 180), (255, 220, 110), (130, 220, 255), (190, 140, 255)]
    for x in range(x0, x1):
        yy = y + int(3 * math.sin((x - x0) / (x1 - x0) * math.pi * 2))
        d.point((x, yy), fill=(60, 50, 60))
    for i in range(n):
        x = x0 + int((x1 - x0) * (i + 0.5) / n); yy = y + int(3 * math.sin((x - x0) / (x1 - x0) * math.pi * 2)) + 1
        on = (int(t * 3) + i) % 3 != 0
        c = cols[i % 4] if on else _mix(cols[i % 4], (60, 50, 60), 0.6)
        d.rectangle([x, yy, x + 1, yy + 2], fill=c)


def snow(d, t, n=70, seed=0, area=(0, 0, LW, LH)):
    r = random.Random(seed)
    for i in range(n):
        x0 = r.uniform(area[0], area[2]); sp = r.uniform(8, 18); ph = r.uniform(0, area[3])
        y = area[1] + (ph + t * sp) % (area[3] - area[1]); x = x0 + 2 * math.sin(t + i)
        d.point((int(x), int(y)), fill=(250, 250, 255))


# ---------------------------------------------------------------- scenes
def bedroom(d, t, night=False, **k):
    wall = (250, 214, 226) if not night else (150, 120, 170)
    d.rectangle([0, 0, LW, LH], fill=wall)
    for y in range(4, 262, 12):           # wallpaper dots
        for x in range((y // 12) % 2 * 6, LW, 12): d.point((x, y), fill=_mix(wall, (255, 255, 255), 0.5))
    window(d, 104, 70, 160, 140, night, t)
    d.rectangle([98, 64, 108, 150], fill=(240, 160, 190), outline=INK); d.rectangle([156, 64, 166, 150], fill=(240, 160, 190), outline=INK)  # curtains
    fairy_lights(d, 6, 96, 40, t)
    box(d, 12, 120, 70, 126, (170, 120, 90), hi=(200, 150, 110))   # shelf
    for i, c in enumerate([(240, 110, 160), (110, 170, 230), (250, 210, 100), (150, 110, 200)]): box(d, 16 + i * 7, 106, 21 + i * 7, 119, c)
    plant(d, 52, 110)
    d.rectangle([0, 262, LW, LH], fill=(196, 150, 120)); d.line([(0, 262), (LW, 262)], fill=INK)
    for x in range(0, LW, 20): d.line([(x, 263), (x, LH)], fill=(176, 130, 100))
    d.ellipse([30, 276, 150, 304], fill=(250, 190, 210), outline=INK); d.ellipse([46, 282, 134, 298], fill=(255, 220, 235))
    box(d, 120, 200, 180, 262, (255, 255, 255), hi=(255, 255, 255))   # bed (edge)
    box(d, 116, 196, 180, 214, (240, 150, 190), hi=(255, 190, 215))
    box(d, 130, 186, 160, 198, (255, 250, 250))
    FLOOR["bedroom"] = 282 * S


def cafe(d, t, night=False, **k):
    d.rectangle([0, 0, LW, LH], fill=(236, 206, 170))
    for x in range(0, LW, 10): d.line([(x, 0), (x, 180)], fill=(226, 194, 156))
    window(d, 10, 44, 80, 120, night, t, frame=(90, 60, 40))
    box(d, 100, 30, 170, 92, (40, 50, 46), outline=(120, 80, 50))   # menu board
    for i, w in enumerate([44, 36, 50, 30, 40]):
        d.line([(108, 40 + i * 10), (108 + w, 40 + i * 10)], fill=(240, 240, 230))
        d.point((160, 40 + i * 10), fill=(255, 220, 120))
    for x in (40, 130):                     # pendant lamps
        d.line([(x, 0), (x, 16)], fill=INK); d.polygon([(x - 7, 24), (x + 7, 24), (x + 3, 16), (x - 3, 16)], fill=(250, 200, 90), outline=INK)
        glow = (int(t * 4) % 2) and night
        d.rectangle([x - 2, 25, x + 2, 26], fill=(255, 250, 200) if not glow else (255, 255, 230))
    plant(d, 84, 160, big=True)
    box(d, 0, 180, LW, 240, (150, 96, 64), hi=(186, 126, 86), lo=(110, 70, 46))   # counter
    for x in range(10, LW, 30): d.line([(x, 190), (x, 236)], fill=(130, 84, 56))
    box(d, 0, 176, LW, 182, (230, 220, 210))
    for i, x in enumerate((20, 60, 140)):
        c = [(255, 255, 255), (250, 190, 200), (180, 220, 250)][i]
        box(d, x, 165, x + 9, 176, c); d.arc([x + 8, 167, x + 13, 173], -90, 90, fill=INK)
        if int(t * 3 + i) % 2: d.point((x + 3, 161 - int(t * 6 + i * 2) % 4), fill=(255, 255, 255))
    d.rectangle([0, 240, LW, LH], fill=(120, 80, 60))
    for y in range(240, LH, 10):
        for x in range((y // 10) % 2 * 10, LW, 20): d.rectangle([x, y, x + 9, y + 9], fill=(140, 96, 72))
    FLOOR["cafe"] = 300 * S


def _city(d, t, night, sky0, sky1, horizon=230, seed=3):
    vgrad(d, 0, 0, LW, horizon, sky0, sky1, 6)
    r = random.Random(seed)
    if night:
        for _ in range(60):
            x, y = r.randint(0, LW), r.randint(0, 130)
            if (int(t * 2) + x) % 6: d.point((x, y), fill=(235, 235, 255))
        d.ellipse([140, 20, 158, 38], fill=(250, 248, 230)); d.ellipse([146, 18, 162, 34], fill=sky0)
    else:
        for i in range(4):
            cx = (i * 60 + t * (3 + i)) % (LW + 40) - 20; cy = 20 + i * 18
            for dx, dy, w in ((0, 2, 18), (4, 0, 10), (8, 3, 14)): d.ellipse([cx + dx, cy + dy, cx + dx + w, cy + dy + 7], fill=(255, 255, 255))
    x = -6
    while x < LW:                           # far skyline
        w = r.randint(16, 30); h = r.randint(60, 120)
        d.rectangle([x, horizon - h, x + w, horizon], fill=_mix(sky1, (40, 30, 60), 0.6 if night else 0.35))
        x += w - 2
    x = -10
    while x < LW:                           # near buildings with windows
        w = r.randint(30, 48); h = r.randint(70, 140); c = r.choice([(120, 80, 120), (90, 70, 120), (150, 90, 100), (80, 90, 130)]) if night else r.choice([(240, 170, 150), (250, 220, 160), (170, 200, 230), (220, 170, 210)])
        box(d, x, horizon - h, x + w, horizon, c)
        for wy in range(horizon - h + 6, horizon - 14, 10):
            for wx in range(x + 4, x + w - 6, 8):
                lit = r.random() > (0.35 if night else 0.9)
                wc = (255, 214, 120) if (night and lit) else ((70, 60, 90) if night else (190, 225, 250))
                if night and lit and (int(t * 0.7) + wx + wy) % 23 == 0: wc = (90, 80, 110)
                d.rectangle([wx, wy, wx + 3, wy + 5], fill=wc)
        x += w + r.randint(2, 8)


def street_night(d, t, snow_on=False, **k):
    _city(d, t, True, (14, 14, 44), (80, 50, 110))
    for lx in (30, 120):
        d.rectangle([lx, 150, lx + 2, 250], fill=(40, 34, 50)); d.rectangle([lx - 4, 146, lx + 6, 150], fill=(40, 34, 50))
        d.rectangle([lx - 3, 150, lx + 5, 152], fill=(255, 230, 150))
        for i in range(6): d.line([(lx + 1 - i * 2, 153 + i * 14), (lx + 1 + i * 2, 153 + i * 14)], fill=_mix((255, 230, 150), (80, 50, 110), i / 6))
    d.rectangle([0, 230, LW, 252], fill=(110, 104, 124)); d.line([(0, 230), (LW, 230)], fill=(160, 150, 170))
    for x in range(0, LW, 16): d.line([(x, 231), (x - 4, 252)], fill=(96, 90, 110))
    d.rectangle([0, 252, LW, LH], fill=(50, 48, 62))
    for x in range(-int(t * 30) % 30 - 30, LW, 30): d.rectangle([x, 284, x + 14, 286], fill=(230, 210, 120))
    if snow_on: snow(d, t)
    FLOOR["street_night"] = 246 * S


def street_day(d, t, **k):
    _city(d, t, False, (110, 180, 245), (205, 235, 255), seed=5)
    for i, x in enumerate((8, 70, 128)):    # shop awnings
        c = [(240, 110, 150), (90, 170, 230), (250, 190, 80)][i]
        for j in range(6): d.rectangle([x + j * 7, 172, x + j * 7 + 6, 180], fill=c if j % 2 == 0 else (255, 255, 255))
        d.rectangle([x, 172, x + 41, 180], outline=INK)
        box(d, x + 4, 182, x + 37, 228, (250, 250, 245)); d.rectangle([x + 7, 186, x + 34, 210], fill=(180, 220, 245))
    for tx in (60, 166):
        d.rectangle([tx, 196, tx + 3, 232], fill=(110, 76, 50)); d.ellipse([tx - 12, 170, tx + 15, 202], fill=(90, 170, 90), outline=(40, 100, 50))
    d.rectangle([0, 230, LW, 252], fill=(200, 196, 206)); d.line([(0, 230), (LW, 230)], fill=(230, 226, 236))
    for x in range(0, LW, 16): d.line([(x, 231), (x - 4, 252)], fill=(180, 176, 190))
    d.rectangle([0, 252, LW, LH], fill=(90, 90, 104))
    for x in range(0, LW, 30): d.rectangle([x, 284, x + 14, 286], fill=(250, 250, 250))
    FLOOR["street_day"] = 246 * S


def park(d, t, **k):
    vgrad(d, 0, 0, LW, 200, (120, 190, 250), (210, 240, 255), 5)
    for i in range(3):
        cx = (i * 70 + t * 4) % (LW + 40) - 20; cy = 22 + i * 20
        for dx, dy, w in ((0, 2, 20), (5, 0, 12), (10, 3, 16)): d.ellipse([cx + dx, cy + dy, cx + dx + w, cy + dy + 8], fill=(255, 255, 255))
    d.ellipse([-40, 150, 110, 240], fill=(120, 190, 110)); d.ellipse([70, 160, 230, 250], fill=(100, 176, 100))
    for tx, s in ((22, 1.0), (150, 1.2)):
        d.rectangle([tx, 150, tx + 5, 216], fill=(110, 74, 50), outline=INK)
        for dx, dy, r_ in ((-14, -30, 16), (0, -40, 18), (12, -28, 15), (-4, -20, 16)):
            d.ellipse([tx + dx - r_ * s + 2, 150 + dy - r_ * s, tx + dx + r_ * s + 2, 150 + dy + r_ * s], fill=(80, 160, 80), outline=(40, 100, 50))
        for i in range(5):
            if (int(t * 2) + i) % 4 == 0: d.point((tx - 6 + i * 4, 122 + (i % 3) * 8), fill=(250, 150, 190))
    d.rectangle([0, 210, LW, LH], fill=(130, 200, 110))
    for i in range(160):
        r = random.Random(i); x, y = r.randint(0, LW), r.randint(212, LH)
        d.point((x, y), fill=(100, 176, 90) if i % 3 else (160, 220, 130))
    d.polygon([(70, 210), (110, 210), (150, LH), (30, LH)], fill=(230, 210, 170))
    box(d, 120, 218, 172, 224, (170, 110, 70), hi=(200, 140, 90)); box(d, 120, 206, 172, 212, (170, 110, 70))
    d.rectangle([124, 224, 126, 236], fill=INK); d.rectangle([166, 224, 168, 236], fill=INK)
    for i, (fx, fy) in enumerate(((14, 240), (40, 270), (160, 262), (176, 300), (8, 300))):
        d.point((fx, fy), fill=[(250, 120, 160), (255, 220, 90), (180, 140, 250)][i % 3]); d.point((fx, fy + 1), fill=(60, 140, 60))
    FLOOR["park"] = 290 * S


def classroom(d, t, **k):
    d.rectangle([0, 0, LW, LH], fill=(230, 226, 200))
    box(d, 14, 40, 166, 120, (50, 90, 70), outline=(150, 110, 70))
    for i, w in enumerate((70, 50, 90)): d.line([(26, 60 + i * 16), (26 + w, 60 + i * 16)], fill=(230, 240, 230))
    d.text((110, 52), "A+B", fill=(230, 240, 230))
    d.ellipse([150, 8, 172, 30], fill=(255, 255, 255), outline=INK)
    a = t * 0.8; d.line([(161, 19), (161 + 7 * math.sin(a), 19 - 7 * math.cos(a))], fill=INK); d.line([(161, 19), (165, 15)], fill=(230, 60, 60))
    box(d, 20, 132, 160, 138, (200, 160, 110))
    d.rectangle([0, 238, LW, LH], fill=(190, 150, 110)); d.line([(0, 238), (LW, 238)], fill=INK)
    for x in range(0, LW, 24): d.line([(x, 239), (x - 10, LH)], fill=(170, 130, 96))
    for x in (8, 132):
        box(d, x, 214, x + 40, 222, (210, 170, 120), hi=(230, 190, 140)); d.rectangle([x + 3, 222, x + 5, 246], fill=INK); d.rectangle([x + 35, 222, x + 37, 246], fill=INK)
        box(d, x + 8, 206, x + 18, 214, (255, 255, 255))
    FLOOR["classroom"] = 290 * S


def party(d, t, **k):
    d.rectangle([0, 0, LW, LH], fill=(90, 50, 120))
    cols = [(255, 90, 170), (90, 200, 255), (255, 212, 71), (130, 230, 140), (200, 120, 255)]
    ph = int(t * 4)
    for i in range(6):                      # disco light beams
        a = t * 1.5 + i
        x1 = 90 + math.cos(a) * 140; y1 = 30 + abs(math.sin(a)) * 260
        d.line([(90, 30), (x1, y1)], fill=_mix(cols[i % 5], (90, 50, 120), 0.4), width=2)
    d.line([(90, 0), (90, 22)], fill=INK); d.ellipse([82, 22, 98, 38], fill=(220, 220, 235), outline=INK)
    for yy in range(24, 38, 4):
        for xx in range(84, 98, 4):
            if (xx + yy + ph) % 8 == 0: d.point((xx, yy), fill=(255, 255, 255))
    for i in range(16):                     # bunting
        x = i * 12 - 2; d.polygon([(x, 8), (x + 10, 8), (x + 5, 16)], fill=cols[i % 5], outline=INK)
    for i, (bx, by) in enumerate(((14, 70), (24, 62), (156, 76), (166, 66))):
        by += int(2 * math.sin(t * 2 + i)); d.ellipse([bx, by, bx + 10, by + 13], fill=cols[(i + 2) % 5], outline=INK); d.line([(bx + 5, by + 13), (bx + 5, by + 40)], fill=(240, 240, 240))
    d.rectangle([0, 240, LW, LH], fill=(60, 30, 80))
    for y in range(240, LH, 14):
        for x in range(0, LW, 14):
            c = cols[((x + y) // 14 + ph) % 5] if ((x // 14 + y // 14) % 2) else (50, 26, 70)
            d.rectangle([x, y, x + 13, y + 13], fill=_mix(c, (60, 30, 80), 0.55))
    for i in range(30):                     # confetti
        r = random.Random(i); x = r.randint(0, LW); y = (r.randint(0, LH) + t * r.randint(10, 30)) % LH
        d.point((x, int(y)), fill=cols[i % 5])
    FLOOR["party"] = 290 * S


def court_night(d, t, **k):
    _city(d, t, True, (14, 14, 44), (60, 46, 100), horizon=200, seed=8)
    for x in range(0, LW, 8): d.line([(x, 150), (x, 212)], fill=(90, 80, 110))
    d.line([(0, 150), (LW, 150)], fill=(90, 80, 110))
    box(d, 20, 70, 66, 100, (240, 240, 248)); d.rectangle([34, 84, 52, 98], outline=(230, 70, 60))
    d.rectangle([36, 100, 50, 102], fill=(240, 120, 50)); d.rectangle([42, 102, 44, 212], fill=(110, 110, 130))
    d.rectangle([0, 212, LW, LH], fill=(70, 74, 96)); d.line([(0, 236), (LW, 228)], fill=(220, 220, 230)); d.arc([60, 250, 200, 340], 180, 360, fill=(220, 220, 230))
    FLOOR["court_night"] = 290 * S


def winter_street(d, t, **k):
    _city(d, t, True, (20, 26, 60), (90, 90, 150), seed=11)
    for i, x in enumerate(range(0, LW, 3)):  # garland across street
        y = 120 + int(10 * math.sin(x / LW * math.pi))
        d.point((x, y), fill=(40, 90, 50))
        if i % 4 == 0: d.point((x, y + 1), fill=[(255, 80, 80), (255, 220, 90), (120, 220, 255)][(i // 4 + int(t * 3)) % 3])
    tx = 140                                 # christmas tree
    for j, w in enumerate((10, 16, 22, 28)): d.polygon([(tx, 150 + j * 18 - 8), (tx - w, 150 + j * 18 + 14), (tx + w, 150 + j * 18 + 14)], fill=(40, 120, 70), outline=(20, 70, 40))
    d.rectangle([tx - 3, 218, tx + 3, 230], fill=(110, 70, 40))
    d.polygon([(tx, 136), (tx - 4, 144), (tx + 4, 144)], fill=(255, 220, 80))
    for i in range(10):
        r = random.Random(i); bx = tx + r.randint(-22, 22); by = r.randint(152, 214)
        if abs(bx - tx) < (by - 140) * 0.9: d.point((bx, by), fill=[(255, 80, 80), (255, 220, 90), (120, 220, 255)][(i + int(t * 2)) % 3])
    d.rectangle([0, 230, LW, LH], fill=(235, 240, 250))
    for i in range(80):
        r = random.Random(i + 50); d.point((r.randint(0, LW), r.randint(232, LH)), fill=(200, 210, 230))
    snow(d, t, n=90, seed=2)
    FLOOR["winter_street"] = 290 * S


def beach_sunset(d, t, **k):
    vgrad(d, 0, 0, LW, 180, (90, 60, 140), (255, 170, 120), 7)
    d.ellipse([60, 130, 120, 190], fill=(255, 220, 120))
    d.rectangle([0, 170, LW, 230], fill=(90, 110, 180))
    for y in range(172, 230, 4):
        for x in range((y // 4) % 2 * 6 + int(t * 6) % 12 - 12, LW, 12): d.line([(x, y), (x + 5, y)], fill=(150, 160, 220))
    for y in range(174, 228, 5): d.line([(76 - (y - 174) // 6, y), (104 + (y - 174) // 6, y)], fill=(255, 200, 130))
    d.rectangle([0, 230, LW, LH], fill=(240, 210, 160))
    for i in range(100):
        r = random.Random(i); d.point((r.randint(0, LW), r.randint(232, LH)), fill=(220, 190, 140))
    d.rectangle([150, 120, 153, 240], fill=(120, 80, 50))
    for a in range(0, 360, 60):
        d.line([(152, 120), (152 + 20 * math.cos(math.radians(a + 10 * math.sin(t))), 120 + 10 * math.sin(math.radians(a)))], fill=(60, 130, 70), width=3)
    FLOOR["beach_sunset"] = 290 * S


def mall(d, t, **k):
    d.rectangle([0, 0, LW, LH], fill=(245, 236, 240))
    for x in range(0, LW, 30): box(d, x, 0, x + 28, 12, (255, 255, 255))
    for i, x in enumerate((8, 96)):         # shop windows
        box(d, x, 40, x + 76, 150, (255, 250, 250), outline=INK)
        d.rectangle([x + 4, 44, x + 72, 146], fill=(220, 236, 250))
        c = [(240, 120, 170), (120, 170, 240)][i]
        box(d, x + 4, 30, x + 72, 40, c)
        for j in range(3):                  # mannequin dresses / hanging clothes
            cx = x + 14 + j * 22; d.line([(cx, 52), (cx, 60)], fill=INK)
            d.polygon([(cx - 6, 60), (cx + 6, 60), (cx + 9, 90), (cx - 9, 90)], fill=[(250, 160, 200), (255, 220, 120), (180, 140, 240)][(j + i) % 3], outline=INK)
    plant(d, 84, 190, big=True)
    d.rectangle([0, 230, LW, LH], fill=(230, 222, 230))
    for y in range(230, LH, 16):
        for x in range((y // 16) % 2 * 16, LW, 32): d.rectangle([x, y, x + 15, y + 15], fill=(244, 238, 244))
    FLOOR["mall"] = 290 * S


def kitchen(d, t, night=False, **k):
    d.rectangle([0, 0, LW, LH], fill=(240, 248, 236))
    for y in range(100, 180, 8):
        for x in range((y // 8) % 2 * 4, LW, 8): d.rectangle([x, y, x + 6, y + 6], fill=(220, 236, 230))
    window(d, 60, 20, 120, 80, night, t)
    for x in (0, 130): box(d, x, 20, x + 50, 70, (250, 220, 170), hi=(255, 240, 200))
    box(d, 0, 180, LW, 186, (210, 200, 190)); box(d, 0, 186, LW, 250, (250, 220, 170), hi=(255, 240, 200))
    for x in range(30, LW, 40): d.line([(x, 186), (x, 250)], fill=(220, 190, 140)); d.point((x - 6, 216), fill=INK)
    box(d, 20, 168, 34, 180, (240, 240, 240)); box(d, 140, 162, 160, 180, (230, 80, 80))
    if int(t * 4) % 2: d.point((150, 156 - int(t * 5) % 5), fill=(255, 255, 255))
    d.rectangle([0, 250, LW, LH], fill=(200, 210, 220))
    for y in range(250, LH, 14):
        for x in range((y // 14) % 2 * 14, LW, 28): d.rectangle([x, y, x + 13, y + 13], fill=(220, 228, 236))
    FLOOR["kitchen"] = 300 * S


SCENES = {"bedroom": bedroom, "cafe": cafe, "street_night": street_night, "street_day": street_day, "park": park,
          "classroom": classroom, "party": party, "court_night": court_night, "winter_street": winter_street,
          "beach_sunset": beach_sunset, "mall": mall, "kitchen": kitchen}

_cache = {}


def render(name, t=0.0, night=False, snow=False, still=False):
    """Return the scene as RGBA 1080x1920. still=True caches one frame (faster, no animation)."""
    key = (name, night, snow) if still else None
    if key and key in _cache: return _cache[key].copy()
    lo = Image.new("RGB", (LW, LH)); d = ImageDraw.Draw(lo)
    SCENES[name](d, t, night=night, snow_on=snow)
    im = lo.resize((LW * S, LH * S), Image.NEAREST).convert("RGBA")
    if key: _cache[key] = im.copy()
    return im


def feet(name):
    if name not in FLOOR: render(name, 0)
    return FLOOR[name]


if __name__ == "__main__":
    import sys
    names = list(SCENES)
    ims = [render(n, 1.0, night=(n == "bedroom")).convert("RGB").resize((180, 320)) for n in names]
    s = Image.new("RGB", (180 * 6, 320 * 2), "white")
    for i, m in enumerate(ims): s.paste(m, ((i % 6) * 180, (i // 6) * 320))
    s.save(sys.argv[1] if len(sys.argv) > 1 else "scenes_sheet.png")
