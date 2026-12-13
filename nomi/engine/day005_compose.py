# Day 005 compose: texts, dizzy stars, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
TRIES = [(0.15, 0.7, 1.45), (1.85, 2.4, 3.25)]
T3, T_LEAN3, T_TIP, T_LAND, T_DZ_END, T_HOP = 3.7, 4.05, 4.85, 5.55, 6.9, 7.25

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

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    text(im, (W//2, 250), "Nomi tries to touch her toes", ImageFont.truetype(FR, 64), (255, 255, 255), win(t, 0.0, T_TIP, 0.01, 0.2))
    pop_text(im, t, 0.95, "Almost…", 250, 470, 80, 0.75)
    pop_text(im, t, 2.65, "Almost!!", 830, 470, 92, 0.75)
    pop_text(im, t, T3, "One more try!", W//2, 420, 76, 0.75)
    pop_text(im, t, T_TIP + 0.05, "Whoa—", 820, 430, 100, 0.8)
    # dizzy stars circling above her head
    dz = win(t, T_LAND + 0.1, T_DZ_END + 0.2, 0.2, 0.4)
    if dz > 0.01:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for k in range(4):
            a = 2*math.pi*(t - T_LAND)/0.9 + k*math.pi/2
            x = W/2 + 230*math.cos(a); y = 560 + 55*math.sin(a)
            r = 30 + 8*math.sin(a)
            star(d, x, y + 4, r + 6, (42, 22, 80, int(230*dz)))
            star(d, x, y, r, (255, 236, 150, int(255*dz)))
        im.alpha_composite(L)
    text(im, (W//2, 250), "…Nailed it.", ImageFont.truetype(FR, 84), (255, 255, 255), ss((t - 6.3)/0.3))
    text(im, (W//2, 1560), "Can YOU touch your toes?", fSub, (235, 220, 255), ss((t - 6.7)/0.4))
    text(im, (W//2, 1820), "nomi · day 5", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(5)
# bouncy pizzicato bass + plucks (C major, own tune)
bass = [(0.0, 130.8), (0.5, 196.0), (1.0, 130.8), (1.5, 196.0), (2.0, 174.6), (2.5, 220.0), (3.0, 174.6), (3.5, 196.0),
        (4.0, 196.0), (4.4, 246.9)]
for t0, f in bass: add(tone([f, 2*f], 0.4, 9, 0.09), t0)
# strain: wobbly rising "nnngh" per try
for (t0, tm, tr), top in zip(TRIES, (520, 600)):
    add(chirp(300, top, tr - t0, 0.12, vib=18), t0)
    add(chirp(600, 900, 0.12, 0.15), tr + 0.05)          # boing back up
add(chirp(280, 330, 0.5, 0.1), T3)                         # determined squat
add(chirp(320, 760, T_TIP - T_LEAN3, 0.13, vib=25), T_LEAN3)
# tip-over: whoosh + slide whistle down, landing boing
L = int(SR*0.7); tl = np.arange(L)/SR
add((np.convolve(rng.standard_normal(L), np.ones(30)/30, "same")*np.sin(np.pi*tl/0.7)**2).astype(np.float32), T_TIP, 0.3)
add(chirp(1200, 400, 0.65, 0.12), T_TIP)
add(chirp(180, 90, 0.2, 0.35), T_LAND); add(chirp(400, 900, 0.18, 0.12), T_LAND + 0.08)
# dizzy: little tweeting twirl
for k in range(6): add(chirp(2400, 2900, 0.09, 0.05), T_LAND + 0.25 + 0.2*k)
# "nailed it" ta-da + hop
add(tone([523.3, 659.3, 784.0], 1.2, 2.5, 0.06), 6.3); add(tone([1046.5], 1.0, 3, 0.04), 6.45)
add(chirp(500, 1100, 0.15, 0.2), T_HOP)
for j in range(3): add(tone([2093 + 300*j], 0.25, 14, 0.04), T_HOP + 0.4 + 0.07*j)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day005.mp4"], check=True)
print("ok")
