# Day 018 compose: How Nomi came to our world – Part 2 (crystal cave). Texts, light halo + trail, beam from the
# ceiling crack, swirl lines, pop flash, own sound design.
import glob, math, subprocess, wave, os, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTag = ImageFont.truetype(FR, 34)
H1 = (0.4, 1.0); H2 = (1.5, 2.2); T_W0, T_J0, T_J1 = 2.7, 3.2, 3.75; T_UP1, T_GONE = 4.7, 5.25; T_FR = 5.4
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
rs = __import__("random").Random(18)
MOTES = [(rs.uniform(-1, 1), rs.uniform(0, 1), rs.uniform(6, 13), rs.uniform(0.6, 1.4)) for _ in range(26)]
BURST = [(rs.uniform(0, 6.28), rs.uniform(300, 700), rs.uniform(10, 20)) for _ in range(14)]
trail = []

frames = sorted(glob.glob(os.path.join(FD, "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS; fn = i + 1
    tr = track.get(fn, track.get(fn - 1, {}))
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    beam = win(t, T_J1 - 0.15, T_GONE + 0.1, 0.2, 0.15)
    G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(G)
    lon = 1.0 if t < T_GONE else 0.0
    if lon and "light" in tr:
        lx, ly = tr["light"]; trail.append((lx, ly))
        r = 95 + 18*math.sin(t*7)
        g.ellipse((lx - r, ly - r, lx + r, ly + r), fill=(255, 225, 160, 190))
    if beam > 0 and "body" in tr:                                  # the beam from the ceiling crack
        bx, by = tr["body"]; tx = tr.get("top", [W/2, -100])[0]
        g.polygon([(tx - 90, -50), (tx + 90, -50), (bx + 260, by + 260), (bx - 260, by + 260)], fill=(255, 238, 190, int(55*beam)))
        g.ellipse((tx - 300, -260, tx + 300, 160), fill=(255, 245, 215, int(230*beam)))
    flash = 1 - ss((t - T_GONE)/0.5) if t >= T_GONE else 0.0
    if flash > 0:
        g.ellipse((W/2 - 420, -380, W/2 + 420, 300), fill=(255, 250, 230, int(255*flash)))
    G = G.filter(ImageFilter.GaussianBlur(40)); im.alpha_composite(G)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if lon and len(trail) > 1:                                     # sparkly trail of the light
        n = len(trail)
        for j in range(max(0, n - 14), n - 1):
            al = (j - (n - 14))/14; x, y = trail[j]
            star(d, x + 8*math.sin(j*1.7), y + 8*math.cos(j*2.3), 8 + 10*al, (255, 240, 190, int(200*al)))
        lx, ly = trail[-1]
        for k in range(4):
            a = k*math.pi/2 + t*0.8; rr = 70 + 15*math.sin(t*6 + k)
            d.line((lx, ly, lx + rr*math.cos(a), ly + rr*math.sin(a)), fill=(255, 245, 210, 200), width=4)
    if beam > 0 and "body" in tr:                                  # motes rising in the beam + swirl lines
        bx, by = tr["body"]; tx = tr.get("top", [W/2, -100])[0]
        for u0, v0, r, sp in MOTES:
            v = (v0 + t*sp*0.5) % 1.0; yy = by + 200 - v*(by + 250)
            ww = 90 + (260 - 90)*(yy + 50)/(by + 310); xx = tx + (bx - tx)*(yy + 50)/(by + 310) + u0*ww*0.8
            star(d, xx, yy, r, (255, 248, 215, int(220*beam*math.sin(math.pi*v))))
        if t < T_UP1 + 0.3:
            for k in range(3):
                a0 = t*9 + k*2.1; rr = 300 + 30*k
                d.arc((bx - rr, by - rr*0.45, bx + rr, by + rr*0.45), math.degrees(a0), math.degrees(a0) + 70, fill=(255, 250, 230, int(220*beam)), width=7)
    if flash > 0:                                                  # *pop* sparkle burst at the crack
        u = t - T_GONE
        for a, sp, r in BURST:
            x = W/2 + math.cos(a)*sp*u; y = 40 + abs(math.sin(a))*sp*u + 500*u*u
            star(d, x, y, r*(1 - 0.5*u), (255, 240, 200, int(255*flash)))
    for k in range(2):                                             # "?" over the friends
        key = "f%d" % k
        if key in tr and t >= T_FR + 1.1:
            fx, fy = tr[key]; al = ss((t - T_FR - 1.1 - 0.2*k)/0.25)
            text(im, (fx, fy - 30 - 8*math.sin(t*5 + k)), "?", ImageFont.truetype(FR, 64), (255, 255, 255), al)
    L2 = L.filter(ImageFilter.GaussianBlur(1.0)); im.alpha_composite(L2)
    # texts
    text(im, (W//2, 150), "How Nomi came to our world · Part 2", ImageFont.truetype(FR, 46), (235, 220, 255), 0.95)
    pop_text(im, t, 0.3, "Wait!", W//2, 300, 100, 0.95)
    pop_text(im, t, 1.35, "Come back!", W//2, 300, 100, 1.15)
    text(im, (W//2, 300), "One BIG jump…", ImageFont.truetype(FR, 92), (255, 255, 255), win(t, T_W0 - 0.05, T_J0 + 0.15, 0.05, 0.15))
    pop_text(im, t, 3.8, "WHOOOSH!", W//2, 1250, 120, 1.4, (255, 240, 200))
    pop_text(im, t, T_GONE, "*pop*", W//2, 360, 96, 0.7, (255, 245, 220))
    pop_text(im, t, 6.0, "…Nomi?", W//2, 880, 96, 0.9)
    text(im, (W//2, 1480), "To be continued…", ImageFont.truetype(FR, 78), (255, 235, 190), ss((t - 6.9)/0.4), glow=(255, 200, 120))
    text(im, (W//2, 1620), "Where will Nomi land?", ImageFont.truetype(FR, 62), (235, 220, 255), ss((t - 7.3)/0.4))
    text(im, (W//2, 1820), "nomi · part 2", fTag, (200, 190, 240), 0.55)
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
pad *= (0.6 + 0.4*np.sin(2*np.pi*0.25*ts))*np.minimum(1, ts/0.3)*(1 - 0.6*(ts > 5.3))
a += pad.astype(np.float32)
# hum of the light
hl = np.arange(int(SR*T_GONE))/SR
add((0.03*np.sin(2*np.pi*523.3*hl)*(1 + 0.3*np.sin(2*np.pi*5*hl))).astype(np.float32), 0)
# light zips away 3 times (twinkle up)
for t0 in (0.15, 1.0, 2.2):
    for j in range(4): add(tone([1568.0 + 220*j], 0.25, 9, 0.045), t0 + 0.06*j)
# hops (boing) + voice chirps
for (h0, h1) in (H1, H2):
    add(chirp(300, 700, 0.25, 0.14), h0); add(thud(0.2, 0.22), h1)
add(chirp(600, 1100, 0.2, 0.12), 0.32); add(chirp(1000, 800, 0.15, 0.09), 0.55)          # "Wait!"
add(chirp(700, 1200, 0.18, 0.12), 1.37); add(chirp(1200, 900, 0.25, 0.1), 1.6)           # "Come back!"
# wind-up (rising rumble) + big jump
tl = np.arange(int(SR*0.5))/SR; add((0.08*np.sin(2*np.pi*(120 + 200*tl)*tl)*tl/0.5).astype(np.float32), T_W0)
add(chirp(250, 900, 0.4, 0.18), T_J0)
# beam: shimmering chord + rising whoosh
for j, f in enumerate((659.3, 830.6, 987.8, 1318.5)): add(tone([f, 2*f], 1.6, 1.2, 0.035), T_J1 - 0.1 + 0.05*j)
L_ = T_GONE - T_J1 + 0.2; tl = np.arange(int(SR*L_))/SR
nz = rng.standard_normal(len(tl)).astype(np.float32)
k_ = np.ones(60)/60; low = np.convolve(nz, k_, mode="same"); hi = nz - low
mixw = (tl/L_)**1.5
add((0.5*(np.sin(np.pi*tl/L_*0.95)**0.5)*((1 - mixw)*low*3 + mixw*hi*0.6)).astype(np.float32), T_J1)
add(chirp(800, 1500, 0.35, 0.1), 3.85); add(chirp(1500, 2200, 0.3, 0.08), T_UP1)          # "wheee!"
# *pop*
add(tone([1200.0], 0.12, 30, 0.3), T_GONE); add(chirp(2000, 600, 0.12, 0.12), T_GONE)
for j in range(6): add(tone([2637.0 - 150*j], 0.3, 9, 0.035), T_GONE + 0.05 + 0.07*j)
# friends: tiny hops + "nomi?"
for j in range(5): add(thud(0.1, 0.06, 260), T_FR + 0.22*j)
add(chirp(700, 950, 0.2, 0.09), 6.0); add(chirp(800, 1100, 0.25, 0.08), 6.3)
# cliffhanger chord
add(tone([220.0, 261.6, 329.6, 440.0], 1.6, 1.8, 0.07), 6.9)
add(tone([1760.0, 2093.0], 0.6, 5, 0.04), 7.35)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day018.mp4"], check=True)
print("ok")
