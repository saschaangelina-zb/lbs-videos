# Day 017 (crystal world): "How Nomi came to our world – Part 1". Nomi at home in the glowing crystal cave with
# the other Nomis. A crystal drops into her arms – crunch, crunch, CRUNCH (gone) – her teal diamond GLOWS up
# (happy hop). Then a bright light falls slowly from the cave ceiling; she follows it with big eyes, ears up:
# "…What's THAT?!" – leans toward it. "To be continued…"
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("crystal")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_D0, T_D1 = 0.05, 0.4                       # crystal drops into her arms
CR = (1.05, 1.65, 2.25)                      # crunch, crunch, CRUNCH
T_GLOW = 2.55; T_GLOW1 = 3.9                 # diamond glows up + happy hop
T_L0, T_L1 = 3.95, 5.6                       # light falls from the ceiling
T_LEAN = 6.2
HOLD0 = Vector((0, -1.17, 0.44)); MOUTHP = Vector((0, -1.10, 0.60))
LSTART = Vector((0.75, 1.4, 6.2)); LHOVER = Vector((1.5, 0.4, 2.55))

# ---------- the crystal snack (own hex prisms)
CM = mat("snack", (0.1, 0.9, 0.8), rough=0.08, emit=(0.1, 0.9, 0.8), emit_s=2.5)
cry = empty("cry", (0, 0, 9))
parts = []
for (x, z, r, h, rx) in ((0, 0.0, 0.12, 0.46, 0.0), (-0.11, -0.04, 0.07, 0.28, -0.4), (0.12, -0.05, 0.075, 0.3, 0.45)):
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=r, radius2=r*0.18, depth=h, location=(x, 0, 9 + z + h*0.3), rotation=(0, rx, 0))
    o = bpy.context.object; o.data.materials.append(CM); bpy.context.view_layer.update(); parent_keep(o, cry); parts.append(o)

MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

# ---------- diamond glow
GEM = bpy.data.materials["gem"].node_tree.nodes["Principled BSDF"]
GEM_E0 = GEM.inputs["Emission Strength"].default_value

# ---------- the falling light (own sphere + warm point light; no glossy reflection on Nomi)
LM = mat("fallinglight", (1, 0.95, 0.8), rough=0.2, emit=(1.0, 0.92, 0.7), emit_s=30)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.13, subdivisions=3, location=LSTART)
lt = bpy.context.object; lt.data.materials.append(LM)
ld = bpy.data.lights.new("fallL", "POINT"); ld.energy = 0; ld.color = (1.0, 0.9, 0.7); ld.shadow_soft_size = 0.2
lo = bpy.data.objects.new("fallL", ld); sc.collection.objects.link(lo); lo.parent = lt
try: lo.visible_glossy = False
except Exception: pass

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def lift(t, c):
    if c - 0.25 <= t < c: return ss((t - c + 0.25)/0.22)
    if c <= t < c + 0.25: return 1 - ss((t - c - 0.05)/0.2)
    return 0.0

def light_pos(t):
    if t < T_L0: return Vector((0, 0, 40))
    if t < T_L1:
        u = (t - T_L0)/(T_L1 - T_L0); p = ss(u)*0.5 + 0.5*u
        return LSTART.lerp(LHOVER, p) + Vector((0.25*math.sin(t*3.0)*(1 - u), 0, 0))
    return LHOVER + Vector((0.05*math.sin(t*2.2), 0, 0.08*math.sin(t*3.1)))

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; x = 0.0
    if T_D1 <= t < T_D1 + 0.5: sq += 0.07*math.exp(-(t - T_D1)*8)*math.cos((t - T_D1)*20)
    lf = max(lift(t, c) for c in CR)
    lean = 0.10*lf
    chomp = 0.0
    for tc in CR:
        if tc <= t < tc + 0.16: chomp = max(chomp, math.sin(math.pi*(t - tc)/0.16))
    sq += 0.07*chomp
    chew = win(t, CR[2] + 0.1, T_GLOW, 0.05, 0.1)
    sq += 0.03*chew*math.sin(t*28)
    gl = win(t, T_GLOW, T_GLOW1, 0.12, 0.5)
    if T_GLOW + 0.1 <= t < T_GLOW + 0.55: hz += 0.42*math.sin(math.pi*(t - T_GLOW - 0.1)/0.45)     # happy hop
    if T_GLOW <= t < T_GLOW + 0.1: sq += 0.1*ss((t - T_GLOW)/0.1)
    if T_GLOW + 0.55 <= t < T_GLOW + 0.8: sq += 0.1*(1 - ss((t - T_GLOW - 0.55)/0.25))
    # follows the light: leans back to look up, then toward it
    look_up = win(t, T_L0 + 0.2, T_L1 - 0.3, 0.4, 0.5)
    lean += -0.12*look_up
    lean_in = ss((t - T_LEAN)/0.5)
    if T_LEAN + 0.6 <= t < T_LEAN + 0.95: hz += 0.14*math.sin(math.pi*(t - T_LEAN - 0.6)/0.35)  # tiny curious hop
    x = 0.22*ss((t - T_LEAN - 0.6)/0.35)
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe; sz = 1 - sq + breathe + 0.03*lean_in
    root.scale = (sx, sx, sz); root.location = (x, 0, hz)
    root.rotation_euler = (lean + 0.05*lean_in, -0.10*lean_in, 0.22*lean_in)
    plo.location = (x, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- crystal
    hold = Vector((x, HOLD0.y, hz + HOLD0.z*sz))
    if t < T_D0: p = Vector((0, -1.15, 9))
    elif t < T_D1:
        u = (t - T_D0)/(T_D1 - T_D0); p = hold.lerp(Vector((0, -1.15, 3.2)), 1 - u*u)
    else:
        u = t - T_D1; p = hold.copy(); p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
        p = p.lerp(Vector((x, MOUTHP.y, hz + MOUTHP.z*sz)), lf)
    s_ = 1.0; steps = (0.66, 0.36, 0.0)
    for k, tn in enumerate(CR):
        prev = steps[k - 1] if k else 1.0
        if t >= tn + 0.06: s_ = steps[k]
        elif t >= tn: s_ = prev + (steps[k] - prev)*(t - tn)/0.06
    cry.location = p; cry.rotation_euler = (-0.35*lf, 0, 0.1*math.sin(t*1.7))
    if T_D1 <= t < T_D1 + 0.5: cry.rotation_euler.y = 0.18*math.exp(-(t - T_D1)*7)*math.sin((t - T_D1)*24)
    cry.scale = (max(1.6*s_, 1e-3),)*3
    for o in parts: o.hide_render = s_ < 0.02
    # ---------- mouth
    op = 0
    for c in CR:
        if c - 0.2 <= t < c + 0.03: op = 1
    if T_D1 - 0.05 <= t < T_D1 + 0.25: op = 1                    # "oh!"
    if T_L1 + 0.2 <= t < T_L1 + 1.3: op = 1                       # "What's THAT?!"
    mo.hide_render = op == 0; smile.hide_render = op == 1
    # ---------- arms
    r_ = 0.3
    if t < T_D1: r_ = 0.3 + 0.5*win(t, 0.0, T_D1 + 0.1, 0.1, 0.15)
    r_ += 0.35*lf
    if CR[2] + 0.1 <= t: r_ = 0.3 + 0.5*gl
    if t >= T_L1 + 0.2: r_ = 0.25 + 0.25*win(t, T_L1 + 0.2, DUR + 1, 0.2, 0.1)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- diamond glow
    GEM.inputs["Emission Strength"].default_value = GEM_E0 + 22*gl + 6*gl*math.sin(t*18)
    # ---------- falling light
    lp = light_pos(t); lt.location = lp
    lon = ss((t - T_L0)/0.3)
    ld.energy = 40*lon*(1 + 0.25*math.sin(t*7))
    s2 = 1 + 0.2*math.sin(t*9); lt.scale = (s2*lon + 1e-3,)*3
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.04
    if t < T_D1: lz = 0.1 - 0.14*ss(t/T_D1)
    if T_D1 <= t < CR[0] - 0.25: ez = 1.25; lz = -0.08                   # big eyes at the crystal
    for c in CR:
        if c - 0.2 <= t < c + 0.3: ez = 0.06                             # eyes shut at the crunch
    if CR[2] + 0.3 <= t < T_GLOW: ez = 0.06
    if T_GLOW <= t < T_GLOW1 - 0.1: ez = 0.06                            # blissful
    if T_GLOW1 - 0.1 <= t:
        # look at the light
        bpy.context.view_layer.update()
        d = (lp - root.matrix_world.translation)
        lx = max(-0.12, min(0.12, 0.06*d.x)); lz = max(-0.05, min(0.16, 0.05*(d.z - 1.0)))
        ez = 1.0 if t < T_L1 else 1.3
    if 7.4 <= t < 7.55: ez = 0.1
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
    ear += 0.22*gl*math.sin(t*16)
    if T_L0 <= t < T_L0 + 0.7: ear += 0.35*math.exp(-(t - T_L0)*5)*math.sin((t - T_L0)*30)
    up = -0.35*ss((t - T_L1 - 0.1)/0.2)                                  # ears straight up: curious
    up += 0.05*math.sin(t*20)*ss((t - T_L1)/0.2)
    earL.rotation_euler = (0, -(ear + up), 0); earR.rotation_euler = (0, (ear + up), 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"mouth": scr(root.matrix_world @ Vector((0, -0.95, 0.80))), "gem": scr(root.matrix_world @ Vector((0, -0.93, 1.45))),
            "light": scr(lp), "head": scr(root.matrix_world @ Vector((0, -0.1, 2.3))), "cry": scr(p)}

os.makedirs(OUTDIR, exist_ok=True)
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
