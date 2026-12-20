"""PLINKO DROP – balls fall through a peg board into SAFE / OUT bins, round after round.
usage: python3 plinko.py SEED OUT.mp4 [--headless]
"""
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

ITEMS = [("BRA", "Brazil"), ("GER", "Germany"), ("ITA", "Italy"), ("ARG", "Argentina"),
         ("FRA", "France"), ("ESP", "Spain"), ("USA", "USA"), ("JPN", "Japan"),
         ("POR", "Portugal"), ("MEX", "Mexico"), ("NED", "Netherlands"), ("KOR", "Korea")]
if os.environ.get("GAME_ITEMS"):
    import json as _j
    ITEMS = [tuple(x) for x in _j.load(open(os.environ["GAME_ITEMS"]))][:12]
SUBTITLE = os.environ.get("GAME_SUB", "")
BR = 30
SPEED1 = 1.6                      # 2026-12-20 experiment: round 1 runs 1.6x faster -> first OUT ~2.5 s instead of ~4 s (hook)
G = 2700.0
X0, X1 = 70, 1010                 # board walls
PEG_R = 11
ROWS = 9
TOP_Y, ROW_DY, COL_DX = 480, 100, 94
BIN_Y, BIN_FLOOR = 1390, 1650
NBINS = 7
BIN_W = (X1 - X0) / NBINS

PEGS = []
for r in range(ROWS):
    off = 0 if r % 2 == 0 else COL_DX / 2
    x = X0 + 40 + off
    while x < X1 - 30:
        PEGS.append((x, TOP_Y + r * ROW_DY)); x += COL_DX
PEGS = np.array(PEGS, float)


class Plinko:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        n = len(ITEMS); self.n = n
        self.p = np.zeros((n, 2)); self.v = np.zeros((n, 2))
        self.alive = [True] * n; self.state = ["wait"] * n   # wait/fall/bin/out/warp
        self.bin = [-1] * n; self.land_t = [99.0] * n; self.t = 0.0; self.round = 0
        self.events = []; self.elim = []
        self.peg_hit = np.full(len(PEGS), -9.0)
        self.phase = "intro"; self.phase_t = 0.0
        self.out_bins = set(); self.warp_from = {}
        self.winner = None
        self.new_round(first=True)

    def new_round(self, first=False):
        self.round += 1
        alive = [i for i in range(self.n) if self.alive[i]]
        k = min(NBINS - 2, 2 + (self.round - 1) // 2)
        if len(alive) == 2: k = max(k, 3)
        self.out_bins = set(self.rng.choice(NBINS, size=k, replace=False).tolist())
        order = list(alive); self.rng.shuffle(order)
        span = X1 - X0 - 160
        for j, i in enumerate(order):
            x = X0 + 80 + (j + 0.5) * span / len(order) + self.rng.uniform(-14, 14)
            self.warp_from[i] = tuple(self.p[i]) if not first else (x, 360)
            self.p[i] = (x, 360); self.v[i] = (self.rng.uniform(-60, 60), 0)
            self.state[i] = "wait"; self.bin[i] = -1; self.land_t[i] = 99
        self.order = order
        self.phase = "intro" if first else "warp"; self.phase_t = self.t
        self.events.append((self.t, "round", self.round, k))

    def step(self, dt):
        self.t += dt
        if self.phase in ("intro", "warp"):
            if self.t - self.phase_t > (0.25 if self.phase == "intro" else 0.45):
                self.phase = "drop"; self.phase_t = self.t; self.ptime = 0.0
                self.events.append((self.t, "drop", 0, 0))
            return
        if self.phase == "drop":
            for j, i in enumerate(self.order):
                if self.state[i] == "wait" and self.ptime > j * 0.06:
                    self.state[i] = "fall"
            sp = SPEED1 if self.round == 1 else 1.0
            self.ptime += dt * sp
            self.physics(dt * sp)
            if all(self.state[i] == "bin" for i in self.order):
                self.phase = "judge"; self.phase_t = self.t
            return
        if self.phase == "judge":
            if self.t - self.phase_t > 0.3:
                losers = [i for i in self.order if self.bin[i] in self.out_bins]
                if len(losers) == len(self.order):
                    first = min(self.order, key=lambda i: self.land_t[i])
                    losers = [i for i in losers if i != first]
                if not losers:
                    losers = [max(self.order, key=lambda i: self.land_t[i])]
                    self.events.append((self.t, "slowest", losers[0], 0))
                for k, i in enumerate(sorted(losers, key=lambda i: self.p[i][0])):
                    self.events.append((self.t + k * 0.22, "elim", i, 0))
                    self.elim.append((self.t + k * 0.22, i))
                    self.alive[i] = False; self.state[i] = "out"
                self.phase = "result"; self.phase_t = self.t; self.res_wait = 0.5 + 0.22 * len(losers)
            return
        if self.phase == "result":
            if self.t - self.phase_t > self.res_wait:
                if sum(self.alive) == 1:
                    self.winner = self.alive.index(True); self.phase = "done"; self.phase_t = self.t
                    self.events.append((self.t, "win", self.winner, 0))
                else:
                    self.events.append((self.t, "warp", 0, 0)); self.new_round()

    def physics(self, dt):
        for i in self.order:
            st = self.state[i]
            if st not in ("fall", "bin"): continue
            p, v = self.p[i], self.v[i]
            v[1] += G * dt; p += v * dt
            if p[0] < X0 + BR: p[0] = X0 + BR; v[0] = abs(v[0]) * 0.6
            if p[0] > X1 - BR: p[0] = X1 - BR; v[0] = -abs(v[0]) * 0.6
            if st == "fall":
              if self.ptime < 2.6:
                d = PEGS - p; dist = np.sqrt((d ** 2).sum(1))
                hit = np.where(dist < BR + PEG_R)[0]
                for h in hit:
                    nrm = -d[h] / max(dist[h], 1e-6)
                    p[:] = PEGS[h] + nrm * (BR + PEG_R)
                    vn = v @ nrm
                    if vn < 0:
                        v -= 1.55 * vn * nrm
                        v[0] += self.rng.uniform(-90, 90)
                        if self.t - self.peg_hit[h] > 0.08:
                            self.events.append((self.t, "peg", i, abs(vn)))
                        self.peg_hit[h] = self.t
              if p[1] > BIN_Y:
                b = int(np.clip((p[0] - X0) // BIN_W, 0, NBINS - 1))
                self.state[i] = "bin"; self.bin[i] = b; self.land_t[i] = self.t
                self.events.append((self.t, "land", i, b))
            if self.state[i] == "bin":
                b = self.bin[i]
                lo, hi = X0 + b * BIN_W + BR + 4, X0 + (b + 1) * BIN_W - BR - 4
                if p[0] < lo: p[0] = lo; v[0] = abs(v[0]) * 0.4
                if p[0] > hi: p[0] = hi; v[0] = -abs(v[0]) * 0.4
                if p[1] > BIN_FLOOR - BR: p[1] = BIN_FLOOR - BR; v[1] = -abs(v[1]) * 0.3; v[0] *= 0.8
        # ball-ball
        idx = [i for i in self.order if self.state[i] in ("fall", "bin")]
        for a in range(len(idx)):
            for b in range(a + 1, len(idx)):
                i, j = idx[a], idx[b]
                d = self.p[j] - self.p[i]; dist = math.hypot(*d)
                if 1e-6 < dist < 2 * BR:
                    nrm = d / dist; ov = 2 * BR - dist
                    self.p[i] -= nrm * ov / 2; self.p[j] += nrm * ov / 2
                    rel = (self.v[i] - self.v[j]) @ nrm
                    if rel > 0: self.v[i] -= rel * nrm; self.v[j] += rel * nrm


def run_headless(seed, maxt=60):
    s = Plinko(seed)
    while s.phase != "done" and s.t < maxt:
        for _ in range(4): s.step(1 / FPS / 4)
    return s.t, [e[0] for e in s.elim], s.winner


# ------------------------------------------------------------------ render
BIN_SAFE = (60, 220, 130); BIN_OUT = (255, 60, 80)


def make_bg():
    bg = gradient_bg((20, 10, 50), (8, 4, 22), glow=(60, 30, 110), glow_xy=(540, 1000), glow_r=900, stars=True, seed=5)
    d = ImageDraw.Draw(bg, "RGBA")
    d.rounded_rectangle([X0 - 18, TOP_Y - 130, X1 + 18, BIN_FLOOR + 22], radius=36, fill=(255, 255, 255, 14), outline=(150, 120, 255, 160), width=5)
    return bg


def render(seed, out):
    s = Plinko(seed); fx = FX(seed)
    BG = make_bg(); wr = Writer("/tmp/plinko_v.mp4")
    seen = 0; tick = []; wt = None
    cols = {i: (255, 210, 80) for i in range(s.n)}
    peg_glow = glow_circle(34, (255, 220, 120))
    while True:
        t = wr.n / FPS
        if s.phase != "done":
            for _ in range(4): s.step(1 / FPS / 4)
        elif wt is None:
            wt = t
        if wt is not None and t - wt > 3.8: break
        fx.update(1 / FPS)
        for e in s.events[seen:]:
            et, kind, i, x = e
            if kind == "peg" and x > 500: fx.sparks(s.p[i][0], s.p[i][1], (255, 230, 150), n=5, spd=250, size=4)
            if kind == "round": fx.pop(f"ROUND {i}", W // 2, 800, et, (255, 255, 255), 90)
            if kind == "slowest": fx.pop("ALL SAFE – SLOWEST IS OUT!", W // 2, 1420, et, (255, 200, 80), 46)
        seen = len(s.events)
        for (et, i) in s.elim:
            if et <= t and not getattr(fx, f"done{i}", False):
                setattr(fx, f"done{i}", True)
                fx.explode(s.p[i][0], s.p[i][1], [BIN_OUT, (255, 200, 80)], t)
                fx.pop("OUT!", s.p[i][0], s.p[i][1] - 70, t, BIN_OUT, 64)
                tick.insert(0, (t, ITEMS[i][1]))
        im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
        # bins
        judge = s.phase in ("judge", "result", "done")
        for b in range(NBINS):
            x0 = X0 + b * BIN_W; col = BIN_OUT if b in s.out_bins else BIN_SAFE
            pulse = 0.5 + 0.5 * math.sin(t * 8) if judge and b in s.out_bins else 0.35
            d.rectangle([x0 + 3, BIN_Y + 10, x0 + BIN_W - 3, BIN_FLOOR + 18], fill=col + (int(60 + 80 * pulse),))
            d.line([x0, BIN_Y - 20, x0, BIN_FLOOR + 18], fill=(255, 255, 255, 200), width=6)
            text_c(d, (x0 + BIN_W / 2, BIN_FLOOR - 40), "OUT" if b in s.out_bins else "SAFE", 30, fill=col, sw=4)
        d.line([X1, BIN_Y - 20, X1, BIN_FLOOR + 18], fill=(255, 255, 255, 200), width=6)
        # pegs
        for k, (px, py) in enumerate(PEGS):
            age = t - s.peg_hit[k] if s.phase != "done" else 9
            if age < 0.3:
                im.paste(peg_glow, (int(px - 34), int(py - 34)), peg_glow)
            c = (255, 230, 140) if age < 0.15 else (200, 190, 255)
            d.ellipse([px - PEG_R, py - PEG_R, px + PEG_R, py + PEG_R], fill=c, outline=(90, 70, 180), width=2)
        # balls
        for i in range(s.n):
            if s.state[i] in ("fall", "bin"): fx.trail(i, *s.p[i], maxlen=8)
            else: fx.trails.pop(i, None)
        fx.draw_trails(d, cols, BR)
        for i in range(s.n):
            st = s.state[i]
            if st == "out":
                et_ = dict((j, e) for (e, j) in s.elim).get(i, 0)
                if t >= et_: continue
            x, y = s.p[i]
            if s.phase == "warp" and i in s.warp_from:
                a = max(0.0, min(1, (t - s.phase_t) / 0.5)); fx_ = s.warp_from[i]
                x = fx_[0] + (x - fx_[0]) * a; y = fx_[1] + (y - fx_[1]) * (a ** 0.6)
            ang = -s.p[i][0] * 0.8 if st in ("fall", "bin") else 0
            paste_c(im, sprite(ITEMS[i][0], BR), x, y, ang)
            d.text((x, y + BR + 15), ITEMS[i][1].upper(), font=font(23), fill="white", anchor="mm", stroke_width=3, stroke_fill=(30, 15, 60))
        fx.draw(im, d, t)
        hud(d, "WHO WINS?", "PLINKO DROP" + SUBTITLE, sum(s.alive), s.n, t, hook="FIND YOUR COUNTRY")
        if wt is None: ticker(d, tick, t)
        if wt is not None:
            winner_screen(im, t, wt, ITEMS[s.winner][0], ITEMS[s.winner][1])
        wr.add(im, fx.offset(t))
    wr.close()
    au = Audio(wr.n / FPS, "cancan")
    for (et, kind, i, x) in s.events:
        if kind == "peg": au.note(et, gap=0.07)
        elif kind == "land": au.drum(et)
        elif kind == "elim": au.boom(et)
        elif kind == "warp": au.whoosh(et, up=True)
        elif kind == "round": au.tick(et, 1200, 0.1)
        elif kind == "win": au.fanfare(et)
    au.save("/tmp/plinko_a.wav"); mux("/tmp/plinko_v.mp4", "/tmp/plinko_a.wav", out)
    print("done", round(wr.n / FPS, 1), "s, winner", ITEMS[s.winner][1], "rounds", s.round)


if __name__ == "__main__":
    seed = int(sys.argv[1])
    if "--headless" in sys.argv: print(run_headless(seed))
    else: render(seed, sys.argv[2])
