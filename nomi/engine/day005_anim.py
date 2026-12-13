# Day 005: Nomi tries to touch her toes (running gag: too round for everything).
# Try 1: leans, strains -> "Almost…"; try 2: leans further, squeezes eyes, trembles -> "Almost!!";
# try 3: leans too far, tips over -> accidental somersault, lands, dizzy (eyes circling) -> "…Nailed it."
import bpy, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
TRIES = [(0.15, 0.7, 1.45, 0.46), (1.85, 2.4, 3.25, 0.62)]   # (start lean, reach max, release, lean amount)
T3 = 3.7          # third try: determined squat
T_LEAN3 = 4.05    # leans further and further…
T_TIP = 4.85      # …tips over
T_LAND = 5.55     # lands after the accidental somersault
T_DIZZY_END = 6.9
T_HOP = 7.25      # proud little hop

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

def lean_amt(t):
    v = 0.0
    for t0, tm, tr, amt in TRIES:
        if t0 <= t < tm: v = amt*ss((t - t0)/(tm - t0))
        elif tm <= t < tr: v = amt + 0.03*math.sin((t - tm)*9)
        elif tr <= t < tr + 0.3: v = amt*(1 - ss((t - tr)/0.3))
    if T_LEAN3 <= t < T_TIP: v = 0.85*ss((t - T_LEAN3)/(T_TIP - T_LEAN3))**1.3
    return v

def pose(t):
    lean = lean_amt(t)
    strain = 0.0
    for t0, tm, tr, amt in TRIES: strain = max(strain, win(t, tm - 0.1, tr, 0.15, 0.1)*amt*2)
    strain = max(strain, win(t, T_LEAN3 + 0.3, T_TIP, 0.2, 0.05))
    trem = 0.012*strain*math.sin(t*70)
    # squash on release of each try (bounces back up), determined squat before try 3
    sq = 0.0
    for t0, tm, tr, amt in TRIES:
        if tr + 0.25 <= t < tr + 0.55: sq += 0.08*math.sin(math.pi*(t - tr - 0.25)/0.3)
    sq += 0.12*win(t, T3, T_LEAN3 + 0.1, 0.2, 0.15)
    # landing squash
    if T_LAND <= t < T_LAND + 0.5: sq += 0.22*math.exp(-(t - T_LAND)*7)*math.cos((t - T_LAND)*18)
    hop = 0.0
    if T_HOP <= t < T_HOP + 0.45: hop = 0.35*math.sin(math.pi*(t - T_HOP)/0.45)
    if T_HOP + 0.45 <= t < T_HOP + 0.75: sq += 0.08*math.sin(math.pi*(t - T_HOP - 0.45)/0.3)
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq + 0.5*breathe; sz = 1 - sq + breathe
    # somersault around her centre (0,0,1): rotation from the lean angle to 2*pi, with a hop so she clears the floor
    flip = 0.0; fz = 0.0; rx = lean
    if T_TIP <= t < T_LAND:
        u = (t - T_TIP)/(T_LAND - T_TIP)
        e = u*u*(3 - 2*u)*0.6 + u*0.4
        rx = 0.85 + (2*math.pi - 0.85)*e
        fz = 0.85*math.sin(math.pi*u)
        flip = 1
        sx = sz = 1.0
    # dizzy wobble after landing
    dz = win(t, T_LAND + 0.1, T_DIZZY_END + 0.2, 0.2, 0.4)
    wob = 2*math.pi*(t - T_LAND)/0.75
    ry = 0.07*dz*math.cos(wob) + trem
    rx = rx + 0.06*dz*math.sin(wob)
    root.scale = (sx, sx, sz)
    R = Matrix.Rotation(rx, 3, "X") @ Matrix.Rotation(ry, 3, "Y")
    root.rotation_euler = R.to_euler()
    if flip:
        c = Vector((0, 0, 1.0))
        root.location = Vector((0, 0, 1.0 + fz)) - R @ c
    else:
        root.location = (0, 0, hop)
    bpy.context.view_layer.update()
    # eyes: try 1 looks down at the toes, try 2 squeezed shut, try 3 wide (determined), surprise on tipping, dizzy circles
    ez = 1.0; lookx = 0.0; lookz = 0.0
    for i, (t0, tm, tr, amt) in enumerate(TRIES):
        if t0 <= t < tr + 0.2:
            if i == 0: lookz = -0.05*win(t, t0, tr + 0.2, 0.2, 0.2)
            else: ez = 1 - 0.95*win(t, tm - 0.2, tr + 0.1, 0.15, 0.15)
    if T3 <= t < T_TIP: ez = 1.12 - 0.3*win(t, T3, T_LEAN3 + 0.2, 0.1, 0.1)   # narrowed, determined
    if T_TIP - 0.05 <= t < T_LAND: ez = 1.25
    if dz > 0:
        lookx = 0.07*dz*math.cos(wob*1.3); lookz = 0.05*dz*math.sin(wob*1.3)
    if t >= T_DIZZY_END + 0.2: ez = 1.0 - 0.95*win(t, T_DIZZY_END + 0.25, T_DIZZY_END + 0.6, 0.08, 0.08)  # happy blink
    for blink in (0.0,):
        pass
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lookx
        e.location.z = 1.08 + lookz
    # ears: flop forward with each lean, stiff during strain, flutter in the flip, droopy-dizzy, perk on the hop
    flop = -0.25*lean/0.85
    fl = 0.35*flip*math.sin(t*40)
    dzz = 0.15*dz*math.sin(wob)
    perk = 0.3*win(t, T_HOP - 0.05, T_HOP + 0.8, 0.1, 0.3)*math.cos((t - T_HOP)*20)
    earL.rotation_euler = (0, -(flop + fl + dzz + perk), 0); earR.rotation_euler = (0, (flop + fl - dzz + perk), 0)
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
