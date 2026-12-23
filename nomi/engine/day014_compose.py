# Day 014 compose: Hot cocoa (kitchen) – texts, steam, blow puffs, sparkles, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_D1 = 0.4
SIP1 = (0.85, 1.2); HOT1 = (1.2, 2.2); B1 = (2.35, 3.15); SIP2 = (3.25, 3.6); HOT2 = (3.6, 4.4)
B2 = (4.55, 5.45); T_M = 5.3; T_ML = 5.9; SIP3 = (6.15, 6.75); T_END = 6.85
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







rs = __import__("random").Random(14)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames14"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
STEAM = [(rs.uniform(-60, 60), rs.uniform(0, 1), rs.uniform(10, 18), rs.uniform(0, 6.28)) for _ in range(10)]
PUFF = [(rs.uniform(-0.5, 0.5), rs.uniform(0.6, 1.2), rs.uniform(18, 34)) for _ in range(9)]
SPARK = [(rs.uniform(-150, 150), rs.uniform(-120, 60), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(8)]

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"mug": [540, 1180], "marsh": [540, 1180], "mouth": [540, 1000]})
    mx, my = tr["mug"]; ox, oy = tr["mouth"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # steam: soft wisps rising from the cocoa until she finally drinks it; blown away on the blows
    blowk = max(win(t, B1[0] + 0.2, B1[1] + 0.3, 0.1, 0.3), 1.6*win(t, B2[0] + 0.3, B2[1] + 0.4, 0.1, 0.3))
    st_al = (1 - ss((t - T_END)/0.4)) * (1 - min(1, blowk)) * ss((t - 0.4)/0.3)
    for dx, ph0, r, ph in STEAM:
        u = (t*0.55 + ph0) % 1.0
        x = mx + dx*0.6 + 30*math.sin(t*2.2 + ph + u*5); y = my - 20 - u*170
        al = st_al*math.sin(math.pi*u)*0.32
        if al > 0.02: d.ellipse((x - r*(1 + u), y - r*(1 + u), x + r*(1 + u), y + r*(1 + u)), fill=(255, 255, 255, int(255*al)))
    # blow puffs: little air clouds from her mouth towards the mug
    for k, (B, n) in enumerate(((B1, 5), (B2, 9))):
        for j in range(n):
            vx, sp, r = PUFF[j]; u = t - B[0] - 0.25 - 0.07*j
            if 0 <= u < 0.6:
                al = math.sin(math.pi*u/0.6)*0.35
                x = ox + vx*200*u*(1 + k); y = oy + 40 + 260*sp*u*(1 + 0.6*k)
                rr = r*(0.6 + u)*(1 + 0.5*k)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(240, 245, 255, int(200*al)))
    for dx, dy, r, dl in SPARK:                                   # sparkle when the mug lands + when she sips the perfect sip
        for t0, cx, cy in ((T_D1, mx, my - 40), (T_END + 0.2, 540, 760)):
            u = t - t0 - dl
            if 0 <= u < 0.7:
                al = math.sin(math.pi*u/0.7); star(d, cx + dx*(1 + u), cy + dy*(1 + u), r*(1 - 0.4*u), (255, 235, 170, int(255*al)))
    for k in range(6):                                            # warm twinkles at the end
        u = t - 7.1 - 0.18*k
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, 540 + (-330, 320, -260, 280, 0, -120)[k], 640 + (0, 60, 260, 230, -90, 120)[k], 22, (255, 250, 210, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2.0)); im.alpha_composite(L2)
    text(im, (W//2, 250), "Cocoa!", ImageFont.truetype(FR, 104), (255, 255, 255), win(t, 0.1, SIP1[0] + 0.15, 0.05, 0.15))
    pop_text(im, t, HOT1[0], "HOT HOT HOT!", W//2, 250, 104, HOT1[1] - HOT1[0] + 0.1)
    pop_text(im, t, B1[0] + 0.2, "*blow*", W//2 + 250, 1000, 70, 0.8)
    pop_text(im, t, HOT2[0], "Still hot!", W//2, 250, 100, HOT2[1] - HOT2[0] + 0.1)
    pop_text(im, t, B2[0] + 0.25, "*BLOOOW*", W//2 + 200, 1000, 84, 0.95)
    pop_text(im, t, T_ML, "*plop*", W//2 + 220, 560, 70, 0.75)
    pop_text(im, t, T_END + 0.25, "…Perfect.", W//2, 250, 112, 5.0)
    text(im, (W//2, 1700), "How do YOU like your cocoa?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.3)/0.4))
    text(im, (W//2, 1820), "nomi · day 14", fTag, (200, 190, 240), 0.55)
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
# cozy music-box tune (F major, own)
mel = [(0.0, 698.5), (0.45, 880.0), (0.9, 1046.5), (1.35, 880.0), (2.3, 932.3), (2.75, 880.0), (3.2, 784.0), (3.65, 698.5),
       (7.0, 698.5), (7.35, 880.0), (7.7, 1046.5), (8.05, 1396.9)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 174.6), (1.1, 233.1), (2.3, 174.6), (3.3, 261.6), (6.9, 174.6), (7.5, 261.6)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
add(chirp(1200, 500, 0.3, 0.08), 0.05); add(thud(0.2, 0.2, 170), T_D1); add(tone([2093, 3136], 0.35, 12, 0.07), T_D1)   # clink
add(chirp(600, 1000, 0.18, 0.1), T_D1 + 0.03)
for S in (SIP1, SIP2, SIP3): add(slurp(S[1] - S[0], 0.18), S[0] + 0.05)
for k in range(6): add(chirp(800 + 120*k, 1500 + 120*k, 0.13, 0.09), HOT1[0] + 0.15*k)          # HOT HOT HOT
for k in range(3): add(chirp(900, 1500, 0.14, 0.08), HOT2[0] + 0.18*k)
add(whoosh(0.6, 0.35), B1[0] + 0.25); add(whoosh(0.9, 0.6, 18), B2[0] + 0.3)
add(chirp(500, 1500, 0.35, 0.08), T_M)                                                        # zoom up
add(thud(0.25, 0.3, 120), T_ML); add(chirp(300, 180, 0.15, 0.1), T_ML)                         # plop
add(chirp(400, 900, 0.3, 0.06), T_END + 0.1)                                                   # happy "mmm"
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.3 + 0.13*k)                               # giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day014.mp4"], check=True)
print("ok")
