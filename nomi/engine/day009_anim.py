# Day 009: Nomi builds her first snowman (running gag: round things roll off round things).
# Base ball drops next to her. Head ball 1 lands, rolls off -> "Oops." Head ball 2 (she holds very still) rolls off -> "Nooo!"
# Try 3: ears down, eyes squeezed, head stays -> "It stays!!" -> tiny snow ears, teal pebble diamond and pebble eyes pop on:
# the snowman looks like Nomi -> she gasps, happy hop -> "Twins!!"
import bpy, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
BX, BY = 0.74, -1.25          # snowman spot (in frame, in front of her right side)
RB, RH = 0.3, 0.2             # base / head radius
T_B0, T_B1 = 0.1, 0.45        # base ball drop
# head tries: (drop start, land, roll start, off the base, floor, roll-out end, direction (dx, dy))
H1 = (0.95, 1.3, 1.75, 2.05, 2.25, 2.9, (1.0, 0.0))
H2 = (2.75, 3.1, 3.75, 4.05, 4.25, 4.9, (0.75, 0.66))
T_EARS = 4.35
H3_DROP, H3_LAND = 4.6, 4.95
T_DECO = (5.55, 5.75, 5.95, 6.1)   # ears, diamond, eyes L/R
T_GASP, T_HOP = 6.25, 6.6

SNOW = mat("snow", (0.93, 0.95, 1.0), rough=0.85, sss=0.3, sss_col=(0.7, 0.8, 1.0))
nt_ = SNOW.node_tree; b_ = nt_.nodes["Principled BSDF"]
b_.inputs["Sheen Weight"].default_value = 0.5; b_.inputs["Sheen Roughness"].default_value = 0.4
nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 6
bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.25
nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])
TEAL = mat("pebteal", (0.1, 0.8, 0.8), rough=0.3, emit=(0.1, 0.8, 0.8), emit_s=0.6)
PEB = mat("pebble", (0.06, 0.03, 0.1), rough=0.3)

def ball(name, r):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=40, ring_count=20, location=(0, 0, 9))
    o = bpy.context.object; o.name = name; smooth(o, 1); o.data.materials.append(SNOW); return o
base = ball("base", RB)
heads = [ball(f"head{i}", RH) for i in range(3)]
HZ = 2*RB + RH - 0.03                           # head centre height on the base
HC = Vector((BX, BY, HZ))
# decorations on the final head (world space, facing the camera)
deco = []
for sx in (-1, 1):   # little round snow ears
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(BX + sx*0.13, BY, HZ + 0.16))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(SNOW); deco.append((o, T_DECO[0] + 0.05*(sx > 0)))
bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.048, depth=0.06, location=(BX, BY - 0.175, HZ + 0.09), rotation=(math.radians(90), 0, 0))
o = bpy.context.object; o.scale = (1, 1.4, 1); o.data.materials.append(TEAL); deco.append((o, T_DECO[1]))
for sx in (-1, 1):   # pebble eyes
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.03, segments=16, ring_count=8, location=(BX + sx*0.07, BY - 0.185, HZ + 0.01))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(PEB); deco.append((o, T_DECO[2] + 0.12*(sx > 0)))
deco0 = [(o, o.location.copy(), o.scale.copy(), t0) for o, t0 in deco]
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
bpy.context.view_layer.update()

def roll_rot(dist, d, r):     # rolling: rotate around the axis perpendicular to the direction
    a = dist/r
    return (d[1]*a*-1.0, d[0]*a, 0)

def head_pose(t, H):
    t0, tl, tr, toff, tg, te, d = H
    if t < t0: return Vector((0, 0, 9)), (0, 0, 0), 1.0
    if t < tl:      # drop from above
        u = (t - t0)/(tl - t0)
        return Vector((BX, BY, HZ + 2.6*(1 - u*u))), (0, 0, 0), 1.0
    if t < tr:      # sits on the base, wobbles, starts tipping
        w = 0.06*math.exp(-(t - tl)*6)*math.sin((t - tl)*22)
        sq = 0.12*math.exp(-(t - tl)*10)
        lean = 0.12*ss((t - tr + 0.3)/0.3)
        p = Vector((BX + d[0]*(w + lean*0.3), BY - d[1]*0.0 + d[1]*lean*0.3, HZ))
        return p, (0, 0, 0), 1.0 - sq
    R = RB + RH - 0.03
    if t < toff:    # rolls over the round base, accelerating
        u = ((t - tr)/(toff - tr))**1.7; ph = 0.1 + 1.25*u
        p = Vector((BX + d[0]*R*math.sin(ph), BY + d[1]*R*math.sin(ph), RB + R*math.cos(ph)))
        return p, roll_rot(R*ph, d, RH), 1.0
    ph = 1.35; p0 = Vector((BX + d[0]*R*math.sin(ph), BY + d[1]*R*math.sin(ph), RB + R*math.cos(ph)))
    pf = Vector((p0.x + d[0]*0.2, p0.y + d[1]*0.2, RH))
    if t < tg:      # falls to the floor
        u = (t - toff)/(tg - toff)
        p = p0.lerp(pf, u); p.z = p0.z + (RH - p0.z)*u*u
        return p, roll_rot(R*ph + 0.2*u, d, RH), 1.0
    u = (t - tg)/(te - tg)    # rolls away out of frame
    dist = 1.3*(u + 0.4*u*u)
    b = 0.05*abs(math.sin((t - tg)*14))*math.exp(-(t - tg)*7)
    p = Vector((pf.x + d[0]*dist, pf.y + d[1]*dist, RH + b))
    if t > te + 0.3: p.z = 9
    return p, roll_rot(R*ph + 0.2 + dist, d, RH), 1.0

def pose(t):
    # base ball
    if t < T_B0: base.location = (BX, BY, 9)
    elif t < T_B1:
        u = (t - T_B0)/(T_B1 - T_B0); base.location = (BX, BY, RB + 2.8*(1 - u*u)); base.scale = (1, 1, 1)
    else:
        u = t - T_B1; sq = 0.14*math.exp(-u*9)*math.cos(u*24)
        base.location = (BX, BY, RB*(1 - sq)); base.scale = (1 + sq*0.6, 1 + sq*0.6, 1 - sq)
    for h, H in ((heads[0], H1), (heads[1], H2)):
        p, r, s = head_pose(t, H); h.location = p; h.rotation_euler = r; h.scale = (2 - s, 2 - s, s)
    h3 = heads[2]
    if t < H3_DROP: h3.location = (0, 0, 9)
    elif t < H3_LAND:
        u = (t - H3_DROP)/(H3_LAND - H3_DROP); h3.location = (BX, BY, HZ + 2.6*(1 - u*u))
    else:
        u = t - H3_LAND; sq = 0.12*math.exp(-u*9)*math.cos(u*22)
        h3.location = (BX + 0.02*math.exp(-u*5)*math.sin(u*25), BY, HZ - 0.02*sq); h3.scale = (1 + sq*0.5, 1 + sq*0.5, 1 - sq)
    for o, l0, s0, t0 in deco0:
        if t < t0: o.location = (0, 0, 9); continue
        u = t - t0; k = 1 - math.exp(-u*9)*math.cos(u*20)
        o.location = l0; o.scale = (s0.x*k, s0.y*k, s0.z*k)
    # Nomi body: excited bounce at base landing, very still in try 2, determined squat in try 3, gasp + happy hop
    sq = 0.0
    for tl in (T_B1, H1[1], H2[1], H3_LAND):
        if tl <= t < tl + 0.45: sq += 0.06*math.exp(-(t - tl)*8)*math.cos((t - tl)*20)
    sq += 0.07*win(t, T_EARS, H3_LAND + 0.5, 0.2, 0.12)
    if T_GASP <= t < T_GASP + 0.3: sq -= 0.06*math.sin(math.pi*(t - T_GASP)/0.3)
    hz = 0.0
    if T_HOP - 0.15 <= t < T_HOP: sq += 0.1*ss((t - (T_HOP - 0.15))/0.15)
    if T_HOP <= t < T_HOP + 0.5: hz = 0.45*math.sin(math.pi*(t - T_HOP)/0.5)
    if T_HOP + 0.5 <= t < T_HOP + 0.75: sq += 0.12*(1 - ss((t - T_HOP - 0.5)/0.25))
    still = win(t, H2[1] + 0.1, H2[2] + 0.1, 0.15, 0.05)
    breathe = 0.02*math.sin(t*2.6)*(1 - still)
    trem = 0.008*still*math.sin(t*60)
    sway = 0.05*math.sin((t - 7.3)*5)*win(t, 7.3, DUR + 1, 0.3, 0.1)
    sx = 1 + sq + 0.5*breathe; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (0, 0, hz)
    root.rotation_euler = (0, trem + sway - 0.04*win(t, 0.3, 6.3, 0.3, 0.3), 0)   # leans slightly towards her snowman
    # eyes
    ez = 1.0; lx = 0.0; lz = 0.0
    if t < T_B1 + 0.1: lx = 0.05*ss(t/0.3); lz = 0.05 - 0.1*ss((t - T_B0)/0.35)
    if T_B1 + 0.1 <= t < H1[0]:
        lx = 0.06; lz = -0.04; ez = 1.0 - 0.95*win(t, T_B1 + 0.15, T_B1 + 0.45, 0.06, 0.06)
    for H in (H1, H2):
        t0, tl, tr, toff, tg, te, d = H
        if t0 <= t < tr: lx = 0.06; lz = 0.07 - 0.08*ss((t - t0)/(tl - t0)); ez = 1.08
        if tr <= t < te + 0.2:
            u = min(1, (t - tr)/(te - tr)); lx = 0.06 + 0.04*d[0]*ss(u); lz = -0.04 - 0.06*ss(u); ez = 1.2
    if H2[1] + 0.1 <= t < H2[2]: lx = 0.06; lz = -0.02; ez = 1.0 - 0.9*win(t, H2[1] + 0.3, H2[2] - 0.05, 0.08, 0.05)
    if T_EARS - 0.2 <= t < H3_LAND + 0.2: ez = 0.7; lx = 0.06; lz = 0.06
    if H3_LAND + 0.2 <= t < T_DECO[0] - 0.1: ez = 0.06                              # proud, eyes closed
    if T_DECO[0] - 0.1 <= t < T_GASP: ez = 1.0; lx = 0.07; lz = -0.02
    if T_GASP <= t < T_HOP + 0.6: ez = 1.28; lx = 0.07*(1 - ss((t - T_GASP - 0.2)/0.3)); lz = 0.02
    if t >= T_HOP + 0.7: ez = 1.0 - 0.95*win(t, T_HOP + 0.75, T_HOP + 1.5, 0.08, 0.1)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ears: twitch at landings, flatten for try 3, spring up at the gasp, happy wiggle
    ear = 0.0
    for tl in (T_B1, H1[1], H2[1]):
        if tl <= t < tl + 0.5: ear += 0.2*math.exp(-(t - tl)*6)*math.sin((t - tl)*30)
    ear += 0.9*ss((t - T_EARS)/0.3)*(t < T_GASP)
    if t >= T_GASP:
        u = t - T_GASP; ear += 0.9*math.exp(-u*7)*math.cos(u*22) - 0.25*math.sin(u*22)*math.exp(-u*5)
    ear += 0.12*math.sin((t - 7.3)*12)*win(t, 7.3, DUR + 1, 0.2, 0.1)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    for o in dust:
        ph, sp = dph[o.name]; b = dust0[o.name]
        o.location = (b.x + 0.08*math.sin(t*sp + ph), b.y, b.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
for f in frames:
    if f < START or (f - 1) % STEP != OFF: continue
    t = (f-1)/FPS
    sc.frame_set(f); pose(t)
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
