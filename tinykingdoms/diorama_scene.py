"""Build a floating-island diorama in Blender from a sim seed and pre-render it.
Outputs: dio_SEED_beauty.png (RGBA), dio_SEED_id.exr (R=gx, G=gy, B=code) and dio_SEED_info.json
Usage: python3 diorama_scene.py SEED [RES] [SAMPLES]
"""
import sys, os, json, math, time
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim import run, N
import bpy

seed = int(sys.argv[1])
RES = int(sys.argv[2]) if len(sys.argv) > 2 else 2160
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 48
UPG = 2                       # grid upsampling for the mesh
G = N * UPG                   # mesh grid size
CS = 1.0 / UPG                # cell size in world units (sim cell = 1 unit)
HMAX = 16.0
ANIME = os.environ.get("TK_STYLE", "anime") == "anime"

r = run(seed)
land, elev = r["land"], r["elev"]
rng = np.random.default_rng(seed + 5)

# ---------------------------------------------------------------- heightfield
lm = ndimage.gaussian_filter(ndimage.zoom(land.astype(float), UPG, order=1), 1.2) > 0.5
e = np.clip(ndimage.zoom(elev, UPG, order=3), 0, 1)
det = ndimage.gaussian_filter(rng.standard_normal((G, G)), 2.5); det /= det.std()
dist_in = ndimage.distance_transform_edt(lm)
h = 1.2 + e ** 1.4 * HMAX + det * 0.25
h = np.where(lm, h, 0)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(name, base=None, rough=0.8, vcol=False, stone=False, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    if base is not None:
        bsdf.inputs["Base Color"].default_value = (*base, 1)
    if vcol:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        if stone:
            v = nt.nodes.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 0.45
            tc = nt.nodes.new("ShaderNodeTexCoord")
            nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
            mr = nt.nodes.new("ShaderNodeMapRange")
            mr.inputs[1].default_value = 0.0; mr.inputs[2].default_value = 0.12
            mr.inputs[3].default_value = 0.45; mr.inputs[4].default_value = 1.0
            nt.links.new(v.outputs["Distance"], mr.inputs[0])
            mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
            mul.inputs[0].default_value = 1.0
            nt.links.new(a.outputs["Color"], mul.inputs[6])
            nt.links.new(mr.outputs[0], mul.inputs[7])
            nt.links.new(mul.outputs[2], bsdf.inputs["Base Color"])
            bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6
            nt.links.new(mr.outputs[0], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
        else:
            nt.links.new(a.outputs["Color"], bsdf.inputs["Base Color"])
    if ANIME:
        toonify(nt, bsdf, base)
    return m


def toonify(nt, bsdf, base):
    """cel shading: diffuse -> Shader to RGB -> constant ramp -> x base colour -> emission"""
    links = bsdf.inputs["Base Color"].links
    src = links[0].from_socket if links else None
    nrm = bsdf.inputs["Normal"].links
    diff = nt.nodes.new("ShaderNodeBsdfDiffuse")
    if src is not None:
        nt.links.new(src, diff.inputs["Color"])
    else:
        diff.inputs["Color"].default_value = (1, 1, 1, 1)
    if nrm:
        nt.links.new(nrm[0].from_socket, diff.inputs["Normal"])
    s2r = nt.nodes.new("ShaderNodeShaderToRGB")
    nt.links.new(diff.outputs["BSDF"], s2r.inputs["Shader"])
    bw = nt.nodes.new("ShaderNodeRGBToBW")
    nt.links.new(s2r.outputs["Color"], bw.inputs["Color"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp; cr.interpolation = "CONSTANT"
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.50, 0.50, 0.62, 1)
    cr.elements[1].position = 0.10; cr.elements[1].color = (0.80, 0.80, 0.86, 1)
    e3 = cr.elements.new(0.32); e3.color = (1.0, 1.0, 1.0, 1)
    nt.links.new(bw.outputs["Val"], ramp.inputs["Fac"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    if src is not None:
        nt.links.new(src, mul.inputs[6])
    else:
        mul.inputs[6].default_value = (*(base if base is not None else (1, 1, 1)), 1)
    nt.links.new(ramp.outputs["Color"], mul.inputs[7])
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(mul.outputs[2], em.inputs["Color"])
    out = nt.nodes["Material Output"]
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])


def mesh_obj(name, verts, faces, cols=None, material=None, code=1, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if cols is not None:
        ca = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.concatenate([cols, np.ones((len(cols), 1))], 1).astype(np.float32).ravel())
    if smooth:
        me.shade_smooth()
    ob = bpy.data.objects.new(name, me)
    sc.collection.objects.link(ob)
    if material:
        ob.data.materials.append(material)
    ob["code"] = float(code)
    return ob


# ---------------------------------------------------------------- terrain top
idx = -np.ones((G + 1, G + 1), np.int64)
# vertex grid: vertex (i,j) at corner; a corner is used if any adjacent cell is land
cellland = lm
used = np.zeros((G + 1, G + 1), bool)
used[:-1, :-1] |= cellland; used[1:, :-1] |= cellland; used[:-1, 1:] |= cellland; used[1:, 1:] |= cellland
vi, vj = np.nonzero(used)
idx[vi, vj] = np.arange(len(vi))
# corner height = mean of adjacent land cells
hp = np.pad(np.where(lm, h, np.nan), 1, constant_values=np.nan)
stack = np.stack([hp[:-1, :-1], hp[1:, :-1], hp[:-1, 1:], hp[1:, 1:]])
ch = np.nanmean(stack, 0)
ep = np.pad(np.where(lm, e, np.nan), 1, constant_values=np.nan)
ce = np.nanmean(np.stack([ep[:-1, :-1], ep[1:, :-1], ep[:-1, 1:], ep[1:, 1:]]), 0)
# world coords: x = col, y = -(row) so the map is not mirrored
X = vj * CS; Y = -(vi * CS); Z = ch[vi, vj]
verts = np.stack([X, Y, Z], 1)
ci, cj = np.nonzero(cellland)
faces = np.stack([idx[ci, cj], idx[ci, cj + 1], idx[ci + 1, cj + 1], idx[ci + 1, cj]], 1)

# vertex colours
GRASS_L = np.array([0.30, 0.62, 0.16]); GRASS_D = np.array([0.16, 0.42, 0.10])
if ANIME:
    GRASS_L = np.array([0.36, 0.80, 0.24]); GRASS_D = np.array([0.22, 0.62, 0.16])
SAND = np.array([0.80, 0.70, 0.42]); ROCK = np.array([0.42, 0.38, 0.33]); SNOW = np.array([0.92, 0.94, 0.96])
cev = ce[vi, vj]
nz = ndimage.gaussian_filter(rng.standard_normal((G + 1, G + 1)), 3); nz = (nz / nz.std())[vi, vj]
gmix = np.clip(0.5 + 0.35 * nz, 0, 1)[:, None]
col = GRASS_L * (1 - gmix) + GRASS_D * gmix
dpad = np.pad(dist_in, 1)
dcorner = np.max(np.stack([dpad[:-1, :-1], dpad[1:, :-1], dpad[:-1, 1:], dpad[1:, 1:]]), 0)[vi, vj]
coast = np.clip(1 - (dcorner - 1) / 3, 0, 1)[:, None] * (cev < 0.12)[:, None]
col = col * (1 - coast) + SAND * coast
rk = np.clip((cev - 0.55) / 0.2, 0, 1)[:, None]
col = col * (1 - rk) + ROCK * rk
sn = np.clip((cev - 0.85) / 0.08, 0, 1)[:, None]
col = col * (1 - sn) + SNOW * sn
m_top = mat("top", vcol=True, rough=0.9)
top = mesh_obj("terrain", verts, faces, col, m_top, code=1)

# ---------------------------------------------------------------- cliffs (side walls)
edges = {}
for f in faces:
    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[3]), (f[3], f[0])):
        key = (min(a, b), max(a, b))
        edges[key] = edges.get(key, 0) + 1
bnd = [k for k, c in edges.items() if c == 1]
bverts = sorted(set([v for e_ in bnd for v in e_]))
bmap = {v: k for k, v in enumerate(bverts)}
wv, wc, wf = [], [], []
STONE_T = np.array([0.36, 0.32, 0.28]); STONE_B = np.array([0.20, 0.18, 0.17])
if ANIME:
    STONE_T = np.array([0.62, 0.46, 0.32]); STONE_B = np.array([0.38, 0.27, 0.20])
ICX, ICY = verts[:, 0].mean(), verts[:, 1].mean()
lowz = {}
dn = ndimage.gaussian_filter(rng.standard_normal((G + 1, G + 1)), 4); dn /= dn.std()
dn2 = ndimage.gaussian_filter(rng.standard_normal((G + 1, G + 1)), 1.0); dn2 /= dn2.std()
for k, v in enumerate(bverts):
    x, y, z = verts[v]
    depth = 9 + 3.5 * dn[vi[v], vj[v]] + 0.4 * dn2[vi[v], vj[v]]
    wv.append((x, y, z + 0.05)); wc.append(GRASS_D * 0.9)        # grass lip
    wv.append((x, y, z - 1.0)); wc.append(STONE_T)
    wv.append((ICX + (x - ICX) * 0.86, ICY + (y - ICY) * 0.86, z - depth * 1.3)); wc.append(STONE_B)
for (a, b) in bnd:
    A, B = bmap[a] * 3, bmap[b] * 3
    wf.append((A, B, B + 1, A + 1))
    wf.append((A + 1, B + 1, B + 2, A + 2))
m_wall = mat("wall", vcol=True, rough=0.95, stone=True)
mesh_obj("cliffs", np.array(wv), wf, np.array(wc), m_wall, code=2, smooth=False)


# ---------------------------------------------------------------- props
def height_at(gx, gy):
    """gx, gy in sim-cell units (0..N)"""
    i = int(np.clip(gy * UPG, 0, G - 1)); j = int(np.clip(gx * UPG, 0, G - 1))
    return float(h[i, j]), bool(lm[i, j]), float(e[i, j])


def proto_pine():
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=1.0, depth=2.2, location=(0, 0, 1.9))
    a = bpy.context.object
    bpy.ops.mesh.primitive_cone_add(vertices=7, radius1=0.75, depth=1.8, location=(0, 0, 2.9))
    b = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.22, depth=1.2, location=(0, 0, 0.6))
    c = bpy.context.object
    for o, m_ in ((a, m_leaf), (b, m_leaf), (c, m_trunk)):
        o.data.materials.append(m_)
    for o in (a, b, c): o.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    p = bpy.context.object; p.name = "pine"
    sc.collection.objects.unlink(p)
    return p.data


def proto_round():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.05, location=(0, 0, 2.0))
    a = bpy.context.object
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.22, depth=1.4, location=(0, 0, 0.7))
    c = bpy.context.object
    a.data.materials.append(m_leaf2); c.data.materials.append(m_trunk)
    for o in (a, c): o.select_set(True)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.join()
    p = bpy.context.object; p.name = "round"
    sc.collection.objects.unlink(p)
    return p.data


def proto_house():
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.5)); a = bpy.context.object
    a.scale = (1.6, 1.2, 1.0); bpy.ops.object.transform_apply(scale=True)
    a.data.materials.append(m_wallh)
    sc.collection.objects.unlink(a)
    me = bpy.data.meshes.new("roof")
    me.from_pydata([(-0.95, -0.75, 1), (0.95, -0.75, 1), (0.95, 0.75, 1), (-0.95, 0.75, 1), (-0.95, 0, 1.75), (0.95, 0, 1.75)], [],
                   [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)])
    me.materials.append(m_roof)
    return a.data, me


def proto_banner():
    me = bpy.data.meshes.new("banner")
    v, f = [], []
    for a_ in range(5):
        u = a_ / 4
        for b_ in range(2):
            v.append((u * 1.6, 0.15 * math.sin(u * 4), 3.4 - b_ * 1.0 - 0.15 * u))
    for a_ in range(4):
        f.append((a_ * 2, a_ * 2 + 2, a_ * 2 + 3, a_ * 2 + 1))
    me.from_pydata(v, [], f); me.materials.append(m_flag)
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.09, depth=3.6, location=(0, 0, 1.8))
    p = bpy.context.object; p.data.materials.append(m_pole); sc.collection.objects.unlink(p)
    return me, p.data


m_leaf = mat("leaf", (0.07, 0.42, 0.14) if ANIME else (0.07, 0.30, 0.08), 0.8)
m_leaf2 = mat("leaf2", (0.30, 0.68, 0.14) if ANIME else (0.18, 0.45, 0.10), 0.8)
m_trunk = mat("trunk", (0.25, 0.15, 0.07), 0.9)
m_wallh = mat("hwall", (0.78, 0.70, 0.56), 0.9)
m_roof = mat("roof", (0.55, 0.22, 0.12), 0.7)
m_stone = mat("stone", (0.74, 0.72, 0.68), 0.85)
m_stone_d = mat("stoned", (0.45, 0.43, 0.40), 0.9)
m_flag = mat("flag", (0.95, 0.95, 0.95), 0.6)
m_pole = mat("pole", (0.2, 0.15, 0.1), 0.6)
bpy.ops.object.select_all(action="DESELECT")
pine, roundt = proto_pine(), proto_round()
house, roofm = proto_house()
banner, polem = proto_banner()

caps = r["caps"]
capxy = [(c[1] + 0.5, c[0] + 0.5) for c in caps]
forest = ndimage.gaussian_filter(rng.standard_normal((N, N)), 4); forest /= forest.std()
n_tree = 0
for gy in range(1, N - 1):
    for gx in range(1, N - 1):
        if not land[gy, gx]:
            continue
        ev = elev[gy, gx]
        if ev < 0.04 or ev > 0.62:
            continue
        if min((gx - cx) ** 2 + (gy - cy) ** 2 for cx, cy in capxy) < 36:
            continue
        p = 0.03 + 0.16 * (forest[gy, gx] > 0.2)
        if rng.random() > p:
            continue
        x, y = gx + rng.uniform(0, 1), gy + rng.uniform(0, 1)
        hz, ok, ee = height_at(x, y)
        if not ok:
            continue
        me_ = pine if (ee > 0.3 or rng.random() < 0.35) else roundt
        ob = bpy.data.objects.new("t", me_)
        s = rng.uniform(1.4, 2.2)
        ob.scale = (s, s, s * rng.uniform(0.9, 1.2))
        ob.location = (x, -y, hz - 0.1)
        ob.rotation_euler = (0, 0, rng.uniform(0, 6.28))
        ob["code"] = 3.0
        sc.collection.objects.link(ob)
        n_tree += 1
# villages: near capitals and scattered hamlets; roofs get code 2000+k (recoloured by owner)
n_house = 0
house_cells = []
centers = [(cx, cy, 9, 7, 14) for (cx, cy) in capxy]
lowl = np.argwhere(land & (elev > 0.04) & (elev < 0.35))
for _ in range(14):
    gy_, gx_ = lowl[rng.integers(len(lowl))]
    centers.append((gx_ + 0.5, gy_ + 0.5, 5, 0, 6))
for (cx, cy, nh, r0, r1) in centers:
    for k in range(nh):
        a = rng.uniform(0, 6.28); rr = rng.uniform(r0, r1)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        hz, ok, ee = height_at(x, y)
        if not ok or ee > 0.5:
            continue
        s_ = rng.uniform(1.5, 2.0); rot = rng.choice([0, 1.57]) + rng.normal(0, 0.15)
        for me_, code in ((house, 3.0), (roofm, 2000.0 + len(house_cells))):
            ob = bpy.data.objects.new("h", me_)
            ob.scale = (s_, s_, s_); ob.location = (x, -y, hz - 0.05); ob.rotation_euler = (0, 0, rot)
            ob["code"] = code
            sc.collection.objects.link(ob)
        house_cells.append((int(min(N - 1, max(0, y))), int(min(N - 1, max(0, x)))))
        n_house += 1

# banners spread over the land (code 1000+k, recoloured by the owner of their cell)
flag_cells = []
cand = np.argwhere(land & (elev < 0.6))
rng.shuffle(cand)
for (gy_, gx_) in cand:
    if len(flag_cells) >= 70:
        break
    if any((gy_ - a_) ** 2 + (gx_ - b_) ** 2 < 14 ** 2 for a_, b_ in flag_cells):
        continue
    if min((gx_ + .5 - cx) ** 2 + (gy_ + .5 - cy) ** 2 for cx, cy in capxy) < 64:
        continue
    x, y = gx_ + 0.5, gy_ + 0.5
    hz, ok, ee = height_at(x, y)
    if not ok:
        continue
    rot = rng.uniform(0, 6.28)
    for me_, code in ((polem, 3.0), (banner, 1000.0 + len(flag_cells))):
        ob = bpy.data.objects.new("b", me_)
        ob.scale = (1.3, 1.3, 1.3); ob.location = (x, -y, hz - 0.05); ob.rotation_euler = (0, 0, rot)
        ob["code"] = code
        sc.collection.objects.link(ob)
    flag_cells.append((int(gy_), int(gx_)))

# castles (code 100+i) and flags (code 200+i)
for i, (cx, cy) in enumerate(capxy, 1):
    hz, ok, ee = height_at(cx, cy)
    parts = []
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, -cy, hz + 1.6)); k_ = bpy.context.object
    k_.scale = (4.2, 4.2, 3.4); parts.append(k_)
    for dx in (-2.1, 2.1):
        for dy in (-2.1, 2.1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.95, depth=5.2, location=(cx + dx, -cy + dy, hz + 2.5))
            parts.append(bpy.context.object)
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.2, depth=2.0, location=(cx + dx, -cy + dy, hz + 6.1))
            cone = bpy.context.object; cone.data.materials.append(m_roof); parts.append(cone)
    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=1.5, depth=7.0, location=(cx, -cy, hz + 3.5))
    parts.append(bpy.context.object)
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=1.9, depth=2.6, location=(cx, -cy, hz + 8.3))
    cone = bpy.context.object; cone.data.materials.append(m_roof); parts.append(cone)
    for p_ in parts:
        if not p_.data.materials:
            p_.data.materials.append(m_stone)
    bpy.ops.object.select_all(action="DESELECT")
    for p_ in parts: p_.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    cas = bpy.context.object; cas.name = f"castle{i}"; cas["code"] = 100.0 + i
    bpy.context.scene.cursor.location = (cx, -cy, hz)
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    cas.scale = tuple(v * 1.5 for v in cas.scale)
    # pole + flag
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.18, depth=6.0, location=(cx, -cy, hz + 15.5))
    pole = bpy.context.object; pole.data.materials.append(m_pole); pole["code"] = 3.0
    fme = bpy.data.meshes.new("flag")
    fv = []; ff = []
    for a_ in range(7):
        u = a_ / 6
        for b_ in range(2):
            fv.append((cx + u * 4.6, -cy + 0.35 * math.sin(u * 4), hz + 18.3 - b_ * 2.7 - 0.3 * u))
    for a_ in range(6):
        ff.append((a_ * 2, a_ * 2 + 2, a_ * 2 + 3, a_ * 2 + 1))
    fme.from_pydata(fv, [], ff)
    fo = bpy.data.objects.new(f"flag{i}", fme); sc.collection.objects.link(fo)
    fo.data.materials.append(m_flag); fo["code"] = 200.0 + i

# small rocks / clouds
m_cloud = mat("cloud", (1, 1, 1), 1.0)
cx0, cy0 = (np.nonzero(land)[1].mean(), np.nonzero(land)[0].mean())
for k in range(7):
    a = rng.uniform(0, 6.28); rr = rng.uniform(N * 0.55, N * 0.7)
    x, y = cx0 + math.cos(a) * rr, cy0 + math.sin(a) * rr
    z = rng.uniform(-10, 25)
    for j in range(5):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(3, 6),
                                              location=(x + rng.normal(0, 4), -y + rng.normal(0, 2), z + rng.normal(0, 1.2)))
        c = bpy.context.object; c.data.materials.append(m_cloud); c["code"] = 4.0
        c.scale[2] = 0.6
        bpy.ops.object.shade_smooth()

# ---------------------------------------------------------------- light, camera, render settings
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 4.2; sun.data.angle = math.radians(8); sun.data.color = (1.0, 0.95, 0.85)
sun.rotation_euler = (math.radians(48), math.radians(-12), math.radians(-35))
sc.collection.objects.link(sun)
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.55, 0.72, 0.80, 1); bg.inputs["Strength"].default_value = 0.55

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = "ORTHO"
ys_, xs_ = np.nonzero(land)
tx, ty = (xs_.min() + xs_.max()) / 2, -(ys_.min() + ys_.max()) / 2
cam.data.ortho_scale = max(xs_.max() - xs_.min(), ys_.max() - ys_.min()) * 1.3
el, az = math.radians(36), math.radians(45)
D = 400
cam.location = (tx - D * math.cos(el) * math.sin(az), ty - D * math.cos(el) * math.cos(az), 6 + D * math.sin(el))
cam.rotation_euler = (math.radians(90) - el, 0, -az)
cam.data.clip_end = 2000
sc.render.resolution_x = RES; sc.render.resolution_y = RES
sc.render.film_transparent = True
sc.render.engine = "CYCLES"
if ANIME:
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng; break
        except Exception:
            pass
    try:
        sc.eevee.taa_render_samples = 16
    except Exception:
        pass
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"
    sc.render.line_thickness = 1.6 * RES / 2160
    fs = bpy.context.view_layer.freestyle_settings
    fs.crease_angle = math.radians(125)
    if len(fs.linesets) == 0:
        fs.linesets.new("lines")
    for ls in fs.linesets:
        if ls.linestyle is None:
            ls.linestyle = bpy.data.linestyles.new("ink")
        ls.linestyle.color = (0.08, 0.06, 0.10)
        ls.select_by_visibility = True; ls.select_by_edge_types = True
        ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
sc.cycles.device = "CPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
if ANIME:
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
pref = f"dio_{seed}"
sc.render.filepath = os.path.abspath(pref + "_beauty.png")
t0 = time.time()
bpy.ops.render.render(write_still=True)
print("beauty", round(time.time() - t0, 1), "trees", n_tree, "houses", n_house, flush=True)

# ---------------------------------------------------------------- id pass
idm = bpy.data.materials.new("idmat"); idm.use_nodes = True
nt = idm.node_tree
for n_ in list(nt.nodes): nt.nodes.remove(n_)
geo = nt.nodes.new("ShaderNodeNewGeometry")
attr = nt.nodes.new("ShaderNodeAttribute"); attr.attribute_type = "OBJECT"; attr.attribute_name = "code"
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(geo.outputs["Position"], sep.inputs[0])
neg = nt.nodes.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1
nt.links.new(sep.outputs["Y"], neg.inputs[0])
comb = nt.nodes.new("ShaderNodeCombineXYZ")
nt.links.new(sep.outputs["X"], comb.inputs["X"]); nt.links.new(neg.outputs[0], comb.inputs["Y"])
nt.links.new(attr.outputs["Fac"], comb.inputs["Z"])
em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(comb.outputs[0], em.inputs["Color"])
out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs["Surface"])
bpy.context.view_layer.material_override = idm
sc.render.engine = "CYCLES"
sc.render.use_freestyle = False
sc.cycles.samples = 1
sc.cycles.use_denoising = False
sc.cycles.filter_width = 0.01
sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = os.path.abspath(pref + "_id.exr")
bpy.ops.render.render(write_still=True)
# projection of capitals to pixel coords
import bpy_extras
cappx = []
for (cx, cy) in capxy:
    hz, _, _ = height_at(cx, cy)
    co = bpy_extras.object_utils.world_to_camera_view(sc, cam, __import__("mathutils").Vector((cx, -cy, hz + 6)))
    cappx.append((co.x * RES, (1 - co.y) * RES))
json.dump(dict(seed=seed, res=RES, caps=cappx, house_cells=house_cells, flag_cells=flag_cells), open(pref + "_info.json", "w"))
print("done", round(time.time() - t0, 1), flush=True)
import subprocess
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "dio_idconv.py"), str(seed)], check=True)
