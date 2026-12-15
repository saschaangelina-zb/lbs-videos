# Day 007: Nomi gets a tiny winter hat (running gag: too round for everything).
# Hat 1 lands, slides off her round head -> "Oops." Hat 2: she holds very still… slides off the other side -> "Nooo!"
# Try 3: ears down, hat 3 lands and STAYS -> "It stays!!" -> ears pop back up, fling the hat, it flips and lands tilted -> "Perfect fit!"
import bpy, math, random, os
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
# per hat: (drop start, land, slide start, slide end/fall start, floor land, side, floor x, floor y)
H1 = (0.1, 0.5, 1.15, 1.55, 1.85, -1)
H2 = (2.2, 2.6, 3.35, 3.75, 4.05, 1)
T_EARS = 4.35      # ears flatten
H3_DROP, H3_LAND = 4.6, 5.0
T_POPUP = 6.15     # ears spring up and fling the hat
T_FLIP_END = 6.85  # hat lands tilted
FLOOR = {-1: (-0.74, -1.25), 1: (0.74, -1.25)}

# ---- simple own props: tiny knit bobble hats (pink knit, cream brim + pompom)
KNIT = mat("knit", (0.85, 0.12, 0.32), rough=0.9)
CREAM = mat("cream", (0.96, 0.92, 0.86), rough=0.95)
for m_, sc_, st_ in ((KNIT, 90, 0.5), (CREAM, 140, 0.7)):
    nt_ = m_.node_tree; b_ = nt_.nodes["Principled BSDF"]
    b_.inputs["Sheen Weight"].default_value = 0.6; b_.inputs["Sheen Roughness"].default_value = 0.4
    nz = nt_.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = sc_; nz.inputs["Detail"].default_value = 6
    bp = nt_.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = st_
    nt_.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt_.links.new(bp.outputs["Normal"], b_.inputs["Normal"])

def make_hat(i):
    h = empty(f"hat{i}", (0, 0, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, segments=40, ring_count=20, location=(0, 0, 0))
    d_ = bpy.context.object
    for p_ in d_.data.polygons: p_.select = False
    for e_ in d_.data.edges: e_.select = False
    for v in d_.data.vertices: v.select = v.co.z < -0.01
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in d_.data.vertices: v.co.z *= 1.15
    smooth(d_, 1); d_.data.materials.append(KNIT)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3, minor_radius=0.075, location=(0, 0, 0.02))
    b_ = bpy.context.object; smooth(b_, 1); b_.data.materials.append(CREAM)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, segments=24, ring_count=12, location=(0, 0, 0.42))
    p_ = bpy.context.object; smooth(p_, 1); p_.data.materials.append(CREAM)
    bpy.context.view_layer.update()
    for o in (d_, b_, p_): parent_keep(o, h)
    h.location = (0, 0, 9); h.scale = (1.25, 1.25, 1.25)
    return h
hats = [make_hat(i) for i in range(3)]
bpy.context.view_layer.update()

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

def seat(sz, tilt=0.0, dx=0.0):
    return Vector((dx, -0.1, 1.92*sz - 0.01 - 0.05*abs(dx))), (0.15, tilt, 0)

def hat_pose(h, t, H, sz):
    t0, tl, ts, tf, tg, s = H
    if t < t0: return Vector((0, -0.1, 9)), (0, 0, 0)
    p, r = seat(sz)
    if t < tl:   # drop from above with a little spin
        u = (t - t0)/(tl - t0)
        return Vector((0, -0.1, p.z + 2.6*(1 - u*u))), (0.15, 0.0, 0.6*(1 - u))
    if t < ts:   # sits, tiny wobble after landing
        w = 0.12*math.exp(-(t - tl)*6)*math.sin((t - tl)*22)
        return p, (0.15, w + s*0.06*ss((t - ts + 0.35)/0.35), 0)
    if t < tf:   # slides down the round head, accelerating
        u = ((t - ts)/(tf - ts))**1.7; ph = 1.35*u
        return Vector((s*math.sin(ph), -0.1 - 0.2*u, 1 + 0.92*sz*math.cos(ph) - 0.08)), (0.15, s*ph, 0)
    fx, fy = FLOOR[s]
    ph = 1.35; x0 = s*math.sin(ph); z0 = 1 + 0.92*sz*math.cos(ph) - 0.08
    if t < tg:   # falls off to the floor in front of her
        u = (t - tf)/(tg - tf)
        x = x0 + (fx - x0)*u; y = -0.3 + (fy + 0.3)*u; z = z0 + (0.33 - z0)*u*u + 0.25*math.sin(math.pi*u)
        return Vector((x, y, z)), (0.15 + 0.3*u, s*(ph + (1.75 - ph)*u), 0)
    b = 0.06*abs(math.sin((t - tg)*14))*math.exp(-(t - tg)*7)
    return Vector((fx, fy, 0.33 + b)), (0.45, s*1.75, 0)

def hat3_pose(t, sz):
    if t < H3_DROP: return Vector((0, -0.1, 9)), (0, 0, 0)
    p, r = seat(sz)
    if t < H3_LAND:
        u = (t - H3_DROP)/(H3_LAND - H3_DROP)
        return Vector((0, -0.1, p.z + 2.6*(1 - u*u))), (0.15, 0.0, 0.6*(1 - u))
    if t < T_POPUP:
        w = 0.12*math.exp(-(t - H3_LAND)*6)*math.sin((t - H3_LAND)*22)
        return p, (0.15, w, 0)
    pf, rf = seat(sz, 0.32, 0.17)
    if t < T_FLIP_END:   # flung up, one forward flip, lands tilted
        u = (t - T_POPUP)/(T_FLIP_END - T_POPUP)
        loc = p.lerp(pf, u) + Vector((0, 0, 0.8*math.sin(math.pi*u)))
        return loc, (0.15 - 2*math.pi*ss(u), 0.32*u, 0.3*math.sin(math.pi*u))
    w = 0.1*math.exp(-(t - T_FLIP_END)*6)*math.sin((t - T_FLIP_END)*20)
    return pf, (0.15, 0.32 + w, 0)

def pose(t):
    # body: squash on each hat landing, very still in try 2, determined squat in try 3, happy bounce at the end
    sq = 0.0
    for tl in (H1[1], H2[1], H3_LAND, T_FLIP_END):
        if tl <= t < tl + 0.45: sq += 0.09*math.exp(-(t - tl)*8)*math.cos((t - tl)*20)
    sq += 0.07*win(t, T_EARS, T_POPUP, 0.2, 0.08)
    if T_POPUP <= t < T_POPUP + 0.4: sq -= 0.1*math.sin(math.pi*(t - T_POPUP)/0.4)
    still = win(t, H2[1] + 0.1, H2[2], 0.15, 0.05)
    breathe = 0.02*math.sin(t*2.6)*(1 - still)
    trem = 0.008*still*math.sin(t*60)
    sx = 1 + sq + 0.5*breathe; sz = 1 - sq + breathe
    sway = 0.05*math.sin((t - 7.0)*5)*win(t, 7.0, DUR + 1, 0.3, 0.1)
    root.scale = (sx, sx, sz)
    root.rotation_euler = (0, trem + sway, 0)
    root.location = (0, 0, 0)
    bpy.context.view_layer.update()
    # hats (world space)
    for h, H in ((hats[0], H1), (hats[1], H2)):
        loc, rot = hat_pose(h, t, H, sz); h.location = loc; h.rotation_euler = rot
    loc, rot = hat3_pose(t, sz)
    if t >= 7.0:  # sways with her
        loc = Matrix.Rotation(sway, 3, "Y") @ (loc - Vector((0, 0, 0))); rot = (rot[0], rot[1] + sway, rot[2])
    hats[2].location = loc; hats[2].rotation_euler = rot
    # eyes: happy blink when hat 1 lands, look up at the hat, follow it as it slides, squeeze shut "hold still",
    # wide surprised when it slides, proud closed eyes when hat 3 stays, big eyes on the fling, happy at the end
    ez = 1.0; lx = 0.0; lz = 0.0
    if 0.0 <= t < H1[2]:
        ez = 1.0 - 0.95*win(t, H1[1] + 0.05, H1[1] + 0.35, 0.06, 0.06); lz = 0.06*win(t, H1[1] + 0.35, H1[2] + 0.1, 0.1, 0.1)
    for H in (H1, H2):
        t0, tl, ts, tf, tg, s = H
        if ts <= t < tg + 0.4:
            u = min(1, (t - ts)/(tg - ts)); lx = 0.08*s*ss(u); lz = 0.06 - 0.14*ss(u); ez = 1.18
    if H2[0] <= t < H2[1] + 0.1: lz = 0.07; ez = 1.1
    if H2[1] + 0.1 <= t < H2[2]: lz = 0.06; ez = 1.0 - 0.9*win(t, H2[1] + 0.35, H2[2] - 0.05, 0.08, 0.05)
    if T_EARS - 0.2 <= t < H3_LAND: ez = 0.75; lz = 0.07       # determined, looking up
    if H3_LAND + 0.25 <= t < T_POPUP: ez = 0.06                 # proud, eyes closed
    if T_POPUP <= t < T_FLIP_END + 0.3: ez = 1.25; lz = 0.08*win(t, T_POPUP, T_FLIP_END + 0.3, 0.05, 0.2)
    if t >= T_FLIP_END + 0.5: ez = 1.0 - 0.95*win(t, T_FLIP_END + 0.55, T_FLIP_END + 1.3, 0.08, 0.1)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 + lx; e.location.z = 1.08 + lz
    # ears: twitch at landings, flatten outward for try 3, spring up with overshoot, happy wiggle
    ear = 0.0
    for tl in (H1[1], H2[1]):
        if tl <= t < tl + 0.5: ear += 0.2*math.exp(-(t - tl)*6)*math.sin((t - tl)*30)
    ear += 0.95*ss((t - T_EARS)/0.3)*(t < T_POPUP)
    if t >= T_POPUP:
        u = t - T_POPUP; ear += 0.95*math.exp(-u*7)*math.cos(u*22) - 0.0
        ear -= 0.25*math.sin(u*22)*math.exp(-u*5)
    ear += 0.12*math.sin((t - 7.0)*12)*win(t, 7.0, DUR + 1, 0.2, 0.1)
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
