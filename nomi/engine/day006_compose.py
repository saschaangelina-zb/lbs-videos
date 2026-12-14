# Day 006 compose: hug for you – texts, glass sheen + hearts on the squish, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
HOPS = [(1.0, 1.55), (1.8, 2.35)]
T_WIND, T_LEAP, T_HIT, T_PEEL, T_BACK, T_WAVE = 2.5, 3.05, 3.7, 5.85, 6.55, 7.0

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

rh = __import__("random").Random(3)
HEARTS = [(rh.uniform(140, 940), rh.uniform(T_HIT + 0.15, T_PEEL - 0.6), rh.uniform(26, 52), rh.choice([(255, 140, 200), (255, 190, 230), (200, 160, 255)])) for _ in range(12)]

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    sq = win(t, T_HIT, T_PEEL + 0.2, 0.05, 0.3)
    if sq > 0.01:
        # glass sheen: she is pressed against YOUR screen
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for k, (off, wd, al) in enumerate(((-120, 90, 40), (60, 34, 30))):
            x0 = 120 + off + 80*(t - T_HIT)
            d.polygon([(x0, 0), (x0 + wd, 0), (x0 + wd - 700, H), (x0 - 700, H)], fill=(255, 255, 255, int(al*sq)))
        L = L.filter(ImageFilter.GaussianBlur(14)); im.alpha_composite(L)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for x, t0, r, col in HEARTS:
            u = t - t0
            if 0 <= u < 1.6:
                al = min(1, u/0.15)*(1 - ss((u - 1.1)/0.5))*sq
                y = 1250 - 420*u; xx = x + 25*math.sin(u*5 + x)
                heart(d, xx, y + 1, r + 6, (42, 22, 80, int(240*al)))
                heart(d, xx, y, r, col + (int(255*al),))
        im.alpha_composite(L)
    text(im, (W//2, 250), "Nomi has a hug for you!", ImageFont.truetype(FR, 70), (255, 255, 255), win(t, 0.0, T_HIT, 0.01, 0.15))
    pop_text(im, t, T_WIND, "Ready?", W//2, 420, 84, 0.6)
    pop_text(im, t, T_HIT, "*SQUISH*", W//2, 300, 120, 1.3)
    text(im, (W//2, 1540), "Hug!", ImageFont.truetype(FR, 96), (255, 230, 245), win(t, T_HIT + 1.0, T_PEEL, 0.2, 0.2))
    text(im, (W//2, 250), "Hug delivered!", ImageFont.truetype(FR, 84), (255, 255, 255), ss((t - T_BACK)/0.3))
    text(im, (W//2, 1560), "Who needed a hug today?", fSub, (235, 220, 255), ss((t - T_BACK - 0.4)/0.4))
    text(im, (W//2, 1820), "nomi · day 6", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- playful sound design (own synth) ----------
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
rng = np.random.default_rng(6)
# warm bouncy tune (F major, own)
mel = [(0.0, 349.2), (0.25, 440.0), (0.5, 523.3), (0.75, 440.0), (1.0, 392.0), (1.5, 466.2), (2.0, 523.3), (2.25, 587.3), (2.5, 659.3)]
for t0, f in mel: add(tone([f, 2*f], 0.35, 8, 0.05), t0)
for t0, f in [(0.0, 174.6), (0.5, 261.6), (1.0, 196.0), (1.5, 233.1), (2.0, 174.6), (2.5, 261.6)]: add(tone([f, 2*f], 0.4, 9, 0.09), t0)
add(chirp(500, 900, 0.3, 0.12), 0.1)                          # arms open "aww"
for t0, t1 in HOPS: add(chirp(300, 700, 0.18, 0.18), t0); add(chirp(200, 120, 0.12, 0.25), t1)
add(chirp(300, 200, 0.5, 0.12, vib=10), T_WIND)               # wind-up
L = int(SR*0.65); tl = np.arange(L)/SR
add((np.convolve(rng.standard_normal(L), np.ones(25)/25, "same")*np.sin(np.pi*tl/0.65)**2).astype(np.float32), T_LEAP, 0.3)
add(chirp(400, 1300, 0.6, 0.12), T_LEAP)
# SQUISH: low squelch + thump
add(chirp(220, 70, 0.35, 0.45), T_HIT); add(chirp(900, 300, 0.25, 0.12, vib=60), T_HIT + 0.02)
L = int(SR*0.3); tl = np.arange(L)/SR
add((np.convolve(rng.standard_normal(L), np.ones(60)/60, "same")*np.exp(-tl*14)).astype(np.float32), T_HIT, 0.6)
# happy hum + heart twinkles while hugging
add(chirp(330, 392, 1.6, 0.07, vib=6), T_HIT + 0.5)
for k in range(7): add(tone([1568 + 200*(k % 3)], 0.3, 12, 0.035), T_HIT + 0.4 + 0.25*k)
add(chirp(500, 250, 0.3, 0.12), T_PEEL); add(chirp(180, 90, 0.2, 0.3), T_BACK)
add(tone([523.3, 659.3, 784.0], 1.4, 2.2, 0.06), T_BACK + 0.2); add(tone([1046.5], 1.0, 3, 0.04), T_BACK + 0.35)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day006.mp4"], check=True)
print("ok")
