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

NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.4                  # lemon slice drops into her arms
BITE1 = (0.85, 1.12); SOUR1 = (1.15, 2.55)
T_LOOK = 2.65                           # suspicious look at the slice: "…Not a crystal."
T_AGAIN = 3.75                          # "…One more bite."
BITE2 = (4.45, 4.72); SOUR2 = (4.75, 6.25)
T_END = 6.35                            # melts happy: "…I love it!"
LS = 1.35
HOLD0 = Vector((NX, -1.50, 0.30)); BITEP = Vector((NX, -1.30, 0.50))

# ---------- materials (own simple shapes)
RIND = mat("rind", (0.95, 0.62, 0.01), rough=0.35, coat=0.3)
PITH = mat("pith", (1.0, 0.95, 0.75), rough=0.6)
FLESH = mat("flesh", (1.0, 0.72, 0.04), rough=0.12, sss=0.2, sss_col=(1.0, 0.7, 0.1), emit=(1.0, 0.65, 0.05), emit_s=0.15)
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)

R = 0.30; NSEG = 8
def wedge_mesh(a0, a1, depth=0.088, ri=0.03, ro=0.245, n=10):
    bm = bmesh.new(); vs = []
    am = (a0 + a1)/2
    pts = [(ri*math.cos(am), ri*math.sin(am))] + [(ro*math.cos(a0 + (a1 - a0)*k/n), ro*math.sin(a0 + (a1 - a0)*k/n)) for k in range(n + 1)]
    front = [bm.verts.new((x, -depth/2, z)) for x, z in pts]
    back = [bm.verts.new((x, depth/2, z)) for x, z in pts]
    bm.faces.new(front[::-1]); bm.faces.new(back)
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("wedge"); bm.to_mesh(me); bm.free()
    return me

def make_slice(name, bites):
    """Lemon slice facing the camera (disk in the XZ plane). bites = list of (angle, radius) cut spheres on the rim."""
    grp = empty(name, (0, 0, 0))
    parts = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R, depth=0.065, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.data.materials.append(RIND)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.018; bv.segments = 3; parts.append(o)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=R - 0.028, depth=0.072, rotation=(math.radians(90), 0, 0))
    o = bpy.context.object; o.data.materials.append(PITH); parts.append(o)
    gap = 0.07
    for k in range(NSEG):
        a0 = 2*math.pi*k/NSEG + gap/2; a1 = 2*math.pi*(k + 1)/NSEG - gap/2
        me = wedge_mesh(a0, a1); o = bpy.data.objects.new("wedge", me); sc.collection.objects.link(o)
        o.data.materials.append(FLESH)
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.012; bv.segments = 2; bv.limit_method = "ANGLE"
        parts.append(o)
    cut = []
    for (a, r) in bites:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=24, ring_count=12, location=(R*math.cos(a), 0, R*math.sin(a)))
        c = bpy.context.object; c.scale = (1, 2.5, 1); cut.append(c)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in parts:
        for c in cut:
            md = o.modifiers.new("cut", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.clear(); o.data = me
        o.parent = grp
        for p_ in me.polygons: p_.use_smooth = True
    for c in cut: bpy.data.objects.remove(c, do_unlink=True)
    return grp

top = math.pi/2
lemon = empty("lemon", (0, 0, 9)); lemon.scale = (LS, LS, LS)
S0 = make_slice("slice0", [])
S1 = make_slice("slice1", [(top - 0.28, 0.085), (top, 0.1), (top + 0.28, 0.085)])
S2 = make_slice("slice2", [(top - 0.28, 0.085), (top, 0.1), (top + 0.28, 0.085), (top - 0.62, 0.09), (top - 0.9, 0.08), (top + 0.62, 0.09), (top + 0.9, 0.08)])
SL = [S0, S1, S2]
for g in SL: g.parent = lemon; g.location = (0, 0, 0)
def show_slice(i):
    for k, g in enumerate(SL):
        for c in g.children: c.hide_render = (k != i)

# open mouth + smile
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

# arms on their own pivots (from day 006/010/011/012/013/014)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

# sour tint: slight yellow-green emission on body + ears (temporary, like the blush on day 8)
TINT = []
for mn in ("body", "ear"):
    b_ = bpy.data.materials[mn].node_tree.nodes["Principled BSDF"]
    b_.inputs["Emission Color"].default_value = (0.45, 0.85, 0.05, 1); TINT.append(b_)

# squeezed "> <" eyes for SOUR (own capsules, LID material)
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
for nm, P in (("HOLD", HOLD0), ("BITE", BITEP)): print(nm, "SCREEN", scr(P))

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; sway = 0.0; shiver = 0.0
    if T_D1 <= t < T_D1 + 0.5: sq += 0.07*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    b1 = win(t, BITE1[0] - 0.15, BITE1[1] + 0.1, 0.15, 0.1); b2 = win(t, BITE2[0] - 0.15, BITE2[1] + 0.1, 0.15, 0.1)
    bite = max(b1, b2)
    s1 = win(t, SOUR1[0], SOUR1[1], 0.06, 0.35); s2 = win(t, SOUR2[0], SOUR2[1], 0.06, 0.4)
    sour = max(s1, 1.25*s2)
    # SOUR: scrunch (narrower + shorter), shiver, (big one: jitter hops)
    scr_ = 0.10*sour
    shiver = 0.03*math.sin(t*90)*min(1, sour)
    if s2 > 0: hz = 0.10*abs(math.sin((t - SOUR2[0])*11))*s2
    if T_LOOK <= t < T_AGAIN: lean = 0.05*ss((t - T_LOOK)/0.3); sway = 0.08*ss((t - T_LOOK)/0.3)   # tilted suspicious look
    if T_AGAIN <= t < BITE2[0]: sway = 0.08*(1 - ss((t - T_AGAIN)/0.3)) - 0.05*math.sin((t - T_AGAIN)*5)*ss((t - T_AGAIN)/0.3)
    if T_END + 0.25 <= t: sway += 0.06*math.sin((t - T_END - 0.25)*4.2)*ss((t - T_END - 0.25)/0.3)   # happy sway
    lean += -0.06*bite
    breathe = 0.02*math.sin(t*2.6)
    melt = 0.06*ss((t - T_END)/0.4) if t >= T_END else 0.0
    sx = 1 + sq*0.8 + 0.5*breathe - 0.5*scr_ + melt; sz = 1 - sq + breathe - scr_ - 0.7*melt
    root.scale = (sx, sx, sz); root.location = (NX + shiver, 0, hz)
    root.rotation_euler = (lean, sway + 0.5*shiver, 0)
    plo.location = (NX + shiver, -0.2, hz + 0.1 + 0.85*sz)
    for b_ in TINT: b_.inputs["Emission Strength"].default_value = 0.16*min(1.0, sour)
    # ---------- lemon slice
    hold = Vector((NX, HOLD0.y, hz + HOLD0.z*sz))
    bp_ = Vector((NX, BITEP.y, hz + BITEP.z*sz))
    if t < T_D0: p = Vector((NX, -1.45, 9))
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = hold.lerp(Vector((NX, -1.45, 4.2)), 1 - u*u)
    else:
        u = t - T_D1; p = hold.copy(); p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
        p = p.lerp(bp_, bite)
        if sour > 0: p = p.lerp(Vector((NX, -1.62, hz + 0.18)), 0.6*min(1, sour)); p.x += 0.02*math.sin(t*70)*min(1, sour)
        if T_LOOK <= t < T_AGAIN: p.z += 0.10*ss((t - T_LOOK)/0.3)*(1 - ss((t - T_AGAIN + 0.3)/0.3))   # holds it up to inspect
    rz = 0.05*math.sin(t*1.7)
    if T_D1 <= t < T_D1 + 0.5: rz += 0.15*math.exp(-(t - T_D1)*7)*math.sin((t - T_D1)*24)
    ry = 0.0
    if T_LOOK <= t < T_AGAIN: ry = 0.25*math.sin((t - T_LOOK)*3.0)*ss((t - T_LOOK)/0.3)                 # turns it in her hands
    lemon.location = p; lemon.rotation_euler = (-0.25*bite, ry, rz)
    show_slice(2 if t >= BITE2[1] - 0.05 else (1 if t >= BITE1[1] - 0.05 else 0))
    # ---------- mouth
    op = (T_D1 - 0.05 <= t < T_D1 + 0.4) or (BITE1[0] - 0.1 <= t < BITE1[1] - 0.04) or (BITE2[0] - 0.1 <= t < BITE2[1] - 0.04) \
         or (T_AGAIN - 0.05 <= t < T_AGAIN + 0.15)
    pucker = sour > 0.3
    mo.hide_render = not (op or pucker); smile.hide_render = op or pucker or (T_LOOK + 0.2 <= t < T_AGAIN)
    mo.scale = (0.42, 0.3, 0.42) if (pucker and not op) else (1.0, 0.3, 0.9)
    # ---------- arms (hold the slice; stretch it away while sour)
    r_ = 0.32 + 0.45*win(t, 0.0, T_D1 + 0.1, 0.1, 0.15) if t < T_D1 else 0.32
    r_ += 0.35*bite + 0.25*min(1, sour)
    if T_END + 0.25 <= t: r_ = 0.32 + 0.05*math.sin((t - T_END)*6)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_ - 0.03*bite), -0.35 - 0.06*r_ - 0.2*bite, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.06
    if t < T_D1: lz = 0.1 - 0.16*ss(t/T_D1)
    if T_D1 <= t < BITE1[0] - 0.1: ez = 1.3; lz = -0.1                    # sparkly: a crystal!
    if BITE1[0] - 0.1 <= t < BITE1[1]: ez = 0.06                          # chomp
    if SOUR1[0] <= t < SOUR1[1] - 0.15: ez = 0.06                         # squeezed: SOUR
    if SOUR1[1] - 0.15 <= t < T_LOOK: ez = 1.3; lz = 0.0                  # stunned
    if T_LOOK <= t < T_AGAIN: ez = 0.55; lz = -0.12; lx = 0.03*math.sin((t - T_LOOK)*3)   # suspicious squint at it
    if T_AGAIN <= t < T_AGAIN + 0.5: ez = 1.0; lz = 0.02; lx = 0.0         # looks at the viewer
    if T_AGAIN + 0.5 <= t < BITE2[0] - 0.1: ez = 1.2; lz = -0.1            # tempted
    if BITE2[0] - 0.1 <= t < BITE2[1]: ez = 0.06
    if SOUR2[0] <= t < SOUR2[1] - 0.1: ez = 0.06
    if SOUR2[1] - 0.1 <= t < T_END + 0.15: ez = 1.35; lz = 0.0
    if T_END + 0.15 <= t < 7.6: ez = 0.06                                 # happy closed eyes
    if 7.6 <= t: ez = 1.2; lz = 0.02
    if t >= 8.05: ez = 1.2 - 1.15*win(t, 8.05, 8.23, 0.06, 0.06)
    ez = max(0.06, ez)
    sq_on = ez <= 0.3 and sour > 0.25
    for a_ in lids: a_.hide_render = ez > 0.3 or sq_on
    for o in squeeze: o.hide_render = not sq_on
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears: shoot up + tremble on SOUR, BOING on the big one
    ear = 0.0
    if T_D1 <= t < T_D1 + 0.6: ear += 0.35*math.exp(-(t - T_D1)*6)*math.sin((t - T_D1)*30)
    ear += -0.35*min(1, sour) + 0.12*math.sin(t*60)*min(1, sour)
    if SOUR2[0] <= t < SOUR2[0] + 0.8: ear += 0.5*math.exp(-(t - SOUR2[0])*5)*math.sin((t - SOUR2[0])*34)
    if t >= T_END + 0.3: ear += 0.1*math.sin((t - T_END)*8)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"lemon": scr(lemon.matrix_world.translation), "mouth": scr(root.matrix_world @ Vector((0, -0.97, 0.82))),
            "head": scr(root.matrix_world @ Vector((0, -0.3, 1.9)))}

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
