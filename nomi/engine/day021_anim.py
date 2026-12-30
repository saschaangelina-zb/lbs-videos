# Day 021 (bath world, "Nomi in the human world"): Nomi's first bubble bath.
# A shiny soap bubble floats down in front of her – sparkly eyes "A floating crystal?!" – CHOMP – *POP!* – startled
# "…It vanished?!" – a second bubble lands on her head – she reaches up, "…Arms too short." – it pops by itself
# and leaves a fluffy foam hat – "…Bubble hat!" (happy giggle, hearts).
import bpy, bmesh, math, random, os, json
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
src = src.split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("bath")
NX = 0.0
DUR = 8.5; NF = int(FPS*DUR); sc.frame_end = NF
T_B1 = (0.0, 0.45)                      # bubble 1 floats down in front of her mouth
BITE = (1.15, 1.40)                     # chomp -> POP at T_POP1
T_POP1 = 1.38
T_VAN = 1.55                            # startled: "…It vanished?!"
T_B2 = (2.95, 3.45)                     # bubble 2 floats down onto her head
T_REACH = 3.75                          # arms up, can't reach: "…Arms too short."
T_POP2 = 5.45                           # pops by itself -> foam hat
T_END = 5.95                            # "…Bubble hat!"
B1R, B2R = 0.21, 0.24
B1P = Vector((NX, -1.36, 0.86))
B2P = Vector((NX, -0.25, 2.02 + B2R*0.85))

# own clearly visible soap-bubble shader: transparent centre, iridescent pink/cyan rim + glossy sheen
BUB = bpy.data.materials.new("bigbubble"); BUB.use_nodes = True; nt = BUB.node_tree; nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1.0, 0.55, 0.85, 1); cr.color_ramp.elements[1].color = (0.45, 0.95, 1.0, 1)
nt.links.new(nz.outputs["Fac"], cr.inputs["Fac"])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 3.0; nt.links.new(cr.outputs["Color"], em.inputs["Color"])
gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
ad = nt.nodes.new("ShaderNodeAddShader"); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(gl.outputs[0], ad.inputs[1])
tr = nt.nodes.new("ShaderNodeBsdfTransparent")
mix = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(lw.outputs["Facing"], mix.inputs["Fac"])
mp = nt.nodes.new("ShaderNodeMath"); mp.operation = "POWER"; mp.inputs[1].default_value = 1.6
nt.links.new(lw.outputs["Facing"], mp.inputs[0]); nt.links.new(mp.outputs[0], mix.inputs["Fac"])
nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(ad.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
FOAM = bpy.data.materials["foam"]
MOPEN = mat("mopen", (0.18, 0.04, 0.16), rough=0.4)
def sphere(r, loc, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=seg, ring_count=seg//2, location=loc)
    o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
b1 = sphere(B1R, (0, 0, 20), BUB); b2 = sphere(B2R, (0, 0, 20), BUB)

# foam hat (own spheres, foam material from the bath world), parented to root, grows on POP 2
hat = empty("foamhat", (NX, -0.22, 1.98))
rnd = random.Random(21)
for (x, y, z, r) in [(0, 0, 0.05, 0.30), (-0.26, 0.02, -0.04, 0.22), (0.27, -0.02, -0.03, 0.23), (0.0, -0.12, 0.28, 0.2),
                     (-0.12, 0.08, 0.36, 0.14), (0.14, 0.05, 0.42, 0.12), (0.05, -0.18, -0.08, 0.16)]:
    o = sphere(r, (NX + x, -0.22 + y, 1.98 + z), FOAM, 24); o.parent = hat; o.matrix_parent_inverse = hat.matrix_world.inverted()
bpy.context.view_layer.update(); parent_keep(hat, root); hat.scale = (0.001, 0.001, 0.001)

smile = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name == "mouth"][0]
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, segments=24, ring_count=12, location=(0, -0.95, 0.80))
mo = bpy.context.object; mo.scale = (1.0, 0.3, 0.85); smooth(mo, 1); mo.data.materials.append(MOPEN); mo.hide_render = True
bpy.context.view_layer.update(); parent_keep(mo, root)

arms = [o for o in sc.objects if o.type == "MESH" and abs(abs(o.matrix_world.translation.x) - 1.02) < 0.05 and abs(o.matrix_world.translation.z - 0.62) < 0.05]
print("arms found:", len(arms))
armL = empty("armL", (-1.02, -0.35, 0.62)); armR = empty("armR", (1.02, -0.35, 0.62))
bpy.context.view_layer.update()
parent_keep(armL, root); parent_keep(armR, root)
for o in arms: parent_keep(o, armL if o.matrix_world.translation.x < 0 else armR)
bpy.context.view_layer.update()

plo = [o for o in sc.objects if o.type == 'LIGHT' and o.data == pl][0]
cam_ = sc.camera
track = {}
def scr(P):
    p2 = world_to_camera_view(sc, cam_, P); return [round(p2.x*1080, 1), round((1 - p2.y)*1920, 1)]
for nm, P in (("B1", B1P), ("B2", B2P)): print(nm, "SCREEN", scr(P))

def pose(t):
    sq = 0.0; hz = 0.0; lean = 0.0; sway = 0.0
    bite = win(t, BITE[0] - 0.1, BITE[1] + 0.1, 0.12, 0.1)
    st = win(t, T_POP1, T_B2[0], 0.04, 0.35)                     # startled
    if T_POP1 <= t < T_POP1 + 0.6: hz += 0.16*math.sin(math.pi*min(1, (t - T_POP1)/0.45))*(t < T_POP1 + 0.45); sq += 0.05*math.exp(-(t - T_POP1)*6)
    reach = win(t, T_REACH - 0.15, T_POP2, 0.2, 0.1)
    if reach > 0: hz += 0.07*abs(math.sin((t - T_REACH)*7.5))*reach    # little hops while reaching
    if T_B2[1] <= t < T_B2[1] + 0.5: sq += 0.06*math.exp(-(t - T_B2[1])*8)*math.cos((t - T_B2[1])*20)
    if T_POP2 <= t < T_POP2 + 0.6: sq += 0.12*math.exp(-(t - T_POP2)*7)*math.cos((t - T_POP2)*18)
    if T_END + 0.2 <= t: sway += 0.07*math.sin((t - T_END - 0.2)*4.2)*ss((t - T_END - 0.2)/0.3)
    if T_VAN + 0.2 <= t < T_B2[0]: sway += 0.10*math.sin((t - T_VAN - 0.2)*4.0)*ss((t - T_VAN - 0.2)/0.3)   # looks around
    lean += -0.07*bite + 0.06*reach
    breathe = 0.02*math.sin(t*2.6)
    melt = 0.05*ss((t - T_END)/0.4) if t >= T_END else 0.0
    sx = 1 + sq*0.8 + 0.5*breathe + melt; sz = 1 - sq + breathe - 0.7*melt + 0.05*st
    root.scale = (sx, sx, sz); root.location = (NX, 0, hz)
    root.rotation_euler = (lean, sway, 0)
    plo.location = (NX, -0.2, hz + 0.1 + 0.85*sz)
    # ---------- bubble 1: floats down, wobbles in front of her mouth, POP when she chomps
    if t < T_POP1:
        u = min(1, (t - T_B1[0])/(T_B1[1] - T_B1[0])); p = B1P.lerp(Vector((NX + 0.25, -1.36, 3.6)), (1 - ss(u)))
        p.x += 0.04*math.sin(t*2.3); p.z += 0.04*math.sin(t*3.1) + hz
        p = p.lerp(Vector((NX, -1.18, 0.83 + hz)), bite)
        b1.location = p; w = 1 + 0.05*math.sin(t*9); b1.scale = (w, 2 - w, w)
    else: b1.location = (0, 0, 30)
    # ---------- bubble 2: floats down and rests on her head, pops by itself
    if t < T_B2[0]: b2.location = (0, 0, 30)
    elif t < T_POP2:
        u = min(1, (t - T_B2[0])/(T_B2[1] - T_B2[0])); top = root.matrix_world @ Vector((0, -0.25, 2.02))
        p = Vector((top.x, top.y, top.z + B2R*0.85)).lerp(Vector((NX - 0.3, -0.25, 4.2)), 1 - ss(u))
        p.x += 0.03*math.sin(t*2.0)
        b2.location = p; w = 1 + 0.06*math.sin(t*8); b2.scale = (w, w, 2 - w)
        if t > T_POP2 - 0.35: k = 1 + 0.25*ss((t - T_POP2 + 0.35)/0.35); b2.scale = (w*k, w*k, (2 - w)*k)   # swells before it pops
    else: b2.location = (0, 0, 30)
    # ---------- foam hat
    if t < T_POP2: hs = 0.001
    else:
        u = t - T_POP2; hs = min(1.0, u/0.08)*(1 + 0.25*math.exp(-u*7)*math.cos(u*22))
    hat.scale = (hs, hs, hs*(1 - 0.15*math.exp(-max(0, t - T_POP2)*7)))
    # ---------- mouth
    op = (BITE[0] - 0.1 <= t < T_POP1 + 0.05) or (T_POP1 + 0.1 <= t < T_POP1 + 0.9) or (T_POP2 + 0.05 <= t < T_POP2 + 0.5)
    mo.hide_render = not op; smile.hide_render = op
    mo.scale = (0.7, 0.3, 1.0) if (T_POP1 + 0.1 <= t < T_POP1 + 0.9 or T_POP2 <= t) else (1.0, 0.3, 0.9)
    # ---------- arms
    r_ = 0.32 + 0.4*win(t, 0.3, 1.1, 0.2, 0.2) + 0.3*bite + 0.25*st
    if reach > 0: r_ = r_*(1 - reach) + reach*(1.05 + 0.12*math.sin((t - T_REACH)*15))
    if T_END + 0.2 <= t: r_ = 0.45 + 0.08*math.sin((t - T_END)*6)
    for a_, sg in ((armL, -1), (armR, 1)):
        a_.location = Vector((sg*(1.02 + 0.10*r_ - 0.03*bite), -0.35 - 0.06*r_ - 0.2*bite, 0.62 + 0.42*r_))
        a_.rotation_euler = (0, -sg*0.7*r_, 0)
    # ---------- eyes
    ez = 1.0; lx = 0.0; lz = -0.06; cross = 0.0
    if t < BITE[0] - 0.1: ez = 1.3; lz = -0.1; cross = 0.05*ss((t - 0.2)/0.3)          # sparkly + slightly cross-eyed: a crystal!
    if BITE[0] - 0.1 <= t < T_POP1 + 0.05: ez = 0.06
    if T_POP1 + 0.05 <= t < T_VAN + 0.2: ez = 1.45; lz = 0.0                             # startled
    if T_VAN + 0.2 <= t < T_B2[0]: ez = 1.25; lz = -0.02; lx = 0.06*math.sin((t - T_VAN - 0.2)*4.0)   # looks around for it
    if T_B2[0] <= t < T_REACH + 0.2: ez = 1.15; lz = 0.14; cross = 0.03                   # looks up at bubble 2
    if T_REACH + 0.2 <= t < T_POP2 - 0.1: ez = 1.05; lz = 0.12 if (t - T_REACH) < 0.9 else 0.0
    if T_POP2 - 0.1 <= t < T_POP2 + 0.35: ez = 0.06                                       # flinch
    if T_POP2 + 0.35 <= t < T_END + 0.15: ez = 1.35; lz = 0.14                            # looks up at the hat
    if T_END + 0.15 <= t < 7.5: ez = 0.06                                                 # happy closed eyes
    if 7.5 <= t: ez = 1.2; lz = 0.02
    if t >= 8.05: ez = 1.2 - 1.15*win(t, 8.05, 8.23, 0.06, 0.06)
    ez = max(0.06, ez)
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1 + 0.04*(ez > 1.1), 1, ez)
        for c_ in e.children: c_.hide_render = ez <= 0.3
        e.location.x = sgn*(0.38 - cross) + lx; e.location.z = 1.08 + lz
    # ---------- ears
    ear = 0.0
    if T_POP1 <= t < T_POP1 + 0.9: ear += -0.4*math.exp(-(t - T_POP1)*4) + 0.3*math.exp(-(t - T_POP1)*5)*math.sin((t - T_POP1)*32)
    if T_POP2 <= t < T_POP2 + 0.9: ear += 0.4*math.exp(-(t - T_POP2)*5)*math.sin((t - T_POP2)*30)
    if reach > 0: ear += 0.12*math.sin((t - T_REACH)*15)*reach
    if t >= T_END + 0.3: ear += 0.1*math.sin((t - T_END)*8)
    earL.rotation_euler = (0, -ear, 0); earR.rotation_euler = (0, ear, 0)
    world_tick(t)
    bpy.context.view_layer.update()
    return {"b1": scr(Vector(b1.matrix_world.translation)) if t < T_POP1 else scr(Vector((NX, -1.18, 0.83))),
            "b2": scr(Vector(b2.matrix_world.translation)) if T_B2[0] <= t < T_POP2 else scr(root.matrix_world @ Vector((0, -0.25, 2.25))),
            "mouth": scr(root.matrix_world @ Vector((0, -0.97, 0.82))), "head": scr(root.matrix_world @ Vector((0, -0.3, 1.9)))}

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
START = int(os.environ.get("START", "1"))
STEP = int(os.environ.get("STEP", "1")); OFF = int(os.environ.get("OFF", "0"))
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
