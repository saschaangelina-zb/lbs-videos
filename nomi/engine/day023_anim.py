# Day 023 (bedroom world, New Year's Day): Nomi's New Year's resolution – an alarm clock RINGS on the rug, the sleepy
# blob jolts awake ("*RIIING!*"), determined hop "New year, new Nomi!", "Morning workout!" – tries to touch her toes
# twice ("Almost…", "…Too round."), sighs, melts back into a sleepy blob: "New Nomi starts… tomorrow." (z's)
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("bedroom")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_RING0, T_RING1 = 0.0, 1.0          # clock rings
T_WAKE = 0.3                         # jolts awake
T_HOP = 1.35                         # determined hop
TRIES = [(2.55, 3.05, 3.75, 0.48), (3.95, 4.45, 5.15, 0.66)]   # (start lean, reach, release, amount)
T_MELT = 5.6; T_SLEEP = 6.3
CPOS = Vector((1.42, -0.85, 0.0))

# ---------- alarm clock (own simple shapes)
RED = mat("clockred", (0.86, 0.28, 0.42), rough=0.35)
FACE = mat("clockface", (0.97, 0.95, 0.9), rough=0.5)
DARK = mat("clockhand", (0.18, 0.1, 0.3), rough=0.5)
GOLD = mat("clockbell", (0.95, 0.75, 0.3), rough=0.3)
clock = empty("clock", (CPOS.x, CPOS.y, 0))
def add_obj(o, m, loc, rot=(0, 0, 0)):
    o.data.materials.append(m); o.parent = clock; o.location = loc; o.rotation_euler = rot; smooth(o, 1); return o
bpy.ops.mesh.primitive_cylinder_add(radius=0.26, depth=0.16, vertices=48)
add_obj(bpy.context.object, RED, (0, 0, 0.38), (math.radians(90), 0, 0))
bpy.ops.mesh.primitive_cylinder_add(radius=0.215, depth=0.02, vertices=48)
add_obj(bpy.context.object, FACE, (0, -0.085, 0.38), (math.radians(90), 0, 0))
for L_, ang in ((0.15, 0.0), (0.11, 2.1)):           # hands
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object; o.scale = (0.025, 0.01, L_); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(DARK); o.parent = clock
    o.rotation_euler = (0, ang, 0); o.location = (math.sin(ang)*L_/2, -0.1, 0.38 + math.cos(ang)*L_/2)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.025, segments=16, ring_count=8)
add_obj(bpy.context.object, DARK, (0, -0.105, 0.38))
for sg in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, segments=24, ring_count=12)
    o = add_obj(bpy.context.object, GOLD, (sg*0.16, 0, 0.66)); o.scale = (1, 1, 0.75)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.16, vertices=12)
    add_obj(bpy.context.object, DARK, (sg*0.15, 0, 0.1), (0, sg*math.radians(25), 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, segments=12, ring_count=8)
add_obj(bpy.context.object, DARK, (0, 0, 0.7))
clock.rotation_euler = (0, 0, math.radians(-20)); clock.scale = (1.3, 1.3, 1.3)

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def lean_amt(t):
    v = 0.0
    for t0, tm, tr, amt in TRIES:
        if t0 <= t < tm: v = amt*ss((t - t0)/(tm - t0))
        elif tm <= t < tr: v = amt + 0.03*math.sin((t - tm)*9)
        elif tr <= t < tr + 0.35: v = amt*(1 - ss((t - tr)/0.35))
    return v

def pose(t):
    lean = lean_amt(t)
    asleep0 = 1 - ss((t - T_WAKE)/0.15)                 # sleepy blob at the start
    melt_end = ss((t - T_MELT)/0.9)
    blob = max(asleep0, melt_end)
    strain = 0.0
    for t0, tm, tr, amt in TRIES: strain = max(strain, win(t, tm - 0.1, tr, 0.15, 0.1)*amt*2)
    trem = 0.012*strain*math.sin(t*70)
    hz = 0.0; sq = 0.0
    if T_WAKE <= t < T_WAKE + 0.45: hz += 0.42*math.sin(math.pi*(t - T_WAKE)/0.45)       # startled jolt
    if T_WAKE + 0.45 <= t < T_WAKE + 0.8: sq += 0.14*math.exp(-(t - T_WAKE - 0.45)*8)*math.cos((t - T_WAKE - 0.45)*20)
    sq += 0.1*win(t, T_HOP - 0.3, T_HOP + 0.02, 0.2, 0.05)                              # crouch before the hop
    if T_HOP <= t < T_HOP + 0.5: hz += 0.5*math.sin(math.pi*(t - T_HOP)/0.5)
    if T_HOP + 0.5 <= t < T_HOP + 0.85: sq += 0.12*math.exp(-(t - T_HOP - 0.5)*8)*math.cos((t - T_HOP - 0.5)*20)
    for t0, tm, tr, amt in TRIES:
        if tr + 0.3 <= t < tr + 0.6: sq += 0.07*math.sin(math.pi*(t - tr - 0.3)/0.3)
    sigh = win(t, 5.25, 5.75, 0.2, 0.2)                                                   # big sigh (puff + drop)
    breathe = 0.02*math.sin(t*2.6)*(1 - blob)
    deep = ss((t - T_SLEEP + 0.4)/0.6) + asleep0
    bsl = 0.045*math.sin(t*2*math.pi/1.15)*deep
    melt = 0.11*blob
    sx = 1 + melt + sq + 0.5*bsl + 0.5*breathe + 0.04*sigh
    sz = 1 - melt*0.9 - sq + bsl + breathe + 0.05*sigh
    root.scale = (sx, sx, sz)
    root.location = (0, 0, hz)
    tilt = -0.14*blob
    root.rotation_euler = (lean + 0.05*blob, tilt + trem, 0)
    plo.location = (0, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- clock: shakes while ringing, tiny hop
    ring = T_RING0 <= t < T_RING1
    if ring:
        clock.rotation_euler = (0, 0.12*math.sin(t*95), math.radians(-20) + 0.05*math.sin(t*60))
        clock.location = (CPOS.x, CPOS.y, 0.03*abs(math.sin(t*48)))
    else:
        u = t - T_RING1
        clock.rotation_euler = (0, 0.12*math.exp(-u*8)*math.sin(t*95), math.radians(-20)); clock.location = CPOS
    bpy.context.view_layer.update()
    # ---------- eyes
    ez = 1.0; lookx = 0.0; lookz = 0.0
    if t < T_WAKE: ez = 0.06
    elif t < T_WAKE + 0.6: ez = 1.25; lookx = 0.07*ss((t - T_WAKE)/0.1)                  # wide, looks at the clock
    elif t < 1.1: ez = 1.2; lookx = 0.07*(1 - ss((t - T_WAKE - 0.6)/0.2))
    elif t < 2.45: ez = 1.1 - 0.25*win(t, 1.1, 1.3, 0.05, 0.05)                           # determined
    for i, (t0, tm, tr, amt) in enumerate(TRIES):
        if t0 <= t < tr + 0.2:
            if i == 0: lookz = -0.05*win(t, t0, tr + 0.2, 0.2, 0.2)
            else: ez = 1 - 0.95*win(t, tm - 0.2, tr + 0.1, 0.15, 0.15)
    if 5.25 <= t < T_MELT: ez = 0.6                                                      # half-lidded sigh
    if t >= T_MELT: ez = 0.6*(1 - ss((t - T_MELT)/0.7))
    if 2.2 <= t < 2.35: ez = 0.06                                                        # blink
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.05*(ez > 1.15), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lookx
        e.location.z = 1.08 + lookz
    # ---------- ears
    perk = 0.0
    if t >= T_WAKE: perk += 0.5*math.exp(-(t - T_WAKE)*4)*math.cos((t - T_WAKE)*24)
    if t >= T_HOP: perk += 0.3*math.exp(-(t - T_HOP)*5)*math.cos((t - T_HOP)*20)
    flop = -0.25*lean/0.66
    droop = -0.25*blob - 0.1*sigh
    earL.rotation_euler = (0, -(perk + flop + droop), 0); earR.rotation_euler = (0, (perk + flop + droop), 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"clock": scr(clock.matrix_world @ Vector((0, 0, 0.7))), "head": scr(root.matrix_world @ Vector((0.6, -0.1, 2.2)))}

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
track = {}
os.makedirs(OUTDIR, exist_ok=True)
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
