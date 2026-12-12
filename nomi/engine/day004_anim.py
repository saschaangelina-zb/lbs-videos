# Day 004: Nomi tries to stay awake – nods off, jolts awake (twice), the third time she sinks into a round,
# sleepy blob and falls asleep; little dream bubbles float up above her head. "Good night, Nomi."
import bpy, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
NODS = [(0.35, 1.25, 0.22), (1.85, 3.0, 0.34)]     # (start nodding, jolt awake, lean amount)
T_SLEEP = 3.55          # third nod: she gives up
T_DEEP = 4.6            # fully asleep, slow breathing
BUBS = [5.0, 6.15, 7.3]

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

# dream bubbles: glossy lilac spheres that float up above her head (never in front of the face)
BUB = mat("bubble", (0.85, 0.78, 1.0), rough=0.15, emit=(0.8, 0.7, 1.0), emit_s=2.5)
R = random.Random(44)
bubbles = []
for k, tb in enumerate(BUBS):
    for j in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.05 + 0.025*j, subdivisions=2, location=(0, 0, -5))
        o = bpy.context.object; smooth(o, 1); o.data.materials.append(BUB)
        bubbles.append((o, tb + 0.22*j, Vector((0.25 + 0.12*j + R.uniform(-0.05, 0.05), 0.0, 0.55))))

def nod_amt(t):
    """0 = upright, 1 = head fully dropped (for each nod), plus the final sinking"""
    v = 0.0
    for t0, tj, lean in NODS:
        if t0 <= t < tj: v = max(v, lean*ss((t - t0)/(tj - t0))**1.6)
        if tj <= t < tj + 0.25: v = max(v, lean*(1 - ss((t - tj)/0.12)))
    return v

def pose(t):
    nod = nod_amt(t)
    sleep = ss((t - T_SLEEP)/1.0)
    # jolts: tiny hop + stretch when she snaps awake
    hz = 0.0; jolt = 0.0
    for t0, tj, lean in NODS:
        if tj <= t < tj + 0.4: hz += (0.12 + 0.3*lean)*math.sin(math.pi*(t - tj)/0.4)
        jolt = max(jolt, win(t, tj - 0.02, tj + 0.35, 0.03, 0.25))
    breathe_awake = 0.02*math.sin(t*2.4)*(1 - sleep)
    deep = ss((t - T_DEEP + 0.6)/0.8)
    breathe_sleep = 0.045*math.sin((t - T_DEEP)*2*math.pi/1.15)*deep
    melt = 0.10*sleep            # sinks into an even rounder, comfy blob
    land = 0.0
    for t0, tj, lean in NODS:
        if tj + 0.4 <= t < tj + 0.65: land += 0.1*(1 - ss((t - tj - 0.4)/0.25))
    sx = 1 + melt + land + 0.5*breathe_sleep + 0.5*breathe_awake - 0.06*jolt
    sz = 1 - melt*0.9 - land + breathe_sleep + breathe_awake + 0.08*jolt
    root.scale = (sx, sx, sz)
    root.location = (0, 0, hz)
    sway = 0.035*math.sin(t*1.1)*(1 - sleep)
    tilt_side = 0.16*sleep                       # head rests to one side while sleeping
    root.rotation_euler = (0.32*nod + 0.06*sleep, sway + tilt_side, 0)
    bpy.context.view_layer.update()
    # eyes: heavy and droopy, closing with each nod, wide on each jolt, closed for good after T_SLEEP
    heavy = 0.55 + 0.1*math.sin(t*3.0)
    ez = heavy*(1 - min(1, nod/0.2))
    ez = max(ez, 1.15*jolt)
    for t0, tj, lean in NODS:   # after a jolt the lids slowly get heavy again
        if tj + 0.35 <= t < tj + 0.8: ez = max(ez, 1.0 - 0.45*ss((t - tj - 0.35)/0.45))
    if t >= T_SLEEP: ez = max(0.0, heavy*(1 - ss((t - T_SLEEP)/0.5)))
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    look = 0.0
    for t0, tj, lean in NODS: look += 0.08*win(t, tj + 0.05, tj + 0.7, 0.08, 0.15)*(1 if tj > 2 else -1)
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.06*jolt, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + look
        e.location.z = 1.08 - 0.03*(1 - jolt)*(1 - sleep)
    # ears: droop when sleepy, shoot up on each jolt, flop down when asleep, tiny twitch in a dream
    perk = 0.0
    for t0, tj, lean in NODS:
        if t >= tj: perk += 0.45*math.exp(-(t - tj)*5)*math.cos((t - tj)*22)
    droop = -0.18*min(1, nod/0.2) - 0.08 - 0.22*sleep
    tw = 0.12*win(t, 6.7, 7.0, 0.05, 0.1)*math.sin(t*45)
    earL.rotation_euler = (0, -(perk + droop + tw), 0); earR.rotation_euler = (0, (perk + droop), 0)
    # dream bubbles from the top of her head, drifting up and to the side
    top = root.matrix_world @ Vector((0.95, -0.1, 2.45))
    for o, tb, v in bubbles:
        if t < tb or t > tb + 1.7: o.hide_render = True; continue
        o.hide_render = False
        u = t - tb
        o.location = top + Vector((v.x*u + 0.05*math.sin(u*5), 0, v.z*u))
        k = min(1.0, u/0.25)*max(0.0, 1 - max(0.0, u - 1.2)/0.5); o.scale = (k, k, k)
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
