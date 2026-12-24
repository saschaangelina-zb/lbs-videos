# Day 015 (bedroom world, Christmas Eve): Waiting for Santa – her cozy knit hat (day 7) drops on her head
# ("Waiting for Santa…"), she nods off -> jolts "I'm up!", nods deeper -> "Still up!!", third time she melts
# into a sleepy blob (dream bubbles above her head). While she sleeps a present drops onto the rug next to her,
# her ear twitches, sleepy smile: "Merry Christmas, Nomi."
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("bedroom")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_H0, T_H1 = 0.05, 0.4                               # hat drops onto her head
NODS = [(1.1, 2.0, 0.22), (2.55, 3.7, 0.34)]         # (start nodding, jolt awake, lean)
T_SLEEP = 4.25; T_DEEP = 5.2
BUBS = [5.1, 6.2]
T_G0, T_G1 = 6.0, 6.35                               # present drops onto the rug
GPOS = Vector((1.28, -0.75, 0.17))

# ---------- knit hat (same as day 7)
KNIT = mat("knit", (0.85, 0.12, 0.32), rough=0.9)
CREAM = mat("cream", (0.96, 0.92, 0.86), rough=0.95)
for m_, sc_, st_ in ((KNIT, 90, 0.5), (CREAM, 140, 0.7)):
    nt_ = m_.node_tree; b_ = nt_.nodes["Principled BSDF"]
    b_.inputs["Sheen Weight"].default_value = 0.6; b_.inputs["Sheen Roughness"].default_value = 0.4
    nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 6
    bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = st_
    nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])
hat = empty("hat", (0, 0, 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, segments=40, ring_count=20, location=(0, 0, 0))
d_ = bpy.context.object
for p0 in d_.data.polygons: p0.select = False
for e0 in d_.data.edges: e0.select = False
for v in d_.data.vertices: v.select = v.co.z < -0.01
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
for v in d_.data.vertices: v.co.z *= 1.15
smooth(d_, 1); d_.data.materials.append(KNIT)
bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.075, location=(0, 0, 0.02))
b_ = bpy.context.object; smooth(b_, 1); b_.data.materials.append(CREAM)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12, location=(0, 0, 0.42))
p_ = bpy.context.object; smooth(p_, 1); p_.data.materials.append(CREAM)
bpy.context.view_layer.update()
for o in (d_, b_, p_): parent_keep(o, hat)
hat.scale = (1.25, 1.25, 1.25)
hat.parent = root                                    # follows nods/squash (root sits at the origin)

# ---------- present (same build as day 13)
BOX = mat("giftbox", (0.62, 0.05, 0.12), rough=0.45)
RIB = mat("ribbon", (0.95, 0.72, 0.2), rough=0.3)
def cube(name, size, loc, m, parent, bev=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object; o.name = name; o.scale = size; o.data.materials.append(m)
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("bv", "BEVEL"); b.width = bev; b.segments = 3
    o.parent = parent; o.location = loc
    return o
gift = empty("gift", (0, 0, 9))
BW, BD, BH = 0.62, 0.46, 0.34
cube("box", (BW, BD, BH), (0, 0, 0), BOX, gift)
cube("ribV", (0.1, BD + 0.012, BH + 0.004), (0, 0, 0), RIB, gift, 0.01)
cube("ribH", (BW + 0.012, 0.1, BH + 0.004), (0, 0, 0), RIB, gift, 0.01)
cube("lid", (BW + 0.05, BD + 0.05, 0.1), (0, 0, 0.21), BOX, gift)
cube("lribV", (0.1, BD + 0.062, 0.104), (0, 0, 0.21), RIB, gift, 0.01)
cube("lribH", (BW + 0.062, 0.1, 0.104), (0, 0, 0.21), RIB, gift, 0.01)
for sg in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.08, minor_radius=0.028, location=(0, 0, 0))
    o = bpy.context.object; o.data.materials.append(RIB); smooth(o, 1)
    o.parent = gift; o.location = (sg*0.085, -0.02, 0.32); o.rotation_euler = (math.radians(70), sg*math.radians(30), 0)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=16, ring_count=8)
o = bpy.context.object; o.data.materials.append(RIB); smooth(o, 1); o.parent = gift; o.location = (0, -0.02, 0.30)
gift.rotation_euler = (0, 0, math.radians(-18))

# ---------- dream bubbles above her head (never in front of the face)
BUB = mat("bubble", (0.85, 0.78, 1.0), rough=0.15, emit=(0.8, 0.7, 1.0), emit_s=2.5)
R = random.Random(44)
bubbles = []
for k, tb in enumerate(BUBS):
    for j in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.05 + 0.025*j, subdivisions=2, location=(0, 0, -5))
        o = bpy.context.object; smooth(o, 1); o.data.materials.append(BUB)
        bubbles.append((o, tb + 0.22*j, Vector((-0.25 - 0.12*j + R.uniform(-0.05, 0.05), 0.0, 0.55))))

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]
print("GIFT SCREEN", scr(GPOS), "HEAD", scr(Vector((0, -0.1, 2.3))))

def nod_amt(t):
    v = 0.0
    for t0, tj, lean in NODS:
        if t0 <= t < tj: v = max(v, lean*ss((t - t0)/(tj - t0))**1.6)
        if tj <= t < tj + 0.25: v = max(v, lean*(1 - ss((t - tj)/0.12)))
    return v

def pose(t):
    nod = nod_amt(t)
    sleep = ss((t - T_SLEEP)/1.0)
    hz = 0.0; jolt = 0.0
    for t0, tj, lean in NODS:
        if tj <= t < tj + 0.4: hz += (0.12 + 0.3*lean)*math.sin(math.pi*(t - tj)/0.4)
        jolt = max(jolt, win(t, tj - 0.02, tj + 0.35, 0.03, 0.25))
    sq = 0.0
    if T_H1 <= t < T_H1 + 0.5: sq += 0.08*math.exp(-(t - T_H1)*8)*math.cos((t - T_H1)*20)   # hat lands
    if T_G1 <= t < T_G1 + 0.4: sq += 0.025*math.exp(-(t - T_G1)*8)*math.cos((t - T_G1)*22)  # tiny flinch in her sleep
    breathe_awake = 0.02*math.sin(t*2.4)*(1 - sleep)
    deep = ss((t - T_DEEP + 0.6)/0.8)
    breathe_sleep = 0.045*math.sin((t - T_DEEP)*2*math.pi/1.15)*deep
    melt = 0.10*sleep
    land = 0.0
    for t0, tj, lean in NODS:
        if tj + 0.4 <= t < tj + 0.65: land += 0.1*(1 - ss((t - tj - 0.4)/0.25))
    sx = 1 + melt + land + sq*0.8 + 0.5*breathe_sleep + 0.5*breathe_awake - 0.06*jolt
    sz = 1 - melt*0.9 - land - sq + breathe_sleep + breathe_awake + 0.08*jolt
    root.scale = (sx, sx, sz)
    root.location = (0, 0, hz)
    sway = 0.035*math.sin(t*1.1)*(1 - sleep)
    tilt_side = -0.16*sleep                          # rests her head towards the window side, away from the present
    root.rotation_euler = (0.32*nod + 0.06*sleep, sway + tilt_side, 0)
    plo.location = (0, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- hat (root-local): drops in, wobbles, slides a bit sideways when she sleeps
    seat = Vector((0, -0.1, 1.90))
    if t < T_H0: hat.location = (0, 0, 9); hat.rotation_euler = (0, 0, 0)
    elif t < T_H1:
        u = (t - T_H0)/(T_H1 - T_H0); hat.location = seat.lerp(Vector((0, -0.1, 5.0)), 1 - u*u); hat.rotation_euler = (0.15, 0.3*(1 - u), 0)
    else:
        u = t - T_H1
        wob = 0.12*math.exp(-u*6)*math.sin(u*20)
        jolt_w = 0.0
        for t0, tj, lean in NODS:
            if tj <= t < tj + 0.8: jolt_w += 0.14*math.exp(-(t - tj)*6)*math.sin((t - tj)*22)
        tilt = wob + jolt_w - 0.22*sleep
        hat.location = seat + Vector((0.3*tilt, 0, 0.04*math.exp(-u*9)*abs(math.cos(u*18))))
        hat.rotation_euler = (0.15, tilt, 0)
    # ---------- present
    if t < T_G0: gift.location = (GPOS.x, GPOS.y, 9)
    elif t < T_G1:
        u = (t - T_G0)/(T_G1 - T_G0); gift.location = GPOS.lerp(Vector((GPOS.x, GPOS.y, 4.5)), 1 - u*u)
    else:
        u = t - T_G1; gift.location = GPOS + Vector((0, 0, 0.12*math.exp(-u*7)*abs(math.cos(u*16))))
    bpy.context.view_layer.update()
    # ---------- eyes
    heavy = 0.55 + 0.1*math.sin(t*3.0)
    ez = heavy*(1 - min(1, nod/0.2))
    if t < 1.1: ez = 1.15 if t >= T_H1 else 1.0                   # wide awake, excited
    if T_H1 <= t < T_H1 + 0.15: ez = 0.06                          # blink as the hat lands
    if 0.8 <= t < 1.1: ez = 1.0 - 0.35*ss((t - 0.8)/0.3)
    ez = max(ez, 1.15*jolt)
    for t0, tj, lean in NODS:
        if tj + 0.35 <= t < tj + 0.8: ez = max(ez, 1.0 - 0.45*ss((t - tj - 0.35)/0.45))
    if t >= T_SLEEP: ez = max(0.0, heavy*(1 - ss((t - T_SLEEP)/0.5)))
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    look = 0.0; lz = 0.0
    if T_H1 + 0.15 <= t < 1.0: lz = 0.12                          # looks up at the hat
    for t0, tj, lean in NODS: look += 0.08*win(t, tj + 0.05, tj + 0.7, 0.08, 0.15)*(1 if tj > 3 else -1)
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.06*jolt, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + look
        e.location.z = 1.08 + lz - 0.03*(1 - jolt)*(1 - sleep)*(t > 1.1)
    # ---------- ears
    perk = 0.0
    if T_H1 <= t < T_H1 + 0.7: perk += 0.35*math.exp(-(t - T_H1)*6)*math.sin((t - T_H1)*30)
    for t0, tj, lean in NODS:
        if t >= tj: perk += 0.45*math.exp(-(t - tj)*5)*math.cos((t - tj)*22)
    droop = (-0.18*min(1, nod/0.2) - 0.08)*(t > 1.0) - 0.22*sleep
    tw = 0.2*win(t, T_G1 + 0.05, T_G1 + 0.5, 0.05, 0.1)*math.sin(t*45)     # ear twitch at the present
    tw += 0.12*win(t, 7.4, 7.7, 0.05, 0.1)*math.sin(t*45)
    earL.rotation_euler = (0, -(perk + droop), 0); earR.rotation_euler = (0, (perk + droop + tw), 0)
    # ---------- dream bubbles
    top = root.matrix_world @ Vector((-0.95, -0.1, 2.45))
    for o, tb, v in bubbles:
        if t < tb or t > tb + 1.7: o.hide_render = True; continue
        o.hide_render = False
        u = t - tb
        o.location = top + Vector((v.x*u + 0.05*math.sin(u*5), 0, v.z*u))
        k = min(1.0, u/0.25)*max(0.0, 1 - max(0.0, u - 1.2)/0.5); o.scale = (k, k, k)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"gift": scr(gift.matrix_world.translation + Vector((0, 0, 0.3))), "head": scr(root.matrix_world @ Vector((0.6, -0.1, 2.2)))}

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
