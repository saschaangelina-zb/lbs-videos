import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
JOLTS = [1.25, 3.0]; T_SLEEP, T_DEEP = 3.55, 4.6
BUBS = [5.0, 6.15, 7.3]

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

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    # slowly darken the edges once she falls asleep (cosy "lights out" vignette)
    dk = 0.35*ss((t - T_SLEEP)/1.5)
    if dk > 0.01:
        yy, xx = np.mgrid[0:H, 0:W]
        r = np.sqrt(((xx - W/2)/(W*0.62))**2 + ((yy - H*0.5)/(H*0.55))**2)
        m = (np.clip(r - 0.45, 0, 1)*dk*255).astype(np.uint8)
        V = Image.new("RGBA", (W, H), (8, 4, 20, 0)); V.putalpha(Image.fromarray(m)); im.alpha_composite(V)
    text(im, (W//2, 260), "Nomi is trying to stay awake…", ImageFont.truetype(FR, 62), (255, 255, 255), win(t, 0.0, T_SLEEP+0.1, 0.01, 0.25))
    pop_text(im, t, JOLTS[0], "I'm up!", 820, 430, 84)
    pop_text(im, t, JOLTS[1], "I'm up!!", 260, 430, 96)
    text(im, (W//2, 260), "…", fTop, (255, 255, 255), win(t, T_SLEEP+0.1, T_DEEP+0.2, 0.2, 0.2))
    for k, tb in enumerate(BUBS):   # floating "z" next to each dream bubble
        u = t - tb
        if 0 <= u < 1.6:
            text(im, (int(760 + 70*u + 18*k), int(560 - 120*u)), "z" if k != 1 else "Z",
                 ImageFont.truetype(FR, 84 + 16*k), (235, 225, 255), win(t, tb, tb+1.6, 0.15, 0.5))
    text(im, (W//2, 260), "Good night, Nomi.", fTop, (255, 255, 255), ss((t - T_DEEP)/0.4))
    text(im, (W//2, 1560), "Who else is sleepy?", fSub, (235, 220, 255), ss((t - 6.6)/0.4))
    text(im, (W//2, 1820), "nomi · day 4", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- soft lullaby sound design ----------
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
rng = np.random.default_rng(7)
# warm pad (F major), music-box lullaby melody (own tune)
pad = sum(np.sin(2*np.pi*f*ts + k) for k, f in enumerate([87.3, 130.8, 174.6, 220.0]))
env = np.minimum(1, ts/0.6)*np.minimum(1, (DUR-ts)/1.0)
a += (0.035*pad*env).astype(np.float32)
mel = [(0.1, 698.5), (0.55, 880.0), (1.0, 784.0), (1.7, 698.5), (2.15, 587.3), (2.6, 659.3),
       (3.6, 698.5), (4.2, 523.3), (4.9, 587.3), (5.6, 523.3), (6.4, 440.0), (7.2, 349.2)]
for t0, f in mel:
    jolted = any(tj - 0.05 < t0 < tj + 0.3 for tj in JOLTS)
    if not jolted: add(tone([f, 2*f], 1.2, 3.5, 0.06), t0)
# nodding: soft descending slide; jolts: quick surprised "boing" + sparkle
for t0, tj in [(0.35, 1.25), (1.85, 3.0)]:
    add(chirp(620, 380, tj - t0 - 0.1, 0.07), t0 + 0.1)
    add(chirp(500, 1300, 0.1, 0.3), tj); add(tone([1800], 0.12, 30, 0.08), tj+0.02)
    for j in range(3): add(tone([2093 + 300*j], 0.25, 14, 0.04), tj+0.05+0.07*j)
    add(chirp(500, 300, 0.12, 0.08), tj+0.4)
# falling asleep: long sleepy sigh
add(chirp(560, 300, 0.9, 0.12), T_SLEEP)
L = int(SR*0.9); tl = np.arange(L)/SR
add((np.convolve(rng.standard_normal(L), np.ones(50)/50, "same")*np.sin(np.pi*tl/0.9)**2).astype(np.float32), T_SLEEP+0.1, 0.18)
# tiny snores (cute whistle in, soft puff out) + dream-bubble pops
for tb in BUBS:
    add(chirp(300, 420, 0.4, 0.06), tb - 0.35)
    L = int(SR*0.35); tl = np.arange(L)/SR
    add((np.convolve(rng.standard_normal(L), np.ones(80)/80, "same")*np.sin(np.pi*tl/0.35)**2).astype(np.float32), tb + 0.1, 0.1)
    add(tone([1568], 0.4, 10, 0.03), tb + 1.5); add(tone([2093], 0.3, 14, 0.025), tb + 1.55)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day004.mp4"], check=True)
print("ok")
