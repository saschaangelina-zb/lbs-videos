# Day 006: Nomi has a hug for YOU. Opens her stubby arms, hops toward the camera (2 small hops, wind-up,
# one big leap) and SQUISHES against the screen (pressed flat, happy closed eyes, nuzzle wiggle),
# then peels off, plops back, blushes: "Hug delivered!"
import bpy, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
HOPS = [(1.0, 1.55, 0.0, -0.9, 0.35), (1.8, 2.35, -0.9, -2.0, 0.4)]   # (start, end, y0, y1, height)
T_WIND = 2.5; T_LEAP = 3.05; T_HIT = 3.7; T_PEEL = 5.85; T_BACK = 6.55; T_WAVE = 7.0
Y_HIT = -3.0; Z_HIT = 0.15; Y_END = -1.2

# arms on their own pivots (shoulders) so they can open wide
arms = []
for o in list(sc.objects):
    if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "body":
        mw = o.matrix_world.translation
        if abs(abs(mw.x) - 1.02) < 0.05 and abs(mw.z - 0.62) < 0.05: arms.append(o)
if len(arms) != 2:   # fall back: find by approximate position, any material
    arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
cam_loc0 = cam.location.copy()

def pose(t):
    y = 0.0; z = 0.0; sq = 0.0; sy = 1.0; flat = 0.0; ry = 0.0; rx = 0.0
    for t0, t1, y0, y1, h in HOPS:
        if t0 <= t < t1:
            u = (t - t0)/(t1 - t0); y = y0 + (y1 - y0)*ss(u); z = h*math.sin(math.pi*u)
        elif t >= t1: y = y1
        if t1 <= t < t1 + 0.3: sq += 0.1*math.sin(math.pi*(t - t1)/0.3)
        if t0 - 0.15 <= t < t0: sq += 0.08*math.sin(math.pi*(t - t0 + 0.15)/0.15)
    # wind-up: deep squat, little forward lean
    if T_WIND <= t < T_LEAP: sq += 0.2*ss((t - T_WIND)/(T_LEAP - T_WIND)); rx = 0.12*ss((t - T_WIND)/0.4)
    # the big leap toward the camera
    if T_LEAP <= t < T_HIT:
        u = (t - T_LEAP)/(T_HIT - T_LEAP); e = u**1.4
        y = -2.0 + (Y_HIT + 2.0)*e; z = Z_HIT*e + 0.55*math.sin(math.pi*u); sq = -0.1*math.sin(math.pi*u); rx = 0.12*(1 - u)
    # SQUISH against the screen: flattened toward camera, spreads wide, jiggle, nuzzle wiggle
    if T_HIT <= t < T_PEEL:
        u = t - T_HIT
        y = Y_HIT; z = Z_HIT - 0.04*ss(u/1.5)
        flat = 1.0 - 0.15*math.exp(-u*6)*math.cos(u*30)
        ry = 0.05*math.sin(u*9)*win(t, T_HIT + 0.5, T_PEEL - 0.2, 0.3, 0.3)
    if T_PEEL <= t < T_PEEL + 0.25:
        flat = 1 - ss((t - T_PEEL)/0.25); y = Y_HIT; z = Z_HIT
    if T_PEEL + 0.25 <= t < T_BACK:
        u = (t - T_PEEL - 0.25)/(T_BACK - T_PEEL - 0.25)
        y = Y_HIT + (Y_END - Y_HIT)*ss(u); z = Z_HIT*(1 - u) + 0.5*math.sin(math.pi*u)
    if t >= T_BACK:
        y = Y_END
        if t < T_BACK + 0.5: sq += 0.2*math.exp(-(t - T_BACK)*7)*math.cos((t - T_BACK)*18)
    if t >= T_PEEL + 0.25 and t < T_BACK: rx = -0.15*math.sin(math.pi*(t - T_PEEL - 0.25)/(T_BACK - T_PEEL - 0.25))
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq + 0.5*breathe + 0.12*flat; sz = 1 - sq + breathe + 0.10*flat; sy = 1 - 0.45*flat
    root.scale = (sx, sy, sz)
    root.rotation_euler = (Matrix.Rotation(rx, 3, "X") @ Matrix.Rotation(ry, 3, "Y")).to_euler()
    root.location = (0, y, z)
    # camera: tiny shake on impact; focus follows her
    shake = 0.025*math.exp(-max(0, t - T_HIT)*8)*(t >= T_HIT)
    cam.location = cam_loc0 + Vector((shake*math.sin(t*90), 0, shake*math.cos(t*77)))
    cam.data.dof.focus_distance = max(0.8, (y - cam_loc0.y) - 0.9*sy)
    bpy.context.view_layer.update()
    # eyes: happy blink at start, big sparkly eyes during the hops, squeezed happy shut while squished
    ez = 1.0; lookz = 0.0
    ez = 1.0 - 0.95*win(t, 0.45, 0.75, 0.08, 0.08)
    if 1.0 <= t < T_HIT: ez = 1.12
    if T_WIND <= t < T_LEAP: ez = 1.12 - 0.35*win(t, T_WIND, T_LEAP, 0.1, 0.1)
    if T_HIT <= t < T_PEEL + 0.1: ez = 0.06
    if t >= T_BACK + 0.6: ez = 1.0 - 0.95*win(t, T_BACK + 1.6, T_BACK + 1.9, 0.08, 0.08)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38; e.location.z = 1.08 + lookz
    # arms: open wide for the hug, flap on the hops, spread on the screen, little wave at the end
    open_ = ss(t/0.8)
    if t >= T_PEEL + 0.25: open_ = 1 - ss((t - T_PEEL - 0.25)/0.4)
    flap = 0.25*math.sin(t*22)*win(t, 1.0, T_HIT, 0.2, 0.1)
    raise_ = 0.9*open_ + flap + 0.2*(T_HIT <= t < T_PEEL)
    wave = 0.0
    if t >= T_WAVE: wave = win(t, T_WAVE, DUR + 1, 0.25, 0.1)
    wz = 0.12*math.sin((t - T_WAVE)*14)*wave
    for a_, sg in ((armL, -1), (armR, 1)):
        w_ = wave if sg > 0 else 0.0
        r_ = raise_ + 0.6*w_
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.04*r_, 0.62 + 0.42*r_ + (wz if sg > 0 else 0)))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ears: bounce with the hops, flatten back on impact, perk at the end
    bounce = 0.2*math.sin(t*14)*win(t, 1.0, T_HIT, 0.2, 0.1)
    squish_e = 0.35*(T_HIT <= t < T_PEEL)
    perk = 0.25*win(t, T_BACK, T_BACK + 0.8, 0.1, 0.3)*math.cos((t - T_BACK)*20)
    earL.rotation_euler = (0, -(bounce + squish_e + perk), 0); earR.rotation_euler = (0, (bounce + squish_e + perk), 0)
    for o in dust:
        ph, sp = dph[o.name]; b = dust0[o.name]
        o.location = (b.x + 0.08*math.sin(t*sp + ph), b.y, b.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
for f in frames:
    if f < START: continue
    t = (f-1)/FPS
    sc.frame_set(f); pose(t)
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
