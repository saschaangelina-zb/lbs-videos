# Day 014 (kitchen world): Hot cocoa – a mug of cocoa drops into Nomi's arms: "Cocoa!"
# Sip 1 -> "HOT HOT HOT!" ; blows on it, sip 2 -> "Still hot!" ; giant BLOW -> the marshmallow shoots out
# and lands on her head *plop* ; sip 3 -> cocoa mustache, happy closed eyes: "…Perfect."
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("kitchen")

NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.4                  # mug drops into her arms
SIP1 = (0.85, 1.2); HOT1 = (1.2, 2.2)
B1 = (2.35, 3.15)                       # blow 1
SIP2 = (3.25, 3.6); HOT2 = (3.6, 4.4)
B2 = (4.55, 5.45)                       # giant blow
T_M = 5.3; T_ML = 5.9                   # marshmallow launch / lands on her head
SIP3 = (6.15, 6.75)
T_END = 6.85                            # mug down, cocoa mustache, "…Perfect."
HOLD0 = Vector((NX, -1.48, 0.40)); SIPP = Vector((NX, -1.42, 0.60)); HEADP = Vector((0.05, -0.12, 2.06))

# ---------- materials + props (own simple shapes)
CER = mat("mugcer", (0.97, 0.93, 0.99), rough=0.3, coat=0.4)
BAND = mat("mugband", (0.98, 0.55, 0.72), rough=0.35)
COC = mat("cocoa2", (0.32, 0.16, 0.08), rough=0.15)
MAR = mat("marsh2", (1.0, 0.96, 0.98), rough=0.85)
MUST = mat("must", (0.36, 0.19, 0.10), rough=0.4)
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)

mug = empty("mug", (0, 0, 9)); mug.scale = (1.6, 1.6, 1.6)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.24, depth=0.42)
o = bpy.context.object; o.data.materials.append(CER); o.parent = mug; o.location = (0, 0, 0)
bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.03; bv.segments = 3
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.247, depth=0.08)
o = bpy.context.object; o.data.materials.append(BAND); o.parent = mug; o.location = (0, 0, 0.02); bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.215, depth=0.02)
o = bpy.context.object; o.data.materials.append(COC); o.parent = mug; o.location = (0, 0, 0.2)
bpy.ops.mesh.primitive_torus_add(major_radius=0.12, minor_radius=0.035)
o = bpy.context.object; o.data.materials.append(CER); smooth(o, 1); o.parent = mug; o.location = (0.27, 0, 0.0); o.rotation_euler = (math.radians(90), 0, 0)
bpy.ops.mesh.primitive_cube_add(size=1)
marsh = bpy.context.object; marsh.scale = (0.34, 0.34, 0.27); marsh.data.materials.append(MAR); smooth(marsh, 2)
M_LOCAL = Matrix.Translation((0.03, -0.02, 0.25))

# open mouth + smile, cocoa mustache
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)
mus = []
for sg in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=(sg*0.075, -0.965, 0.885))
    m_ = bpy.context.object; m_.scale = (0.09, 0.03, 0.04); m_.rotation_euler = (0, sg*math.radians(-14), 0)
    smooth(m_, 1); m_.data.materials.append(MUST); m_.hide_render = True
    bpy.context.view_layer.update(); parent_keep(m_, root); mus.append(m_)

# arms on their own pivots (from day 006/010/011/012/013)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
track = {}

def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]
for nm, P in (("HOLD", HOLD0), ("SIP", SIPP), ("HEAD", HEADP)): print(nm, "SCREEN", scr(P))

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; turn = 0.0; sway = 0.0
    if T_D1 <= t < T_D1 + 0.5: sq += 0.07*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    s1 = win(t, SIP1[0], SIP1[1] + 0.25, 0.2, 0.25); s2 = win(t, SIP2[0], SIP2[1] + 0.2, 0.2, 0.2); s3 = win(t, SIP3[0], T_END + 0.1, 0.2, 0.25)
    sip = max(s1, s2, s3)
    h1 = win(t, HOT1[0], HOT1[1], 0.05, 0.3); h2 = win(t, HOT2[0], HOT2[1], 0.05, 0.3); hot = max(h1, 0.8*h2)
    b1 = win(t, B1[0], B1[1], 0.3, 0.12); b2 = win(t, B2[0], B2[1], 0.45, 0.1)
    puff = 0.07*b1 + 0.16*b2
    # hot: tiny jitter hops + wobble
    if hot > 0:
        sway += 0.07*math.sin(t*38)*hot; hz = 0.06*abs(math.sin(t*16))*hot
    if T_ML <= t < T_ML + 0.5: sq += 0.09*math.exp(-(t - T_ML)*7)*math.cos((t - T_ML)*22)   # plop on her head
    if T_END + 0.3 <= t: sway += 0.05*math.sin((t - T_END - 0.3)*4.2)*ss((t - T_END - 0.3)/0.3)  # happy sway
    lean = -0.06*sip + 0.04*b2
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe + puff; sz = 1 - sq + breathe + 0.4*puff
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, turn)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- mug
    hold = Vector((NX, HOLD0.y, hz + HOLD0.z*sz))
    if t < T_D0: p = Vector((NX, -1.45, 9))
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = hold.lerp(Vector((NX, -1.45, 4.2)), 1 - u*u)
    else:
        u = t - T_D1; p = hold.copy(); p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
        p = p.lerp(Vector((NX, SIPP.y, hz + SIPP.z*sz)), sip)
        p.x += 0.025*math.sin(t*40)*hot
    rx = -0.35*sip; ry = 0.0
    rz = 0.05*math.sin(t*1.7)
    if T_D1 <= t < T_D1 + 0.5: rz += 0.15*math.exp(-(t - T_D1)*7)*math.sin((t - T_D1)*24)
    mug.location = p; mug.rotation_euler = (rx, ry, rz)
    bpy.context.view_layer.update()
    # ---------- marshmallow: bobs in the cocoa, shoots up on the giant blow, lands on her head
    if t < T_M:
        mw = mug.matrix_world @ M_LOCAL
        marsh.location = mw.translation + Vector((0.01*math.sin(t*3), 0, 0.008*math.sin(t*4.2) + 0.03*b2*abs(math.sin(t*40))))
        marsh.rotation_euler = (rx, 0, rz + 0.3)
    else:
        a0 = (mug.matrix_world @ M_LOCAL).translation if t < T_M + 0.01 else None
        start = Vector((NX + 0.03, SIPP.y if b2 > 0.5 else HOLD0.y, hz + 0.6))
        head = Vector((NX + HEADP.x, HEADP.y, hz + (HEADP.z - 0.04)*sz + 0.04))
        if t < T_ML:
            u = (t - T_M)/(T_ML - T_M)
            q = start.lerp(head, u); q.z += 2.6*math.sin(math.pi*u)
            marsh.location = q; marsh.rotation_euler = (7*u, 3*u, 0.3)
        else:
            u = t - T_ML
            marsh.location = head + Vector((0, 0, 0.05*math.exp(-u*8)*abs(math.cos(u*18))))
            marsh.rotation_euler = (0.0, 0.18 + 0.1*math.exp(-u*6)*math.sin(u*20), 0.4)
    # ---------- mouth
    op = (T_D1 - 0.05 <= t < T_D1 + 0.45) or (hot > 0.3) or (T_ML <= t < T_ML + 0.35)
    blow = b1 > 0.3 or b2 > 0.3
    mo.hide_render = not (op or blow); smile.hide_render = op or blow or sip > 0.5
    mo.scale = (0.55, 0.3, 0.55) if blow else (1.0, 0.3, 0.85)
    for m_ in mus: m_.hide_render = t < T_END
    # ---------- arms (hold the mug)
    r_ = 0.32 + 0.45*win(t, 0.0, T_D1 + 0.1, 0.1, 0.15) if t < T_D1 else 0.32
    r_ += 0.35*sip + 0.15*hot
    if T_END + 0.25 <= t: r_ = 0.32 + 0.05*math.sin((t - T_END)*6)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_ - 0.03*sip), -0.35 - 0.06*r_ - 0.2*sip, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.06
    if t < T_D1: lz = 0.1 - 0.16*ss(t/T_D1)
    if T_D1 <= t < SIP1[0]: ez = 1.25; lz = -0.08
    if SIP1[0] <= t < SIP1[1]: ez = 0.06                                  # sip (eyes closed)
    if HOT1[0] <= t < HOT1[1] - 0.2: ez = 0.06                            # squeezed: HOT
    if HOT1[1] - 0.2 <= t < B1[0]: ez = 1.0; lz = -0.12                   # looks at the mug
    if B1[0] + 0.15 <= t < B1[1]: ez = 0.06                               # blow
    if SIP2[0] <= t < SIP2[1]: ez = 0.06
    if HOT2[0] <= t < HOT2[1]: ez = 1.3; lz = 0.0                         # wide eyes: still hot!
    if HOT2[1] <= t < B2[0] + 0.2: ez = 0.75; lz = -0.1                   # determined squint
    if B2[0] + 0.2 <= t < T_M: ez = 0.06
    if T_M <= t < T_ML: ez = 1.3; lz = 0.12 + 0.1*ss((t - T_M)/0.3)        # watches it fly up
    if T_ML <= t < SIP3[0]: ez = 1.2; lz = 0.18                           # looks up at her head
    if SIP3[0] <= t < T_END + 0.2: ez = 0.06
    if T_END + 0.2 <= t < 7.55: ez = 0.06                                 # happy closed eyes
    if 7.55 <= t: ez = 1.2; lz = 0.02
    if t >= 8.0: ez = 1.2 - 1.15*win(t, 8.0, 8.18, 0.06, 0.06)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = 0.0
    if T_D1 <= t < T_D1 + 0.6: ear += 0.35*math.exp(-(t - T_D1)*6)*math.sin((t - T_D1)*30)
    ear += 0.45*hot*math.sin(t*42)                                        # flapping: HOT
    ear += -0.25*b2                                                       # ears back on the big blow
    if T_ML <= t < T_ML + 0.8: ear += 0.4*math.exp(-(t - T_ML)*5)*math.sin((t - T_ML)*32)
    if t >= T_END + 0.3: ear += 0.1*math.sin((t - T_END)*8)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    world_tick(t)
    bpy.context.view_layer.update()
    top = mug.matrix_world @ Vector((0, 0, 0.22))
    return {"mug": scr(top), "marsh": scr(marsh.matrix_world.translation), "mouth": scr(root.matrix_world @ Vector((0, -0.97, 0.82)))}

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
tp = os.path.join(OUTDIR, f"track_{OFF}.json")
for f in frames:
    if f < START or (f - 1) % STEP != OFF: continue
    t = (f-1)/FPS
    sc.frame_set(f); track[f] = pose(t)
    json.dump(track, open(tp, "w"))
    if os.environ.get("TRACK_ONLY"): continue
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
