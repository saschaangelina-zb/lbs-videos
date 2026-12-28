# Day 019 compose: How Nomi came to our world – Part 3 (snow world). Falling light streak into the snow pile, *PLOP!* flash,
# texts, human voice lines, crystal sparkles, own sound design.
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTag = ImageFont.truetype(FR, 34)
T_POP, T_LAND, T_LOOK, T_SHK0, T_BAG, T_BAGL, T_ROLL0, T_CRY, T_HI = 0.35, 0.95, 1.35, 2.35, 3.05, 3.32, 3.6, 4.75, 6.05
def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.3, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

def text(im, xy, s, font, col, al, glow=(170, 140, 255), sw=None):
    if al <= 0.01: return
    sw = sw or max(6, font.size//9)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text(xy, s, font=font, fill=glow + (int(150*al),), anchor="mm", stroke_width=sw+8, stroke_fill=glow + (int(150*al),))
    L = L.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(L)
    d.text((xy[0], xy[1]+6), s, font=font, fill=(20, 8, 45, int(160*al)), anchor="mm", stroke_width=sw, stroke_fill=(20, 8, 45, int(160*al)))
    d.text(xy, s, font=font, fill=col + (int(255*al),), anchor="mm", stroke_width=sw, stroke_fill=(42, 22, 80, int(255*al)))
    im.alpha_composite(L)

def pop_text(im, t, t0, s, x, y, size, dur=0.9, col=(255, 255, 255)):
    u = t - t0
    if u < 0 or u > dur: return
    pop = 1 + 0.35*math.exp(-u*12)
    text(im, (x, y), s, ImageFont.truetype(FR, int(size*pop)), col, win(t, t0, t0+dur, 0.03, 0.3))

def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = math.pi/4*k - math.pi/2; rr = r if k % 2 == 0 else r*0.38
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d.polygon(pts, fill=col)

FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames"))
track = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): track.update({int(k): v for k, v in json.load(open(p)).items()})
rs = __import__("random").Random(19)
BURST = [(rs.uniform(0, 6.28), rs.uniform(300, 750), rs.uniform(10, 22)) for _ in range(16)]
frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = i + 1
    tr = track.get(fn, track.get(fn - 1, {}))
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    px, py = tr.get("pile", [W/2, 1250])
    G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(G)
    if t < T_POP:                                                    # the falling light streaks into the pile
        u = t/T_POP; ly = -100 + (py + 50)*u; lx = px + 120*(1 - u)
        g.polygon([(lx - 30, ly), (lx + 30, ly), (lx + 160*(1 - u) + 10, ly - 500), (lx + 160*(1 - u) - 10, ly - 500)], fill=(255, 235, 180, 160))
        g.ellipse((lx - 80, ly - 80, lx + 80, ly + 80), fill=(255, 240, 190, 220))
    flash = 1 - ss((t - T_POP)/0.45) if t >= T_POP else 0.0
    if flash > 0: g.ellipse((px - 450, py - 450, px + 450, py + 300), fill=(255, 248, 225, int(230*flash)))
    gl = win(t, T_CRY, 5.9, 0.15, 0.3)
    if gl > 0 and "gem" in tr:
        gx, gy = tr["gem"]; g.ellipse((gx - 110, gy - 110, gx + 110, gy + 110), fill=(150, 255, 235, int(150*gl)))
    G = G.filter(ImageFilter.GaussianBlur(36)); im.alpha_composite(G)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if flash > 0:                                                   # sparkle burst
        u = t - T_POP
        for a, sp, r in BURST:
            x = px + math.cos(a)*sp*u; y = py - abs(math.sin(a))*sp*u + 700*u*u
            star(d, x, y, r*(1 - 0.4*u), (255, 240, 200, int(255*flash)))
    if gl > 0 and "apple" in tr:                                    # sparkles around the "crystal"
        ax, ay = tr["apple"]
        for k in range(5):
            a = k*1.256 + t*2; rr = 95 + 12*math.sin(t*8 + k)
            star(d, ax + rr*math.cos(a), ay - 20 + rr*0.8*math.sin(a), 13 + 5*math.sin(t*10 + k), (255, 250, 200, int(240*gl)))
    if T_LAND <= t < T_LAND + 0.8 and "head" in tr:                 # dizzy little stars
        hx, hy = tr["head"]; al = win(t, T_LAND, T_LAND + 0.8, 0.05, 0.3)
        for k in range(3):
            a = t*7 + k*2.09; star(d, hx + 120*math.cos(a), hy + 30 + 30*math.sin(a), 16, (255, 240, 160, int(230*al)))
    shk = win(t, T_SHK0, T_SHK0 + 0.6, 0.05, 0.15)
    if shk > 0 and "body" in tr:                                    # shake lines
        bx, by = tr["body"]
        for sg in (-1, 1):
            for k in range(3):
                x0 = bx + sg*(330 + 25*k); y0 = by - 120 + 90*k
                d.line((x0, y0, x0 + sg*55, y0 - 20), fill=(255, 255, 255, int(230*shk)), width=8)
    if T_BAGL <= t < T_BAGL + 0.6 and "head" in tr:                 # startled "!"
        hx, hy = tr["head"]; text(im, (hx + 60, hy - 60), "!", ImageFont.truetype(FR, 110), (255, 255, 255), win(t, T_BAGL, T_BAGL + 0.6, 0.03, 0.2))
    L2 = L.filter(ImageFilter.GaussianBlur(1.0)); im.alpha_composite(L2)
    text(im, (W//2, 150), "How Nomi came to our world · Part 3", ImageFont.truetype(FR, 46), (235, 220, 255), 0.95)
    pop_text(im, t, T_POP, "*PLOP!*", W//2, 330, 120, 0.9, (255, 245, 220))
    text(im, (W//2, 320), "Where… am I?", ImageFont.truetype(FR, 92), (255, 255, 255), win(t, T_LOOK, T_SHK0, 0.05, 0.12))
    pop_text(im, t, T_SHK0, "Brrr!", W//2, 320, 100, 0.7)
    hum = (255, 225, 150)                                           # the human (off screen), warm yellow
    pop_text(im, t, T_BAG + 0.05, "*gasp*", 790, 470, 84, 0.75, hum)
    text(im, (W//2, 320), "“WHAT is that?!”", ImageFont.truetype(FR, 88), hum, win(t, T_BAGL + 0.35, T_CRY - 0.05, 0.05, 0.12), glow=(255, 190, 110))
    text(im, (W//2, 320), "…A crystal?!", ImageFont.truetype(FR, 96), (255, 255, 255), win(t, T_CRY, 5.95, 0.05, 0.12), glow=(120, 240, 220))
    pop_text(im, t, T_HI, "Hi! I'm Nomi.", W//2, 320, 104, 1.6)
    text(im, (W//2, 1520), "Welcome to our world, Nomi.", ImageFont.truetype(FR, 66), (255, 235, 190), ss((t - 7.15)/0.4), glow=(255, 200, 120))
    text(im, (W//2, 1640), "What should she discover next?", ImageFont.truetype(FR, 56), (235, 220, 255), ss((t - 7.55)/0.4))
    text(im, (W//2, 1820), "nomi · part 3", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- sound design (own synth) ----------
SR = 44100; n = int(SR*DUR); ts = np.arange(n)/SR
a = np.zeros(n, np.float32)
def add(sig, at, v=1.0):
    i = int(at*SR); j = min(n, i+len(sig))
    if j > i: a[i:j] += v*sig[:j-i]
def tone(fs, L, dec, v):
    tl = np.arange(int(SR*L))/SR
    return (v*np.exp(-tl*dec)*sum(np.sin(2*np.pi*f*tl) for f in fs)).astype(np.float32)
def chirp(f0, f1, L, v, vib=0.0):
    tl = np.arange(int(SR*L))/SR; f = f0 + (f1-f0)*tl/L + vib*np.sin(2*np.pi*14*tl)
    env = np.sin(np.pi*tl/L)**2
    return (v*env*np.sin(2*np.pi*np.cumsum(f)/SR)).astype(np.float32)
rng = np.random.default_rng(19)
def thud(L, v, f=110):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)).astype(np.float32), np.ones(40)/40, mode="same")
    return (v*np.exp(-tl*18)*(0.6*np.sin(2*np.pi*f*tl) + 2.0*nz)).astype(np.float32)
def whoosh(L, v, smooth=30):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(smooth)/smooth, mode="same")
    return (v*np.sin(np.pi*tl/L)**1.5*nz).astype(np.float32)
# falling light: descending twinkle + whoosh, then the PLOP
for j in range(5): add(tone([2637.0 - 200*j], 0.2, 10, 0.04), 0.02 + 0.06*j)
add(whoosh(0.35, 0.25, 20), 0.0)
add(thud(0.35, 0.5, 90), T_POP); add(chirp(300, 900, 0.3, 0.16), T_POP + 0.02)
add(thud(0.2, 0.25, 160), T_LAND)
for j in range(6): add(tone([2093.0 + 180*j], 0.3, 9, 0.03), T_POP + 0.05 + 0.06*j)
# winter music box (own) – starts after the landing
mel = [(1.3, 1396.9), (1.6, 1568.0), (1.9, 1760.0), (2.25, 1568.0), (4.75, 2093.0), (4.95, 2349.3), (5.15, 2793.8),
       (6.1, 1396.9), (6.35, 1760.0), (6.6, 2093.0), (7.2, 1760.0), (7.5, 2093.0), (7.8, 2793.8)]
for t0, f in mel: add(tone([f, 2*f], 0.6, 5, 0.03), t0)
for t0, f in [(1.3, 349.2), (6.05, 349.2), (6.9, 466.2), (7.5, 523.3)]: add(tone([f, 2*f], 1.0, 2.5, 0.05), t0)
add(chirp(600, 900, 0.2, 0.09), T_LOOK + 0.05); add(chirp(900, 650, 0.3, 0.08), T_LOOK + 0.35)     # "where…?"
add(chirp(900, 700, 0.6, 0.08, vib=110), T_SHK0); add(whoosh(0.5, 0.05, 6), T_SHK0)             # brrr
add(whoosh(0.3, 0.12, 25), T_BAG); add(thud(0.3, 0.45, 120), T_BAGL)                            # bag drop
add(chirp(1400, 1800, 0.15, 0.1), T_BAGL + 0.02)                                                # startled "eep"
for k in range(4): add(thud(0.08, 0.06, 300), T_ROLL0 + 0.22*k)                                # apples roll
add(tone([2637, 3136, 3951], 0.8, 4, 0.05), T_CRY)                                              # crystal sparkle
add(chirp(500, 300, 0.12, 0.12), T_HI - 0.1); add(chirp(700, 1300, 0.22, 0.12), T_HI + 0.05); add(chirp(1100, 1500, 0.2, 0.1), T_HI + 0.35)
add(thud(0.15, 0.15, 200), T_HI + 0.5)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day019.mp4"], check=True)
print("ok")
