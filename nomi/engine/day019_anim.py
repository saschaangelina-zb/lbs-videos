# Day 019 (snow world, story): How Nomi came to our world · Part 3 – the light streaks down into a snow pile,
# Nomi POPS out of it (*PLOP!*), snow cap on her head, looks around "Where… am I?", shakes the snow off "Brrr!",
# a shopping bag drops next to her (a human! "*gasp*" / "WHAT is that?!"), an apple rolls to her feet –
# sparkly eyes, diamond glows "…A crystal?!" – she looks up at the camera (the human), waves: "Hi! I'm Nomi."
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("snow")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_POP, T_LAND = 0.35, 0.95
T_LOOK = 1.35
T_SHK0, T_SHK1 = 2.35, 2.95
T_BAG, T_BAGL = 3.05, 3.32
T_ROLL0, T_ROLL1 = 3.6, 4.55
T_CRY = 4.75
T_HI = 6.05

# ---------- arms on own pivots (day 6)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

GEM = bpy.data.materials["gem"].node_tree.nodes["Principled BSDF"]
GEM_E0 = GEM.inputs["Emission Strength"].default_value

# ---------- snow pile + chunks + snow cap
SNOW = mat("pile", (0.86, 0.90, 1.0), rough=0.7, sss=0.2, sss_col=(0.6, 0.8, 1.0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.25, segments=40, ring_count=20, location=(0, -0.1, 0))
pile = bpy.context.object; smooth(pile, 1); pile.data.materials.append(SNOW)
rs = random.Random(19)
chunks = []
for k in range(11):
    r = rs.uniform(0.07, 0.15)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(0, 0, -5))
    c = bpy.context.object; smooth(c, 1); c.data.materials.append(SNOW)
    a = rs.uniform(-0.3, math.pi + 0.3); sp = rs.uniform(1.2, 2.4)
    chunks.append((c, r, Vector((math.cos(a)*sp, -abs(math.sin(a))*sp*0.5 - 0.2, rs.uniform(3.0, 4.6)))))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.46, segments=32, ring_count=16, location=(0.05, -0.05, 2.0))
cap = bpy.context.object; cap.scale = (1.0, 0.95, 0.42); smooth(cap, 1); cap.data.materials.append(SNOW)
bpy.context.view_layer.update(); parent_keep(cap, root)

# ---------- shopping bag (own cubes) + apples
PAPER = mat("paper", (0.62, 0.44, 0.27), rough=0.85)
BX = 1.62
bag = empty("bag", (BX, -0.55, 9))
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, -0.55, 9 + 0.45))
b1 = bpy.context.object; b1.scale = (0.66, 0.42, 0.9); b1.data.materials.append(PAPER)
bpy.ops.mesh.primitive_cube_add(size=1, location=(BX, -0.55, 9 + 0.905))
b2 = bpy.context.object; b2.scale = (0.6, 0.36, 0.02); b2.data.materials.append(mat("baginside", (0.25, 0.17, 0.10), rough=0.9))
for sx in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.022, location=(BX, -0.55 + sx*0.15, 9 + 0.92), rotation=(0, math.radians(90), 0))
    hd = bpy.context.object; hd.data.materials.append(PAPER); parent_keep(hd, bag)
bpy.context.view_layer.update(); parent_keep(b1, bag); parent_keep(b2, bag)
APPLE = mat("apple", (0.75, 0.02, 0.04), rough=0.35)
STEM = mat("stem", (0.30, 0.18, 0.08), rough=0.8); LEAF = mat("leaf", (0.25, 0.65, 0.20), rough=0.5)
def make_apple(name):
    h = empty(name, (0, 0, -6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.21, segments=24, ring_count=12, location=(0, 0, -6))
    a_ = bpy.context.object; a_.scale = (1, 1, 0.9); smooth(a_, 1); a_.data.materials.append(APPLE)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.1, location=(0, 0, -6 + 0.21))
    s_ = bpy.context.object; s_.data.materials.append(STEM)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0.06, 0, -6 + 0.23))
    l_ = bpy.context.object; l_.scale = (1, 0.35, 0.5); l_.data.materials.append(LEAF)
    bpy.context.view_layer.update()
    for o in (a_, s_, l_): parent_keep(o, h)
    return h
ap1 = make_apple("ap1"); ap2 = make_apple("ap2")

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
PL_E = pl.energy
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def pose(t):
    # ---------- pile: trembles, bursts
    if t < T_POP:
        w_ = 0.04*math.sin(t*60)*ss(t/0.25)
        pile.scale = (1 + w_, 0.9 + w_, 0.72 - w_)
    else:
        u = ss((t - T_POP)/0.22)
        pile.scale = (1.0 + 0.25*u, 0.9 + 0.2*u, 0.72 - 0.6*u)
    for c, r, v in chunks:
        if t < T_POP: c.location = (0, 0, -5); continue
        u = t - T_POP
        p = Vector((0, -0.3, 0.7)) + v*u + Vector((0, 0, -9.0*u*u))
        if p.z < r*0.6: p.z = r*0.6
        c.location = p
    # ---------- body
    hz = 0.0; sq = 0.0; x = 0.0; flip = 0.0
    if t < T_POP: hz = -2.8
    elif t < T_LAND:
        u = (t - T_POP)/(T_LAND - T_POP)
        hz = -1.6*(1 - u) + 3.2*u*(1 - u)*1.4
        flip = 0.35*math.sin(u*math.pi)
        sq = -0.12*math.sin(u*math.pi)
    if T_LAND <= t < T_LAND + 0.5: sq += 0.2*math.exp(-(t - T_LAND)*7)*math.cos((t - T_LAND)*18)
    if T_BAGL <= t < T_BAGL + 0.45: hz += 0.32*math.sin(math.pi*(t - T_BAGL)/0.45)       # startled jump
    if T_HI <= t < T_HI + 0.5: hz += 0.38*math.sin(math.pi*(t - T_HI)/0.5)              # happy hop
    if T_HI - 0.1 <= t < T_HI: sq += 0.1*ss((t - T_HI + 0.1)/0.1)
    if T_HI + 0.5 <= t < T_HI + 0.7: sq += 0.1*(1 - ss((t - T_HI - 0.5)/0.2))
    lean = 0.0
    if T_CRY - 0.2 <= t < 5.85: lean = 0.14*win(t, T_CRY - 0.2, 5.85, 0.25, 0.25)       # leans toward the apple
    shk = win(t, T_SHK0, T_SHK1, 0.06, 0.12)
    breathe = 0.02*math.sin(t*2.4)
    sx = 1 + sq*0.8 + breathe*0.5; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz)
    root.location = (0.35*lean, 0, hz)
    root.rotation_euler = (flip, 0.28*shk*math.sin(t*44) - lean*1.2 + 0.03*math.sin(t*1.3), 0.6*lean)
    plo.location = (0.35*lean, -0.2, hz + 0.1 + 0.85*sz)
    pl.energy = PL_E if t >= T_POP else 0.0
    # snow cap: on after the pop, flies off during the shake
    if t < T_POP: cap.hide_render = True
    else:
        cap.hide_render = False
        if t >= T_SHK0 + 0.25:
            u = t - T_SHK0 - 0.25
            cap.location = Vector((0.05, -0.05, 2.0)) + Vector((2.2*u, -0.6*u, 2.5*u - 6*u*u))
            cap.rotation_euler = (0, u*8, 0)
            k = max(0.0, 1 - u/0.9); cap.scale = (max(k, 1e-3), max(k, 1e-3)*0.95, max(k, 1e-3)*0.42)
        else:
            cap.location = (0.05, -0.05, 2.0); cap.rotation_euler = (0, 0, 0); cap.scale = (1.0, 0.95, 0.42)
    # ---------- bag + apples
    if t < T_BAG: bag.location = (BX, -0.55, 9); bag.rotation_euler = (0, 0, 0)
    elif t < T_BAGL:
        u = (t - T_BAG)/(T_BAGL - T_BAG); bag.location = (BX, -0.55, 5.0*(1 - u*u)); bag.rotation_euler = (0, 0.15*(1 - u), 0)
    else:
        bag.location = (BX, -0.55, 0); bag.rotation_euler = (0, 0.12*math.exp(-(t - T_BAGL)*6)*math.sin((t - T_BAGL)*25) - 0.1*ss((t - T_BAGL)/0.3), 0)
    if t < T_ROLL0: ap1.location = (0, 0, -6); ap2.location = (0, 0, -6)
    else:
        u = ss((t - T_ROLL0)/(T_ROLL1 - T_ROLL0))
        p1 = Vector((1.35, -0.75, 0.19)).lerp(Vector((0.78, -1.35, 0.19)), u)
        ap1.location = p1; ap1.rotation_euler = (-1.2*u, -4.5*u, 0)
        u2 = ss((t - T_ROLL0 - 0.1)/0.5)
        ap2.location = Vector((1.35, -0.7, 0.19)).lerp(Vector((1.25, -1.1, 0.19)), u2); ap2.rotation_euler = (0, -2.5*u2, 0)
    bpy.context.view_layer.update()
    # ---------- diamond glow at "…A crystal?!"
    gl = win(t, T_CRY, 5.9, 0.15, 0.3)
    GEM.inputs["Emission Strength"].default_value = GEM_E0 + 18*gl + 5*gl*math.sin(t*18)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = 0.0
    if t < T_LAND + 0.35: ez = 0.06                                        # squeezed shut while popping out
    elif t < T_LAND + 0.45: ez = 0.06 + 0.94*ss((t - T_LAND - 0.35)/0.1)
    if T_LOOK <= t < T_SHK0:                                               # looks left, then right
        u = (t - T_LOOK)/(T_SHK0 - T_LOOK)
        lx = -0.12*math.sin(u*math.pi*2)*win(t, T_LOOK, T_SHK0, 0.1, 0.15)
    sh = win(t, T_SHK0, T_SHK1, 0.05, 0.1)
    if sh > 0: ez = min(ez, 1 - 0.94*sh)
    if T_BAGL <= t < T_BAGL + 0.6: ez = max(ez, 1.32)                       # startled big eyes
    if T_BAGL + 0.1 <= t < T_CRY: lx = 0.12*ss((t - T_BAGL - 0.1)/0.2)      # looks at the bag
    if T_ROLL0 + 0.3 <= t < 5.9:
        lz = -0.06*ss((t - T_ROLL0 - 0.3)/0.3); lx = 0.12 - 0.02*ss((t - T_ROLL0)/0.6)
    spark = win(t, T_CRY, 5.9, 0.1, 0.2)
    if spark > 0: ez = max(ez, 1 + 0.25*spark)
    if 5.9 <= t < T_HI: lx = 0.10*(1 - ss((t - 5.9)/0.15)); lz = -0.06*(1 - ss((t - 5.9)/0.15))   # looks at YOU
    hap = win(t, 7.4, 8.6, 0.1, 0.05)
    if hap > 0: ez = min(ez, 1 - 0.94*hap)
    blink = win(t, 5.35, 5.5, 0.05, 0.05)
    ez = max(0.06, min(ez, 1 - 0.95*blink) if blink > 0 else ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (min(ez, 1.25) if ez > 1 else 1, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx
        e.location.z = 1.08 + lz
    # ---------- arms: flail on the pop, wave at "Hi!"
    flail = 0.6*win(t, T_POP, T_LAND + 0.1, 0.05, 0.1)
    star_ = 0.5*win(t, T_BAGL, T_BAGL + 0.6, 0.05, 0.2)
    wave = win(t, T_HI - 0.05, DUR + 1, 0.2, 0.1)
    wz = 0.12*math.sin((t - T_HI)*14)*wave
    for a_, sg in ((armL, -1), (armR, 1)):
        r_ = flail + star_ + (0.9*wave if sg > 0 else 0.0)
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.04*r_, 0.62 + 0.42*r_ + (wz if sg > 0 else 0)))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- ears
    up = -0.38*win(t, T_BAGL, T_BAGL + 0.8, 0.04, 0.3)
    flap = 0.3*math.sin(t*26)*win(t, T_POP, T_LAND + 0.2, 0.05, 0.15)
    boing = 0.25*math.exp(-(t - T_LAND)*5)*math.sin((t - T_LAND)*24) if t >= T_LAND else 0.0
    shake_e = 0.35*sh*math.sin(t*44)
    wg = 0.18*math.sin(t*13)*win(t, T_CRY, 5.8, 0.1, 0.2) + 0.16*math.sin(t*12)*win(t, T_HI, 8.6, 0.15, 0.1)
    earL.rotation_euler = (0, -(up + flap + boing + wg + shake_e), 0); earR.rotation_euler = (0, (up + flap + boing + wg - shake_e), 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"pile": scr(Vector((0, -0.3, 0.6))), "head": scr(root.matrix_world @ Vector((0, -0.1, 2.3))),
            "gem": scr(root.matrix_world @ Vector((0, -0.93, 1.45))), "bag": scr(Vector((BX, -0.55, 1.0))),
            "apple": scr(ap1.matrix_world.translation), "body": scr(root.matrix_world @ Vector((0, 0, 0.9)))}

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
track = {}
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
