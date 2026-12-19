# Day 010 compose: snowball fight with the viewer – texts, snowflakes, snow puffs, hearts, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
B1 = (0.0, 0.4); T_HEY = 1.45
B2 = (2.1, 2.55, 3.0); T_DUCK0, T_DUCK1 = 2.2, 2.75; T_MISS = 2.95
T_SCOOP = 3.65; T_WIND, T_THROW, T_PLOP = 4.0, 4.5, 4.85; T_SHORT = 5.15
B3 = (6.0, 6.45); T_GIG, T_HOP = 6.85, 7.25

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





rs = __import__("random").Random(10)
FLAKES = [(rs.uniform(0, W), rs.uniform(-200, H), rs.uniform(4, 10), rs.uniform(40, 110), rs.uniform(0, 6.28)) for _ in range(45)]
PUFF = [(rs.uniform(0, 6.28), rs.uniform(90, 230), rs.uniform(12, 24)) for _ in range(10)]
HEARTS = [(rs.choice((rs.uniform(90, 300), rs.uniform(780, 990))), rs.uniform(650, 1050), rs.uniform(26, 42), rs.uniform(0, 0.6)) for _ in range(10)]
HITS = [(B1[1], 430, 960), (B3[1], 540, 650)]

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x, y, r, sp, ph in FLAKES:
        yy = (y + sp*t) % (H + 200) - 100; xx = x + 25*math.sin(t*1.3 + ph)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 170))
    for th, cx, cy in HITS:          # snow puff stars at the hits
        u = t - th
        if 0 <= u < 0.6:
            al = math.sin(math.pi*u/0.6)
            for a_, dist, r in PUFF:
                rr = dist*(0.4 + u*1.4)
                star(d, cx + rr*math.cos(a_), cy + 0.8*rr*math.sin(a_), r*(1 - 0.5*u), (255, 255, 255, int(230*al)))
    for x, y, r, dl in HEARTS:
        u = t - T_HOP - dl
        if 0 <= u < 1.4:
            al = math.sin(math.pi*u/1.4); yy = y - 170*u
            heart(d, x, yy + 3, r + 6, (42, 22, 80, int(200*al))); heart(d, x, yy, r, (255, 120, 170, int(255*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.5)); im.alpha_composite(L2)
    text(im, (W//2, 250), "Snowball fight with Nomi!", ImageFont.truetype(FR, 76), (255, 255, 255), win(t, 0.05, 2.05, 0.05, 0.2))
    pop_text(im, t, B1[1], "*SPLAT!*", W//2, 1440, 120, 1.0)
    pop_text(im, t, T_HEY, "Hey!", W//2, 1440, 120, 0.7)
    pop_text(im, t, T_MISS, "Ha! Missed me!", W//2, 250, 96, 0.75)
    pop_text(im, t, T_SCOOP, "My turn!", W//2, 250, 100, 0.75)
    pop_text(im, t, T_WIND + 0.05, "Take THIS!", W//2, 250, 100, 0.7)
    pop_text(im, t, T_PLOP + 0.05, "*plop*", 780, 1440, 80, 0.45)
    pop_text(im, t, T_SHORT, "…Arms too short.", W//2, 250, 90, 0.95)
    text(im, (W//2, 250), "Okay… You win!", ImageFont.truetype(FR, 100), (255, 255, 255), ss((t - T_GIG)/0.15))
    text(im, (W//2, 1560), "Who would win: you or Nomi?", ImageFont.truetype(FR, 62), (235, 220, 255), ss((t - 7.4)/0.4))
    text(im, (W//2, 1820), "nomi · day 10", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(3)
def thud(L, v, f=110):
    tl = np.arange(int(SR*L))/SR
    nz = rng.standard_normal(len(tl)).astype(np.float32)
    nz = np.convolve(nz, np.ones(40)/40, mode="same")
    return (v*np.exp(-tl*18)*(0.6*np.sin(2*np.pi*f*tl) + 2.0*nz)).astype(np.float32)
def rumble(L, v):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(120)/120, mode="same")
    return (v*np.sin(np.pi*tl/L)*nz*(1 + 0.5*np.sin(2*np.pi*9*tl))).astype(np.float32)
def whoosh(L, v):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(12)/12, mode="same")
    return (v*np.sin(np.pi*tl/L)**2*nz).astype(np.float32)
def splat(v):
    tl = np.arange(int(SR*0.35))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(6)/6, mode="same")
    return (v*np.exp(-tl*14)*(1.6*nz + 0.5*np.sin(2*np.pi*120*tl))).astype(np.float32)
# playful pizzicato-ish tune (C major, own)
mel = [(0.0, 523.3), (0.25, 659.3), (0.5, 784.0), (1.0, 659.3), (1.5, 698.5), (1.75, 659.3), (2.0, 587.3), (3.0, 523.3), (3.25, 587.3), (3.5, 659.3), (4.0, 784.0)]
for t0, f in mel: add(tone([f, 2*f], 0.3, 10, 0.03), t0 + 0.6)
for t0, f in [(0.6, 130.8), (1.6, 174.6), (2.6, 196.0), (3.6, 130.8), (4.6, 196.0)]: add(tone([f, 2*f], 0.5, 5, 0.05), t0)
add(whoosh(0.4, 0.25), B1[0]); add(splat(0.5), B1[1])
add(chirp(500, 900, 0.25, 0.18), T_HEY)                                          # "Hey!"
add(chirp(300, 200, 0.15, 0.12), T_DUCK0); add(whoosh(0.85, 0.3), B2[0])          # duck + whoosh over
add(chirp(400, 800, 0.12, 0.12), T_MISS); add(chirp(800, 600, 0.15, 0.12), T_MISS + 0.15)   # smug "ha-ha"
add(tone([1046.5, 1568], 0.25, 12, 0.08), T_SCOOP)                                # pop, snowball appears
add(chirp(250, 700, 0.5, 0.12), T_WIND)                                           # wind-up
add(whoosh(0.3, 0.2), T_THROW); add(thud(0.2, 0.25, 180), T_PLOP)                 # tiny plop
add(chirp(392, 370, 0.3, 0.1, vib=8), T_SHORT); add(chirp(349, 330, 0.3, 0.1, vib=8), T_SHORT + 0.32); add(chirp(311, 260, 0.7, 0.1, vib=10), T_SHORT + 0.64)   # sad wah-wah-wah
add(whoosh(0.45, 0.2), B3[0]); add(splat(0.35), B3[1])
for k in range(5): add(chirp(700 + 60*(k % 2), 950, 0.09, 0.12), T_GIG + 0.08*k)      # giggles
add(chirp(400, 700, 0.2, 0.15), T_HOP); add(tone([660, 990], 0.25, 14, 0.12), T_HOP + 0.5)
add(tone([523.3, 659.3, 784.0, 1046.5], 1.6, 2, 0.06), T_HOP + 0.05)
for k in range(5): add(tone([2093 + 250*(k % 3)], 0.3, 12, 0.025), T_HOP + 0.3 + 0.18*k)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day010.mp4"], check=True)
print("ok")
