# Day 020 compose: Nomi's first lemon (kitchen) – texts, juice drops, sour shiver lines, sparkles, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_D1 = 0.4
BITE1 = (0.85, 1.12); SOUR1 = (1.15, 2.55); T_LOOK = 2.65; T_AGAIN = 3.75
BITE2 = (4.45, 4.72); SOUR2 = (4.75, 6.25); T_END = 6.35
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







rs = __import__("random").Random(20)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames20"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
DROPS = [(rs.uniform(-1, 1), rs.uniform(0.6, 1.3), rs.uniform(9, 16)) for _ in range(12)]
SPARK = [(rs.uniform(-150, 150), rs.uniform(-120, 60), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(8)]
JUICE = (255, 225, 60); SOURC = (200, 240, 90)

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"lemon": [540, 1250], "mouth": [540, 1000], "head": [540, 640]})
    lx, ly = tr["lemon"]; ox, oy = tr["mouth"]; hx, hy = tr["head"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # juice drops spray up from the bite
    for k, B in enumerate((BITE1, BITE2)):
        for j, (vx, sp, r) in enumerate(DROPS[: 7 + 5*k]):
            u = t - B[1] + 0.03 - 0.015*j
            if 0 <= u < 0.6:
                al = 1 - u/0.6
                x = ox + vx*260*u*(1 + 0.4*k); y = oy + 30 - 700*sp*u + 1500*u*u
                d.ellipse((x - r, y - r*1.25, x + r, y + r*1.25), fill=JUICE + (int(235*al),))
    # sour shiver lines on both sides of her body + little sour "zigzags" above her head
    for S, big in ((SOUR1, 0), (SOUR2, 1)):
        if S[0] <= t < S[1]:
            al = win(t, S[0], S[1], 0.05, 0.3)
            for sg in (-1, 1):
                for k in range(3 + big):
                    x0 = hx + sg*(330 + 25*k) + 9*math.sin(t*90 + k); y0 = hy + 240 + 100*k
                    d.line([(x0, y0), (x0 + sg*60, y0 - 22)], fill=SOURC + (int(255*al),), width=12 + 3*big)
            for k in range(3):
                x0 = hx - 90 + 90*k; y0 = hy - 120 - 20*math.sin(t*20 + k)
                pts = [(x0 + (12 if m % 2 else -12)*(1 + 0.5*big), y0 - 26*m) for m in range(4)]
                d.line(pts, fill=SOURC + (int(255*al),), width=9, joint="curve")
    for dx, dy, r, dl in SPARK:                                   # sparkle when the "crystal" lands
        u = t - 0.4 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, lx + dx*(1 + u), ly - 60 + dy*(1 + u), r*(1 - 0.4*u), (255, 240, 150, int(255*al)))
    for k in range(6):                                            # hearts at the end
        u = t - 6.6 - 0.18*k
        if 0 <= u < 0.9:
            al = math.sin(math.pi*u/0.9)
            heart(d, 540 + (-330, 320, -260, 280, -60, 120)[k], 680 + (0, 60, 260, 230, -90, -60)[k] - 60*u, 26, (255, 150, 200, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2.0)); im.alpha_composite(L2)
    text(im, (W//2, 250), "A yellow crystal?!", ImageFont.truetype(FR, 96), (255, 255, 255), win(t, 0.1, BITE1[0] + 0.1, 0.05, 0.12))
    pop_text(im, t, BITE1[1] - 0.06, "*CHOMP*", W//2 + 260, 1000, 70, 0.55)
    pop_text(im, t, SOUR1[0], "SOUR!!!", W//2, 250, 130, SOUR1[1] - SOUR1[0] + 0.05)
    text(im, (W//2, 250), "…Not a crystal.", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_LOOK + 0.05, T_AGAIN, 0.08, 0.1))
    text(im, (W//2, 250), "…One more bite.", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_AGAIN + 0.05, BITE2[0] + 0.05, 0.08, 0.1))
    pop_text(im, t, BITE2[1] - 0.06, "*CHOMP*", W//2 - 260, 1000, 70, 0.55)
    pop_text(im, t, SOUR2[0], "SOOOUR!!!", W//2, 250, 140, SOUR2[1] - SOUR2[0] + 0.05)
    pop_text(im, t, T_END + 0.2, "…I love it!", W//2, 250, 116, 5.0)
    text(im, (W//2, 1700), "What should Nomi taste next?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.0)/0.4))
    text(im, (W//2, 1820), "nomi · day 20", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(14)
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
def crunch(L, v):
    tl = np.arange(int(SR*L))/SR
    nz = rng.standard_normal(len(tl)).astype(np.float32)
    am = (np.sin(2*np.pi*35*tl) > 0.2).astype(np.float32)
    return (v*np.exp(-tl*10)*am*np.convolve(nz, np.ones(6)/6, mode="same")).astype(np.float32)
# bright playful music-box tune (C major, own)
mel = [(0.0, 1046.5), (0.3, 1318.5), (0.6, 1568.0), (2.7, 1174.7), (3.0, 1046.5), (3.3, 987.8), (3.8, 1046.5), (4.1, 1174.7),
       (6.5, 1046.5), (6.8, 1318.5), (7.1, 1568.0), (7.45, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.45, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 261.6), (2.7, 196.0), (3.8, 220.0), (6.4, 261.6), (7.1, 392.0)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
add(chirp(1300, 500, 0.3, 0.08), 0.05); add(thud(0.18, 0.18, 200), 0.4); add(tone([2093, 3136], 0.4, 10, 0.06), 0.42)   # lands + sparkle
add(chirp(600, 1100, 0.18, 0.1), 0.45)                                                       # "ooh!"
for B in (BITE1, BITE2): add(crunch(0.22, 0.5), B[1] - 0.06); add(thud(0.12, 0.15, 160), B[1] - 0.06)
for S, v in ((SOUR1, 0.1), (SOUR2, 0.13)):                                                     # sour: wobbly high squeal + boing
    add(chirp(1500, 1900, S[1] - S[0] - 0.4, v, vib=160), S[0] + 0.05)
    add(chirp(300, 900, 0.25, 0.12), S[0])
add(chirp(500, 380, 0.4, 0.07), T_LOOK + 0.1)                                                  # "hmm"
add(chirp(400, 700, 0.25, 0.06), T_AGAIN + 0.05)
for k in range(5): add(chirp(260, 520, 0.08, 0.1), SOUR2[0] + 0.28*k + 0.2)                  # jitter hops
add(chirp(400, 900, 0.3, 0.06), T_END + 0.1)                                                   # happy "mmm"
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.3 + 0.13*k)                               # giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day020.mp4"], check=True)
print("ok")
