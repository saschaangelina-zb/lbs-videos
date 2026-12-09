"""Element / anime-style Tiny Kingdoms renderer. Usage: render_anime.py SEED stills|full"""
import sys, os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
from sim import run, NAMES, K, N, FPS
import render3d as R3
from render3d import W, H, M, UP, smoothstep, font

NEON = np.array([
    [0, 0, 0],
    [255, 72, 28],    # EMBER  fire
    [70, 225, 255],   # FROST  ice
    [80, 255, 110],   # MOSS   nature
    [255, 204, 40],   # DUNE   sand
    [176, 92, 255],   # VIOLET lightning
    [255, 78, 196],   # CORAL  water
], float)
R3.COLORS = NEON
R3.R2.COLORS = NEON
R3.SKY_TOP = np.array([10, 6, 30], float)
R3.SKY_HOR = np.array([110, 52, 140], float)
R3.HAZE = np.array([70, 40, 110], float)
R3.DEEP = np.array([8, 20, 60], float)
R3.SHALLOW = np.array([20, 110, 170], float)
ELEM = ["", "FIRE", "ICE", "NATURE", "SAND", "STORM", "TIDE"]


class AnimeWorld(R3.World):
    def __init__(self, r, seed):
        super().__init__(r, seed)
        rng = np.random.default_rng(seed + 7)
        def nz(s):
            a = ndimage.gaussian_filter(rng.standard_normal((M, M)), s); return a / a.std()
        self.n1, self.n2, self.n3 = nz(3), nz(6), nz(1.5)
        # voronoi facets for ice
        seeds = rng.random((M, M)) < 0.004
        lab, _ = ndimage.label(seeds)
        _, ind = ndimage.distance_transform_edt(~seeds, return_indices=True)
        self.facet = rng.random(lab.max() + 1)[lab[ind[0], ind[1]]]
        self.ridge = 1 - np.abs(nz(5))                      # for lightning crackle
        self.sparkle = rng.random((M, M))
        yy, xx = np.mgrid[0:M, 0:M].astype(np.float32)
        self.xx, self.yy = xx, yy

    def element(self, i, t):
        """returns (M,M,3) element texture for kingdom i"""
        c = NEON[i]
        if i == 1:   # fire: flickering red->yellow
            n = 0.5 + 0.5 * np.tanh(self.n1 * math.cos(t * 3) + self.n2 * math.sin(t * 2.3))
            lo, hi = np.array([200, 20, 8.]), np.array([255, 215, 70.])
            return lo * (1 - n[..., None]) + hi * n[..., None]
        if i == 2:   # ice facets + twinkles
            v = 0.55 + 0.45 * self.facet
            col = np.array([70, 200, 255.]) * (1 - v[..., None] * 0.5) + np.array([235, 250, 255.]) * v[..., None] * 0.5
            tw = (self.sparkle > 0.997 - 0.002 * math.sin(t * 5)).astype(float)[..., None]
            return col * (1 - tw) + 255 * tw
        if i == 3:   # nature: leafy pattern
            n = smoothstep(-0.3, 0.6, self.n3 + 0.4 * self.n1)
            return np.array([20, 150, 50.]) * (1 - n[..., None]) + np.array([120, 255, 110.]) * n[..., None]
        if i == 4:   # sand streaks drifting
            s = np.sin(self.xx * 0.09 + self.n2 * 2.0 + t * 2.5) * 0.5 + 0.5
            return np.array([230, 160, 30.]) * (1 - s[..., None]) + np.array([255, 230, 120.]) * s[..., None]
        if i == 5:   # storm: violet with crackling lines
            cr = smoothstep(0.93, 0.99, 1 - np.abs(self.n1 * math.sin(t * 4) + self.n2 * math.cos(t * 3.1)) / 3)
            base = np.array([110, 40, 200.]) * (0.8 + 0.2 * self.n3[..., None] / 3)
            return base * (1 - cr[..., None]) + np.array([240, 220, 255.]) * cr[..., None]
        if i == 6:   # tide: neon pink waves
            s = np.sin(self.xx * 0.06 + self.yy * 0.04 + self.n1 * 1.5 - t * 3) * 0.5 + 0.5
            s = smoothstep(0.55, 0.9, s)
            return np.array([200, 40, 150.]) * (1 - s[..., None]) + np.array([255, 190, 240.]) * s[..., None]
        return np.zeros((M, M, 3)) + c

    def colormap(self, fi, t, own, age, tints):
        oh = np.stack([(own == i) for i in range(K + 1)]).astype(np.float32)
        ohu = ndimage.zoom(oh, (1, UP, UP), order=1)
        ownu = ohu.argmax(0)
        owned = (ownu > 0) & self.landmask
        tex = np.zeros((M, M, 3), np.float32)
        for i in range(1, K + 1):
            sel = ownu == i
            if sel.any():
                tex[sel] = self.element(i, t)[sel]
        for (a, b, i, m) in tints:
            if a <= fi < b:
                pulse = m if m > 1 else (m + (1 - m) * 0.5 * (1 + np.sin(t * 9)))
                sel = ownu == i
                tex[sel] = np.clip(tex[sel] * pulse, 0, 255)
        land = self.base * 0.55 * (1 - 0.82 * owned[..., None]) + tex * 0.82 * owned[..., None] + \
            self.base * 0.45 * (1 - owned[..., None])
        ageu = np.repeat(np.repeat(age, UP, 0), UP, 1)
        fl = (np.clip(1 - ageu / 8.0, 0, 1) * owned)[..., None]
        land = land * (1 - 0.6 * fl) + 255 * 0.6 * fl
        land = land * (0.35 + 0.75 * (self.shade - 0.45) / 0.75 * 0.8 + 0.2)
        # glowing fronts (borders between two kingdoms)
        b = np.zeros((M, M), bool)
        for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            nb = np.roll(ownu, (dy, dx), (0, 1))
            b |= (nb != ownu) & (nb > 0)
        b &= owned
        glow = ndimage.gaussian_filter(b.astype(np.float32), 2.2)
        glow = np.clip(glow * 3.5, 0, 1)[..., None]
        land = land * (1 - glow * 0.7) + (NEON[ownu] * 0.5 + 255 * 0.5) * glow * 0.9
        shim = 0.9 + 0.1 * np.sin(t * 1.6 + self.sea_noise * 40)[..., None]
        sea = self.sea * shim
        foam = (np.clip(1 - np.abs(self.foam_d - (2.5 + 1.5 * np.sin(t * 2.2))) / 1.6, 0, 1))[..., None]
        sea = sea * (1 - 0.6 * foam) + np.array([120, 220, 255.]) * 0.6 * foam
        img = np.where(self.landmask[..., None], land, sea)
        self.ownu = ownu
        return np.clip(img, 0, 255).astype(np.float32)


def emblem(d, i, cx, cy, s, col, outline=(255, 255, 255)):
    w = max(2, int(s * 0.12))
    if i == 1:   # flame
        pts = [(cx, cy - s), (cx + s * 0.55, cy - s * 0.1), (cx + s * 0.45, cy + s * 0.55), (cx, cy + s * 0.8),
               (cx - s * 0.45, cy + s * 0.55), (cx - s * 0.55, cy - s * 0.1), (cx - s * 0.15, cy - s * 0.35)]
        d.polygon(pts, fill=col, outline=outline, width=w)
        d.polygon([(cx, cy - s * 0.2), (cx + s * 0.25, cy + s * 0.35), (cx, cy + s * 0.6), (cx - s * 0.25, cy + s * 0.35)],
                  fill=(255, 230, 120))
    elif i == 2:  # snowflake
        for k in range(6):
            a = k * math.pi / 3
            x2, y2 = cx + math.cos(a) * s, cy + math.sin(a) * s
            d.line([cx, cy, x2, y2], fill=outline, width=w * 2)
            d.line([cx, cy, x2, y2], fill=col, width=w)
            mx, my = cx + math.cos(a) * s * 0.6, cy + math.sin(a) * s * 0.6
            for sgn in (-1, 1):
                b = a + sgn * 0.7
                d.line([mx, my, mx + math.cos(b) * s * 0.3, my + math.sin(b) * s * 0.3], fill=col, width=w)
    elif i == 3:  # leaf
        d.polygon([(cx, cy - s), (cx + s * 0.6, cy - s * 0.2), (cx + s * 0.3, cy + s * 0.6), (cx, cy + s * 0.8),
                   (cx - s * 0.3, cy + s * 0.6), (cx - s * 0.6, cy - s * 0.2)], fill=col, outline=outline, width=w)
        d.line([cx, cy - s * 0.8, cx, cy + s * 0.95], fill=(20, 90, 30), width=w)
    elif i == 4:  # sand swirl
        for k in range(3):
            y = cy - s * 0.5 + k * s * 0.5
            d.arc([cx - s, y - s * 0.3, cx + s * 0.2, y + s * 0.3], 200, 340, fill=col, width=w * 2)
            d.arc([cx - s * 0.2, y - s * 0.3, cx + s, y + s * 0.3], 20, 160, fill=col, width=w * 2)
    elif i == 5:  # bolt
        pts = [(cx + s * 0.2, cy - s), (cx - s * 0.5, cy + s * 0.1), (cx - s * 0.02, cy + s * 0.1),
               (cx - s * 0.25, cy + s), (cx + s * 0.55, cy - s * 0.15), (cx + s * 0.05, cy - s * 0.15)]
        d.polygon(pts, fill=col, outline=outline, width=w)
    elif i == 6:  # wave
        for k in range(2):
            y = cy - s * 0.3 + k * s * 0.6
            d.arc([cx - s, y - s * 0.5, cx, y + s * 0.5], 180, 360, fill=col, width=w * 2)
            d.arc([cx, y - s * 0.5, cx + s, y + s * 0.5], 0, 180, fill=col, width=w * 2)


def bloom(im, thr=150, k=0.9):
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32)
    br = np.clip(a - thr, 0, None) * 2
    b = Image.fromarray(np.clip(br, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
    b = b.resize((W, H), Image.BILINEAR)
    out = np.asarray(im).astype(np.float32) + np.asarray(b).astype(np.float32) * k
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


class AnimeRenderer(R3.Renderer3D):
    def __init__(self, r, seed):
        R3.R2.Renderer.__init__(self, r)
        self.world = AnimeWorld(r, seed)
        self.cam = R3.Cam()
        self.total = self.end + int(5.5 * FPS)
        self.ang0 = np.random.default_rng(seed).uniform(0, 2 * np.pi)
        self.cap_events = [(e[0], e[2], e[3]) for e in r["events"] if e[1] == "capital"]
        self.vs = None
        for (bf, text, i) in self.banners:
            if text.startswith("FINAL WAR"):
                a, b = [NAMES.index(x) + 1 for x in text.split(": ")[1].split(" vs ")]
                self.vs = (bf, a, b)
        # drop the plain FINAL WAR banner (we show a VS cut-in instead)
        self.banners = [x for x in self.banners if not x[1].startswith("FINAL WAR")]
        self.seed = seed

    def frame(self, fi):
        t = fi / FPS
        idx = min(fi, len(self.frames) - 1)
        own = self.frames[idx]
        self.camera(fi)
        cmap = self.world.colormap(idx, t, own, self.age[idx], self.tints)
        img = self.cam.render(self.world.h, cmap)
        g = np.ones((H, 1, 1), np.float32)
        top = np.clip((420 - np.arange(H)) / 420, 0, 1) * 0.5
        bot = np.clip((np.arange(H) - 1440) / 300, 0, 1) * 0.85
        g[:, 0, 0] = 1 - np.maximum(top, bot)
        img = np.clip(img * g, 0, 255).astype(np.uint8)
        im = Image.fromarray(img)
        d = ImageDraw.Draw(im, "RGBA")
        self.front_fx(d, own, fi, t)
        self.castles(d, own, t)
        im = bloom(im)
        d = ImageDraw.Draw(im, "RGBA")
        im = self.capital_fx(im, fi, t)
        d = ImageDraw.Draw(im, "RGBA")
        self.hud(d, fi, t, own)
        im = self.vs_fx(im, fi, t)
        return np.asarray(im)

    def front_fx(self, d, own, fi, t):
        """sparks & lightning along the fronts"""
        b = np.zeros((N, N), bool)
        att = np.zeros((N, N), np.int32)
        for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            nb = np.roll(own, (dy, dx), (0, 1))
            m = (nb != own) & (nb > 0) & (own > 0)
            b |= m; att = np.where(m, nb, att)
        pts = np.argwhere(b)
        if len(pts) == 0:
            return
        rng = np.random.default_rng(fi // 2 + 1000)
        sel = pts[rng.choice(len(pts), min(90, len(pts)), replace=False)]
        for (y, x) in sel:
            X, Y = x * UP + 2, y * UP + 2
            hh = float(self.world.h[int(Y), int(X)])
            ph = rng.random()
            sx, sy, z = self.cam.project(X, Y, hh + 4 + ph * 30)
            if z <= 10 or sy > 1500:
                continue
            k = int(att[y, x])
            col = tuple(int(c) for c in NEON[k])
            r = (2.5 + 3 * rng.random()) * 900 / z
            d.ellipse([sx - r * 2.2, sy - r * 2.2, sx + r * 2.2, sy + r * 2.2], fill=col + (70,))
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255, 230))
        # lightning strikes for the storm kingdom
        stormf = [p for p in pts if att[p[0], p[1]] == 5]
        if stormf and (fi % 9) < 3:
            y, x = stormf[rng.integers(len(stormf))]
            X, Y = x * UP + 2, y * UP + 2
            hh = float(self.world.h[int(Y), int(X)])
            sx, sy, z = self.cam.project(X, Y, hh)
            if z > 10 and sy < 1500:
                pts2 = [(sx, sy)]
                cx, cy = sx, sy
                while cy > sy - 520:
                    cy -= rng.uniform(40, 80); cx += rng.normal(0, 30)
                    pts2.append((cx, cy))
                d.line(pts2, fill=(176, 92, 255, 160), width=14)
                d.line(pts2, fill=(255, 255, 255, 255), width=4)
                d.ellipse([sx - 30, sy - 12, sx + 30, sy + 12], fill=(230, 200, 255, 200))

    def capital_fx(self, im, fi, t):
        for (ef, i, conq) in self.cap_events:
            age = fi - ef
            if 0 <= age < 40:
                y, x = self.r["caps"][i - 1]
                X, Y = x * UP + 2, y * UP + 2
                sx, sy, z = self.cam.project(X, Y, float(self.world.h[int(Y), int(X)]) + 20)
                col = tuple(int(c) for c in NEON[conq if conq else i])
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                # speed lines radiating from the castle
                rng = np.random.default_rng(ef)
                if age < 24:
                    for k in range(70):
                        a = rng.uniform(0, 2 * math.pi)
                        r0 = rng.uniform(260, 420)
                        r1 = r0 + rng.uniform(300, 900)
                        wdt = rng.uniform(2, 9)
                        a2 = a + wdt / r1
                        d.polygon([(sx + math.cos(a) * r0, sy + math.sin(a) * r0),
                                   (sx + math.cos(a) * r1, sy + math.sin(a) * r1),
                                   (sx + math.cos(a2) * r1, sy + math.sin(a2) * r1)],
                                  fill=(255, 255, 255, int(200 * (1 - age / 24))))
                # shockwave rings
                for k in range(2):
                    rr = (age - k * 5) * 38
                    if rr > 0:
                        al = int(255 * max(0, 1 - rr / 900))
                        d.ellipse([sx - rr, sy - rr * 0.45, sx + rr, sy + rr * 0.45], outline=col + (al,), width=14)
                        d.ellipse([sx - rr, sy - rr * 0.45, sx + rr, sy + rr * 0.45], outline=(255, 255, 255, al), width=4)
                im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
                # flash
                if age < 4:
                    a = np.asarray(im).astype(np.float32)
                    k = 0.75 * (1 - age / 4)
                    im = Image.fromarray(np.clip(a * (1 - k) + 255 * k, 0, 255).astype(np.uint8))
                # shake
                if age < 14:
                    rng2 = np.random.default_rng(fi)
                    s = 26 * (1 - age / 14)
                    im = im.transform(im.size, Image.AFFINE, (1, 0, rng2.normal(0, s), 0, 1, rng2.normal(0, s)),
                                      fillcolor=(10, 6, 30))
                # big tilted text
                if 2 <= age < 40:
                    p = min(1, (age - 2) / 5)
                    txt = f"{NAMES[i-1]} FALLS!"
                    fnt = font(int(150 * (1.5 - 0.5 * p)))
                    tl = Image.new("RGBA", (W + 400, 400), (0, 0, 0, 0))
                    td = ImageDraw.Draw(tl)
                    tw = td.textlength(txt, font=fnt)
                    alpha = 255 if age < 32 else int(255 * (40 - age) / 8)
                    c2 = tuple(int(c) for c in NEON[i])
                    td.text(((W + 400 - tw) / 2, 80), txt, font=fnt, fill=c2 + (alpha,), stroke_width=10,
                            stroke_fill=(255, 255, 255, alpha))
                    tl = tl.rotate(8, resample=Image.BICUBIC)
                    base = im.convert("RGBA")
                    base.alpha_composite(tl, (-200, 420))
                    im = base.convert("RGB")
        return im

    def vs_fx(self, im, fi, t):
        if not self.vs:
            return im
        bf, a, b = self.vs
        age = fi - bf
        if not (0 <= age < int(2.4 * FPS)):
            return im
        p = min(1, age / 6)
        out = max(0, (age - int(2.0 * FPS)) / 12)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(150 * (1 - out))))
        slide = (1 - p) * 700 + out * 900
        ca, cb = tuple(int(c) for c in NEON[a]), tuple(int(c) for c in NEON[b])
        y0, y1 = 560, 1300
        # diagonal panels
        d.polygon([(-slide, y0), (W * 0.62 - slide, y0), (W * 0.38 - slide, y1), (-slide, y1)], fill=ca + (235,))
        d.polygon([(W * 0.62 + slide, y0), (W + slide, y0), (W + slide, y1), (W * 0.38 + slide, y1)], fill=cb + (235,))
        d.line([(W * 0.62, y0), (W * 0.38, y1)], fill=(255, 255, 255, int(255 * p * (1 - out))), width=12)
        # speed lines in panels
        rng = np.random.default_rng(fi)
        for k in range(26):
            yy = rng.uniform(y0, y1)
            d.line([(-slide, yy), (rng.uniform(80, 300) - slide, yy)], fill=(255, 255, 255, 120), width=3)
            yy = rng.uniform(y0, y1)
            d.line([(W - rng.uniform(80, 300) + slide, yy), (W + slide, yy)], fill=(255, 255, 255, 120), width=3)
        emblem(d, a, W * 0.25 - slide, 840, 150, (255, 255, 255), outline=(20, 20, 20))
        emblem(d, b, W * 0.75 + slide, 1000, 150, (255, 255, 255), outline=(20, 20, 20))
        F1 = font(78)
        for nm, x, y in [(NAMES[a - 1], W * 0.25 - slide, 1030), (NAMES[b - 1], W * 0.75 + slide, 620)]:
            tw = d.textlength(nm, font=F1)
            d.text((x - tw / 2, y), nm, font=F1, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
        FV = font(int(240 * (1.6 - 0.6 * p)))
        tw = d.textlength("VS", font=FV)
        d.text(((W - tw) / 2, 800), "VS", font=FV, fill=(255, 230, 80, int(255 * (1 - out))), stroke_width=12,
               stroke_fill=(0, 0, 0, int(255 * (1 - out))))
        FT = font(60)
        tw = d.textlength("FINAL WAR", font=FT)
        d.text(((W - tw) / 2, 470), "FINAL WAR", font=FT, fill=(255, 255, 255, int(255 * (1 - out))),
               stroke_width=5, stroke_fill=(0, 0, 0))
        base = im.convert("RGBA"); base.alpha_composite(ov)
        return base.convert("RGB")

    def hud(self, d, fi, t, own):
        super().hud(d, fi, t, own)
        # element emblems next to chips are drawn by parent as dots; add winner burst
        if fi >= self.end:
            age = fi - self.end
            w_ = self.r["winner"]
            col = tuple(int(c) for c in NEON[w_])
            for k in range(3):
                rr = (age - k * 6) * 45
                if 0 < rr < 1400:
                    al = int(220 * (1 - rr / 1400))
                    d.ellipse([W / 2 - rr, 780 - rr, W / 2 + rr, 780 + rr], outline=col + (al,), width=18)
            emblem(d, w_, W / 2, 470, 90 * min(1, age / 8), col)


def main():
    seed = int(sys.argv[1]); mode = sys.argv[2]
    r = run(seed)
    Rr = AnimeRenderer(r, seed)
    print("total", Rr.total, "winner", NAMES[r["winner"] - 1], "caps", Rr.cap_events[:3], "vs", Rr.vs, flush=True)
    if mode == "stills":
        ce = Rr.cap_events[0][0] if Rr.cap_events else Rr.intro + 400
        pick = [("kampf", Rr.intro + 330), ("hauptstadt", ce + 8), ("vs", (Rr.vs[0] + 20) if Rr.vs else Rr.end - 90),
                ("sieger", Rr.end + 25)]
        for name, fi in pick:
            # warm up camera smoothing not needed (camera is stateless)
            Image.fromarray(Rr.frame(fi)).save(f"anime_{name}.png")
            print(name, fi, flush=True)
        return
    np.save(f"meta_{seed}.npy", dict(captures=r["captures"], events=r["events"], end=Rr.end, total=Rr.total,
                                     intro=Rr.intro), allow_pickle=True)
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
