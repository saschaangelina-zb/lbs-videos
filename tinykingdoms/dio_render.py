"""Diorama edition of Tiny Kingdoms: composites sim territories onto a pre-rendered Blender island.
Usage: dio_render.py SEED [--league league.json] [--stills] [--out out.mp4]
Needs dio_SEED_beauty.png, dio_SEED_id.npz, dio_SEED_info.json (from diorama_scene.py)
"""
import sys, os, json, math, argparse, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import tk_anime as TA
from tk_anime import NEON, emblem, col, TEASER, LOOP_F
from render3d import W, H, UP, font
from sim import NAMES, K, N, FPS

CW, CH = 2160, 3840
STYLE = os.environ.get("TK_STYLE", "lowpoly")
ANIME = STYLE == "anime"
LOWPOLY = STYLE == "lowpoly"


def soft_bloom(im, thr=205, k=0.55):
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.float32)
    br = np.clip(a - thr, 0, None) * 3
    b = Image.fromarray(np.clip(br, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)).resize((W, H), Image.BILINEAR)
    return Image.fromarray(np.clip(np.asarray(im).astype(np.float32) + np.asarray(b).astype(np.float32) * k, 0, 255).astype(np.uint8))


class Proj:
    def __init__(self, g): self.g = g
    def project(self, X, Y, h):
        sx, sy = self.g.cell_canvas((X - 2) / UP, (Y - 2) / UP)
        ox, oy = self.g.to_out(sx, sy)
        return ox, oy, 1.0


class DioGame(TA.Game):
    def capital_fx(self, im, fi):
        if ANIME:
            return TA.Game.capital_fx(self, im, fi)
        if self.vs_vf and self.vs_vf - 2 <= fi < self.vs_vf + 72:
            return im
        for (vf, i, conq) in self.cap_events:
            age = fi - vf
            if not (0 <= age < 45):
                continue
            sx, sy = self.to_out(*self.cap_canvas[i - 1])
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            rng = np.random.default_rng(vf)
            sc_ = W / (self.box[2] - self.box[0])
            for k in range(26):
                a = rng.uniform(0, 2 * math.pi); sp = rng.uniform(20, 70) * sc_
                r_ = (8 + age * 1.2) * sc_ * rng.uniform(0.6, 1.2)
                px = sx + math.cos(a) * sp * min(1, age / 10) * 2
                py = sy - 20 * sc_ + math.sin(a) * sp * 0.6 * min(1, age / 10) * 2 - age * 1.5 * sc_
                al = int(150 * max(0, 1 - age / 45))
                d.ellipse([px - r_, py - r_, px + r_, py + r_], fill=(150, 140, 125, al))
            if 2 <= age < 42:
                p = min(1, (age - 2) / 5)
                alpha = 255 if age < 34 else int(255 * (42 - age) / 8)
                txt = f"{NAMES[i-1]} FALLS!"
                f = font(int(118 * (1.25 - 0.25 * p)))
                tw = d.textlength(txt, font=f)
                d.text(((W - tw) / 2, 430), txt, font=f, fill=col(i, alpha), stroke_width=8,
                       stroke_fill=(255, 255, 255, alpha))
            im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
            if age < 10:
                rng2 = np.random.default_rng(fi); s_ = 10 * (1 - age / 10)
                im = im.transform(im.size, Image.AFFINE, (1, 0, rng2.normal(0, s_), 0, 1, rng2.normal(0, s_)),
                                  fillcolor=(18, 74, 98))
        return im

    def __init__(self, seed, league):
        pref = f"dio_{seed}"
        beauty = Image.open(pref + "_beauty.png").convert("RGBA")
        RS, RSy = beauty.size
        self.RS = RS
        idd = np.load(pref + "_id.npz")
        info = json.load(open(pref + "_info.json"))
        self.OY = (CH - RSy) // 2 - (20 if RSy < CH else 0)
        self.OX = (CW - RS) // 2
        # background canvas
        y = np.linspace(0, 1, CH)[:, None, None]
        top, bot = (np.array([40, 120, 225.]), np.array([175, 225, 255.])) if ANIME else (np.array([18, 74, 98.]), np.array([70, 160, 172.]))
        bg = top * (1 - y) + bot * y
        bg = np.broadcast_to(bg, (CH, CW, 3)).copy()
        xx = np.linspace(-1, 1, CW)[None, :, None]
        bg *= (1 - 0.25 * xx ** 2)
        can = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert("RGBA")
        can.alpha_composite(beauty, (self.OX, self.OY))
        self.base = np.asarray(can.convert("RGB"))
        code = np.zeros((CH, CW), np.int16); gx = np.full((CH, CW), -1, np.int32); gy = np.full((CH, CW), -1, np.int32)
        sl = (slice(self.OY, self.OY + RSy), slice(self.OX, self.OX + RS))
        a = (idd["alpha"] > 0.5) & (idd["gx"] >= 0) & (idd["gx"] < N) & (idd["gy"] >= 0) & (idd["gy"] < N)
        code[sl] = np.where(idd["alpha"] > 0.5, idd["code"], 0)
        code[sl] = np.where(a | (code[sl] != 1), code[sl], 0)
        gx[sl] = np.where(a, np.clip(np.floor(idd["gx"]), 0, N - 1), -1).astype(np.int32)
        gy[sl] = np.where(a, np.clip(np.floor(idd["gy"]), 0, N - 1), -1).astype(np.int32)
        self.code, self.gxi, self.gyi = code, gx, gy
        self.lum = (self.base.astype(np.float32).mean(2) / 255.0)
        # cell -> canvas position (mean of visible terrain pixels) + affine fallback
        t = (code == 1) & (gx >= 0)
        cid = (gy[t] * N + gx[t])
        ys, xs = np.nonzero(t)
        cnt = np.bincount(cid, minlength=N * N)
        sx = np.bincount(cid, xs, minlength=N * N); sy = np.bincount(cid, ys, minlength=N * N)
        A = np.stack([gx[t], gy[t], np.ones(t.sum())], 1).astype(np.float64)
        cx_, _, _, _ = np.linalg.lstsq(A, xs, rcond=None); cy_, _, _, _ = np.linalg.lstsq(A, ys, rcond=None)
        gg = np.mgrid[0:N, 0:N]
        fx = cx_[0] * gg[1] + cx_[1] * gg[0] + cx_[2]; fy = cy_[0] * gg[1] + cy_[1] * gg[0] + cy_[2]
        cntr = cnt.reshape(N, N)
        self.cellx = np.where(cntr > 0, sx.reshape(N, N) / np.maximum(cntr, 1), fx)
        self.celly = np.where(cntr > 0, sy.reshape(N, N) / np.maximum(cntr, 1), fy)
        ys2, xs2 = np.nonzero(code == 1)
        self.icx, self.icy = (xs2.min() + xs2.max()) / 2, (ys2.min() + ys2.max()) / 2
        hc = np.array(info.get("house_cells", [[0, 0]]), int).reshape(-1, 2)
        fc = np.array(info.get("flag_cells", [[0, 0]]), int).reshape(-1, 2)
        self.house_cells, self.flag_cells = hc, fc
        self.cap_canvas = [(x + self.OX, y_ + self.OY) for x, y_ in info["caps"]]
        self.crop = (1.2, CW / 2, CH / 2)
        super().__init__(seed, league)
        self.cam = Proj(self)
        self.world.h = np.zeros((N * UP, N * UP), np.float32)

    # --- coordinate helpers
    def cell_canvas(self, gx, gy):
        i = int(np.clip(gy, 0, N - 1)); j = int(np.clip(gx, 0, N - 1))
        return float(self.cellx[i, j]), float(self.celly[i, j])

    def crop_box(self, z, cx, cy):
        w, h = CW / z, CH / z
        cx = min(max(cx, w / 2), CW - w / 2); cy = min(max(cy, h / 2), CH - h / 2)
        return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2

    def to_out(self, sx, sy):
        x0, y0, x1, y1 = self.box
        return (sx - x0) / (x1 - x0) * W, (sy - y0) / (y1 - y0) * H

    # --- camera direction (2D zoom / pan on the pre-render)
    def shot_target(self, fi):
        t = fi / FPS
        drift = 1 + 0.025 * math.sin(t * 0.6)
        over = (1.08 * drift, self.icx, self.icy + 20 * math.sin(t * 0.4))
        if fi < self.main0:
            return None
        if fi >= self.win0:
            return (1.1, self.icx, self.icy)
        if self.vs_vf and fi >= self.vs_vf:
            k = min(1, (fi - self.vs_vf) / (self.win0 - self.vs_vf + 1))
            dx, dy = self.duel_xy
            sx, sy = self.cell_canvas((dx - 2) / UP, (dy - 2) / UP)
            return (1.55 + 0.3 * k, sx, sy)
        for (vf, i, conq) in self.cap_events:
            if vf - 15 <= fi < vf + 50:
                sx, sy = self.cap_canvas[i - 1]
                return (1.8, sx, sy - 40)
        j = (fi - self.main0) // 120
        kind = ["over", "front", "over", "mid"][j % 4]
        if kind == "over":
            return over
        if j not in self._hot:
            sf = self.simmap[min(len(self.simmap) - 1, (fi - self.main0) + 10)]
            self._hot[j] = self.hotspot(sf)
        hx, hy = self._hot[j]
        sx, sy = self.cell_canvas((hx - 2) / UP, (hy - 2) / UP)
        if kind == "front":
            return (1.85 * drift, sx, sy)
        return (1.5 * drift, (sx + self.icx) / 2, (sy + self.icy) / 2)

    def camera_path(self):
        self._hot = {}
        self.duel_xy = self.duel_point() if self.vs_sim else (N * UP / 2, N * UP / 2)
        path = [None] * self.total
        p = np.array(self.shot_target(self.main0), float)
        prev = None
        self.shot_changes = []
        for fi in range(self.main0, self.total):
            tg = np.array(self.shot_target(min(fi, self.loop0 - 1)), float)
            if prev is not None and (abs(tg[0] - prev[0]) > 0.2 or np.hypot(*(tg[1:] - prev[1:])) > 200) and fi < self.win0:
                self.shot_changes.append(fi)
            prev = tg
            p = p + (tg - p) * 0.12
            path[fi] = p.copy()
        self.path = path

    # --- compositing
    def scene(self, fi, cam_fi=None, effects=True):
        cam_fi = fi if cam_fi is None else cam_fi
        idx = self.sim_idx(fi)
        own = self.frames[idx]
        age = self.age[idx]
        t = fi / FPS
        z, cx, cy = self.path[cam_fi]
        self.box = self.crop_box(z, cx, cy)
        x0, y0, x1, y1 = self.box
        X0, Y0 = int(max(0, math.floor(x0))), int(max(0, math.floor(y0)))
        X1, Y1 = int(min(CW, math.ceil(x1))), int(min(CH, math.ceil(y1)))
        c = self.base[Y0:Y1, X0:X1].astype(np.float32)
        code = self.code[Y0:Y1, X0:X1]
        gx = self.gxi[Y0:Y1, X0:X1]; gy = self.gyi[Y0:Y1, X0:X1]
        lum = self.lum[Y0:Y1, X0:X1][..., None]
        valid = gx >= 0
        gxs, gys = np.where(valid, gx, 0), np.where(valid, gy, 0)
        o = own[gys, gxs] * valid
        # border cells between two kingdoms
        bm = np.zeros((N, N), bool)
        for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
            nb = np.roll(own, (dy, dx), (0, 1))
            bm |= (nb != own) & (nb > 0) & (own > 0)
        k = NEON[o].astype(np.float32)
        tint = k * (0.35 + 0.8 * lum)
        a = np.where(code == 1, 0.62 if LOWPOLY else (0.5 if ANIME else 0.24), np.where(code == 3, 0.18 if ANIME else 0.0, 0.0))[..., None] * (o > 0)[..., None]
        for (ta, tb, i, m) in self.tints:
            if ta <= idx < tb:
                pulse = m if m > 1 else (m + (1 - m) * 0.5 * (1 + np.sin(t * 9)))
                sel = (o == i)[..., None]
                tint = np.where(sel, np.clip(tint * pulse, 0, 255), tint)
        out = c * (1 - a) + tint * a
        fl = np.clip(1 - age[gys, gxs] / 8.0, 0, 1)[..., None] * (a > 0)
        out = out * (1 - 0.22 * fl) + 255 * 0.22 * fl
        if ANIME:
            out = out * (1 - 0.3 * fl) + 255 * 0.3 * fl
        # thin border line in the kingdom colour
        bpx = (bm[gys, gxs] & (code == 1) & valid & (not LOWPOLY))[..., None]
        out = np.where(bpx, (out * 0.2 + (k * 0.5 + 255 * 0.5) * 0.8) if ANIME else (out * 0.35 + k * 0.65), out)
        # roofs (2000+k) and banners (1000+k) take the colour of whoever owns their cell
        for base_code, cells in ((2000, self.house_cells), (1000, self.flag_cells)):
            sel = (code >= base_code) & (code < base_code + len(cells))
            if sel.any():
                ci = np.clip(code[sel] - base_code, 0, len(cells) - 1)
                ow = own[cells[ci, 0], cells[ci, 1]]
                colr = np.where((ow > 0)[:, None], NEON[ow] * (0.40 + 0.75 * lum[sel]), c[sel])
                out[sel] = colr
        caps = self.r["caps"]
        for i in range(1, K + 1):
            hold = int(own[caps[i - 1][0], caps[i - 1][1]])
            fsel = (code == 200 + i)[..., None]
            if fsel.any():
                out = np.where(fsel, NEON[hold if hold else i] * (0.45 + 0.75 * lum), out)
            if hold != i:
                csel = (code == 100 + i)[..., None]
                out = np.where(csel, out * 0.5 + np.array([40, 36, 34.]) * 0.2, out)
        sub = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
        im = sub.resize((W, H), Image.BILINEAR, box=(x0 - X0, y0 - Y0, x1 - X0, y1 - Y0))
        d = ImageDraw.Draw(im, "RGBA")
        if effects and fi < self.win0:
            if ANIME:
                self.front_sparks(d, own, bm, fi, t)
            self.smoke(d, own, t)
        return (soft_bloom(im, thr=225, k=0.45) if ANIME else im), own, idx

    def front_sparks(self, d, own, bm, fi, t):
        pts = np.argwhere(bm)
        if len(pts) == 0:
            return
        rng = np.random.default_rng(fi // 2 + 7)
        sel = pts[rng.choice(len(pts), min(80, len(pts)), replace=False)]
        z = self.path[fi][0] if self.path[fi] is not None else 1
        for (y, x) in sel:
            sx, sy = self.cell_canvas(x, y)
            ox, oy = self.to_out(sx, sy)
            if not (0 <= ox < W and 0 <= oy < H):
                continue
            ph = rng.random()
            oy -= ph * 40 * z
            # attacker = neighbouring owner
            att = 0
            for dy, dx in [(1, 0), (0, 1), (-1, 0), (0, -1)]:
                yy, xx = (y + dy) % N, (x + dx) % N
                if own[yy, xx] not in (0, own[y, x]):
                    att = int(own[yy, xx]); break
            c = col(att if att else int(own[y, x]))[:3]
            r = (2.0 + 2.5 * rng.random()) * z
            d.ellipse([ox - r * 2.4, oy - r * 2.4, ox + r * 2.4, oy + r * 2.4], fill=c + (80,))
            d.ellipse([ox - r, oy - r, ox + r, oy + r], fill=(255, 255, 255, 235))

    def smoke(self, d, own, t):
        caps = self.r["caps"]
        z = 1.0
        for i in range(1, K + 1):
            if int(own[caps[i - 1][0], caps[i - 1][1]]) != i:
                sx, sy = self.cap_canvas[i - 1]
                ox, oy = self.to_out(sx, sy)
                s = W / (self.box[2] - self.box[0]) * 1.0
                for k in range(4):
                    rr = (10 + 6 * k) * s
                    up = ((t * 30 + k * 14) % 56) * s
                    d.ellipse([ox - rr + 8 * s, oy - 30 * s - up - rr, ox + rr + 8 * s, oy - 30 * s - up + rr],
                              fill=(70, 70, 75, 120))


def render_chunk(args):
    seed, league, f0, f1, path = args
    g = DioGame(seed, league)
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
    g = DioGame(a.seed, league)
    print("total", g.total, "sec", round(g.total / FPS, 1), "winner", NAMES[g.r["winner"] - 1], flush=True)
    if a.stills:
        pick = {"teaser": 5, "hook": g.main0 + 40, "over": g.main0 + 100, "front": g.main0 + 170,
                "cap": (g.cap_events[0][0] + 8) if g.cap_events else g.main0 + 300,
                "mid": g.main0 + 420, "duell": (g.vs_vf or g.win0 - 60) + 90, "win": g.win0 + 25}
        import time
        for k, fi in pick.items():
            t0 = time.time()
            g.frame(fi).save(f"dst_{k}.png")
            print(k, fi, round(time.time() - t0, 2), flush=True)
        return
    json.dump(g.meta(), open(f"tka_meta_{a.seed}.json", "w"))
    json.dump(g.league_after, open(f"league_after_{a.seed}.json", "w"))
    out = a.out or f"dio_video_{a.seed}.mp4"
    half = g.total // 2
    parts = [f"dio_part_{a.seed}_{i}.mp4" for i in range(2)]
    with Pool(2) as pool:
        rc = pool.map(render_chunk, [(a.seed, league, 0, half, parts[0]), (a.seed, league, half, g.total, parts[1])])
    if any(rc):
        print("render failed", rc); sys.exit(1)
    with open(f"dio_concat_{a.seed}.txt", "w") as f:
        for p_ in parts:
            f.write(f"file '{os.path.abspath(p_)}'\n")
    tmp = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i",
                    f"dio_concat_{a.seed}.txt", "-c", "copy", tmp], check=True)
    os.rename(tmp, out)
    print("done", out, flush=True)


if __name__ == "__main__":
    main()
