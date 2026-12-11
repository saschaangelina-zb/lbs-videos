import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
FB = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FL = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fHi = ImageFont.truetype(FR, 138); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
HICS = [0.45, 1.45, 2.45]; T_HOLD, T_REL, T_LAST = 3.4, 5.3, 6.55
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
def hic_text(im, t, t0, x, y, size):
    u = t - t0
    if u < 0 or u > 0.9: return
    pop = 1 + 0.35*math.exp(-u*12)
    text(im, (x, y - int(40*u)), "*hic*", ImageFont.truetype(FR, int(size*pop)), (255, 255, 255), win(t, t0, t0+0.9, 0.03, 0.3))
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    if T_LAST <= t < T_LAST+0.2:   # tiny camera shake on the last big hic
        k = int(16*(1-(t-T_LAST)/0.2)); big = im.resize((W+60, H+106), Image.LANCZOS)
        ox, oy = 30 + k*((i % 2)*2-1), 53 + k//2; im = big.crop((ox, oy, ox+W, oy+H))
    text(im, (W//2, 260), "Nomi has the hiccups…", fTop, (255, 255, 255), win(t, 0.0, T_HOLD-0.1, 0.01, 0.25))
    for k, (t0, x) in enumerate(zip(HICS, (820, 260, 820))): hic_text(im, t, t0, x, 430, 80 + 14*k)
    text(im, (W//2, 260), "Hold your breath, Nomi!", fTop, (255, 255, 255), win(t, T_HOLD-0.05, T_REL+0.05, 0.25, 0.2))
    if T_HOLD+0.6 <= t < T_REL:
        n = 1 + int((t - T_HOLD - 0.6)/0.45)
        text(im, (W//2, 400), "." * min(n, 4) if n < 4 else "Mmmph…", fSub, (235, 225, 255), 1.0)
    text(im, (W//2, 260), "…Did it work?", fTop, (255, 255, 255), win(t, T_REL+0.25, T_LAST, 0.25, 0.05))
    if t >= T_LAST:
        pop = 1 + 0.3*math.exp(-(t-T_LAST)*10)
        text(im, (W//2, 300), "*HIC!*", ImageFont.truetype(FR, int(170*pop)), (255, 255, 255), win(t, T_LAST, DUR+1, 0.03, 0.3))
    text(im, (W//2, 1560), "How do YOU stop hiccups?", fSub, (235, 220, 255), ss((t-7.2)/0.4))
    text(im, (W//2, 1820), "nomi · day 3", fTag, (200, 190, 240), 0.55)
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
rng = np.random.default_rng(5)
# playful plucky bass + pad (C major), stops during the breath hold (tension), returns after
pad = sum(np.sin(2*np.pi*f*ts + k) for k, f in enumerate([130.8, 196.0, 261.6, 329.6]))
env = np.minimum(1, ts/0.4)*np.minimum(1, (DUR-ts)/0.8)
hold = 1 - 0.8*np.clip((ts-T_HOLD)/0.3, 0, 1)*np.clip(1-(ts-T_REL)/0.3, 0, 1)
a += (0.04*pad*env*hold).astype(np.float32)
for k in range(12):
    t0 = 0.1 + k*0.5
    if T_HOLD-0.1 < t0 < T_REL+0.3: continue
    add(tone([[130.8, 196.0, 164.8, 196.0][k % 4]], 0.35, 9, 0.12), t0)
# hiccups: quick cute rising "hic" voice + pop, each one higher
for k, t0 in enumerate(HICS):
    add(chirp(700 + 120*k, 1250 + 180*k, 0.09, 0.3), t0); add(tone([1800 + 200*k], 0.12, 30, 0.08), t0+0.02)
    for j in range(3): add(tone([2093 + 300*j + 150*k], 0.25, 14, 0.04), t0+0.05+0.07*j)
    add(chirp(500, 300, 0.12, 0.08), t0+0.5)   # landing boing
# breath hold: puff inhale, muffled hum with tremble
L = int(SR*0.4); add((np.convolve(rng.standard_normal(L), np.ones(60)/60, "same")*np.linspace(0, 1, L)).astype(np.float32), T_HOLD, 0.25)
tl = np.arange(int(SR*(T_REL-T_HOLD-0.4)))/SR
hum = 0.09*np.sin(2*np.pi*(240 + 6*np.sin(2*np.pi*9*tl))*tl)*np.minimum(1, tl/0.3)
add(hum.astype(np.float32), T_HOLD+0.4)
# release: whoosh exhale + relieved sigh + sparkle
L = int(SR*0.6); tl = np.arange(L)/SR
add((np.convolve(rng.standard_normal(L), np.ones(30)/30, "same")*np.exp(-tl*5)).astype(np.float32), T_REL, 0.35)
add(chirp(600, 380, 0.4, 0.14), T_REL+0.1)
for t0, f in [(T_REL+0.4, 1046.5), (T_REL+0.6, 1318.5), (T_REL+0.8, 1568)]: add(tone([f], 0.8, 5, 0.06), t0)
# last big HIC: bigger voice + boing + glitter cascade
add(chirp(800, 1700, 0.11, 0.42), T_LAST); add(tone([2400], 0.15, 25, 0.1), T_LAST+0.02)
for k in range(12): add(tone([1500 + 130*(k*7 % 11)], 0.3, 12, 0.05), T_LAST+0.05 + k*0.05)
add(chirp(450, 250, 0.2, 0.14), T_LAST+0.7); add(chirp(520, 700, 0.15, 0.14), T_LAST+1.0)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day003.mp4"], check=True)
print("ok")
