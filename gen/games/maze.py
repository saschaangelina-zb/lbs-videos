"""MAZE RACE – balls race through a neon maze while a lava monster eats the last one.
usage: python3 maze.py SEED OUT.mp4 [--headless]
"""
import math, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

ITEMS = [("BRA", "Brazil"), ("GER", "Germany"), ("ITA", "Italy"), ("ARG", "Argentina"), ("FRA", "France"),
         ("ESP", "Spain"), ("USA", "USA"), ("JPN", "Japan"), ("MEX", "Mexico"), ("POR", "Portugal")]
COLS, ROWS, CS = 9, 11, 112
MX0 = (W - COLS * CS) // 2
MY0 = 400
if os.environ.get("GAME_ITEMS"):
    import json as _j
    ITEMS = [tuple(x) for x in _j.load(open(os.environ["GAME_ITEMS"]))][:10]
SUBTITLE = os.environ.get("GAME_SUB", "")
BR = 27
FIRST_EAT, EAT_GAP = 1.7, 2.25
DUR_TARGET = FIRST_EAT + EAT_GAP * (len(ITEMS) - 2)


def cell_xy(c):
    r, k = c
    return MX0 + (k + 0.5) * CS, MY0 + (r + 0.5) * CS


class Maze:
    def __init__(self, seed):
        rng = self.rng = np.random.default_rng(seed)
        self.open = {}  # frozenset pair -> True
        seen = {(0, 0)}; stack = [(0, 0)]
        while stack:
            r, k = stack[-1]
            nb = [(r + dr, k + dk) for dr, dk in ((1, 0), (-1, 0), (0, 1), (0, -1))
                  if 0 <= r + dr < ROWS and 0 <= k + dk < COLS and (r + dr, k + dk) not in seen]
            if not nb: stack.pop(); continue
            n = nb[rng.integers(len(nb))]
            self.open[frozenset(((r, k), n))] = True; seen.add(n); stack.append(n)
        # a few loops so there are alternative routes
        for _ in range(6):
            r, k = int(rng.integers(ROWS - 1)), int(rng.integers(COLS - 1))
            n = (r + 1, k) if rng.random() < .5 else (r, k + 1)
            self.open[frozenset(((r, k), n))] = True
        self.start, self.exit = (0, COLS // 2), (ROWS - 1, COLS // 2)
        self.main = self.bfs(self.start, self.exit)
        self.idx = {c: i for i, c in enumerate(self.main)}

    def nbrs(self, c):
        r, k = c
        return [n for n in ((r + 1, k), (r - 1, k), (r, k + 1), (r, k - 1)) if frozenset((c, n)) in self.open]

    def bfs(self, a, b):
        prev = {a: None}; q = [a]
        while q:
            c = q.pop(0)
            if c == b: break
            for n in self.nbrs(c):
                if n not in prev: prev[n] = c; q.append(n)
        p = [b]
        while prev[p[-1]] is not None: p.append(prev[p[-1]])
        return p[::-1]

    def route(self, rng, detour_p):
        """cells + main-path index tags; random detours into dead ends."""
        cells, tags = [], []
        for i, c in enumerate(self.main):
            cells.append(c); tags.append(i)
            side = [n for n in self.nbrs(c) if n not in self.idx]
            if side and rng.random() < detour_p and 0 < i < len(self.main) - 3:
                path = [c]; cur = side[rng.integers(len(side))]; depth = int(rng.integers(2, 5))
                for _ in range(depth):
                    path.append(cur)
                    nx = [n for n in self.nbrs(cur) if n not in path and n not in self.idx]
                    if not nx: break
                    cur = nx[rng.integers(len(nx))]
                back = path[1:] + path[-2::-1]
                for b in back: cells.append(b); tags.append(i)
        return cells, tags


class Race:
    def __init__(self, seed):
        self.mz = Maze(seed); rng = self.rng = np.random.default_rng(seed + 991)
        n = self.n = len(ITEMS); L = len(self.mz.main)
        self.routes = [self.mz.route(rng, 0.33) for _ in range(n)]
        self.s = np.zeros(n)  # position along own route (cells)
        lens = np.array([len(r[0]) for r in self.routes], float)
        base = (L - 1.5) / (DUR_TARGET + 0.6)
        self.spd = base * (lens / L) * rng.uniform(0.9, 1.05, n)
        self.boost = np.zeros(n)
        self.off = rng.uniform(-14, 14, (n, 2))
        self.alive = [True] * n; self.t = 0.0
        self.events = []; self.elim = []
        self.chase = -2.5; self.target = None; self.k = 0
        self.winner = None; self.win_t = None; self.leader = None

    def prog(self, i):
        cells, tags = self.routes[i]; j = min(int(self.s[i]), len(cells) - 1)
        p = tags[j]
        if j + 1 < len(cells) and tags[j + 1] == p + 1: p += self.s[i] - j
        return p + 0.001 * self.s[i]

    def pos(self, i):
        cells, _ = self.routes[i]; s = min(self.s[i], len(cells) - 1)
        j = int(s); f = s - j
        a = np.array(cell_xy(cells[j])); b = np.array(cell_xy(cells[min(j + 1, len(cells) - 1)]))
        e = f * f * (3 - 2 * f) * 0.35 + f * 0.65
        return a + (b - a) * e + self.off[i] * (0 if self.winner is not None else 1)

    def step(self, dt):
        self.t += dt; t = self.t; L = len(self.mz.main)
        alive = [i for i in range(self.n) if self.alive[i]]
        for i in alive:
            if self.winner is None and self.rng.random() < dt * 0.22:
                self.boost[i] = 1.0; self.events.append((t, "boost", i, 0))
            self.boost[i] = max(0, self.boost[i] - dt * 1.4)
            sp = self.spd[i] * (1 + 1.3 * self.boost[i])
            if self.winner is not None: sp = 6.0
            cells = self.routes[i][0]
            lim = len(cells) - 1 if self.winner is not None else len(cells) - 1.6
            old = int(self.s[i]); self.s[i] = min(lim, self.s[i] + sp * dt)
            if int(self.s[i]) != old: self.events.append((t, "step", i, 0))
        lead = max(alive, key=self.prog)
        if self.leader is not None and lead != self.leader and self.winner is None:
            self.events.append((t, "lead", lead, 0))
        self.leader = lead
        if self.winner is not None:
            return
        # chaser
        T = FIRST_EAT + self.k * EAT_GAP
        last = min(alive, key=self.prog)
        tgt = self.prog(last)
        rem = T - t
        if rem > dt: self.chase += (tgt - self.chase) * dt / rem
        else: self.chase = tgt
        if t >= T:
            self.alive[last] = False; self.elim.append((t, last)); self.events.append((t, "eat", last, 0))
            self.k += 1
            if sum(self.alive) == 1:
                self.winner = self.alive.index(True); self.win_t = t; self.events.append((t, "gate", self.winner, 0))

    def done(self):
        if self.winner is None: return False
        i = self.winner
        return self.s[i] >= len(self.routes[i][0]) - 1.01

    def chaser_xy(self):
        L = self.mz.main; c = max(0, self.chase); j = min(int(c), len(L) - 1); f = c - j
        if self.chase < 0:
            x, y = cell_xy(L[0]); return np.array([x, y - CS * (-self.chase) * 0.6])
        a = np.array(cell_xy(L[j])); b = np.array(cell_xy(L[min(j + 1, len(L) - 1)]))
        return a + (b - a) * f


def run_headless(seed):
    r = Race(seed)
    while not r.done() and r.t < 60:
        r.step(1 / FPS)
    return r.t, [e[0] for e in r.elim], r.winner, len(r.mz.main)


# ------------------------------------------------------------------ render
NEON = (60, 230, 255)


def make_bg(mz):
    bg = gradient_bg((8, 14, 40), (4, 6, 18), glow=(20, 60, 90), glow_xy=(540, 1000), glow_r=900, stars=True, seed=9)
    walls = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(walls)
    segs = []
    for r in range(ROWS):
        for k in range(COLS):
            x, y = MX0 + k * CS, MY0 + r * CS
            if not (r + 1 < ROWS and frozenset(((r, k), (r + 1, k))) in mz.open):
                if not ((r, k) == mz.exit): segs.append((x, y + CS, x + CS, y + CS))
            if not (k + 1 < COLS and frozenset(((r, k), (r, k + 1))) in mz.open): segs.append((x + CS, y, x + CS, y + CS))
            if r == 0 and (r, k) != mz.start: segs.append((x, y, x + CS, y))
            if k == 0: segs.append((x, y, x, y + CS))
    for s in segs: d.line(s, fill=NEON, width=10)
    glow = walls.filter(ImageFilter.GaussianBlur(14))
    out = np.clip(np.asarray(bg, np.float32) + np.asarray(glow, np.float32) * 1.3, 0, 255).astype(np.uint8)
    out = Image.fromarray(out); d = ImageDraw.Draw(out)
    for s in segs:
        d.line(s, fill=(200, 250, 255), width=6)
    for s in segs:
        for (px, py) in ((s[0], s[1]), (s[2], s[3])): d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(200, 250, 255))
    # start / exit labels
    sx, sy = cell_xy(mz.start); ex, ey = cell_xy(mz.exit)
    text_c(d, (sx, MY0 - 26), "START", 30, fill=NEON, sw=4)
    return out, (ex, ey)


def monster(r, t):
    S = int(r * 3.2); im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    g = glow_circle(S // 2, (255, 90, 20), 1.0); im.paste(g, (0, 0), g)
    d = ImageDraw.Draw(im); c = S / 2
    pts = []
    for a in range(0, 360, 12):
        rr = r * (1 + 0.09 * math.sin(math.radians(a) * 5 + t * 9))
        pts.append((c + rr * math.cos(math.radians(a)), c + rr * math.sin(math.radians(a))))
    d.polygon(pts, fill=(255, 70, 20))
    d.ellipse([c - r * .75, c - r * .8, c + r * .75, c + r * .5], fill=(255, 140, 30))
    for ex in (-1, 1):
        d.ellipse([c + ex * r * .38 - r * .22, c - r * .45, c + ex * r * .38 + r * .22, c - r * .02], fill="white")
        d.ellipse([c + ex * r * .38 - r * .1, c - r * .28, c + ex * r * .38 + r * .1, c - r * .08], fill=(30, 0, 0))
    mo = r * (0.25 + 0.15 * abs(math.sin(t * 7)))
    d.ellipse([c - r * .45, c + r * .1, c + r * .45, c + r * .1 + mo], fill=(80, 0, 0))
    return im


def render(seed, out):
    rc = Race(seed); fx = FX(seed); mz = rc.mz
    BG, (ex, ey) = make_bg(mz)
    wr = Writer("/tmp/maze_v.mp4"); seen = 0; tick = []; wt = None
    cols = {i: (255, 200, 80) for i in range(rc.n)}
    lava = Image.new("RGBA", (CS, CS), (255, 60, 10, 90))
    while True:
        t = wr.n / FPS
        if not rc.done(): rc.step(1 / FPS)
        elif wt is None: wt = t
        if wt is not None and t - wt > 3.8: break
        fx.update(1 / FPS)
        im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
        # lava floods the path behind the monster
        for j, c in enumerate(mz.main):
            if j < rc.chase - 0.5:
                x, y = MX0 + c[1] * CS, MY0 + c[0] * CS
                a = int(60 + 30 * math.sin(t * 6 + j))
                d.rectangle([x + 6, y + 6, x + CS - 6, y + CS - 6], fill=(255, 110, 20, a + 40))
        # exit gate
        open_ = rc.winner is not None
        gy = MY0 + ROWS * CS
        if not open_:
            for b in range(5):
                xx = ex - CS / 2 + 10 + b * (CS - 20) / 4
                d.line([xx, gy - 8, xx, gy + 30], fill=(255, 215, 60), width=7)
            text_c(d, (ex, gy + 62), "EXIT 🔒".replace(" 🔒", " LOCKED"), 30, fill=(255, 215, 60), sw=4)
        else:
            text_c(d, (ex, gy + 62), "EXIT OPEN!", 34, fill=(120, 255, 140), sw=5)
        for (et, kind, i, _) in rc.events[seen:]:
            if kind == "boost":
                x, y = rc.pos(i); fx.sparks(x, y, (120, 220, 255), n=8, spd=300, size=5, grav=0)
                fx.pop("BOOST!", x, y - 50, et, (120, 220, 255), 36)
            if kind == "lead" and et > 1.0:
                x, y = rc.pos(i); fx.pop("👑", x, y, et) if False else None
            if kind == "eat":
                x, y = rc.pos(i)
                fx.explode(x, y, [(255, 90, 20), (255, 210, 60)], et)
                fx.pop("EATEN!", x, y - 70, et, (255, 90, 40), 60)
                tick.insert(0, (et, ITEMS[i][1]))
            if kind == "gate":
                fx.pop("LAST ONE STANDING!", W // 2, MY0 + ROWS * CS / 2, et, (120, 255, 140), 62)
                fx.flash(et, (120, 255, 140))
        seen = len(rc.events)
        alive = [i for i in range(rc.n) if rc.alive[i]]
        for i in alive: fx.trail(i, *rc.pos(i), maxlen=9)
        for i in list(fx.trails):
            if i not in alive: fx.trails.pop(i)
        fx.draw_trails(d, cols, BR)
        # monster
        mx, my = rc.chaser_xy()
        if rc.winner is None or (t - (rc.win_t or t)) < 0.6:
            sp = monster(46, t); im.paste(sp, (int(mx - sp.size[0] / 2), int(my - sp.size[1] / 2)), sp)
        d = ImageDraw.Draw(im, "RGBA")
        lead = rc.leader
        for i in sorted(alive, key=rc.prog):
            x, y = rc.pos(i)
            danger = (i == min(alive, key=rc.prog)) and rc.winner is None
            if danger and int(t * 8) % 2 == 0:
                d.ellipse([x - BR - 8, y - BR - 8, x + BR + 8, y + BR + 8], outline=(255, 60, 60, 230), width=5)
            paste_c(im, sprite(ITEMS[i][0], BR, (255, 215, 60) if i == lead else (255, 255, 255)), x, y)
            if i == lead: text_c(d, (x, y - BR - 18), "1ST", 24, fill=(255, 215, 60), sw=4)
            d.text((x, y + BR + 14), ITEMS[i][1].upper(), font=font(22), fill="white", anchor="mm", stroke_width=3, stroke_fill=(10, 20, 50))
        fx.draw(im, d, t)
        hud(d, "WHO ESCAPES?", "MAZE RACE" + SUBTITLE, len(alive), rc.n, t, hook="FIND YOUR COUNTRY")
        if wt is None: ticker(d, tick, t, y0=1800)
        if wt is not None:
            winner_screen(im, t, wt, ITEMS[rc.winner][0], ITEMS[rc.winner][1])
        wr.add(im, fx.offset(t))
    wr.close()
    au = Audio(wr.n / FPS, "mountain")
    beat = 0.0
    while beat < (rc.win_t or 20):
        au.drum(beat); beat += max(0.28, 0.5 - beat * 0.012)
    for (et, kind, i, _) in rc.events:
        if kind == "lead": au.note(et, gap=0.25)
        elif kind == "boost": au.whoosh(et, up=True)
        elif kind == "eat": au.boom(et)
        elif kind == "gate": au.fanfare(et)
    if wt: au.fanfare(wt)
    au.save("/tmp/maze_a.wav"); mux("/tmp/maze_v.mp4", "/tmp/maze_a.wav", out)
    print("done", round(wr.n / FPS, 1), "s, winner", ITEMS[rc.winner][1], "main path", len(mz.main))


if __name__ == "__main__":
    seed = int(sys.argv[1])
    if "--headless" in sys.argv: print(run_headless(seed))
    else: render(seed, sys.argv[2])
