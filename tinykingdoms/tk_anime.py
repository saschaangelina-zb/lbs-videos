"""Tiny Kingdoms – element/anime edition with camera direction, hook, league card and loop.
Usage: tk_anime.py SEED [--league league.json] [--stills] [--out out.mp4]
"""
import sys, os, json, math, argparse, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import render_anime as RA                       # sets neon palette globals
import render3d as R3
from render_anime import AnimeWorld, emblem, bloom, NEON
from render3d import W, H, M, UP, font, smoothstep
from sim import run, NAMES, K, N, FPS

TEASER = 30
WIN_F, LEAGUE_F, LOOP_F = 60, 78, 12
MAIN_TARGET = 29 * FPS
TEXT = {"golden": "GOLDEN AGE FOR {a}", "plague": "PLAGUE HITS {a}", "rebellion": "REBELLION IN {a}",
        "fall": "{a} IS DESTROYED"}


def col(i, a=255):
    return tuple(int(c) for c in NEON[i]) + (a,)


class Game:
    def __init__(self, seed, league):
        self.seed = seed
        r = run(seed)
        self.r = r
        self.world = AnimeWorld(r, seed)
        self.cam = R3.Cam()
        fr = r["frames"]
        self.frames = fr
        land = r["land"].sum()
        self.shares = [np.bincount(f.ravel(), minlength=K + 1) / land for f in fr]
        self.age = []
        age = np.full((N, N), 99, np.int16); prev = fr[0]
        for f in fr:
            age = np.where(f != prev, 0, np.minimum(age + 1, 99)); self.age.append(age.copy()); prev = f
        self.end = min(r["end_frame"], len(fr) - 1)
        intro = int(2.5 * FPS)
        # VS moment: first sim frame with two kingdoms left
        self.vs_sim, self.duel = None, None
        for i in range(intro, self.end):
            al = np.where(self.shares[i][1:] > 0)[0] + 1
            if len(al) == 2:
                self.vs_sim = i
                self.duel = tuple(sorted(al, key=lambda k: -self.shares[i][k]))
                break
        # tints
        self.tints = []
        for ev in r["events"]:
            if ev[1] in ("golden", "plague"):
                self.tints.append((ev[0], ev[0] + 5 * FPS, ev[2], 1.25 if ev[1] == "golden" else 0.55))
        # ---- time mapping (video main frame -> sim frame)
        slow_vs, slow_end = 25, 18
        normal = (self.end - intro) - (slow_vs if self.vs_sim else 0) - slow_end
        slow_frames = (slow_vs / 0.35 if self.vs_sim else 0) + slow_end / 0.5
        S = normal / max(200, MAIN_TARGET - slow_frames)
        sim = float(intro); m = []
        while sim < self.end:
            m.append(int(sim))
            if self.vs_sim and self.vs_sim <= sim < self.vs_sim + slow_vs:
                sim += 0.35
            elif sim >= self.end - slow_end:
                sim += 0.5
            else:
                sim += S
        m.append(self.end)
        self.simmap = m
        self.main0 = TEASER
        self.main1 = TEASER + len(m)              # first frame after main
        self.win0 = self.main1
        self.league0 = self.win0 + WIN_F
        self.loop0 = self.league0 + LEAGUE_F
        self.total = self.loop0 + LOOP_F

        def vf_of(sf):
            j = int(np.searchsorted(np.array(m), sf))
            return self.main0 + min(j, len(m) - 1)
        self.vf_of = vf_of
        self.cap_events = [(vf_of(e[0]), e[2], e[3]) for e in r["events"] if e[1] == "capital"]
        self.banners = []
        for e in r["events"]:
            if e[1] in TEXT and e[1] != "capital":
                self.banners.append((vf_of(e[0]), TEXT[e[1]].format(a=NAMES[e[2] - 1]), e[2]))
        self.vs_vf = vf_of(self.vs_sim) if self.vs_sim else None
        # league
        self.league = league
        wins = dict(league.get("wins", {}))
        for n_ in NAMES:
            wins.setdefault(n_, 0)
        wname = NAMES[r["winner"] - 1]
        wins[wname] += 1
        last = list(league.get("last", [])) + [wname]
        streak = 0
        for x in reversed(last):
            if x == wname: streak += 1
            else: break
        self.league_after = dict(season=league.get("season", 1), game=league.get("game", 0) + 1,
                                 wins=wins, last=last[-20:])
        self.streak = streak
        self.camera_path()

    # ---------------- camera direction
    def hotspot(self, sf):
        a = self.frames[max(0, sf - 25)]; b = self.frames[sf]
        ch = ndimage.gaussian_filter((a != b).astype(float), 6)
        if ch.max() <= 0:
            return M / 2, M / 2
        y, x = np.unravel_index(ch.argmax(), ch.shape)
        return x * UP + 2, y * UP + 2

    def duel_point(self):
        own = self.frames[self.vs_sim]
        a, b = self.duel
        bm = np.zeros((N, N), bool)
        for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            nb = np.roll(own, (dy, dx), (0, 1))
            bm |= ((own == a) & (nb == b))
        pts = np.argwhere(bm)
        if len(pts) == 0:
            return M / 2, M / 2
        y, x = pts.mean(0)
        return x * UP + 2, y * UP + 2

    def shot_target(self, fi):
        t = fi / FPS
        ang = self.ang0 + 0.07 * t
        over = (ang, 960, 530, 150, M / 2, M / 2)
        if fi < self.main0:
            return None
        if fi >= self.win0:
            return (ang, 1010, 560, 150, M / 2, M / 2)
        # final duel
        if self.vs_vf and fi >= self.vs_vf:
            k = min(1, (fi - self.vs_vf) / (self.win0 - self.vs_vf + 1))
            dx, dy = self.duel_xy
            return (ang, 640 - 150 * k, 230, 440, dx, dy)
        # capital falls
        for (vf, i, conq) in self.cap_events:
            if vf - 15 <= fi < vf + 50:
                y, x = self.r["caps"][i - 1]
                return (ang, 480, 300, 70, x * UP + 2, y * UP + 2)
        # rotation of shots every 4 s
        j = (fi - self.main0) // 120
        kind = ["over", "front", "over", "top"][j % 4]
        if kind == "over":
            return over
        if kind == "top":
            return (ang, 760, 820, -560, M / 2, M / 2)
        if j not in self._hot:
            sf = self.simmap[min(len(self.simmap) - 1, (fi - self.main0) + 10)]
            self._hot[j] = self.hotspot(sf)
        hx, hy = self._hot[j]
        return (ang, 620, 380, 85, hx, hy)

    def camera_path(self):
        self.ang0 = np.random.default_rng(self.seed).uniform(0, 2 * np.pi)
        self._hot = {}
        self.duel_xy = self.duel_point() if self.vs_sim else (M / 2, M / 2)
        path = [None] * self.total
        p = np.array(self.shot_target(self.main0), float)
        for fi in range(self.main0, self.loop0 + LOOP_F):
            tg = self.shot_target(min(fi, self.loop0 - 1))
            tg = np.array(tg, float)
            p = p + (tg - p) * 0.13
            p[0] = tg[0]                                  # orbit angle follows directly
            p[4] = min(max(p[4], 140), M - 140); p[5] = min(max(p[5], 140), M - 140)
            path[fi] = p.copy()
        self.path = path
        self.shot_changes = [fi for fi in range(self.main0 + 1, self.win0)
                             if np.abs(np.array(self.shot_target(fi)[1:4]) - np.array(self.shot_target(fi - 1)[1:4])).max() > 50]

    # ---------------- rendering
    def sim_idx(self, fi):
        if fi < self.main0:
            return self.vs_sim + 8 if self.vs_sim else self.end - 30
        if fi < self.main1:
            return self.simmap[fi - self.main0]
        return self.end

    def scene(self, fi, cam_fi=None, effects=True):
        cam_fi = fi if cam_fi is None else cam_fi
        idx = self.sim_idx(fi)
        own = self.frames[idx]
        t = fi / FPS
        p = self.path[cam_fi]
        self.cam.set(p[0], p[1], p[2], p[4], p[5], hor=p[3])
        cmap = self.world.colormap(idx, t, own, self.age[idx], self.tints)
        img = self.cam.render(self.world.h, cmap)
        g = np.ones((H, 1, 1), np.float32)
        top = np.clip((420 - np.arange(H)) / 420, 0, 1) * 0.5
        bot = np.clip((np.arange(H) - 1440) / 300, 0, 1) * 0.85
        g[:, 0, 0] = 1 - np.maximum(top, bot)
        im = Image.fromarray(np.clip(img * g, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im, "RGBA")
        if effects and fi < self.win0:
            RA.AnimeRenderer.front_fx(self, d, own, fi, t)
        if fi < self.win0:
            R3.Renderer3D.castles(self, d, own, t)
        return bloom(im), own, idx

    def frame(self, fi):
        if fi < self.main0:
            return self.teaser(fi)
        if fi >= self.loop0:
            k = (fi - self.loop0 + 1) / LOOP_F
            a = np.asarray(self.frame_core(self.loop0 - 1)).astype(np.float32)
            b = np.asarray(self.teaser(0)).astype(np.float32)
            return Image.fromarray((a * (1 - k) + b * k).astype(np.uint8))
        return self.frame_core(fi)

    def frame_core(self, fi):
        im, own, idx = self.scene(fi)
        t = fi / FPS
        im = self.capital_fx(im, fi)
        d = ImageDraw.Draw(im, "RGBA")
        self.hud(d, fi, idx)
        if fi < self.main0 + 75:
            im = self.hook(im, fi - self.main0)
        im = self.vs_fx(im, fi)
        if fi >= self.win0:
            im = self.win_card(im, fi)
        return im

    # ---- teaser: flash-forward of the final duel
    def teaser(self, fi):
        if not hasattr(self, "_teaser"):
            vf = self.main0 + 45   # start of the game, all 6 kingdoms + "pick your element" (no spoiler)
            im = self.frame_core(vf)
            self._teaser = im
        im = self._teaser
        z = 1.10 - 0.10 * min(1, fi / 20)
        if z > 1.001:
            w2, h2 = int(W / z), int(H / z)
            im = im.crop(((W - w2) // 2, (H - h2) // 2, (W + w2) // 2, (H + h2) // 2)).resize((W, H))
        else:
            im = im.copy()
        d = ImageDraw.Draw(im, "RGBA")
        d.rectangle([0, 1340, W, 1560], fill=(0, 0, 0, 170))
        f = font(130)
        s = "WHO WINS?"
        d.text(((W - d.textlength(s, font=f)) / 2, 1360), s, font=f, fill=(255, 255, 255), stroke_width=8,
               stroke_fill=(0, 0, 0))
        if fi >= TEASER - 3:   # white flash into the start
            a = np.asarray(im).astype(np.float32)
            k = (fi - (TEASER - 4)) / 4
            im = Image.fromarray(np.clip(a * (1 - k) + 255 * k, 0, 255).astype(np.uint8))
        return im

    def hook(self, im, age):
        a = 1.0 if age < 60 else max(0, 1 - (age - 60) / 15)
        if a <= 0:
            return im
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        pop = min(1, age / 6)
        d.rounded_rectangle([60, 540, W - 60, 1110], 40, fill=(8, 6, 24, int(200 * a)))
        f = font(int(84 * (1.3 - 0.3 * pop)))
        s = "PICK YOUR ELEMENT"
        d.text(((W - d.textlength(s, font=f)) / 2, 575), s, font=f, fill=(255, 255, 255, int(255 * a)),
               stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))
        fs = font(40)
        for j in range(K):
            i = j + 1
            cx = W / 2 + ((j % 3) - 1) * 300
            cy = 770 + (j // 3) * 190
            appear = min(1, max(0, (age - 4 - j * 3) / 5))
            if appear <= 0:
                continue
            s_ = 55 * appear
            d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=col(i, int(70 * a)))
            emblem(d, i, cx, cy - 10, s_, col(i, int(255 * a)), outline=(255, 255, 255))
            nm = NAMES[i - 1]
            d.text((cx - d.textlength(nm, font=fs) / 2, cy + 52), nm, font=fs, fill=col(i, int(255 * a)),
                   stroke_width=3, stroke_fill=(0, 0, 0, int(255 * a)))
        if age > 25:
            s2 = "NOW."
            f2 = font(70)
            d.text(((W - d.textlength(s2, font=f2)) / 2, 1130), s2, font=f2, fill=(255, 220, 90, int(255 * a)),
                   stroke_width=5, stroke_fill=(0, 0, 0, int(255 * a)))
        base = im.convert("RGBA"); base.alpha_composite(ov)
        return base.convert("RGB")

    def capital_fx(self, im, fi):
        if self.vs_vf and self.vs_vf - 2 <= fi < self.vs_vf + 72:
            return im
        for (vf, i, conq) in self.cap_events:
            age = fi - vf
            if 0 <= age < 40:
                y, x = self.r["caps"][i - 1]
                X, Y = x * UP + 2, y * UP + 2
                sx, sy, z = self.cam.project(X, Y, float(self.world.h[int(Y), int(X)]) + 20)
                c = col(conq if conq else i)[:3]
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                rng = np.random.default_rng(vf)
                if age < 24:
                    for k in range(70):
                        a = rng.uniform(0, 2 * math.pi); r0 = rng.uniform(260, 420)
                        r1 = r0 + rng.uniform(300, 900); a2 = a + rng.uniform(2, 9) / r1
                        d.polygon([(sx + math.cos(a) * r0, sy + math.sin(a) * r0),
                                   (sx + math.cos(a) * r1, sy + math.sin(a) * r1),
                                   (sx + math.cos(a2) * r1, sy + math.sin(a2) * r1)],
                                  fill=(255, 255, 255, int(200 * (1 - age / 24))))
                for k in range(2):
                    rr = (age - k * 5) * 38
                    if rr > 0:
                        al = int(255 * max(0, 1 - rr / 900))
                        d.ellipse([sx - rr, sy - rr * 0.45, sx + rr, sy + rr * 0.45], outline=c + (al,), width=14)
                        d.ellipse([sx - rr, sy - rr * 0.45, sx + rr, sy + rr * 0.45], outline=(255, 255, 255, al), width=4)
                im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
                if age < 4:
                    a = np.asarray(im).astype(np.float32); k = 0.75 * (1 - age / 4)
                    im = Image.fromarray(np.clip(a * (1 - k) + 255 * k, 0, 255).astype(np.uint8))
                if age < 14:
                    rng2 = np.random.default_rng(fi); s = 26 * (1 - age / 14)
                    im = im.transform(im.size, Image.AFFINE, (1, 0, rng2.normal(0, s), 0, 1, rng2.normal(0, s)),
                                      fillcolor=(10, 6, 30))
                if 2 <= age < 40:
                    p = min(1, (age - 2) / 5)
                    txt = f"{NAMES[i-1]} FALLS!"
                    fnt = font(int(140 * (1.5 - 0.5 * p)))
                    tl = Image.new("RGBA", (W + 400, 400), (0, 0, 0, 0))
                    td = ImageDraw.Draw(tl)
                    tw = td.textlength(txt, font=fnt)
                    alpha = 255 if age < 32 else int(255 * (40 - age) / 8)
                    td.text(((W + 400 - tw) / 2, 80), txt, font=fnt, fill=col(i, alpha), stroke_width=10,
                            stroke_fill=(255, 255, 255, alpha))
                    tl = tl.rotate(8, resample=Image.BICUBIC)
                    base = im.convert("RGBA"); base.alpha_composite(tl, (-200, 420)); im = base.convert("RGB")
        return im

    def vs_fx(self, im, fi):
        if not self.vs_vf:
            return im
        age = fi - self.vs_vf
        dur = 72
        if not (0 <= age < dur):
            return im
        a, b = self.duel
        p = min(1, age / 6)
        out = max(0, (age - (dur - 12)) / 12)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(140 * (1 - out))))
        slide = (1 - p) * 700 + out * 900
        y0, y1 = 560, 1300
        d.polygon([(-slide, y0), (W * 0.62 - slide, y0), (W * 0.38 - slide, y1), (-slide, y1)], fill=col(a, 235))
        d.polygon([(W * 0.62 + slide, y0), (W + slide, y0), (W + slide, y1), (W * 0.38 + slide, y1)], fill=col(b, 235))
        d.line([(W * 0.62, y0), (W * 0.38, y1)], fill=(255, 255, 255, int(255 * p * (1 - out))), width=12)
        rng = np.random.default_rng(fi)
        for k in range(26):
            yy = rng.uniform(y0, y1)
            d.line([(-slide, yy), (rng.uniform(80, 300) - slide, yy)], fill=(255, 255, 255, 120), width=3)
            yy = rng.uniform(y0, y1)
            d.line([(W - rng.uniform(80, 300) + slide, yy), (W + slide, yy)], fill=(255, 255, 255, 120), width=3)
        emblem(d, a, W * 0.25 - slide, 840, 150, (255, 255, 255), outline=(20, 20, 20))
        emblem(d, b, W * 0.75 + slide, 1000, 150, (255, 255, 255), outline=(20, 20, 20))
        F1 = font(78)
        sh = self.shares[self.sim_idx(fi)]
        for k_, x, y in [(a, W * 0.25 - slide, 1030), (b, W * 0.75 + slide, 610)]:
            nm = f"{NAMES[k_-1]}"
            tw = d.textlength(nm, font=F1)
            d.text((x - tw / 2, y), nm, font=F1, fill=(255, 255, 255), stroke_width=6, stroke_fill=(0, 0, 0))
            pc = f"{round(sh[k_]*100)}%"
            F2 = font(54)
            d.text((x - d.textlength(pc, font=F2) / 2, y + 95 if k_ == a else y - 70), pc, font=F2,
                   fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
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

    def hud(self, d, fi, idx):
        sh = self.shares[idx]
        def ctext(y, s, f, fill=(255, 255, 255, 255), stroke=0):
            w = d.textlength(s, font=f)
            d.text(((W - w) / 2, y), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        g = self.league_after["game"]; s_ = self.league_after["season"]
        ctext(84, "WHO RULES THE ISLAND?", font(66), stroke=3)
        ctext(172, f"SEASON {s_}  ·  GAME {g}", font(40), (255, 220, 120, 255), stroke=2)
        for (bf, text, i) in self.banners:
            if bf <= fi < bf + 60 and fi < self.win0 and not (self.vs_vf and self.vs_vf <= fi < self.vs_vf + 72):
                k = min(1, (fi - bf) / 5)
                c = col(i)[:3]
                F = font(46)
                w = d.textlength(text, font=F)
                x0 = (W - w) / 2 - 30; y0 = 250 + (1 - k) * 20
                d.rounded_rectangle([x0, y0, x0 + w + 60, y0 + 76], 38, fill=(0, 0, 0, int(200 * k)),
                                    outline=c + (int(255 * k),), width=4)
                d.text((x0 + 30, y0 + 10), text, font=F, fill=c + (int(255 * k),))
        if fi >= self.win0:
            return
        bx, by, bw, bh = 70, 1560, W - 140, 32
        d.rounded_rectangle([bx, by, bx + bw, by + bh], 16, fill=(40, 52, 74, 255))
        x = bx
        for i in range(1, K + 1):
            w = sh[i] * bw
            if w > 0.5:
                d.rectangle([x, by, x + w, by + bh], fill=col(i)); x += w
        order = sorted(range(1, K + 1), key=lambda i: -sh[i])
        F = font(36)
        for j, i in enumerate(order):
            cx = bx + (j % 3) * (bw / 3); cy = 1620 + (j // 3) * 62
            dead = sh[i] == 0
            c = (110, 118, 135, 255) if dead else col(i)
            emblem(d, i, cx + 14, cy + 22, 16, c, outline=(255, 255, 255) if not dead else (90, 90, 100))
            label = NAMES[i - 1] if dead else f"{NAMES[i-1]} {round(sh[i]*100)}%"
            d.text((cx + 40, cy), label, font=F, fill=c, stroke_width=3, stroke_fill=(0, 0, 0, 220))
            if dead:
                lw = d.textlength(label, font=F)
                d.line([cx + 40, cy + 26, cx + 40 + lw, cy + 26], fill=c, width=4)

    def win_card(self, im, fi):
        age = fi - self.win0
        w_ = self.r["winner"]
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        c = col(w_)[:3]
        if fi < self.league0:
            k = min(1, age / 10)
            for j in range(3):
                rr = (age - j * 6) * 45
                if 0 < rr < 1400:
                    al = int(220 * (1 - rr / 1400))
                    d.ellipse([W / 2 - rr, 820 - rr, W / 2 + rr, 820 + rr], outline=c + (al,), width=18)
            d.rectangle([0, 600, W, 1060], fill=(0, 0, 0, int(170 * k)))
            emblem(d, w_, W / 2, 470, 95 * k, c + (255,))
            f = font(int(170 * (1.3 - 0.3 * k)))
            s = NAMES[w_ - 1]
            d.text(((W - d.textlength(s, font=f)) / 2, 640), s, font=f, fill=c + (int(255 * k),), stroke_width=6,
                   stroke_fill=(255, 255, 255, int(255 * k)))
            s2 = "RULES THE ISLAND"
            f2 = font(66)
            d.text(((W - d.textlength(s2, font=f2)) / 2, 880), s2, font=f2, fill=(255, 255, 255, int(255 * k)))
            if age < 4:
                d.rectangle([0, 0, W, H], fill=(255, 255, 255, int(200 * (1 - age / 4))))
        else:
            self.league_card(d, fi - self.league0)
        base = im.convert("RGBA"); base.alpha_composite(ov)
        return base.convert("RGB")

    def league_card(self, d, age):
        L = self.league_after
        k = min(1, age / 8)
        d.rectangle([0, 0, W, H], fill=(8, 6, 24, int(225 * k)))
        f = font(64)
        s = f"SEASON {L['season']} STANDINGS"
        d.text(((W - d.textlength(s, font=f)) / 2, 330), s, font=f, fill=(255, 255, 255, int(255 * k)))
        f3 = font(40)
        s3 = f"AFTER GAME {L['game']}"
        d.text(((W - d.textlength(s3, font=f3)) / 2, 415), s3, font=f3, fill=(255, 220, 120, int(255 * k)))
        rows = sorted(range(1, K + 1), key=lambda i: (-L["wins"][NAMES[i - 1]], i))
        wname = NAMES[self.r["winner"] - 1]
        maxw = max(1, max(L["wins"].values()))
        F = font(54)
        for j, i in enumerate(rows):
            appear = min(1, max(0, (age - 4 - j * 3) / 6))
            if appear <= 0:
                continue
            y = 520 + j * 135
            x0 = 90 - (1 - appear) * 300
            c = col(i, int(255 * appear))
            hl = NAMES[i - 1] == wname
            if hl:
                d.rounded_rectangle([60, y - 18, W - 60, y + 102], 30, fill=col(i, int(70 * appear)),
                                    outline=col(i, int(255 * appear)), width=5)
            emblem(d, i, x0 + 40, y + 42, 36, c, outline=(255, 255, 255))
            d.text((x0 + 105, y + 10), NAMES[i - 1], font=F, fill=c)
            wins = L["wins"][NAMES[i - 1]]
            bw = 330 * wins / maxw
            d.rounded_rectangle([520, y + 26, 520 + max(bw, 6), y + 62], 14, fill=c)
            ws = f"{wins}"
            d.text((W - 110 - d.textlength(ws, font=F), y + 10), ws, font=F, fill=(255, 255, 255, int(255 * appear)))
            if hl and age > 26:
                d.text((W - 220, y + 10), "+1", font=F, fill=(255, 230, 90, int(255 * min(1, (age - 26) / 6))))
        f4 = font(46)
        if self.streak >= 2:
            s4 = f"{wname}: {self.streak} WINS IN A ROW!"
        else:
            s4 = f"FOLLOW FOR GAME {L['game'] + 1}"
        if age > 30:
            a = int(255 * min(1, (age - 30) / 8))
            d.text(((W - d.textlength(s4, font=f4)) / 2, 1360), s4, font=f4, fill=(255, 255, 255, a),
                   stroke_width=3, stroke_fill=(0, 0, 0, a))

    def meta(self):
        caps = self.r["captures"]
        per = []
        for fi in range(self.total):
            if self.main0 < fi < self.main1:
                a, b = self.simmap[fi - self.main0 - 1], self.simmap[fi - self.main0]
                per.append(int(sum(caps[a:b + 1])))
            else:
                per.append(0)
        return dict(total=self.total, teaser=TEASER, main0=self.main0, win0=self.win0, league0=self.league0,
                    loop0=self.loop0, vs=self.vs_vf, caps=[c[0] for c in self.cap_events],
                    falls=[b[0] for b in self.banners if "DESTROYED" in b[1]],
                    banners=[b[0] for b in self.banners], shots=self.shot_changes, captures=per,
                    winner=int(self.r["winner"]), duel=[int(x) for x in self.duel] if self.duel else None)


def render_chunk(args):
    seed, league, f0, f1, path = args
    g = Game(seed, league)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                          f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "17", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(np.asarray(g.frame(fi)).tobytes())
    p.stdin.close()
    return p.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("seed", type=int)
    ap.add_argument("--league", default="")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    league = json.load(open(a.league)) if a.league and os.path.exists(a.league) else {"season": 1, "game": 0, "wins": {}, "last": []}
    g = Game(a.seed, league)
    print("total", g.total, "sec", round(g.total / FPS, 1), "winner", NAMES[g.r["winner"] - 1], "vs", g.vs_vf,
          "caps", g.cap_events, "duel", g.duel, flush=True)
    if a.stills:
        pick = {"teaser": 5, "hook": g.main0 + 40, "front": g.main0 + 150, "top": g.main0 + 400,
                "cap": (g.cap_events[0][0] + 8) if g.cap_events else g.main0 + 300,
                "vs": (g.vs_vf or g.win0 - 60) + 20, "duell": (g.vs_vf or g.win0 - 60) + 90,
                "win": g.win0 + 25, "liga": g.league0 + 45, "loop": g.total - 4}
        for k, fi in pick.items():
            g.frame(fi).save(f"st_{k}.png")
        return
    json.dump(g.meta(), open(f"tka_meta_{a.seed}.json", "w"))
    json.dump(g.league_after, open(f"league_after_{a.seed}.json", "w"))
    out = a.out or f"tka_video_{a.seed}.mp4"
    half = g.total // 2
    parts = [f"tka_part_{a.seed}_{i}.mp4" for i in range(2)]
    with Pool(2) as pool:
        rc = pool.map(render_chunk, [(a.seed, league, 0, half, parts[0]), (a.seed, league, half, g.total, parts[1])])
    if any(rc):
        print("render failed", rc); sys.exit(1)
    with open(f"tka_concat_{a.seed}.txt", "w") as f:
        for p_ in parts:
            f.write(f"file '{os.path.abspath(p_)}'\n")
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    f"tka_concat_{a.seed}.txt", "-c", "copy", tmp], check=True)
    os.rename(tmp, out)
    print("done", out, flush=True)


if __name__ == "__main__":
    main()
