# Day 012: Cookies for Santa – a big cookie drops into Nomi's arms, "Cookies for Santa…"
# Sneaky glance, bite 1 -> "Just one bite." ; glance, bite 2 -> "…Okay, two." ;
# "Nom nom nom!" – the whole cookie vanishes, crumbs on her face, innocent eyes: "…Santa won't mind."
import bpy, bmesh, math, random, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.4                  # cookie drops into her arms
B1 = (1.45, 1.68, 1.95)                 # lift, chomp, back down
B2 = (3.35, 3.58, 3.85)
T_WOW = 4.7
NOMS = (5.1, 5.35, 5.6, 5.85)           # nom nom nom nom
T_GONE = 5.95; T_LOOK = 6.4
R = 0.40; DEP = 0.09
HOLD0 = Vector((NX, -1.17, 0.44)); MOUTHP = Vector((NX, -1.12, 0.58))

# ---------- materials
COOK = mat("cookie", (0.78, 0.48, 0.2), rough=0.75)
nt_ = COOK.node_tree; b_ = nt_.nodes["Principled BSDF"]
nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 30; nz.inputs["Detail"].default_value = 10
bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.45
nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])
CHIP = mat("chip", (0.12, 0.05, 0.03), rough=0.35)
CRUMB = mat("crumb", (0.72, 0.43, 0.18), rough=0.8)
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)

# ---------- cookie: cylinder facing the camera, chips, bite cutters
bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=R, depth=DEP, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
cookie = bpy.context.object; cookie.data.materials.append(COOK)
bv = cookie.modifiers.new("bv", "BEVEL"); bv.width = 0.025; bv.segments = 3
# lumpy edge: small random radial displacement of the rim vertices
rr_ = random.Random(12)
for v in cookie.data.vertices:
    a = math.atan2(v.co.y, v.co.x); k = 1 + 0.03*math.sin(a*7 + 1.3) + 0.02*math.sin(a*13)
    v.co.x *= k; v.co.y *= k
cutters = []
for bi, ang in enumerate((math.radians(112), math.radians(62))):
    for off in (-0.28, 0.0, 0.28):
        a = ang + off
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12 + 0.02*(off == 0), segments=24, ring_count=12)
        c = bpy.context.object; c.hide_render = True; c.display_type = "WIRE"
        c.parent = cookie; c.location = ((R - 0.0)*math.cos(a), (R - 0.0)*math.sin(a), 0)
        c["far"] = list(c.location); c["bite"] = bi
        md = cookie.modifiers.new(f"b{bi}{off}", "BOOLEAN"); md.object = c; md.operation = "DIFFERENCE"; md.solver = "EXACT"
        cutters.append(c)
try:
    bpy.context.view_layer.objects.active = cookie; bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
except Exception as ex: print("autosmooth", ex)
chips = []
for (x, y) in ((-0.15, 0.05), (0.12, 0.1), (0.0, -0.13), (-0.2, -0.16), (0.2, -0.12), (0.03, 0.2), (-0.07, -0.25), (0.25, 0.02)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.04, segments=16, ring_count=8)
    o = bpy.context.object; o.scale = (1, 1, 0.55); smooth(o, 1); o.data.materials.append(CHIP)
    o.parent = cookie; o.location = (x, y, DEP/2 + 0.004); chips.append(o)
def far(c): return Vector(c["far"]) * 2.6
for c in cutters: c.location = far(c)

# crumbs stuck on her face (shown after the nom nom)
crumbs = []
rc = random.Random(5)
for (x, z) in ((-0.18, 0.74), (0.14, 0.7), (0.24, 0.82), (-0.08, 0.66), (0.02, 0.73), (-0.27, 0.8), (0.1, 0.62)):
    zn = (z - 1.0)/0.92; xn = x/1.08
    yy = -math.sqrt(max(0.0, 1 - xn*xn - zn*zn))*(0.95 + 0.08*max(0, -zn))*1.075
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rc.uniform(0.018, 0.03), subdivisions=2, location=(x, yy, z))
    o = bpy.context.object; o.data.materials.append(CRUMB); o.hide_render = True; crumbs.append(o)
bpy.context.view_layer.update()
for o in crumbs: parent_keep(o, root)
# open mouth (chomp) + the smile
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

# arms on their own pivots (from day 006/010/011)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
rnd = random.Random(12)
dust0 = {o.name: o.location.copy() for o in dust}
dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
cam_ = sc.camera
p2 = world_to_camera_view(sc, cam_, Vector((0, -0.95, 0.80))); print("MOUTH SCREEN", p2.x*1080, (1 - p2.y)*1920)
p2 = world_to_camera_view(sc, cam_, HOLD0); print("HOLD SCREEN", p2.x*1080, (1 - p2.y)*1920)

def lift(t, b):
    l, c, d = b
    if l <= t < c: return ss((t - l)/(c - l - 0.03))
    if c <= t < d: return 1 - ss((t - c - 0.05)/(d - c - 0.05))
    return 0.0

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; turn = 0.0
    # ---------- cookie drop + catch
    if T_D1 <= t < T_D1 + 0.5: sq += 0.07*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    # chomps: lean in + squash
    lf = max(lift(t, B1), lift(t, B2), win(t, NOMS[0] - 0.25, T_GONE + 0.05, 0.2, 0.1))
    lean = 0.10*lf
    chomp = 0.0
    for tc in (B1[1], B2[1]) + NOMS:
        if tc <= t < tc + 0.18: chomp = max(chomp, math.sin(math.pi*(t - tc)/0.18))
    sq += 0.06*chomp
    # chewing (happy little bounce)
    chew = max(win(t, B1[2], 2.9, 0.1, 0.2), win(t, B2[2], 4.6, 0.1, 0.2), win(t, T_GONE, 6.9, 0.05, 0.2))
    sq += 0.035*chew*math.sin(t*28)
    puff = 0.07*win(t, NOMS[1], 7.0, 0.3, 0.4)                       # cheeks full of cookie
    sway = 0.06*math.sin((t - 7.0)*4.5)*win(t, 7.0, DUR + 1, 0.3, 0.1)
    if B1[2] <= t < 2.9 or B2[2] <= t < 4.6: sway += 0.04*math.sin(t*9)
    # sneaky glance: tiny turn left/right
    turn = 0.12*(win(t, 0.95, 1.2, 0.08, 0.08) - win(t, 1.2, 1.42, 0.08, 0.08)) \
         + 0.12*(win(t, 2.95, 3.12, 0.06, 0.06) - win(t, 3.12, 3.3, 0.06, 0.06))
    if T_WOW <= t < T_WOW + 0.35: hz = 0.18*math.sin(math.pi*(t - T_WOW)/0.35)       # excited mini hop
    if T_WOW + 0.35 <= t < T_WOW + 0.6: sq += 0.08*(1 - ss((t - T_WOW - 0.35)/0.25))
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe + puff; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, turn)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- cookie
    hold = Vector((NX, HOLD0.y, hz + HOLD0.z*sz))
    if t < T_D0: p = Vector((NX, -1.15, 9)); s_ = 1
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = hold.lerp(Vector((NX, -1.15, 3.2)), 1 - u*u); s_ = 1
    else:
        u = t - T_D1; p = hold.copy(); p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
        p = p.lerp(Vector((NX, MOUTHP.y, hz + MOUTHP.z*sz)), lf)
    rotx = math.radians(90) + 0.25*lf + 0.05*math.sin(t*2)
    rotz = 0.08*math.sin(t*1.7)
    if T_D1 <= t < T_D1 + 0.5: rotz += 0.15*math.exp(-(t - T_D1)*7)*math.sin((t - T_D1)*24)
    s_ = 1.0
    steps = (0.72, 0.5, 0.27, 0.0)
    for k, tn in enumerate(NOMS):
        if t >= tn + 0.08: s_ = steps[k]
        elif t >= tn: s_ = (steps[k - 1] if k else 1.0) + (steps[k] - (steps[k - 1] if k else 1.0))*(t - tn)/0.08
    cookie.location = p; cookie.rotation_euler = (rotx, 0, rotz)
    cookie.scale = (max(s_, 1e-3),)*3; cookie.hide_render = s_ < 0.02
    for c in cutters:
        on = (c["bite"] == 0 and t >= B1[1]) or (c["bite"] == 1 and t >= B2[1])
        c.location = Vector(c["far"]) if on else far(c)
    for o in chips: o.hide_render = cookie.hide_render
    # mouth: open while chomping
    op = 0.0
    for l, c_, d in (B1, B2):
        if l + 0.05 <= t < c_ + 0.05: op = 1
    for tn in NOMS:
        if tn - 0.1 <= t < tn + 0.02: op = 1
    if t < T_D1 + 0.25 and t >= T_D1 - 0.05: op = 1                       # "oh!" when it lands
    mo.hide_render = op < 0.5; smile.hide_render = op >= 0.5
    for o in crumbs: o.hide_render = t < NOMS[2] + 0.05
    # ---------- arms
    r_ = 0.3
    if t < T_D1: r_ = 0.3 + 0.5*win(t, 0.0, T_D1 + 0.1, 0.1, 0.15)
    r_ += 0.35*lf
    if T_WOW <= t < NOMS[0] - 0.25: r_ = 0.7 + 0.2*math.sin((t - T_WOW)*25)
    if t >= T_GONE: r_ = 0.25*ss((t - T_GONE)/0.2) + 0.1
    if t >= 7.0: r_ = 0.35 + 0.15*math.sin((t - 7.0)*9)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.06
    if t < T_D1: ez = 1.0; lz = 0.1 - 0.16*ss(t/T_D1)
    if T_D1 <= t < 0.95: ez = 1.25; lz = -0.08                            # big eyes at the cookie
    if 0.95 <= t < 1.42: ez = 0.75; lz = 0.0; lx = -0.09*win(t, 0.95, 1.2, 0.06, 0.06) + 0.09*win(t, 1.2, 1.42, 0.06, 0.06)
    if B1[0] + 0.1 <= t < 2.9: ez = 0.06                                  # happy closed eyes
    if 2.9 <= t < 3.35: ez = 0.75; lz = 0.0; lx = -0.09*win(t, 2.95, 3.12, 0.05, 0.05) + 0.09*win(t, 3.12, 3.3, 0.05, 0.05)
    if B2[0] + 0.1 <= t < 4.6: ez = 0.06
    if 4.6 <= t < NOMS[0] - 0.2: ez = 1.3; lz = -0.08                     # WOW
    if NOMS[0] - 0.2 <= t < 6.9: ez = 0.06
    if 6.9 <= t: ez = 1.2; lz = 0.02; lx = 0.0                            # innocent look at the camera
    if t >= 7.45: ez = 1.2 - 1.15*win(t, 7.45, 7.63, 0.06, 0.06)
    if t >= 8.05: ez = 1.2 - 1.15*win(t, 8.05, 8.23, 0.06, 0.06)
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
    ear += 0.15*chew*math.sin(t*14)
    if T_WOW <= t < NOMS[0]: ear += 0.3*math.exp(-(t - T_WOW)*4)*math.sin((t - T_WOW)*30)
    if T_LOOK <= t: ear += 0.35*win(t, T_LOOK, 7.2, 0.2, 0.25)                 # ears a bit down: guilty
    if t >= 7.2: ear += 0.1*math.sin((t - 7.2)*10)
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
