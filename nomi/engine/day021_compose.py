# Day 021 compose: Nomi's first bubble bath – texts, pop bursts, sparkles, hearts, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
BITE = (1.15, 1.40); T_POP1 = 1.38; T_VAN = 1.55; T_B2 = (2.95, 3.45); T_REACH = 3.75; T_POP2 = 5.45; T_END = 5.95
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







rs = __import__("random").Random(21)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames21"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
BURST = [(rs.uniform(0, 6.28), rs.uniform(0.7, 1.3), rs.uniform(7, 13)) for _ in range(14)]
SPARK = [(rs.uniform(-130, 130), rs.uniform(-110, 50), rs.uniform(14, 22), rs.uniform(0, 0.25)) for _ in range(7)]
RIM = [(255, 170, 225), (140, 235, 255), (255, 255, 255)]
frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
def burst(d, t, t0, x, y, big):
    u = t - t0
    if not (0 <= u < 0.5): return
    al = 1 - u/0.5; R0 = (150 if big else 120)*(0.4 + 1.6*u)
    d.ellipse((x - R0, y - R0, x + R0, y + R0), outline=(255, 255, 255, int(230*al)), width=8)
    for k, (ang, sp, r) in enumerate(BURST):
        rr = R0*sp*1.2; col = RIM[k % 3]
        d.ellipse((x + rr*math.cos(ang) - r, y + rr*math.sin(ang) - r, x + rr*math.cos(ang) + r, y + rr*math.sin(ang) + r), fill=col + (int(240*al),))
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"b1": [540, 1080], "b2": [540, 600], "mouth": [540, 1000], "head": [540, 640]})
    (b1x, b1y), (b2x, b2y), (hx, hy) = tr["b1"], tr["b2"], tr["head"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < T_POP1:                                                # little sparkle highlight on bubble 1
        al = 0.6 + 0.4*math.sin(t*6); star(d, b1x - 45, b1y - 50, 22, (255, 255, 255, int(220*al)))
    if T_B2[0] + 0.2 <= t < T_POP2:
        al = 0.6 + 0.4*math.sin(t*6); star(d, b2x - 50, b2y - 55, 22, (255, 255, 255, int(220*al)))
    for dx, dy, r, dl in SPARK:                                   # sparkle around the "crystal"
        u = t - 0.35 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, b1x + dx*(1 + u), b1y - 40 + dy*(1 + u), r*(1 - 0.4*u), (255, 240, 160, int(255*al)))
    burst(d, t, T_POP1, b1x, b1y, False); burst(d, t, T_POP2, b2x, b2y, True)
    if T_REACH <= t < T_POP2:                                     # effort marks while reaching up
        al = win(t, T_REACH, T_POP2, 0.1, 0.1)
        for sg in (-1, 1):
            for k in range(2):
                x0 = hx + sg*(300 + 30*k); y0 = hy + 120 + 70*k + 6*math.sin(t*30 + k)
                d.line([(x0, y0), (x0 + sg*50, y0 - 30)], fill=(255, 255, 255, int(230*al)), width=10)
    for k in range(6):                                            # hearts at the end
        u = t - 6.3 - 0.18*k
        if 0 <= u < 0.9:
            al = math.sin(math.pi*u/0.9)
            heart(d, 540 + (-330, 320, -260, 280, -60, 120)[k], 760 + (0, 60, 260, 230, -90, -60)[k] - 60*u, 26, (255, 150, 200, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.6)); im.alpha_composite(L2)
    text(im, (W//2, 250), "A floating crystal?!", ImageFont.truetype(FR, 94), (255, 255, 255), win(t, 0.1, BITE[0] + 0.05, 0.05, 0.12))
    pop_text(im, t, BITE[0] + 0.05, "*CHOMP*", W//2 + 260, 1000, 70, 0.45)
    pop_text(im, t, T_POP1, "*POP!*", W//2, 250, 140, T_VAN - T_POP1 + 0.1)
    text(im, (W//2, 250), "…It vanished?!", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_VAN + 0.05, T_B2[0], 0.08, 0.12))
    text(im, (W//2, 250), "Another one!", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_B2[0] + 0.05, T_REACH, 0.08, 0.1))
    text(im, (W//2, 250), "…Arms too short.", ImageFont.truetype(FR, 96), (255, 255, 255), win(t, T_REACH + 0.05, T_POP2, 0.08, 0.1))
    pop_text(im, t, T_POP2, "*POP!*", W//2, 250, 150, T_END - T_POP2 + 0.1)
    pop_text(im, t, T_END + 0.1, "…Bubble hat!", W//2, 250, 116, 5.0)
    text(im, (W//2, 1700), "What should Nomi try next?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.0)/0.4))
    text(im, (W//2, 1820), "nomi · day 21", fTag, (200, 190, 240), 0.55)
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
def popsnd(v):
    tl = np.arange(int(SR*0.12))/SR
    return (v*np.exp(-tl*45)*(np.sin(2*np.pi*(900 - 3000*tl)*tl) + 0.8*rng.standard_normal(len(tl)))).astype(np.float32)
# bright playful music-box tune (own)
mel = [(0.0, 1318.5), (0.3, 1568.0), (0.6, 2093.0), (1.9, 1174.7), (2.2, 1046.5), (3.0, 1318.5), (3.3, 1568.0), (4.0, 1174.7), (4.4, 1046.5),
       (6.1, 1046.5), (6.4, 1318.5), (6.7, 1568.0), (7.05, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.45, 6, 0.03), t0 + 0.1)
for t0, f in [(0.1, 261.6), (1.9, 196.0), (3.0, 220.0), (6.0, 261.6), (6.7, 392.0)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
add(chirp(1800, 1300, 0.5, 0.05, vib=80), 0.0); add(tone([2637, 3136], 0.5, 8, 0.05), 0.4)      # floating shimmer + sparkle
add(chirp(600, 1100, 0.18, 0.1), 0.5)                                                             # "ooh!"
add(crunch(0.1, 0.3), BITE[0] + 0.05)
add(popsnd(0.6), T_POP1); add(chirp(500, 1400, 0.2, 0.12), T_POP1 + 0.05)                        # POP + startled "eep"
add(chirp(700, 420, 0.4, 0.07), T_VAN + 0.2)                                                       # "huh?"
add(chirp(1800, 1300, 0.5, 0.05, vib=80), T_B2[0]); add(chirp(600, 1000, 0.2, 0.08), T_B2[1])
for k in range(5): add(chirp(380, 620, 0.09, 0.08), T_REACH + 0.42*k + 0.1)                      # effort hops
add(popsnd(0.7), T_POP2); add(thud(0.15, 0.15, 180), T_POP2 + 0.02); add(chirp(300, 900, 0.25, 0.1), T_POP2 + 0.05)  # pop + boing
add(chirp(400, 900, 0.3, 0.06), T_END + 0.1)                                                       # happy "mmm"
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.0 + 0.13*k)                                  # giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day021.mp4"], check=True)
print("ok")
