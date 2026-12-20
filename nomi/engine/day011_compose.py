# Day 011 compose: Nomi's tree needs a star – texts, snowflakes, sparkles, hearts, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_T1 = 0.4
TH1 = (0.95, 1.2, 1.85); T_ALM = 1.9
TH2 = (2.45, 2.75, 3.2); T_TIP, T_BONK, T_CATCH = 3.65, 4.0, 4.3
T_EARS = 4.55
TH3 = (5.0, 5.3, 5.75, 6.35); T_LIGHTS = 6.45; T_GIG = 6.9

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
SX, SY = 425, 600    # star on her head on screen (approx.)
TREE = [(840 + rs.uniform(-60, 60), rs.uniform(760, 1380)) for _ in range(10)]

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
    # sparkles when the star lands on her head
    for dx, dy, r, dl in SPARK:
        u = t - TH3[3] - dl
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, SX + dx*(1 + u), SY + dy*(1 + u), r*(1 - 0.4*u), (255, 240, 170, int(255*al)))
    # tree twinkles
    for k, (x, y) in enumerate(TREE):
        u = t - T_LIGHTS - 0.08*k
        if u > 0:
            al = ss(u/0.3)*(0.55 + 0.45*math.sin(t*6 + k*1.9)); star(d, x, y, 16 + 4*math.sin(t*5 + k), (255, 245, 200, int(230*al)))
    # hearts float up at the end
    for x, y, r, dl in HEARTS:
        u = t - T_GIG - 0.3 - dl
        if 0 <= u < 1.4:
            al = math.sin(math.pi*u/1.4); yy = y - 170*u
            heart(d, x, yy + 3, r + 6, (42, 22, 80, int(200*al))); heart(d, x, yy, r, (255, 120, 170, int(255*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.5)); im.alpha_composite(L2)
    text(im, (W//2, 250), "Nomi's tree needs a star!", ImageFont.truetype(FR, 78), (255, 255, 255), win(t, 0.1, TH1[2] + 0.05, 0.05, 0.2))
    pop_text(im, t, T_ALM, "Almost…", W//2, 1440, 100, 0.85)
    pop_text(im, t, TH2[2] + 0.05, "Yes!!", W//2, 250, 100, 0.45)
    pop_text(im, t, T_TIP + 0.05, "Nooo!", W//2, 250, 110, 0.4)
    pop_text(im, t, T_BONK, "*bonk*", W//2 - 120, 420, 84, 0.55)
    pop_text(im, t, T_EARS, "One more try…", W//2, 250, 78, 0.75)
    pop_text(im, t, TH3[2] - 0.1, "…Where did it go?", W//2, 250, 72, 0.65)
    text(im, (W//2, 250), "…I'm the star now!", ImageFont.truetype(FR, 96), (255, 255, 255), ss((t - T_GIG + 0.25)/0.15))
    text(im, (W//2, 1560), "What's on top of YOUR tree?", ImageFont.truetype(FR, 62), (235, 220, 255), ss((t - 7.3)/0.4))
    text(im, (W//2, 1820), "nomi · day 11", fTag, (200, 190, 240), 0.55)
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
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 196.0), (1.1, 246.9), (2.1, 220.0), (3.1, 196.0)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
for k in range(10): add(tone([3520 + 300*(k % 2)], 0.12, 30, 0.012), 0.1 + 0.4*k)
add(chirp(900, 300, 0.3, 0.08), 0.05); add(thud(0.3, 0.35), T_T1)                 # tree drops in
for tw, tr in ((TH1[0], TH1[1]), (TH2[0], TH2[1]), (TH3[0], TH3[1])):
    add(chirp(300, 480, 0.2, 0.08), tw); add(chirp(500, 1300, 0.3, 0.1), tr)          # wind-up, throw whoosh
add(tone([1318.5], 0.2, 14, 0.08), TH1[2]); add(chirp(500, 260, 0.35, 0.18), T_ALM)   # catch, "almost" bloop
add(tone([1568, 2093], 0.5, 6, 0.09), TH2[2])                                     # ting on top
add(chirp(400, 480, 0.4, 0.07, vib=40), T_TIP - 0.3)                              # wobble
add(chirp(620, 200, 0.45, 0.2, vib=20), T_TIP); add(thud(0.2, 0.3, 300), T_BONK)  # nooo + bonk
add(tone([1318.5], 0.2, 14, 0.08), T_CATCH)
add(chirp(300, 520, 0.3, 0.1), T_EARS)                                            # determined
add(chirp(1500, 500, 0.55, 0.09), TH3[2] + 0.05)                                  # falling whistle
add(tone([1568, 2093, 2637], 0.9, 4, 0.1), TH3[3])                                # ting on her head
add(tone([587.3, 740.0, 880.0, 1174.7], 2.0, 1.6, 0.06), T_LIGHTS)                # lights on
for k in range(8): add(tone([2093 + 250*(k % 3)], 0.3, 12, 0.025), T_LIGHTS + 0.12*k)
for k in range(4): add(chirp(700, 950, 0.09, 0.06), T_GIG + 0.12*k)               # giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day011.mp4"], check=True)
print("ok")
