# Day 018 (crystal world): "How Nomi came to our world – Part 2". The mysterious light from Part 1 hovers in the cave.
# Nomi hops after it ("Wait!"), it dodges up; higher hop ("Come back!"), it floats to the ceiling crack; wind-up
# ("One BIG jump…"), mega jump – a beam of light catches her, she floats + spins (WHOOOSH!) and gets sucked up out
# of frame (*pop*). Two friends hop to the spot and look up: "…Nomi?" – "To be continued…"
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("crystal")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
H1 = (0.4, 1.0, 0.6); H2 = (1.5, 2.2, 1.0)                # hop 1, hop 2 (start, end, height)
T_W0, T_J0, T_J1 = 2.7, 3.2, 3.75                           # wind-up, big jump
T_UP1, T_GONE = 4.7, 5.25                                   # floats in the beam, then sucked up
T_FR = 5.4                                                  # friends come and look up
LHOVER = Vector((1.5, 0.4, 2.55)); P1 = Vector((0.6, 0.4, 3.0)); P2 = Vector((-0.4, 0.6, 3.35)); P3 = Vector((0.0, 0.9, 3.95))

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

# ---------- the light (same build as Part 1; no glossy reflection on Nomi)
LM = mat("fallinglight", (1, 0.95, 0.8), rough=0.2, emit=(1.0, 0.92, 0.7), emit_s=30)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.13, subdivisions=3, location=LHOVER)
lt = bpy.context.object; lt.data.materials.append(LM)
try: lt.visible_glossy = False
except Exception: pass
ld = bpy.data.lights.new("fallL", "POINT"); ld.energy = 40; ld.color = (1.0, 0.9, 0.7); ld.shadow_soft_size = 0.2
lo = bpy.data.objects.new("fallL", ld); sc.collection.objects.link(lo); lo.parent = lt
try: lo.visible_glossy = False
except Exception: pass

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def seg(t, a, b, A, B):
    return A.lerp(B, ss((t - a)/(b - a)))

def light_pos(t):
    wob = Vector((0.06*math.sin(t*2.2), 0, 0.07*math.sin(t*3.1)))
    if t < 0.15: return LHOVER + wob
    if t < 0.45: return seg(t, 0.15, 0.45, LHOVER, P1) + wob
    if t < 1.0: return P1 + wob
    if t < 1.35: return seg(t, 1.0, 1.35, P1, P2) + wob
    if t < 2.2: return P2 + wob
    if t < 2.6: return seg(t, 2.2, 2.6, P2, P3) + wob
    if t < T_UP1: return P3 + wob*0.5
    u = (t - T_UP1)/0.5
    return P3 + Vector((0, 0, 9*u*u)) if t < T_UP1 + 0.6 else Vector((0, 0, 40))

def hop(t, a, b, h):
    if a <= t < b: return h*math.sin(math.pi*(t - a)/(b - a))
    return 0.0

FRB = [None, None]
def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; tilt = 0.0; spin = 0.0; sx_ = 1.0; sz_ = 1.0
    hz += hop(t, *H1) + hop(t, *H2)
    for (a, b, h) in (H1, H2):
        if a - 0.15 <= t < a: sq += 0.12*ss((t - a + 0.15)/0.15)
        if b <= t < b + 0.25: sq += 0.12*math.exp(-(t - b)*10)*math.cos((t - b)*22)
    # x: hops toward the light
    x = 0.35*ss((t - H1[0])/(H1[1] - H1[0])) - 0.45*ss((t - H2[0])/(H2[1] - H2[0])) + 0.1*ss((t - T_J0)/0.5)
    # wind-up squash
    if T_W0 <= t < T_J0: sq += 0.22*ss((t - T_W0)/0.35)
    lean = 0.10*ss((t - 0.1)/0.3)*(1 - ss((t - T_W0)/0.3))      # leans toward the light
    lean += -0.08*win(t, 2.3, T_J0, 0.2, 0.15)                  # looks up at the crack
    if T_J0 <= t < T_J1:
        u = (t - T_J0)/(T_J1 - T_J0); hz = 1.9*(1 - (1 - u)**2); sz_ = 1 + 0.18*math.sin(math.pi*u); sx_ = 1 - 0.1*math.sin(math.pi*u)
    if T_J1 <= t < T_UP1:
        u = (t - T_J1)/(T_UP1 - T_J1); hz = 1.9 + 0.7*u + 0.08*math.sin(t*9)
        tilt = 0.25*math.sin(t*7)*min(1, (t - T_J1)/0.3)
        spin = 2*math.pi*ss((t - 3.95)/0.7)
    if t >= T_UP1:
        u = (t - T_UP1)/(T_GONE - T_UP1); hz = 2.6 + 7*u*u; sz_ = 1 + 0.45*ss(u*1.5); sx_ = 1 - 0.25*ss(u*1.5)
        spin = 2*math.pi
    breathe = 0.02*math.sin(t*2.6) if t < T_J0 else 0.0
    sx = (1 + sq*0.8 + 0.5*breathe)*sx_; sz = (1 - sq + breathe)*sz_
    root.scale = (sx, sx, sz); root.location = (x, 0, hz)
    root.rotation_euler = (lean, tilt, spin)
    if t >= T_GONE + 0.05: root.location = (0, 0, 40)
    plo.location = (root.location.x, -0.2, root.location.z + 0.1 + 0.85*sz)
    # ---------- mouth
    op = 0
    for (a, b) in ((0.3, 0.9), (1.35, 2.0), (3.2, 3.5), (3.8, 4.6)): op = op or (a <= t < b)
    mo.hide_render = not op; smile.hide_render = bool(op)
    # ---------- arms (reach for the light, flail in the beam)
    r_ = 0.3
    r_ = max(r_, 0.3 + 0.6*win(t, 0.3, 1.2, 0.15, 0.2), 0.3 + 0.7*win(t, 1.4, 2.4, 0.15, 0.2))
    if T_W0 <= t < T_J0: r_ = 0.1
    if t >= T_J0: r_ = 1.0 + 0.15*math.sin(t*16)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- light
    lp = light_pos(t); lt.location = lp
    s2 = 1 + 0.2*math.sin(t*9); lt.scale = (s2,)*3
    ld.energy = 40*(1 + 0.25*math.sin(t*7))
    # ---------- eyes (follow the light; big in the beam; closed blink at wind-up)
    bpy.context.view_layer.update()
    d = (lp - root.matrix_world.translation)
    lx = max(-0.12, min(0.12, 0.06*d.x)); lz = max(-0.05, min(0.16, 0.05*(d.z - 1.0)))
    ez = 1.0
    if 0.3 <= t < 0.6 or 1.35 <= t < 1.7: ez = 1.2
    if T_W0 + 0.1 <= t < T_J0: ez = 0.06                       # squeezes eyes: concentrating
    if t >= T_J1: ez = 1.32; lx = 0.0; lz = 0.12
    if 0.95 <= t < 1.05 or 2.55 <= t < 2.65: ez = 0.1          # blinks
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = -0.35*ss((t - 0.0)/0.1) + 0.05*math.sin(t*20)           # up = curious (continues Part 1)
    for (a, b, h) in (H1, H2):
        if b <= t < b + 0.5: ear += 0.35*math.exp(-(t - b)*6)*math.sin((t - b)*30)
    if T_W0 <= t < T_J0: ear = 0.35*ss((t - T_W0)/0.2)            # ears down for the wind-up
    if t >= T_J0: ear = -0.2 + 0.4*math.sin(t*26)                 # flapping in the beam
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    world_tick(t)
    # ---------- two friends come to the spot and look up
    for k, (fi, tx) in enumerate(((3, 0.75), (4, -0.75))):
        f_ = CRYSTAL_FRIENDS[fi]
        if FRB[k] is None: FRB[k] = f_.location.copy()
        if t >= T_FR:
            u = ss((t - T_FR - 0.1*k)/1.1)
            b = FRB[k]; tgt = Vector((tx*0.8, -0.1, 0.0))
            p = b.lerp(tgt, u)
            ph = (t - T_FR)*7
            p.z = 0.25*abs(math.sin(ph))*(1 - ss((t - T_FR - 1.1)/0.2))
            f_.location = p
            f_.rotation_euler = (-0.35*ss((t - T_FR - 1.0)/0.4), 0, (0.25 if tx < 0 else -0.25)*ss((t - T_FR - 1.0)/0.4))
    bpy.context.view_layer.update()
    return {"body": scr(root.matrix_world @ Vector((0, 0, 1.0))), "head": scr(root.matrix_world @ Vector((0, -0.1, 2.3))),
            "light": scr(lp), "f0": scr(CRYSTAL_FRIENDS[3].matrix_world @ Vector((0, 0, 1.6))),
            "f1": scr(CRYSTAL_FRIENDS[4].matrix_world @ Vector((0, 0, 1.6))), "top": scr(Vector((0, 0.9, 5.6)))}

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
