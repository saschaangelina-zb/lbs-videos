# Nomi HD – detailed Nomi + detailed crystal cave (her underground home), Blender 5.3.
# Same proportions/colours as concept.py (lilac jelly body, teal diamond, plush ears, big glossy eyes, blush, smile),
# but with much more surface detail. Our Nomi is the hero; the other Nomis in the cave are recoloured copies.
# Run:  blender -b -P nomi_hd.py -- out.png   or   python3 nomi_hd.py out.png   (bpy module)
# Env:  RES=1080x1920  SAMPLES=96  GPU=1 (HIP/CUDA/OPTIX/METAL if present)  FUR=1  FRIEND_FUR=0  CAVE=1
#       NOMI_HD_NO_RENDER=1 -> only build the scene (for use from a day script / interactive Blender)
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix

ENV = lambda k, d: os.environ.get(k, d)
OUT = next((a for a in sys.argv[::-1] if a.endswith(".png")), "nomi_hd.png")
RES = [int(v) for v in ENV("RES", "720x1280").split("x")]
SAMPLES = int(ENV("SAMPLES", "64"))
FUR = ENV("FUR", "1") == "1"
FRIEND_FUR = ENV("FRIEND_FUR", "0") == "1"

def reset():
    bpy.ops.wm.read_homefile(use_empty=True, use_factory_startup=True)   # empty scene, keeps the user's preferences
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = SAMPLES
    sc.cycles.use_denoising = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.cycles.glossy_bounces = 4
    sc.cycles.sample_clamp_indirect = 3.0
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.film_transparent = False
    if ENV("GPU", "0") == "1":
        try:
            cp = bpy.context.preferences.addons["cycles"].preferences
            for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
                try:
                    cp.compute_device_type = t; cp.refresh_devices()
                    gpus = [d for d in cp.devices if d.type == t]
                    if gpus:
                        for d in cp.devices: d.use = d.type == t
                        sc.cycles.device = "GPU"; print("GPU", t, [d.name for d in gpus]); break
                except Exception: pass
        except Exception as ex: print("GPU setup failed", ex)
    return sc

# ------------------------------------------------------------------ material helpers
def P(m): return m.node_tree.nodes["Principled BSDF"]

def mat(name, base, rough=0.5, sss=0.0, sss_col=None, emit=None, emit_s=0.0, trans=0.0, coat=0.0, ior=1.45, sheen=0.0, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = P(m)
    b.inputs["Base Color"].default_value = (*base, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["IOR"].default_value = ior
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_col or (1.0, 0.6, 1.0)
        b.inputs["Subsurface Scale"].default_value = 0.25
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_s
    if trans: b.inputs["Transmission Weight"].default_value = trans
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    if sheen: b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.35
    return m

def node(m, kind, **inputs):
    n = m.node_tree.nodes.new(kind)
    for k, v in inputs.items():
        if k in n.inputs: n.inputs[k].default_value = v
        else: setattr(n, k, v)
    return n

def link(m, a, b): m.node_tree.links.new(a, b)

def ramp(m, fac, stops, interp="LINEAR"):
    r = m.node_tree.nodes.new("ShaderNodeValToRGB"); el = r.color_ramp.elements
    while len(el) < len(stops): el.new(0.5)
    for e, (p, c) in zip(el, stops): e.position = p; e.color = (*c, 1) if len(c) == 3 else c
    r.color_ramp.interpolation = interp; link(m, fac, r.inputs["Fac"]); return r

def bump(m, height_out, strength, dist=0.02, normal_in=None):
    bp = node(m, "ShaderNodeBump", Strength=strength, Distance=dist)
    link(m, height_out, bp.inputs["Height"])
    if normal_in is not None: link(m, normal_in, bp.inputs["Normal"])
    return bp

def coord(m, kind="Object"):
    return node(m, "ShaderNodeTexCoord").outputs[kind]

def smooth(o, lv=2):
    md = o.modifiers.new("s", "SUBSURF"); md.levels = min(lv, 2); md.render_levels = lv
    for p in o.data.polygons: p.use_smooth = True
    return o

def uvs(name, r, loc, segs=64, rings=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=segs, ring_count=rings, location=loc)
    o = bpy.context.view_layer.objects.active; o.name = name; return o

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent: e.parent = parent
    return e

def parent_keep(o, p):
    bpy.context.view_layer.update()
    mw = o.matrix_world.copy(); o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted(); o.matrix_world = mw

# ------------------------------------------------------------------ Nomi HD
def nomi_materials(tag, col, gem):
    """Body: lilac jelly with SSS, a soft darker underside, fine jelly micro-bumps and a clear coat."""
    dark = tuple(c*0.9 for c in col); light = tuple(min(1, c*1.1 + 0.1) for c in col); col_ = tuple(min(1, c*1.05) for c in col)
    body = mat(f"body{tag}", col, rough=0.42, sss=0.55, sss_col=(0.95, 0.6, 1.0), coat=0.3, sheen=0.15)
    b = P(body)
    gz = node(body, "ShaderNodeSeparateXYZ"); link(body, coord(body, "Object"), gz.inputs[0])
    r = ramp(body, gz.outputs["Z"], [(0.0, dark), (0.55, col_), (1.0, light)])
    mr = node(body, "ShaderNodeMapRange", **{"From Min": 0.0, "From Max": 2.0}); link(body, gz.outputs["Z"], mr.inputs["Value"])
    link(body, mr.outputs["Result"], r.inputs["Fac"])
    link(body, r.outputs["Color"], b.inputs["Base Color"])
    nz = node(body, "ShaderNodeTexNoise", Scale=38.0, Detail=6.0, Roughness=0.55); link(body, coord(body, "Object"), nz.inputs["Vector"])
    vo = node(body, "ShaderNodeTexVoronoi", Scale=14.0); link(body, coord(body, "Object"), vo.inputs["Vector"])
    mx = node(body, "ShaderNodeMath", operation="ADD"); mx.inputs[1].default_value = 0
    m2 = node(body, "ShaderNodeMath", operation="MULTIPLY"); m2.inputs[1].default_value = 0.35
    link(body, vo.outputs["Distance"], m2.inputs[0]); link(body, nz.outputs["Fac"], mx.inputs[0]); link(body, m2.outputs[0], mx.inputs[1])
    bp = bump(body, mx.outputs[0], 0.08, 0.01); link(body, bp.outputs["Normal"], b.inputs["Normal"])
    # coat stays smooth (glossy jelly skin over the micro-bumps)
    rough_n = node(body, "ShaderNodeTexNoise", Scale=5.0, Detail=3.0); link(body, coord(body, "Object"), rough_n.inputs["Vector"])
    rr = ramp(body, rough_n.outputs["Fac"], [(0.35, (0.34, 0.34, 0.34)), (0.7, (0.5, 0.5, 0.5))])
    link(body, rr.outputs["Color"], b.inputs["Roughness"])
    # faint inner glow at grazing angles (jelly light bleeding through the rim)
    lw = node(body, "ShaderNodeLayerWeight", Blend=0.35)
    er = ramp(body, lw.outputs["Facing"], [(0.55, (0, 0, 0)), (1.0, light)])
    link(body, er.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.25

    shell = mat(f"shell{tag}", light, rough=0.22, trans=0.985, coat=0.25, ior=1.33)
    fur = mat(f"fur{tag}", tuple(min(1, c*1.06) for c in col), rough=0.55, sheen=1.0)
    ear = mat(f"ear{tag}", tuple(c*0.98 for c in col), rough=0.6, sss=0.5, sss_col=(0.9, 0.6, 1.0), sheen=0.6)
    en = node(ear, "ShaderNodeTexNoise", Scale=180.0, Detail=8.0); link(ear, coord(ear, "Object"), en.inputs["Vector"])
    eb = bump(ear, en.outputs["Fac"], 0.45, 0.01); link(ear, eb.outputs["Normal"], P(ear).inputs["Normal"])
    earin = mat(f"earin{tag}", (1.0, 0.70, 0.86), rough=0.65, sss=0.5, sss_col=(1, 0.6, 0.7), emit=(1.0, 0.65, 0.85), emit_s=0.35, sheen=0.8)
    ein = node(earin, "ShaderNodeTexNoise", Scale=220.0, Detail=8.0); link(earin, coord(earin, "Object"), ein.inputs["Vector"])
    eib = bump(earin, ein.outputs["Fac"], 0.5, 0.01); link(earin, eib.outputs["Normal"], P(earin).inputs["Normal"])
    gemm = mat(f"gem{tag}", tuple(c*0.82 for c in gem), rough=0.02, trans=0.2, ior=1.8, coat=1.0, emit=tuple(c*0.85 for c in gem), emit_s=1.1)
    gcore = mat(f"gemcore{tag}", gem, emit=gem, emit_s=4.0)
    return dict(body=body, shell=shell, fur=fur, ear=ear, earin=earin, gem=gemm, gcore=gcore)

EYE = IRIS = PUPIL = HL = CORNEA = MOUTH = BLUSH = LID = PAD = None
def shared_materials():
    global EYE, IRIS, PUPIL, HL, CORNEA, MOUTH, BLUSH, LID, PAD
    EYE = mat("eye", (0.05, 0.025, 0.12), rough=0.05, coat=1.0)
    # iris: radial gradient (deep violet centre -> bright lilac/teal rim) + radial streaks + a dark limbal ring
    IRIS = mat("iris", (0.35, 0.2, 0.75), rough=0.1, emit=(0.45, 0.3, 1.0), emit_s=0.7)
    m = IRIS; b = P(m)
    gr = node(m, "ShaderNodeTexGradient"); gr.gradient_type = "SPHERICAL"
    mp = node(m, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = (6.7, 6.7, 6.7)
    link(m, coord(m, "Object"), mp.inputs["Vector"]); link(m, mp.outputs["Vector"], gr.inputs["Vector"])
    st = node(m, "ShaderNodeTexWave", Scale=3.0, Distortion=4.0, Detail=4.0); st.wave_type = "RINGS"; st.rings_direction = "SPHERICAL"
    link(m, coord(m, "Object"), st.inputs["Vector"])
    stv = node(m, "ShaderNodeTexNoise", Scale=60.0, Detail=4.0); stm = node(m, "ShaderNodeMapping"); stm.inputs["Scale"].default_value = (1, 1, 14)
    link(m, coord(m, "Object"), stm.inputs["Vector"]); link(m, stm.outputs["Vector"], stv.inputs["Vector"])
    c = ramp(m, gr.outputs["Fac"], [(0.0, (0.08, 0.03, 0.2)), (0.28, (0.30, 0.16, 0.70)), (0.62, (0.62, 0.48, 1.0)), (0.85, (0.45, 0.85, 1.0)), (1.0, (0.45, 0.85, 1.0))])
    mixs = node(m, "ShaderNodeMix"); mixs.data_type = "RGBA"; mixs.blend_type = "OVERLAY"; mixs.inputs["Factor"].default_value = 0.35
    link(m, c.outputs["Color"], mixs.inputs["A"]); link(m, stv.outputs["Color"], mixs.inputs["B"])
    link(m, mixs.outputs["Result"], b.inputs["Base Color"]); link(m, mixs.outputs["Result"], b.inputs["Emission Color"])
    PUPIL = mat("pupil", (0.02, 0.01, 0.05), rough=0.1)
    HL = mat("hl", (1, 1, 1), emit=(1, 1, 1), emit_s=4)
    CORNEA = mat("cornea", (1, 1, 1), rough=0.0, trans=1.0, ior=1.336, coat=0.0)
    MOUTH = mat("mouth", (0.15, 0.05, 0.2), rough=0.4)
    # blush: soft round falloff (transparent at the edge) + tiny freckle sparkles
    BLUSH = bpy.data.materials.new("blush"); BLUSH.use_nodes = True
    nt = BLUSH.node_tree; out = nt.nodes["Material Output"]; pb = nt.nodes["Principled BSDF"]
    pb.inputs["Base Color"].default_value = (1.0, 0.5, 0.72, 1); pb.inputs["Roughness"].default_value = 0.6
    pb.inputs["Emission Color"].default_value = (1.0, 0.45, 0.7, 1); pb.inputs["Emission Strength"].default_value = 1.3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    g = nt.nodes.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], g.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].position = 0.0; rr.color_ramp.elements[1].position = 0.45
    rr.color_ramp.elements[0].color = (0, 0, 0, 1); rr.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(g.outputs["Fac"], rr.inputs["Fac"])
    nt.links.new(rr.outputs["Color"], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pb.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    LID = mat("lid", (0.12, 0.05, 0.22), rough=0.4)
    PAD = mat("pad", (1.0, 0.62, 0.8), rough=0.55, sss=0.4, sss_col=(1, 0.6, 0.7), sheen=0.4)

def body_shape(o):
    for v in o.data.vertices:
        z = v.co.z - 0.0
        v.co.x *= 1.05 + 0.10*max(0, -z)
        v.co.y *= 0.95 + 0.08*max(0, -z)
        v.co.z *= 0.92

def add_fur(o, mat_index, count=3000, length=0.085, children=12, seed=1):
    md = o.modifiers.new("fur", "PARTICLE_SYSTEM"); ps = md.particle_system.settings
    md.particle_system.seed = seed
    ps.type = "HAIR"; ps.count = count; ps.hair_length = length; ps.material = mat_index
    ps.child_type = "INTERPOLATED"; ps.rendered_child_count = children; ps.child_length = 1.0
    ps.root_radius = 0.0065; ps.tip_radius = 0.0; ps.radius_scale = 1.0
    ps.use_advanced_hair = True; ps.brownian_factor = 0.015
    ps.clump_factor = 0.35; ps.roughness_1 = 0.02; ps.roughness_endpoint = 0.04
    ps.kink = "CURL"; ps.kink_amplitude = 0.004; ps.kink_frequency = 3.0
    ps.normal_factor = 0.03
    return ps

def build_nomi(tag="", col=(0.62, 0.50, 0.95), gem=(0.06, 0.85, 0.97), fur=None, loc=(0, 0, 0), scale=1.0):
    """Returns the root empty. Children follow the anim.py convention: eyeL/eyeR, earL/earR, armL/armR, lids."""
    M = nomi_materials(tag, col, gem)
    if fur is None: fur = FUR
    root = empty(f"nomi{tag}")
    eyeL = empty(f"eyeL{tag}", (-0.38, -0.85, 1.08)); eyeR = empty(f"eyeR{tag}", (0.38, -0.85, 1.08))
    earL = empty(f"earL{tag}", (-0.55, 0.0, 1.55)); earR = empty(f"earR{tag}", (0.55, 0.0, 1.55))
    armL = empty(f"armL{tag}", (-1.02, -0.35, 0.62)); armR = empty(f"armR{tag}", (1.02, -0.35, 0.62))
    for e in (eyeL, eyeR, earL, earR, armL, armR): e.parent = root
    parts = []
    # body + translucent jelly shell
    body = uvs(f"body{tag}", 1.0, (0, 0, 1.0), 96, 48); body_shape(body); smooth(body, 2); body.data.materials.append(M["body"]); parts.append((body, root))
    shell = uvs(f"shell{tag}", 1.045, (0, 0, 1.0), 96, 48); body_shape(shell); smooth(shell, 2); shell.data.materials.append(M["shell"]); parts.append((shell, root))
    # ears: plush + pink inside (+ real fur on the outer ear)
    for s, e_ in ((-1, earL), (1, earR)):
        o = uvs(f"ear{tag}{s}", 0.32, (s*0.60, 0.05, 1.80), 48, 24); o.rotation_euler = (0.1, s*0.55, 0); o.scale = (0.80, 0.55, 1.35)
        smooth(o, 2); o.data.materials.append(M["ear"]); o.data.materials.append(M["fur"])
        if fur:
            bpy.context.view_layer.objects.active = o
            vg = o.vertex_groups.new(name="furmask")
            for v in o.data.vertices:
                if v.co.y > -0.18: vg.add([v.index], 1.0, "REPLACE")       # no fur on the inner (front) side
            ps = add_fur(o, 2, count=2600, length=0.075, seed=3 + s)
            o.particle_systems[0].vertex_group_density = "furmask"
        parts.append((o, e_))
        ie = uvs(f"earin{tag}{s}", 0.18, (s*0.58, -0.13, 1.78), 32, 16); ie.rotation_euler = (0.1, s*0.55, 0); ie.scale = (0.75, 0.35, 1.3)
        smooth(ie, 2); ie.data.materials.append(M["earin"]); parts.append((ie, e_))
    # eyes: glossy eyeball, detailed iris, pupil, cornea dome, catchlights
    for s, e_ in ((-1, eyeL), (1, eyeR)):
        x = s*0.38
        o = uvs(f"eyeball{tag}{s}", 0.25, (x, -0.80, 1.08), 48, 24); o.scale = (1.0, 0.55, 1.12); smooth(o, 2); o.data.materials.append(EYE); parts.append((o, e_))
        o = uvs(f"iris{tag}{s}", 0.15, (x, -0.905, 1.02), 48, 24); o.scale = (1.0, 0.3, 1.0); smooth(o, 2); o.data.materials.append(IRIS); parts.append((o, e_))
        o = uvs(f"pupil{tag}{s}", 0.075, (x, -0.945, 1.01), 32, 16); o.scale = (0.85, 0.2, 1.05); smooth(o, 1); o.data.materials.append(PUPIL); parts.append((o, e_))
        o = uvs(f"cornea{tag}{s}", 0.262, (x, -0.815, 1.08), 48, 24); o.scale = (1.0, 0.58, 1.12); smooth(o, 2); o.data.materials.append(CORNEA)
        o.visible_shadow = False; parts.append((o, e_))
        for (dx, dz, r) in ((-0.07, 0.09, 0.052), (0.08, -0.10, 0.024), (0.03, 0.12, 0.012)):
            o = uvs(f"hl{tag}{s}{r}", r, (x + dx, -0.955, 1.08 + dz), 24, 12); smooth(o, 1); o.data.materials.append(HL); o.visible_shadow = False; parts.append((o, e_))
    # closed-eye arcs (hidden by default, like anim.py)
    lids = []
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.026, location=(s*0.38, -1.03, 1.06), rotation=(math.radians(90), 0, 0))
        a_ = bpy.context.view_layer.objects.active; a_.name = f"lid{tag}{s}"
        bm = bmesh.new(); bm.from_mesh(a_.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0.02], context="VERTS"); bm.to_mesh(a_.data); bm.free()
        a_.data.materials.append(LID); a_.hide_render = True; lids.append(a_); parts.append((a_, root))
    # smile (thin curved tube) + soft blush discs
    bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.014, major_segments=48, minor_segments=12, location=(0, -0.935, 0.80), rotation=(math.radians(90), 0, 0))
    mo = bpy.context.view_layer.objects.active; mo.name = f"mouth{tag}"
    bm = bmesh.new(); bm.from_mesh(mo.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > 0], context="VERTS"); bm.to_mesh(mo.data); bm.free()
    for p in mo.data.polygons: p.use_smooth = True
    mo.data.materials.append(MOUTH); parts.append((mo, root))
    for s in (-1, 1):
        o = uvs(f"blush{tag}{s}", 0.13, (s*0.62, -0.73, 0.86), 32, 16); o.scale = (1.0, 0.22, 0.62); smooth(o, 1); o.data.materials.append(BLUSH)
        o.visible_shadow = False; parts.append((o, root))
    # faceted diamond: double cone, crystal glass with a glowing core
    bm = bmesh.new()
    top = bm.verts.new((0, 0, 0.085)); bot = bm.verts.new((0, 0, -0.11))
    ring = [bm.verts.new((0.095*math.cos(k*math.pi/3), 0.095*math.sin(k*math.pi/3)*0.55, 0.02)) for k in range(6)]
    for k in range(6):
        a, c = ring[k], ring[(k + 1) % 6]; bm.faces.new((top, a, c)); bm.faces.new((bot, c, a))
    me = bpy.data.meshes.new(f"gem{tag}"); bm.to_mesh(me); bm.free()
    g = bpy.data.objects.new(f"gem{tag}", me); bpy.context.scene.collection.objects.link(g)
    g.location = (0, -0.985, 1.47); g.rotation_euler = (math.radians(-75), 0, 0)
    g.modifiers.new("bv", "BEVEL").width = 0.004
    g.data.materials.append(M["gem"]); parts.append((g, root))
    gc = uvs(f"gemcore{tag}", 0.028, (0, -0.99, 1.47), 16, 8); gc.data.materials.append(M["gcore"]); gc.visible_shadow = False; parts.append((gc, root))
    # stubby arms and feet (+ pink paw pads under the feet)
    for s, a_ in ((-1, armL), (1, armR)):
        o = uvs(f"arm{tag}{s}", 0.2, (s*1.02, -0.35, 0.62), 48, 24); o.scale = (0.9, 0.9, 1.15); smooth(o, 2); o.data.materials.append(M["body"]); parts.append((o, a_))
        o = uvs(f"foot{tag}{s}", 0.24, (s*0.45, -0.35, 0.12), 48, 24); o.scale = (1.0, 1.2, 0.55); smooth(o, 2); o.data.materials.append(M["body"]); parts.append((o, root))
        o = uvs(f"pad{tag}{s}", 0.11, (s*0.45, -0.42, 0.012), 24, 12); o.scale = (1.0, 1.1, 0.12); smooth(o, 1); o.data.materials.append(PAD); parts.append((o, root))
        for k in (-1, 0, 1):
            o = uvs(f"bean{tag}{s}{k}", 0.042, (s*0.45 + k*0.075, -0.6 + 0.012*abs(k), 0.03), 16, 8); o.scale = (1, 1, 0.45); smooth(o, 1); o.data.materials.append(PAD); parts.append((o, root))
    bpy.context.view_layer.update()
    for o, p in parts: parent_keep(o, p)
    root.location = loc; root.scale = (scale, scale, scale)
    root["lids"] = [a.name for a in lids]
    return root

# ------------------------------------------------------------------ crystal cave HD
def rock_mat(name="caverock", c0=(0.05, 0.03, 0.10), c1=(0.17, 0.11, 0.30), wet=True):
    m = mat(name, c1, rough=0.6); b = P(m)
    co = coord(m, "Object")
    nz = node(m, "ShaderNodeTexNoise", Scale=1.6, Detail=10.0, Roughness=0.62); link(m, co, nz.inputs["Vector"])
    vo = node(m, "ShaderNodeTexVoronoi", Scale=0.6, Randomness=1.0); vo.feature = "DISTANCE_TO_EDGE"; link(m, co, vo.inputs["Vector"])
    r = ramp(m, nz.outputs["Fac"], [(0.3, c0), (0.55, c1), (0.75, tuple(min(1, x*1.5) for x in c1))])
    cr = ramp(m, vo.outputs["Distance"], [(0.0, (0.82, 0.82, 0.82)), (0.03, (1, 1, 1))])     # faint cracks
    mul = node(m, "ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1.0
    link(m, r.outputs["Color"], mul.inputs["A"]); link(m, cr.outputs["Color"], mul.inputs["B"]); link(m, mul.outputs["Result"], b.inputs["Base Color"])
    fine = node(m, "ShaderNodeTexNoise", Scale=25.0, Detail=8.0); link(m, co, fine.inputs["Vector"])
    add = node(m, "ShaderNodeMath", operation="ADD"); link(m, fine.outputs["Fac"], add.inputs[0])
    m3 = node(m, "ShaderNodeMath", operation="MULTIPLY"); m3.inputs[1].default_value = 0.6; link(m, vo.outputs["Distance"], m3.inputs[0]); link(m, m3.outputs[0], add.inputs[1])
    bp = bump(m, add.outputs[0], 0.6, 0.05); link(m, bp.outputs["Normal"], b.inputs["Normal"])
    if wet:   # wet, glossy patches that reflect the crystal light
        wn = node(m, "ShaderNodeTexNoise", Scale=0.9, Detail=3.0); link(m, co, wn.inputs["Vector"])
        wr = ramp(m, wn.outputs["Fac"], [(0.5, (0.65, 0.65, 0.65)), (0.6, (0.12, 0.12, 0.12))])
        link(m, wr.outputs["Color"], b.inputs["Roughness"])
    return m

def displaced(o, tex_scale=0.6, strength=0.3, levels=4, seed=0):
    sd = o.modifiers.new("sub", "SUBSURF"); sd.levels = 2; sd.render_levels = levels; sd.subdivision_type = "SIMPLE"
    t = bpy.data.textures.new(f"disp{o.name}", "CLOUDS"); t.noise_scale = tex_scale; t.noise_depth = 4
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = strength; d.mid_level = 0.5
    d.texture_coords = "GLOBAL"
    sm = o.modifiers.new("sm", "SMOOTH"); sm.factor = 0.5; sm.iterations = 2
    for p in o.data.polygons: p.use_smooth = True
    return o

def crystal_mat(name, col, glow=2.2):
    m = mat(name, col, rough=0.04, trans=0.85, ior=1.55, coat=0.5)
    b = P(m)
    lw = node(m, "ShaderNodeLayerWeight", Blend=0.45)
    er = ramp(m, lw.outputs["Facing"], [(0.0, tuple(c*0.35 for c in col)), (1.0, tuple(min(1, c*1.3 + 0.1) for c in col))])
    link(m, er.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = glow
    vn = node(m, "ShaderNodeTexNoise", Scale=8.0, Detail=4.0); link(m, coord(m, "Object"), vn.inputs["Vector"])
    bp = bump(m, vn.outputs["Fac"], 0.15, 0.01); link(m, bp.outputs["Normal"], b.inputs["Normal"])
    return m

def crystal_mesh(name, r, h, tip, sides=6):
    """Hexagonal prism with a pointed tip and slightly tapered base."""
    bm = bmesh.new()
    base = [bm.verts.new((r*0.85*math.cos(k*2*math.pi/sides), r*0.85*math.sin(k*2*math.pi/sides), -0.15*h)) for k in range(sides)]
    mid = [bm.verts.new((r*math.cos(k*2*math.pi/sides), r*math.sin(k*2*math.pi/sides), h)) for k in range(sides)]
    apex = bm.verts.new((0, 0, h + tip))
    for k in range(sides):
        n = (k + 1) % sides
        bm.faces.new((base[k], base[n], mid[n], mid[k])); bm.faces.new((mid[k], mid[n], apex))
    bm.faces.new(list(reversed(base)))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    bv = o.modifiers.new("bv", "BEVEL"); bv.width = r*0.06; bv.segments = 2; bv.limit_method = "ANGLE"
    return o

def point(loc, energy, col, size=0.4):
    bpy.ops.object.light_add(type="POINT", location=loc); o = bpy.context.view_layer.objects.active
    o.data.energy = energy; o.data.color = col; o.data.shadow_soft_size = size; o.visible_glossy = False; return o

def area(loc, target, size, energy, col):
    bpy.ops.object.light_add(type="AREA", location=loc); o = bpy.context.view_layer.objects.active
    o.data.size = size; o.data.energy = energy; o.data.color = col; o.visible_glossy = False; o.visible_camera = False
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o

FRIENDS = []
def build_cave(seed=7):
    rnd = random.Random(seed)
    rock = rock_mat()
    # floor: displaced ground
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=160, size=22, location=(0, 4, 0))
    fl = bpy.context.view_layer.objects.active; fl.name = "cavefloor"
    t = bpy.data.textures.new("floordisp", "CLOUDS"); t.noise_scale = 0.9; t.noise_depth = 5
    d = fl.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = 0.18; d.mid_level = 0.5
    for v in fl.data.vertices:                                       # keep Nomi's spot flat
        r_ = math.hypot(v.co.x, v.co.y + 4 - 0.0)
        if r_ < 1.6: v.co.z -= 0.0
    vg = fl.vertex_groups.new(name="dispw")
    for v in fl.data.vertices:
        r_ = math.hypot(v.co.x, (v.co.y + 4))
        vg.add([v.index], min(1.0, max(0.0, (r_ - 1.3)/1.2)), "REPLACE")
    d.vertex_group = "dispw"
    for p in fl.data.polygons: p.use_smooth = True
    fl.data.materials.append(rock)
    # puddle that mirrors the crystals
    water = mat("water", (0.05, 0.04, 0.1), rough=0.02, trans=0.0, coat=1.0, ior=1.33)
    bpy.ops.mesh.primitive_circle_add(vertices=48, radius=1.0, fill_type="NGON", location=(1.5, -0.6, 0.02))
    pu = bpy.context.view_layer.objects.active; pu.scale = (0.9, 0.45, 1); pu.data.materials.append(water)
    # walls + dome ceiling
    for (x, y, sx, sz) in [(-5.4, 4.5, 2.6, 4.2), (5.5, 4.8, 2.8, 4.4), (-3.2, 10.5, 3.6, 5.4), (3.4, 10.8, 3.9, 5.6), (0, 13.5, 6, 7), (-6.0, 0.6, 1.8, 3.0), (6.0, 0.6, 1.8, 3.0)]:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y, sz*0.35))
        o = bpy.context.view_layer.objects.active; o.scale = (sx, sx*0.8, sz); displaced(o, 0.7, 0.55, 4); o.data.materials.append(rock)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=15, location=(0, 5, -2))
    dome = bpy.context.view_layer.objects.active; dome.name = "dome"; dome.scale = (1, 1, 0.55)
    displaced(dome, 1.2, 0.9, 3); dome.data.materials.append(rock_mat("ceilrock", (0.03, 0.02, 0.06), (0.09, 0.06, 0.16), wet=False))
    # stalactites
    for i in range(34):
        x = rnd.uniform(-6, 6); y = rnd.uniform(2, 12); z = 6.3 - 0.02*(x*x)
        h = rnd.uniform(0.4, 1.6)
        bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=h*0.18, radius2=0.01, depth=h, location=(x, y, z - h/2), rotation=(math.pi, 0, 0))
        o = bpy.context.view_layer.objects.active; smooth(o, 1); o.data.materials.append(rock)
    # crystal clusters
    cols = [(0.05, 0.85, 0.75), (0.55, 0.18, 1.0), (1.0, 0.25, 0.62), (0.22, 0.48, 1.0)]
    cms = [crystal_mat(f"crystal{i}", c) for i, c in enumerate(cols)]
    spots = [(-1.9, 0.6, 1.0), (2.1, 1.0, 1.2), (-2.7, 2.4, 1.5), (2.8, 2.7, 1.4), (-1.2, 4.3, 1.7), (1.1, 4.9, 1.6), (-3.3, 5.7, 1.9),
             (3.5, 6.1, 1.9), (-1.7, -0.9, 0.6), (1.75, -1.1, 0.55), (0.2, 7.4, 1.6), (-4.4, 1.4, 1.3), (4.4, 1.6, 1.2), (-0.6, -1.7, 0.35), (0.9, -1.9, 0.3)]
    glow = []
    for (x, y, s) in spots:
        ci = rnd.randrange(len(cms)); m = cms[ci]
        for k in range(rnd.randint(5, 9)):
            r = s*rnd.uniform(0.06, 0.13); h = s*rnd.uniform(0.3, 0.95); tip = r*rnd.uniform(1.4, 2.4)
            o = crystal_mesh(f"cry{len(glow)}", r, h, tip)
            o.location = (x + rnd.uniform(-0.22, 0.22)*s, y + rnd.uniform(-0.16, 0.16)*s, -0.02)
            o.rotation_euler = (rnd.uniform(-0.55, 0.55), rnd.uniform(-0.55, 0.55), rnd.uniform(0, 6.28))
            o.data.materials.append(m if rnd.random() > 0.15 else cms[(ci + 1) % len(cms)]); glow.append(o)
        if s >= 0.9: point((x, y - 0.4, 0.55*s), 22*s, cols[ci], 0.5)
        else: point((x, y - 0.2, 0.3), 6, cols[ci], 0.3)
    # tiny crystal shards and pebbles scattered on the ground
    peb = rock_mat("pebble", (0.08, 0.05, 0.14), (0.22, 0.15, 0.36), wet=False)
    for i in range(160):
        x = rnd.uniform(-4.5, 4.5); y = rnd.uniform(-2.4, 6.5)
        if abs(x) < 1.25 and -1.4 < y < 0.8: continue
        if rnd.random() < 0.25:
            o = crystal_mesh(f"shard{i}", rnd.uniform(0.012, 0.03), rnd.uniform(0.03, 0.08), 0.03)
            o.location = (x, y, -0.01); o.rotation_euler = (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0); o.data.materials.append(rnd.choice(cms))
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rnd.uniform(0.02, 0.07), location=(x, y, 0.0))
            o = bpy.context.view_layer.objects.active; o.scale = (1, rnd.uniform(0.7, 1.2), rnd.uniform(0.4, 0.8)); o.data.materials.append(peb)
            for p in o.data.polygons: p.use_smooth = True
    # glow mushrooms with gills and glowing spots
    stem = mat("mstem", (0.9, 0.88, 0.95), rough=0.55, sss=0.3)
    capcols = [(0.25, 0.95, 0.8), (1.0, 0.55, 0.88), (0.6, 0.6, 1.0)]
    caps = [mat(f"mcap{i}", c, rough=0.35, sss=0.4, sss_col=c, emit=c, emit_s=2.2, coat=0.4) for i, c in enumerate(capcols)]
    gill = mat("mgill", (0.95, 0.85, 1.0), rough=0.6, emit=(1, 0.9, 1), emit_s=1.0)
    dots = mat("mdot", (1, 1, 1), emit=(1, 1, 1), emit_s=6)
    for i in range(24):
        x = rnd.uniform(-3.4, 3.4); y = rnd.uniform(-1.9, 4.0)
        if abs(x) < 1.35 and y < 1.3: continue
        n = rnd.randint(1, 3); cm = rnd.choice(caps)
        for k in range(n):
            s = rnd.uniform(0.55, 1.25)*(1 - 0.25*k); px = x + rnd.uniform(-0.12, 0.12); py = y + rnd.uniform(-0.1, 0.1)
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.028*s, depth=0.2*s, location=(px, py, 0.1*s))
            o = bpy.context.view_layer.objects.active; o.rotation_euler = (rnd.uniform(-0.15, 0.15), rnd.uniform(-0.15, 0.15), 0); o.data.materials.append(stem); smooth(o, 1)
            c = uvs(f"cap{i}{k}", 0.13*s, (px, py, 0.2*s), 32, 16); c.scale = (1, 1, 0.5)
            bm = bmesh.new(); bm.from_mesh(c.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02*s], context="VERTS"); bm.to_mesh(c.data); bm.free()
            c.data.materials.append(cm); smooth(c, 1)
            bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.125*s, radius2=0.03*s, depth=0.04*s, location=(px, py, 0.19*s))
            g = bpy.context.view_layer.objects.active; g.data.materials.append(gill)
            for j in range(4):
                a = rnd.uniform(0, 6.28); rr = rnd.uniform(0.03, 0.09)*s
                d_ = uvs(f"dot{i}{k}{j}", 0.012*s, (px + rr*math.cos(a), py + rr*math.sin(a), 0.2*s + 0.06*s*math.sqrt(max(0, 1 - (rr/(0.13*s))**2)) + 0.003), 8, 4)
                d_.data.materials.append(dots)
    # hanging glow vines from the ceiling with little light bulbs
    vine = mat("vine", (0.1, 0.25, 0.2), rough=0.7)
    bulb = mat("bulb", (0.6, 1.0, 0.9), emit=(0.5, 1.0, 0.85), emit_s=8)
    for i in range(10):
        x = rnd.uniform(-4.0, 4.0); y = rnd.uniform(3.0, 9.0); top = 6.0; L = rnd.uniform(1.5, 3.2)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.012, depth=L, location=(x, y, top - L/2)); bpy.context.view_layer.objects.active.data.materials.append(vine)
        for j in range(4):
            uvs(f"bulb{i}{j}", 0.035, (x + 0.02*math.sin(j), y, top - L*(0.3 + 0.23*j)), 12, 6).data.materials.append(bulb)
    # the crack in the ceiling: a slit of daylight far up (for the "falling light" in Part 1) + a soft fake light shaft
    sky = mat("crackglow", (1, 0.95, 0.85), emit=(1.0, 0.93, 0.8), emit_s=30)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0.8, 6.0, 7.6)); ck = bpy.context.view_layer.objects.active; ck.name = "crack"; ck.scale = (0.12, 1.4, 1)
    ck.rotation_euler = (0, 0, 0.5); ck.data.materials.append(sky)
    shaft = bpy.data.materials.new("shaft"); shaft.use_nodes = True; nt = shaft.node_tree
    o_ = nt.nodes["Material Output"]; nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.92, 0.8, 1); em.inputs["Strength"].default_value = 0.22
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ad = nt.nodes.new("ShaderNodeAddShader"); mx = nt.nodes.new("ShaderNodeMixShader")
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.5
    gz = nt.nodes.new("ShaderNodeSeparateXYZ"); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], gz.inputs[0])
    rr = nt.nodes.new("ShaderNodeValToRGB"); rr.color_ramp.elements[0].color = (0, 0, 0, 1); rr.color_ramp.elements[1].color = (0.18, 0.18, 0.18, 1)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    nt.links.new(gz.outputs["Z"], rr.inputs["Fac"]); nt.links.new(rr.outputs["Color"], mul.inputs[0]); nt.links.new(lw.outputs["Facing"], mul.inputs[1])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; nt.links.new(lw.outputs["Facing"], inv.inputs[1])
    mul2 = nt.nodes.new("ShaderNodeMath"); mul2.operation = "MULTIPLY"; nt.links.new(rr.outputs["Color"], mul2.inputs[0]); nt.links.new(inv.outputs[0], mul2.inputs[1])
    nt.links.new(mul2.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o_.inputs["Surface"])
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=1.4, radius2=0.25, depth=7.4, location=(0.8, 6.0, 3.85))
    sh = bpy.context.view_layer.objects.active; sh.name = "lightshaft"; sh.data.materials.append(shaft); sh.visible_shadow = False
    for p in sh.data.polygons: p.use_smooth = True
    point((0.8, 6.0, 0.6), 60, (1.0, 0.92, 0.8), 1.2)                 # shaft light pool on the floor
    # floating motes
    motes = [mat(f"mote{i}", c, emit=c, emit_s=10) for i, c in enumerate([(0.6, 1.0, 0.95), (0.85, 0.6, 1.0), (1.0, 0.75, 0.9)])]
    for i in range(70):
        x = rnd.uniform(-3.5, 3.5); y = rnd.uniform(-1.0, 7); z = rnd.uniform(0.2, 4.5)
        if abs(x) < 1.3 and y < 0.6 and z < 2.3: continue
        uvs(f"mote{i}", rnd.uniform(0.008, 0.022), (x, y, z), 8, 4).data.materials.append(rnd.choice(motes))
    # world: very dark violet, a little ambient
    w = bpy.data.worlds.new("cave"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.03, 0.02, 0.07, 1); bg.inputs["Strength"].default_value = 0.6

def build_friends():
    spec = [(-1.5, 5.0, 0.6, (0.35, 0.95, 0.7), (1.0, 0.55, 0.8), 1.1), (1.6, 5.4, 0.62, (1.0, 0.62, 0.4), (0.5, 0.8, 1.0), 1.4),
            (-0.75, 7.6, 0.6, (0.45, 0.65, 1.0), (1.0, 0.9, 0.5), 2.3), (2.25, 2.6, 0.48, (1.0, 0.55, 0.78), (0.4, 1.0, 0.9), 0.0),
            (-2.25, 2.4, 0.48, (0.98, 0.9, 0.5), (0.75, 0.45, 1.0), 0.0)]
    rock = bpy.data.materials.get("caverock")
    for i, (x, y, s, c, g, z) in enumerate(spec):
        if z > 0:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=(x, y + 0.25, z*0.45))
            o = bpy.context.view_layer.objects.active; o.scale = (0.85, 0.7, z*0.55); displaced(o, 0.35, 0.18, 3); o.data.materials.append(rock)
        FRIENDS.append(build_nomi(tag=f"_f{i}", col=c, gem=g, fur=FRIEND_FUR, loc=(x, y, z), scale=s))
        FRIENDS[-1].rotation_euler = (0, 0, random.Random(i).uniform(-0.35, 0.35))

def camera_and_light(lens=38, nomi_x=0.0):
    sc = bpy.context.scene
    bpy.ops.object.camera_add(location=(0, -7.4, 1.55)); cam = bpy.context.view_layer.objects.active; sc.camera = cam
    cam.data.lens = lens
    cam.rotation_euler = (Vector((0, 0, 1.15)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = None; cam.data.dof.focus_distance = 7.15; cam.data.dof.aperture_fstop = 2.4
    area((-2.5, -4.5, 4.5), (0, 0, 1.0), 4, 620, (0.95, 0.9, 1.0))            # soft key (no glossy reflection on Nomi)
    area((3.2, 2.6, 3.0), (0, 0, 1.2), 2, 700, (0.35, 0.85, 1.0))            # teal rim
    area((-3.2, 2.6, 2.6), (0, 0, 1.2), 2, 600, (1.0, 0.45, 0.85))           # pink rim
    area((0, -3, -0.3), (0, 0, 1.0), 3, 40, (0.6, 0.5, 1.0))                 # cool bounce from below
    pl = point((0, -0.2, 1.0), 70, (0.8, 0.6, 1.0), 0.5); pl.name = "innerglow"  # glow inside the jelly
    return cam

def build_all(cave=True):
    sc = reset(); shared_materials()
    hero = build_nomi()
    if cave: build_cave(); build_friends()
    cam = camera_and_light()
    bpy.context.view_layer.update()
    return sc, hero, cam

if __name__ == "__main__" or os.environ.get("NOMI_HD_RUN") == "1":
    sc, hero, cam = build_all(cave=ENV("CAVE", "1") == "1")
    if ENV("NOMI_HD_NO_RENDER", "0") != "1":
        sc.render.filepath = OUT
        bpy.ops.render.render(write_still=True)
        print("saved", OUT)
