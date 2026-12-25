# Nomi's worlds – interchangeable sets around Nomi (Nomi herself is never changed).
# Use in a day script right after `exec(src)` of anim.py:
#     exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("bedroom")
# and inside the per-frame loop call `world_tick(t)` (falling snow, floating bubbles, twinkling lights).
# Worlds: night (original), bedroom, snow, kitchen, bath, meadow, crystal (Nomi's underground home).  Nomi stands at the origin on z = 0.
import bpy, math, random
from mathutils import Vector

WORLD_TICKS = []

def world_tick(t):
    for fn in WORLD_TICKS: fn(t)

# ---------------- helpers
def _obj(): return bpy.context.object

def _m(name, base, **kw):
    return mat(name, base, **kw)

def _nodes_mat(name, build):
    """Material with a procedural colour: build(nt, bsdf) wires textures into the Principled BSDF."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; build(nt, b); return m

def _ramp(nt, fac_out, c0, c1, p0=0.0, p1=1.0, const=False):
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].color = (*c0, 1); e[1].color = (*c1, 1); e[0].position = p0; e[1].position = p1
    if const: r.color_ramp.interpolation = "CONSTANT"
    nt.links.new(fac_out, r.inputs["Fac"]); return r

def _sky(c_low, c_high, strength=0.6, p_low=0.0, p_high=0.3):
    w = bpy.data.worlds.new("w_" + str(len(bpy.data.worlds))); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    r = _ramp(nt, sep.outputs["Z"], c_low, c_high, p_low, p_high)
    nt.links.new(r.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength

def _prim(kind, loc, m, scale=(1, 1, 1), rot=(0, 0, 0), sm=0, **kw):
    getattr(bpy.ops.mesh, "primitive_" + kind + "_add")(location=loc, rotation=rot, **kw)
    o = _obj(); o.scale = scale; o.data.materials.append(m)
    if sm: smooth(o, sm)
    return o

def _point(loc, energy, col, size=0.3):
    bpy.ops.object.light_add(type="POINT", location=loc); o = _obj()
    o.data.energy = energy; o.data.color = col; o.data.shadow_soft_size = size; o.visible_glossy = False
    return o

def _area(loc, target, size, energy, col):
    bpy.ops.object.light_add(type="AREA", location=loc); o = _obj()
    o.data.size = size; o.data.energy = energy; o.data.color = col; o.visible_glossy = False
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def _clear(keep_dust=False):
    for o in list(bpy.context.scene.objects):
        if o.type != "MESH" or not o.data.materials: continue
        n = o.data.materials[0].name
        if n == "floor" or (n.startswith("dust") and o.parent is None and not keep_dust):
            bpy.data.objects.remove(o, do_unlink=True)

def _floor(m, size=40):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, -0.02)); o = _obj(); o.data.materials.append(m); return o

def _wall(m, y=4.2, w=12, h=9):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, y, h/2 - 0.02), rotation=(math.radians(90), 0, 0))
    o = _obj(); o.scale = (w, h, 1); o.data.materials.append(m); return o

def _falling(n, cols, rad, box, speed, seed=3, emit_s=0.0, sway=0.15):
    """Particles that fall (snow) or rise (bubbles, speed < 0) in a box (x0,x1,y0,y1,z0,z1); wrap around."""
    rnd = random.Random(seed); ms = [_m(f"fall{seed}_{i}", c, rough=0.6, emit=c if emit_s else None, emit_s=emit_s) for i, c in enumerate(cols)]
    x0, x1, y0, y1, z0, z1 = box; items = []
    for i in range(n):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=rnd.uniform(*rad), subdivisions=2,
                                              location=(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(z0, z1)))
        o = _obj(); o.data.materials.append(rnd.choice(ms)); bpy.ops.object.shade_smooth()
        items.append((o, o.location.copy(), rnd.uniform(0.7, 1.3), rnd.uniform(0, 6.28)))
    H = z1 - z0
    def tick(t):
        for o, b, s, ph in items:
            z = (b.z - z0 - speed*s*t) % H + z0
            o.location = (b.x + sway*math.sin(t*1.3*s + ph), b.y, z)
    WORLD_TICKS.append(tick)
    return items

def _twinkle(objs, base, amp=0.6, speed=2.5):
    rnd = random.Random(11); ph = [rnd.uniform(0, 6.28) for _ in objs]
    def tick(t):
        for o, p in zip(objs, ph):
            m = o.data.materials[0].node_tree.nodes["Principled BSDF"]
            m.inputs["Emission Strength"].default_value = base*(1 + amp*math.sin(t*speed + p))
    WORLD_TICKS.append(tick)

def _fairy_lights(x0, x1, y, z, sag, n, seed=5):
    cols = [(1.0, 0.75, 0.35), (1.0, 0.55, 0.75), (0.55, 0.85, 1.0), (0.85, 1.0, 0.6)]
    bulbs = []
    for i in range(n):
        u = i/(n-1); x = x0 + (x1-x0)*u; zz = z - sag*4*u*(1-u)
        m = _m(f"fairy{seed}_{i}", cols[i % 4], emit=cols[i % 4], emit_s=12)
        bulbs.append(_prim("uv_sphere", (x, y, zz), m, radius=0.05, segments=12, ring_count=6))
    _twinkle(bulbs, 12, 0.5, 3.0)
    return bulbs

# ---------------- worlds
def w_night():
    pass                                   # the original look from concept.py

def w_bedroom():
    """Cozy kids' bedroom at night: wood floor, round rug, pastel wallpaper, window with moon, bed, lamp, fairy lights."""
    _clear()
    def wood(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.2
        wv.inputs["Distortion"].default_value = 0.6; wv.wave_type = "BANDS"; wv.bands_direction = "X"
        nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        r = _ramp(nt, wv.outputs["Fac"], (0.30, 0.16, 0.08), (0.48, 0.28, 0.14)); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.45; b.inputs["Coat Weight"].default_value = 0.3
    _floor(_nodes_mat("wood", wood))
    def paper(nt, b):                      # pastel lilac wallpaper with soft vertical stripes + tiny dots
        tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.bands_direction = "X"
        wv.inputs["Scale"].default_value = 18; nt.links.new(tc.outputs["UV"], wv.inputs["Vector"])
        r = _ramp(nt, wv.outputs["Fac"], (0.55, 0.40, 0.62), (0.68, 0.52, 0.72)); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.85
    _wall(_nodes_mat("wallpaper", paper), y=4.0)
    _prim("cylinder", (0, 0, -0.005), _m("rug", (0.85, 0.45, 0.62), rough=0.95), scale=(1.9, 1.5, 0.012), vertices=64)
    _prim("cylinder", (0, 0, 0.003), _m("rug2", (0.95, 0.70, 0.80), rough=0.95), scale=(1.5, 1.15, 0.008), vertices=64)
    # window with night sky + moon (left)
    wx, wz = -1.45, 3.0
    _prim("cube", (wx, 3.98, wz), _m("wframe", (0.95, 0.92, 0.88), rough=0.5), scale=(0.85, 0.06, 1.0))
    _prim("cube", (wx, 3.93, wz), _m("wglass", (0.05, 0.07, 0.2), emit=(0.10, 0.14, 0.38), emit_s=1.5), scale=(0.72, 0.02, 0.87))
    _prim("cube", (wx, 3.90, wz), _m("wbar", (0.95, 0.92, 0.88), rough=0.5), scale=(0.035, 0.03, 0.87))
    _prim("cube", (wx, 3.90, wz), _m("wbar2", (0.95, 0.92, 0.88), rough=0.5), scale=(0.72, 0.03, 0.035))
    _prim("uv_sphere", (wx + 0.3, 3.89, wz + 0.48), _m("moon", (1, 0.95, 0.7), emit=(1, 0.92, 0.65), emit_s=6), radius=0.17)
    for i, (dx, dz) in enumerate([(-0.45, 0.55), (-0.2, 0.2), (-0.5, -0.3), (0.45, -0.45), (0.15, -0.6), (-0.15, 0.7)]):
        _prim("ico_sphere", (wx + dx, 3.89, wz + dz), _m(f"wstar{i}", (1, 1, 1), emit=(1, 0.95, 0.85), emit_s=8), radius=0.025, subdivisions=1)
    for sg in (-1, 1):                     # curtains
        _prim("cube", (wx + sg*0.98, 3.85, wz - 0.05), _m("curtain", (0.95, 0.75, 0.55), rough=0.9), scale=(0.17, 0.05, 1.15), sm=1)
    # bed (right back)
    bx, by = 2.15, 2.6
    _prim("cube", (bx, by, 0.28), _m("bedframe", (0.92, 0.86, 0.80), rough=0.6), scale=(1.1, 1.5, 0.28), sm=1)
    _prim("cube", (bx, by, 0.66), _m("mattress", (0.98, 0.97, 0.95), rough=0.8), scale=(1.05, 1.45, 0.14), sm=2)
    _prim("cube", (bx, by - 0.25, 0.72), _m("blanket", (0.45, 0.70, 0.85), rough=0.9), scale=(1.08, 1.05, 0.13), sm=2)
    _prim("cube", (bx, by + 1.05, 0.85), _m("pillow", (1.0, 0.92, 0.95), rough=0.9), scale=(0.7, 0.3, 0.16), sm=2)
    _prim("cube", (bx, by + 1.45, 0.95), _m("headboard", (0.92, 0.86, 0.80), rough=0.6), scale=(1.1, 0.08, 0.95), sm=1)
    # nightstand + lamp (left back)
    nx, ny = -2.3, 2.8
    _prim("cube", (nx, ny, 0.38), _m("stand", (0.92, 0.86, 0.80), rough=0.6), scale=(0.4, 0.4, 0.38), sm=1)
    _prim("cylinder", (nx, ny, 0.95), _m("lampfoot", (1, 0.85, 0.6), rough=0.4), scale=(0.08, 0.08, 0.2))
    _prim("cone", (nx, ny, 1.35), _m("shade", (1, 0.9, 0.7), emit=(1, 0.72, 0.38), emit_s=4), radius1=0.32, radius2=0.18, depth=0.4)
    _point((nx, ny, 1.25), 90, (1.0, 0.72, 0.4), 0.2)
    _fairy_lights(-0.4, 3.0, 3.95, 4.3, 0.45, 13)
    _point((0.0, -2.5, 3.5), 120, (1.0, 0.82, 0.62), 1.0)     # warm fill so the room reads cozy
    _sky((0.03, 0.02, 0.06), (0.06, 0.04, 0.1), 0.3)

def w_snow():
    """Snowy forest clearing at dusk: soft snow ground, snow hills, pine trees with snow caps, falling snow."""
    _clear()
    snow = _m("snowground", (0.80, 0.86, 1.0), rough=0.7, sss=0.2, sss_col=(0.6, 0.8, 1.0))
    _floor(snow)
    for (x, y, sx, sz) in [(-3.5, 6, 3.0, 0.9), (3.0, 7, 3.5, 1.2), (0, 10, 5, 1.6), (-1.5, 3.5, 1.6, 0.35)]:
        _prim("uv_sphere", (x, y, -0.1), snow, scale=(sx, sx*0.8, sz), segments=32, ring_count=16, sm=1)
    pine = _m("pine", (0.06, 0.25, 0.20), rough=0.8); cap = _m("snowcap", (0.95, 0.96, 1.0), rough=0.6); trunk = _m("trunk", (0.25, 0.14, 0.08), rough=0.9)
    rnd = random.Random(7)
    for (x, y, s) in [(-2.2, 1.6, 0.9), (2.3, 2.2, 1.1), (-3.0, 3.6, 1.2), (3.2, 4.2, 1.3), (-3.6, 5.5, 1.3), (3.7, 6.0, 1.4), (-1.2, 7.5, 1.2), (1.3, 8.5, 1.5), (-4.5, 9, 1.6), (4.6, 10, 1.7)]:
        _prim("cylinder", (x, y, 0.25*s), trunk, scale=(0.09*s, 0.09*s, 0.25*s))
        for k in range(3):
            zz = s*(0.55 + k*0.55); r = s*(0.75 - k*0.2)
            _prim("cone", (x, y, zz), pine, radius1=r, radius2=0, depth=s*0.85)
            _prim("cone", (x, y, zz + s*0.22), cap, radius1=r*0.62, radius2=0, depth=s*0.42)
    _sky((0.98, 0.70, 0.72), (0.30, 0.30, 0.62), 0.9, 0.0, 0.35)
    _area((-3, -3, 6), (0, 0, 1), 5, 450, (1.0, 0.85, 0.85))
    _falling(70, [(1, 1, 1)], (0.012, 0.028), (-3.2, 3.2, 1.0, 4, -0.2, 5.5), 0.45, seed=21, emit_s=0.6)

def w_kitchen():
    """Nomi on a big kitchen table: wood table top, mint tiles, giant mug, plate of cookies, window light."""
    _clear()
    def table(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord"); wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 1.0
        wv.inputs["Distortion"].default_value = 1.2; wv.bands_direction = "Y"; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        r = _ramp(nt, wv.outputs["Fac"], (0.55, 0.36, 0.20), (0.72, 0.52, 0.32)); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.5
    _floor(_nodes_mat("tablewood", table), size=30)
    def tiles(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick")
        br.inputs["Color1"].default_value = (0.62, 0.86, 0.80, 1); br.inputs["Color2"].default_value = (0.70, 0.90, 0.84, 1)
        br.inputs["Mortar"].default_value = (0.95, 0.95, 0.92, 1); br.inputs["Scale"].default_value = 9; br.inputs["Mortar Size"].default_value = 0.02
        br.offset = 0.0; nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.25
    _wall(_nodes_mat("tiles", tiles), y=4.4)
    cer = _m("mug", (0.98, 0.55, 0.55), rough=0.3, coat=0.4)
    mug = _prim("cylinder", (1.75, 2.2, 1.2), cer, scale=(0.95, 0.95, 1.2), vertices=48)
    _prim("torus", (2.65, 2.2, 1.3), cer, rot=(math.radians(90), 0, 0), major_radius=0.42, minor_radius=0.1)
    _prim("cylinder", (1.75, 2.2, 2.38), _m("cocoa", (0.30, 0.15, 0.08), rough=0.2), scale=(0.86, 0.86, 0.04), vertices=48)
    for i, (dx, dy) in enumerate([(-0.25, 0.1), (0.2, -0.15), (0.1, 0.3)]):     # marshmallows
        _prim("cube", (1.75 + dx, 2.2 + dy, 2.46), _m(f"marsh{i}", (1, 0.95, 0.97), rough=0.8), scale=(0.13, 0.13, 0.1), sm=2)
    _prim("cylinder", (-2.0, 1.9, 0.04), _m("plate", (0.97, 0.97, 0.95), rough=0.2), scale=(1.1, 1.1, 0.04), vertices=48)
    dough = _m("cookie", (0.80, 0.55, 0.28), rough=0.8); choc = _m("chip", (0.20, 0.10, 0.05), rough=0.5)
    rnd = random.Random(3)
    for (x, y, z, tilt) in [(-2.3, 1.8, 0.12, 0), (-1.7, 2.1, 0.12, 0), (-2.05, 1.95, 0.24, 8)]:
        _prim("cylinder", (x, y, z), dough, scale=(0.45, 0.45, 0.07), rot=(math.radians(tilt), 0, 0), vertices=32, sm=1)
        for k in range(6):
            a = rnd.uniform(0, 6.28); r = rnd.uniform(0.05, 0.33)
            _prim("ico_sphere", (x + r*math.cos(a), y + r*math.sin(a), z + 0.07), choc, radius=0.045, subdivisions=1)
    _area((-4, -1, 5), (0, 1, 1), 4, 650, (1.0, 0.92, 0.80))
    _point((0, -2.5, 3.5), 80, (1.0, 0.85, 0.7), 1.0)
    _sky((0.85, 0.80, 0.75), (0.95, 0.92, 0.88), 0.5)

def w_bath():
    """Bubble bath: pastel tiles, foam clouds, rubber duck, rising soap bubbles."""
    _clear()
    def tiles(nt, b, sc_=6):
        tc = nt.nodes.new("ShaderNodeTexCoord"); br = nt.nodes.new("ShaderNodeTexBrick"); br.offset = 0.0
        br.inputs["Color1"].default_value = (0.55, 0.75, 0.95, 1); br.inputs["Color2"].default_value = (0.62, 0.80, 0.97, 1)
        br.inputs["Mortar"].default_value = (0.95, 0.97, 1, 1); br.inputs["Scale"].default_value = sc_; br.inputs["Mortar Size"].default_value = 0.025
        br.inputs["Brick Width"].default_value = 0.5; br.inputs["Row Height"].default_value = 0.5
        nt.links.new(tc.outputs["UV"], br.inputs["Vector"]); nt.links.new(br.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.2
    _floor(_nodes_mat("floortiles", lambda nt, b: tiles(nt, b, 50))); _wall(_nodes_mat("walltiles", lambda nt, b: tiles(nt, b, 11)), y=4.0)
    foam = _m("foam", (0.97, 0.97, 1.0), rough=0.6, sss=0.3, sss_col=(0.8, 0.9, 1.0))
    rnd = random.Random(5)
    for cx, cy, n, spread in [(-2.0, 1.2, 14, 0.8), (2.1, 1.6, 16, 0.9), (0, 3.0, 18, 1.6), (-1.0, -0.6, 6, 0.4), (1.1, -0.5, 6, 0.4)]:
        for i in range(n):
            r = rnd.uniform(0.18, 0.42)
            _prim("uv_sphere", (cx + rnd.uniform(-spread, spread), cy + rnd.uniform(-0.4, 0.4), r*0.5), foam, radius=r, segments=20, ring_count=10, sm=1)
    duck = _m("duck", (1.0, 0.82, 0.15), rough=0.3, coat=0.5); beak = _m("beak", (1.0, 0.45, 0.1), rough=0.4); deye = _m("duckeye", (0.05, 0.05, 0.08), rough=0.1)
    dx, dy = 1.95, -0.3
    _prim("uv_sphere", (dx, dy, 0.42), duck, scale=(0.55, 0.42, 0.36), segments=32, ring_count=16, sm=1)
    _prim("uv_sphere", (dx - 0.32, dy - 0.05, 0.92), duck, radius=0.28, segments=32, ring_count=16, sm=1)
    _prim("uv_sphere", (dx - 0.6, dy - 0.08, 0.88), beak, scale=(0.16, 0.12, 0.05), segments=16, ring_count=8, sm=1)
    _prim("uv_sphere", (dx - 0.48, dy - 0.26, 1.0), deye, radius=0.045, segments=12, ring_count=6)
    _prim("uv_sphere", (dx + 0.45, dy, 0.6), duck, scale=(0.14, 0.18, 0.12), rot=(0, math.radians(-30), 0), segments=16, ring_count=8, sm=1)
    # soap bubbles (thin glass with a colourful sheen)
    bub = bpy.data.materials.new("bubble"); bub.use_nodes = True; b = bub.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 1, 1, 1); b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.0; b.inputs["IOR"].default_value = 1.05
    b.inputs["Thin Film Thickness"].default_value = 450 if "Thin Film Thickness" in b.inputs else 0
    items = []
    for i in range(16):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rnd.uniform(0.07, 0.2), segments=24, ring_count=12,
                                             location=(rnd.choice([-1, 1])*rnd.uniform(1.0, 2.6), rnd.uniform(-1.5, 2.5), rnd.uniform(0.3, 4.5)))
        o = _obj(); o.data.materials.append(bub); bpy.ops.object.shade_smooth()
        items.append((o, o.location.copy(), rnd.uniform(0.7, 1.3), rnd.uniform(0, 6.28)))
    def tick(t):
        for o, base, s, ph in items:
            o.location = (base.x + 0.12*math.sin(t*1.1*s + ph), base.y, (base.z - 0.3 + 0.35*s*t) % 4.4 + 0.3)
    WORLD_TICKS.append(tick)
    _area((-3, -3, 5.5), (0, 0, 1), 5, 500, (0.95, 0.97, 1.0))
    _sky((0.80, 0.88, 0.98), (0.92, 0.95, 1.0), 0.5)

def w_meadow():
    """Sunny spring meadow: green ground, rolling hills, flowers, fluffy clouds, blue sky."""
    _clear()
    def grass(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        r = _ramp(nt, nz.outputs["Fac"], (0.20, 0.50, 0.15), (0.40, 0.72, 0.25), 0.35, 0.65); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.9
        bm = nt.nodes.new("ShaderNodeBump"); nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 60
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"]); nt.links.new(nz2.outputs["Fac"], bm.inputs["Height"])
        bm.inputs["Strength"].default_value = 0.5; nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    g = _nodes_mat("grass", grass); _floor(g)
    for (x, y, sx, sz) in [(-4, 9, 5, 1.8), (4, 11, 6, 2.4), (0, 15, 8, 3.2)]:
        _prim("uv_sphere", (x, y, -0.2), g, scale=(sx, sx*0.6, sz), segments=32, ring_count=16, sm=1)
    rnd = random.Random(8); cen = _m("fcenter", (1.0, 0.82, 0.2), rough=0.6)
    stem = _m("stem", (0.2, 0.5, 0.15), rough=0.8)
    pet = [_m("petal_w", (1, 1, 1), rough=0.6), _m("petal_p", (1.0, 0.6, 0.78), rough=0.6), _m("petal_v", (0.75, 0.6, 1.0), rough=0.6)]
    for i in range(46):
        x = rnd.uniform(-2.6, 2.6); y = rnd.uniform(-2.2, 3.0)
        if abs(x) < 1.25 and y < 1.0: continue                    # keep Nomi's spot free
        z = 0.06; p = rnd.choice(pet)
        _prim("cylinder", (x, y, 0.03), stem, scale=(0.015, 0.015, 0.05))
        _prim("uv_sphere", (x, y, z + 0.02), cen, radius=0.06, segments=12, ring_count=6)
        for k in range(5):
            a = k*2*math.pi/5
            _prim("uv_sphere", (x + 0.11*math.cos(a), y + 0.11*math.sin(a), z), p, scale=(0.09, 0.05, 0.02),
                  rot=(0, 0, a), segments=12, ring_count=6)
    cloud = _m("cloud", (1, 1, 1), rough=0.8, emit=(1, 1, 1), emit_s=0.4)
    for cx, cz, s in [(-2.2, 5.0, 1.0), (2.4, 5.8, 1.2), (0.3, 6.8, 0.8)]:
        for k in range(5):
            _prim("uv_sphere", (cx + (k-2)*0.45*s, 12, cz + (0.25 if k in (1, 2, 3) else 0)*s + (0.2*s if k == 2 else 0)), cloud,
                  radius=(0.55 if k in (1, 2, 3) else 0.4)*s, segments=24, ring_count=12, sm=1)
    _sky((0.80, 0.90, 1.0), (0.32, 0.58, 0.98), 1.0, 0.0, 0.35)
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(-35))); s = _obj()
    s.data.energy = 3.0; s.data.color = (1.0, 0.95, 0.85); s.data.angle = math.radians(8); s.visible_glossy = False

CRYSTAL_FRIENDS = []      # the other Nomis of the crystal world (empties; day scripts may animate them)

def _mini_nomi(x, y, s, col, gem, seed, z=0.0):
    """A simple background Nomi in another colour (own primitives; our Nomi stays untouched)."""
    root_ = bpy.data.objects.new(f"friend{seed}", None); bpy.context.scene.collection.objects.link(root_)
    body = _m(f"fbody{seed}", col, rough=0.35, sss=0.4, sss_col=col, emit=col, emit_s=0.45)
    earm = _m(f"fear{seed}", tuple(min(1, c*1.08) for c in col), rough=0.6, emit=col, emit_s=0.35)
    eye = _m(f"feye{seed}", (0.06, 0.03, 0.14), rough=0.1)
    hl = _m(f"fhl{seed}", (1, 1, 1), emit=(1, 1, 1), emit_s=3)
    gm = _m(f"fgem{seed}", gem, rough=0.2, emit=gem, emit_s=3)
    blush = _m(f"fblush{seed}", (1.0, 0.55, 0.7), rough=0.6)
    parts = [_prim("uv_sphere", (0, 0, 0.62), body, scale=(1.0, 0.9, 0.85), radius=0.72, segments=32, ring_count=16, sm=1)]
    for sx in (-1, 1):
        parts.append(_prim("uv_sphere", (sx*0.42, 0.05, 1.2), earm, scale=(0.75, 0.55, 1.3), rot=(0.1, sx*0.55, 0), radius=0.24, segments=20, ring_count=10, sm=1))
        parts.append(_prim("uv_sphere", (sx*0.27, -0.6, 0.72), eye, scale=(0.8, 0.5, 1.0), radius=0.13, segments=20, ring_count=10, sm=1))
        parts.append(_prim("uv_sphere", (sx*0.24, -0.68, 0.78), hl, radius=0.035, segments=10, ring_count=6))
        parts.append(_prim("uv_sphere", (sx*0.47, -0.55, 0.55), blush, scale=(1, 0.4, 0.6), radius=0.07, segments=12, ring_count=6))
        parts.append(_prim("uv_sphere", (sx*0.5, -0.25, -0.0), body, scale=(1.0, 1.0, 0.6), radius=0.16, segments=16, ring_count=8, sm=1))
    parts.append(_prim("ico_sphere", (0, -0.62, 1.02), gm, scale=(1, 0.5, 1.2), radius=0.07, subdivisions=1))
    for o in parts: o.parent = root_
    root_.location = (x, y, z); root_.scale = (s, s, s)
    CRYSTAL_FRIENDS.append(root_)
    return root_

def w_crystal():
    """Nomi's home underground: a glowing crystal cave, glow mushrooms, floating light motes, many Nomis in other colours."""
    _clear()
    def rock(nt, b):
        tc = nt.nodes.new("ShaderNodeTexCoord"); nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        r = _ramp(nt, nz.outputs["Fac"], (0.07, 0.04, 0.14), (0.16, 0.10, 0.28), 0.35, 0.7); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.45
        bm = nt.nodes.new("ShaderNodeBump"); nz2 = nt.nodes.new("ShaderNodeTexNoise"); nz2.inputs["Scale"].default_value = 14
        nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"]); nt.links.new(nz2.outputs["Fac"], bm.inputs["Height"])
        bm.inputs["Strength"].default_value = 0.4; nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    rk = _nodes_mat("caverock", rock); _floor(rk)
    # cave walls: big lumpy rocks around the back and sides
    rnd = random.Random(31)
    for (x, y, sx, sz) in [(-5.2, 4.5, 2.4, 3.8), (5.3, 4.8, 2.6, 4.0), (-3.0, 10.5, 3.5, 5.0), (3.2, 10.8, 3.8, 5.2), (0, 13, 6, 6.5), (-5.6, 0.5, 1.6, 2.6), (5.6, 0.6, 1.6, 2.6)]:
        _prim("ico_sphere", (x, y, sz*0.35), rk, scale=(sx, sx*0.8, sz), subdivisions=3, sm=1)
    # crystal clusters (glowing)
    cols = [(0.05, 0.85, 0.75), (0.55, 0.15, 1.0), (1.0, 0.2, 0.6), (0.2, 0.45, 1.0)]
    cms = [_m(f"crystal{i}", c, rough=0.08, emit=c, emit_s=2.5) for i, c in enumerate(cols)]
    glow = []
    for (x, y, sc_) in [(-1.9, 0.6, 1.0), (2.0, 1.0, 1.2), (-2.6, 2.4, 1.4), (2.7, 2.6, 1.3), (-1.2, 4.2, 1.6), (1.0, 4.8, 1.5), (-3.2, 5.6, 1.8), (3.4, 6.0, 1.8), (-1.6, -0.9, 0.6), (1.6, -0.8, 0.7)]:
        m = rnd.choice(cms)
        for k in range(rnd.randint(3, 5)):
            h = sc_*rnd.uniform(0.45, 1.0); r = sc_*rnd.uniform(0.08, 0.14)
            tilt = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), 0)
            o = _prim("cone", (x + rnd.uniform(-0.2, 0.2)*sc_, y + rnd.uniform(-0.15, 0.15)*sc_, h*0.45), m, rot=tilt, vertices=6, radius1=r, radius2=r*0.15, depth=h)
            glow.append(o)
        if y > 1.5: _point((x, y - 0.6, 0.8*sc_), 6*sc_, m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value[:3], 0.6)
    _twinkle(glow, 2.5, 0.35, 1.6)
    # glow mushrooms
    stem = _m("mstem", (0.85, 0.85, 0.95), rough=0.6)
    caps = [_m("mcap0", (0.3, 0.95, 0.8), emit=(0.3, 0.95, 0.8), emit_s=3), _m("mcap1", (1.0, 0.6, 0.9), emit=(1.0, 0.6, 0.9), emit_s=3)]
    for i in range(14):
        x = rnd.uniform(-3.0, 3.0); y = rnd.uniform(-1.6, 3.5)
        if abs(x) < 1.3 and y < 1.2: continue
        s = rnd.uniform(0.6, 1.2)
        _prim("cylinder", (x, y, 0.08*s), stem, scale=(0.03*s, 0.03*s, 0.08*s))
        _prim("uv_sphere", (x, y, 0.17*s), rnd.choice(caps), scale=(0.12*s, 0.12*s, 0.06*s), segments=16, ring_count=8, sm=1)
    # the other Nomis, hopping in the background
    friends = [(-1.5, 5.0, 0.6, (0.35, 0.95, 0.7), (1.0, 0.55, 0.8), 1.1), (1.6, 5.4, 0.62, (1.0, 0.62, 0.4), (0.5, 0.8, 1.0), 1.4),
               (-0.75, 7.6, 0.6, (0.45, 0.65, 1.0), (1.0, 0.9, 0.5), 2.3), (2.2, 2.6, 0.48, (1.0, 0.55, 0.78), (0.4, 1.0, 0.9), 0.0),
               (-2.2, 2.4, 0.48, (0.98, 0.9, 0.5), (0.75, 0.45, 1.0), 0.0)]
    for (x, y, s, c, g, z) in friends:                 # rock ledges for the friends in the back
        if z > 0: _prim("ico_sphere", (x, y + 0.25, z*0.45), rk, scale=(0.8, 0.65, z*0.55), subdivisions=2, sm=1)
    fr = [_mini_nomi(x, y, s, c, g, i, z) for i, (x, y, s, c, g, z) in enumerate(friends)]
    ph = [rnd.uniform(0, 6.28) for _ in fr]; sp = [rnd.uniform(2.4, 3.4) for _ in fr]
    base = [o.location.copy() for o in fr]; s0 = [o.scale.x for o in fr]
    def hop(t):
        for o, b, p, w, s in zip(fr, base, ph, sp, s0):
            u = (t*w/(2*math.pi) + p) % 1.0
            h = max(0.0, math.sin(u*2*math.pi))
            o.location = (b.x + 0.06*math.sin(t*0.7 + p), b.y, b.z + 0.35*s*h)
            sq = 0.12*max(0.0, -math.sin(u*2*math.pi))
            o.scale = (s*(1 + sq), s*(1 + sq), s*(1 - sq + 0.05*h))
    WORLD_TICKS.append(hop)
    # floating light motes (rise slowly)
    _falling(40, [(0.6, 1.0, 0.95), (0.85, 0.6, 1.0), (1.0, 0.75, 0.9)], (0.012, 0.03), (-3.2, 3.2, 0.6, 5, -0.2, 4.5), -0.25, seed=41, emit_s=6)
    _sky((0.05, 0.03, 0.10), (0.10, 0.06, 0.20), 0.3, 0.0, 0.6)
    _area((-2, -4, 5), (0, 0, 0.8), 4, 160, (0.8, 0.75, 1.0))          # soft key so Nomi reads (no glossy reflection)

WORLDS = {"night": w_night, "bedroom": w_bedroom, "snow": w_snow, "kitchen": w_kitchen, "bath": w_bath, "meadow": w_meadow, "crystal": w_crystal}

WORLD_LENS = {"night": 50}          # wider shot in the sets so the world reads (Nomi stays the star)

def strip_stars():
    """Sascha 2026-12-23: no stars stuck on/around Nomi (inner jelly stars + stardust attached to her)."""
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is not None:
            bpy.data.objects.remove(o, do_unlink=True)

def set_world(name, lens=None):
    strip_stars()
    WORLDS[name]()
    bpy.context.scene.camera.data.lens = lens or WORLD_LENS.get(name, 38)
    world_tick(0.0)
