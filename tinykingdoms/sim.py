import numpy as np
from scipy import ndimage

N = 192
FPS = 30
NAMES = ["EMBER", "FROST", "MOSS", "DUNE", "VIOLET", "CORAL"]
K = len(NAMES)


def make_island(rng):
    noise = np.zeros((N, N))
    for sigma, w in [(24, 1.0), (10, 0.5), (4, 0.25), (1.5, 0.1)]:
        n = ndimage.gaussian_filter(rng.standard_normal((N, N)), sigma)
        noise += w * n / n.std()
    yy, xx = np.mgrid[0:N, 0:N]
    r = np.sqrt(((xx - N / 2) / (N / 2)) ** 2 + ((yy - N / 2) / (N / 2)) ** 2)
    h = noise - 3.2 * r ** 2.2
    thr = np.quantile(h, 0.46)
    land = h > thr
    lab, n = ndimage.label(land)
    if n == 0:
        return None, None
    sizes = ndimage.sum(land, lab, range(1, n + 1))
    land = lab == (np.argmax(sizes) + 1)
    land = ndimage.binary_fill_holes(land)
    land[:2, :] = land[-2:, :] = False
    land[:, :2] = land[:, -2:] = False
    elev = np.where(land, h - thr, 0)
    elev = elev / (elev.max() + 1e-9)
    return land, elev


def capitals(rng, land, k):
    pts = np.argwhere(ndimage.binary_erosion(land, iterations=6))
    if len(pts) < k:
        return None
    chosen = [pts[rng.integers(len(pts))]]
    for _ in range(k - 1):
        d = np.min([np.sum((pts - c) ** 2, axis=1) for c in chosen], axis=0)
        chosen.append(pts[np.argmax(d)])
    return np.array(chosen)


SHIFTS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def run(seed, intro_s=2.5, max_s=75):
    rng = np.random.default_rng(seed)
    land, elev = make_island(rng)
    if land is None or land.sum() < 0.3 * N * N:
        return None
    caps = capitals(rng, land, K)
    if caps is None:
        return None
    owner = np.zeros((N, N), np.uint8)
    for i, (y, x) in enumerate(caps):
        yy, xx = np.ogrid[0:N, 0:N]
        owner[((yy - y) ** 2 + (xx - x) ** 2 <= 9) & land] = i + 1
    strength = np.ones(K + 1)
    mood = np.zeros(K + 1)          # temporary event modifier
    mood_t = np.zeros(K + 1)
    alive = np.ones(K + 1, bool)
    alive[0] = False
    cap_alive = np.ones(K + 1, bool)
    terrain = 1.0 - 0.7 * elev       # mountains slow conquest
    total_land = land.sum()

    frames, events, captures = [], [], []
    leader_hist = []
    intro_f = int(intro_s * FPS)
    for _ in range(intro_f):
        frames.append(owner.copy()); captures.append(0)
    f = 0
    next_event = int(rng.uniform(4, 6) * FPS)
    end_frame = None
    while True:
        t = f / FPS
        share = np.array([np.sum(owner == i) for i in range(K + 1)]) / total_land
        # random walk in strength
        strength[1:] *= np.exp(rng.normal(0, 0.03, K))
        strength = np.clip(strength, 0.4, 2.5)
        # momentum grows with time -> big kingdoms snowball late
        late = max(0.0, (t - 30) / 22)
        over = 1.0 / (1 + 1.5 * share * max(0, 1 - late))   # early overextension penalty
        snow = (1 + share) ** (3 * late)
        eff = strength * over * snow * np.exp(mood)
        eff[0] = 0.25
        mood_t -= 1
        mood[mood_t <= 0] = 0

        new = owner.copy()
        changed = 0
        order = rng.permutation(4)
        for oi in order:
            dy, dx = SHIFTS[oi]
            nb = np.roll(owner, (dy, dx), axis=(0, 1))
            cand = land & (nb > 0) & (nb != owner)
            if not cand.any():
                continue
            a = eff[nb]
            d = eff[owner]
            p = 0.24 * a / (a + d) * terrain
            win = cand & (rng.random((N, N)) < p) & (new == owner)
            new[win] = nb[win]
            changed += int(win.sum())
        owner = new

        # events
        if f >= next_event and end_frame is None:
            living = [i for i in range(1, K + 1) if alive[i]]
            if len(living) > 1:
                kind = rng.choice(["golden", "plague", "rebellion", "golden", "plague"])
                if kind == "golden":
                    i = rng.choice(living)
                    mood[i] = 0.9; mood_t[i] = 5 * FPS
                    events.append((len(frames), "golden", i))
                elif kind == "plague":
                    big = sorted(living, key=lambda i: -share[i])
                    i = big[0] if rng.random() < 0.6 else rng.choice(living)
                    mood[i] = -1.0; mood_t[i] = 5 * FPS
                    events.append((len(frames), "plague", i))
                else:
                    big = sorted(living, key=lambda i: -share[i])
                    i = big[0]
                    cells = np.argwhere(owner == i)
                    if len(cells) > 200:
                        c = cells[rng.integers(len(cells))]
                        yy, xx = np.ogrid[0:N, 0:N]
                        rad = rng.uniform(10, 18)
                        blob = ((yy - c[0]) ** 2 + (xx - c[1]) ** 2 <= rad ** 2) & (owner == i)
                        owner[blob] = 0
                        events.append((len(frames), "rebellion", i))
            next_event = f + int(rng.uniform(5, 8) * FPS)

        # capital falls
        for i in range(1, K + 1):
            y, x = caps[i - 1]
            if cap_alive[i] and owner[y, x] != i:
                cap_alive[i] = False
                strength[i] *= 0.6
                if alive[i] and np.sum(owner == i) > 0:
                    events.append((len(frames), "capital", i, int(owner[y, x])))
        # eliminations
        for i in range(1, K + 1):
            if alive[i] and not (owner == i).any():
                alive[i] = False
                events.append((len(frames), "fall", i))
        frames.append(owner.copy())
        captures.append(changed)
        lead = int(np.argmax(share[1:]) + 1)
        leader_hist.append(lead)
        f += 1
        if alive.sum() == 1 and end_frame is None:
            end_frame = len(frames)
            winner = int(np.argmax(alive))
            events.append((end_frame, "win", winner))
            break
        if t > max_s:
            return None
    lead_changes = sum(1 for a, b in zip(leader_hist, leader_hist[1:]) if a != b)
    return dict(land=land, elev=elev, caps=caps, frames=frames, events=events,
                captures=captures, winner=winner, end_frame=end_frame,
                lead_changes=lead_changes, seed=seed)


if __name__ == "__main__":
    import sys, time
    for seed in range(int(sys.argv[1]), int(sys.argv[2])):
        t0 = time.time()
        r = run(seed)
        if r is None:
            print(seed, "none", round(time.time() - t0, 1)); continue
        print(seed, "end", round(r["end_frame"] / FPS, 1), "s winner", NAMES[r["winner"] - 1],
              "lead changes", r["lead_changes"], "events", len(r["events"]), round(time.time() - t0, 1), flush=True)
