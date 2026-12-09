import sys, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from sim import run, NAMES, K, N, FPS

W, H = 1080, 1920
CELL = 5
MAP_X, MAP_Y = (W - N * CELL) // 2, 400
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FI = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
if not os.path.exists(FI):
    FI = FB
def font(p, s): return ImageFont.truetype(p, s)
F_TITLE, F_SUB, F_CHIP, F_BIG, F_HUGE, F_BANNER = font(FB, 66), font(FI, 38), font(FB, 34), font(FB, 120), font(FB, 170), font(FB, 44)

COLORS = np.array([
    [0, 0, 0],
    [255, 92, 72],    # EMBER
    [84, 196, 255],   # FROST
    [118, 214, 92],   # MOSS
    [255, 196, 64],   # DUNE
    [170, 120, 255],  # VIOLET
    [255, 120, 180],  # CORAL
], float)
BG = np.array([11, 18, 34], float)
SEA = np.array([22, 42, 74], float)
FOAM = np.array([70, 110, 150], float)
LAND_LO = np.array([150, 146, 122], float)
LAND_HI = np.array([96, 102, 88], float)

TEXT = {
    "golden": "GOLDEN AGE FOR {a}",
    "plague": "PLAGUE HITS {a}",
    "rebellion": "REBELLION IN {a}",
    "capital": "{a}'S CAPITAL FALLS",
    "fall": "{a} HAS FALLEN",
}


class Renderer:
    def __init__(self, r):
        self.r = r
        self.land, self.elev = r["land"], r["elev"]
        self.frames = r["frames"]
        self.intro = int(2.5 * FPS)
        self.end = r["end_frame"]
        self.total = self.end + int(5.5 * FPS)
        rng = np.random.default_rng(1)
        self.sea_noise = rng.random((N, N))
        lm = self.land
        nb_sea = np.zeros_like(lm)
        nb_land = np.zeros_like(lm)
        for dy, dx in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            s = np.roll(lm, (dy, dx), (0, 1))
            nb_sea |= ~s
            nb_land |= s
        self.coast = lm & nb_sea
        self.foam = ~lm & nb_land
        e = self.elev[..., None]
        self.base_land = LAND_LO * (1 - e) + LAND_HI * e
        self.shade = 0.82 + 0.3 * (1 - self.elev[..., None])
        # capture age
        self.age = []
        age = np.full((N, N), 99, np.int16)
        prev = self.frames[0]
        for fr in self.frames:
            age = np.where(fr != prev, 0, np.minimum(age + 1, 99))
            self.age.append(age.copy()); prev = fr
        # banners and tints
        self.banners = []
        self.tints = []
        alive = set(range(1, K + 1))
        for ev in r["events"]:
            f, kind, i = ev[0], ev[1], ev[2]
            if kind in TEXT:
                self.banners.append((f, TEXT[kind].format(a=NAMES[i - 1]), i))
            if kind in ("golden", "plague"):
                self.tints.append((f, f + 5 * FPS, i, 1.25 if kind == "golden" else 0.55))
            if kind == "fall":
                alive.discard(i)
                if len(alive) == 2:
                    a, b = sorted(alive)
                    self.banners.append((f + int(2.6 * FPS), f"FINAL WAR: {NAMES[a-1]} vs {NAMES[b-1]}", 0))
        self.banners.sort()
        self.shares = []
        tl = self.land.sum()
        for fr in self.frames:
            self.shares.append(np.bincount(fr.ravel(), minlength=K + 1) / tl)

    def map_rgb(self, fi, t):
        idx = min(fi, len(self.frames) - 1)
        own = self.frames[idx]
        age = self.age[idx]
        shimmer = 0.92 + 0.08 * np.sin(t * 2.0 + self.sea_noise * 6.28)[..., None]
        img = np.broadcast_to(SEA, (N, N, 3)) * shimmer
        img = np.where(self.foam[..., None], FOAM * shimmer, img)
        land_col = self.base_land.copy()
        owned = own > 0
        kc = COLORS[own] * self.shade
        for (a, b, i, m) in self.tints:
            if a <= idx < b:
                pulse = m if m > 1 else (m + (1 - m) * 0.5 * (1 + np.sin(t * 9)))
                sel = own == i
                kc[sel] = np.clip(kc[sel] * pulse, 0, 255)
        land_col = np.where(owned[..., None], kc, land_col)
        flash = np.clip(1 - age / 10.0, 0, 1)[..., None] * owned[..., None]
        land_col = land_col * (1 - 0.6 * flash) + 255 * 0.6 * flash
        border = np.zeros((N, N), bool)
        for dy, dx in [(1, 0), (0, 1)]:
            s = np.roll(own, (dy, dx), (0, 1))
            border |= (s != own) & owned
        land_col = np.where(border[..., None], land_col * 0.55, land_col)
        land_col = np.where(self.coast[..., None] & ~owned[..., None], land_col * 1.12, land_col)
        img = np.where(self.land[..., None], land_col, img)
        img = np.clip(img, 0, 255).astype(np.uint8)
        return np.repeat(np.repeat(img, CELL, 0), CELL, 1)

    def frame(self, fi):
        t = fi / FPS
        canvas = np.empty((H, W, 3), np.uint8)
        canvas[:] = BG.astype(np.uint8)
        canvas[MAP_Y:MAP_Y + N * CELL, MAP_X:MAP_X + N * CELL] = self.map_rgb(fi, t)
        im = Image.fromarray(canvas)
        d = ImageDraw.Draw(im, "RGBA")
        idx = min(fi, len(self.frames) - 1)
        own = self.frames[idx]
        sh = self.shares[idx]
        # capitals
        for i, (y, x) in enumerate(self.r["caps"], 1):
            if own[y, x] == i:
                cx, cy = MAP_X + x * CELL + 2, MAP_Y + y * CELL + 2
                rr = 11 + (3 * np.sin(t * 6) if fi < self.intro else 0)
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=tuple(int(c) for c in COLORS[i]) + (255,), outline=(255, 255, 255, 255), width=4)
        # header
        def ctext(y, s, f, fill=(255, 255, 255, 255)):
            w = d.textlength(s, font=f)
            d.text(((W - w) / 2, y), s, font=f, fill=fill)
        ctext(150, os.environ.get("TK_TITLE","WHO RULES THE ISLAND?"), F_TITLE)
        if fi >= self.intro:
            year = int((min(fi, self.end) - self.intro) / FPS * 12) + 1
            ctext(238, f"YEAR {year}", F_SUB, (170, 185, 210, 255))
        # banner
        for (bf, text, i) in self.banners:
            if bf <= fi < bf + int(2.4 * FPS) and fi < self.end:
                k = min(1, (fi - bf) / 5)
                col = tuple(int(c) for c in (COLORS[i] if i else np.array([255, 255, 255])))
                w = d.textlength(text, font=F_BANNER)
                x0 = (W - w) / 2 - 30
                y0 = 300 + (1 - k) * 20
                d.rounded_rectangle([x0, y0, x0 + w + 60, y0 + 74], 37, fill=(0, 0, 0, int(200 * k)), outline=col + (int(255 * k),), width=4)
                d.text((x0 + 30, y0 + 9), text, font=F_BANNER, fill=col + (int(255 * k),))
        # stacked bar
        bx, by, bw, bh = MAP_X, 1395, N * CELL, 30
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 15, fill=(40, 52, 74, 255))
        x = bx
        for i in range(1, K + 1):
            w = sh[i] * bw
            if w > 0.5:
                d.rectangle([x, by, x + w, by + bh], fill=tuple(int(c) for c in COLORS[i]) + (255,))
                x += w
        # chips (sorted by share)
        order = sorted(range(1, K + 1), key=lambda i: -sh[i])
        for j, i in enumerate(order):
            cx = MAP_X + (j % 3) * (N * CELL / 3)
            cy = 1450 + (j // 3) * 56
            dead = sh[i] == 0 and fi >= self.intro
            col = (90, 100, 120, 255) if dead else tuple(int(c) for c in COLORS[i]) + (255,)
            d.ellipse([cx, cy + 10, cx + 22, cy + 32], fill=col)
            label = NAMES[i - 1] if dead else f"{NAMES[i-1]} {round(sh[i]*100)}%"
            d.text((cx + 34, cy), label, font=F_CHIP, fill=col)
            if dead:
                lw = d.textlength(label, font=F_CHIP)
                d.line([cx + 34, cy + 24, cx + 34 + lw, cy + 24], fill=col, width=4)
        # intro overlay
        if fi < self.intro:
            a = 1 if fi < self.intro - 10 else (self.intro - fi) / 10
            d.rectangle([MAP_X, MAP_Y + 330, MAP_X + N * CELL, MAP_Y + 640], fill=(0, 0, 0, int(150 * a)))
            ctext(MAP_Y + 345, os.environ.get("TK_HOOK1","6 KINGDOMS."), F_BIG, (255, 255, 255, int(255 * a)))
            ctext(MAP_Y + 485, os.environ.get("TK_HOOK2","PICK ONE. NOW."), font(FB, 72), (255, 220, 120, int(255 * a)))
        # ending
        if fi >= self.end:
            k = min(1, (fi - self.end) / 12)
            w_ = self.r["winner"]
            col = tuple(int(c) for c in COLORS[w_])
            d.rectangle([0, MAP_Y + 250, W, MAP_Y + 720], fill=(0, 0, 0, int(170 * k)))
            ctext(MAP_Y + 290, NAMES[w_ - 1], F_HUGE, col + (int(255 * k),))
            ctext(MAP_Y + 500, "RULES THE ISLAND", font(FB, 64), (255, 255, 255, int(255 * k)))
            if fi >= self.end + int(2.2 * FPS):
                k2 = min(1, (fi - self.end - int(2.2 * FPS)) / 10)
                ctext(MAP_Y + 600, os.environ.get("TK_OUTRO","Did you pick right? Comment!"), F_SUB, (255, 220, 120, int(255 * k2)))
        return np.asarray(im)


def main():
    seed = int(sys.argv[1]); mode = sys.argv[2]
    r = run(seed)
    R = Renderer(r)
    print("total frames", R.total, "sec", R.total / FPS, "winner", NAMES[r["winner"] - 1], flush=True)
    np.save(f"meta_{seed}.npy", dict(captures=r["captures"], events=r["events"], end=R.end, total=R.total, intro=R.intro), allow_pickle=True)
    if mode == "test":
        for fi in [5, R.intro + 90, R.intro + 600, R.end - 60, R.end + 80]:
            Image.fromarray(R.frame(fi)).save(f"test_{fi}.png")
        return
    out = f"video_{seed}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(R.total):
        p.stdin.write(R.frame(fi).tobytes())
        if fi % 300 == 0: print(fi, flush=True)
    p.stdin.close()
    if p.wait() == 0:
        os.rename(out, f"video_{seed}.mp4")


if __name__ == "__main__":
    main()
