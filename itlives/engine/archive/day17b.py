import math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter

W, H, FPS, DUR = 1080, 1920, 30, 17.1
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
WATER = (0.3, 2.4); T_WATER = 2.4
ICE = (2.4+O, 3.1+O); T_ICE = 3.1+O
FREEZE = (3.1+O, 4.3+O)
CRACK = (4.3+O, 5.0+O)
T_SHATTER = 5.0+O
T_BACK = 6.2+O
T_WOLF = -5.0
T_BALL = -5.0
F = 0.0
CTA = 13.9
T_FULL = 12.5
MELT = (2.6, 3.6); POOL = (3.6, 4.7); REFORM = (4.7, 5.6)
def liq(t):
    if t < MELT[0] or t >= REFORM[1]: return 0.0
    if t < MELT[1]: return ss((t-MELT[0])/(MELT[1]-MELT[0]))
    if t < POOL[1]: return 1.0
    return 1 - ss((t-REFORM[0])/(REFORM[1]-REFORM[0]))
FUSE = (-3, -2.5); T_FUSE = -2.5
SHAKE = (-20, -19); T_SALT = -100; SPEAK2 = (-5, -4)
BUFFET = [("car", (255, 90, 90)), ("house", (255, 180, 120)), ("crystal ball", (190, 130, 255)), ("camera", (200, 210, 230)),
          ("pretzel", (220, 150, 80)), ("croissant", (240, 190, 110)), ("bread", (245, 205, 140)), ("bagel", (230, 170, 100)),
          ("strawberry", (255, 80, 100)), ("burger", (255, 170, 90))]
BUF = (6.5, 10.5); BDT = 0.38
BT = [BUF[0] + k*BDT + 0.55 for k in range(len(BUFFET))]
T_CRYSTAL = BT[2]; T_CAM = BT[3]
CHICK = (10.7, 12.4)
def shrink(t):
    g = 0.45 + 0.55*ss((t-0.9)/1.6)
    full = 0.05*ss((t-BUF[0])/(BUF[1]-BUF[0])) + 0.04*ss((t-T_FULL)/0.4)
    return g + full
PANEL_IN = (100, 101); SUCK = (102, 103); T_GULP = 103; T_BURP = 104; T_THREAT = 105
ITEM1 = (100, 101); T_RUDE = 101
ITEM2 = (102, 103); T_CURSE = 103
ITEM3 = (104, 105); T_PEA = 105; T_SPIT = 106
DIA = (-10, -9.5); T_DIA = -9.5; SHINE = (-10, -9.5); T_GEM = -5
def magic(t): return ss((t-T_FUSE)/1.2)
def fuse(t): return ss((t-FUSE[0])/(FUSE[1]-FUSE[0]))
def ears(t): return ss((t-T_FUSE-0.1)/0.5)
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
    Rb = 92*1.42*shrink(t)*(1+0.05*math.sin(2*math.pi*t/3.3)*(1-fz))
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
    Lq = liq(t)
    if Lq > 0:
        xp = (theta0/(2*np.pi))*HW*1.08 - HW*0.04 + 6*np.sin(t*2 + rho*9)
        yp = HH*0.80 + (rho**1.5)*36 + 9*np.sin(xp/28 + t*5) + 5*np.sin(xp/11 - t*7)
        # falling: lower parts arrive first
        lag = np.clip(Lq*1.6 - (1 - (py - (cy - 140))/280)*0.6, 0, 1) if t < POOL[0] else Lq
        px = px*(1-lag) + xp*lag; py = py*(1-lag) + yp*lag
    fade = np.where(drifter & (u < 0), (1-fr)**1.5, 1.0)
    cols = COLS.copy()
    wk = ss((t-WATER[0]-0.4)/1.2)*(1 - ss((t-T_WATER-0.3)/1.0))
    cols = cols*(1-0.5*wk) + WATERC*0.5*wk
    cols = cols*(1-0.8*fz) + ICEC*0.8*fz
    kf = ss((t-T_BACK)/0.6); cols[frost_m] = cols[frost_m]*(1-kf) + ICEC*kf
    bl = win(t, T_RUDE, T_RUDE+1.6, 0.2, 0.5)
    if bl > 0: cols = cols*(1-0.6*bl) + np.array([1.0, 0.25, 0.35])*0.6*bl
    cu = win(t, T_CURSE, T_CURSE+1.6, 0.1, 0.5)
    if cu > 0: cols = cols*(1-0.6*cu) + np.array([0.5, 0.7, 0.45])*0.6*cu
    cr = win(t, T_DIA, T_FUSE+0.8, 0.3, 0.7)
    if cr > 0:
        hue = (theta0*3 + t*2) % (2*np.pi)
        rain = np.stack([0.6+0.4*np.cos(hue), 0.6+0.4*np.cos(hue-2.1), 0.6+0.4*np.cos(hue+2.1)], 1)
        cols = cols*(1-0.7*cr) + (0.55*rain + 0.45*np.array([0.85, 0.97, 1.0]))*0.7*cr
    pe_ = win(t, T_PEA, T_SPIT+0.2, 0.1, 0.2)
    if pe_ > 0: cols = cols*(1-0.5*pe_) + np.array([0.45, 0.9, 0.35])*0.5*pe_
    w = bright*fade*np.where(drifter, 2.2, 1.0)*(1 + 0.35*magic(t))*shrink(t)**1.6
    ok = (px >= 0) & (px < HW) & (py >= 0) & (py < HH)
    xi = px[ok].astype(int); yi = py[ok].astype(int)
    for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), (w*cols[:, ch])[ok])
    # puppy A.C.
    NP = 1500; prng = np.random.default_rng(77)
    p_th = prng.uniform(0, 2*np.pi, NP); p_rho = np.sqrt(prng.uniform(0, 1, NP)); p_spd = prng.uniform(0.4, 1.1, NP); p_br = prng.uniform(0.5, 1.0, NP)
    qx, qy = puppy_pos(t); fu = fuse(t)
    qx = qx + (cx-qx)*fu; qy = qy + (cy-qy)*fu
    a3 = p_th + p_spd*t*0.8 + fu*6; rr = 38*(1-fu)*p_rho*(1 + 0.08*np.sin(3*a3 + t*2))
    ux = qx + rr*np.cos(a3); uy = qy + 0.9*rr*np.sin(a3)
    xi = np.clip(ux.astype(int), 0, HW-1); yi = np.clip(uy.astype(int), 0, HH-1)
    pc = np.array([1.0, 0.8, 0.5])
    for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), p_br*1.3*pc[ch]*max(0, 1-fu)**2)
    if t >= T_WOLF:
        k = min(1, (t-T_WOLF)/0.45); s_ = k*(1 + 0.3*math.sin(k*math.pi))
        wrng = np.random.default_rng(88); NW = 1500
        w_th = wrng.uniform(0, 2*np.pi, NW); w_rho = np.sqrt(wrng.uniform(0, 1, NW)); w_sp = wrng.uniform(0.4, 1.0, NW); w_br = wrng.uniform(0.5, 1.0, NW)
        a4 = w_th + w_sp*t*0.7; rr = 40*s_*w_rho*(1 + 0.08*np.sin(3*a4 + t*2))
        fu = fuse(t); wx_ = WX + (cx-WX)*fu; wy_ = WY + (cy-WY)*fu; rr = rr*(1-fu); a4 = a4 + fu*6
        ux = wx_ + rr*np.cos(a4); uy = wy_ + 0.9*rr*np.sin(a4)
        xi = np.clip(ux.astype(int), 0, HW-1); yi = np.clip(uy.astype(int), 0, HH-1)
        wc = np.array([0.72, 0.76, 0.88])
        for ch in range(3): np.add.at(buf[:, :, ch], (yi, xi), w_br*1.3*wc[ch]*max(0, 1-fu)**2)
    e = ears(t)*(1 - liq(t))**3
    if e > 0:
        Rb = 92*1.42*shrink(t)
        erng = np.random.default_rng(91); NE = 700
        u1 = erng.uniform(0, 1, NE); u2 = erng.uniform(0, 1, NE); fl = u1 + u2 > 1; u1[fl] = 1-u1[fl]; u2[fl] = 1-u2[fl]
        ecol = COLS[erng.integers(0, N, NE)]; ebr = erng.uniform(0.6, 1.1, NE)
        for sx in (-1, 1):
            tw = 0.04*math.sin(t*3 + sx) + (0.08*math.sin(t*25) if T_DIA <= t < T_DIA+0.6 else 0)
            b1 = (cx + sx*0.30*Rb, cy - 0.80*Rb); b2 = (cx + sx*0.72*Rb, cy - 0.55*Rb)
            tip = (cx + sx*(0.70+tw)*Rb, cy - (0.80 + 0.55*e)*Rb)
            ex_ = b1[0] + u1*(b2[0]-b1[0]) + u2*(tip[0]-b1[0]); ey_ = b1[1] + u1*(b2[1]-b1[1]) + u2*(tip[1]-b1[1])
            ok = (ex_ >= 0) & (ex_ < HW) & (ey_ >= 0) & (ey_ < HH)
            for ch in range(3): np.add.at(buf[:, :, ch], (ey_[ok].astype(int), ex_[ok].astype(int)), (ebr*ecol[:, ch]*1.4*e*shrink(t)**1.6)[ok])
    return buf, cx, cy

def puppy_pos(t):
    shiver = 2.5*math.sin(t*60) if FREEZE[0] <= t < T_SHATTER else 0
    hop = 0
    if T_SHATTER <= t < T_SHATTER+0.8: hop = 18*abs(math.sin((t-T_SHATTER)*8))*math.exp(-(t-T_SHATTER)*3)
    return PXh + 3*math.sin(t*1.1) + shiver, PYh - hop

def draw_puppy_face(im, t):
    if fuse(t) > 0.15: return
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
        elif 2.2 <= t < SHINE[1]:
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
    k = 1 - fuse(t)
    if k <= 0.02: return
    a = int(220*k)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    fu = fuse(t); rx, ry = 300*(1-0.85*fu), 70*(1-0.85*fu); tilt = -0.18 + fu*3; pts = []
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
    if t < T_WOLF+0.1 or fuse(t) > 0.15: return
    k = min(1, (t-T_WOLF)/0.45); X, Y = WX*2, WY*2
    d = ImageDraw.Draw(im)
    for sx in (-1, 1):
        d.polygon([(X+sx*22*k, Y-58*k), (X+sx*62*k, Y-92*k), (X+sx*64*k, Y-38*k)], fill=(120, 125, 145, 255))
        d.polygon([(X+sx*32*k, Y-60*k), (X+sx*56*k, Y-80*k), (X+sx*57*k, Y-48*k)], fill=(230, 200, 210, 255))
    howl = 2.2 <= t < SHINE[1]
    for sx in (-1, 1):
        ex, ey = X + sx*20*k - 6, Y - 10*k
        if howl: d.arc([ex-9, ey-6, ex+9, ey+10], 200, 340, fill=(30, 20, 20, 255), width=4)
        else:
            d.ellipse([ex-9, ey-9, ex+9, ey+9], fill=(250, 210, 80, 255)); d.ellipse([ex-3-3, ey-6, ex+3-3, ey+6], fill=(25, 20, 25, 255))
    d.ellipse([X-14, Y+8, X+2, Y+18], fill=(40, 30, 35, 255))
    pass

def draw_ball(im, t):
    if t < T_BALL: return
    p = min(1, (t-T_BALL)/0.9)
    x0, y0 = W//2, -60; x1, y1 = (PXh*2 + WX*2)/2 + 60, 1190
    x = x0 + (x1-x0)*p; y = y0 + (y1-y0)*p - (60*abs(math.sin(p*3*math.pi))*(1-p) if p > 0.6 else 0)
    fu = fuse(t)
    if fu >= 0.97: return
    bcx, bcy = body_center(t); x = x + (bcx*2-x)*fu; y = y + (bcy*2-y)*fu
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
    if DIA[0] <= t < T_DIA+0.1:
        x, y, p = fly(t, DIA[0], T_DIA, mx, my); draw_diamond(im, x, y, 1.2*(1-0.6*p), int(255*(1-ss((p-0.85)/0.15))))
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

def gem_poly(x, y, s_):
    return [(x-60*s_, y-20*s_), (x-30*s_, y-50*s_), (x+30*s_, y-50*s_), (x+60*s_, y-20*s_), (x, y+55*s_)]
def draw_diamond(im, x, y, s_, a=255):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.polygon(gem_poly(x, y, s_), fill=(110, 215, 255, a), outline=(230, 250, 255, a))
    d.line([(x-60*s_, y-20*s_), (x+60*s_, y-20*s_)], fill=(230, 250, 255, a), width=3)
    d.polygon([(x-30*s_, y-20*s_), (x, y-50*s_), (x+30*s_, y-20*s_), (x, y+55*s_)], fill=(170, 235, 255, a))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(L)
def draw_beams(im, t, X, Y):
    k = win(t, T_DIA+0.1, SHINE[1], 0.3, 0.5)
    if k <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cols = [(255, 80, 80), (255, 170, 60), (255, 240, 80), (90, 240, 120), (80, 170, 255), (180, 110, 255)]
    for i, c in enumerate(cols):
        a = t*0.9 + i*math.pi/3; w_ = 0.09
        p1 = (X + 1400*math.cos(a-w_), Y + 1400*math.sin(a-w_)); p2 = (X + 1400*math.cos(a+w_), Y + 1400*math.sin(a+w_))
        d.polygon([(X, Y), p1, p2], fill=c+(int(70*k),))
    im.alpha_composite(L.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    for j in range(14):
        ph = (t*1.3 + j*0.37) % 1.0; a = j*2.4
        x = X + (180 + 260*ph)*math.cos(a); y = Y + (180 + 260*ph)*math.sin(a); kk = 16*math.sin(ph*math.pi)
        al = int(255*k*math.sin(ph*math.pi))
        d.line([x-kk, y, x+kk, y], fill=(255, 255, 255, al), width=3); d.line([x, y-kk, x, y+kk], fill=(255, 255, 255, al), width=3)
mrng = np.random.default_rng(101)
MOTES = [(mrng.uniform(0, W), mrng.uniform(0, 1), mrng.uniform(0.05, 0.12), mrng.uniform(2, 5), mrng.uniform(0, 6.28)) for _ in range(70)]
GLIT = [(mrng.uniform(0, 2*math.pi), math.sqrt(mrng.uniform(0, 1)), mrng.uniform(0, 6.28), mrng.uniform(2, 4)) for _ in range(40)]
def draw_magic(im, t, X, Y):
    d = ImageDraw.Draw(im)
    if T_FUSE <= t < T_FUSE+1.0:   # expanding rainbow shockwave
        u = (t-T_FUSE)/1.0; r = 120 + 900*u; a = int(255*(1-u))
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        for i, c in enumerate([(255, 90, 120), (255, 200, 90), (120, 240, 160), (110, 170, 255), (190, 120, 255)]):
            rr = r - i*14; dl.ellipse([X-rr, Y-rr, X+rr, Y+rr], outline=c+(a,), width=8)
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(6))); im.alpha_composite(L)
        d = ImageDraw.Draw(im)
    mg = magic(t)
    if mg <= 0: return
    for (x0, y0, sp, sz, ph) in MOTES:
        y = H*(1 - ((y0 + t*sp) % 1.0)); x = x0 + 20*math.sin(t*0.7 + ph)
        a = int(200*mg*(0.5 + 0.5*math.sin(t*3 + ph)))
        d.ellipse([x-sz, y-sz, x+sz, y+sz], fill=(230, 210, 255, a))
    Rb = 92*1.42*2*shrink(t)
    for (a0, rr, ph, sp) in GLIT:
        tw = math.sin(t*sp + ph)
        if tw > 0.55:
            x = X + rr*Rb*0.85*math.cos(a0 + t*0.2); y = Y + rr*Rb*0.8*math.sin(a0 + t*0.2); k = 12*(tw-0.55)/0.45 + 3
            al = int(255*mg*(tw-0.55)/0.45*(1-liq(t))**2)
            d.line([x-k, y, x+k, y], fill=(255, 255, 255, al), width=3); d.line([x, y-k, x, y+k], fill=(255, 255, 255, al), width=3)

grng = np.random.default_rng(202)
GRAINS = [(grng.uniform(SHAKE[0], SHAKE[1]), grng.uniform(-40, 40), grng.uniform(2, 4)) for _ in range(90)]
FLAKES = [(grng.uniform(T_SALT, T_SALT+2.8), grng.uniform(0, 2*math.pi), grng.uniform(3, 6)) for _ in range(60)]
def draw_salt(im, t, X, Y):
    d = ImageDraw.Draw(im)
    sx_, sy_ = X + 190, Y - 400
    if SHAKE[0]-0.3 <= t < SHAKE[1]+0.4:
        k = win(t, SHAKE[0]-0.3, SHAKE[1]+0.4, 0.2, 0.3); a = int(255*k)
        L = Image.new("RGBA", (200, 260), (0, 0, 0, 0)); dl = ImageDraw.Draw(L)
        dl.rounded_rectangle([50, 70, 150, 240], 22, fill=(235, 240, 248, a), outline=(255, 255, 255, a), width=3)
        dl.rounded_rectangle([46, 30, 154, 80], 16, fill=(185, 190, 205, a))
        for hx in (80, 100, 120): dl.ellipse([hx-5, 45, hx+5, 55], fill=(60, 60, 70, a))
        dl.text((100, 160), "S", font=ImageFont.truetype(FONT_B, 60), fill=(120, 130, 150, a), anchor="mm")
        L = L.rotate(180 + 25*math.sin(t*22), resample=Image.BICUBIC, expand=True)
        L = L.resize((int(L.width*0.8), int(L.height*0.8)))
        im.alpha_composite(L, (int(sx_ - L.width/2), int(sy_ - L.height/2)))
        d = ImageDraw.Draw(im)
    for (t0, dx, r) in GRAINS:
        u = t - t0
        if 0 <= u < 0.55:
            x = sx_ + dx*(1+u*2); y = sy_ + 90 + 900*u*u + 300*u
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 255, 255, 230))
    shr = shrink(t)
    for (t0, a0, r) in FLAKES:
        u = t - t0
        if 0 <= u < 1.2:
            R = 92*1.42*2*shr
            x = X + R*0.8*math.cos(a0) + 40*u*math.cos(a0); y = Y + R*0.75*math.sin(a0) + 260*u*u
            d.ellipse([x-r, y-r, x+r, y+r], fill=(255, 190, 220, int(220*(1-u/1.2))))
    if T_SALT+0.8 <= t < SPEAK2[1]:
        for k in range(2):
            u = ((t - T_SALT - 0.8)*0.9 + k*0.5) % 1.0
            x = X + (1 if k else -1)*95*shr*1.3; y = Y - 120*shr + 90*u
            d.ellipse([x-6, y-9, x+6, y+9], fill=(140, 210, 255, int(220*(1-u))))

srn = np.random.default_rng(303)
SHOWER = [(srn.uniform(-200, 200), srn.uniform(0, 1), srn.uniform(1.6, 2.4)) for _ in range(80)]
def draw_extras(im, t, X, Y, ey0):
    d = ImageDraw.Draw(im)
    if 0.9 <= t < 3.1:
        k = win(t, 0.9, 3.1, 0.2, 0.3)
        hx, hy = X + 30, Y - 440
        d.rounded_rectangle([hx-70, hy-22, hx+70, hy+22], 14, fill=(200, 210, 225, int(255*k)))
        for (dx, ph, sp) in SHOWER:
            yy_ = ((ph + (t-0.9)*sp) % 1.0)*420; x = hx + dx*(yy_/420)
            d.line([x, hy+25+yy_, x-3, hy+55+yy_], fill=(140, 200, 255, int(200*k)), width=3)
    for k_, (wd, col) in enumerate(BUFFET):
        a_ = BUF[0] + k_*BDT; p = (t-a_)/0.55
        if 0 <= p < 1:
            pe = p*p*(3-2*p); xs = W//2 + (1 if k_ % 2 else -1)*140
            x = xs + (X-xs)*pe; y = 1250 + (ey0+50-1250)*pe - 100*math.sin(p*math.pi)
            f = ImageFont.truetype(FONT_B, max(10, int(62*(1-0.7*pe))))
            wl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(wl).text((x, y), wd, font=f, fill=col+(int(255*(1-ss((p-0.85)/0.15))),), anchor="mm")
            im.alpha_composite(wl.filter(ImageFilter.GaussianBlur(8))); im.alpha_composite(wl)
    if CHICK[0] <= t < CHICK[1]:
        u = (t-CHICK[0])/(CHICK[1]-CHICK[0])
        if u < 0.35: cx_ = W//2 + 300 - 300*ss(u/0.35); hop = 0
        elif u < 0.6: cx_ = W//2; hop = 0
        else: cx_ = W//2 - 700*ss((u-0.6)/0.4); hop = 30*abs(math.sin((u-0.6)*30))
        cy_ = 1260 - hop
        d = ImageDraw.Draw(im)
        d.ellipse([cx_-45, cy_-45, cx_+45, cy_+45], fill=(255, 220, 70, 255))
        d.polygon([(cx_-55, cy_-5), (cx_-80, cy_+2), (cx_-55, cy_+10)], fill=(255, 150, 40, 255))
        d.ellipse([cx_-25, cy_-20, cx_-11, cy_-6], fill=(30, 25, 20, 255))
        d.chord([cx_-50, cy_+5, cx_+50, cy_+60], 180, 360, fill=(250, 245, 235, 255))
        for zx in range(-45, 46, 18): d.polygon([(cx_+zx, cy_+30), (cx_+zx+9, cy_+18), (cx_+zx+18, cy_+30)], fill=(250, 245, 235, 255))
    if T_CRYSTAL <= t < T_CRYSTAL+0.7:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(L); r = 260
        dl.ellipse([X-r, Y-r, X+r, Y+r], fill=(170, 100, 255, int(90*(1-(t-T_CRYSTAL)/0.7))))
        im.alpha_composite(L.filter(ImageFilter.GaussianBlur(40)))

def draw_gem(im, t, x, y):
    if t < T_GEM or liq(t) > 0.3: return
    p = min(1, (t-T_GEM)/0.35); s_ = 0.42*p*(1 + 0.3*math.sin(p*math.pi))*shrink(t)
    draw_diamond(im, x, y, s_)
    if int(t*3) % 3 == 0:
        d = ImageDraw.Draw(im); d.line([x+18, y-30, x+30, y-42], fill=(255, 255, 255, 220), width=3)

PREV = os.environ.get("PREV")
proc = None if PREV else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
    "-pix_fmt", "yuv420p", "d17bv.mp4"], stdin=subprocess.PIPE)
frames = [int(float(x)*FPS) for x in PREV.split(",")] if PREV else range(int(DUR*FPS))
grain_rng = np.random.default_rng(3)
for fi in frames:
    t = fi/FPS
    buf, cx, cy = render_particles(t)
    core = gaussian_filter(buf, (0.8, 0.8, 0)); bloom = gaussian_filter(buf, (10, 10, 0)); wide = gaussian_filter(buf, (40, 40, 0))
    img = core*1.8 + bloom*2.3 + wide*2.6
    img = 1 - np.exp(-img*1.1)
    img = (img + np.array([0.012, 0.012, 0.03]))*vign[:, :, None]
    mg = magic(t)
    if mg > 0:
        b1 = np.exp(-((yy - (250 + 50*np.sin(xx/80 + t*0.6)))/55)**2)
        b2 = np.exp(-((yy - (720 + 60*np.sin(xx/95 - t*0.45 + 1.0)))/70)**2)
        neb = np.exp(-(((xx-HW/2)/(HW*0.7))**2 + ((yy-HH*0.45)/(HH*0.55))**2))
        aur = (b1[:, :, None]*np.array([0.35, 0.15, 0.55]) + b2[:, :, None]*np.array([0.10, 0.35, 0.45])) * (0.55 + 0.45*np.sin(t*0.8))
        img += mg*(0.22*aur + 0.10*neb[:, :, None]*np.array([0.35, 0.18, 0.5]))
    if T_CAM <= t < T_CAM+0.5: img += 0.9*math.exp(-(t-T_CAM)*9)
    img += grain_rng.normal(0, 0.012, (HH, HW, 1))
    im = Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).resize((W, H), Image.BICUBIC).convert("RGBA")
    X, Y = cx*2, cy*2
    sc = 1.42*shrink(t)
    draw_ring(im, t, X, Y + 20, True)
    ey0 = Y - 18*sc
    Lq_ = liq(t); ey0 = ey0*(1-Lq_) + (HH*0.80*2 - 30 + 10*math.sin(t*3))*Lq_
    if not (T_SHATTER <= t < T_BACK-0.2):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(layer)
        mode = "normal"
        if False: mode = "x"
        elif False: mode = "happy"
        elif False: mode = "happy"
        elif t < 0.9: mode = "normal"
        elif MELT[0]+0.3 <= t < REFORM[0]: mode = "wide"
        elif REFORM[1] <= t < BUF[0]: mode = "happy"
        elif T_CRYSTAL <= t < T_CRYSTAL+0.7: mode = "dia"
        elif any(b <= t < b+0.22 for b in BT): mode = "happy"
        elif T_FULL <= t < CTA: mode = "happy"
        elif T_SALT <= t < T_SALT+1.2: mode = "x"
        elif T_SALT+1.2 <= t < SPEAK2[0]: mode = "wide"
        elif False: mode = "dia"
        elif T_FUSE+0.15 <= t < T_FUSE+0.6: mode = "x"
        elif T_FUSE+0.6 <= t < T_GEM+1.4: mode = "happy"
        elif T_CURSE <= t < T_CURSE+1.7: mode = "wide"
        elif T_PEA <= t < T_SPIT+0.3: mode = "x"
        elif T_SPIT+0.6 <= t < T_SPIT+1.6: mode = "normal"
        es = 1.42*shrink(t) if mode != "normal" else sc*0.85
        for s_ in (-1, 1):
            ex = X + s_*64*es
            if mode == "x":
                k = 20*es; dl.line([ex-k, ey0-k, ex+k, ey0+k], fill=(235, 250, 255, 255), width=12); dl.line([ex-k, ey0+k, ex+k, ey0-k], fill=(235, 250, 255, 255), width=12)
            elif mode == "happy":
                dl.arc([ex-26*es, ey0-14*es, ex+26*es, ey0+30*es], 200, 340, fill=(235, 250, 255, 255), width=12)
            elif mode == "dia":
                k = 30*es; rot = t*1.5
                pts = [(ex + k*math.cos(rot + q*math.pi/2), ey0 + 1.25*k*math.sin(rot + q*math.pi/2)) for q in range(4)]
                dl.polygon(pts, fill=(200, 245, 255, 255))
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
    draw_beams(im, t, X, Y)
    draw_magic(im, t, X, Y)
    draw_gem(im, t, X, ey0 - 95*shrink(t))
    draw_salt(im, t, X, Y)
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
    draw_extras(im, t, X, Y, ey0)
    if ICE[0] <= t < T_ICE+0.1:
        p = ss((t-ICE[0])/(T_ICE-ICE[0]))
        x = W//2 + (X-W//2)*p; y = 1300 + (ey0+60-1300)*p - 120*math.sin(p*math.pi)
        draw_icecube(im, x, y, 1.0*(1-0.55*p), p*300, int(255*(1-ss((p-0.9)/0.1))))
    d = ImageDraw.Draw(im)
    draw_cracks(d, t, X, Y, 1.42)
    d.text((W//2, 300), "It eats whatever", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    d.text((W//2, 372), "you comment.", font=fHook, fill=(255, 255, 255, 240), anchor="mm")
    def cap(user, txt, a, b, lab=None, labcol=(255, 255, 255), la=None):
        al = int(255*win(t, a, b, 0.15, 0.3))
        if al:
            d.text((W//2, 1440), user, font=fM, fill=(150, 220, 255, al), anchor="mm")
            d.text((W//2, 1500), txt, font=fT, fill=(235, 240, 255, al), anchor="mm")
        if lab and t >= la:
            al2 = int(255*win(t, la, b, 0.1, 0.3))
            if al2: d.text((W//2, 1300), lab, font=fR, fill=labcol+(al2,), anchor="mm")
    cap("Someone", "\u201c1000 Water\u201d", 0.1, 1.3)
    cap("iDrinkDiesel & nearyou2close", "Water, a splash, waves, a shower", 1.3, 2.6)
    al = int(255*win(t, MELT[0], REFORM[0]+0.2, 0.15, 0.3))
    if al: d.text((W//2, 1330), "Too much water.", font=fR, fill=(140, 210, 255, al), anchor="mm")
    al = int(255*win(t, REFORM[1], BUF[0], 0.1, 0.3))
    if al:
        pop = 1 + 0.25*math.exp(-(t-REFORM[1])*8)
        d.text((W//2, 1430), "It's back!", font=ImageFont.truetype(FONT_B, int(110*pop)), fill=(140, 220, 255, al), anchor="mm")
    cap("srd.93 & iDrinkDiesel", "\u201cAn all you can eat buffet\u201d", BUF[0]-0.1, CHICK[0])
    al = int(255*win(t, T_CRYSTAL-0.05, T_CAM-0.02, 0.05, 0.08))
    if al: d.text((W//2, 1300), "It saw the future.", font=fR, fill=(200, 160, 255, al), anchor="mm")
    al = int(255*win(t, T_CAM, T_CAM+0.8, 0.02, 0.25))
    if al: d.text((W//2, 1180), "*click*", font=fR, fill=(255, 255, 255, al), anchor="mm")
    cap("srd.93", "(A little chick)", CHICK[0], T_FULL)
    al = int(255*win(t, CHICK[0]+0.6, T_FULL, 0.15, 0.25))
    if al: d.text((W//2, 1150), "It didn't eat the chick.", font=fR, fill=(255, 225, 120, al), anchor="mm")
    al = int(255*win(t, T_FULL, CTA, 0.15, 0.3))
    if al: d.text((W//2, 1480), "Full. Very full.", font=fR, fill=(255, 190, 210, al), anchor="mm")
    if t >= CTA:
        al = int(255*ss((t-CTA)/0.35))
        d.text((W//2, 1420), "Comment what", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1525), "it eats next.", font=fBig, fill=(255, 255, 255, al), anchor="mm")
        d.text((W//2, 1645), "Thank you for saving it.", font=fT, fill=(255, 140, 190, int(al*ss((t-CTA-0.6)/0.4))), anchor="mm")
    d.text((W//2, 1820), "@itlivesinthecomments", font=fM, fill=(150, 160, 200, 150), anchor="mm")
    d.text((70, 150), "DAY 017", font=fM, fill=(150, 220, 255, 170))
    pct = int(round(100*shrink(t)))
    d.text((W-70, 150), f"SIZE: {pct}%", font=fM, fill=(120, 255, 170, 200) if pct >= 100 else ((255, 210, 130, 190) if pct > 80 else (255, 110, 130, 220)), anchor="ra")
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
L = WATER[1]-WATER[0]+0.6; tl = np.arange(int(SR*L))/SR
pour = gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 2.0)*(0.6+0.4*np.sin(2*np.pi*11*tl))
add((0.4*pour*np.sin(np.pi*tl/L)**0.5).astype(np.float32), WATER[0])
L = 2.2; tl = np.arange(int(SR*L))/SR; sh = arng.normal(0, 1, len(tl)).astype(np.float32); sh = sh - gaussian_filter(sh, 2)
add((0.12*sh*np.sin(np.pi*tl/L)).astype(np.float32), 0.9)
for k_ in range(6): add(gulp(240, 0.35), 0.6+k_*0.32)
for k_, f in enumerate([392, 523.3, 659.3, 784, 1046.5]): add(bell([f], 0.06, 2.0), REFORM[1]+k_*0.07)
L = 1.4; tl = np.arange(int(SR*L))/SR
melt = np.sin(2*np.pi*np.cumsum(420*np.exp(-tl*1.2)*(1+0.15*np.sin(tl*35)))/SR)*np.exp(-tl*1.5)
add((0.18*melt).astype(np.float32), MELT[0])
L = 1.0; tl = np.arange(int(SR*L))/SR
add((0.35*gaussian_filter(arng.normal(0, 1, len(tl)).astype(np.float32), 1.5)*np.exp(-tl*4)).astype(np.float32), MELT[1]-0.2)
for k_ in range(5): add(blub_ if False else gulp(500+80*k_, 0.15), POOL[0]+0.2+k_*0.2)
L = REFORM[1]-REFORM[0]; tl = np.arange(int(SR*L))/SR
add((0.2*np.sin(2*np.pi*np.cumsum(150+500*(tl/L)**2)/SR)*(tl/L)).astype(np.float32), REFORM[0])
for k_, b in enumerate(BT): add(gulp(300+15*k_, 0.45), b)
tl = np.arange(int(SR*0.5))/SR; add((0.15*np.sign(np.sin(2*np.pi*np.cumsum(90+120*tl)/SR))*np.exp(-tl*4)).astype(np.float32), BT[0])
add(bell([1318.5, 1661, 1975.5], 0.05, 1.2), T_CRYSTAL)
tl = np.arange(int(SR*0.12))/SR; add((0.5*arng.normal(0, 1, len(tl))*np.exp(-tl*40)).astype(np.float32), T_CAM)
for k_ in range(4):
    tl = np.arange(int(SR*0.1))/SR; add((0.18*np.sin(2*np.pi*np.cumsum(1800+900*np.sin(tl*60))/SR)*np.exp(-tl*20)).astype(np.float32), CHICK[0]+0.4+k_*0.3)
tl = np.arange(int(SR*0.6))/SR; add((0.3*np.sin(2*np.pi*np.cumsum(140-60*tl)/SR)*np.exp(-tl*4)).astype(np.float32), T_FULL)
add(thump(40, 0.9, 1.2), CTA); add(bell([523.3, 659.3, 784, 1046.5], 0.06, 2.4), CTA)
a *= np.minimum(1, (DUR - ts)/0.4+0.3).astype(np.float32)
a /= np.abs(a).max()/0.9
with wave.open("d17ba.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "d17bv.mp4", "-i", "d17ba.wav", "-c:v", "copy", "-c:a", "aac",
    "-b:a", "192k", "-shortest", "itlivesinthecomments_day017_v2.mp4"], check=True)
print("ok")
