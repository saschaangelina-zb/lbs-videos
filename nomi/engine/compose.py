import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 10.0
W, H = 1080, 1920
FB = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
FL = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fHi = ImageFont.truetype(FR, 138); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T_LAND, T_POP, T_OPEN, T_HOP, T_HI = 2.2, 3.0, 5.0, 6.6, 7.4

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
    # hook
    text(im, (W//2, 290), "Something tiny", fTop, (255, 255, 255), win(t, 0.2, 3.0))
    text(im, (W//2, 380), "just fell from the sky…", fTop, (255, 255, 255), win(t, 0.2, 3.0))
    text(im, (W//2, 330), "Shh… it’s asleep.", fTop, (235, 225, 255), win(t, 3.4, 5.0))
    text(im, (W//2, 330), "Hi. I’m Nomi.", fHi, (255, 255, 255), ss((t-T_HI)/0.35))
    text(im, (W//2, 1560), "Will you be my first friend?", fSub, (235, 220, 255), ss((t-8.3)/0.4))
    text(im, (W//2, 1820), "nomi · day 1", fTag, (200, 190, 240), 0.55)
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
# dreamy pad (C major 7)
pad = sum(np.sin(2*np.pi*f*ts + k) for k, f in enumerate([130.8, 196.0, 246.9, 329.6]))
a += (0.05*pad*np.minimum(1, ts/1.5)*np.minimum(1, (DUR-ts)/1.0)).astype(np.float32)
# music box melody
mel = [(0.3, 784), (0.75, 659.3), (1.2, 784), (1.65, 880), (2.1, 784)]
for t0, f in mel: add(tone([f, 2*f], 1.2, 3.5, 0.10), t0)
# falling sparkle, landing, swelling, POP
for k in range(12): add(tone([1800 + 140*k], 0.25, 18, 0.03), 0.1 + k*0.17)
add(chirp(220, 700, T_POP-T_LAND, 0.10), T_LAND)
add(tone([523.3, 659.3, 784, 1046.5], 2.0, 2.2, 0.09), T_POP)
pop = chirp(900, 300, 0.12, 0.35); add(pop, T_POP)
# sleepy breathing "mm"
for k in range(2): add(chirp(180, 160, 0.7, 0.05), 3.6 + k*0.8)
# eyes open: twinkle
add(tone([1318.5, 1568], 0.8, 5, 0.08), T_OPEN)
# hop: boing
add(chirp(300, 900, 0.25, 0.2), T_HOP); add(chirp(700, 350, 0.2, 0.12), T_HOP+0.6)
# "Hi" - cute two-note voice
add(chirp(520, 700, 0.18, 0.22), T_HI); add(chirp(700, 900, 0.22, 0.22), T_HI+0.2)
for t0, f in [(T_HI+0.5, 1046.5), (T_HI+0.8, 1318.5), (T_HI+1.1, 1568), (8.3, 1318.5), (8.6, 1568), (8.9, 2093)]:
    add(tone([f], 1.0, 4, 0.07), t0)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day001.mp4"], check=True)
print("ok")
