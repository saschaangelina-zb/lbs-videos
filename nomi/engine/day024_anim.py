# Day 024 (kitchen): Nomi's first ice cube. Original day-20 header:
# Day 020 (kitchen world, "Nomi in the human world"): Nomi's first lemon.
# A lemon slice drops into her arms – sparkly eyes "A yellow crystal?!" – CHOMP – SOUR!!! (eyes squeezed, tiny
# pucker mouth, body scrunches, ears shoot up and tremble, slight yellow-green tint, shiver) – "…Not a crystal."
# – she looks at it again "…One more bite." – CHOMP – SOOOUR!!! (bigger: jitter hops) – melts happy: "…I love it!"
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("kitchen")


DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.35                 # ice cube drops onto the table in front of her
HUG1 = (1.25, 1.55); SQ1 = 1.47; XR = 1.12
HOP1 = (2.1, 2.5); NXR = 0.45
HUG2 = (2.55, 2.85); SQ2 = 2.78; XL = -1.12
HOP2 = (3.6, 3.95)
T_SAD = 3.95                            # "Please…?"
RET = (4.45, 5.05)                      # cube slides back on its own
T_LIFT = (5.2, 5.45)                    # hugs it: "Gotcha!"
COLD = (5.5, 6.75)                      # C-c-cold!!
T_END = 6.8                             # "…Still mine."
CS = 0.29                               # half size of the cube
YC = -1.55
HOLD0 = Vector((0, -1.38, 0.42))

ICE = mat("ice", (0.78, 0.92, 1.0), rough=0.06, coat=0.6, emit=(0.6, 0.85, 1.0), emit_s=0.25)
bi = ICE.node_tree.nodes["Principled BSDF"]
bi.inputs["Transmission Weight"].default_value = 0.8; bi.inputs["IOR"].default_value = 1.31
FROST = mat("frost", (0.92, 0.97, 1.0), rough=0.7, emit=(0.8, 0.92, 1.0), emit_s=0.35)
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)

cube = empty("icecube", (0, YC, 9))
bpy.ops.mesh.primitive_cube_add(size=2*CS, location=(0, YC, 9))
o = bpy.context.object; o.data.materials.append(ICE)
bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.07; bv.segments = 4
for p_ in o.data.polygons: p_.use_smooth = True
o.parent = cube; o.location = (0, 0, 0)
bpy.ops.mesh.primitive_cube_add(size=2*CS*0.55, location=(0, YC, 9))
o = bpy.context.object; o.data.materials.append(FROST)
bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.05; bv.segments = 3
o.parent = cube; o.location = (0, 0.02, 0.0); o.rotation_euler = (0.3, 0.2, 0.4)
for (dx, dz, r) in ((-0.14, 0.12, 0.035), (0.12, -0.1, 0.03), (0.15, 0.15, 0.022)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 9)); b_ = bpy.context.object
    b_.data.materials.append(FROST); smooth(b_, 1); b_.parent = cube; b_.location = (dx, -CS*0.7, dz)

# open mouth + smile
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

TINT = []
for mn in ("body", "ear"):
    b_ = bpy.data.materials[mn].node_tree.nodes["Principled BSDF"]
    b_.inputs["Emission Color"].default_value = (0.35, 0.7, 1.0, 1); TINT.append(b_)
GEM = bpy.data.materials["gem"].node_tree.nodes["Principled BSDF"]; GEM0 = GEM.inputs["Emission Strength"].default_value

squeeze = []
for sx_ in (-1, 1):
    cx = sx_*0.38; tip = cx - sx_*0.07
    for dz in (0.075, -0.075):
        a = Vector((cx + sx_*0.09, -1.03, 1.06 + dz)); b = Vector((tip, -1.045, 1.06))
        m_ = (a + b)/2; d = b - a
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8, location=m_)
        o = bpy.context.object; o.scale = (0.028, 0.028, d.length/2 + 0.02)
        o.rotation_euler = (0, math.atan2(d.x, d.z), 0); o.data.materials.append(LID); smooth(o, 1); o.hide_render = True
        bpy.context.view_layer.update(); parent_keep(o, root); squeeze.append(o)

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
track = {}
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]
for nm, P in (("R", Vector((XR, YC, CS))), ("L", Vector((XL, YC, CS))), ("C", Vector((0, YC, CS)))): print(nm, "SCREEN", scr(P))

def slide(t, t0, t1, a, b):
    u = ss((t - t0)/(t1 - t0)) if t < t1 else 1.0
    u = 1 - (1 - min(1, max(0, (t - t0)/(t1 - t0))))**2.2
    return a + (b - a)*u

def cube_x(t):
    if t < SQ1: return 0.0
    if t < SQ2: return slide(t, SQ1, SQ1 + 0.6, 0.0, XR)
    if t < RET[0]: return slide(t, SQ2, SQ2 + 0.75, XR, XL)
    return XL + (0 - XL)*ss((t - RET[0])/(RET[1] - RET[0]))

def nom_x(t):
    if t < HOP1[0]: return 0.0
    if t < HOP2[0]: return NXR*ss((t - HOP1[0])/(HOP1[1] - HOP1[0]))
    return NXR*(1 - ss((t - HOP2[0])/(HOP2[1] - HOP2[0])))

def pose(t):
    nx = nom_x(t)
    sq = 0.0; hz = 0.0; lean = 0.0; sway = 0.0
    for H_ in (HOP1, HOP2):
        if H_[0] <= t < H_[1]: hz = 0.55*math.sin(math.pi*(t - H_[0])/(H_[1] - H_[0]))
        if H_[1] <= t < H_[1] + 0.45: sq += 0.12*math.exp(-(t - H_[1])*8)*math.cos((t - H_[1])*20)
        if H_[0] - 0.12 <= t < H_[0]: sq += 0.1*ss((t - H_[0] + 0.12)/0.12)
    if T_D1 <= t < T_D1 + 0.5: sq += 0.05*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    hug = max(win(t, HUG1[0], HUG1[1] + 0.15, 0.15, 0.15), win(t, HUG2[0], HUG2[1] + 0.15, 0.15, 0.15))
    lean = -0.16*hug
    # squirt surprise: quick stretch
    for S_ in (SQ1, SQ2):
        if S_ <= t < S_ + 0.4: sq -= 0.10*math.exp(-(t - S_)*7)*math.sin((t - S_)*18 + 1.2)
    sad = win(t, T_SAD, RET[0] + 0.3, 0.2, 0.2)
    if sad > 0: sq += 0.05*sad; lean += 0.05*sad; sway = -0.08*sad
    if RET[1] <= t < RET[1] + 0.4: sq += 0.08*math.exp(-(t - RET[1])*8)*math.cos((t - RET[1])*22)   # bump
    cold = win(t, COLD[0], COLD[1], 0.05, 0.3)
    shiver = 0.035*math.sin(t*95)*cold
    scr_ = 0.07*cold
    if T_END + 0.2 <= t: sway += 0.06*math.sin((t - T_END - 0.2)*4.2)*ss((t - T_END - 0.2)/0.3)
    breathe = 0.02*math.sin(t*2.6)
    melt = 0.06*ss((t - T_END)/0.4) if t >= T_END else 0.0
    sx = 1 + sq*0.8 + 0.5*breathe - 0.5*scr_ + melt; sz = 1 - sq + breathe - scr_ - 0.7*melt
    root.scale = (sx, sx, sz); root.location = (nx + shiver, 0, hz)
    root.rotation_euler = (lean, sway + 0.5*shiver, 0)
    plo.location = (nx + shiver, -0.2, hz + 0.1 + 0.85*sz)
    for b_ in TINT: b_.inputs["Emission Strength"].default_value = 0.22*cold
    GEM.inputs["Emission Strength"].default_value = GEM0 + 16*win(t, 0.4, 1.3, 0.1, 0.4)
    # ---------- ice cube
    cxp = cube_x(t); rz = 0.0
    rest = Vector((cxp, YC, CS))
    if t < T_D0: p = Vector((0, YC, 9))
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = rest.lerp(Vector((0, YC, 4.2)), 1 - u*u)
    else:
        p = rest.copy(); u = t - T_D1
        if u < 0.5: p.z += 0.12*abs(math.sin(u*14))*math.exp(-u*9)
    # squirt spin
    if t >= SQ1: rz += 2.6*min(1, (t - SQ1)/0.6)**0.5
    if t >= SQ2: rz -= 3.4*min(1, (t - SQ2)/0.75)**0.5
    if t >= RET[0]: rz += 0.8*ss((t - RET[0])/(RET[1] - RET[0]))
    # squeeze during a hug: tiny wobble before it shoots away
    for H_, S_ in ((HUG1, SQ1), (HUG2, SQ2)):
        if S_ - 0.2 <= t < S_: p.x += 0.02*math.sin(t*80); p.z += 0.03
    if HUG2[0] <= t < SQ2:
        pass
    if t >= T_LIFT[0]:
        u = ss((t - T_LIFT[0])/(T_LIFT[1] - T_LIFT[0]))
        hold = Vector((nx, HOLD0.y, hz + HOLD0.z*sz))
        p = p.lerp(hold, u); p.x += 0.6*shiver
    cube.location = p; cube.rotation_euler = (0.0, 0.0, rz)
    # ---------- mouth
    op = (T_D1 - 0.05 <= t < T_D1 + 0.45) or (SQ1 <= t < SQ1 + 0.3) or (SQ2 <= t < SQ2 + 0.3) or (RET[1] <= t < RET[1] + 0.35)
    pucker = cold > 0.3
    mo.hide_render = not (op or pucker); smile.hide_render = op or pucker or (sad > 0.5)
    mo.scale = (0.5, 0.3, 0.35) if (pucker and not op) else (1.0, 0.3, 0.9)
    # ---------- arms
    r_ = 0.32
    if t < T_D1 + 0.3: r_ = 0.32 + 0.4*win(t, 0.0, T_D1 + 0.3, 0.1, 0.2)
    r_ -= 0.2*hug
    for S_ in (SQ1, SQ2):
        if S_ <= t < S_ + 0.6: r_ += 0.55*math.exp(-(t - S_)*4)          # arms fly up in surprise
    if T_LIFT[0] <= t: r_ = 0.32 - 0.1*ss((t - T_LIFT[0])/0.25) + 0.04*math.sin(t*95)*cold
    if T_END + 0.25 <= t: r_ = 0.22 + 0.04*math.sin((t - T_END)*6)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_ - 0.05*hug), -0.35 - 0.06*r_ - 0.25*hug, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lz = -0.06
    lx = max(-0.08, min(0.08, (cxp - nx)*0.07))
    if t < T_D1: lz = 0.1 - 0.16*ss(t/T_D1)
    if T_D1 <= t < HUG1[0]: ez = 1.3; lz = -0.1                          # sparkly
    if HUG1[0] <= t < SQ1: ez = 0.06                                      # happy hug
    if SQ1 <= t < SQ1 + 0.5: ez = 1.35; lz = 0.0
    if HUG2[0] <= t < SQ2: ez = 0.06
    if SQ2 <= t < SQ2 + 0.5: ez = 1.35; lz = 0.0
    if T_SAD <= t < RET[0] + 0.1: ez = 0.8; lz = -0.1
    if RET[1] - 0.1 <= t < T_LIFT[0]: ez = 1.35; lz = -0.12             # it came back!
    if T_LIFT[0] <= t < COLD[0]: ez = 0.06
    if COLD[0] <= t < COLD[1] - 0.1: ez = 0.06
    if COLD[1] - 0.1 <= t < T_END + 0.15: ez = 1.2; lz = -0.1
    if T_END + 0.15 <= t < 7.7: ez = 0.06
    if 7.7 <= t: ez = 1.2; lz = 0.02; lx = 0.0
    if t >= 8.1: ez = 1.2 - 1.15*win(t, 8.1, 8.28, 0.06, 0.06)
    ez = max(0.06, ez)
    sq_on = ez <= 0.3 and cold > 0.25
    for a_ in lids: a_.hide_render = ez > 0.3 or sq_on
    for o in squeeze: o.hide_render = not sq_on
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = 0.0
    if T_D1 <= t < T_D1 + 0.6: ear += 0.35*math.exp(-(t - T_D1)*6)*math.sin((t - T_D1)*30)
    for S_ in (SQ1, SQ2):
        if S_ <= t < S_ + 0.7: ear += -0.4*math.exp(-(t - S_)*5)
    ear += 0.45*sad                                                       # droopy
    if RET[1] <= t < RET[1] + 0.8: ear += 0.45*math.exp(-(t - RET[1])*5)*math.sin((t - RET[1])*34)
    ear += -0.3*cold + 0.12*math.sin(t*60)*cold
    if t >= T_END + 0.3: ear += 0.1*math.sin((t - T_END)*8)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"cube": scr(cube.matrix_world.translation), "mouth": scr(root.matrix_world @ Vector((0, -0.97, 0.82))),
            "head": scr(root.matrix_world @ Vector((0, -0.3, 1.9))), "vx": round(cxp, 3)}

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
