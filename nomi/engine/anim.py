import bpy, math, random, sys, os
from mathutils import Vector

# Build the scene from the approved concept (everything before the render call)
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "concept.py")).read()
src = src.split("sc.render.filepath = OUT")[0]
src = src.replace('ps = e.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system.settings', 'raise RuntimeError("no fur in animation")')
exec(src)
# plush look for the ears without hair: sheen + fine noise bump
for mname in ("fur", "ear"):
    m = bpy.data.materials.get(mname)
    if not m: continue
    nt_ = m.node_tree; b = nt_.nodes["Principled BSDF"]
    b.inputs["Sheen Weight"].default_value = 0.5; b.inputs["Sheen Roughness"].default_value = 0.3
    b.inputs["Base Color"].default_value = (0.66, 0.52, 1.0, 1)
    nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 180; nz.inputs["Detail"].default_value = 8
    bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35
    nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b.inputs["Normal"])

FPS = 24; DUR = 10.0; NF = int(FPS*DUR)
RES = os.environ.get("RES", "540x960").split("x")
SAMPLES = int(os.environ.get("SAMPLES", "12"))
FRAMES = os.environ.get("FRAMES")   # e.g. "1,60,120" for previews
OUTDIR = os.environ.get("OUTDIR", os.path.join(HERE, "frames"))
os.makedirs(OUTDIR, exist_ok=True)
sc.render.resolution_x, sc.render.resolution_y = int(RES[0]), int(RES[1])
sc.cycles.samples = SAMPLES
sc.render.use_persistent_data = True
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF

def ss(x): x = min(max(x, 0.0), 1.0); return x*x*(3-2*x)
def win(t, a, b, fi=0.2, fo=0.2): return min(ss((t-a)/fi), 1-ss((t-(b-fo))/fo)) if a <= t < b else 0.0

def empty(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc; sc.collection.objects.link(e)
    if parent: e.parent = parent; e.location = Vector(loc) - parent.location
    return e

def parent_keep(o, p):
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw

root = empty("nomi", (0, 0, 0))
eyeL = empty("eyeL", (-0.38, -0.85, 1.08)); eyeR = empty("eyeR", (0.38, -0.85, 1.08))
earL = empty("earL", (-0.55, 0.0, 1.55)); earR = empty("earR", (0.55, 0.0, 1.55))
bpy.context.view_layer.update()
for e in (eyeL, eyeR, earL, earR): parent_keep(e, root)
bpy.context.view_layer.update()
# closed-eye arcs (cute sleepy lines), shown while the eyes are shut
LID = mat("lid", (0.12, 0.05, 0.22), rough=0.4)
lids = []
for sx in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.026, location=(sx*0.38, -1.03, 1.06), rotation=(math.radians(90), 0, 0))
    a_ = bpy.context.object
    for p_ in a_.data.polygons: p_.select = False
    for e_ in a_.data.edges: e_.select = False
    for v in a_.data.vertices:
        v.select = v.co.y > 0.02
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    a_.data.materials.append(LID); lids.append(a_)
bpy.context.view_layer.update()
for a_ in lids: parent_keep(a_, root)

skip = {"floor"}
for o in list(sc.objects):
    if o.type != "MESH": continue
    mn = o.data.materials[0].name if o.data.materials else ""
    if mn in skip: continue
    if mn.startswith("dust"):
        r = math.hypot(o.location.x, o.location.y - 0.4)
        if r > 1.3: continue          # floating stardust stays in the world
        bpy.data.objects.remove(o, do_unlink=True); continue   # no stars stuck on Nomi (Sascha 2026-12-23)
    if mn in ("eye", "iris", "hl"):
        parent_keep(o, eyeL if o.location.x < 0 else eyeR)
    elif mn in ("ear", "earin"):
        parent_keep(o, earL if o.location.x < 0 else earR)
    else:
        parent_keep(o, root)

# glowing spark (the "birth")
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(0, 0, 5))
spark = bpy.context.object
SPK = mat("spark", (1, 1, 1), emit=(0.75, 0.7, 1.0), emit_s=40); spark.data.materials.append(SPK)
sp_light = bpy.data.lights.new("sparkl", "POINT"); sp_light.energy = 0; sp_light.color = (0.8, 0.7, 1.0)
spl = bpy.data.objects.new("sparkl", sp_light); sc.collection.objects.link(spl)

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

T_LAND, T_POP, T_OPEN, T_HOP, T_HI = 2.2, 3.0, 5.0, 6.6, 7.4

def pose(t):
    # spark falls with a gentle zig-zag, then swells and pops into Nomi
    if t < T_POP:
        p = ss(t/T_LAND)
        z = 4.6 - 3.6*p; x = 0.5*math.sin(t*2.2)*(1-p)
        s = 1.0 + 6.5*ss((t-T_LAND)/(T_POP-T_LAND))
        spark.location = (x, -0.2, z); spark.scale = (s, s, s); spark.hide_render = False
        spl.location = spark.location; sp_light.energy = 80 + 900*ss((t-T_LAND)/(T_POP-T_LAND))
    else:
        spark.hide_render = True; sp_light.energy = max(0.0, 1200*(1 - (t-T_POP)/0.5))
        spl.location = (0, -1.2, 1.0)
    # Nomi scale: pops in with overshoot, then a happy hop later
    if t < T_POP: k = 0.0
    else:
        u = t - T_POP; k = 1 - math.exp(-u*7)*math.cos(u*16)
    hop = win(t, T_HOP, T_HOP+0.7, 0.01, 0.01)
    hz = 0.55*math.sin(math.pi*min(1, max(0, (t-T_HOP)/0.6))) if T_HOP <= t < T_HOP+0.6 else 0.0
    squash = 0.0
    if T_HOP-0.15 <= t < T_HOP: squash = ss((t-(T_HOP-0.15))/0.15)*0.12
    if T_HOP+0.6 <= t < T_HOP+0.85: squash = (1-ss((t-T_HOP-0.6)/0.25))*0.14
    breathe = 0.02*math.sin(t*2.4)
    sx = k*(1 + squash + breathe*0.5); sz = k*(1 - squash + breathe)
    root.scale = (max(sx, 1e-4), max(sx, 1e-4), max(sz, 1e-4))
    root.location = (0, 0, hz)
    root.rotation_euler = (0, 0.05*math.sin(t*1.3)*ss((t-T_POP)/1), 0)
    # eyes: closed until T_OPEN (with a sleepy flutter), blink later, look left/right
    op = ss((t-T_OPEN)/0.18)
    if T_OPEN-0.9 <= t < T_OPEN-0.6: op = 0.25*win(t, T_OPEN-0.9, T_OPEN-0.6, 0.08, 0.08)
    blink = 1 - 0.95*max(win(t, 6.1, 6.28, 0.06, 0.06), win(t, 8.9, 9.08, 0.06, 0.06))
    ez = max(0.06, op*blink)
    look = 0.0
    if t >= T_OPEN+0.3: look = -0.09*win(t, T_OPEN+0.3, T_OPEN+0.9, 0.12, 0.12) + 0.09*win(t, T_OPEN+0.9, T_OPEN+1.5, 0.12, 0.12)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        e.scale = (1, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        base = -0.38 if e is eyeL else 0.38
        e.location.x = base + look
    # ears: twitch while asleep, wiggle when happy
    tw = 0.0
    if T_POP+0.6 <= t < T_OPEN: tw = 0.15*win(t, 3.9, 4.25, 0.05, 0.1)*math.sin(t*40)
    wg = 0.18*math.sin(t*14)*win(t, T_HI, T_HI+1.2, 0.1, 0.3)
    earL.rotation_euler = (0, -(tw + wg), 0); earR.rotation_euler = (0, (tw*0.4 + wg), 0)
    # stardust drifts
    for o in dust:
        ph, sp = dph[o.name]; b = dust0[o.name]
        o.location = (b.x + 0.08*math.sin(t*sp + ph), b.y, b.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
for f in frames:
    t = (f-1)/FPS
    sc.frame_set(f); pose(t)
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
