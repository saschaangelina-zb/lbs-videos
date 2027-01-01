# Day 023 compose: New Year's resolution (bedroom, New Year's Day) – texts, ring lines, z's, own sound design
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_WAKE = 0.3; T_HOP = 1.35; TRIES = [(2.55, 3.05, 3.75), (3.95, 4.45, 5.15)]; T_MELT = 5.6; T_SLEEP = 6.3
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







rs = __import__("random").Random(23)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames23"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
SPARK = [(rs.uniform(-160, 160), rs.uniform(-140, 40), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(9)]

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"clock": [930, 1150], "head": [700, 640]})
    cx, cy = tr["clock"]; hx, hy = tr["head"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if t < 1.0:                                                   # ring lines around the clock
        for k in range(3):
            ph = (t*6 + k/3) % 1.0; al = math.sin(math.pi*ph)*min(1, (1.0 - t)/0.2)
            for sg in (-1, 1):
                r = 70 + 70*ph
                d.arc([cx - r, cy - r, cx + r, cy + r], 270 + sg*35 - 18, 270 + sg*35 + 18, fill=(255, 240, 200, int(255*al)), width=9)
    for dx, dy, r, dl in SPARK:                                   # sparkle on the determined hop
        u = t - T_HOP - 0.1 - dl
        if 0 <= u < 0.7:
            al = math.sin(math.pi*u/0.7); star(d, 540 + dx*(1 + u), 600 + dy*(1 + u), r*(1 - 0.4*u), (255, 235, 170, int(255*al)))
    for k, (t0, tm, tr_) in enumerate(TRIES):                      # sweat drop on the strain
        u = t - tm - 0.1
        if 0 <= u < 0.6:
            al = math.sin(math.pi*u/0.6)
            x0, y0 = 540 + (230 if k else -230), 760 + 90*u
            d.ellipse([x0 - 14, y0 - 8, x0 + 14, y0 + 26], fill=(170, 220, 255, int(230*al)))
            d.polygon([(x0 - 12, y0 + 2), (x0, y0 - 26), (x0 + 12, y0 + 2)], fill=(170, 220, 255, int(230*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(1.5)); im.alpha_composite(L2)
    for k in range(7):                                            # z's after she melts back to sleep
        t0 = T_SLEEP + 0.1 + 0.42*k; u = t - t0
        if 0 <= u < 1.6:
            al = math.sin(math.pi*u/1.6)
            text(im, (int(hx + 40 + 90*u + 15*math.sin(u*4)), int(hy - 40 - 170*u)), "z" if k % 2 else "Z", ImageFont.truetype(FR, int(46 + 26*u)), (235, 225, 255), al)
    pop_text(im, t, 0.0, "*RIIING!*", 820, 500, 84, 0.95)
    pop_text(im, t, 1.05, "New year, new Nomi!", W//2, 250, 92, 1.45)
    pop_text(im, t, 2.45, "Morning workout!", W//2, 250, 96, 0.95)
    pop_text(im, t, 3.45, "Almost…", W//2, 250, 104, 0.8)
    pop_text(im, t, 4.5, "…Too round.", W//2, 250, 104, 1.0)
    pop_text(im, t, 5.6, "New Nomi starts…", W//2, 230, 90, 2.9)
    pop_text(im, t, 6.45, "…Tomorrow.", W//2, 340, 96, 2.05)
    text(im, (W//2, 1700), "What's YOUR resolution?", ImageFont.truetype(FR, 62), (235, 220, 255), ss((t - 7.0)/0.4))
    text(im, (W//2, 1820), "nomi · day 23", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(23)
def thud(L, v, f=110):
    tl = np.arange(int(SR*L))/SR
    nz = np.convolve(rng.standard_normal(len(tl)).astype(np.float32), np.ones(40)/40, mode="same")
    return (v*np.exp(-tl*18)*(0.6*np.sin(2*np.pi*f*tl) + 2.0*nz)).astype(np.float32)
# alarm bell: fast-alternating bright tones, 0.0-1.0 s
tl = np.arange(int(SR*1.0))/SR
bell = (0.5 + 0.5*np.sign(np.sin(2*np.pi*22*tl)))*(np.sin(2*np.pi*2400*tl) + 0.6*np.sin(2*np.pi*3150*tl))
bell *= np.minimum(1, (1.0 - tl)/0.08)
add((0.09*bell).astype(np.float32), 0.0)
add(chirp(600, 1500, 0.14, 0.12), T_WAKE); add(tone([1568, 2349], 0.25, 14, 0.05), T_WAKE)      # startled "!"
add(thud(0.18, 0.12, 180), T_WAKE + 0.45)
# bouncy own melody while determined (C major), sleepy slow notes at the end
mel = [(1.1, 784.0), (1.3, 1046.5), (1.5, 1318.5), (1.7, 1568.0), (2.5, 1318.5), (2.7, 1568.0), (3.1, 1174.7), (4.5, 987.8),
       (5.6, 880.0), (6.1, 784.0), (6.6, 698.5), (7.3, 659.3), (7.9, 523.3)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.035), t0)
for t0, f in [(1.1, 261.6), (2.5, 349.2), (3.95, 392.0), (5.6, 349.2), (6.6, 261.6)]: add(tone([f, 2*f], 1.0, 2.5, 0.05), t0)
add(chirp(500, 1100, 0.25, 0.09), T_HOP); add(thud(0.15, 0.1, 200), T_HOP + 0.5)
for t0, tm, tr_ in TRIES:
    add(chirp(420, 380, tr_ - tm, 0.05, vib=40), tm)              # straining "nnngh"
    add(chirp(700, 500, 0.15, 0.05), tr_)
add(chirp(700, 250, 0.6, 0.07), 5.25)                              # big sigh
for k in range(3): add(chirp(260, 200, 0.9, 0.05), T_SLEEP + 0.2 + 1.15*k)   # tiny snores
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day023.mp4"], check=True)
print("ok")
