# Day 013 compose: The present – texts, snowflakes, sparkles, heart burst, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_D1 = 0.4
S1 = (1.3, 2.2); S2 = (3.2, 4.2); T_WOW = 4.25; T_TAG = 5.15; T_GASP = 5.75; T_OFFER = 5.95; T_POP = 6.35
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






rs = __import__("random").Random(13)
FLAKES = [(rs.uniform(0, W), rs.uniform(-200, H), rs.uniform(4, 10), rs.uniform(40, 110), rs.uniform(0, 6.28)) for _ in range(45)]
SPARK = [(rs.uniform(-170, 170), rs.uniform(-170, 150), rs.uniform(14, 26), rs.uniform(0, 0.2)) for _ in range(9)]
CX, CY = 540, 1330                      # box in her arms
OX, OY = 540, 1180                      # box top when offered
HEARTS = [(rs.uniform(-1, 1)*700, -rs.uniform(900, 1700), rs.uniform(26, 50), rs.choice([(255, 140, 200), (255, 190, 230), (200, 160, 255), (255, 215, 120)]), rs.uniform(0, 0.25)) for _ in range(22)]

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
    for dx, dy, r, dl in SPARK:                                   # sparkle when the box lands
        u = t - T_D1 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, CX + dx*(1 + u), CY - 60 + dy*(1 + u), r*(1 - 0.4*u), (255, 235, 170, int(255*al)))
    for vx, vy, r, col, dl in HEARTS:                             # heart burst when the lid pops
        u = t - T_POP - dl
        if 0 <= u < 1.6:
            x = OX + vx*u*0.8; y = OY + vy*u + 900*u*u; al = 1 - ss((u - 1.1)/0.5)
            heart(d, x, y + 2, r + 6, (42, 22, 80, int(240*al))); heart(d, x, y, r, col + (int(255*al),))
    for k in range(6):                                            # warm twinkles at the end
        u = t - 7.0 - 0.18*k
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, 540 + (-330, 320, -260, 280, 0, -120)[k], 640 + (0, 60, 260, 230, -90, 120)[k], 22, (255, 250, 210, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.0)); im.alpha_composite(L2)
    text(im, (W//2, 250), "A present!", ImageFont.truetype(FR, 96), (255, 255, 255), win(t, 0.1, S1[0] + 0.1, 0.05, 0.15))
    pop_text(im, t, S1[0] + 0.1, "*shake shake*", W//2, 960, 70, 0.8)
    text(im, (W//2, 250), "Is it… a cookie?", ImageFont.truetype(FR, 90), (255, 255, 255), win(t, S1[1], S2[0] + 0.1, 0.05, 0.15))
    pop_text(im, t, S2[0] + 0.15, "*rattle rattle*", W//2 - 170, 900, 66, 0.85)
    pop_text(im, t, T_WOW, "…A BIG cookie?!", W//2, 250, 92, T_TAG - T_WOW + 0.05)
    text(im, (W//2, 250), "Wait… the tag says…", ImageFont.truetype(FR, 84), (255, 255, 255), win(t, T_TAG + 0.05, T_OFFER, 0.05, 0.1))
    pop_text(im, t, T_OFFER, "It's for YOU!", W//2, 250, 110, 5.0)
    text(im, (W//2, 395), "Merry Christmas!", ImageFont.truetype(FR, 76), (255, 225, 240), ss((t - 6.9)/0.25))
    text(im, (W//2, 1700), "What's inside? Take a guess!", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.2)/0.4))
    text(im, (W//2, 1820), "nomi · day 13", fTag, (200, 190, 240), 0.55)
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
# soft wintery music-box tune (G major, own)
mel = [(0.0, 784.0), (0.5, 987.8), (1.0, 1174.7), (1.5, 987.8), (2.0, 1046.5), (2.5, 880.0), (3.0, 987.8), (3.5, 784.0),
       (6.9, 784.0), (7.3, 987.8), (7.7, 1174.7), (8.1, 1568.0)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 196.0), (1.1, 246.9), (2.1, 220.0), (3.1, 196.0), (6.4, 196.0), (7.4, 293.7)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)

def rattle(L, v, rate):
    out = np.zeros(int(SR*L), np.float32); k = 0.0
    while k < L - 0.05:
        tl = np.arange(int(SR*0.05))/SR; nz = rng.standard_normal(len(tl)).astype(np.float32)
        nz = np.convolve(nz, np.ones(4)/4, mode="same")
        i = int(k*SR); seg = (v*np.exp(-tl*70)*nz).astype(np.float32); out[i:i+len(seg)] += seg[:len(out)-i]; k += 1/rate
    return out
add(chirp(1200, 500, 0.3, 0.08), 0.05); add(thud(0.25, 0.25, 160), T_D1); add(chirp(600, 1000, 0.18, 0.12), T_D1 + 0.02)
add(tone([1568, 2093], 0.4, 7, 0.06), T_D1 + 0.05)
add(rattle(S1[1] - S1[0] - 0.2, 0.25, 9), S1[0] + 0.1)
add(chirp(420, 620, 0.25, 0.07), S1[1] + 0.15)                                      # "hmm?"
add(rattle(S2[1] - S2[0] - 0.2, 0.35, 13), S2[0] + 0.15)
add(chirp(500, 1400, 0.3, 0.1), T_WOW)                                              # wow
add(chirp(700, 600, 0.12, 0.04), T_TAG + 0.2); add(chirp(650, 560, 0.12, 0.04), T_TAG + 0.4)
add(chirp(500, 1300, 0.2, 0.12), T_GASP)                                            # gasp
tl = np.arange(int(SR*0.5))/SR
add((0.25*np.exp(-tl*6)*np.sin(2*np.pi*(180 + 260*np.exp(-tl*8))*tl*(1 + 0.15*np.sin(2*np.pi*14*tl)))).astype(np.float32), T_POP)  # BOING
for k, f in enumerate((1318.5, 1568, 1760, 2093, 2637)): add(tone([f, 2*f], 0.5, 6, 0.06), T_POP + 0.06*k)
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.0 + 0.13*k)                   # happy giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day013.mp4"], check=True)
print("ok")
