# Day 016 compose: Catching snowflakes (snow world, Christmas Day) – texts, sparkles, brr lines, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T1, T2, T3, T_HAP, T_FR, T_FR1 = 1.0, 2.7, 4.75, 5.05, 6.05, 7.35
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








rs = __import__("random").Random(16)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames16"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
SPARK = [(rs.uniform(-150, 150), rs.uniform(-120, 60), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(8)]
ICE = (190, 230, 255)

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"mouth": [540, 1100], "head": [540, 640], "nose": [540, 1000]})
    mx, my = tr["mouth"]; hx, hy = tr["head"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for dx, dy, r, dl in SPARK:                                   # sparkle burst when she catches it
        u = t - T3 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, mx + dx*(1 + 1.5*u), my - 60 + dy*(1 + 1.5*u), r*(1 - 0.4*u), (220, 240, 255, int(255*al)))
    if T_FR <= t < T_FR1:                                         # brr shiver lines on both sides of her body
        al = win(t, T_FR, T_FR1, 0.05, 0.2)
        for sg in (-1, 1):
            for k in range(3):
                x0 = hx + sg*(330 + 25*k) + 8*math.sin(t*90 + k); y0 = hy + 250 + 110*k
                d.line([(x0, y0), (x0 + sg*55, y0 - 20)], fill=ICE + (int(255*al),), width=12)
    for k in range(6):                                            # snowy twinkles at the end
        u = t - 7.45 - 0.15*k
        if 0 <= u < 0.8:
            al = math.sin(math.pi*u/0.8); star(d, 540 + (-330, 320, -260, 280, 0, -120)[k], 560 + (0, 60, 260, 230, -90, 120)[k], 22, (255, 255, 255, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2.0)); im.alpha_composite(L2)
    text(im, (W//2, 250), "Catching snowflakes!", ImageFont.truetype(FR, 90), (255, 255, 255), win(t, 0.05, T1 + 0.05, 0.05, 0.12))
    pop_text(im, t, T1 + 0.08, "…Nose.", W//2, 250, 112, 1.3)
    pop_text(im, t, T2 + 0.08, "…Ear.", W//2, 250, 112, 1.0)
    text(im, (W//2, 250), "This one!", ImageFont.truetype(FR, 104), (255, 255, 255), win(t, 3.8, T3, 0.1, 0.1))
    pop_text(im, t, T3 - 0.02, "*gulp*", mx + 330, my + 150, 62, 0.6)
    pop_text(im, t, T3 + 0.2, "Got one!!", W//2, 250, 116, T_FR - T3 - 0.25)
    if T_FR <= t < T_FR1:
        j = 7*math.sin(t*80)
        text(im, (W//2 + j, 250), "BRAIN FREEZE!", ImageFont.truetype(FR, int(108*(1 + 0.3*math.exp(-(t - T_FR)*12)))), ICE, win(t, T_FR, T_FR1, 0.03, 0.2), glow=(140, 200, 255))
    pop_text(im, t, T_FR1 + 0.05, "…Worth it.", W//2, 250, 112, 5.0)
    text(im, (W//2, 1700), "Do YOU catch snowflakes too?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.2)/0.4))
    text(im, (W//2, 1820), "nomi · day 16", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- sound design (own synth) ---------- (own synth) ----------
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
# soft winter music box (own, F major), cheerful
mel = [(0.1, 1396.9), (0.45, 1760.0), (0.8, 2093.0), (1.4, 1760.0), (1.9, 1568.0), (2.3, 1396.9), (3.1, 1568.0), (3.5, 1760.0),
       (3.9, 1568.0), (5.2, 2093.0), (5.45, 2349.3), (5.7, 2793.8), (7.5, 1396.9), (7.8, 1760.0), (8.1, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.6, 5, 0.03), t0)
for t0, f in [(0.1, 349.2), (1.6, 466.2), (3.1, 349.2), (4.8, 523.3), (7.5, 349.2), (7.9, 523.3)]: add(tone([f, 2*f], 1.0, 2.5, 0.05), t0)
add(tone([2637, 3951], 0.4, 9, 0.07), T1); add(chirp(900, 600, 0.25, 0.06), T1 + 0.1)          # ting on the nose, "hm"
add(tone([2349, 3520], 0.4, 9, 0.07), T2); add(chirp(400, 900, 0.18, 0.09), T2 + 0.6)          # ting on the ear, flick boing
for k in range(2): add(thud(0.1, 0.06, 220), 3.95 + 0.2*k)                                    # shuffle hops
add(chirp(500, 250, 0.22, 0.12), T3); add(tone([2093, 3136], 0.35, 8, 0.06), T3 + 0.02)        # gulp + sparkle
add(chirp(700, 1500, 0.25, 0.10), T_HAP + 0.05)                                                # yay
add(chirp(900, 700, 1.1, 0.08, vib=120), T_FR); add(whoosh(1.0, 0.05, 6), T_FR)                # brrrr
add(chirp(500, 850, 0.35, 0.06), T_FR1 + 0.1)                                                  # happy "mmm"
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day016.mp4"], check=True)
print("ok")
