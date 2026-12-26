# Day 017 compose: How Nomi came to our world – Part 1 (crystal cave). Texts, crystal sparkles, diamond glow,
# falling-light halo + trail, own sound design.
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTag = ImageFont.truetype(FR, 34)
T_D1 = 0.4; CR = (1.05, 1.65, 2.25); T_GLOW, T_GLOW1 = 2.55, 3.9; T_L0, T_L1 = 3.95, 5.6
def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.3, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

def text(im, xy, s, font, col, al, glow=(170, 140, 255), sw=None):
    if al <= 0.01: return
    sw = sw or max(6, font.size//9)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text(xy, s, font=font, fill=glow + (int(150*al),), anchor="mm", stroke_width=sw+8, stroke_fill=glow + (int(150*al),))
    L = L.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(L)
    d.text((xy[0], xy[1]+6), s, font=font, fill=(20, 8, 45, int(160*al)), anchor="mm", stroke_width=sw, stroke_fill=(20, 8, 45, int(160*al)))
    d.text(xy, s, font=font, fill=col + (int(255*al),), anchor="mm", stroke_width=sw, stroke_fill=(42, 22, 80, int(255*al)))
    im.alpha_composite(L)

def pop_text(im, t, t0, s, x, y, size, dur=0.9, col=(255, 255, 255)):
    u = t - t0
    if u < 0 or u > dur: return
    pop = 1 + 0.35*math.exp(-u*12)
    text(im, (x, y), s, ImageFont.truetype(FR, int(size*pop)), col, win(t, t0, t0+dur, 0.03, 0.3))

def star(d, cx, cy, r, col):
    pts = []
    for k in range(8):
        a = math.pi/4*k - math.pi/2; rr = r if k % 2 == 0 else r*0.38
        pts.append((cx + rr*math.cos(a), cy + rr*math.sin(a)))
    d.polygon(pts, fill=col)

FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames"))
track = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): track.update({int(k): v for k, v in json.load(open(p)).items()})
rs = __import__("random").Random(17)
SPARK = [(rs.uniform(-160, 160), rs.uniform(-160, 140), rs.uniform(14, 24), rs.uniform(0, 0.2)) for _ in range(9)]
SHARDS = [[(rs.uniform(-1, 1)*380, -rs.uniform(150, 480), rs.uniform(5, 10)) for _ in range(8)] for _ in range(3)]
trail = []

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = i + 1
    tr = track.get(fn, track.get(fn - 1, {}))
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    # soft glows (blurred layer)
    G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(G)
    gl = win(t, T_GLOW, T_GLOW1, 0.12, 0.5)
    if gl > 0 and "gem" in tr:
        gx, gy = tr["gem"]; r = 70 + 50*gl + 12*math.sin(t*18)
        g.ellipse((gx - r, gy - r, gx + r, gy + r), fill=(90, 255, 230, int(200*gl)))
    lon = ss((t - T_L0)/0.3)
    if lon > 0 and "light" in tr:
        lx, ly = tr["light"]; trail.append((lx, ly))
        r = 95 + 18*math.sin(t*7)
        g.ellipse((lx - r, ly - r, lx + r, ly + r), fill=(255, 225, 160, int(190*lon)))
    G = G.filter(ImageFilter.GaussianBlur(40)); im.alpha_composite(G)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for dx, dy, r, dl in SPARK:                                   # sparkle when the crystal lands in her arms
        u = t - T_D1 - dl
        if 0 <= u < 0.7 and "cry" in tr:
            al = math.sin(math.pi*u/0.7); cx, cy = tr["cry"]
            star(d, cx + dx*(1 + u), cy - 40 + dy*(1 + u), r*(1 - 0.4*u), (170, 255, 240, int(255*al)))
    for k, tc in enumerate(CR):                                    # crystal shards at every crunch
        u = t - tc
        if 0 <= u < 0.6 and "mouth" in tr:
            mx, my = tr["mouth"]
            for vx, vy, r in SHARDS[k]:
                x = mx + vx*u; y = my + 30 + vy*u + 1400*u*u; al = 1 - ss((u - 0.35)/0.25)
                d.polygon([(x, y - r*1.6), (x + r, y), (x, y + r*1.6), (x - r, y)], fill=(120, 255, 235, int(255*al)))
    if gl > 0 and "gem" in tr:                                     # glow rays
        gx, gy = tr["gem"]
        for k in range(8):
            a = k*math.pi/4 + t*1.5; r1 = 60; r2 = 60 + 110*gl
            d.line((gx + r1*math.cos(a), gy + r1*math.sin(a), gx + r2*math.cos(a), gy + r2*math.sin(a)), fill=(200, 255, 245, int(200*gl)), width=6)
    if lon > 0 and len(trail) > 1:                                 # sparkly trail of the falling light
        n = len(trail)
        for j in range(max(0, n - 14), n - 1):
            al = (j - (n - 14))/14
            x, y = trail[j]
            star(d, x + 8*math.sin(j*1.7), y + 8*math.cos(j*2.3), 8 + 10*al, (255, 240, 190, int(200*al*lon)))
        lx, ly = trail[-1]
        for k in range(4):
            a = k*math.pi/2 + t*0.8; rr = 70 + 15*math.sin(t*6 + k)
            d.line((lx, ly, lx + rr*math.cos(a), ly + rr*math.sin(a)), fill=(255, 245, 210, int(200*lon)), width=4)
    L2 = L.filter(ImageFilter.GaussianBlur(1.0)); im.alpha_composite(L2)
    # texts
    text(im, (W//2, 150), "How Nomi came to our world · Part 1", ImageFont.truetype(FR, 46), (235, 220, 255), 0.95)
    text(im, (W//2, 290), "Nomi's home, deep underground…", ImageFont.truetype(FR, 60), (255, 255, 255), win(t, 0.05, CR[0] - 0.05, 0.05, 0.15))
    for k, tc in enumerate(CR):
        pop_text(im, t, tc, ("*crunch*", "*crunch*", "*CRUNCH!*")[k], W//2 + (250, -250, 0)[k], (900, 900, 290)[k], (66, 66, 96)[k], 0.5)
    pop_text(im, t, T_GLOW, "Crystal snack = GLOW!", W//2, 290, 84, T_GLOW1 - T_GLOW, (200, 255, 245))
    text(im, (W//2, 290), "…Huh?", ImageFont.truetype(FR, 96), (255, 255, 255), win(t, T_L0 + 0.15, T_L1 + 0.1, 0.05, 0.15))
    pop_text(im, t, T_L1 + 0.2, "What's THAT?!", W//2, 290, 100, DUR - T_L1)
    text(im, (W//2, 1480), "To be continued…", ImageFont.truetype(FR, 78), (255, 235, 190), ss((t - 6.9)/0.4), glow=(255, 200, 120))
    text(im, (W//2, 1620), "Should Nomi follow the light?", ImageFont.truetype(FR, 58), (235, 220, 255), ss((t - 7.3)/0.4))
    text(im, (W//2, 1820), "nomi · part 1", fTag, (200, 190, 240), 0.55)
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
def chirp(f0, f1, L, v):
    tl = np.arange(int(SR*L))/SR; f = f0 + (f1-f0)*tl/L
    env = np.sin(np.pi*tl/L)**2
    return (v*env*np.sin(2*np.pi*np.cumsum(f)/SR)).astype(np.float32)
rng = np.random.default_rng(17)
def crunch(L, v):
    tl = np.arange(int(SR*L))/SR; nz = rng.standard_normal(len(tl)).astype(np.float32)
    gr = (rng.random(len(tl)) < 0.006).astype(np.float32)*rng.standard_normal(len(tl)).astype(np.float32)*6
    nz = np.convolve(nz + gr, np.ones(4)/4, mode="same")
    return (v*np.exp(-tl*14)*nz).astype(np.float32)
def thud(L, v, f=180):
    tl = np.arange(int(SR*L))/SR
    return (v*np.exp(-tl*18)*np.sin(2*np.pi*f*tl)).astype(np.float32)
# cave pad (soft, mysterious; own)
pad = sum(np.sin(2*np.pi*f*ts + k)*0.02 for k, f in enumerate((110.0, 164.8, 220.0, 261.6)))
pad *= (0.6 + 0.4*np.sin(2*np.pi*0.25*ts))*np.minimum(1, ts/0.5)
a += pad.astype(np.float32)
# twinkly cave music box (A minor -> wonder), own
mel = [(0.1, 880.0), (0.6, 1046.5), (1.1, 1318.5), (1.6, 1046.5), (2.1, 987.8), (2.6, 1318.5), (3.1, 1568.0), (3.6, 1318.5)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.025), t0)
# drop + "oh!"
add(chirp(1300, 600, 0.3, 0.07), 0.05); add(thud(0.25, 0.25), T_D1); add(chirp(600, 1000, 0.18, 0.12), T_D1 + 0.02)
add(tone([1568, 2349], 0.4, 7, 0.06), T_D1 + 0.05)
for k, tc in enumerate(CR):
    add(crunch(0.3 + 0.1*k, 0.35 + 0.12*k), tc); add(chirp(420, 320, 0.12, 0.07), tc)
k = CR[2] + 0.15
while k < T_GLOW - 0.05: add(crunch(0.07, 0.1), k); k += 0.18
# GLOW shimmer
for j, f in enumerate((1318.5, 1568.0, 1975.5, 2637.0)): add(tone([f, f*1.5], 0.8, 4, 0.05), T_GLOW + 0.06*j)
add(chirp(500, 1400, 0.35, 0.1), T_GLOW + 0.1)                                         # happy "yay"
# falling light: descending twinkles + soft whoosh
for j in range(10): add(tone([2637.0 - 120*j], 0.35, 8, 0.04), T_L0 + 0.15*j)
tl = np.arange(int(SR*1.6))/SR; nz = np.convolve(rng.standard_normal(len(tl)), np.ones(200)/200, mode="same")
add((0.4*np.sin(np.pi*tl/1.6)*nz).astype(np.float32), T_L0)
add(chirp(700, 900, 0.2, 0.08), T_L0 + 0.2)                                             # "huh?"
add(chirp(500, 1100, 0.3, 0.11), T_L1 + 0.2); add(chirp(900, 1300, 0.15, 0.08), T_L1 + 0.55)   # "What's THAT?!"
# hum of the light while it hovers
hl = np.arange(int(SR*(DUR - T_L1)))/SR
add((0.03*np.sin(2*np.pi*523.3*hl)*(1 + 0.3*np.sin(2*np.pi*5*hl))*np.minimum(1, hl/0.3)).astype(np.float32), T_L1)
# cliffhanger chord
add(tone([220.0, 261.6, 329.6, 440.0], 1.6, 1.8, 0.07), 6.9)
add(tone([1760.0, 2093.0], 0.6, 5, 0.04), 7.35)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day017.mp4"], check=True)
print("ok")
