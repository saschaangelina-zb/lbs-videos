# Day 007 compose: tiny winter hat – texts, sparkles, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
H1 = (0.1, 0.5, 1.15, 1.55, 1.85)
H2 = (2.2, 2.6, 3.35, 3.75, 4.05)
T_EARS, H3_DROP, H3_LAND, T_POPUP, T_FLIP_END = 4.35, 4.6, 5.0, 6.15, 6.85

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


rs = __import__("random").Random(5)
SPARK = [(rs.uniform(260, 820), rs.uniform(300, 700), rs.uniform(14, 26), rs.uniform(0, 0.5)) for _ in range(10)]

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    # sparkles when the hat lands perfectly at the end
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for x, y, r, dl in SPARK:
        u = t - T_FLIP_END - dl
        if 0 <= u < 0.9:
            al = math.sin(math.pi*u/0.9); rr = r*(0.6 + 0.6*math.sin(math.pi*u/0.9))
            star(d, x, y + 1, rr + 5, (42, 22, 80, int(200*al))); star(d, x, y, rr, (255, 240, 160, int(255*al)))
    im.alpha_composite(L)
    text(im, (W//2, 250), "Nomi got a tiny hat!", ImageFont.truetype(FR, 76), (255, 255, 255), win(t, 0.0, H1[2], 0.01, 0.15))
    pop_text(im, t, H1[4] - 0.1, "Oops.", W//2, 280, 100, 0.8)
    pop_text(im, t, H2[1] + 0.25, "Hold still…", W//2, 280, 84, 0.75)
    pop_text(im, t, H2[4] - 0.15, "Nooo!", W//2, 280, 110, 0.75)
    pop_text(im, t, T_EARS - 0.05, "Ears down!", W//2, 280, 92, 0.75)
    pop_text(im, t, H3_LAND + 0.3, "It stays!!", W//2, 280, 100, 0.85)
    pop_text(im, t, T_POPUP, "*BOING*", W//2, 1380, 110, 0.7)
    text(im, (W//2, 250), "Perfect fit!", ImageFont.truetype(FR, 92), (255, 255, 255), ss((t - T_FLIP_END - 0.1)/0.3))
    text(im, (W//2, 1560), "What should Nomi wear next?", ImageFont.truetype(FR, 64), (235, 220, 255), ss((t - T_FLIP_END - 0.5)/0.4))
    text(im, (W//2, 1820), "nomi · day 7", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(7)
# cosy plucky winter tune (G major, own), tiny bells
mel = [(0.0, 392.0), (0.25, 493.9), (0.5, 587.3), (1.0, 523.3), (1.25, 493.9), (1.5, 440.0), (2.0, 392.0), (2.25, 440.0), (2.5, 493.9), (3.0, 440.0)]
for t0, f in mel: add(tone([f, 2*f], 0.35, 8, 0.045), t0)
for t0, f in [(0.0, 196.0), (0.5, 293.7), (1.0, 261.6), (1.5, 293.7), (2.0, 196.0), (2.5, 293.7), (3.0, 261.6)]: add(tone([f, 2*f], 0.4, 9, 0.08), t0)
for k in range(8): add(tone([2637.0 + 300*(k % 2)], 0.25, 14, 0.02), 0.125 + 0.5*k)
for H in (H1, H2):
    add(chirp(1200, 500, 0.35, 0.10), H[0])                      # whoosh down
    add(tone([660, 990], 0.25, 14, 0.12), H[1])                  # soft "pomf" on the head
    add(chirp(600, 250, H[3] - H[2], 0.12, vib=8), H[2])          # slide off (sad trombone-ish)
    add(chirp(180, 90, 0.15, 0.3), H[4])                          # plop on the floor
add(chirp(500, 380, 0.4, 0.08, vib=20), H2[1] + 0.3)              # holding still… tremble
add(chirp(400, 250, 0.25, 0.12), T_EARS)                          # ears down
add(chirp(1200, 500, 0.35, 0.10), H3_DROP); add(tone([660, 990], 0.25, 14, 0.12), H3_LAND)
add(tone([523.3, 659.3, 784.0], 0.8, 3, 0.07), H3_LAND + 0.3)     # proud chord
add(chirp(150, 900, 0.3, 0.35, vib=40), T_POPUP)                  # BOING
add(chirp(500, 1400, 0.5, 0.08), T_POPUP + 0.05)
add(tone([660, 990], 0.25, 14, 0.14), T_FLIP_END)
add(tone([784.0, 987.8, 1174.7], 1.5, 2.2, 0.07), T_FLIP_END + 0.1); add(tone([1568.0], 1.0, 3, 0.04), T_FLIP_END + 0.3)
for k in range(5): add(tone([2093 + 250*(k % 3)], 0.3, 12, 0.03), T_FLIP_END + 0.15*k)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day007.mp4"], check=True)
print("ok")
