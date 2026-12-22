# Day 013: The present – a gift box drops into Nomi's arms: "A present!"
# Shake 1 *rattle* -> "Is it… a cookie?" ; shake 2 (harder, ear to the box) -> "…A BIG cookie?!"
# She reads the tag, gasps, holds the box out to the camera, the lid pops off, hearts burst: "It's for YOU!"
import bpy, bmesh, math, random, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.4                  # box drops into her arms
S1 = (1.3, 2.2)                         # shake 1
S2 = (3.2, 4.2)                         # shake 2 (harder, lifted to her ear)
T_WOW = 4.25
T_TAG = 5.15                            # looks down at the tag
T_GASP = 5.75
T_OFFER = 5.95                          # holds it out to the camera
T_POP = 6.35                            # lid pops off
HOLD0 = Vector((NX, -1.25, 0.28)); EARP = Vector((NX + 0.42, -1.25, 0.82)); OFFERP = Vector((NX, -2.6, 0.42))

# ---------- materials
BOX = mat("giftbox", (0.62, 0.05, 0.12), rough=0.45)
RIB = mat("ribbon", (0.95, 0.72, 0.2), rough=0.3)
TAG = mat("tag", (0.95, 0.93, 0.85), rough=0.7)
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)

def cube(name, size, loc, m, parent, bev=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = 3
    o.parent = parent; o.location = loc
    return o

gift = empty("gift", (0, 0, 9))
lidE = empty("lidE", (0, 0, 0)); lidE.parent = gift; lidE.location = (0, 0, 0.17)
BW, BD, BH = 0.62, 0.46, 0.34
cube("box", (BW, BD, BH), (0, 0, 0), BOX, gift)
cube("ribV", (0.1, BD + 0.012, BH + 0.004), (0, 0, 0), RIB, gift, 0.01)
cube("ribH", (BW + 0.012, 0.1, BH + 0.004), (0, 0, 0), RIB, gift, 0.01)
cube("lid", (BW + 0.05, BD + 0.05, 0.1), (0, 0, 0.04), BOX, lidE)
cube("lribV", (0.1, BD + 0.062, 0.104), (0, 0, 0.04), RIB, lidE, 0.01)
cube("lribH", (BW + 0.062, 0.1, 0.104), (0, 0, 0.04), RIB, lidE, 0.01)
for sg in (-1, 1):                       # bow: two flattened loops + knot
    bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.028, location=(0, 0, 0))
    o = bpy.context.object; o.data.materials.append(RIB); smooth(o, 1)
    o.parent = lidE; o.location = (sg*0.085, -0.02, 0.15); o.rotation_euler = (math.radians(70), sg*math.radians(30), 0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=16, ring_count=8)
o = bpy.context.object; o.data.materials.append(RIB); smooth(o, 1); o.parent = lidE; o.location = (0, -0.02, 0.13)
tag = cube("tag", (0.16, 0.012, 0.1), (-0.2, -BD/2 - 0.012, -0.05), TAG, gift, 0.008)
tag.rotation_euler = (0, math.radians(-12), 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.004)
o = bpy.context.object; o.data.materials.append(RIB); o.parent = gift; o.location = (-0.26, -BD/2 - 0.02, -0.03); o.rotation_euler = (math.radians(90), 0, 0)

# open mouth + the smile
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

# arms on their own pivots (from day 006/010/011/012)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
rnd = random.Random(13)
dust0 = {o.name: o.location.copy() for o in dust}
dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
cam_ = sc.camera
for nm, P in (("HOLD", HOLD0), ("EAR", EARP), ("OFFER", OFFERP)):
    p2 = world_to_camera_view(sc, cam_, P); print(nm, "SCREEN", p2.x*1080, (1 - p2.y)*1920)

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; turn = 0.0; sway = 0.0
    if T_D1 <= t < T_D1 + 0.5: sq += 0.07*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    sh1 = win(t, S1[0], S1[1], 0.12, 0.15); sh2 = win(t, S2[0], S2[1], 0.15, 0.18)
    up2 = win(t, S2[0] - 0.1, S2[1] + 0.1, 0.25, 0.25)          # lifted to her ear
    rd = win(t, T_TAG, T_GASP + 0.1, 0.15, 0.1)                 # reading the tag
    off = ss((t - T_OFFER)/0.3)
    sway = -0.12*up2 + 0.03*math.sin(t*30)*sh1 + 0.05*math.sin(t*34)*sh2
    lean = 0.08*rd + 0.14*off
    if T_WOW <= t < T_WOW + 0.35: hz = 0.18*math.sin(math.pi*(t - T_WOW)/0.35)
    if T_WOW + 0.35 <= t < T_WOW + 0.6: sq += 0.08*(1 - ss((t - T_WOW - 0.35)/0.25))
    if T_GASP <= t < T_GASP + 0.2: sq -= 0.06*math.sin(math.pi*(t - T_GASP)/0.2)
    if T_POP + 0.4 <= t < T_POP + 0.8: hz = 0.16*math.sin(math.pi*(t - T_POP - 0.4)/0.4)
    if t >= 7.0: sway += 0.06*math.sin((t - 7.0)*4.5)*ss((t - 7.0)/0.3)
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, turn)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- gift box
    hold = Vector((NX, HOLD0.y, hz + HOLD0.z*sz))
    if t < T_D0: p = Vector((NX, -1.2, 9))
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = hold.lerp(Vector((NX, -1.2, 3.4)), 1 - u*u)
    else:
        u = t - T_D1; p = hold.copy(); p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
        p.z += 0.1*sh1
        p = p.lerp(Vector((EARP.x, EARP.y, hz + EARP.z*sz)), up2)
        p.x += 0.03*math.sin(t*38)*sh1 + 0.05*math.sin(t*44)*sh2
        p.z += 0.06*rd
        p = p.lerp(Vector((OFFERP.x, OFFERP.y, hz + OFFERP.z)), off)
    rx = 0.0 + 0.35*rd - 0.05*off; ry = 0.18*math.sin(t*30)*sh1 + 0.3*math.sin(t*36)*sh2 - 0.35*up2
    rz = 0.05*math.sin(t*1.7)*(1 - off)
    if T_D1 <= t < T_D1 + 0.5: rz += 0.15*math.exp(-(t - T_D1)*7)*math.sin((t - T_D1)*24)
    gift.location = p; gift.rotation_euler = (rx, ry, rz); gift.scale = (1.25 + 0.1*off,)*3
    # lid: jiggles while shaking, pops off at T_POP
    jig = 0.02*abs(math.sin(t*30))*sh1 + 0.04*abs(math.sin(t*36))*sh2
    if t < T_POP - 0.12: lidE.location = (0, 0, 0.17 + jig); lidE.rotation_euler = (0, 0, 0)
    elif t < T_POP:                                   # tremble before it pops
        lidE.location = (0, 0, 0.17 + 0.02*abs(math.sin(t*80))); lidE.rotation_euler = (0, 0, 0)
    else:
        u = t - T_POP
        lidE.location = (0.9*u, -0.2*u, 0.17 + 5.5*u - 2.5*u*u)
        lidE.rotation_euler = (-3.0*u, 4.0*u, 0)
    # mouth: open for "A present!", the "oh?" moments and the gasp
    op = (T_D1 - 0.05 <= t < T_D1 + 0.45) or (T_WOW <= t < T_WOW + 0.45) or (T_GASP <= t < T_OFFER + 0.15) or (T_POP <= t < T_POP + 0.5)
    mo.hide_render = not op; smile.hide_render = op
    # ---------- arms
    r_ = 0.3
    if t < T_D1: r_ = 0.3 + 0.5*win(t, 0.0, T_D1 + 0.1, 0.1, 0.15)
    r_ += 0.12*sh1 + 0.3*up2 + 0.1*rd + 0.55*off
    if T_POP + 0.3 <= t: r_ = 0.85 + 0.12*math.sin((t - T_POP)*9)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_ - 0.25*off, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.06
    if t < T_D1: lz = 0.1 - 0.16*ss(t/T_D1)
    if T_D1 <= t < S1[0]: ez = 1.25; lz = -0.08
    if S1[0] + 0.1 <= t < S1[1]: ez = 0.06
    if S1[1] <= t < S2[0]: ez = 1.0; lz = 0.02; lx = 0.06*math.sin((t - S1[1])*3)       # thinking
    if S2[0] + 0.15 <= t < S2[1]: ez = 0.06                                              # listening
    if T_WOW <= t < T_TAG: ez = 1.3; lz = -0.02                                          # WOW
    if T_TAG <= t < T_GASP: ez = 0.8; lz = -0.14; lx = -0.07                             # reading the tag
    if T_GASP <= t < T_POP + 0.3: ez = 1.32; lz = 0.0
    if T_POP + 0.3 <= t < 7.3: ez = 0.06                                                 # happy closed eyes
    if 7.3 <= t: ez = 1.2; lz = 0.02
    if t >= 7.9: ez = 1.2 - 1.15*win(t, 7.9, 8.08, 0.06, 0.06)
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
    ear += 0.15*sh1*math.sin(t*20) + 0.2*sh2*math.sin(t*24)
    if T_WOW <= t < T_TAG: ear += 0.3*math.exp(-(t - T_WOW)*4)*math.sin((t - T_WOW)*30)
    if T_GASP <= t < T_GASP + 0.7: ear += 0.4*math.exp(-(t - T_GASP)*5)*math.sin((t - T_GASP)*32)
    if t >= T_POP + 0.3: ear += 0.12*math.sin((t - T_POP)*10)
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
