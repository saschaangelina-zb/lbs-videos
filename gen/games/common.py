"""Shared toolkit for the Last Ball Standing game modes: sprites, effects, HUD, audio, video writer."""
import math, os, sys, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from flags import ball_sprite, shine_sprite

W, H, FPS = 1080, 1920, 60
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_fonts = {}


def font(n):
    if n not in _fonts: _fonts[n] = ImageFont.truetype(FB, n)
    return _fonts[n]


def text_c(d, xy, s, size, fill=(255, 255, 255), sw=None, stroke=(25, 15, 45)):
    sw = max(3, size // 12) if sw is None else sw
    d.text(xy, s, font=font(size), fill=fill, anchor="mm", stroke_width=sw, stroke_fill=stroke)


# ------------------------------------------------------------------ sprites
_spr = {}
_emo = None


def emoji_ball(ch, r, outline, bg=(255, 250, 240)):
    global _emo
    if _emo is None: _emo = ImageFont.truetype(EMOJI_FONT, 109)
    k = 4; S = 2 * r * k
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, S - 1, S - 1], fill=bg + (255,))
    g = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(g).text((68, 64), ch, font=_emo, embedded_color=True, anchor="mm")
    g = g.crop(g.getbbox() or (0, 0, 136, 128))
    sc = S * 0.68 / max(g.size); g = g.resize((max(1, int(g.size[0] * sc)), max(1, int(g.size[1] * sc))), Image.LANCZOS)
    im.alpha_composite(g, ((S - g.size[0]) // 2, (S - g.size[1]) // 2))
    ImageDraw.Draw(im).ellipse([0, 0, S - 1, S - 1], outline=outline, width=int(S * 0.07))
    im = im.resize((2 * r, 2 * r), Image.LANCZOS); im.alpha_composite(shine_sprite(r))
    return im


def sprite(code, r, outline=(255, 255, 255)):
    r = max(6, int(r))
    key = (code, r, outline)
    if key not in _spr:
        if len(code) == 3 and code.isupper():
            b = ball_sprite(code, r, outline); b.alpha_composite(shine_sprite(r))
        else:
            b = emoji_ball(code, r, outline)
        _spr[key] = b
    return _spr[key]


def paste_c(im, spr, x, y, angle=0.0):
    if angle:
        spr = spr.rotate(angle, resample=Image.BICUBIC)
    im.paste(spr, (int(x - spr.size[0] / 2), int(y - spr.size[1] / 2)), spr)


def overlay(im, col_a):
    """Blend a full-frame RGBA colour over an RGB frame."""
    ov = Image.new("RGBA", im.size, col_a); im.paste(ov, (0, 0), ov)


def glow_circle(r, col, strength=1.0):
    """Soft radial glow sprite."""
    S = int(r * 2)
    yy, xx = np.mgrid[0:S, 0:S]
    d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 2 * 255 * strength
    arr = np.zeros((S, S, 4), np.uint8); arr[..., :3] = col; arr[..., 3] = a.astype(np.uint8)
    return Image.fromarray(arr)


# ------------------------------------------------------------------ effects
class FX:
    def __init__(self, seed=0):
        self.rng = np.random.default_rng(seed)
        self.parts = []      # [x, y, vx, vy, life, max, col, size, gravity]
        self.rings = []      # [x, y, t0, col, maxr]
        self.pops = []       # [text, x, y, t0, col, size]
        self.shake_t = -9; self.shake_amp = 0
        self.flash_t = -9; self.flash_col = (255, 255, 255)
        self.trails = {}

    def sparks(self, x, y, col, n=10, spd=380, size=6, grav=600):
        for _ in range(n):
            a = self.rng.uniform(0, 2 * math.pi); s = self.rng.uniform(.3, 1) * spd
            self.parts.append([x, y, math.cos(a) * s, math.sin(a) * s, 0, self.rng.uniform(.25, .6), col, size, grav])

    def explode(self, x, y, cols, t):
        for c in cols:
            self.sparks(x, y, c, n=22, spd=900, size=11, grav=900)
        self.rings.append([x, y, t, (255, 255, 255), 260])
        self.rings.append([x, y, t + 0.06, cols[0], 380])
        self.shake(t, 26); self.flash(t, (255, 255, 255))

    def shake(self, t, amp): self.shake_t, self.shake_amp = t, amp

    def flash(self, t, col): self.flash_t, self.flash_col = t, col

    def pop(self, text, x, y, t, col=(255, 230, 80), size=60):
        self.pops.append([text, x, y, t, col, size])

    def trail(self, key, x, y, maxlen=10):
        tr = self.trails.setdefault(key, [])
        tr.append((x, y))
        if len(tr) > maxlen: tr.pop(0)

    def update(self, dt):
        for p in self.parts:
            p[0] += p[2] * dt; p[1] += p[3] * dt; p[3] += p[8] * dt; p[2] *= 0.985; p[4] += dt
        self.parts = [p for p in self.parts if p[4] < p[5]]

    def offset(self, t):
        a = t - self.shake_t
        if a < 0 or a > 0.45: return 0, 0
        k = self.shake_amp * (1 - a / 0.45)
        return int(self.rng.uniform(-k, k)), int(self.rng.uniform(-k, k))

    def draw_trails(self, d, cols, r):
        for key, tr in self.trails.items():
            col = cols.get(key, (255, 255, 255))
            n = len(tr)
            for i in range(1, n):
                a = i / n
                rr = r * (0.25 + 0.55 * a)
                x, y = tr[i]
                d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=col + (int(110 * a),))

    def draw(self, im, d, t):
        for p in self.parts:
            k = 1 - p[4] / p[5]; s = p[7] * (0.4 + 0.6 * k)
            d.ellipse([p[0] - s, p[1] - s, p[0] + s, p[1] + s], fill=p[6] + (int(255 * k),))
        for (x, y, t0, col, mr) in self.rings:
            a = t - t0
            if 0 <= a < 0.5:
                r = mr * (a / 0.5) ** 0.6
                d.ellipse([x - r, y - r, x + r, y + r], outline=col + (int(255 * (1 - a / 0.5)),), width=int(14 * (1 - a / 0.5)) + 2)
        for (txt, x, y, t0, col, size) in self.pops:
            a = t - t0
            if 0 <= a < 1.1:
                sc = min(1, a / 0.12) * (1 + 0.15 * math.sin(min(a, .3) * 10))
                yy = y - 60 * a
                if a < 0.9: text_c(d, (x, yy), txt, max(8, int(size * sc)), fill=col)
        a = t - self.flash_t
        if 0 <= a < 0.18:
            overlay(im, self.flash_col + (int(70 * (1 - a / 0.18)),))


# ------------------------------------------------------------------ backgrounds
def gradient_bg(top, bottom, glow=None, glow_xy=(540, 960), glow_r=700, stars=False, seed=1, grid=None):
    yy = np.linspace(0, 1, H)[:, None, None]
    bg = np.broadcast_to(np.array(top, np.float32) * (1 - yy) + np.array(bottom, np.float32) * yy, (H, W, 3)).copy()
    ys, xs = np.mgrid[0:H, 0:W]
    if glow is not None:
        r = np.sqrt((xs - glow_xy[0]) ** 2 + (ys - glow_xy[1]) ** 2)
        bg += (np.clip(1 - r / glow_r, 0, 1) ** 2)[..., None] * np.array(glow, np.float32)
    if stars:
        rng = np.random.default_rng(seed)
        bg += (rng.random((H, W)) ** 150)[..., None] * np.array([255, 250, 235], np.float32)
    if grid is not None:
        col, step = grid
        m = ((xs % step) < 2) | ((ys % step) < 2)
        bg[m] += np.array(col, np.float32)
    return Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8))


# ------------------------------------------------------------------ HUD
def hud(d, title, sub, alive, total, t, hook=None, accent=(255, 215, 60)):
    text_c(d, (W // 2, 150), title, 96, sw=9)
    text_c(d, (W // 2, 240), sub, 46, fill=accent, sw=6)
    text_c(d, (W // 2, 302), f"{alive} / {total} LEFT", 38, sw=5)
    if hook and t < 2.2:
        k = min(1, t / 0.15) * (1 + 0.08 * math.sin(t * 12))
        text_c(d, (W // 2, 1640), hook, int(64 * k) + 1, fill=(255, 255, 255), sw=8, stroke=(200, 30, 90))


def ticker(d, items, t, y0=1760):
    for j, (tt, nm) in enumerate(items[:2]):
        a = min(1, (t - tt) * 5)
        text_c(d, (W // 2, y0 + j * 58), f"✖ {nm.upper()} IS OUT", 44 if j == 0 else 32,
               fill=(255, 80, 70) if j == 0 else (230, 230, 240), sw=6)


def winner_screen(im, t, wt, code, name, accent=(255, 215, 60), fx=None, next_q="Which game next? 👇"):
    e = min(1, (t - wt) / 0.45)
    overlay(im, (10, 5, 30, int(170 * e)))
    d = ImageDraw.Draw(im, "RGBA")
    # rotating rays
    cx, cy = W // 2, 960
    for k in range(16):
        a = k * math.pi / 8 + (t - wt) * 0.6
        pts = [(cx, cy), (cx + 1400 * math.cos(a - .07), cy + 1400 * math.sin(a - .07)), (cx + 1400 * math.cos(a + .07), cy + 1400 * math.sin(a + .07))]
        d.polygon(pts, fill=accent + (int(40 * e),))
    r = int(210 * (0.5 + 0.5 * e))
    paste_c(im, sprite(code, r, accent), cx, cy)
    d = ImageDraw.Draw(im, "RGBA")
    text_c(d, (cx, 560), "WINNER!", int(140 * e) + 1, fill=accent, sw=11)
    text_c(d, (cx, 1260), name.upper(), 90, sw=9)
    if t - wt > 1.0: text_c(d, (cx, 1420), next_q.replace(" 👇", ""), 46, sw=6)
    rng = np.random.default_rng(int(t * 30))
    for _ in range(45):
        x, y = rng.uniform(0, W), (rng.uniform(0, H) + (t - wt) * 500) % H
        d.rectangle([x, y, x + 14, y + 24], fill=[(255, 80, 90), (80, 200, 255), (255, 215, 60), (120, 230, 120)][rng.integers(4)])


# ------------------------------------------------------------------ video
class Writer:
    def __init__(self, path):
        self.path = path
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                   "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                                   "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        self.n = 0

    def add(self, im, off=(0, 0)):
        if off != (0, 0):
            base = Image.new("RGB", (W, H), (0, 0, 0)); base.paste(im.convert("RGB"), off); im = base
        self.p.stdin.write(im.convert("RGB").tobytes()); self.n += 1

    def close(self):
        self.p.stdin.close(); self.p.wait()


# ------------------------------------------------------------------ audio
SR = 44100
NOTES = {"C4": 261.6, "D4": 293.7, "E4": 329.6, "F4": 349.2, "G4": 392.0, "A4": 440.0, "B4": 493.9, "C5": 523.3,
         "D5": 587.3, "E5": 659.3, "F#4": 370.0, "G#4": 415.3, "A3": 220.0, "B3": 246.9}
MELODIES = {
    "ode": "E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 D4 D4",
    "cancan": "D4 D4 E4 G4 F#4 E4 A4 A4 A4 B4 F#4 G4 E4 E4 E4 G4 F#4 E4 D4 D5",
    "mountain": "A3 B3 C4 D4 E4 C4 E4 D4 B3 D4 C4 A3 C4",
    "twinkle": "C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4",
}


class Audio:
    def __init__(self, dur, melody="ode"):
        self.A = np.zeros(int(SR * (dur + 2)), np.float32)
        self.mel = MELODIES[melody].split(); self.ni = 0; self.last = -1

    def add(self, sig, at):
        s = int(at * SR); e = min(len(self.A), s + len(sig))
        if 0 <= s < len(self.A): self.A[s:e] += sig[:e - s]

    @staticmethod
    def tone(f, L=0.3, v=0.22, dec=7):
        tt = np.arange(int(SR * L)) / SR
        return (v * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * dec) * np.minimum(1, tt * 300)).astype(np.float32)

    def note(self, t, gap=0.09, octave=2):
        if t - self.last < gap: return
        self.add(self.tone(NOTES[self.mel[self.ni % len(self.mel)]] * octave, 0.35, 0.2), t); self.ni += 1; self.last = t

    def tick(self, t, f=1800, v=0.06):
        self.add(self.tone(f, 0.05, v, 60), t)

    def boom(self, t):
        L = 0.8; tt = np.arange(int(SR * L)) / SR
        nz = np.random.default_rng(int(t * 97)).standard_normal(len(tt)).astype(np.float32)
        nz = np.convolve(nz, np.ones(25) / 25, "same")
        self.add((0.55 * nz * np.exp(-tt * 4)).astype(np.float32), t)
        self.add(self.tone(65, 0.6, 0.55, 5), t)

    def whoosh(self, t, up=False):
        L = 0.45; tt = np.arange(int(SR * L)) / SR
        f = 300 * np.exp(tt * 3) if up else 900 * np.exp(-tt * 3)
        self.add((0.15 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / L)).astype(np.float32), t)

    def drum(self, t):
        self.add(self.tone(90, 0.18, 0.35, 18), t)

    def fanfare(self, t):
        for j, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
            self.add(self.tone(f, 0.9, 0.22, 3), t + j * 0.13)

    def save(self, path):
        A = self.A / max(1e-6, np.abs(self.A).max()) * 0.85
        with wave.open(path, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((A * 32767).astype(np.int16).tobytes())


def mux(video, audio, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", audio, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                    "-shortest", "-movflags", "+faststart", out], check=True)
