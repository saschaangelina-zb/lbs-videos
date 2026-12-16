# Day 008: Nomi can't handle compliments. Rule of three, direct to viewer:
# "You're cute, Nomi." -> shy blush + happy squint. "Like, REALLY cute." -> redder, ears perk, happy hop.
# "The CUTEST." -> overheats (glows pink, steam in compose), tries to hide her face – arms too short (running gag),
# then MELTS into a happy little blob: "…Thank you."
import bpy, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T1, T2, T3 = 0.15, 2.1, 4.0
T_HIDE, T_MELT, T_THX = 4.45, 5.75, 6.8

# arms on their own pivots (shoulders)
arms = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "body"
        and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

# blush cheeks (scale them up as she gets redder)
blushes = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "blush"]
bl_scale0 = {o.name: o.scale.copy() for o in blushes}
BLB = bpy.data.materials["blush"].node_tree.nodes["Principled BSDF"]
BOB = bpy.data.materials["body"].node_tree.nodes["Principled BSDF"]
BOB.inputs["Emission Color"].default_value = (1.0, 0.42, 0.68, 1)
pl0 = pl.energy
plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

def lerp(a, b, u): return a + (b - a)*u

def pose(t):
    # blush level 0..1 in three steps
    b = 0.33*ss((t - T1 - 0.25)/0.5) + 0.33*ss((t - T2 - 0.2)/0.5) + 0.34*ss((t - T3 - 0.15)/0.5)
    heat = ss((t - T3 - 0.1)/0.6)*(1 - 0.5*ss((t - T_THX)/1.0))   # pink glow peak
    for o in blushes:
        s0 = bl_scale0[o.name]; k = 1 + 0.9*b
        o.scale = (s0.x*k, s0.y*(1 + 0.8*b), s0.z*k)
    BLB.inputs["Emission Strength"].default_value = 0.5 + 2.0*b
    BLB.inputs["Base Color"].default_value = (1.0, lerp(0.55, 0.12, b), lerp(0.75, 0.3, b), 1)
    BLB.inputs["Emission Color"].default_value = (1.0, lerp(0.5, 0.1, b), lerp(0.75, 0.28, b), 1)
    BOB.inputs["Emission Strength"].default_value = 0.9*heat
    pl.energy = pl0 + 140*heat; pl.color = (lerp(0.8, 1.0, heat), lerp(0.6, 0.45, heat), lerp(1.0, 0.8, heat))
    # body: shy twist after compliment 1, happy hop after 2, tremble while overheating, melt into a blob
    twist = 0.16*math.sin((t - T1 - 0.4)*5.5)*win(t, T1 + 0.4, T2, 0.25, 0.3)
    hz = 0.0; sq = 0.0
    th = T2 + 0.45
    if th <= t < th + 0.55: hz = 0.32*math.sin(math.pi*(t - th)/0.55)
    if th - 0.15 <= t < th: sq += 0.1*ss((t - th + 0.15)/0.15)
    if th + 0.55 <= t < th + 0.9: sq += 0.12*math.exp(-(t - th - 0.55)*8)*math.cos((t - th - 0.55)*18)
    trem = 0.012*math.sin(t*55)*win(t, T3 + 0.2, T_MELT, 0.15, 0.1)
    melt = ss((t - T_MELT)/0.55)
    jig = 0.05*math.exp(-max(0, t - T_MELT - 0.5)*5)*math.sin((t - T_MELT - 0.5)*16)*(t > T_MELT + 0.5)
    breathe = 0.02*math.sin(t*2.6)*(1 - melt) + 0.012*math.sin(t*2.2)*melt
    sx = 1 + sq + 0.5*breathe + 0.24*melt + jig
    sz = 1 - sq + breathe - 0.36*melt - jig
    root.scale = (sx, sx*(1 + 0.1*melt), sz)
    root.rotation_euler = (0, trem, twist)
    root.location = (0, 0, hz)
    plo.location = (0, -0.2, hz + 0.1 + 0.85*sz)
    bpy.context.view_layer.update()
    # eyes: happy squint after each compliment, big sparkly eyes in between, squeezed shut while overheating/melted
    ez = 1.0; lz = 0.0; lx = 0.0
    if T1 + 0.3 <= t < T2: ez = 1.0 - 0.95*win(t, T1 + 0.35, T1 + 1.5, 0.1, 0.12)
    if T1 + 1.5 <= t < T2: lx = 0.06*ss((t - T1 - 1.5)/0.2)*(-1); lz = -0.03    # looks away, shy
    if T2 <= t < T3: ez = 1.15; lz = 0.02
    if T2 + 0.35 <= t < T3: ez = 1.15 - 1.1*win(t, T2 + 1.1, T3 - 0.1, 0.08, 0.1)
    if T3 <= t < T3 + 0.35: ez = 1.25                                       # big surprised eyes
    if t >= T3 + 0.35: ez = 0.06
    if t >= T_THX + 0.9: ez = 1.0 - 0.95*win(t, T_THX + 1.3, DUR + 1, 0.12, 0.05)  # peeks out once, closes again
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # arms: little happy flap on compliment 2, then try to cover the face – too short, they wiggle at the cheeks
    flap = 0.3*math.sin((t - T2)*20)*win(t, T2 + 0.3, T2 + 1.1, 0.1, 0.2)
    hide = win(t, T_HIDE, T_MELT + 0.4, 0.3, 0.35)
    wig = 0.05*math.sin(t*26)*hide
    for a_, sg in ((armL, -1), (armR, 1)):
        r_ = max(0.0, flap)
        a_.location = Vector((sg*(1.02 + 0.10*r_ - 0.10*hide), -0.35 - 0.04*r_ - 0.35*hide, 0.62 + 0.42*r_ + 0.34*hide + sg*wig))
        a_.rotation_euler = (-0.4*hide, -sg*0.7*r_ + sg*0.45*hide, 0)
    # ears: twitch on compliment 1, perk straight up on 2, quiver while overheating, droop flat when melted
    ear = 0.18*math.sin((t - T1 - 0.3)*28)*win(t, T1 + 0.3, T1 + 0.9, 0.05, 0.2)
    ear -= 0.25*win(t, T2 + 0.2, T3, 0.15, 0.3)
    ear += 0.06*math.sin(t*40)*win(t, T3 + 0.2, T_MELT, 0.1, 0.1)
    ear += 0.55*melt
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    for o in dust:
        ph, sp = dph[o.name]; b0 = dust0[o.name]
        o.location = (b0.x + 0.08*math.sin(t*sp + ph), b0.y, b0.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))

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
