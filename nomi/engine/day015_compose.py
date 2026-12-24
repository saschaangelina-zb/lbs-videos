# Day 015 compose: Waiting for Santa (bedroom, Christmas Eve) – texts, z's, sparkles, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_H1 = 0.4
NODS = [(1.1, 2.0), (2.55, 3.7)]; T_SLEEP = 4.25; T_DEEP = 5.2; T_G1 = 6.35
def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.3, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

def text(im, xy, s, font, col, al, glow=(170, 140, 255), sw=None):
    # Nomi style: soft rounded font, thick dark-violet outline, gentle glow
    if al <= 0.01: return
    sw = sw or max(6, font.size//9)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text(xy, s, font=font, fill=glow + (int(150*al),), anchor="mm", stroke_width=sw+8, stroke_fill=glow + (int(150*al),))
    L = L.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(L)
    d.text((xy[0], xy[1]+6), s, font=font, fill=(20, 8, 45, int(160*al)), anchor="mm", stroke_width=sw, stroke_fill=(20, 8, 45, int(160*al)))
    d.text(xy, s, font=font, fill=col + (int(255*al),), anchor="mm", stroke_width=sw, stroke_fill=(42, 22, 80, int(255*al)))
    im.alpha_composite(L)

def pop_text(im, t, t0, s, x, y, size, dur=0.9):
    u = t - t0
    if u < 0 or u > dur: return
    pop = 1 + 0.35*math.exp(-u*12)
    text(im, (x, y), s, ImageFont.truetype(FR, int(size*pop)), (255, 255, 255), win(t, t0, t0+dur, 0.03, 0.3))


def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = math.pi/4*k - math.pi/2; rr = r if k % 2 == 0 else r*0.38
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d.polygon(pts, fill=col)


def heart(d, cx, cy, r, col):
    pts = []
    for k in range(40):
        a = 2*math.pi*k/40
        x = 16*math.sin(a)**3; y = 13*math.cos(a) - 5*math.cos(2*a) - 2*math.cos(3*a) - math.cos(4*a)
        pts.append((cx + r*x/16, cy - r*y/16))
    d.polygon(pts, fill=col)







rs = __import__("random").Random(15)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames15"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
SPARK = [(rs.uniform(-150, 150), rs.uniform(-120, 60), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(8)]

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"gift": [926, 1200], "head": [700, 640]})
    gx, gy = tr["gift"]; hx, hy = tr["head"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for dx, dy, r, dl in SPARK:                                   # sparkle when the hat lands + when the present lands
        for t0, cx, cy in ((T_H1, 540, 560), (T_G1, gx, gy - 30)):
            u = t - t0 - dl
            if 0 <= u < 0.7:
                al = math.sin(math.pi*u/0.7); star(d, cx + dx*(1 + u), cy + dy*(1 + u), r*(1 - 0.4*u), (255, 235, 170, int(255*al)))
    for k in range(6):                                            # warm twinkles at the end
        u = t - 7.0 - 0.18*k
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, 540 + (-330, 320, -260, 280, 0, -120)[k], 640 + (0, 60, 260, 230, -90, 120)[k], 22, (255, 250, 210, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2.0)); im.alpha_composite(L2)
    # z's float up from the right side of her head while she sleeps
    for k in range(9):
        t0 = T_SLEEP + 0.5 + 0.45*k; u = t - t0
        if 0 <= u < 1.6:
            al = math.sin(math.pi*u/1.6)
            text(im, (int(hx + 40 + 90*u + 15*math.sin(u*4)), int(hy - 40 - 170*u)), "z" if k % 2 else "Z", ImageFont.truetype(FR, int(46 + 26*u)), (235, 225, 255), al)
    text(im, (W//2, 250), "Waiting for Santa…", ImageFont.truetype(FR, 92), (255, 255, 255), win(t, 0.1, NODS[0][1], 0.05, 0.15))
    pop_text(im, t, NODS[0][1], "I'm up!", W//2, 250, 108, 0.95)
    pop_text(im, t, NODS[1][1], "Still up!!", W//2, 250, 108, 0.95)
    text(im, (W//2, 250), "Zzz…", ImageFont.truetype(FR, 104), (255, 255, 255), win(t, T_SLEEP + 0.4, T_G1 - 0.1, 0.25, 0.2))
    pop_text(im, t, T_G1 - 0.02, "*jingle*", gx - 60, gy - 190, 66, 0.8)
    pop_text(im, t, T_G1 + 0.55, "Merry Christmas, Nomi.", W//2, 250, 86, 5.0)
    text(im, (W//2, 1700), "Did YOU stay up for Santa?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.1)/0.4))
    text(im, (W//2, 1820), "nomi · day 15", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(15)
def thud(L, v, f=110):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)).astype(np.float32), np.ones(40)/40, mode="same")
    return (v*np.exp(-tl*18)*(0.6*np.sin(2*np.pi*f*tl) + 2.0*nz)).astype(np.float32)
def whoosh(L, v, smooth=30):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(smooth)/smooth, mode="same")
    return (v*np.sin(np.pi*tl/L)**1.5*nz).astype(np.float32)
def slurp(L, v):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(12)/12, mode="same")
    am = 0.5 + 0.5*np.sin(2*np.pi*(18 + 10*tl/L)*tl)
    return (v*np.sin(np.pi*tl/L)*am*nz).astype(np.float32)
# soft lullaby music box (own, C major), slower when she falls asleep
mel = [(0.1, 1046.5), (0.55, 1318.5), (1.0, 1568.0), (1.45, 1318.5), (2.4, 1396.9), (2.85, 1318.5), (3.3, 1174.7), (3.75, 1046.5),
       (4.6, 784.0), (5.3, 880.0), (6.0, 784.0), (6.9, 1046.5), (7.3, 1318.5), (7.7, 1568.0), (8.1, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.6, 5, 0.03), t0)
for t0, f in [(0.1, 261.6), (1.1, 349.2), (2.4, 261.6), (3.4, 196.0), (4.6, 261.6), (6.9, 261.6), (7.6, 392.0)]: add(tone([f, 2*f], 1.0, 2.5, 0.05), t0)
add(chirp(1200, 500, 0.3, 0.07), 0.05); add(thud(0.18, 0.12, 200), T_H1); add(chirp(700, 1100, 0.15, 0.08), T_H1 + 0.03)  # soft hat plop
for t0, tj in NODS:
    add(chirp(500, 300, tj - t0, 0.03), t0)                          # sleepy sigh while nodding
    add(chirp(600, 1400, 0.12, 0.11), tj); add(tone([1568, 2349], 0.25, 14, 0.05), tj)   # jolt awake
for k in range(4): add(chirp(260, 200, 0.9, 0.05), T_SLEEP + 0.6 + 1.15*k)          # tiny snores
add(chirp(1500, 700, 0.3, 0.06), T_G1 - 0.3); add(thud(0.2, 0.18, 150), T_G1)
for k in range(6): add(tone([2637, 3951], 0.35, 10, 0.045), T_G1 + 0.04 + 0.09*k)    # jingle bells (own)
add(chirp(500, 800, 0.35, 0.05), T_G1 + 0.6)                                       # sleepy happy "mmm"
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day015.mp4"], check=True)
print("ok")
