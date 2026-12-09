"""3D (voxel-space) renderer for Tiny Kingdoms. Usage: render3d.py SEED test|full"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
from sim import run, NAMES, K, N, FPS
import render as R2

W, H = 1080, 1920
UP = 4
M = N * UP                       # 768 world units
HSCALE = 95.0                    # mountain height in world units
COLORS = R2.COLORS
FB = R2.FB
def font(s): return ImageFont.truetype(FB, s)
F_TITLE, F_SUB, F_CHIP, F_BIG, F_HUGE, F_BANNER = font(70), font(40), font(36), font(120), font(160), font(46)

SKY_TOP = np.array([28, 62, 120], float)
SKY_HOR = np.array([190, 214, 236], float)
HAZE = np.array([176, 202, 228], float)
DEEP = np.array([18, 70, 128], float)
SHALLOW = np.array([48, 170, 190], float)
SAND = np.array([226, 206, 150], float)
GRASS = np.array([96, 160, 70], float)
FOREST = np.array([50, 104, 52], float)
ROCK = np.array([128, 120, 112], float)
SNOW = np.array([245, 247, 252], float)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class World:
    def __init__(self, r, seed):
        rng = np.random.default_rng(seed + 99)
        land = r["land"]
        e = ndimage.zoom(r["elev"], UP, order=3)
        lm = ndimage.zoom(land.astype(float), UP, order=1)
        lm = ndimage.gaussian_filter(lm, 1.5)
        self.landmask = lm > 0.5
        # height: smooth island + fine detail
        det = ndimage.gaussian_filter(rng.standard_normal((M, M)), 3)
        det /= det.std()
        h = np.clip(e, 0, 1) ** 1.35 * HSCALE + det * 2.2 * smoothstep(0.05, 0.3, e)
        coastramp = smoothstep(0.35, 0.75, lm)
        h = np.where(self.landmask, 1.5 + h * coastramp, -2)
        # trees: small bumps on mid elevations
        tree = (rng.random((M, M)) < 0.035) & self.landmask & (e > 0.08) & (e < 0.55)
        self.tree = ndimage.binary_dilation(tree, iterations=1)
        h = h + self.tree * 2.6
        self.h = h.astype(np.float32)
        # terrain base color
        en = np.clip(e, 0, 1)
        col = GRASS[None, None, :] * np.ones((M, M, 1))
        col = col * (1 - smoothstep(0.15, 0.4, en)[..., None]) + FOREST * smoothstep(0.15, 0.4, en)[..., None]
        col = col * (1 - smoothstep(0.45, 0.7, en)[..., None]) + ROCK * smoothstep(0.45, 0.7, en)[..., None]
        col = col * (1 - smoothstep(0.8, 0.92, en)[..., None]) + SNOW * smoothstep(0.8, 0.92, en)[..., None]
        beach = (h < 4.5)[..., None] & self.landmask[..., None]
        col = np.where(beach, SAND, col)
        col = np.where(self.tree[..., None], FOREST * 0.7, col)
        cn = ndimage.gaussian_filter(rng.standard_normal((M, M)), 1.2)
        col = col * (1 + 0.06 * cn / cn.std())[..., None]
        # hillshade
        gy, gx = np.gradient(ndimage.gaussian_filter(h, 0.8))
        nx, ny, nz = -gx, -gy, np.ones_like(gx) * 1.2
        nl = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
        L = np.array([-0.55, -0.45, 0.7]); L /= np.linalg.norm(L)
        sh = np.clip((nx * L[0] + ny * L[1] + nz * L[2]) / nl, 0, 1)
        self.shade = (0.45 + 0.75 * sh)[..., None]
        self.base = col
        # sea: depth by distance to land
        dist = ndimage.distance_transform_edt(~self.landmask)
        k = np.clip(dist / 40, 0, 1)[..., None]
        self.sea = SHALLOW * (1 - k) + DEEP * k
        self.foam_d = dist
        self.sea_noise = ndimage.gaussian_filter(rng.random((M, M)), 1.0)
        self.r = r

    def colormap(self, fi, t, own, age, tints):
        # smooth owner upsample: one-hot -> bilinear -> argmax
        oh = np.stack([(own == i) for i in range(K + 1)]).astype(np.float32)
        ohu = ndimage.zoom(oh, (1, UP, UP), order=1)
        ownu = ohu.argmax(0)
        owned = (ownu > 0) & self.landmask
        kc = COLORS[ownu]
        for (a, b, i, m) in tints:
            if a <= fi < b:
                pulse = m if m > 1 else (m + (1 - m) * 0.5 * (1 + np.sin(t * 9)))
                sel = ownu == i
                kc[sel] = np.clip(kc[sel] * pulse, 0, 255)
        land = self.base * (1 - 0.55 * owned[..., None]) + kc * 0.55 * owned[..., None]
        # recently captured flash
        ageu = np.repeat(np.repeat(age, UP, 0), UP, 1)
        fl = (np.clip(1 - ageu / 10.0, 0, 1) * owned)[..., None]
        land = land * (1 - 0.5 * fl) + 255 * 0.5 * fl
        # borders between kingdoms: thin bright line
        b = np.zeros((M, M), bool)
        for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            b |= (np.roll(ownu, (dy, dx), (0, 1)) != ownu)
        b &= owned
        land = np.where(b[..., None], land * 0.35 + 255 * 0.15, land)
        land = land * self.shade
        # sea with shimmer + animated foam ring
        shim = 0.94 + 0.06 * np.sin(t * 1.6 + self.sea_noise * 40)[..., None]
        sea = self.sea * shim
        foam = (np.clip(1 - np.abs(self.foam_d - (2.5 + 1.5 * np.sin(t * 2.2))) / 1.6, 0, 1))[..., None]
        sea = sea * (1 - 0.6 * foam) + 240 * 0.6 * foam
        img = np.where(self.landmask[..., None], land, sea)
        return np.clip(img, 0, 255).astype(np.float32)


class Cam:
    """voxel-space camera orbiting the island"""
    def __init__(self):
        self.tanh = 0.48
        self.scale = 1380.0
        self.hor = 150.0
        zs = []
        z = 60.0
        while z < 2200:
            zs.append(z); z += max(1.0, z * 0.0045)
        self.Z = np.array(zs, np.float32)

    def set(self, ang, dist, height, cx=M / 2, cy=M / 2, hor=None):
        self.ang, self.dist, self.ch = ang, dist, height
        self.fx, self.fy = math.cos(ang), math.sin(ang)
        self.rx, self.ry = -self.fy, self.fx
        self.px = cx - self.fx * dist
        self.py = cy - self.fy * dist
        if hor is not None:
            self.hor = hor

    def project(self, x, y, h):
        dx, dy = x - self.px, y - self.py
        z = dx * self.fx + dy * self.fy
        s = dx * self.rx + dy * self.ry
        sx = W / 2 + s / (z * self.tanh) * (W / 2)
        sy = (self.ch - h) / z * self.scale + self.hor
        return sx, sy, z

    def render(self, hmap, cmap):
        Z = self.Z[:, None]
        u = (np.arange(W, dtype=np.float32) - W / 2) / (W / 2) * self.tanh
        X = self.px + self.fx * Z + self.rx * u[None, :] * Z
        Y = self.py + self.fy * Z + self.ry * u[None, :] * Z
        xi = np.round(X).astype(np.int32); yi = np.round(Y).astype(np.int32)
        inside = (xi >= 0) & (xi < M) & (yi >= 0) & (yi < M)
        xi = np.clip(xi, 0, M - 1); yi = np.clip(yi, 0, M - 1)
        hh = np.where(inside, hmap[yi, xi], -2.0)
        col = cmap[yi, xi]
        col = np.where(inside[..., None], col, DEEP.astype(np.float32))
        # far sea outside the map: keep deep with shimmer-free color
        sy = (self.ch - hh) / Z * self.scale + self.hor
        cm = np.minimum.accumulate(sy, axis=0)            # occlusion
        # atmospheric fog
        fog = np.clip((Z - 900) / 1300, 0, 0.85)[..., None]
        col = col * (1 - fog) + HAZE * fog
        D = len(self.Z)
        rows = np.arange(H, dtype=np.float32)
        idx = np.empty((H, W), np.int32)
        neg = -cm
        for c in range(W):
            idx[:, c] = np.searchsorted(neg[:, c], -rows, side="left")
        # idx = number of depths with cm > row  -> first depth that covers row
        # sky
        sky_t = np.clip(rows / max(1.0, self.hor + 200), 0, 1)[:, None]
        sky = SKY_TOP * (1 - sky_t) + SKY_HOR * sky_t
        colx = np.concatenate([col, np.zeros((1, W, 3), np.float32)], 0)
        img = colx[np.minimum(idx, D), np.arange(W)[None, :]]
        skym = (idx >= D)[..., None]
        img = np.where(skym, np.broadcast_to(sky[:, None, :], (H, W, 3)), img)
        return img


class Renderer3D(R2.Renderer):
    def __init__(self, r, seed):
        super().__init__(r)
        self.world = World(r, seed)
        self.cam = Cam()
        self.total = self.end + int(5.5 * FPS)
        self.ang0 = np.random.default_rng(seed).uniform(0, 2 * np.pi)

    def camera(self, fi):
        t = fi / FPS
        T = self.total / FPS
        # slow orbit, fly-in at start, gentle push-in over time
        ang = self.ang0 + 0.55 * t / T * 2 * np.pi * 0.25 + 0.0
        intro = smoothstep(0, 2.5, t)
        dist = 1260 - 300 * intro
        height = 700 - 170 * intro
        self.cam.set(ang, float(dist), float(height), hor=150)

    def frame(self, fi):
        t = fi / FPS
        idx = min(fi, len(self.frames) - 1)
        own = self.frames[idx]
        self.camera(fi)
        cmap = self.world.colormap(idx, t, own, self.age[idx], self.tints)
        img = self.cam.render(self.world.h, cmap)
        # darken top & bottom for HUD legibility
        g = np.ones((H, 1, 1), np.float32)
        top = np.clip((420 - np.arange(H)) / 420, 0, 1) * 0.55
        bot = np.clip((np.arange(H) - 1440) / 300, 0, 1) * 0.8
        g[:, 0, 0] = 1 - np.maximum(top, bot)
        img = np.clip(img * g, 0, 255).astype(np.uint8)
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im, "RGBA")
        self.castles(d, own, t)
        self.hud(d, fi, t, own)
        return np.asarray(im)

    def castles(self, d, own, t):
        wd = self.world
        items = []
        for i, (y, x) in enumerate(self.r["caps"], 1):
            X, Y = x * UP + UP / 2, y * UP + UP / 2
            hh = float(wd.h[int(Y), int(X)])
            sx, sy, z = self.cam.project(X, Y, hh)
            if z <= 10 or sy > 1500:
                continue
            items.append((z, i, sx, sy))
        for z, i, sx, sy in sorted(items, reverse=True):
            s = 900.0 / z * 1.25
            holder = int(own[self.r["caps"][i - 1][0], self.r["caps"][i - 1][1]])
            fallen = holder != i
            col = tuple(int(c) for c in COLORS[holder if holder else i])
            stone = (120, 116, 110) if fallen else (226, 222, 214)
            dark = (70, 68, 66) if fallen else (150, 146, 140)
            bw, bh = 34 * s, 30 * s
            # keep
            d.rectangle([sx - bw / 2, sy - bh, sx + bw / 2, sy], fill=stone, outline=dark, width=max(1, int(2 * s)))
            # towers
            for tx in (-bw / 2, bw / 2):
                d.rectangle([sx + tx - 7 * s, sy - bh - 14 * s, sx + tx + 7 * s, sy], fill=stone, outline=dark,
                            width=max(1, int(2 * s)))
                for k in (-1, 1):
                    d.rectangle([sx + tx + k * 4 * s - 2.5 * s, sy - bh - 19 * s, sx + tx + k * 4 * s + 2.5 * s,
                                 sy - bh - 14 * s], fill=stone)
            d.rectangle([sx - 5 * s, sy - 12 * s, sx + 5 * s, sy], fill=dark)
            # flag
            fx, fy = sx, sy - bh - 34 * s
            d.line([sx, sy - bh, fx, fy], fill=(60, 50, 40), width=max(2, int(2.5 * s)))
            wav = math.sin(t * 7 + i) * 3 * s
            d.polygon([(fx, fy), (fx + 24 * s, fy + 5 * s + wav), (fx, fy + 12 * s)], fill=col,
                      outline=(255, 255, 255), width=max(1, int(1.5 * s)))
            if fallen:
                for k in range(3):
                    rr = (6 + 4 * k) * s
                    oy = ((t * 25 + k * 12) % 36) * s
                    d.ellipse([sx - rr + 6 * s, sy - bh - oy - rr, sx + rr + 6 * s, sy - bh - oy + rr],
                              fill=(60, 60, 60, 110))

    def hud(self, d, fi, t, own):
        sh = self.shares[min(fi, len(self.frames) - 1)]
        def ctext(y, s, f, fill=(255, 255, 255, 255), stroke=0):
            w = d.textlength(s, font=f)
            d.text(((W - w) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        ctext(90, os.environ.get("TK_TITLE", "WHO RULES THE ISLAND?"), F_TITLE, stroke=3)
        if fi >= self.intro:
            year = int((min(fi, self.end) - self.intro) / FPS * 12) + 1
            ctext(182, f"YEAR {year}", F_SUB, (220, 230, 245, 255), stroke=2)
        for (bf, text, i) in self.banners:
            if bf <= fi < bf + int(2.4 * FPS) and fi < self.end:
                k = min(1, (fi - bf) / 5)
                col = tuple(int(c) for c in (COLORS[i] if i else np.array([255, 255, 255])))
                w = d.textlength(text, font=F_BANNER)
                x0 = (W - w) / 2 - 30
                y0 = 250 + (1 - k) * 20
                d.rounded_rectangle([x0, y0, x0 + w + 60, y0 + 76], 38, fill=(0, 0, 0, int(200 * k)),
                                    outline=col + (int(255 * k),), width=4)
                d.text((x0 + 30, y0 + 10), text, font=F_BANNER, fill=col + (int(255 * k),))
        # stacked bar + chips
        bx, by, bw, bh = 70, 1560, W - 140, 32
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 16, fill=(40, 52, 74, 255))
        x = bx
        for i in range(1, K + 1):
            w = sh[i] * bw
            if w > 0.5:
                d.rectangle([x, by, x + w, by + bh], fill=tuple(int(c) for c in COLORS[i]) + (255,))
                x += w
        order = sorted(range(1, K + 1), key=lambda i: -sh[i])
        for j, i in enumerate(order):
            cx = bx + (j % 3) * (bw / 3)
            cy = 1620 + (j // 3) * 60
            dead = sh[i] == 0 and fi >= self.intro
            col = (110, 118, 135, 255) if dead else tuple(int(c) for c in COLORS[i]) + (255,)
            d.ellipse([cx, cy + 11, cx + 24, cy + 35], fill=col)
            label = NAMES[i - 1] if dead else f"{NAMES[i-1]} {round(sh[i]*100)}%"
            d.text((cx + 36, cy), label, font=F_CHIP, fill=col)
            if dead:
                lw = d.textlength(label, font=F_CHIP)
                d.line([cx + 36, cy + 26, cx + 36 + lw, cy + 26], fill=col, width=4)
        if fi < self.intro:
            a = 1 if fi < self.intro - 10 else (self.intro - fi) / 10
            ctext(640, os.environ.get("TK_HOOK1", "6 KINGDOMS."), F_BIG, (255, 255, 255, int(255 * a)), stroke=6)
            ctext(790, os.environ.get("TK_HOOK2", "PICK ONE. NOW."), font(76), (255, 220, 120, int(255 * a)), stroke=5)
        if fi >= self.end:
            k = min(1, (fi - self.end) / 12)
            w_ = self.r["winner"]
            col = tuple(int(c) for c in COLORS[w_])
            d.rectangle([0, 560, W, 1000], fill=(0, 0, 0, int(160 * k)))
            ctext(590, NAMES[w_ - 1], F_HUGE, col + (int(255 * k),), stroke=5)
            ctext(790, "RULES THE ISLAND", font(64), (255, 255, 255, int(255 * k)))
            if fi >= self.end + int(2.2 * FPS):
                k2 = min(1, (fi - self.end - int(2.2 * FPS)) / 10)
                ctext(890, os.environ.get("TK_OUTRO", "Did you pick right? Comment!"), F_SUB,
                      (255, 220, 120, int(255 * k2)))


def main():
    seed = int(sys.argv[1]); mode = sys.argv[2]
    r = run(seed)
    Rr = Renderer3D(r, seed)
    print("total", Rr.total, "sec", Rr.total / FPS, "winner", NAMES[r["winner"] - 1], flush=True)
    np.save(f"meta_{seed}.npy", dict(captures=r["captures"], events=r["events"], end=Rr.end, total=Rr.total,
                                     intro=Rr.intro), allow_pickle=True)
    if mode == "test":
        import time
        for fi in [5, Rr.intro + 90, Rr.intro + 600, Rr.end - 60, Rr.end + 80]:
            t0 = time.time()
            Image.fromarray(Rr.frame(fi)).save(f"t3d_{fi}.png")
            print(fi, round(time.time() - t0, 2), flush=True)
        return
    out = f"video_{seed}.tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                          f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in range(Rr.total):
        p.stdin.write(Rr.frame(fi).tobytes())
        if fi % 300 == 0: print(fi, flush=True)
    p.stdin.close()
    if p.wait() == 0:
        os.rename(out, f"video_{seed}.mp4")


if __name__ == "__main__":
    main()
