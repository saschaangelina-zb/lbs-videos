import math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

W, H, FPS, DUR = 1080, 1920, 30, 9.5
HW, HH = 540, 960
CXh, CYh = 270, 440
rng = np.random.default_rng(7)
N = 9000
FONT = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
fHook = ImageFont.truetype(FONT_B, 58); fT = ImageFont.truetype(FONT, 60); fBig = ImageFont.truetype(FONT_B, 92)
fR = ImageFont.truetype(FONT_B, 64); fM = ImageFont.truetype(MONO, 28)

def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.25, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

BH = (0.5, 1.6)          # black hole flies in
T_EAT = 1.6
COL0, COL1 = 1.9, 4.0    # collapse
T_BANG = 4.4
T_RING = 4.9
CTA = 6.9

def rmult(t):
    if t < COL0: return 1.0
    if t < T_BANG:
        return max(0.025, 1 - 0.975*ss((t-COL0)/(COL1-COL0)))
    u = t - T_BANG
    return (1 - math.exp(-u*12))*(1 + 2.1*math.exp(-u*2.6))

def spin(t):  # extra rotation during collapse
    if t < COL0: return 0.0
    if t < T_BANG: k = (t-COL0)/(T_BANG-COL0); return 9*k**3
    return 9.0

def dark(t):  # screen darkening
    if COL0 <= t < T_BANG: return 0.75*ss((t-COL0)/(COL1-COL0+0.3))
    if T_BANG <= t < T_BANG+0.6: return 0.75*(1-ss((t-T_BANG)/0.15))
    return 0.0

def flash(t):
    if T_BANG <= t < T_BANG+0.8: return math.exp(-(t-T_BANG)*6)
    return 0.0

def shake(t):
    if T_BANG <= t < T_BANG+0.7: k = math.exp(-(t-T_BANG)*6); return 26*k*math.sin(t*97), 18*k*math.cos(t*83)
    if 3.0 <= t < T_BANG: k = (t-3.0)/(T_BANG-3.0); return 5*k*math.sin(t*71), 4*k*math.cos(t*59)
    return 0.0, 0.0

# ---------------- particles ----------------
theta0 = rng.uniform(0, 2*np.pi, N); rho = np.sqrt(rng.uniform(0, 1, N))
spd = rng.uniform(0.25, 0.9, N) * rng.choice([-1, 1], N, p=[0.25, 0.75])
start = np.stack([rng.uniform(-40, HW+40, N), rng.uniform(-40, HH+40, N)], 1)
delay = rng.uniform(0, 1.6, N)
drifter = rng.uniform(0, 1, N) < 0.18; dphase = rng.uniform(0, 1, N); dspd = rng.uniform(0.08, 0.2, N)
mix = rng.uniform(0, 1, N)
C1, C2, C3 = np.array([0.35, 0.85, 1.0]), np.array([0.62, 0.38, 1.0]), np.array([1.0, 0.45, 0.8])
COLS = np.where(mix[:, None] < 0.55, C1*(1-mix[:, None]/0.55) + C2*(mix[:, None]/0.55),
                C2*(1-(mix[:, None]-0.55)/0.45) + C3*((mix[:, None]-0.55)/0.45))
bright = rng.uniform(0.4, 1.0, N)
r2 = np.random.default_rng(42).uniform(0, 1, N)
def m(lo, hi): return (r2 >= lo) & (r2 < hi)
COLS[r2 < 0.45] = [1.0, 0.55, 0.78]; COLS[m(0.45, 0.55)] = [0.45, 1.0, 0.4]; COLS[m(0.55, 0.65)] = [1.0, 0.3, 0.3]
COLS[m(0.69, 0.76)] = [0.3, 0.9, 0.4]; COLS[m(0.76, 0.82)] = [0.35, 0.45, 1.0]; COLS[m(0.82, 0.89)] = [0.35, 0.85, 1.0]
COLS[m(0.89, 0.93)] = [1.0, 0.82, 0.5]
burst_k = np.random.default_rng(44).uniform(0.6, 1.6, N)
yy, xx = np.mgrid[0:HH, 0:HW]
vign = 1 - 0.6*np.clip(((xx-HW/2)**2/(HW*0.75)**2 + (yy-HH*0.45)**2/(HH*0.6)**2), 0, 1)

def body_center(t):
    sx, sy = shake(t)
    return CXh + 6*math.sin(t*0.7) + sx/2, CYh + 8*math.sin(t*0.9) + sy/2

def render_particles(t):
    buf = np.zeros((HH, HW, 3), np.float32)
    cx, cy = body_center(t)
    rm = rmult(t)
    Rb = 92*1.42*(1+0.05*math.sin(2*math.pi*t/3.3))
    ang = theta0 + spd*t*(0.35+0.65*(1-rho)) + spin(t)*(1.2-rho)
    wob = 1 + 0.12*np.sin(3*ang+1.7*t) + 0.07*np.sin(5*ang-2.3*t+rho*4)
    after = t >= T_BANG
    r = Rb*rho*wob*(rm if not after else (1 + (rm-1)*burst_k))
    bx = cx + r*np.cos(ang); by = cy + 0.93*r*np.sin(ang)
    fr = (dphase + dspd*t) % 1.0; dd = fr*170*(rm if t < T_BANG else 1)
    a2 = theta0 + dd*0.012*np.sign(spd) + 0.2*t*spd + spin(t)
    ex = cx + (Rb*0.95*rm+dd)*np.cos(a2); ey = cy + 0.93*(Rb*0.95*rm+dd)*np.sin(a2)
    px = np.where(drifter, ex, bx); py = np.where(drifter, ey, by)
    fade = np.where(drifter, (1-fr)**1.5, 1.0)
    comp = 1.0 if t < COL0 or after else (0.35 + 0.65*rm)   # dimmer per particle when crammed
    w = bright*fade*np.where(drifter, 2.2, 1.0)*comp*(1 + 1.2*flash(t))
    xi = np.clip(px.astype(int), 0, HW-1); yi = np.clip(py.astype(int), 0, HH-1)
    ok = (px >= 0) & (px < HW) & (py >= 0) & (py < HH)
    for ch in range(3): np.add.at(buf[:, :, ch], (yi[ok], xi[ok]), (w*COLS[:, ch])[ok])
    return buf, cx, cy

def draw_blackhole(im, x, y, s, a=255):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    R = 46*s
    d.ellipse([x-R*1.9, y-R*0.55, x+R*1.9, y+R*0.55], outline=(255, 150, 60, a), width=max(2, int(9*s)))
    G = L.filter(ImageFilter.GaussianBlur(10*s+2))
    im.alpha_composite(G); im.alpha_composite(G); im.alpha_composite(L)
    d = ImageDraw.Draw(im)
    d.ellipse([x-R, y-R, x+R, y+R], fill=(0, 0, 0, a), outline=(255, 200, 120, a), width=max(1, int(3*s)))

srng = np.random.default_rng(9); NS = 70
s_ang = srng.uniform(0, 2*math.pi, NS); s_ph = srng.uniform(0, 1, NS)
def draw_streaks(d, t, X, Y):
    if not (COL0 <= t < T_BANG): return
    k = ss((t-COL0)/1.0)
    for i in range(NS):
        p = (s_ph[i] + (t-COL0)*1.3) % 1.0
        r0 = 900*(1-p) + 40; r1 = r0 + 60 + 120*(1-p)
        a = s_ang[i] + (1-p)*1.2
        x0, y0 = X + r0*math.cos(a), Y + r0*math.sin(a); x1, y1 = X + r1*math.cos(a+0.08), Y + r1*math.sin(a+0.08)
        d.line([x0, y0, x1, y1], fill=(200, 180, 255, int(170*k*p)), width=2)

def draw_ring(im, t, X, Y, behind):
    if t < T_RING: return
    k = ss((t-T_RING)/0.6); a = int(230*k)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rx, ry = 300, 70; tilt = -0.18
    pts = []
    rng_ = range(180, 361) if behind else range(0, 181)
    for deg in rng_:
        th = math.radians(deg)
        x = rx*math.cos(th); y = ry*math.sin(th)
        pts.append((X + x*math.cos(tilt) - y*math.sin(tilt), Y + x*math.sin(tilt) + y*math.cos(tilt)))
    d.line(pts, fill=(255, 150, 70, a), width=10)
    # little orbiting sparks
    for j in range(5):
        th = t*1.6 + j*2*math.pi/5
        if (math.sin(th) < 0) == behind:
            x = rx*math.cos(th); y = ry*math.sin(th)
            px_ = X + x*math.cos(tilt) - y*math.sin(tilt); py_ = Y + x*math.sin(tilt) + y*math.cos(tilt)
            d.ellipse([px_-7, py_-7, px_+7, py_+7], fill=(255, 230, 170, a))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(L)

PREV = os.environ.get("PREV")
proc = None if PREV else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
    "-pix_fmt", "yuv420p", "d11v.mp4"], stdin=subprocess.PIPE)
frames = [int(float(x)*FPS) for x in PREV.split(",")] if PREV else range(int(DUR*FPS))
grain_rng = np.random.default_rng(3)
for fi in frames:
    t = fi/FPS
    buf, cx, cy = render_particles(t)
    core = gaussian_filter(buf, (0.8, 0.8, 0)); bloom = gaussian_filter(buf, (10, 10, 0)); wide = gaussian_filter(buf, (40, 40, 0))
    img = core*1.8 + bloom*2.3 + wide*2.6
    img = 1 - np.exp(-img*1.1)
    img = (img + np.array([0.012, 0.012, 0.03]))*vign[:, :, None]
    dk = dark(t)
    if dk > 0:
        rr = np.sqrt((xx-cx)**2 + (yy-cy)**2)
        img *= (1 - dk*np.clip((rr-20)/200, 0, 1))[:, :, None]
    img += flash(t)*0.9
    img += grain_rng.normal(0, 0.012, (HH, HW, 1))
    im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    X, Y = cx*2, cy*2
    draw_ring(im, t, X, Y + 20, behind=True)
    # eyes
    rm = rmult(t); sc = 1.42*min(1.0, rm)
    ey0 = Y - 18*sc
    if rm > 0.35:
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
        mode = "normal"
        if T_BANG <= t < T_BANG+1.3: mode = "x"
        elif T_RING+0.6 <= t < CTA: mode = "happy"
        big = 1.25 if T_EAT <= t < COL0+0.6 else 1.0
        for s_ in (-1, 1):
            ex = X + s_*64*sc
            if mode == "x":
                k = 20*sc; dl.line([ex-k, ey0-k, ex+k, ey0+k], fill=(235, 250, 255, 255), width=int(9*sc)); dl.line([ex-k, ey0+k, ex+k, ey0-k], fill=(235, 250, 255, 255), width=int(9*sc))
            elif mode == "happy":
                dl.arc([ex-26*sc, ey0-14*sc, ex+26*sc, ey0+30*sc], 200, 340, fill=(235, 250, 255, 255), width=int(9*sc))
            else:
                bl = 1.0
                for b in (0.9, 8.4):
                    if b <= t < b+0.28: bl = abs(math.cos((t-b)/0.28*math.pi))
                dl.ellipse([ex-25*sc*big, ey0-34*sc*big*bl, ex+25*sc*big, ey0+34*sc*big*bl], fill=(235, 250, 255, 255))
        glow = layer.filter(ImageFilter.GaussianBlur(16))
        glc = Image.new("RGBA", (W, H), (90, 210, 255, 0)); glc.putalpha(glow.getchannel("A").point(lambda v: int(v*0.9)))
        im.alpha_composite(glc); im.alpha_composite(layer)
        if mode == "normal":
            dl2 = ImageDraw.Draw(im)
            gy = 12 if BH[0] <= t < T_EAT else 0
            for s_ in (-1, 1):
                ex = X + s_*64*sc; ph = 22*sc*(1.0 if not (T_EAT <= t < COL0+0.6) else 0.6)
                dl2.ellipse([ex-7*sc, ey0+gy-ph, ex+7*sc, ey0+gy+ph], fill=(10, 8, 25, 255))
    draw_ring(im, t, X, Y + 20, behind=False)
    # black hole incoming
    if BH[0] <= t < T_EAT+0.1:
        p = ss((t-BH[0])/(T_EAT-BH[0]))
        x = W//2 + (X - W//2)*p + 60*math.sin(p*math.pi); y = 1300 + (ey0 + 60 - 1300)*p
        draw_blackhole(im, x, y, 1.4*(1-0.6*p), int(255*(1-ss((p-0.9)/0.1))))
    # tiny singularity while collapsed
    if COL1-0.2 <= t < T_BANG:
        d = ImageDraw.Draw(im); r = 6 + 4*math.sin(t*40)
        d.ellipse([X-r, Y-r, X+r, Y+r], fill=(255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    draw_streaks(d, t, X, Y)
    # texts
    d.text((W//2, 300), "it eats whatever", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    d.text((W//2, 372), "you comment.", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    al = int(255*win(t, 0.0, COL0+0.4, 0.05, 0.3))
    if al:
        d.text((W//2, 1480), "today:", font=fT, fill=(200, 210, 240, al), anchor="mm")
        d.text((W//2, 1560), "a black hole.", font=fR, fill=(255, 170, 90, al), anchor="mm")
    al = int(255*win(t, T_BANG, T_BANG+1.1, 0.02, 0.3))
    if al:
        pop = 1 + 0.3*math.exp(-(t-T_BANG)*8)
        d.text((W//2, 1500), "BOOM.", font=ImageFont.truetype(FONT_B, int(130*pop)), fill=(255, 255, 255, al), anchor="mm")
    al = int(255*win(t, T_RING+0.6, CTA, 0.25, 0.3))
    if al: d.text((W//2, 1500), "it kept the ring.", font=fR, fill=(255, 180, 110, al), anchor="mm")
    if t >= CTA:
        al = int(255*ss((t-CTA)/0.35))
        d.text((W//2, 1420), "comment what", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1525), "it eats next.", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1650), "weirder = better", font=fT, fill=(255, 140, 190, int(al*ss((t-CTA-0.6)/0.4))), anchor="mm")
    d.text((W//2, 1820), "@itlivesinthecomments", font=fM, fill=(150, 160, 200, 150), anchor="mm")
    d.text((70, 150), "DAY 011", font=fM, fill=(150, 220, 255, 170))
    if PREV:
        im.convert("RGB").resize((360, 640)).save(f"q_{fi}.png"); continue
    proc.stdin.write(im.convert("RGB").tobytes())
if PREV: raise SystemExit
proc.stdin.close(); proc.wait()

# ---------------- audio ----------------
SR = 44100; n = int(SR*DUR); ts = np.arange(n)/SR
a = np.zeros(n, np.float32); arng = np.random.default_rng(5)
def add(sig, at):
    i = int(at*SR); j = min(n, i+len(sig))
    if j > i: a[i:j] += sig[:j-i]
def thump(f, v, L=0.35):
    tl = np.arange(int(SR*L))/SR
    return (v*np.exp(-tl*14)*np.sin(2*np.pi*np.cumsum(f*np.exp(-tl*3))/SR)).astype(np.float32)
def bell(fs, v, L=3.0):
    tl = np.arange(int(SR*L))/SR
    return (v*np.exp(-tl*1.6)*sum(np.sin(2*np.pi*f*tl) for f in fs)).astype(np.float32)
dr = (np.sin(2*np.pi*41*ts) + 0.7*np.sin(2*np.pi*55*ts+1))
env = np.ones(n); env[(ts >= COL1) & (ts < T_BANG)] = 0.15
a += (0.09*dr*env).astype(np.float32)
for b in [0.3, 1.3]: add(thump(62, 0.8), b); add(thump(55, 0.5), b+0.2)
# black hole whoosh in
L = T_EAT-BH[0]; tl = np.arange(int(SR*L))/SR
add((0.2*gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 3)*np.sin(np.pi*tl/L)).astype(np.float32), BH[0])
tl = np.arange(int(SR*0.3))/SR; add((0.7*np.exp(-tl*10)*np.sin(2*np.pi*np.cumsum(220*np.exp(-tl*8)+50)/SR)).astype(np.float32), T_EAT)
# collapse: rising pitch + swelling noise
L = COL1-COL0+0.2; tl = np.arange(int(SR*L))/SR; k = tl/L
rise = np.sin(2*np.pi*np.cumsum(40 + 600*k**2.5)/SR) + 0.5*np.sin(2*np.pi*np.cumsum(60 + 900*k**2.5)/SR)
nz = gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 2)
add(((0.25*rise + 0.35*nz)*k**1.5).astype(np.float32), COL0)
# silence beat then BOOM
add(thump(80, 0.25, 0.2), COL1+0.15)
L = 2.0; tl = np.arange(int(SR*L))/SR
boom = np.sin(2*np.pi*np.cumsum(70*np.exp(-tl*1.5)+28)/SR)*np.exp(-tl*1.8) + gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 1.2)*np.exp(-tl*3)*0.8
add((1.0*boom).astype(np.float32), T_BANG)
for kk, f in enumerate([523.3, 784, 1046.5, 1568]): add(bell([f], 0.05, 2.0), T_BANG+0.5+kk*0.06)
add(bell([659.3, 830.6, 987.8], 0.06, 1.8), T_RING+0.6)
add(thump(40, 0.9, 1.2), CTA); add(bell([523.3, 659.3, 784, 1046.5], 0.06, 2.4), CTA)
a *= np.minimum(1, (DUR - ts)/0.4+0.3).astype(np.float32)
a /= np.abs(a).max()/0.9
with wave.open("d11a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "d11v.mp4", "-i", "d11a.wav", "-c:v", "copy", "-c:a", "aac",
    "-b:a", "192k", "-shortest", "itlivesinthecomments_day011.mp4"], check=True)
print("ok")
