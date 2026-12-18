# Day 009 compose: Nomi builds her first snowman – texts, snowflakes, sparkles, hearts, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_B1 = 0.45
H1 = (0.95, 1.3, 1.75, 2.05, 2.25)
H2 = (2.75, 3.1, 3.75, 4.05, 4.25)
T_EARS, H3_LAND = 4.35, 4.95
T_DECO = (5.55, 5.75, 5.95, 6.1)
T_GASP, T_HOP = 6.25, 6.6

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




rs = __import__("random").Random(9)
FLAKES = [(rs.uniform(0, W), rs.uniform(-200, H), rs.uniform(4, 10), rs.uniform(40, 110), rs.uniform(0, 6.28)) for _ in range(45)]
SPARK = [(rs.uniform(-150, 150), rs.uniform(-160, 120), rs.uniform(14, 26), rs.uniform(0, 0.25)) for _ in range(9)]
HEARTS = [(rs.choice((rs.uniform(90, 300), rs.uniform(780, 990))), rs.uniform(650, 1050), rs.uniform(26, 42), rs.uniform(0, 0.6)) for _ in range(10)]
SX, SY = 840, 1140   # snowman head on screen (approx.)

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # gentle snowfall over the whole video
    for x, y, r, sp, ph in FLAKES:
        yy = (y + sp*t) % (H + 200) - 100; xx = x + 25*math.sin(t*1.3 + ph)
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, 170))
    # sparkles when the decorations pop on
    for dx, dy, r, dl in SPARK:
        u = t - T_DECO[0] - dl
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, SX + dx*(1 + u), SY + dy*(1 + u), r*(1 - 0.4*u), (255, 240, 170, int(255*al)))
    # hearts float up at "Twins!!"
    for x, y, r, dl in HEARTS:
        u = t - T_HOP - dl
        if 0 <= u < 1.4:
            al = math.sin(math.pi*u/1.4); yy = y - 170*u
            heart(d, x, yy + 3, r + 6, (42, 22, 80, int(200*al))); heart(d, x, yy, r, (255, 120, 170, int(255*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.5)); im.alpha_composite(L2)
    text(im, (W//2, 250), "Nomi's first snowman!", ImageFont.truetype(FR, 80), (255, 255, 255), win(t, 0.1, H2[0], 0.05, 0.2))
    pop_text(im, t, H1[3] - 0.05, "Oops.", W//2, 1440, 100, 1.0)
    pop_text(im, t, H2[0] + 0.45, "*holds very still*", W//2, 250, 70, 1.25)
    pop_text(im, t, H2[3] - 0.05, "Nooo!", W//2, 1440, 110, 1.0)
    pop_text(im, t, T_EARS + 0.1, "One more try…", W//2, 250, 78, 0.65)
    pop_text(im, t, H3_LAND + 0.15, "It stays!!", W//2, 250, 100, 1.2)
    text(im, (W//2, 250), "Wait… Twins!!", ImageFont.truetype(FR, 104), (255, 255, 255), ss((t - T_GASP)/0.15)*(1 + 0*t))
    text(im, (W//2, 1560), "Can you name her snowman?", ImageFont.truetype(FR, 64), (235, 220, 255), ss((t - 7.1)/0.4))
    text(im, (W//2, 1820), "nomi · day 9", fTag, (200, 190, 240), 0.55)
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
mel = [(0.0, 784.0), (0.5, 987.8), (1.0, 1174.7), (1.5, 987.8), (2.0, 1046.5), (2.5, 880.0), (3.0, 987.8), (3.5, 784.0)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.032), t0 + 0.1)
for t0, f in [(0.1, 196.0), (1.1, 246.9), (2.1, 220.0), (3.1, 196.0)]: add(tone([f, 2*f], 0.9, 3, 0.055), t0)
# sleigh-bell-ish shimmer
for k in range(10): add(tone([3520 + 300*(k % 2)], 0.12, 30, 0.012), 0.1 + 0.4*k)
add(chirp(900, 300, 0.35, 0.08), 0.1); add(thud(0.3, 0.35), T_B1)                 # base falls, soft snow thud
for H in (H1, H2):
    add(chirp(1000, 400, 0.35, 0.07), H[0]); add(thud(0.25, 0.25, 160), H[1])
    add(rumble(H[4] - H[2] + 0.6, 1.2), H[2])                                     # rolling
    add(thud(0.2, 0.2, 140), H[4])
add(chirp(500, 260, 0.35, 0.18), H1[3])                                          # "oops" bloop
add(chirp(620, 200, 0.6, 0.2, vib=20), H2[3])                                    # "nooo" slide
add(chirp(400, 480, 0.25, 0.08, vib=40), H2[1] + 0.3)                            # holding still, tiny tremble
add(chirp(300, 520, 0.3, 0.1), T_EARS)                                           # determined
add(chirp(1000, 400, 0.35, 0.07), 4.6); add(thud(0.25, 0.25, 160), H3_LAND)
add(tone([523.3, 659.3, 784.0], 0.8, 3, 0.07), H3_LAND + 0.15)                   # it stays!
for k, td in enumerate(T_DECO): add(tone([1046.5*(1.12**k), 1568*(1.12**k)], 0.3, 10, 0.06), td)   # pops
add(chirp(500, 1100, 0.18, 0.15), T_GASP)                                        # gasp
add(chirp(400, 700, 0.2, 0.15), T_HOP); add(tone([660, 990], 0.25, 14, 0.12), T_HOP + 0.5)
add(tone([587.3, 740.0, 880.0, 1174.7], 1.8, 1.8, 0.06), T_HOP + 0.05)
for k in range(5): add(tone([2093 + 250*(k % 3)], 0.3, 12, 0.025), T_HOP + 0.3 + 0.18*k)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day009.mp4"], check=True)
print("ok")
