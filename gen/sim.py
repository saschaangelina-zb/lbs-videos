"""Last Ball Standing – physics.

16 flag balls bounce inside a rotating ring. The ring has a gap that widens
over time; a ball that slips through the gap is eliminated. Last ball wins.
"""
import math, random

W, H, FPS = 1080, 1920, 60
CX, CY, R = 540, 940, 420          # arena centre / ring radius (inner surface)
BR = 38                            # ball radius
SUB = 8                            # physics substeps per frame
G = 1150.0                         # gravity px/s^2
RING_W = 16                        # ring stroke width (render only)

COUNTRIES = [
    ("SUI", "Switzerland"), ("GER", "Germany"), ("FRA", "France"), ("ITA", "Italy"),
    ("AUT", "Austria"), ("NED", "Netherlands"), ("BEL", "Belgium"), ("IRL", "Ireland"),
    ("POL", "Poland"), ("UKR", "Ukraine"), ("SWE", "Sweden"), ("DEN", "Denmark"),
    ("FIN", "Finland"), ("JPN", "Japan"), ("HUN", "Hungary"), ("COL", "Colombia"),
]


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


class Sim:
    def __init__(self, seed, gap0=22.0, gap_growth=0.9, omega=1.1, items=COUNTRIES):
        self.rng = random.Random(seed)
        self.gap0, self.gap_growth = math.radians(gap0), math.radians(gap_growth)
        self.omega = omega * (1 if self.rng.random() < .5 else -1)
        self.t = 0.0
        self.rot = self.rng.uniform(0, 2 * math.pi)
        self.events = []                  # (time, kind, ball index, extra)
        self.balls = []
        n = len(items)
        idx = list(range(n)); self.rng.shuffle(idx)
        for k, i in enumerate(idx):
            row, col = divmod(k, 4)
            self.balls.append(dict(
                i=i, x=CX + (col - (min(n, 4) - 1) / 2) * BR * 2.5 + self.rng.uniform(-6, 6),
                y=CY - 150 + (row - (math.ceil(n / 4) - 1) / 2) * BR * 2.5 + self.rng.uniform(-6, 6),
                vx=self.rng.uniform(-420, 420), vy=self.rng.uniform(-380, 120),
                ang=self.rng.uniform(0, 360), spin=self.rng.uniform(-200, 200),
                state="in", out_t=None))

    # ---- helpers -------------------------------------------------------
    def gap(self, t=None):
        t = self.t if t is None else t
        return min(self.gap0 + self.gap_growth * t, math.radians(150))

    def gap_centre(self):
        return self.rot + math.pi / 2      # gap starts at the bottom

    def alive(self):
        return [b for b in self.balls if b["state"] == "in"]

    # ---- step ----------------------------------------------------------
    def step(self, dt):
        self.t += dt
        self.rot += self.omega * dt
        g = self.gap(); gc = self.gap_centre()
        ends = [gc - g / 2, gc + g / 2]

        for b in self.balls:
            b["vy"] += G * dt
            b["x"] += b["vx"] * dt; b["y"] += b["vy"] * dt
            b["ang"] += b["spin"] * dt
            if b["state"] != "in":
                continue
            dx, dy = b["x"] - CX, b["y"] - CY
            d = math.hypot(dx, dy)
            a = math.atan2(dy, dx)
            in_gap = abs(wrap(a - gc)) < g / 2
            if d > R - BR and not in_gap:
                nx, ny = dx / d, dy / d
                b["x"] = CX + nx * (R - BR); b["y"] = CY + ny * (R - BR)
                vn = b["vx"] * nx + b["vy"] * ny
                if vn > 0:
                    # tangential ring velocity gives a little kick
                    tx, ty = -ny, nx
                    vt = b["vx"] * tx + b["vy"] * ty
                    ring_v = self.omega * R
                    vt += (ring_v - vt) * 0.04
                    vn = -vn * 1.0
                    # keep the energy up so the arena stays lively
                    if abs(vn) < 520:
                        vn = -520
                    b["vx"] = vn * nx + vt * tx; b["vy"] = vn * ny + vt * ty
                    b["spin"] = math.degrees(vt / BR) * -0.6
                    self.events.append((self.t, "bounce", b["i"], abs(vn)))
            # collide with the two gap edge caps
            for e in ends:
                px, py = CX + R * math.cos(e), CY + R * math.sin(e)
                ex, ey = b["x"] - px, b["y"] - py
                ed = math.hypot(ex, ey)
                if 1e-6 < ed < BR + RING_W / 2:
                    nx, ny = ex / ed, ey / ed
                    b["x"] = px + nx * (BR + RING_W / 2); b["y"] = py + ny * (BR + RING_W / 2)
                    vn = b["vx"] * nx + b["vy"] * ny
                    if vn < 0:
                        b["vx"] -= 2 * vn * nx; b["vy"] -= 2 * vn * ny
                        self.events.append((self.t, "bounce", b["i"], abs(vn)))
            if d > R + BR + 4:
                b["state"] = "out"; b["out_t"] = self.t
                self.events.append((self.t, "elim", b["i"], 0))

        # ball–ball (equal mass, elastic)
        al = self.alive()
        for a in range(len(al)):
            p = al[a]
            for c in range(a + 1, len(al)):
                q = al[c]
                dx, dy = q["x"] - p["x"], q["y"] - p["y"]
                d2 = dx * dx + dy * dy
                if 1e-6 < d2 < (2 * BR) ** 2:
                    d = math.sqrt(d2); nx, ny = dx / d, dy / d
                    ov = 2 * BR - d
                    p["x"] -= nx * ov / 2; p["y"] -= ny * ov / 2
                    q["x"] += nx * ov / 2; q["y"] += ny * ov / 2
                    rv = (q["vx"] - p["vx"]) * nx + (q["vy"] - p["vy"]) * ny
                    if rv < 0:
                        p["vx"] += rv * nx; p["vy"] += rv * ny
                        q["vx"] -= rv * nx; q["vy"] -= rv * ny
                        if -rv > 350:
                            self.events.append((self.t, "clack", p["i"], -rv))

        # speed cap
        for b in al:
            s = math.hypot(b["vx"], b["vy"])
            if s > 1500:
                b["vx"] *= 1500 / s; b["vy"] *= 1500 / s


def run_headless(seed, maxt=90, **kw):
    s = Sim(seed, **kw); dt = 1 / (FPS * SUB)
    while s.t < maxt and len(s.alive()) > 1:
        s.step(dt)
    el = [e[0] for e in s.events if e[1] == "elim"]
    win = s.alive()[0]["i"] if len(s.alive()) == 1 else None
    return s.t, el, win
