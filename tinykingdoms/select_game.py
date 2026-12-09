"""Find a sim seed with a comeback and a close final duel."""
import sys
import numpy as np
from sim import run, K, FPS


def analyse(r):
    land = r["land"].sum()
    fr = r["frames"]
    sh = np.array([np.bincount(f.ravel(), minlength=K + 1)[1:] / land for f in fr[::5]])  # (T,K)
    t = np.arange(len(sh)) * 5 / FPS
    end = r["end_frame"]
    alive = sh > 0
    n_alive = alive.sum(1)
    two = np.where(n_alive <= 2)[0]
    if len(two) == 0:
        return None
    i2 = two[0]
    a, b = np.argsort(-sh[i2])[:2]
    close = sh[i2, b] / max(sh[i2, a], 1e-9)
    final_s = end / FPS - t[i2]
    # comeback: kingdom drops to <=6% after t>8s and later reaches >=22%
    comeback = 0.0
    for k in range(K):
        s = sh[:, k]
        for j in range(len(s)):
            if t[j] > 8 and 0 < s[j] <= 0.06:
                later = s[j:].max()
                comeback = max(comeback, later)
                break
    mid = len(sh) // 2
    w = r["winner"] - 1
    underdog = np.argmax(sh[mid]) != w
    return dict(end=end / FPS, close=round(float(close), 2), final_s=round(final_s, 1),
                comeback=round(float(comeback), 2), underdog=bool(underdog), lc=r["lead_changes"])


def good(a):
    return (a and 40 <= a["end"] <= 75 and a["close"] >= 0.45 and a["final_s"] >= 4
            and (a["comeback"] >= 0.22 or a["underdog"]) and a["lc"] >= 5)


if __name__ == "__main__":
    s0, s1 = int(sys.argv[1]), int(sys.argv[2])
    for s in range(s0, s1):
        r = run(s)
        if r is None:
            continue
        a = analyse(r)
        print(s, a, "GOOD" if good(a) else "", flush=True)
