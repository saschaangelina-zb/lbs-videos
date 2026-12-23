import bpy, math, random, sys
from mathutils import Vector

import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[-1] if sys.argv[-1].endswith(".png") else os.path.join(HERE, "concept.png")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 48
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
sc.render.resolution_percentage = 100
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"

def mat(name, base, rough=0.5, sss=0.0, sss_col=None, emit=None, emit_s=0.0, trans=0.0, coat=0.0, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*base, 1)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_col or (1.0, 0.6, 1.0)
        b.inputs["Subsurface Scale"].default_value = 0.25
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = emit_s
    if trans: b.inputs["Transmission Weight"].default_value = trans
    if coat: b.inputs["Coat Weight"].default_value = coat; b.inputs["Coat Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = alpha
    return m

def smooth(o, lv=2):
    md = o.modifiers.new("s", "SUBSURF"); md.levels = lv; md.render_levels = lv
    bpy.ops.object.shade_smooth()

# ---- body: chubby squashed sphere, slightly pear shaped
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=64, ring_count=32, location=(0, 0, 1.0))
body = bpy.context.object
for v in body.data.vertices:
    z = v.co.z
    v.co.x *= 1.05 + 0.10*max(0, -z)
    v.co.y *= 0.95 + 0.08*max(0, -z)
    v.co.z *= 0.92
smooth(body)
BODY = mat("body", (0.62, 0.50, 0.95), rough=0.5, sss=0.5, sss_col=(0.9, 0.6, 1.0), coat=0.3)
body.data.materials.append(BODY)

# ---- jelly glow shell (translucent outer layer)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.06, segments=64, ring_count=32, location=(0, 0, 1.0))
shell = bpy.context.object
for v in shell.data.vertices:
    z = v.co.z; v.co.x *= 1.05 + 0.10*max(0, -z); v.co.y *= 0.95 + 0.08*max(0, -z); v.co.z *= 0.92
smooth(shell)
shell.data.materials.append(mat("shell", (0.80, 0.70, 1.0), rough=0.12, trans=0.97, coat=0.6))

# ---- fluffy round ears (soft fur), pink inside
EAR = mat("ear", (0.62, 0.50, 0.95), rough=0.6, sss=0.5, sss_col=(0.9, 0.6, 1.0))
FUR = mat("fur", (0.66, 0.50, 1.0), rough=0.6)
FUR.node_tree.nodes["Principled BSDF"].inputs["Sheen Weight"].default_value = 1.0
for s_ in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, segments=48, ring_count=24, location=(s_*0.60, 0.05, 1.80), rotation=(0.1, s_*0.55, 0))
    e = bpy.context.object; e.scale = (0.80, 0.55, 1.35); smooth(e, 1); e.data.materials.append(EAR); e.data.materials.append(FUR)
    try:
        ps = e.modifiers.new("fur", "PARTICLE_SYSTEM").particle_system.settings
        ps.type = "HAIR"; ps.count = 2500; ps.hair_length = 0.09; ps.material = 2
        ps.child_type = "INTERPOLATED"; ps.rendered_child_count = 12; ps.child_length = 1.0
        ps.root_radius = 0.006; ps.tip_radius = 0.0; ps.radius_scale = 1.0
        ps.use_advanced_hair = True; ps.brownian_factor = 0.02
        ps.roughness_1 = 0.02; ps.roughness_endpoint = 0.03
    except Exception as ex:
        print("FUR FAIL", ex)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.18, segments=32, ring_count=16, location=(s_*0.58, -0.13, 1.78), rotation=(0.1, s_*0.55, 0))
    ie = bpy.context.object; ie.scale = (0.75, 0.35, 1.3); smooth(ie, 1)
    ie.data.materials.append(mat("earin", (1.0, 0.70, 0.86), rough=0.6, sss=0.4, sss_col=(1, 0.6, 0.7), emit=(1.0, 0.65, 0.85), emit_s=0.4))

# ---- big glossy eyes
EYE = mat("eye", (0.06, 0.03, 0.14), rough=0.05, coat=1.0)
IRIS = mat("iris", (0.35, 0.20, 0.75), rough=0.1, emit=(0.45, 0.3, 1.0), emit_s=0.6)
HL = mat("hl", (1, 1, 1), emit=(1, 1, 1), emit_s=3)
for s in (-1, 1):
    x = s*0.38
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(x, -0.80, 1.08))
    o = bpy.context.object; o.scale = (1.0, 0.55, 1.12); smooth(o, 1); o.data.materials.append(EYE)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(x, -0.905, 1.02))
    o = bpy.context.object; o.scale = (1.0, 0.3, 1.0); smooth(o, 1); o.data.materials.append(IRIS)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(x - 0.07, -0.95, 1.17))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(HL)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.022, location=(x + 0.08, -0.95, 0.98))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(HL)

# ---- tiny smile + blush
bpy.ops.mesh.primitive_torus_add(major_radius=0.07, minor_radius=0.014, location=(0, -0.93, 0.80), rotation=(math.radians(90), 0, 0))
m_ = bpy.context.object
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
for v in m_.data.vertices:
    if v.co.y > 0: v.select = True   # upper half (local y before rotation)
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
m_.data.materials.append(mat("mouth", (0.15, 0.05, 0.2), rough=0.4))
BL = mat("blush", (1.0, 0.55, 0.75), rough=0.6, emit=(1.0, 0.5, 0.75), emit_s=0.5)
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.11, location=(s*0.62, -0.72, 0.86))
    o = bpy.context.object; o.scale = (1.0, 0.25, 0.6); smooth(o, 1); o.data.materials.append(BL)

# ---- diamond on the forehead (kept from form 1)
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.10, radius2=0, depth=0.14, location=(0, -0.99, 1.47), rotation=(math.radians(-90+15), 0, 0))
g = bpy.context.object
g.data.materials.append(mat("gem", (0.2, 0.85, 0.95), rough=0.05, coat=1.0, emit=(0.15, 0.8, 0.95), emit_s=2.0))

# ---- stubby arms and feet
for s in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(s*1.02, -0.35, 0.62))
    o = bpy.context.object; o.scale = (0.9, 0.9, 1.15); smooth(o, 1); o.data.materials.append(BODY)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.24, location=(s*0.45, -0.35, 0.12))
    o = bpy.context.object; o.scale = (1.0, 1.2, 0.55); smooth(o, 1); o.data.materials.append(BODY)

# ---- floating stardust around it (keeps the "particle" DNA)
random.seed(4)
DUST = [mat(f"dust{i}", c, emit=c, emit_s=25) for i, c in enumerate([(0.6, 0.85, 1.0), (0.85, 0.6, 1.0), (1.0, 0.75, 0.9), (0.7, 1.0, 0.9)])]
for i in range(70):
    a = random.uniform(0, 2*math.pi); r = random.uniform(1.4, 2.6); z = random.uniform(-0.1, 2.9)
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.008, 0.022), subdivisions=1,
                                          location=(r*math.cos(a), r*math.sin(a)*0.6 + 0.4, z))
    bpy.context.object.data.materials.append(random.choice(DUST))

# ---- tiny stars inside the jelly: REMOVED (Sascha 2026-12-23: no stars stuck on Nomi)
for i in range(0):
    th = random.uniform(0, 2*math.pi); ph = math.acos(random.uniform(-1, 1)); r = 1.025
    x = r*math.sin(ph)*math.cos(th); y = r*math.sin(ph)*math.sin(th); z = r*math.cos(ph)
    x *= 1.05 + 0.10*max(0, -z); y *= 0.95 + 0.08*max(0, -z); z = 1.0 + z*0.92
    if y < -0.5 and abs(x) < 0.75 and 0.75 < z < 1.6: continue   # keep the face clean
    bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.006, 0.016), subdivisions=1, location=(x, y, z))
    bpy.context.object.data.materials.append(random.choice(DUST))

# ---- soft floor that glows faintly
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -0.02))
fl = bpy.context.object
fl.data.materials.append(mat("floor", (0.12, 0.08, 0.25), rough=0.35, coat=0.5))

# ---- world: deep night-violet gradient (brand: cosmic, dark)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes["Background"]
tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); ramp = nt.nodes.new("ShaderNodeValToRGB")
nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
ramp.color_ramp.elements[0].color = (0.05, 0.03, 0.12, 1); ramp.color_ramp.elements[1].color = (0.25, 0.15, 0.45, 1)
nt.links.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = 0.6

# ---- lights: soft key, rim lights in brand cyan/pink, glow from below
def area(loc, rot, size, energy, col):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    o_ = bpy.context.object; l = o_.data; l.size = size; l.energy = energy; l.color = col
    o_.visible_glossy = False   # no square light reflection on Nomi's face
area((-2.5, -4.5, 4.5), (math.radians(55), 0, math.radians(-30)), 4, 520, (1.0, 0.95, 1.0))
area((3.5, 2.5, 3.0), (math.radians(-60), math.radians(40), 0), 2, 700, (0.4, 0.8, 1.0))
area((-3.5, 2.5, 2.5), (math.radians(-60), math.radians(-40), 0), 2, 600, (1.0, 0.5, 0.85))
bpy.ops.object.light_add(type="POINT", location=(0, -0.2, 1.0)); pl = bpy.context.object.data; pl.energy = 60; pl.color = (0.8, 0.6, 1.0); pl.shadow_soft_size = 0.5

# ---- camera (portrait 9:16), slight low angle -> cute
bpy.ops.object.camera_add(location=(0, -7.4, 1.55))
cam = bpy.context.object; sc.camera = cam
cam.data.lens = 50
d = Vector((0, 0, 1.15)) - cam.location; cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof = True; cam.data.dof.focus_distance = 6.6; cam.data.dof.aperture_fstop = 2.8

sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("saved", OUT)
