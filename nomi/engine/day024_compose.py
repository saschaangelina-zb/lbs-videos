# Day 024 compose: Nomi's first ice cube (kitchen) – texts, speed lines, cold shiver lines, frost puffs, sparkles, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_D1 = 0.35
HUG1 = (1.25, 1.55); SQ1 = 1.47; HOP1 = (2.1, 2.5); HUG2 = (2.55, 2.85); SQ2 = 2.78; HOP2 = (3.6, 3.95)
T_SAD = 3.95; RET = (4.45, 5.05); T_LIFT = (5.2, 5.45); COLD = (5.5, 6.75); T_END = 6.8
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








rs = __import__("random").Random(24)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames24"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
SPARK = [(rs.uniform(-150, 150), rs.uniform(-120, 60), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(8)]
ICEC = (170, 225, 255); WHITE = (255, 255, 255)
frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
prev_cx = None
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"cube": [540, 1290], "mouth": [540, 1000], "head": [540, 640], "vx": 0})
    cx, cy = tr["cube"]; ox, oy = tr["mouth"]; hx, hy = tr["head"]
    vel = 0 if prev_cx is None else cx - prev_cx; prev_cx = cx
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # speed lines behind the sliding cube
    if abs(vel) > 12 and t < T_LIFT[0]:
        sg = -1 if vel > 0 else 1; al = min(1, abs(vel)/40)
        for k in range(3):
            y0 = cy - 60 + 60*k; x0 = cx + sg*110
            d.line([(x0, y0), (x0 + sg*(120 + 40*(k % 2)), y0)], fill=WHITE + (int(230*al),), width=10)
    # sparkle when the "crystal" lands
    for dx, dy, r, dl in SPARK:
        u = t - T_D1 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, cx + dx*(1 + u), cy - 80 + dy*(1 + u), r*(1 - 0.4*u), (220, 245, 255, int(255*al)))
    # cold: blue shiver lines + frosty puffs + little ice crystals
    if COLD[0] <= t < COLD[1]:
        al = win(t, COLD[0], COLD[1], 0.05, 0.3)
        for sg in (-1, 1):
            for k in range(4):
                x0 = hx + sg*(330 + 25*k) + 9*math.sin(t*90 + k); y0 = hy + 240 + 100*k
                d.line([(x0, y0), (x0 + sg*60, y0 - 22)], fill=ICEC + (int(255*al),), width=13)
        for k in range(4):
            u = (t - COLD[0] - 0.3*k) % 0.9; sg = -1 if k % 2 else 1
            r = 14 + 30*u; a2 = al*max(0, 1 - u/0.9)
            px = ox + sg*(90 + 260*u); py = oy + 10 - 60*u
            d.ellipse((px - r, py - r, px + r, py + r), fill=(235, 248, 255, int(160*a2)))
        for k in range(5):
            x0 = hx - 220 + 110*k; y0 = hy - 110 - 25*math.sin(t*8 + k)
            star(d, x0, y0, 22, ICEC + (int(255*al),))
    # hearts at the end
    for k in range(6):
        u = t - 7.0 - 0.18*k
        if 0 <= u < 0.9:
            al = math.sin(math.pi*u/0.9)
            heart(d, 540 + (-330, 320, -260, 280, -60, 120)[k], 680 + (0, 60, 260, 230, -90, -60)[k] - 60*u, 26, (255, 150, 200, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2.0)); im.alpha_composite(L2)
    text(im, (W//2, 250), "A see-through crystal?!", ImageFont.truetype(FR, 80), WHITE, win(t, 0.1, HUG1[0] + 0.15, 0.05, 0.12))
    pop_text(im, t, SQ1, "*ZOOM!*", min(900, cx + 40), cy - 230, 70, 0.6)
    pop_text(im, t, SQ1 + 0.12, "Hey!", W//2, 250, 130, HOP1[1] - SQ1 + 0.1)
    pop_text(im, t, SQ2, "*ZOOM!*", max(180, cx - 40), cy - 230, 70, 0.6)
    pop_text(im, t, SQ2 + 0.15, "Come back!", W//2, 250, 116, T_SAD - SQ2 - 0.15)
    text(im, (W//2, 250), "Please…?", ImageFont.truetype(FR, 96), WHITE, win(t, T_SAD + 0.05, RET[1] - 0.05, 0.1, 0.1))
    pop_text(im, t, RET[1], "It came back!!", W//2, 250, 110, COLD[0] - RET[1])
    pop_text(im, t, COLD[0], "C-c-cold!!", W//2, 250, 130, COLD[1] - COLD[0] + 0.05)
    pop_text(im, t, T_END + 0.1, "…Still mine.", W//2, 250, 116, 5.0)
    text(im, (W//2, 1700), "Would YOU chase it too?", ImageFont.truetype(FR, 62), (235, 220, 255), ss((t - 7.0)/0.4))
    text(im, (W//2, 1820), "nomi · day 24", fTag, (200, 190, 240), 0.55)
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

def clink(v):
    return tone([2637, 3951, 5274], 0.5, 9, v)
mel = [(0.0, 1046.5), (0.3, 1318.5), (0.6, 1568.0), (2.0, 1174.7), (2.3, 1046.5), (3.9, 987.8), (4.2, 880.0),
       (5.05, 1318.5), (5.2, 1568.0), (6.9, 1046.5), (7.2, 1318.5), (7.5, 1568.0), (7.85, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.45, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 261.6), (2.0, 196.0), (3.9, 220.0), (5.05, 261.6), (6.9, 261.6), (7.5, 392.0)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
add(chirp(1300, 500, 0.25, 0.08), 0.05); add(clink(0.12), T_D1); add(thud(0.12, 0.1, 220), T_D1)
add(chirp(600, 1100, 0.18, 0.1), 0.45)                                           # "ooh!"
for S_, L_ in ((SQ1, 0.6), (SQ2, 0.75)):
    add(chirp(900, 2400, 0.12, 0.08), S_); add(whoosh(L_, 0.5, 20), S_)              # squeak + slide
    add(chirp(500, 1000, 0.2, 0.1), S_ + 0.12)                                    # "hey!"
for H_ in (HOP1, HOP2): add(chirp(300, 700, 0.15, 0.08), H_[0]); add(thud(0.12, 0.12, 140), H_[1])
add(chirp(700, 450, 0.45, 0.07), T_SAD + 0.05)                                    # sad "please"
add(whoosh(RET[1] - RET[0], 0.35, 20), RET[0]); add(clink(0.1), RET[1]); add(chirp(600, 1300, 0.25, 0.1), RET[1] + 0.05)
add(chirp(1200, 1400, COLD[1] - COLD[0] - 0.3, 0.09, vib=200), COLD[0] + 0.05)      # shivery squeal
for k in range(6): add(chirp(900, 700, 0.07, 0.06), COLD[0] + 0.18*k)              # teeth chatter
add(chirp(400, 900, 0.3, 0.06), T_END + 0.1)
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.35 + 0.13*k)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day024.mp4"], check=True)
print("ok")
