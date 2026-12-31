# Day 022 (night world, New Year's Eve): Nomi's first fireworks.
# "3… 2… 1…" – BOOM! (startled hop, ears down) – sparkly eyes, diamond glows "…Sky crystals?!" – a tiny spark drifts
# down onto her nose (drawn in compose) – cross-eyed – "ah… ah…" – ACHOO! glitter firework from her nose (compose)
# – happy closed eyes, little sway: "Happy New Year!"
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("night")
NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
COUNT = (0.05, 0.45, 0.85)            # 3, 2, 1
T_BOOM = 1.25
T_WOW = 2.0                           # "…Sky crystals?!"
BURSTS = [(1.25, (1.0, 0.45, 0.75)), (2.25, (0.45, 0.85, 1.0)), (2.75, (1.0, 0.85, 0.4)), (6.25, (1.0, 0.5, 0.8)), (6.7, (0.5, 1.0, 0.8)), (7.15, (0.7, 0.6, 1.0))]
T_SPARK = (3.3, 4.35)                 # spark drifts down onto her nose
T_AH = 4.6
T_SNEEZE = 5.45
T_END = 6.15                          # "Happy New Year!"

GEM = bpy.data.materials["gem"].node_tree.nodes["Principled BSDF"]
GEM_E0 = GEM.inputs["Emission Strength"].default_value

# firework flash light (no glossy reflection on Nomi – Sascha's rule)
fl_d = bpy.data.lights.new("fwflash", "POINT"); fl_d.energy = 0; fl_d.shadow_soft_size = 1.5
fl = bpy.data.objects.new("fwflash", fl_d); sc.collection.objects.link(fl); fl.location = (0.6, -2.6, 3.6)
fl.visible_glossy = False

smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)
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

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(22); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; sway = 0.0
    # countdown bounces
    for c in COUNT:
        if c <= t < c + 0.38: hz += 0.07*math.sin(math.pi*(t - c)/0.38)
    # BOOM startle hop
    if T_BOOM <= t < T_BOOM + 0.5: hz += 0.32*math.sin(math.pi*(t - T_BOOM)/0.5)
    if T_BOOM + 0.5 <= t < T_BOOM + 0.9: sq += 0.14*math.exp(-(t - T_BOOM - 0.5)*7)*math.cos((t - T_BOOM - 0.5)*18)
    wow = win(t, T_WOW - 0.1, T_SPARK[0] + 0.3, 0.25, 0.3)
    if wow > 0: sway += 0.06*math.sin((t - T_WOW)*3.5)*wow
    # ah… ah… ACHOO
    if T_AH <= t < T_SNEEZE:
        u = (t - T_AH)/(T_SNEEZE - T_AH); lean -= 0.13*ss(u); sq -= 0.07*ss(u)
    if t >= T_SNEEZE:
        u = t - T_SNEEZE; lean += 0.26*math.exp(-u*5)*math.cos(u*9)
        if u < 0.6: sq += 0.16*math.exp(-u*6)
    if T_END + 0.2 <= t: sway += 0.08*math.sin((t - T_END - 0.2)*4.2)*ss((t - T_END - 0.2)/0.3)
    if T_END + 0.15 <= t < T_END + 0.65: hz += 0.2*math.sin(math.pi*(t - T_END - 0.15)/0.5)   # happy hop
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, 0)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    # firework flash light
    e = 0.0; col = (1, 1, 1)
    for t0, c in BURSTS:
        if t0 <= t < t0 + 0.9:
            k = math.exp(-(t - t0)*5)*(1.0 if t0 == T_BOOM else 0.6)
            if k*900 > e: e = k*900; col = c
    fl_d.energy = e; fl_d.color = col
    # diamond glow while she admires the "sky crystals"
    gl = win(t, T_WOW, T_SPARK[0] + 0.5, 0.2, 0.4) + 0.8*win(t, T_END, DUR + 1, 0.2, 0.2)
    GEM.inputs["Emission Strength"].default_value = GEM_E0 + 18*gl + 5*gl*math.sin(t*16)
    # mouth
    op = (T_BOOM + 0.02 <= t < T_BOOM + 0.7) or (T_WOW <= t < T_WOW + 0.8) or (T_AH + 0.1 <= t < T_SNEEZE + 0.35) or (T_END + 0.1 <= t < T_END + 0.9)
    mo.hide_render = not op; smile.hide_render = op
    mo.scale = (0.7, 0.3, 1.0) if (T_BOOM <= t < T_BOOM + 0.7 or T_AH <= t < T_SNEEZE) else (1.0, 0.3, 0.9)
    # arms: up on BOOM, out in awe, flung on the sneeze, happy wave at the end
    r_ = 0.3 + 0.6*win(t, T_BOOM, T_BOOM + 0.8, 0.05, 0.3) + 0.35*wow
    if t >= T_SNEEZE: r_ += 0.5*math.exp(-(t - T_SNEEZE)*4)
    if T_END + 0.15 <= t: r_ = 0.75 + 0.12*math.sin((t - T_END)*9)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # eyes
    ez = 1.2; lx = 0.0; lz = 0.12; cross = 0.0
    if t < T_BOOM: ez = 1.2; lz = 0.14
    if T_BOOM <= t < T_BOOM + 0.1: ez = 0.06
    if T_BOOM + 0.1 <= t < T_WOW: ez = 1.45; lz = 0.1
    if T_WOW <= t < T_SPARK[0]: ez = 1.35; lz = 0.16; lx = 0.05*math.sin((t - T_WOW)*3.5)
    if T_SPARK[0] <= t < T_SPARK[1]:                                         # follows the spark down
        u = ss((t - T_SPARK[0])/(T_SPARK[1] - T_SPARK[0])); ez = 1.3; lz = 0.16 - 0.2*u; cross = 0.07*u
    if T_SPARK[1] <= t < T_AH: ez = 1.25; lz = -0.05; cross = 0.08
    if T_AH <= t < T_SNEEZE: ez = max(0.35, 1.25 - 0.9*ss((t - T_AH)/0.7)); lz = -0.04; cross = 0.08
    if T_SNEEZE - 0.05 <= t < T_SNEEZE + 0.35: ez = 0.06
    if T_SNEEZE + 0.35 <= t < T_END + 0.1: ez = 1.3; lz = 0.1
    if T_END + 0.1 <= t < 7.6: ez = 0.06
    if 7.6 <= t: ez = 1.2; lz = 0.04
    if t >= 8.1: ez = 1.2 - 1.15*win(t, 8.1, 8.28, 0.06, 0.06)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e_ in (eyeL, eyeR):
        sgn = -1 if e_ is eyeL else 1
        e_.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e_.children: c_.hide_render = ez <= 0.3
        e_.location.x = sgn*(0.38 - cross) + lx; e_.location.z = 1.08 + lz
    # ears
    ear = 0.1*win(t, 0, T_BOOM, 0.1, 0.05)
    if T_BOOM <= t < T_BOOM + 1.0: ear += -0.45*math.exp(-(t - T_BOOM)*4) + 0.3*math.exp(-(t - T_BOOM)*5)*math.sin((t - T_BOOM)*32)
    if T_WOW <= t < T_SPARK[0]: ear += 0.15*win(t, T_WOW, T_SPARK[0], 0.2, 0.2)
    if t >= T_SNEEZE: ear += 0.35*math.exp(-(t - T_SNEEZE)*4)*math.sin((t - T_SNEEZE)*30)
    if t >= T_END + 0.3: ear += 0.14*math.sin((t - T_END)*10)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    for o in dust:
        ph, sp = dph[o.name]; b = dust0[o.name]
        o.location = (b.x + 0.08*math.sin(t*sp + ph), b.y, b.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))
    world_tick(t)
    bpy.context.view_layer.update()
    return {"nose": scr(root.matrix_world @ Vector((0, -1.0, 0.98))), "gem": scr(root.matrix_world @ Vector((0, -0.93, 1.45))),
            "head": scr(root.matrix_world @ Vector((0, -0.3, 1.9)))}

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
tp = os.path.join(OUTDIR, f"track_{OFF}.json")
track = {}
for f in frames:
    if f < START or (f - 1) % STEP != OFF: continue
    t = (f-1)/FPS
    sc.frame_set(f); track[f] = pose(t)
    json.dump(track, open(tp, "w"))
    if os.environ.get("TRACK_ONLY"): continue
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
