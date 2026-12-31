# Day 022 compose: Nomi's first fireworks (New Year's Eve) – countdown, fireworks, spark on the nose, glitter sneeze, own sound
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
COUNT = (0.05, 0.45, 0.85); T_BOOM = 1.25; T_WOW = 2.0; T_SPARK = (3.3, 4.35); T_AH = 4.6; T_SNEEZE = 5.45; T_END = 6.15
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








rs = __import__("random").Random(22)
FD = os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames22"))
TR = {}
for p in glob.glob(os.path.join(FD, "track_*.json")): TR.update({int(k): v for k, v in json.load(open(p)).items()})
PAL = [(255, 120, 200), (120, 220, 255), (255, 220, 110), (150, 255, 200), (200, 160, 255), (255, 255, 255)]
# (time, x, y, radius, colour pair)
FW = [(1.25, 290, 420, 400, (0, 5)), (2.25, 820, 360, 320, (1, 4)), (2.75, 360, 300, 290, (2, 0)),
      (6.25, 260, 420, 340, (0, 2)), (6.7, 840, 400, 340, (3, 1)), (7.15, 560, 300, 300, (4, 2)), (7.7, 300, 330, 280, (1, 5))]
FWP = [[(rs.uniform(0, 6.283), rs.uniform(0.75, 1.05)) for _ in range(48)] for _ in FW]
SNZ = [(rs.uniform(-3.4, 0.25), rs.uniform(280, 650), rs.choice(PAL), rs.uniform(7, 14)) for _ in range(46)]
SPARK_FROM = (800, 400)
frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
def firework(d, g, t, k):
    t0, x, y, R, (c1, c2) = FW[k]
    u = t - t0
    if u < -0.4 or u > 1.4: return
    if u < 0:                                                    # rising rocket trail
        v = (u + 0.4)/0.4; yy = 1250 - (1250 - y)*ss(v)
        for j in range(6):
            yj = yy + j*28; al = (1 - j/6)*0.9
            d.ellipse((x - 6, yj - 6, x + 6, yj + 6), fill=(255, 235, 200, int(255*al)))
        return
    al = max(0.0, 1 - u/1.4)**1.2
    rr = R*(1 - math.exp(-u*5))
    if u < 0.2: g.ellipse((x - 170, y - 170, x + 170, y + 170), fill=(255, 245, 230, int(170*(1 - u/0.2)**2)))
    g.ellipse((x - rr*0.8, y - rr*0.8, x + rr*0.8, y + rr*0.8), fill=PAL[c1] + (int(30*al),))
    for i, (ang, sp) in enumerate(FWP[k]):
        col = PAL[c1] if i % 2 == 0 else PAL[c2]
        for j in range(4):                                       # short trails
            uj = max(0.0, u - j*0.035); rj = R*sp*(1 - math.exp(-uj*5))
            px = x + rj*math.cos(ang); py = y + rj*math.sin(ang) + 90*uj*uj
            r = (14 - 3*j)*(0.6 + 0.4*al)
            d.ellipse((px - r, py - r, px + r, py + r), fill=col + (int(255*al*(1 - j/4)),))
        if u > 0.5 and (i + int(u*20)) % 3 == 0:                 # twinkle
            px = x + rr*sp*math.cos(ang); py = y + rr*sp*math.sin(ang) + 90*u*u
            star(d, px, py, 14*al, (255, 255, 255, int(255*al)))
for i, f in enumerate(frames):
    t = i/FPS; fn = int(os.path.basename(f)[2:6])
    tr = TR.get(fn, {"nose": [540, 1000], "gem": [540, 800], "head": [540, 640]})
    (nx, ny), (gx, gy) = tr["nose"], tr["gem"]
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(G)
    for k in range(len(FW)): firework(d, g, t, k)
    # the little spark that drifts down onto her nose
    if T_SPARK[0] - 0.4 <= t < T_SNEEZE:
        if t < T_SPARK[1]:
            u = ss((t - T_SPARK[0] + 0.4)/(T_SPARK[1] - T_SPARK[0] + 0.4))
            sx = SPARK_FROM[0] + (nx - SPARK_FROM[0])*u + 70*math.sin(u*9)*(1 - u); sy = SPARK_FROM[1] + (ny - 18 - SPARK_FROM[1])*u
        else: sx, sy = nx, ny - 18
        tw = 0.8 + 0.2*math.sin(t*25)
        g.ellipse((sx - 40, sy - 40, sx + 40, sy + 40), fill=(255, 230, 150, int(170*tw)))
        star(d, sx, sy, 30*tw, (255, 250, 210, 255)); d.ellipse((sx - 7, sy - 7, sx + 7, sy + 7), fill=(255, 255, 255, 255))
    # gem sparkle while she admires the sky crystals
    if T_WOW <= t < T_SPARK[0] + 0.3:
        al = win(t, T_WOW, T_SPARK[0] + 0.3, 0.15, 0.2)*(0.6 + 0.4*math.sin(t*10))
        star(d, gx + 50, gy - 40, 22, (200, 255, 250, int(255*al)))
    # glitter firework from her nose on the sneeze
    u = t - T_SNEEZE
    if 0 <= u < 1.3:
        al = max(0.0, 1 - u/1.3)
        if u < 0.15: g.ellipse((nx - 110, ny - 110, nx + 110, ny + 110), fill=(255, 220, 245, int(200*(1 - u/0.15))))
        for ang, sp, col, r in SNZ:
            dd = sp*(1 - math.exp(-u*4)); px = nx + dd*math.cos(ang); py = ny + dd*math.sin(ang) + 260*u*u
            if (int(u*24) + int(r)) % 4 == 0: star(d, px, py, r*1.8*al, col + (int(255*al),))
            else: d.ellipse((px - r*al, py - r*al, px + r*al, py + r*al), fill=col + (int(255*al),))
    for k in range(6):                                            # hearts at the end
        u = t - 6.6 - 0.2*k
        if 0 <= u < 0.9:
            al = math.sin(math.pi*u/0.9)
            heart(d, 540 + (-330, 320, -260, 280, -60, 120)[k], 900 + (0, 60, 260, 230, -60, -40)[k] - 60*u, 26, (255, 150, 200, int(230*al)))
    im.alpha_composite(G.filter(ImageFilter.GaussianBlur(30)))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(1.4)))
    for c, s in zip(COUNT, ("3…", "2…", "1…")):
        pop_text(im, t, c, s, W//2, 260, 190, 0.4)
    pop_text(im, t, T_BOOM, "*BOOM!*", W//2, 250, 160, T_WOW - T_BOOM)
    text(im, (W//2, 250), "…Sky crystals?!", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_WOW, T_SPARK[0] + 0.15, 0.06, 0.12))
    text(im, (W//2, 250), "One for me?!", ImageFont.truetype(FR, 100), (255, 255, 255), win(t, T_SPARK[0] + 0.15, T_SPARK[1] + 0.1, 0.08, 0.1))
    pop_text(im, t, T_SPARK[1], "*boop*", W//2 + 330, 930, 64, 0.6)
    text(im, (W//2, 250), "Ah… AH…", ImageFont.truetype(FR, 110), (255, 255, 255), win(t, T_AH, T_SNEEZE, 0.08, 0.05))
    pop_text(im, t, T_SNEEZE, "ACHOO!!", W//2, 250, 160, T_END - T_SNEEZE + 0.05)
    pop_text(im, t, T_END + 0.1, "Happy New Year!", W//2, 250, 110, 5.0)
    text(im, (W//2, 1700), "What's YOUR wish for 2027?", ImageFont.truetype(FR, 60), (235, 220, 255), ss((t - 7.0)/0.4))
    text(im, (W//2, 1820), "nomi · day 22", fTag, (200, 190, 240), 0.55)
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
def boom(v):
    tl = np.arange(int(SR*1.2))/SR
    nz = np.convolve(rng.standard_normal(len(tl)), np.ones(80)/80, mode="same")
    return (v*np.exp(-tl*4)*(np.sin(2*np.pi*(70 - 20*tl)*tl) + 3*nz)).astype(np.float32)
def crackle(L, v):
    s = np.zeros(int(SR*L), np.float32)
    for _ in range(int(L*40)):
        i = rng.integers(0, len(s) - 400); s[i:i+300] += (rng.standard_normal(300)*np.exp(-np.arange(300)/40)).astype(np.float32)
    return (v*s*np.linspace(1, 0.2, len(s))).astype(np.float32)
for c, f in zip((0.05, 0.45, 0.85), (880, 880, 1320)): add(tone([f, 2*f], 0.25, 10, 0.08), c)       # countdown blips
fw_t = [1.25, 2.25, 2.75, 6.25, 6.7, 7.15, 7.7]
for k, t0 in enumerate(fw_t):
    big = k == 0
    add(chirp(600, 2200, 0.38, 0.04), t0 - 0.4)                                                      # rocket whistle
    add(boom(0.55 if big else 0.25), t0); add(crackle(1.0, 0.06 if big else 0.035), t0 + 0.25)
add(chirp(500, 1500, 0.2, 0.13), T_BOOM + 0.03)                                                       # startled "eep!"
add(chirp(500, 1000, 0.45, 0.08), T_WOW + 0.05)                                                       # "ooooh"
add(tone([2637, 3136], 0.5, 8, 0.05), T_WOW + 0.1)
add(chirp(2400, 1600, 1.0, 0.03, vib=120), T_SPARK[0])                                                # twinkling spark
add(tone([1568, 3136], 0.2, 20, 0.07), T_SPARK[1])                                                    # boop
add(chirp(420, 700, 0.35, 0.07), T_AH + 0.05); add(chirp(480, 820, 0.4, 0.08), T_AH + 0.45)           # ah… AH…
add(whoosh(0.4, 0.25, 8), T_SNEEZE); add(chirp(1100, 500, 0.25, 0.12), T_SNEEZE)                     # ACHOO
add(tone([2093, 2637, 3136], 0.8, 5, 0.04), T_SNEEZE + 0.05)                                          # glitter
mel = [(6.15, 1046.5), (6.45, 1318.5), (6.75, 1568.0), (7.05, 2093.0), (7.5, 1568.0), (7.8, 2093.0)]
for t0, f in mel: add(tone([f, 2*f], 0.45, 6, 0.035), t0)
for t0, f in [(0.0, 261.6), (2.0, 220.0), (6.15, 261.6), (6.75, 392.0)]: add(tone([f, 2*f], 0.9, 3, 0.05), t0)
for k in range(3): add(chirp(700, 950, 0.09, 0.05), 7.4 + 0.13*k)                                   # giggle
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day022.mp4"], check=True)
print("ok")
