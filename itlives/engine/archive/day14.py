import math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

W, H, FPS, DUR = 1080, 1920, 30, 12.0
HW, HH = 540, 960
CXh, CYh = 300, 440
PXh, PYh = 100, 520
rng = np.random.default_rng(7)
N = 9000
FONT = "/usr/share/fonts/opentype/inter/Inter-Light.otf"
FONT_B = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
fHook = ImageFont.truetype(FONT_B, 58); fT = ImageFont.truetype(FONT, 60); fBig = ImageFont.truetype(FONT_B, 92)
fR = ImageFont.truetype(FONT_B, 64); fM = ImageFont.truetype(MONO, 28)

def ss(x): x = min(max(x, 0), 1); return x*x*(3-2*x)
def win(t, a, b, fi=0.25, fo=0.3): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

O = 100.0
WATER = (0.5+O, 2.1+O); T_WATER = 2.1+O
ICE = (2.4+O, 3.1+O); T_ICE = 3.1+O
FREEZE = (3.1+O, 4.3+O)
CRACK = (4.3+O, 5.0+O)
T_SHATTER = 5.0+O
T_BACK = 6.2+O
T_WOLF = -5.0
T_BALL = -5.0
CTA = 9.3
PANEL_IN = (100, 101); SUCK = (102, 103); T_GULP = 103; T_BURP = 104; T_THREAT = 105
ITEM1 = (0.8, 1.7); T_RUDE = 1.7          # censored comment
ITEM2 = (3.4, 4.3); T_CURSE = 4.3         # cursed picture
ITEM3 = (6.0, 6.8); T_PEA = 6.8; T_SPIT = 7.4
DANGOS = np.array([])
FRUITS = [("banana", (255, 230, 90)), ("watermelon", (255, 110, 120)), ("pear", (190, 230, 90)), ("strawberry", (255, 80, 90)),
          ("grapes", (170, 110, 255)), ("lemon", (255, 240, 110)), ("bento", (255, 190, 120)), ("salad", (130, 230, 120)),
          ("meat", (230, 80, 90)), ("whiskey", (230, 160, 70))]
FR_T0 = 200.0; FR_DT = 0.19
T_WHISKEY = FR_T0 + 9*FR_DT + 0.55
WX, WY = 468, 545   # wolf (half-res)

def frozen(t):
    if t < FREEZE[0]: return 0.0
    if t < T_SHATTER: return ss((t-FREEZE[0])/(FREEZE[1]-FREEZE[0]))
    return max(0.0, 1 - ss((t-T_SHATTER)/1.2))*0.0
def swell(t):
    if t < WATER[0]+0.3: return 0.0
    if t < T_SHATTER: return 0.55*ss((t-WATER[0]-0.3)/(T_WATER-WATER[0]))
    return 0.0
def slosh(t):
    if WATER[0] <= t < FREEZE[0]: return ss((t-WATER[0])/0.6)
    return 0.0
def shatter_u(t): return t - T_SHATTER if t >= T_SHATTER else -1

# ---------------- particles ----------------
theta0 = rng.uniform(0, 2*np.pi, N); rho = np.sqrt(rng.uniform(0, 1, N))
spd = rng.uniform(0.25, 0.9, N) * rng.choice([-1, 1], N, p=[0.25, 0.75])
_ = rng.uniform(-40, HW+40, N); _ = rng.uniform(-40, HH+40, N); _ = rng.uniform(0, 1.6, N)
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
frost_m = np.random.default_rng(46).uniform(0, 1, N) < 0.08
ICEC = np.array([0.82, 0.95, 1.0]); WATERC = np.array([0.3, 0.65, 1.0])
# shard groups: particles grouped by angle sector -> fly out as chunks
sector = (theta0/(2*np.pi)*14).astype(int)
srng = np.random.default_rng(12)
sh_dir = srng.uniform(0, 2*np.pi, 14); sh_spd = srng.uniform(160, 320, 14); sh_up = srng.uniform(60, 200, 14)
yy, xx = np.mgrid[0:HH, 0:HW]
vign = 1 - 0.6*np.clip(((xx-HW/2)**2/(HW*0.75)**2 + (yy-HH*0.45)**2/(HH*0.6)**2), 0, 1)

def body_center(t):
    j = 0.0
    if CRACK[0] <= t < T_SHATTER: j = 4*math.sin(t*90)
    hic = 0
    if T_CURSE <= t < T_CURSE+1.5: j += 7*math.sin(t*75)*(1-(t-T_CURSE)/1.5)
    if T_SPIT <= t < T_SPIT+0.4: hic += -10*math.sin((t-T_SPIT)/0.4*math.pi)
    if T_WHISKEY+0.1 <= t < T_WHISKEY+0.5: hic = -14*math.sin((t-T_WHISKEY-0.1)/0.4*math.pi)
    return CXh + 6*math.sin(t*0.7) + j, CYh + 8*math.sin(t*0.9) - 20*swell(t) + hic

T_FREEZE_ANG = None
def render_particles(t):
    buf = np.zeros((HH, HW, 3), np.float32)
    cx, cy = body_center(t)
    fz = frozen(t)
    Rb = 92*1.42*(1 + swell(t))*(1+0.05*math.sin(2*math.pi*t/3.3)*(1-fz))
    tt = t if t < FREEZE[0] else FREEZE[0] + (t-FREEZE[0])*(1-fz)  # time slows to stop when frozen
    if t >= T_SHATTER: tt = t
    ang = theta0 + spd*tt*(0.35+0.65*(1-rho))
    wob = 1 + 0.12*np.sin(3*ang+1.7*tt) + 0.07*np.sin(5*ang-2.3*tt+rho*4)
    sl = slosh(t)
    if sl > 0: wob = wob + sl*0.12*np.sin(2*ang - t*8)
    u = shatter_u(t)
    r = Rb*rho*wob
    bx = cx + r*np.cos(ang); by = cy + 0.93*r*np.sin(ang)
    if u >= 0:
        # chunks fly out & fall, then pull back together
        back = ss((t-T_SHATTER-0.5)/(T_BACK-T_SHATTER-0.5))
        ox = np.cos(sh_dir[sector])*sh_spd[sector]*u
        oy = np.sin(sh_dir[sector])*sh_spd[sector]*u - sh_up[sector]*u + 0.5*700*u*u
        bx = bx + ox*(1-back); by = by + oy*(1-back)
    fr = (dphase + dspd*tt) % 1.0; dd = fr*170*(1-fz)
    a2 = theta0 + dd*0.012*np.sign(spd) + 0.2*tt*spd
    ex = cx + (Rb*0.95+dd)*np.cos(a2); ey = cy + 0.93*(Rb*0.95+dd)*np.sin(a2)
    px = np.where(drifter & (u < 0), ex, bx); py = np.where(drifter & (u < 0), ey, by)
    fade = np.where(drifter & (u < 0), (1-fr)**1.5, 1.0)
    cols = COLS.copy()
    wk = ss((t-WATER[0]-0.4)/1.2)*(1 - ss((t-T_SHATTER)/0.8))
    cols = cols*(1-0.5*wk) + WATERC*0.5*wk
    cols = cols*(1-0.8*fz) + ICEC*0.8*fz
    kf = ss((t-T_BACK)/0.6); cols[frost_m] = cols[frost_m]*(1-kf) + ICEC*kf
    bl = win(t, T_RUDE, T_RUDE+1.6, 0.2, 0.5)
    if bl > 0: cols = cols*(1-0.6*bl) + np.array([1.0, 0.25, 0.35])*0.6*bl
    cu = win(t, T_CURSE, T_CURSE+1.6, 0.1, 0.5)
    if cu > 0: cols = cols*(1-0.6*cu) + np.array([0.5, 0.7, 0.45])*0.6*cu
    pe_ = win(t, T_PEA, T_SPIT+0.2, 0.1, 0.2)
    if pe_ > 0: cols = cols*(1-0.5*pe_) + np.array([0.45, 0.9, 0.35])*0.5*pe_
    w = bright*fade*np.where(drifter, 2.2, 1.0)*(1 + 0.4*fz)
    ok = (px >= 0) & (px < HW) & (py >= 0) & (py < HH)
    xi = px[ok].astype(int); yi = py[ok].astype(int)
    for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), (w*cols[:, ch])[ok])
    # puppy A.C.
    NP = 1500; prng = np.random.default_rng(77)
    p_th = prng.uniform(0, 2*np.pi, NP); p_rho = np.sqrt(prng.uniform(0, 1, NP)); p_spd = prng.uniform(0.4, 1.1, NP); p_br = prng.uniform(0.5, 1.0, NP)
    qx, qy = puppy_pos(t)
    a3 = p_th + p_spd*t*0.8; rr = 38*p_rho*(1 + 0.08*np.sin(3*a3 + t*2))
    ux = qx + rr*np.cos(a3); uy = qy + 0.9*rr*np.sin(a3)
    xi = np.clip(ux.astype(int), 0, HW-1); yi = np.clip(uy.astype(int), 0, HH-1)
    pc = np.array([1.0, 0.8, 0.5])
    for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), p_br*1.3*pc[ch])
    if t >= T_WOLF:
        k = min(1, (t-T_WOLF)/0.45); s_ = k*(1 + 0.3*math.sin(k*math.pi))
        wrng = np.random.default_rng(88); NW = 1500
        w_th = wrng.uniform(0, 2*np.pi, NW); w_rho = np.sqrt(wrng.uniform(0, 1, NW)); w_sp = wrng.uniform(0.4, 1.0, NW); w_br = wrng.uniform(0.5, 1.0, NW)
        a4 = w_th + w_sp*t*0.7; rr = 40*s_*w_rho*(1 + 0.08*np.sin(3*a4 + t*2))
        ux = WX + rr*np.cos(a4); uy = WY + 0.9*rr*np.sin(a4)
        xi = np.clip(ux.astype(int), 0, HW-1); yi = np.clip(uy.astype(int), 0, HH-1)
        wc = np.array([0.72, 0.76, 0.88])
        for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), w_br*1.3*wc[ch]*(1 + 0.6*math.exp(-(t-T_WOLF)*3)))
    return buf, cx, cy

def puppy_pos(t):
    shiver = 2.5*math.sin(t*60) if FREEZE[0] <= t < T_SHATTER else 0
    hop = 0
    if T_SHATTER <= t < T_SHATTER+0.8: hop = 18*abs(math.sin((t-T_SHATTER)*8))*math.exp(-(t-T_SHATTER)*3)
    return PXh + 3*math.sin(t*1.1) + shiver, PYh - hop

def draw_puppy_face(im, t):
    qx, qy = puppy_pos(t); X, Y = qx*2, qy*2; k = 1.0
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    flap = 6*math.sin(t*6)
    d.ellipse([X-78*k, Y-62*k+flap, X-40*k, Y+10*k+flap], fill=(170, 105, 55, 255))
    d.ellipse([X+40*k, Y-62*k-flap, X+78*k, Y+10*k-flap], fill=(170, 105, 55, 255))
    wag = math.sin(t*14)*0.5; tx0, ty0 = X-70*k, Y+30*k
    d.line([tx0, ty0, tx0-40*k*math.cos(wag), ty0-40*k*math.sin(wag+0.9)], fill=(240, 190, 120, 255), width=10)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(L)
    d = ImageDraw.Draw(im)
    scared = T_SHATTER <= t < T_SHATTER+0.9
    for sx in (-1, 1):
        ex, ey = X + sx*20*k + 7, Y - 8*k
        if scared:
            d.ellipse([ex-10, ey-11, ex+10, ey+11], fill=(255, 255, 255, 255)); d.ellipse([ex-4, ey-4, ex+4, ey+4], fill=(30, 20, 25, 255))
        elif T_SPIT+0.75 <= t < T_SPIT+1.9:
            d.arc([ex-9, ey-6, ex+9, ey+10], 200, 340, fill=(30, 20, 20, 255), width=4)
        else:
            d.ellipse([ex-8, ey-9, ex+8, ey+9], fill=(30, 20, 25, 255)); d.ellipse([ex-1, ey-6, ex+4, ey-1], fill=(255, 255, 255, 255))
    d.ellipse([X-1, Y+8, X+15, Y+18], fill=(40, 25, 25, 255))

drng = np.random.default_rng(11); ND = 200
d_off = np.sort(drng.uniform(0, 1, ND)); d_wob = drng.uniform(-1, 1, ND); d_sz = drng.uniform(7, 15, ND)
def draw_water(im, t, tx, ty):
    a, b = WATER
    if not (a <= t < b+0.9): return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
    for k in range(ND):
        t0 = a + d_off[k]*(b-a-0.5); p = (t-t0)/0.8
        if 0 <= p < 1:
            pe = p*p*(3-2*p)
            x = W//2 + d_wob[k]*180*(1-pe) + (tx-W//2)*pe; y = 1380 + (ty-1380)*pe - 180*math.sin(p*math.pi)
            r = d_sz[k]*(1-0.5*pe); al = int(235*(1-ss((p-0.85)/0.15)))
            dl.ellipse([x-r, y-r, x+r, y+r], fill=(90, 170, 255, al))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(L)

def draw_icecube(im, x, y, s, rot, a=255):
    L = Image.new("RGBA", (200, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle([40, 40, 160, 160], 18, fill=(190, 235, 255, int(a*0.85)), outline=(240, 252, 255, a), width=5)
    d.polygon([(55, 60), (95, 52), (70, 95)], fill=(255, 255, 255, int(a*0.8)))
    L = L.rotate(rot, resample=Image.BICUBIC); sz = max(1, int(200*s)); L = L.resize((sz, sz), Image.LANCZOS)
    G = L.filter(ImageFilter.GaussianBlur(8)); im.alpha_composite(G, (int(x-sz/2), int(y-sz/2))); im.alpha_composite(L, (int(x-sz/2), int(y-sz/2)))

crng = np.random.default_rng(13)
CRACKS = []
for i in range(7):
    a0 = crng.uniform(0, 2*math.pi); pts = [(0.0, 0.0)]; ang = a0; rr = 0
    for j in range(6):
        rr += crng.uniform(35, 60); ang += crng.uniform(-0.5, 0.5); pts.append((rr*math.cos(ang), rr*math.sin(ang)))
    CRACKS.append(pts)
def draw_cracks(d, t, X, Y, sc):
    if not (CRACK[0] <= t < T_SHATTER): return
    k = (t-CRACK[0])/(T_SHATTER-CRACK[0])
    for pts in CRACKS:
        n = max(2, int(len(pts)*k)+1)
        P = [(X + x*sc*(1+swell(t))*0.9, Y + y*sc*(1+swell(t))*0.85) for (x, y) in pts[:n]]
        d.line(P, fill=(255, 255, 255, 240), width=5)

def draw_ring(im, t, X, Y, behind):
    k = 1 - (ss((t-T_SHATTER)/0.2) - ss((t-T_BACK)/0.5)) if T_SHATTER <= t < T_BACK+0.5 else 1
    if k <= 0.02: return
    a = int(220*k)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    rx, ry = 300*(1+0.6*swell(t)), 70*(1+0.6*swell(t)); tilt = -0.18; pts = []
    for deg in (range(180, 361) if behind else range(0, 181)):
        th = math.radians(deg); x = rx*math.cos(th); y = ry*math.sin(th)
        pts.append((X + x*math.cos(tilt) - y*math.sin(tilt), Y + x*math.sin(tilt) + y*math.cos(tilt)))
    fz = frozen(t)
    col = (int(255*(1-fz) + 200*fz), int(150*(1-fz) + 235*fz), int(70*(1-fz) + 255*fz), a)
    d.line(pts, fill=col, width=10)
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(L)

def draw_dango(im, x, y, s, a=255):
    d = ImageDraw.Draw(im)
    d.line([x-38*s, y+38*s, x+38*s, y-38*s], fill=(210, 170, 110, a), width=max(2, int(6*s)))
    for k, col in enumerate([(255, 150, 185), (250, 248, 240), (140, 220, 120)]):
        cx_, cy_ = x + (-20 + 20*k)*s, y + (20 - 20*k)*s; r = 15*s
        d.ellipse([cx_-r, cy_-r, cx_+r, cy_+r], fill=col+(a,))

def draw_wolf_face(im, t):
    if t < T_WOLF+0.1: return
    k = min(1, (t-T_WOLF)/0.45); X, Y = WX*2, WY*2
    d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        d.polygon([(X+sx*22*k, Y-58*k), (X+sx*62*k, Y-92*k), (X+sx*64*k, Y-38*k)], fill=(120, 125, 145, 255))
        d.polygon([(X+sx*32*k, Y-60*k), (X+sx*56*k, Y-80*k), (X+sx*57*k, Y-48*k)], fill=(230, 200, 210, 255))
    howl = T_WOLF+0.5 <= t < T_WOLF+1.4
    for sx in (-1, 1):
        ex, ey = X + sx*20*k - 6, Y - 10*k
        if howl: d.arc([ex-9, ey-6, ex+9, ey+10], 200, 340, fill=(30, 20, 20, 255), width=4)
        else:
            d.ellipse([ex-9, ey-9, ex+9, ey+9], fill=(250, 210, 80, 255)); d.ellipse([ex-3-3, ey-6, ex+3-3, ey+6], fill=(25, 20, 25, 255))
    d.ellipse([X-14, Y+8, X+2, Y+18], fill=(40, 30, 35, 255))
    if howl: d.ellipse([X-12, Y+22, X+0, Y+36], fill=(60, 20, 30, 255))

def draw_ball(im, t):
    if t < T_BALL: return
    p = min(1, (t-T_BALL)/0.9)
    x0, y0 = W//2, -60; x1, y1 = (PXh*2 + WX*2)/2 + 60, 1190
    x = x0 + (x1-x0)*p; y = y0 + (y1-y0)*p - (60*abs(math.sin(p*3*math.pi))*(1-p) if p > 0.6 else 0)
    r = 40; L = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.ellipse([60-r, 60-r, 60+r, 60+r], fill=(245, 245, 245, 255), outline=(30, 30, 30, 255), width=3)
    d.polygon([(60 + 13*math.cos(math.radians(90+72*k)), 60 - 13*math.sin(math.radians(90+72*k))) for k in range(5)], fill=(25, 25, 25, 255))
    for k in range(5):
        a = math.radians(90+72*k+36); cx_, cy_ = 60 + 28*math.cos(a), 60 - 28*math.sin(a); d.ellipse([cx_-7, cy_-7, cx_+7, cy_+7], fill=(25, 25, 25, 255))
    L = L.rotate(p*540, resample=Image.BICUBIC); im.alpha_composite(L, (int(x-60), int(y-60)))

def panel_img():
    P = Image.new("RGBA", (900, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rounded_rectangle([0, 0, 900, 600], 40, fill=(248, 248, 250, 255))
    d.text((450, 60), "0 comments", font=ImageFont.truetype(FONT_B, 40), fill=(30, 30, 40, 255), anchor="mm")
    d.line([0, 110, 900, 110], fill=(225, 225, 230, 255), width=2)
    d.text((450, 260), "no comments yet", font=ImageFont.truetype(FONT, 38), fill=(150, 150, 160, 255), anchor="mm")
    d.text((450, 310), "be the first to comment", font=ImageFont.truetype(FONT, 30), fill=(180, 180, 190, 255), anchor="mm")
    d.rounded_rectangle([40, 440, 860, 520], 40, fill=(235, 235, 240, 255))
    d.text((80, 480), "add comment\u2026", font=ImageFont.truetype(FONT, 34), fill=(150, 150, 160, 255), anchor="lm")
    return P
PANEL = panel_img()
def draw_panel(im, t, mx, my):
    if not (PANEL_IN[0] <= t < T_GULP): return
    bx, by = W//2, 1600
    if t < PANEL_IN[1]:
        p = ss((t-PANEL_IN[0])/(PANEL_IN[1]-PANEL_IN[0])); x, y, s_, rot = bx, H + 300 - (H+300-by)*p, 1.0, 0
    elif t < SUCK[0]:
        x, y, s_, rot = bx + 6*math.sin(t*30), by, 1.0, 2*math.sin(t*25)
    else:
        p = ((t-SUCK[0])/(SUCK[1]-SUCK[0]))**1.6
        x = bx + (mx-bx)*p; y = by + (my-by)*p; s_ = max(0.02, 1-0.98*p); rot = p*540
    Pp = PANEL.rotate(rot, resample=Image.BICUBIC, expand=True)
    w_, h_ = int(Pp.width*s_), int(Pp.height*s_)
    if w_ < 2 or h_ < 2: return
    Pp = Pp.resize((w_, h_), Image.LANCZOS)
    im.alpha_composite(Pp, (int(x-w_/2), int(y-h_/2)))
brng = np.random.default_rng(71)
GLYPHS = [(brng.choice(list("aeiou?!@#k0lz") + ["\u2665", ":)", "lol", "\u2026"]), brng.uniform(0, 2*math.pi), brng.uniform(260, 520), brng.uniform(30, 70)) for _ in range(26)]
def draw_burp(im, t, mx, my):
    if not (T_BURP <= t < T_BURP+1.4): return
    u = t - T_BURP; d = ImageDraw.Draw(im)
    for (g, a, sp, sz) in GLYPHS:
        x = mx + math.cos(a)*sp*u; y = my + math.sin(a)*sp*u + 300*u*u
        al = int(255*max(0, 1-u/1.4))
        d.text((x, y), str(g), font=ImageFont.truetype(FONT_B, int(sz)), fill=(255, 235, 200, al), anchor="mm")

def fly(t, a, b, tx, ty):
    p = ss((t-a)/(b-a)); x = W//2 + (tx-W//2)*p + 40*math.sin(p*math.pi); y = 1280 + (ty-1280)*p - 110*math.sin(p*math.pi)
    return x, y, p
def draw_items(im, t, mx, my):
    d = ImageDraw.Draw(im)
    if ITEM1[0] <= t < T_RUDE+0.1:
        x, y, p = fly(t, ITEM1[0], T_RUDE, mx, my); s_ = 1-0.6*p; a = int(255*(1-ss((p-0.85)/0.15)))
        d.rounded_rectangle([x-110*s_, y-34*s_, x+110*s_, y+34*s_], 8, fill=(15, 15, 20, a))
        d.text((x, y), "CENSORED", font=ImageFont.truetype(MONO, max(8, int(34*s_))), fill=(255, 90, 90, a), anchor="mm")
    if ITEM2[0] <= t < T_CURSE+0.1:
        x, y, p = fly(t, ITEM2[0], T_CURSE, mx, my); s_ = 1-0.6*p; a = int(255*(1-ss((p-0.85)/0.15)))
        L = Image.new("RGBA", (220, 220), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rectangle([20, 20, 200, 200], fill=(60, 50, 55, a), outline=(230, 230, 230, a), width=6)
        dl.text((110, 105), "?!", font=ImageFont.truetype(FONT_B, 80), fill=(200, 255, 170, a), anchor="mm")
        for k in range(6):
            yk = 30 + k*28 + int(10*math.sin(t*40+k)); dl.line([24, yk, 196, yk], fill=(140, 255, 140, int(a*0.4)), width=3)
        L = L.rotate(15*math.sin(t*20), resample=Image.BICUBIC); sz = max(1, int(220*s_)); L = L.resize((sz, sz), Image.LANCZOS)
        im.alpha_composite(L, (int(x-sz/2), int(y-sz/2)))
    if ITEM3[0] <= t < T_PEA+0.1:
        x, y, p = fly(t, ITEM3[0], T_PEA, mx, my); s_ = 1-0.55*p; a = int(255*(1-ss((p-0.85)/0.15)))
        d.ellipse([x-70*s_, y-26*s_, x+70*s_, y+26*s_], fill=(90, 190, 70, a))
        for k in (-1, 0, 1): d.ellipse([x+k*36*s_-15*s_, y-15*s_, x+k*36*s_+15*s_, y+15*s_], fill=(150, 235, 110, a))
    # spit peas toward A.C.
    if T_SPIT <= t < T_SPIT+1.2:
        tx, ty = PXh*2 + 10, PYh*2 + 10
        for k in range(3):
            u = (t - T_SPIT - k*0.12)/0.7
            if 0 <= u < 1:
                x = mx - 60 + (tx-mx+60)*u + k*25*(1-u); y = my + (ty-my)*u - 160*math.sin(u*math.pi)
                d.ellipse([x-16, y-16, x+16, y+16], fill=(150, 235, 110, 255))

PREV = os.environ.get("PREV")
proc = None if PREV else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
    "-pix_fmt", "yuv420p", "d14v.mp4"], stdin=subprocess.PIPE)
frames = [int(float(x)*FPS) for x in PREV.split(",")] if PREV else range(int(DUR*FPS))
grain_rng = np.random.default_rng(3)
for fi in frames:
    t = fi/FPS
    buf, cx, cy = render_particles(t)
    core = gaussian_filter(buf, (0.8, 0.8, 0)); bloom = gaussian_filter(buf, (10, 10, 0)); wide = gaussian_filter(buf, (40, 40, 0))
    img = core*1.8 + bloom*2.3 + wide*2.6
    img = 1 - np.exp(-img*1.1)
    img = (img + np.array([0.012, 0.012, 0.03]))*vign[:, :, None]
    if T_SHATTER <= t < T_SHATTER+0.5: img += 0.5*math.exp(-(t-T_SHATTER)*8)
    img += grain_rng.normal(0, 0.012, (HH, HW, 1))
    im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    X, Y = cx*2, cy*2
    sc = 1.42*(1+swell(t))
    draw_ring(im, t, X, Y + 20, True)
    ey0 = Y - 18*sc
    if not (T_SHATTER <= t < T_BACK-0.2):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
        mode = "normal"
        if False: mode = "x"
        elif False: mode = "happy"
        elif False: mode = "happy"
        elif T_RUDE <= t < T_RUDE+1.6: mode = "happy"
        elif T_CURSE <= t < T_CURSE+1.7: mode = "wide"
        elif T_PEA <= t < T_SPIT+0.3: mode = "x"
        elif T_SPIT+0.6 <= t < T_SPIT+1.6: mode = "normal"
        es = 1.42 if mode != "normal" else sc*0.85
        for s_ in (-1, 1):
            ex = X + s_*64*es
            if mode == "x":
                k = 20*es; dl.line([ex-k, ey0-k, ex+k, ey0+k], fill=(235, 250, 255, 255), width=12); dl.line([ex-k, ey0+k, ex+k, ey0-k], fill=(235, 250, 255, 255), width=12)
            elif mode == "happy":
                dl.arc([ex-26*es, ey0-14*es, ex+26*es, ey0+30*es], 200, 340, fill=(235, 250, 255, 255), width=12)
            elif mode == "wide":
                dl.ellipse([ex-30*es, ey0-40*es, ex+30*es, ey0+40*es], fill=(235, 250, 255, 255))
            else:
                dl.ellipse([ex-25*es, ey0-34*es, ex+25*es, ey0+34*es], fill=(235, 250, 255, 255))
        glow = layer.filter(ImageFilter.GaussianBlur(16))
        glc = Image.new("RGBA", (W, H), (90, 210, 255, 0)); glc.putalpha(glow.getchannel("A").point(lambda v: int(v*0.9)))
        im.alpha_composite(glc); im.alpha_composite(layer)
        if mode == "wide":
            d2_ = ImageDraw.Draw(im)
            for s_ in (-1, 1):
                ex = X + s_*64*es + 2*math.sin(t*60); d2_.ellipse([ex-5, ey0-5, ex+5, ey0+5], fill=(10, 8, 25, 255))
        if mode == "normal":
            d2_ = ImageDraw.Draw(im); gy = 12 if (ITEM1[0] <= t < T_RUDE or ITEM2[0] <= t < T_CURSE or ITEM3[0] <= t < T_PEA) else 0
            gxx = -14 if T_SPIT+0.3 <= t < T_SPIT+1.6 else 0
            for s_ in (-1, 1):
                ex = X + s_*64*es; ph = 22*es*(0.55 if (T_THREAT <= t < CTA) else 1)
                d2_.ellipse([ex+gxx-7*es, ey0+gy-ph, ex+gxx+7*es, ey0+gy+ph], fill=(10, 8, 25, 255))
    draw_ring(im, t, X, Y + 20, False)
    draw_puppy_face(im, t)
    draw_wolf_face(im, t)
    draw_ball(im, t)
    draw_items(im, t, X, ey0 + 60)
    for k_, t0 in enumerate(DANGOS):
        p = (t-t0)/0.5
        if 0 <= p < 1:
            pe = p*p*(3-2*p); xs = W//2 + (k_ % 5 - 2)*70
            x = xs + (X-xs)*pe; y = 1250 + (ey0+50-1250)*pe - 90*math.sin(p*math.pi)
            draw_dango(im, x, y, 1.2*(1-0.6*pe), int(255*(1-ss((p-0.85)/0.15))))
    for k_, (wd, col) in enumerate(FRUITS):
        a_ = FR_T0 + k_*FR_DT; p = (t-a_)/0.55
        if 0 <= p < 1:
            pe = p*p*(3-2*p); xs = W//2 + (1 if k_ % 2 else -1)*120
            x = xs + (X-xs)*pe; y = 1250 + (ey0+50-1250)*pe - 100*math.sin(p*math.pi)
            f = ImageFont.truetype(FONT_B, max(10, int(60*(1-0.7*pe))))
            wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(wl).text((x, y), wd, font=f, fill=col+(int(255*(1-ss((p-0.85)/0.15))),), anchor="mm")
            im.alpha_composite(wl.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(wl)
    draw_water(im, t, X, ey0 + 60)
    if ICE[0] <= t < T_ICE+0.1:
        p = ss((t-ICE[0])/(T_ICE-ICE[0]))
        x = W//2 + (X-W//2)*p; y = 1300 + (ey0+60-1300)*p - 120*math.sin(p*math.pi)
        draw_icecube(im, x, y, 1.0*(1-0.55*p), p*300, int(255*(1-ss((p-0.9)/0.1))))
    d = ImageDraw.Draw(im)
    draw_cracks(d, t, X, Y, 1.42)
    d.text((W//2, 300), "it eats whatever", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    d.text((W//2, 372), "you comment.", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    def cap(user, txt, a, b, lab=None, labcol=(255, 255, 255), la=None):
        al = int(255*win(t, a, b, 0.15, 0.3))
        if al:
            d.text((W//2, 1440), user, font=fM, fill=(150, 220, 255, al), anchor="mm")
            d.text((W//2, 1500), txt, font=fT, fill=(235, 240, 255, al), anchor="mm")
        if lab and t >= la:
            al2 = int(255*win(t, la, b, 0.1, 0.3))
            if al2: d.text((W//2, 1300), lab, font=fR, fill=labcol+(al2,), anchor="mm")
    cap("LOWKI", "\u201cd\u2588\u2588.\u201d + a meme", 0.4, 3.2, "\u2026rude.", (255, 120, 140), T_RUDE+0.2)
    cap("iDrinkDiesel", "(a cursed picture)", 3.3, 5.8, "cursed.", (170, 255, 150), T_CURSE+0.1)
    cap("iDrinkDiesel", "\u201cpeas\u201d", 5.9, CTA)
    al = int(255*win(t, T_PEA+0.1, T_SPIT+0.8, 0.1, 0.25))
    if al: d.text((W//2, 1300), "it hates peas.", font=fR, fill=(150, 235, 110, al), anchor="mm")
    al = int(255*win(t, T_SPIT+0.85, CTA, 0.15, 0.3))
    if al: d.text((W//2, 1300), "A.C. doesn't.", font=fR, fill=(255, 210, 130, al), anchor="mm")
    if t >= CTA:
        al = int(255*ss((t-CTA)/0.35))
        d.text((W//2, 1420), "comment what", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1525), "it eats next.", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1645), "(the wolf still needs a name)", font=fT, fill=(200, 210, 240, int(al*ss((t-CTA-0.6)/0.4))), anchor="mm")
    d.text((W//2, 1820), "@itlivesinthecomments", font=fM, fill=(150, 160, 200, 150), anchor="mm")
    d.text((70, 150), "DAY 014", font=fM, fill=(150, 220, 255, 170))
    d.text((W-70, 150), "FRIENDS: 2" if t >= T_WOLF else "FRIENDS: 1", font=fM, fill=(255, 210, 130, 190), anchor="ra")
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
def gulp(f0=260, v=0.4):
    tl = np.arange(int(SR*0.22))/SR; f = f0*np.exp(-tl*9) + 70
    return (v*np.exp(-tl*11)*np.sin(2*np.pi*np.cumsum(f)/SR)).astype(np.float32)
dr = (np.sin(2*np.pi*41*ts) + 0.7*np.sin(2*np.pi*55*ts+1))
a += (0.08*dr).astype(np.float32)
for (a0, b0) in (ITEM1, ITEM2, ITEM3):
    L = b0-a0; tl = np.arange(int(SR*L))/SR
    add((0.1*gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 2)*np.sin(np.pi*tl/L)**2).astype(np.float32), a0)
add(gulp(300, 0.6), T_RUDE); add(bell([880, 1108.7], 0.05, 0.6), T_RUDE+0.3)
tl = np.arange(int(SR*0.4))/SR; add((0.15*np.sin(2*np.pi*np.cumsum(400-150*tl/0.4)/SR)*np.exp(-tl*4)).astype(np.float32), T_RUDE+0.5)
add(gulp(250, 0.6), T_CURSE)
L = 1.4; tl = np.arange(int(SR*L))/SR
add((0.12*np.sin(2*np.pi*np.cumsum(300+40*np.sin(tl*50))/SR)*np.sin(2*np.pi*317*tl)*np.exp(-tl*1.2)).astype(np.float32), T_CURSE)
add(gulp(380, 0.6), T_PEA)
for k in range(3):
    tl = np.arange(int(SR*0.08))/SR; add((0.35*np.sin(2*np.pi*np.cumsum(900-500*tl/0.08)/SR)*np.exp(-tl*30)).astype(np.float32), T_SPIT+k*0.12)
add(gulp(500, 0.4), T_SPIT+0.75); add(bell([784, 987.8], 0.05, 0.8), T_SPIT+0.8)
add(thump(40, 0.9, 1.2), CTA); add(bell([523.3, 659.3, 784, 1046.5], 0.06, 2.4), CTA)
a *= np.minimum(1, (DUR - ts)/0.4+0.3).astype(np.float32)
a /= np.abs(a).max()/0.9
with wave.open("d14a.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "d14v.mp4", "-i", "d14a.wav", "-c:v", "copy", "-c:a", "aac",
    "-b:a", "192k", "-shortest", "itlivesinthecomments_day014.mp4"], check=True)
print("ok")
