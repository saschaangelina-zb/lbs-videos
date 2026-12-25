# Day 016 (snow world, Christmas Day): Catching snowflakes – Nomi sticks out her tiny tongue to catch snowflakes.
# Flake 1 lands on her nose (cross-eyed) "…Nose.", flake 2 lands on her ear (ear flick) "…Ear.", she shuffles under
# flake 3, mouth wide open – GULP "Got one!!" – then BRAIN FREEZE (shiver, eyes squeezed, ears straight up),
# happy closed eyes: "…Worth it."
import bpy, math, random, os, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("snow")

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T1 = 1.0          # flake 1 lands on her nose
T2 = 2.7          # flake 2 lands on her ear
T_SH0, T_SH1 = 3.75, 4.35   # shuffle-hop to the side under flake 3
T3 = 4.75         # flake 3 lands in her mouth (gulp)
T_HAP = 5.05      # happy hop
T_FR = 6.05       # brain freeze
T_FR1 = 7.35
NX = -0.32        # where she shuffles to

NOSE = Vector((0, -1.0, 0.98))
MOUTH = Vector((0, -0.97, 0.80))
EAR_TIP = Vector((0.24, -0.2, 0.52))     # local to earR (front top of the right ear)

# ---------- snowflakes: six thin arms + centre (day 2 build)
FL = mat("flake", (1, 1, 1), rough=0.3, emit=(0.8, 0.92, 1.0), emit_s=4)
def make_flake(name, s):
    h = empty(name, (0, 0, 3))
    for k in range(3):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 3), rotation=(0, math.radians(60*k), 0))
        a_ = bpy.context.object; a_.scale = (0.30*s, 0.014*s, 0.026*s); a_.data.materials.append(FL); bpy.context.view_layer.update()
        parent_keep(a_, h)
        for s_ in (-1, 1):
            for d_ in (-1, 1):
                ang = math.radians(60*k); px, pz = s_*0.09*s*math.cos(ang), -s_*0.09*s*math.sin(ang)
                bpy.ops.mesh.primitive_cube_add(size=1, location=(px, 0, 3 + pz), rotation=(0, ang + d_*math.radians(45), 0))
                b_ = bpy.context.object; b_.scale = (0.07*s, 0.012*s, 0.018*s); b_.data.materials.append(FL); bpy.context.view_layer.update(); parent_keep(b_, h)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03*s, subdivisions=2, location=(0, 0, 3))
    c_ = bpy.context.object; c_.data.materials.append(FL); parent_keep(c_, h)
    return h
fl1 = make_flake("fl1", 0.85); fl2 = make_flake("fl2", 0.8); fl3 = make_flake("fl3", 1.0)

# ---------- open mouth + tiny tongue (mouth from day 12)
smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)
TONG = mat("tongue", (1.0, 0.42, 0.55), rough=0.45)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12, location=(0, -0.95, 0.79))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.9); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -1.0, 0.73))
tg = bpy.context.object; tg.scale = (1.0, 0.5, 0.62); smooth(tg, 1); tg.data.materials.append(TONG); tg.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root); parent_keep(tg, root)

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]

def fall(h, t, t_land, dur, target, start_off, spin0):
    """Flake drifts down along a gentle sway and lands exactly on target at t_land."""
    u = (t - (t_land - dur))/dur
    if u < 0: h.location = (0, 0, 30); return
    if u < 1:
        p = ss(u)*0.35 + 0.65*u
        st = target + start_off
        h.location = st.lerp(target, p) + Vector((0.22*math.sin(t*4.0)*(1 - u), 0, 0))
        h.rotation_euler = (0, spin0 + t*1.6, 0)

def pose(t):
    # ---------- body
    hz = 0.0; sq = 0.0; x = 0.0
    if t >= T_SH0: x = NX*ss((t - T_SH0)/(T_SH1 - T_SH0))
    if T_SH0 <= t < T_SH1:                                            # two tiny shuffle hops
        u = (t - T_SH0)/(T_SH1 - T_SH0)
        hz += 0.14*abs(math.sin(u*2*math.pi))
    if T3 <= t < T3 + 0.5: sq += 0.12*math.exp(-(t - T3)*7)*math.cos((t - T3)*20)     # GULP
    if T_HAP <= t < T_HAP + 0.5: hz += 0.4*math.sin(math.pi*(t - T_HAP)/0.5)
    if T_HAP - 0.1 <= t < T_HAP: sq += 0.10*ss((t - T_HAP + 0.1)/0.1)
    if T_HAP + 0.5 <= t < T_HAP + 0.72: sq += 0.10*(1 - ss((t - T_HAP - 0.5)/0.22))
    if T1 <= t < T1 + 0.4: sq += 0.04*math.exp(-(t - T1)*8)*math.cos((t - T1)*22)
    fr = win(t, T_FR, T_FR1, 0.06, 0.25)
    shiver = fr*0.035*math.sin(t*95)
    reach = 0.0
    if t < T1: reach = 1.0
    if T_SH1 <= t < T3: reach = 1.0                                   # stretches up for flake 3
    breathe = 0.02*math.sin(t*2.4)
    sx = 1 + sq*0.8 + breathe*0.5 - 0.03*reach + 0.04*fr
    sz = 1 - sq + breathe + 0.05*reach - 0.05*fr
    root.scale = (sx, sx, sz)
    root.location = (x + shiver, 0, hz)
    lean_back = -0.12*(1 - ss((t - 0.85)/0.2)) if t < T1 + 0.2 else 0.0
    lean_back += -0.12*win(t, T_SH1 - 0.1, T3 + 0.1, 0.2, 0.12)
    root.rotation_euler = (lean_back, 0.04*math.sin(t*1.3) + 0.6*shiver, 0)
    plo.location = (x, -0.2, hz + 0.1 + 0.85*sz)
    bpy.context.view_layer.update()
    # ---------- flakes
    nose_w = root.matrix_world @ NOSE
    if t < T1: fall(fl1, t, T1, 1.0, root.matrix_world @ NOSE, Vector((0.6, -0.15, 2.0)), 0.0)
    else:
        fl1.location = root.matrix_world @ (NOSE + Vector((0, -0.05, 0)))
        fl1.rotation_euler = (0, 0.3 + 0.1*math.sin(t*3), 0)
        k = 1 - ss((t - 2.2)/0.5); fl1.scale = (max(k, 1e-3),)*3             # melts away
    ear_w = earR.matrix_world @ EAR_TIP
    if t < T2: fall(fl2, t, T2, 1.3, ear_w, Vector((0.7, -0.1, 2.2)), 1.0)
    elif t < T2 + 0.65:
        fl2.location = ear_w; fl2.rotation_euler = (0.25, 0.4, 0)
    else:                                                               # ear flick launches it away
        u = t - T2 - 0.65
        fl2.location = ear_w + Vector((1.6*u, -0.4*u, 1.4*u - 1.0*u*u))
        fl2.rotation_euler = (0.25, 0.4 + u*10, 0)
        k = max(0.0, 1 - u/1.0); fl2.scale = (max(k, 1e-3),)*3
    mouth_w = root.matrix_world @ (MOUTH + Vector((0, -0.04, 0)))
    if t < T3:
        fall(fl3, t, T3, 1.9, Vector((NX, -0.97 - 0.04, 0.80 + 0.06)), Vector((-0.5, -0.1, 2.4)), 2.0)
        fl3.scale = (1, 1, 1)
    else:
        k = 1 - ss((t - T3)/0.1); fl3.location = mouth_w; fl3.scale = (max(k, 1e-3),)*3
    # ---------- mouth
    op = 0
    if t < T1 + 0.1: op = 1
    if 3.95 <= t < T3: op = 1
    if T_HAP + 0.1 <= t < T_HAP + 0.45: op = 1                      # "Got one!!" yay
    mo.hide_render = op == 0; smile.hide_render = op == 1
    tg.hide_render = not (op == 1 and t < T3)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = 0.0; cross = 0.0
    if t < T1: lz = 0.12; lx = 0.05*(1 - ss(t/T1))                    # looks up at flake 1
    if T1 <= t < 2.3: cross = 0.09*ss((t - T1)/0.2); lz = -0.02       # cross-eyed at the nose
    if 1.9 <= t < T2 + 0.6: lx += 0.10*ss((t - 2.0)/0.4); lz = 0.14*ss((t - 2.0)/0.4)   # looks up-right at the ear
    if T2 + 0.6 <= t < 3.7: lx = 0.10*(1 - ss((t - T2 - 0.6)/0.3)); lz = 0.14*(1 - ss((t - T2 - 0.6)/0.3))
    if 3.6 <= t < T3: lz = 0.14*ss((t - 3.6)/0.3); lx = -0.04*ss((t - 3.6)/0.3)   # locks on flake 3
    if T3 <= t < T3 + 0.3: ez = 1.3                                    # gulp: big eyes
    hap = win(t, T3 + 0.3, 6.0, 0.08, 0.1)
    ez = min(ez, 1 - 0.94*hap) if hap > 0 else ez                     # happy closed eyes
    if fr > 0: ez = min(ez, 1 - 0.94*fr)                               # squeezed shut
    if t >= T_FR1 - 0.1: ez = min(ez, 1 - 0.94*ss((t - T_FR1 + 0.1)/0.1))   # happy shut at the end
    blink = win(t, 3.3, 3.45, 0.05, 0.05)
    ez = max(0.06, min(ez, 1 - 0.95*blink))
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.1*fr, 1, ez*(1 - 0.3*fr) if ez > 0.3 else ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 - sgn*cross + lx
        e.location.z = 1.08 + lz
    # ---------- ears
    perk = 0.18*win(t, T1, T1 + 0.5, 0.05, 0.3)*math.sin((t - T1)*30)
    flick = 0.0
    if T2 + 0.55 <= t < T2 + 1.2: flick = 0.6*math.exp(-(t - T2 - 0.55)*5)*math.sin((t - T2 - 0.55)*28)
    up = -0.42*fr + 0.06*fr*math.sin(t*80)                            # ears straight up and trembling
    wg = 0.2*math.sin(t*14)*win(t, T_HAP, 6.0, 0.1, 0.2) + 0.16*math.sin(t*12)*win(t, 7.45, 8.5, 0.15, 0.1)
    earL.rotation_euler = (0, -(perk + wg + up), 0); earR.rotation_euler = (0, (perk + wg + up + flick), 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"mouth": scr(root.matrix_world @ MOUTH), "head": scr(root.matrix_world @ Vector((0, -0.1, 2.3))), "nose": scr(nose_w)}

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
