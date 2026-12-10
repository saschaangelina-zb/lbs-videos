import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.0
W, H = 1080, 1920
FB = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FL = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fHi = ImageFont.truetype(FR, 138); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_LAND, T_AH, T_SNEEZE, T_BLESS, T_HOP = 1.5, 2.3, 3.5, 4.9, 5.6
fBig = ImageFont.truetype(FR, 170)

def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.3, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

def text(im, xy, s, font, col, al, glow=(170, 140, 255), sw=None):
    # Nomi style: soft rounded font, thick dark-violet outline, gentle glow, small pop-in
    if al <= 0.01: return
    sw = sw or max(6, font.size//9)
    L = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text(xy, s, font=font, fill=glow + (int(150*al),), anchor="mm", stroke_width=sw+8, stroke_fill=glow + (int(150*al),))
    L = L.filter(ImageFilter.GaussianBlur(18))
    d = ImageDraw.Draw(L)
    d.text((xy[0], xy[1]+6), s, font=font, fill=(20, 8, 45, int(160*al)), anchor="mm", stroke_width=sw, stroke_fill=(20, 8, 45, int(160*al)))
    d.text(xy, s, font=font, fill=col + (int(255*al),), anchor="mm", stroke_width=sw, stroke_fill=(42, 22, 80, int(255*al)))
    im.alpha_composite(L)

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    if T_SNEEZE <= t < T_SNEEZE+0.25:   # tiny camera shake on the sneeze
        k = int(18*(1-(t-T_SNEEZE)/0.25)); big = im.resize((W+60, H+106), Image.LANCZOS)
        ox, oy = 30 + k*((i % 2)*2-1), 53 + k//2; im = big.crop((ox, oy, ox+W, oy+H))
    text(im, (W//2, 300), "Nomi's first snow…", fTop, (255, 255, 255), win(t, 0.1, T_LAND+0.1))
    text(im, (W//2, 300), "It landed on her nose.", fTop, (255, 255, 255), win(t, T_LAND+0.1, T_AH+0.1))
    ah = "Ah…" if t < T_AH+0.6 else "Ah… ahh…"
    text(im, (W//2, 300), ah, fTop, (235, 225, 255), win(t, T_AH+0.1, T_SNEEZE, 0.2, 0.05))
    pop = 1 + 0.25*math.exp(-max(0, t-T_SNEEZE)*10)
    if t >= T_SNEEZE:
        fb = ImageFont.truetype(FR, int(170*pop))
        text(im, (W//2, 330), "ACHOO!", fb, (255, 255, 255), win(t, T_SNEEZE, T_BLESS-0.1, 0.03, 0.3))
    text(im, (W//2, 320), "Bless you, Nomi.", fSub, (255, 255, 255), win(t, T_BLESS, 9.0, 0.3, 0.3))
    text(im, (W//2, 1560), "Have you seen snow yet?", fSub, (235, 220, 255), ss((t-6.4)/0.4))
    text(im, (W//2, 1820), "nomi · day 2", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- soft, cute sound design ----------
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
rng = np.random.default_rng(3)
# winter pad (F major add9) + sleigh-ish soft bells
pad = sum(np.sin(2*np.pi*f*ts + k) for k, f in enumerate([174.6, 220.0, 261.6, 392.0]))
a += (0.045*pad*np.minimum(1, ts/1.0)*np.minimum(1, (DUR-ts)/1.0)).astype(np.float32)
for k, (t0, f) in enumerate([(0.15, 1046.5), (0.5, 1174.7), (0.85, 1318.5), (1.2, 1568)]): add(tone([f, 2*f], 1.0, 4, 0.07), t0)
for k in range(10): add(tone([2400 + 90*(k % 4)], 0.2, 20, 0.02), 0.1 + k*0.27)
# landing: tiny "tink" + surprised chirp
add(tone([2093, 3136], 0.6, 6, 0.12), T_LAND); add(chirp(600, 900, 0.15, 0.12), T_LAND+0.25)
# sneeze build: rising "ah" chirps, breath noise
add(chirp(380, 520, 0.35, 0.16), T_AH+0.05); add(chirp(420, 640, 0.45, 0.18), T_AH+0.6)
nz = rng.standard_normal(int(SR*0.8)).astype(np.float32)*np.linspace(0, 1, int(SR*0.8)).astype(np.float32)
add(np.convolve(nz, np.ones(40)/40, "same").astype(np.float32), T_AH+0.3, 0.05)
# ACHOO: noise burst + downward cute voice + glitter cascade
L = int(SR*0.35); tl = np.arange(L)/SR
add((rng.standard_normal(L)*np.exp(-tl*12)).astype(np.float32), T_SNEEZE, 0.35)
add(chirp(900, 300, 0.3, 0.3), T_SNEEZE+0.02)
for k in range(16): add(tone([1600 + 120*(k*7 % 11)], 0.35, 12, 0.05), T_SNEEZE+0.05 + k*0.06)
# dazed blinks, bless-you chime, happy hop
add(chirp(500, 450, 0.12, 0.08), 4.3); add(chirp(520, 470, 0.12, 0.08), 4.6)
for t0, f in [(T_BLESS, 784), (T_BLESS+0.2, 1046.5), (T_BLESS+0.4, 1318.5)]: add(tone([f], 1.0, 4, 0.08), t0)
add(chirp(300, 900, 0.25, 0.2), T_HOP); add(chirp(700, 350, 0.2, 0.12), T_HOP+0.55)
add(chirp(520, 700, 0.15, 0.18), 6.5); add(chirp(700, 950, 0.2, 0.18), 6.68)
for t0, f in [(6.9, 1318.5), (7.2, 1568), (7.5, 2093)]: add(tone([f], 0.9, 4, 0.06), t0)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day002.mp4"], check=True)
print("ok")
