# Day 008 compose: Nomi can't handle compliments – texts, hearts, steam, own sound design
import glob, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS, DUR = 24, 8.5
W, H = 1080, 1920
HERE = os.path.dirname(os.path.abspath(__file__))
FR = os.path.join(HERE, "fredoka.ttf")
fTop = ImageFont.truetype(FR, 74); fSub = ImageFont.truetype(FR, 72); fTag = ImageFont.truetype(FR, 34)
T1, T2, T3 = 0.15, 2.1, 4.0
T_HIDE, T_MELT, T_THX = 4.45, 5.75, 6.8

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



rs = __import__("random").Random(8)
def side_x(): return rs.choice((rs.uniform(90, 230), rs.uniform(850, 990)))
HEARTS2 = [(side_x(), rs.uniform(650, 1000), rs.uniform(26, 40), rs.uniform(0, 0.5)) for _ in range(7)]
HEARTS3 = [(side_x() if k % 2 else rs.uniform(300, 780), rs.uniform(560, 760) if not k % 2 else rs.uniform(700, 1000), rs.uniform(28, 44), rs.uniform(0, 0.6)) for k in range(10)]
STEAM = [(540 + rs.uniform(-170, 170), rs.uniform(0, 1.9), rs.uniform(40, 70)) for _ in range(9)]

frames = sorted(glob.glob(os.path.join(os.environ.get("FRAMES_DIR", os.path.join(HERE, "frames")), "f_*.png")))
proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                         "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "nomi_v.mp4"],
                        stdin=subprocess.PIPE)
for i, f in enumerate(frames):
    t = i/FPS
    im = Image.open(f).convert("RGBA").resize((W, H), Image.LANCZOS)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    # little hearts float up after compliment 2 and when she melts
    for hs, t0 in ((HEARTS2, T2 + 0.4), (HEARTS3, T_MELT + 0.3)):
        for x, y, r, dl in hs:
            u = t - t0 - dl
            if 0 <= u < 1.3:
                al = math.sin(math.pi*u/1.3); yy = y - 160*u
                heart(d, x, yy + 3, r + 6, (42, 22, 80, int(200*al))); heart(d, x, yy, r, (255, 120, 170, int(255*al)))
    # steam puffs rise from her head while she overheats
    for x, dl, r in STEAM:
        u = (t - T3 - 0.4 - dl)
        if 0 <= u < 1.2 and t < T_MELT + 0.9:
            al = 0.9*math.sin(math.pi*u/1.2); yy = 640 - 330*u; rr = r*(0.6 + 0.8*u)
            d.ellipse((x - rr, yy - rr, x + rr, yy + rr), fill=(255, 245, 255, int(240*al)))
    L2 = L.filter(ImageFilter.GaussianBlur(2)); im.alpha_composite(L2)
    text(im, (W//2, 250), "You're cute, Nomi.", ImageFont.truetype(FR, 84), (255, 255, 255), win(t, T1, T2 - 0.05, 0.05, 0.15))
    pop_text(im, t, T2, "Like, REALLY cute.", W//2, 250, 84, 1.85)
    pop_text(im, t, T3, "The CUTEST.", W//2, 250, 110, 1.6)
    pop_text(im, t, T_HIDE + 0.3, "*can't hide*", W//2, 1380, 76, 1.0)
    pop_text(im, t, T_MELT + 0.15, "*melts*", W//2, 1380, 96, 0.9)
    text(im, (W//2, 250), "…Thank you.", ImageFont.truetype(FR, 96), (255, 255, 255), ss((t - T_THX)/0.3))
    text(im, (W//2, 1560), "Can YOU make Nomi blush?", ImageFont.truetype(FR, 66), (235, 220, 255), ss((t - T_THX - 0.5)/0.4))
    text(im, (W//2, 1820), "nomi · day 8", fTag, (200, 190, 240), 0.55)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- sweet sound design (own synth) ----------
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
# soft music-box tune (F major, own)
mel = [(0.0, 698.5), (0.5, 880.0), (1.0, 1046.5), (1.5, 880.0), (2.0, 784.0), (2.5, 932.3), (3.0, 1046.5), (3.5, 1174.7)]
for t0, f in mel: add(tone([f, 2*f], 0.5, 6, 0.035), t0 + 0.1)
for t0, f in [(0.1, 174.6), (1.1, 220.0), (2.1, 233.1), (3.1, 261.6)]: add(tone([f, 2*f], 0.9, 3, 0.06), t0)
# compliment chimes, each one higher; shy "bloop" as she blushes
for k, tc in enumerate((T1, T2, T3)):
    add(tone([1318.5*(1.26**k), 1975.5*(1.26**k)], 0.6, 6, 0.05), tc + 0.05)
    add(chirp(300 + 120*k, 700 + 250*k, 0.3, 0.12), tc + 0.45)
add(chirp(400, 700, 0.2, 0.15), T2 + 0.45); add(tone([660, 990], 0.25, 14, 0.12), T2 + 1.0)   # happy hop
# overheating: little kettle whistle that rises
tl = np.arange(int(SR*1.4))/SR; fk = 1400 + 900*tl/1.4 + 30*np.sin(2*np.pi*9*tl)
add((0.05*np.minimum(1, tl/0.3)*np.sin(2*np.pi*np.cumsum(fk)/SR)).astype(np.float32), T3 + 0.4)
add(chirp(500, 650, 0.6, 0.06, vib=30), T_HIDE + 0.3)          # arms struggling
add(chirp(700, 160, 0.6, 0.2, vib=12), T_MELT)                   # melting slide down
add(chirp(160, 90, 0.2, 0.25), T_MELT + 0.55)                    # soft squish
add(tone([523.3, 659.3, 784.0], 1.6, 2.0, 0.07), T_THX); add(tone([1046.5], 1.0, 3, 0.04), T_THX + 0.25)
for k in range(5): add(tone([2093 + 250*(k % 3)], 0.3, 12, 0.025), T_MELT + 0.3 + 0.18*k)
a /= np.abs(a).max()/0.85
with wave.open("nomi_a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "nomi_v.mp4", "-i", "nomi_a.wav", "-c:v", "copy", "-c:a", "aac",
                "-b:a", "192k", "-shortest", "nomi_day008.mp4"], check=True)
print("ok")
