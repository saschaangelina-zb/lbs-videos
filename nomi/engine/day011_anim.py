# Day 011: Nomi wants to put the star on top of her (very tall) Christmas tree – arms too short, so she throws it.
# Tree drops in. Throw 1: not high enough, star falls back into her arms -> "Almost…"
# Throw 2 (with a hop): star lands on top, wobbles … tips off and bonks her head -> "Nooo!"
# Ears down, "One more try…" – mega hop, star flies out of frame … falls … and lands on HER head.
# Tree lights twinkle on, her star glows -> "…I'm the star now!"
import bpy, bmesh, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

NX = -0.32                          # Nomi stands a little left to make room for the tree
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
TX, TY = 0.78, -1.2                 # tree spot (in front of her right side)
T_T0, T_T1 = 0.05, 0.4              # tree drop
TH1 = (0.95, 1.2, 1.85)             # wind-up, release, back in arms
T_ALM = 1.9
TH2 = (2.45, 2.75, 3.2)             # wind-up, release, lands on top
T_TIP, T_BONK, T_CATCH = 3.65, 4.0, 4.3
T_EARS = 4.55
TH3 = (5.0, 5.3, 5.75, 6.35)        # wind-up, release, out of frame (top), lands on her head
T_LIGHTS = 6.45; T_GIG = 6.9

# ---------- materials
PINE = mat("pine", (0.05, 0.32, 0.2), rough=0.7)
nt_ = PINE.node_tree; b_ = nt_.nodes["Principled BSDF"]
b_.inputs["Sheen Weight"].default_value = 0.6; b_.inputs["Sheen Roughness"].default_value = 0.4
nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 45; nz.inputs["Detail"].default_value = 8
bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5
nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])
TRUNK = mat("trunk", (0.25, 0.13, 0.08), rough=0.8)
GOLD = mat("gold", (1.0, 0.78, 0.25), rough=0.25, emit=(1.0, 0.75, 0.2), emit_s=1.2)
ORN = [mat(f"orn{i}", c, rough=0.2, emit=c, emit_s=0.3) for i, c in
       enumerate(((1.0, 0.35, 0.6), (0.2, 0.9, 0.9), (1.0, 0.8, 0.3), (0.7, 0.5, 1.0)))]
def emit_node(m): return m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]

# ---------- tree (own primitives): trunk + three cones + ornaments
tree = empty("tree", (TX, TY, 0))
parts = []
bpy.ops.mesh.primitive_cylinder_add(radius=0.09, depth=0.25, location=(TX, TY, 0.125))
o = bpy.context.object; o.data.materials.append(TRUNK); parts.append(o)
CONES = ((0.2, 0.42, 0.85), (0.72, 0.33, 0.75), (1.2, 0.24, 0.72))
for z0, r, h in CONES:
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=0.02, depth=h, location=(TX, TY, z0 + h/2))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(PINE); parts.append(o)
TOP = Vector((TX, TY, 1.2 + 0.72))
rnd = random.Random(11)
orns = []
for k, (z0, r, h) in enumerate(CONES):
    for j in range(5 - k):
        fz = rnd.uniform(0.15, 0.55); a = rnd.uniform(-2.6, -0.5) if j % 2 else rnd.uniform(-2.0, -1.1)
        rr = r*(1 - fz) + 0.03; z = z0 + h*fz
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, segments=16, ring_count=8,
                                             location=(TX + rr*math.cos(a), TY + rr*math.sin(a), z))
        o = bpy.context.object; smooth(o, 1); m = ORN[(k*3 + j) % 4]; o.data.materials.append(m); parts.append(o); orns.append(o)
bpy.context.view_layer.update()
for o in parts: parent_keep(o, tree)
bpy.context.view_layer.update()

# ---------- star: flat 5-point star in the XZ plane (faces the camera), extruded
def make_star(name, r=0.24, ri=0.1, d=0.08):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs_f = []; vs_b = []
    for k in range(10):
        a = math.pi/2 + k*math.pi/5; rr = r if k % 2 == 0 else ri
        vs_f.append(bm.verts.new((rr*math.cos(a), -d/2, rr*math.sin(a))))
        vs_b.append(bm.verts.new((rr*math.cos(a), d/2, rr*math.sin(a))))
    cf = bm.verts.new((0, -d, 0)); cb = bm.verts.new((0, d, 0))     # puffy centre
    for k in range(10):
        k2 = (k + 1) % 10
        bm.faces.new((cf, vs_f[k2], vs_f[k])); bm.faces.new((cb, vs_b[k], vs_b[k2]))
        bm.faces.new((vs_f[k], vs_f[k2], vs_b[k2], vs_b[k]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = 0.012; bv.segments = 2
    o.data.materials.append(GOLD); return o
star = make_star("star")

# arms on their own pivots (from day 006/010)
arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}
bpy.context.view_layer.update()

def fly(t, t0, t1, p0, p1, arc):
    u = (t - t0)/(t1 - t0); p = p0.lerp(p1, u); p.z += arc*4*u*(1 - u); return p

def pose(t):
    # ---------- tree drops in
    if t < T_T0: tree.location = (TX, TY, 9); tree.scale = (1, 1, 1)
    elif t < T_T1:
        u = (t - T_T0)/(T_T1 - T_T0); tree.location = (TX, TY, 3.0*(1 - u*u)); tree.scale = (1, 1, 1)
    else:
        u = t - T_T1; sq = 0.12*math.exp(-u*8)*math.cos(u*22)
        tree.location = (TX, TY, 0); tree.scale = (1 + sq*0.5, 1 + sq*0.5, 1 - sq)
    # tree wobble when the star tips off
    tree.rotation_euler = (0, 0.03*math.exp(-(t - T_TIP)*5)*math.sin((t - T_TIP)*18) if t >= T_TIP else 0, 0)
    # ---------- Nomi body
    sq = 0.0; hz = 0.0; lean = 0.0; turn = 0.0
    if T_T1 <= t < T_T1 + 0.5: sq += 0.06*math.exp(-(t - T_T1)*8)*math.cos((t - T_T1)*20)
    # throws: squat (wind-up) then stretch/hop at release
    for (tw, tr), hop in (((TH1[0], TH1[1]), 0.0), ((TH2[0], TH2[1]), 0.35), ((TH3[0], TH3[1]), 0.85)):
        if tw <= t < tr: sq += (0.1 + 0.08*(hop > 0.5))*ss((t - tw)/(tr - tw))
        if tr <= t < tr + 0.12: sq += (0.1 + 0.08*(hop > 0.5))*(1 - ss((t - tr)/0.06)) - 0.08*math.sin(math.pi*(t - tr)/0.12)
        dur = 0.45 + 0.25*(hop > 0.5)
        if hop and tr <= t < tr + dur: hz = hop*math.sin(math.pi*(t - tr)/dur)
        if hop and tr + dur <= t < tr + dur + 0.3: sq += 0.12*(1 - ss((t - tr - dur)/0.3))
    if T_BONK <= t < T_BONK + 0.5: sq += 0.12*math.exp(-(t - T_BONK)*8)*math.cos((t - T_BONK)*22)
    if T_ALM - 0.05 <= t < 2.4: sq += 0.04*win(t, T_ALM - 0.05, 2.4, 0.2, 0.2)                  # little deflate
    sq += 0.06*win(t, T_EARS, TH3[0], 0.2, 0.05)                                             # determined crouch
    if TH3[3] <= t < TH3[3] + 0.5: sq += 0.1*math.exp(-(t - TH3[3])*8)*math.cos((t - TH3[3])*22)
    if T_GIG <= t: sq += 0.03*math.sin((t - T_GIG)*26)*win(t, T_GIG, 7.7, 0.1, 0.2)
    if T_TIP - 0.05 <= t < T_BONK: lean -= 0.05*ss((t - T_TIP + 0.05)/0.2)                   # leans back in horror
    sway = 0.05*math.sin((t - 7.6)*5)*win(t, 7.6, DUR + 1, 0.3, 0.1)
    turn = -0.12*win(t, 0.5, TH3[3], 0.4, 0.4)                                                # faces her tree a bit
    breathe = 0.02*math.sin(t*2.6)
    sx = 1 + sq*0.8 + 0.5*breathe; sz = 1 - sq + breathe
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, turn)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    HEAD = Vector((NX, -0.1, hz + 1.93*sz + 0.2))
    # ---------- arms: hold the star in front of the belly, fling up at each release
    r_ = 0.35
    for tw, tr in ((TH1[0], TH1[1]), (TH2[0], TH2[1]), (TH3[0], TH3[1])):
        if tw <= t < tr: r_ = 0.35 - 0.25*ss((t - tw)/(tr - tw))
        if tr <= t < tr + 0.5: r_ = 1.15*math.sin(math.pi*min(1, (t - tr)/0.25)/2)*(1 - ss((t - tr - 0.25)/0.25)) + 0.1
    if T_ALM <= t < 2.4: r_ = 0.25
    if T_TIP <= t < T_BONK: r_ = 0.9*ss((t - T_TIP)/0.15)                                    # "nooo" arms up
    if T_EARS <= t < TH3[0]: r_ = 0.2
    if TH3[1] + 0.5 <= t < TH3[3]: r_ = 0.6*win(t, TH3[1] + 0.5, TH3[3], 0.2, 0.1)
    if t >= TH3[3]:
        r_ = 0.2 + 0.7*ss((t - TH3[3] - 0.3)/0.3)
        if t >= T_GIG: r_ = 0.55 + 0.25*math.sin((t - T_GIG)*20)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_), -0.35 - 0.06*r_, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    HOLD = Vector((NX, -1.12, hz + 0.72*sz))
    # ---------- star
    spin = 0.0; s_ = 1.0
    P_TOP = TOP + Vector((0, 0, 0.13))
    if t < TH1[1]:
        p = HOLD.copy(); p.z += 0.04*math.sin(t*3)
        if t < 0.4: s_ = ss(t/0.4)
    elif t < TH1[2]:                                     # throw 1: straight up, not high enough, back in her arms
        p = fly(t, TH1[1], TH1[2], Vector((NX, -1.12, 0.8)), Vector((NX, -1.12, 0.72)), 1.0)
        p.x += 0.35*math.sin(math.pi*(t - TH1[1])/(TH1[2] - TH1[1])); spin = (t - TH1[1])*8
    elif t < TH2[1]:
        p = HOLD.copy(); u = t - TH1[2]
        p.z -= 0.06*math.exp(-u*9)*math.cos(u*20)
    elif t < TH2[2]:                                     # throw 2: reaches the top
        p = fly(t, TH2[1], TH2[2], Vector((NX, -1.12, 1.1)), P_TOP, 0.9); spin = (TH2[2] - t)*10
    elif t < T_TIP:                                      # wobbles on top ...
        u = t - TH2[2]; p = P_TOP.copy(); spin = 0.18*math.exp(-u*5)*math.sin(u*20) + 0.3*ss((t - T_TIP + 0.3)/0.3)
    elif t < T_BONK:                                     # ... tips off and bonks her head
        p = fly(t, T_TIP, T_BONK, P_TOP + Vector((-0.05, 0, 0)), HEAD + Vector((0.08, 0, 0)), 0.3)
        spin = 0.3 + (t - T_TIP)*12
    elif t < T_CATCH:
        p = fly(t, T_BONK, T_CATCH, HEAD + Vector((0.08, 0, 0)), HOLD, 0.35); spin = 4.5 + (t - T_BONK)*10
    elif t < TH3[1]:
        p = HOLD.copy(); u = t - T_CATCH; p.z -= 0.06*math.exp(-u*9)*math.cos(u*20); spin = 0
    elif t < TH3[2]:                                     # throw 3: way up, out of frame
        p = fly(t, TH3[1], TH3[2], Vector((NX, -1.12, 1.3)), Vector((NX + 0.25, -0.6, 4.8)), 0.4); spin = (t - TH3[1])*14
    elif t < TH3[3]:                                     # falls back down ... onto her head
        u = (t - TH3[2])/(TH3[3] - TH3[2]); p = Vector((NX, -0.1, 4.8 - (4.8 - HEAD.z)*u*u)); spin = 0.4*(1 - u)
    else:                                                # stuck on her head, glows
        u = t - TH3[3]; p = HEAD.copy(); p.z -= 0.05*math.exp(-u*9)*math.cos(u*20)
        spin = sway*1.3 + 0.12*math.exp(-u*4)*math.sin(u*16)
        s_ = 1 + 0.12*math.exp(-u*6)*math.cos(u*18)
    star.location = p; star.rotation_euler = (0, spin, 0); star.scale = (s_, s_, s_)
    glow = 1.2 + 8.0*ss((t - TH3[3])/0.4) + 1.0*math.sin(t*6)*(t > TH3[3] + 0.4)
    emit_node(GOLD).default_value = glow
    # tree lights twinkle on
    for i, m in enumerate(ORN):
        on = ss((t - T_LIGHTS - 0.1*i)/0.25)
        emit_node(m).default_value = 0.3 + on*(5.0 + 2.0*math.sin(t*7 + i*1.7))
    # ---------- eyes
    ez = 1.0; lx = 0.06; lz = 0.0
    if t < 0.4: ez = 1.0 + 0.2*ss(t/0.2); lz = 0.08 - 0.08*ss(t/0.4)
    if 0.45 <= t < TH1[0]: lx = 0.07; lz = 0.1                                   # looks up at the tall tree
    if TH1[0] <= t < TH1[1]: ez = 0.75
    if TH1[1] <= t < TH1[2]:
        u = math.sin(math.pi*(t - TH1[1])/(TH1[2] - TH1[1])); ez = 1.15; lz = -0.04 + 0.14*u; lx = 0.03
    if TH1[2] <= t < TH2[0]: lz = -0.06; lx = 0.0; ez = 1.0 - 0.95*win(t, 2.1, 2.28, 0.06, 0.06)
    if TH2[0] <= t < TH2[1]: ez = 0.7; lz = 0.05
    if TH2[1] <= t < T_TIP: ez = 1.2; lx = 0.08; lz = 0.12
    if TH2[2] + 0.1 <= t < T_TIP - 0.1: ez = 0.06                                 # proud, happy closed eyes
    if T_TIP - 0.1 <= t < T_BONK: ez = 1.3; lx = 0.06; lz = 0.12
    if T_BONK <= t < T_CATCH + 0.1: ez = 0.06
    if T_CATCH + 0.1 <= t < T_EARS: lz = -0.06; lx = 0.0
    if T_EARS <= t < TH3[1]: ez = 0.62; lx = 0.06; lz = 0.1                       # determined
    if TH3[1] <= t < TH3[3]: ez = 1.2; lx = 0.02; lz = 0.14                       # watches it fly … and fall
    if TH3[3] <= t < T_GIG: ez = 1.1; lx = 0.0; lz = 0.16                         # looks up at the star on her head
    if T_GIG <= t: ez = 0.06; lx = 0.0
    if t >= 7.75: ez = 1.0 - 0.95*win(t, 8.05, 8.25, 0.06, 0.06); lz = 0.02
    if TH3[3] <= t < TH3[3] + 0.12: ez = 0.06
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = 0.0
    for th in (T_T1, TH1[1], TH2[1], TH3[1]):
        if th <= t < th + 0.5: ear += 0.25*math.exp(-(t - th)*6)*math.sin((t - th)*30)
    if T_ALM <= t < 2.45: ear += 0.5*win(t, T_ALM, 2.45, 0.2, 0.15)
    if T_BONK <= t < T_BONK + 0.6: ear += 0.8*math.exp(-(t - T_BONK)*5)
    if T_CATCH <= t < TH3[1]: ear += 0.9*ss((t - T_EARS + 0.1)/0.3)
    if TH3[3] <= t: u = t - TH3[3]; ear += 0.6*math.exp(-u*7)*math.cos(u*22)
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
