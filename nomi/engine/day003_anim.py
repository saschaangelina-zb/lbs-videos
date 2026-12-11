# Day 003: Nomi has the hiccups – each *hic* bounces her higher, she holds her breath (puffs up even rounder),
# it seems to work… then one last giant *HIC*.
import bpy, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
HICS = [(0.45, 0.22), (1.45, 0.42), (2.45, 0.62)]      # (time, hop height)
T_HOLD, T_REL, T_LAST = 3.4, 5.3, 6.55
HOPDUR = 0.5

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

# ---- little "hic" bubbles (one per hiccup), glossy lilac spheres that float up and fade
BUB = mat("bubble", (0.85, 0.78, 1.0), rough=0.15, emit=(0.8, 0.7, 1.0), emit_s=2.5)
R = random.Random(31)
bubbles = []
for k, (th, _) in enumerate(HICS + [(T_LAST, 0.9)]):
    for j in range(3):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.07 - 0.015*j + (0.03 if th == T_LAST else 0), subdivisions=2, location=(0, 0, -5))
        o = bpy.context.object; smooth(o, 1); o.data.materials.append(BUB)
        bubbles.append((o, th + 0.04 + 0.07*j, Vector((R.uniform(-0.5, 0.5), -0.2, R.uniform(1.4, 2.0)))))

MOUTH = Vector((0, -1.0, 0.8))

def hop_at(t, t0, h, dur=HOPDUR):
    if t0 <= t < t0 + dur: return h*math.sin(math.pi*(t - t0)/dur)
    return 0.0

def pose(t):
    hz = sum(hop_at(t, t0, h) for t0, h in HICS) + hop_at(t, T_LAST, 0.95, 0.7)
    squash = 0.0
    for t0, h in HICS + [(T_LAST, 0.95)]:
        d_ = 0.7 if t0 == T_LAST else HOPDUR
        if t0 - 0.05 <= t < t0 + 0.08: squash -= 0.12*win(t, t0-0.05, t0+0.08, 0.03, 0.05)*(h/0.5)   # jolt: stretch tall
        if t0 + d_ <= t < t0 + d_ + 0.3: squash += (0.08 + 0.1*h)*(1 - ss((t - t0 - d_)/0.3))     # landing squash
    # hold breath: puff up wide and round, tremble
    puff = ss((t - T_HOLD)/0.45)*(1 - ss((t - T_REL)/0.25))
    trem = 0.012*math.sin(t*55)*puff
    breathe = 0.02*math.sin(t*2.4)*(1 - puff)
    # relief after release: little exhale sag
    sag = 0.05*win(t, T_REL, T_REL + 0.9, 0.1, 0.4)
    sx = 1 + squash + 0.22*puff + trem + breathe*0.5 + sag
    sz = 1 - squash + 0.06*puff - trem + breathe - sag
    root.scale = (sx, sx, sz)
    # last hic: tumble a full flip? keep it cute: a wobbly tilt in the air
    tilt = 0.25*math.sin(math.pi*min(1, max(0, (t - T_LAST)/0.7))) if t >= T_LAST else 0.0
    wob = 0.04*math.sin(t*1.3)
    for t0, h in HICS:
        if t0 + HOPDUR <= t < t0 + HOPDUR + 0.5: wob += 0.06*h*math.sin((t - t0 - HOPDUR)*20)*math.exp(-(t - t0 - HOPDUR)*6)
    root.location = (0, 0, hz)
    root.rotation_euler = (0, wob + tilt, 0)
    bpy.context.view_layer.update()
    # eyes: pop wide on each hic, squeezed shut while holding the breath, peek one eye open at release
    wide = 0.0
    for t0, h in HICS + [(T_LAST, 0.95)]: wide = max(wide, win(t, t0 - 0.02, t0 + 0.4, 0.03, 0.2))
    shut = win(t, T_HOLD + 0.1, T_REL + 0.05, 0.12, 0.1)
    blink = max(win(t, 3.05, 3.2, 0.06, 0.06), win(t, 5.85, 6.0, 0.06, 0.06), win(t, 8.0, 8.15, 0.06, 0.06))
    ez = max(0.06, (1 + 0.18*wide)*(1 - max(shut, 0.95*blink)))
    look_up = 0.07*win(t, 5.5, 6.4, 0.2, 0.2)          # "did it work?" glance up
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.08*wide, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + 0.05*math.sin(t*0.9)*(1 - puff)
        e.location.z = 1.08 + look_up
    # ears: shoot up on every hic, droop a little while puffing, happy wiggle after release
    perk = 0.0
    for t0, h in HICS + [(T_LAST, 0.95)]:
        if t >= t0: perk += 0.45*math.exp(-(t - t0)*5)*math.cos((t - t0)*22)
    droop = -0.12*puff
    wg = 0.16*math.sin(t*14)*win(t, T_REL + 0.2, T_LAST - 0.1, 0.1, 0.2)
    earL.rotation_euler = (0, -(perk + droop + wg), 0); earR.rotation_euler = (0, (perk + droop + wg), 0)
    # bubbles
    for o, tb, v in bubbles:
        if t < tb or t > tb + 1.6: o.hide_render = True; continue
        o.hide_render = False
        u = t - tb
        base = Vector((0.15, -0.3, 2.15 + hz))   # pops out above her head, never in front of the face
        o.location = base + Vector((v.x*u + 0.06*math.sin(u*9), v.y*u, 0.6*v.z*u - 0.2*u*u))
        k = min(1.0, u/0.12)*max(0.0, 1 - max(0.0, u - 0.9)/0.7); o.scale = (k, k, k)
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
