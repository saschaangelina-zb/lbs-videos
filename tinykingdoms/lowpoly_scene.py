"""Low-poly island pre-render for Tiny Kingdoms.
Outputs (same contract as diorama_scene.py): dio_SEED_beauty.png, dio_SEED_id.exr -> dio_SEED_id.npz, dio_SEED_info.json
Pixel ids: R = gx, G = gy (sim cell of the face centroid -> crisp low-poly territories), B = code
codes: 1 terrain, 3 props, 0 sea, 100+i castle stone, 200+i castle roofs (recoloured by holder)
Usage: python3 lowpoly_scene.py SEED [W] [H]
"""
import sys, os, json, math, time, subprocess
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import run, N
import bpy, bpy_extras, mathutils

seed = int(sys.argv[1])
RW = int(sys.argv[2]) if len(sys.argv) > 2 else 2160
RH = int(sys.argv[3]) if len(sys.argv) > 3 else 3840
r = run(seed)
land, elev, caps = r["land"], r["elev"], r["caps"]
rng = np.random.default_rng(seed + 11)
cy_, cx_ = np.argwhere(land).mean(0)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat(name, col, rough=0.7, vcol=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    if vcol:
        a = m.node_tree.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        m.node_tree.links.new(a.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*lin(col), 1)
    return m


def tag(ob, code):
    ob["code"] = float(code)
    return ob


def add(prim, code, **kw):
    getattr(bpy.ops.mesh, prim)(**kw)
    return tag(bpy.context.object, code)


# ------------------------------------------------------------ terrain (flat-shaded triangles)
STEP = 3
G = N // STEP + 1
hs = ndimage.gaussian_filter(elev, 1.0)
lmf = ndimage.gaussian_filter(land.astype(float), 1.2)
def height(y, x):
    return float(1.2 + np.clip(hs[int(y), int(x)], 0, 1) ** 1.3 * 24)
V = np.zeros((G, G, 3))
for i in range(G):
    for j in range(G):
        y, x = min(N - 1, i * STEP), min(N - 1, j * STEP)
        jx, jy = (rng.uniform(-0.9, 0.9), rng.uniform(-0.9, 0.9)) if 0 < i < G - 1 and 0 < j < G - 1 else (0, 0)
        l = lmf[y, x]
        h = (height(y, x) + rng.uniform(0, 0.6)) if l > 0.5 else (-4 + 5 * l)
        V[i, j] = (x + jx - cx_, -(y + jy - cy_), h)
verts = V.reshape(-1, 3)
GRASS, GRASS2, SAND, ROCK, SNOW = (0.46, 0.78, 0.34), (0.38, 0.70, 0.30), (0.94, 0.84, 0.58), (0.58, 0.54, 0.52), (0.96, 0.97, 1.0)
faces, cols, cids = [], [], []
for i in range(G - 1):
    for j in range(G - 1):
        a, b, c, d = i * G + j, i * G + j + 1, (i + 1) * G + j + 1, (i + 1) * G + j
        tris = [(a, b, c), (a, c, d)] if (i + j) % 2 else [(a, b, d), (b, c, d)]
        for t in tris:
            p = verts[list(t)].mean(0)
            if p[2] < -1.5:
                continue
            y = int(np.clip(-p[1] + cy_, 0, N - 1)); x = int(np.clip(p[0] + cx_, 0, N - 1))
            e = elev[y, x]
            base = GRASS if rng.random() < 0.6 else GRASS2
            if p[2] < 2.0:
                base = SAND
            if e > 0.6:
                base = ROCK
            if e > 0.84:
                base = SNOW
            faces.append(t); cols.append(tuple(v * rng.uniform(0.94, 1.05) for v in base))
            # sand / snow faces are never tinted: mark them with an off-grid id
            cids.append((x + 0.5, y + 0.5) if (p[2] >= 2.0 and e <= 0.84) else (-50.0, -50.0))
me = bpy.data.meshes.new("island")
me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
ca = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
cc = np.repeat(np.array([lin(c) for c in cols]), 3, axis=0)
ca.data.foreach_set("color", np.concatenate([cc, np.ones((len(cc), 1))], 1).astype(np.float32).ravel())
cid = me.attributes.new("cid", "FLOAT_VECTOR", "FACE")
cid.data.foreach_set("vector", np.array([(a_, b_, 0) for a_, b_ in cids], np.float32).ravel())
isl = bpy.data.objects.new("island", me); sc.collection.objects.link(isl); tag(isl, 1)
isl.data.materials.append(mat("terrain", None, 0.85, vcol=True))

# ------------------------------------------------------------ sea
SG, ext = 150, 560
sv, sf = [], []
for i in range(SG + 1):
    for j in range(SG + 1):
        sv.append((-ext + 2 * ext * j / SG + rng.uniform(-1.2, 1.2), -ext + 2 * ext * i / SG + rng.uniform(-1.2, 1.2),
                   0.8 + rng.uniform(-0.5, 0.5)))
for i in range(SG):
    for j in range(SG):
        a, b, c, d = i * (SG + 1) + j, i * (SG + 1) + j + 1, (i + 1) * (SG + 1) + j + 1, (i + 1) * (SG + 1) + j
        sf += [(a, b, c), (a, c, d)]
sme = bpy.data.meshes.new("sea"); sme.from_pydata(sv, [], sf); sme.update()
sea = bpy.data.objects.new("sea", sme); sc.collection.objects.link(sea); tag(sea, 0)
sea.data.materials.append(mat("sea", (0.16, 0.64, 0.80), 0.25))

# ------------------------------------------------------------ trees (merged into one mesh per material for speed)
m_leaf = mat("leaf", (0.13, 0.48, 0.26), 0.8); m_leaf2 = mat("leaf2", (0.30, 0.62, 0.22), 0.8)
m_trunk = mat("trunk", (0.45, 0.30, 0.18), 0.9)
tree_objs = []
for y in range(2, N - 2, 2):
    for x in range(2, N - 2, 2):
        if land[y, x] and 0.08 < elev[y, x] < 0.58 and rng.random() < 0.16:
            h = height(y, x)
            X, Y = x - cx_ + rng.uniform(-0.8, 0.8), -(y - cy_) + rng.uniform(-0.8, 0.8)
            s = rng.uniform(0.9, 1.4)
            c = add("primitive_cone_add", 3, vertices=5, radius1=1.3 * s, depth=3.2 * s, location=(X, Y, h + 2.4 * s))
            c.data.materials.append(m_leaf if rng.random() < 0.6 else m_leaf2); c.rotation_euler[2] = rng.uniform(0, 6)
            t = add("primitive_cylinder_add", 3, vertices=5, radius=0.25 * s, depth=1.2 * s, location=(X, Y, h + 0.6 * s))
            t.data.materials.append(m_trunk)
            tree_objs += [c, t]
bpy.ops.object.select_all(action="DESELECT")
for o in tree_objs:
    o.select_set(True)
if tree_objs:
    bpy.context.view_layer.objects.active = tree_objs[0]
    bpy.ops.object.join()
    tag(bpy.context.object, 3)

# ------------------------------------------------------------ castles: stone 100+i, roofs 200+i
m_stone = mat("stone", (0.90, 0.88, 0.84), 0.8)
m_roof = mat("roof", (0.92, 0.92, 0.92), 0.5)
for i, (y, x) in enumerate(caps, 1):
    h = height(y, x)
    X, Y = x - cx_, -(y - cy_)
    stone, roofs = [], []
    k = add("primitive_cube_add", 100 + i, size=1, location=(X, Y, h + 1.6)); k.scale = (4.5, 4.5, 3.2)
    bpy.ops.object.transform_apply(scale=True); stone.append(k)
    for dx in (-2.3, 2.3):
        for dy in (-2.3, 2.3):
            stone.append(add("primitive_cylinder_add", 100 + i, vertices=6, radius=1.1, depth=5.4, location=(X + dx, Y + dy, h + 2.7)))
            roofs.append(add("primitive_cone_add", 200 + i, vertices=6, radius1=1.5, depth=2.4, location=(X + dx, Y + dy, h + 6.6)))
    stone.append(add("primitive_cylinder_add", 100 + i, vertices=6, radius=1.6, depth=7.6, location=(X, Y, h + 3.8)))
    roofs.append(add("primitive_cone_add", 200 + i, vertices=6, radius1=2.1, depth=3.2, location=(X, Y, h + 9.2)))
    for group, m_, code in ((stone, m_stone, 100 + i), (roofs, m_roof, 200 + i)):
        bpy.ops.object.select_all(action="DESELECT")
        for o in group:
            o.data.materials.append(m_); o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        bpy.ops.object.join()
        tag(bpy.context.object, code)
        ob = bpy.context.object
        bpy.context.scene.cursor.location = (X, Y, h)
        bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
        ob.scale = (1.5, 1.5, 1.5)

# ------------------------------------------------------------ camera, light
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 50
el, az, D = math.radians(50), math.radians(24), 600
cam.location = (-D * math.cos(el) * math.sin(az), -D * math.cos(el) * math.cos(az), D * math.sin(el))
cam.rotation_euler = (math.radians(90) - el, 0, -az)
cam.data.clip_end = 3000
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4.0; sun.data.angle = math.radians(3); sun.rotation_euler = (math.radians(50), 0, math.radians(-60))
sun.data.color = (1.0, 0.94, 0.84)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (*lin((0.62, 0.84, 0.96)), 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
sc.render.resolution_x, sc.render.resolution_y = RW, RH
sc.render.film_transparent = False
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try:
        sc.render.engine = eng; break
    except Exception:
        pass
try:
    sc.eevee.taa_render_samples = 24
    sc.eevee.use_shadows = True
except Exception:
    pass
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
pref = f"dio_{seed}"
t0 = time.time()
sc.render.filepath = os.path.abspath(pref + "_beauty.png")
bpy.ops.render.render(write_still=True)
print("beauty", round(time.time() - t0, 1), flush=True)

# ------------------------------------------------------------ id pass (Cycles, 1 sample, emission override)
idm = bpy.data.materials.new("idmat"); idm.use_nodes = True
nt = idm.node_tree
for n_ in list(nt.nodes): nt.nodes.remove(n_)
ga = nt.nodes.new("ShaderNodeAttribute"); ga.attribute_type = "GEOMETRY"; ga.attribute_name = "cid"
oa = nt.nodes.new("ShaderNodeAttribute"); oa.attribute_type = "OBJECT"; oa.attribute_name = "code"
sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(ga.outputs["Vector"], sep.inputs[0])
comb = nt.nodes.new("ShaderNodeCombineXYZ")
nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(sep.outputs["Y"], comb.inputs["Y"])
nt.links.new(oa.outputs["Fac"], comb.inputs["Z"])
em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(comb.outputs[0], em.inputs["Color"])
out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs["Surface"])
bpy.context.view_layer.material_override = idm
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.filter_width = 0.01
sc.render.film_transparent = True
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
sc.render.filepath = os.path.abspath(pref + "_id.exr")
bpy.ops.render.render(write_still=True)
cappx = []
for (y, x) in caps:
    co = bpy_extras.object_utils.world_to_camera_view(sc, cam, mathutils.Vector((x - cx_, -(y - cy_), height(y, x) + 8)))
    cappx.append((co.x * RW, (1 - co.y) * RH))
json.dump(dict(seed=seed, res=RW, res_h=RH, caps=cappx, house_cells=[], flag_cells=[]), open(pref + "_info.json", "w"))
print("done", round(time.time() - t0, 1), flush=True)
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "dio_idconv.py"), str(seed)], check=True)
