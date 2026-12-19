# Day 010: Snowball fight with YOU (the viewer throws from the camera).
# Ball 1 SPLATS on her face (0.4 s) -> snow slides off -> "Hey!"
# Ball 2: she ducks flat, it whooshes over her head -> pops up smug "Missed me!"
# Her turn: a snowball pops into her stubby arm, big wind-up, throw ... it plops right in front of her -> "…Arms too short."
# Ball 3 lands on top of her head like a snow hat -> she giggles, happy hop -> "Okay… You win!"
import bpy, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
B1 = (0.0, 0.4)          # fly start, hit (face)
T_HEY = 1.45
B2 = (2.1, 2.55, 3.0)    # fly start, passes over her head, gone
T_DUCK0, T_DUCK1 = 2.2, 2.75
T_MISS = 2.95
T_SCOOP = 3.65           # ball appears in her arm
T_WIND, T_THROW, T_PLOP = 4.0, 4.5, 4.85
T_SHORT = 5.15
B3 = (6.0, 6.45)         # fly start, lands on her head
T_GIG, T_HOP = 6.85, 7.25

SNOW = mat("snow", (0.93, 0.95, 1.0), rough=0.85, sss=0.3, sss_col=(0.7, 0.8, 1.0))
nt_ = SNOW.node_tree; b_ = nt_.nodes["Principled BSDF"]
b_.inputs["Sheen Weight"].default_value = 0.5; b_.inputs["Sheen Roughness"].default_value = 0.4
nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 6
bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.3
nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])

def ball(name, r, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg//2, location=(0, 0, 9))
    o = bpy.context.object; o.name = name; smooth(o, 1); o.data.materials.append(SNOW); return o
balls = [ball(f"sb{i}", 0.15) for i in range(3)]
mine = ball("mine", 0.13)
splat = ball("splat", 0.27)          # flattened snow on her face
cap = ball("cap", 0.33)              # snow hat from ball 3
crumbs = [ball(f"cr{i}", random.Random(i).uniform(0.03, 0.055), 12) for i in range(12)]
rnd = random.Random(10)
cdir = [Vector((rnd.uniform(-1, 1), rnd.uniform(-0.9, -0.2), rnd.uniform(0.2, 1.2))) for _ in crumbs]

# arms on their own pivots (from day 006)
arms = []
for o in list(sc.objects):
    if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "body":
        mw = o.matrix_world.translation
        if abs(abs(mw.x) - 1.02) < 0.05 and abs(mw.z - 0.62) < 0.05: arms.append(o)
if len(arms) != 2:
    arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_loc0 = cam.location.copy()
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
bpy.context.view_layer.update()

def fly(t, t0, t1, p0, p1, arc):
    u = (t - t0)/(t1 - t0); p = p0.lerp(p1, u); p.z += arc*4*u*(1 - u); return p
def park(o): o.location = (0, 0, 9)

def pose(t):
    # ---------- viewer's snowballs
    P_HIT1 = Vector((-0.22, -0.95, 1.12))
    b = balls[0]
    if B1[0] <= t < B1[1]: b.location = fly(t, B1[0], B1[1], Vector((0.5, -6.2, 0.9)), P_HIT1, 0.35); b.rotation_euler = (t*9, t*4, 0)
    else: park(b)
    b = balls[1]
    if B2[0] <= t < B2[2]:
        u = (t - B2[0])/(B2[2] - B2[0])
        b.location = fly(t, B2[0], B2[2], Vector((-0.4, -6.2, 1.0)), Vector((0.35, 5.0, 1.3)), 0.4)
    else: park(b)
    b = balls[2]
    P_CAP = Vector((0.0, -0.05, 2.02))
    if B3[0] <= t < B3[1]: b.location = fly(t, B3[0], B3[1], Vector((-0.3, -6.2, 1.3)), P_CAP, 1.4)
    else: park(b)
    # ---------- Nomi body
    sq = 0.0; hz = 0.0; lean = 0.0; turn = 0.0
    for th, a in ((B1[1], 0.11), (B3[1], 0.09)):
        if th <= t < th + 0.6: sq += a*math.exp(-(t - th)*7)*math.cos((t - th)*20)
    if B1[1] <= t < B1[1] + 0.9: lean -= 0.16*math.exp(-(t - B1[1])*4)
    if 1.2 <= t < 1.55: turn = 0.12*math.sin((t - 1.2)*55)*math.sin(math.pi*(t - 1.2)/0.35)    # shake the snow off
    duck = 0.0
    if T_DUCK0 <= t < T_DUCK1 + 0.3:
        duck = ss((t - T_DUCK0)/0.12) if t < T_DUCK1 else 1 - ss((t - T_DUCK1)/0.15)
        if t >= T_DUCK1 + 0.15: sq -= 0.08*math.sin(math.pi*(t - T_DUCK1 - 0.15)/0.15)
    sq += 0.32*duck
    if T_MISS <= t < T_MISS + 0.6: lean += 0.06*ss((t - T_MISS)/0.2)*(1 - ss((t - T_MISS - 0.4)/0.2))    # proud chest-out
    # wind-up and throw
    if T_WIND <= t < T_THROW: lean -= 0.16*ss((t - T_WIND)/(T_THROW - T_WIND)); turn += 0.18*ss((t - T_WIND)/0.4)
    if T_THROW <= t < T_THROW + 0.7:
        u = t - T_THROW; lean += -0.16*math.exp(-u*12) + 0.12*math.sin(min(u, 0.35)/0.35*math.pi)*math.exp(-u*3)
        turn += 0.18*math.exp(-u*9) - 0.12*math.sin(u*14)*math.exp(-u*5)
    if T_PLOP + 0.1 <= t < 6.0: sq += 0.04*win(t, T_PLOP + 0.1, 6.0, 0.3, 0.2)       # deflates a little
    # happy giggle + hop
    if T_GIG <= t < T_HOP - 0.15: sq += 0.035*math.sin((t - T_GIG)*28)
    if T_HOP - 0.15 <= t < T_HOP: sq += 0.1*ss((t - (T_HOP - 0.15))/0.15)
    if T_HOP <= t < T_HOP + 0.5: hz = 0.45*math.sin(math.pi*(t - T_HOP)/0.5)
    if T_HOP + 0.5 <= t < T_HOP + 0.75: sq += 0.12*(1 - ss((t - T_HOP - 0.5)/0.25))
    sway = 0.05*math.sin((t - 7.9)*5)*win(t, 7.9, DUR + 1, 0.3, 0.1)
    breathe = 0.02*math.sin(t*2.6)*(1 - duck)
    sx = 1 + sq*0.8 + 0.5*breathe; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (0, 0, hz)
    root.rotation_euler = (lean, sway, turn)
    plo.location = (0, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- splat on her face (ball 1), slides down, drops off
    if B1[1] <= t < 1.6:
        u = t - B1[1]; k = 1 - math.exp(-u*25)
        slide = 0.25*ss((u - 0.35)/0.6)
        z = (P_HIT1.z - slide)*sz + hz
        if t >= 1.2:     # shaken off: falls to the floor
            v = (t - 1.2)/0.4; z = z - (z - 0.08)*v*v
        splat.location = (P_HIT1.x*sx, -0.93*sx + 0.02*ss((t - 1.2)/0.3), z)
        splat.scale = (1.45*k, 0.4, 1.2*k - 0.15*ss((t - 1.2)/0.4))
    elif t >= 1.6:
        splat.location = (P_HIT1.x - 0.05, -1.15, 0.05); splat.scale = (1.05, 0.9, 0.5)   # little pile on the floor
    else: park(splat)
    # crumbs at the hits
    for i, c in enumerate(crumbs):
        th, pc = (B1[1], P_HIT1) if i < 8 else (B3[1], P_CAP)
        u = t - th
        if 0 <= u < 0.7:
            d = cdir[i]
            p = pc + Vector((d.x*1.2*u, d.y*1.0*u, d.z*1.8*u - 4.5*u*u))
            if p.z < 0.04: p.z = 0.04
            c.location = p; s_ = 1 - ss((u - 0.45)/0.25); c.scale = (s_, s_, s_)
        else: park(c)
    # snow hat (ball 3)
    if t >= B3[1]:
        u = t - B3[1]; k = 1 - math.exp(-u*20)*math.cos(u*16)
        cap.location = (0.0, -0.05, hz + 1.93*sz + 0.03)
        cap.scale = (1.15*(0.6 + 0.4*k)*sx, 1.1*sx, 0.5*(1.6 - 0.6*k))
        cap.rotation_euler = (0, sway*1.5 + 0.08*math.sin(u*14)*math.exp(-u*3), 0)
    else: park(cap)
    # ---------- arms: one arm up to hold her snowball, throw swing, then flop; happy flaps at the end
    rR = 0.0; rL = 0.0
    if T_SCOOP - 0.2 <= t < T_THROW: rR = 1.1*ss((t - T_SCOOP + 0.2)/0.3) + 0.25*ss((t - T_WIND)/0.4)
    if T_THROW <= t < T_THROW + 0.6: rR = 1.35 - 1.6*ss((t - T_THROW)/0.18) + 0.25*ss((t - T_THROW - 0.2)/0.4)
    if 1.4 <= t < 1.9: rL = rR = 0.5*win(t, 1.4, 1.9, 0.1, 0.2)                 # "Hey!" arms up
    if T_GIG <= t: f = 0.35 + 0.25*math.sin((t - T_GIG)*20); rL = f; rR = f
    for a_, sg, r_ in ((armL, -1, rL), (armR, 1, rR)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # her snowball: in the right arm, thrown, plops just in front of her
    P_HAND = Vector((1.18, -0.5, 1.12))
    if T_SCOOP <= t < T_THROW + 0.05:
        u = t - T_SCOOP; k = 1 - math.exp(-u*12)*math.cos(u*18)
        hw = Vector((1.02 + 0.10*rR + 0.12, -0.35 - 0.06*rR - 0.2, 0.62 + 0.42*rR + 0.2))
        mine.location = Vector((hw.x*sx, hw.y, hw.z*sz + hz)); mine.scale = (k, k, k)
    elif t >= T_THROW + 0.05:
        p0 = Vector((1.05, -0.7, 0.95)); pl_ = Vector((0.72, -1.3, 0.13))
        if t < T_PLOP: mine.location = fly(t, T_THROW + 0.05, T_PLOP, p0, pl_, 0.25); mine.scale = (1, 1, 1)
        else:
            u = t - T_PLOP; sqm = 0.3*math.exp(-u*10)*math.cos(u*22)
            roll = 0.08*(1 - math.exp(-u*5))
            mine.location = (pl_.x - roll*0.3, pl_.y - roll, 0.13*(1 - sqm)); mine.scale = (1 + sqm*0.6, 1 + sqm*0.6, 1 - sqm)
            mine.rotation_euler = (roll/0.13, 0, 0)
    else: park(mine)
    # camera: tiny shake on the face hit
    sh = 0.03*math.exp(-(t - B1[1])*9) if t >= B1[1] else 0.0
    cam.location = cam_loc0 + Vector((sh*math.sin(t*90), 0, sh*math.cos(t*77)))
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = 0.0
    if t < B1[1]: ez = 1.0 + 0.25*ss(t/0.3); lz = -0.02     # sees it coming
    if B1[1] <= t < 1.25: ez = 0.06                          # squeezed shut under the snow
    if 1.25 <= t < 2.1: ez = 1.25 if t < 1.9 else 1.05        # "Hey!" big eyes
    if 2.1 <= t < T_DUCK0: ez = 1.25
    if T_DUCK0 <= t < T_DUCK1 + 0.1: ez = 0.06
    if T_DUCK1 + 0.1 <= t < T_SCOOP - 0.2:                    # smug half-lidded
        ez = 0.45; lx = 0.05*math.sin((t - T_MISS)*3)
    if T_SCOOP - 0.2 <= t < T_WIND: ez = 1.1; lx = 0.07; lz = 0.05         # looks at her snowball
    if T_WIND <= t < T_THROW + 0.1: ez = 0.75; lz = 0.02                   # determined
    if T_THROW + 0.1 <= t < 6.0:                                            # follows it down ... stares
        u = min(1, (t - T_THROW - 0.1)/0.35); ez = 1.15; lx = 0.06*ss(u); lz = -0.08*ss(u)
        ez -= 0.95*win(t, 5.6, 5.78, 0.06, 0.06)
    if 6.0 <= t < B3[1]: ez = 1.2; lz = 0.06*ss((t - 6.0)/0.3)            # looks up – incoming!
    if B3[1] <= t: ez = 0.06                                               # happy giggle (closed arcs)
    if t >= 7.95: ez = 1.0 - 0.95*win(t, 8.0, 8.25, 0.06, 0.06)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = 0.0
    for th in (B1[1], B3[1]):
        if th <= t < th + 0.8: ear += 0.7*math.exp(-(t - th)*5)
    ear += 0.8*duck
    if T_DUCK1 <= t < T_DUCK1 + 0.8: u = t - T_DUCK1; ear += -0.35*math.sin(u*22)*math.exp(-u*5)
    if 1.3 <= t < 1.9: ear -= 0.25*win(t, 1.3, 1.9, 0.08, 0.2)
    if T_PLOP + 0.2 <= t < 6.05: ear += 0.7*win(t, T_PLOP + 0.2, 6.05, 0.35, 0.15)   # sad droop
    if t >= T_GIG: ear += 0.12*math.sin((t - T_GIG)*12)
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
