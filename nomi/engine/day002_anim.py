# Day 002: Nomi's first snow – a snowflake lands on its nose -> cross-eyed -> giant glitter sneeze
import bpy, math, random, os
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read()
# reuse Nomi + rig setup from anim.py, but not the day-1 spark/pose/render loop
src = src.split("# glowing spark")[0]
exec(src)

DUR = 8.0; NF = int(FPS*DUR); sc.frame_end = NF
T_LAND, T_AH, T_SNEEZE, T_BLESS, T_HOP = 1.5, 2.3, 3.5, 4.9, 5.6

dust = [o for o in sc.objects if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("dust") and o.parent is None]
dust0 = {o.name: o.location.copy() for o in dust}
rnd = random.Random(9); dph = {o.name: (rnd.uniform(0, 6.28), rnd.uniform(0.3, 0.8)) for o in dust}

# ---- falling snow (simple small spheres)
SNOW = mat("snow", (1, 1, 1), rough=0.6, emit=(0.85, 0.9, 1.0), emit_s=1.5)
R = random.Random(22); snow = []
for i in range(70):
    x = R.uniform(-2.6, 2.6); y = R.uniform(-2.0, 2.5)
    if abs(x) < 1.3 and -1.6 < y < -0.6: y = R.uniform(0.5, 2.5)   # nothing big right in front of the face
    bpy.ops.mesh.primitive_ico_sphere_add(radius=R.uniform(0.018, 0.04), subdivisions=2, location=(x, y, 0))
    o = bpy.context.object; smooth(o, 1); o.data.materials.append(SNOW)
    snow.append((o, x, y, R.uniform(0, 4.6), R.uniform(0.35, 0.6), R.uniform(0, 6.28)))

# ---- hero snowflake: six thin arms + centre, built from primitives
FL = mat("flake", (1, 1, 1), rough=0.3, emit=(0.8, 0.92, 1.0), emit_s=4)
hero = empty("hero", (0, 0, 3))
for k in range(3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 3), rotation=(0, math.radians(60*k), 0))
    a_ = bpy.context.object; a_.scale = (0.30, 0.014, 0.026); a_.data.materials.append(FL); bpy.context.view_layer.update()
    parent_keep(a_, hero)
    for s_ in (-1, 1):   # little side twigs
        for d_ in (-1, 1):
            ang = math.radians(60*k); px, pz = s_*0.09*math.cos(ang), -s_*0.09*math.sin(ang)
            bpy.ops.mesh.primitive_cube_add(size=1, location=(px, 0, 3 + pz), rotation=(0, ang + d_*math.radians(45), 0))
            b_ = bpy.context.object; b_.scale = (0.07, 0.012, 0.018); b_.data.materials.append(FL); bpy.context.view_layer.update(); parent_keep(b_, hero)
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.03, subdivisions=2, location=(0, 0, 3))
c_ = bpy.context.object; c_.data.materials.append(FL); parent_keep(c_, hero)

# ---- glitter burst for the sneeze
DUSTM = [m for m in bpy.data.materials if m.name.startswith("dust")]
burst = []
for i in range(90):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=R.uniform(0.02, 0.045), subdivisions=1, location=(0, 0, -5))
    o = bpy.context.object; o.data.materials.append(R.choice(DUSTM))
    th = R.uniform(-1.3, 1.3); el = R.uniform(-0.2, 1.0); sp = R.uniform(1.5, 3.4)
    burst.append((o, Vector((math.sin(th)*sp*0.9, -math.cos(th)*sp*0.5 - 0.6, el*sp*0.8 + 0.6))))

NOSE = Vector((0, -1.0, 0.98))   # between eyes and smile, on the jelly surface

def pose(t):
    # --- body: lean back before the sneeze, lunge forward on ACHOO, slide back, happy hop
    lean = -0.12*ss((t-T_AH)/0.9)*(1 - ss((t-T_SNEEZE)/0.06))
    lunge = 0.0
    if t >= T_SNEEZE: u = t - T_SNEEZE; lunge = 0.28*math.exp(-u*5)*math.cos(u*9)
    squash = 0.0
    if T_SNEEZE <= t < T_SNEEZE+0.6: squash = 0.16*math.exp(-(t-T_SNEEZE)*6)
    if T_AH <= t < T_SNEEZE: squash -= 0.06*ss((t-T_AH)/0.9)     # inhale: stretch tall
    yback = 0.35*ss((t-T_SNEEZE)/0.12)*(1 - ss((t-T_SNEEZE-0.5)/1.0))
    hz = 0.45*math.sin(math.pi*(t-T_HOP)/0.55) if T_HOP <= t < T_HOP+0.55 else 0.0
    if T_HOP-0.12 <= t < T_HOP: squash += 0.10*ss((t-(T_HOP-0.12))/0.12)
    if T_HOP+0.55 <= t < T_HOP+0.8: squash += 0.12*(1-ss((t-T_HOP-0.55)/0.25))
    breathe = 0.02*math.sin(t*2.4)
    sx = 1 + squash + breathe*0.5; sz = 1 - squash + breathe
    root.scale = (sx, sx, sz)
    root.location = (0, yback, hz)
    root.rotation_euler = (lean + lunge, 0.04*math.sin(t*1.3), 0)
    bpy.context.view_layer.update()
    # --- hero flake: drifts down, lands on the nose, flies off with the sneeze
    if t < T_LAND:
        p = ss(t/T_LAND)
        target = root.matrix_world @ NOSE
        start = Vector((0.75, -1.15, 3.1))
        pos = start.lerp(target, p) + Vector((0.28*math.sin(t*4.2)*(1-p), 0, 0))
        hero.location = pos; hero.rotation_euler = (0, t*1.6, 0); hero.scale = (1, 1, 1)
    elif t < T_SNEEZE:
        hero.location = root.matrix_world @ (NOSE + Vector((0, -0.04, 0)))
        hero.rotation_euler = (0, T_LAND*1.6 + 0.1*math.sin(t*3), 0)
    else:
        u = t - T_SNEEZE
        hero.location = root.matrix_world @ NOSE + Vector((-1.3*u, -1.0*u, 2.0*u - 1.2*u*u))
        hero.rotation_euler = (0, T_LAND*1.6 + u*12, 0)
        k = max(0.0, 1 - u/1.1); hero.scale = (k, k, k)
    # --- eyes: look up at the flake, cross-eyed when it lands, squeeze shut for the sneeze
    look_up = 0.06*(1 - ss((t-T_LAND)/0.3))
    if t >= T_HOP+0.8: look_up = 0.05*ss((t-T_HOP-0.9)/0.4)          # looks up for more snow at the end
    cross = 0.09*ss((t-T_LAND)/0.25)*(1 - ss((t-T_AH-0.3)/0.2))
    follow = 0.06*math.sin(t*4.2)*(1 - ss(t/T_LAND)) if t < T_LAND else 0.0
    shut = win(t, T_AH+0.55, T_SNEEZE+0.45, 0.15, 0.08)
    blink = max(win(t, 4.25, 4.42, 0.06, 0.06), win(t, 4.55, 4.72, 0.06, 0.06), win(t, 7.2, 7.38, 0.06, 0.06))
    ez = max(0.06, 1 - max(shut, 0.95*blink))
    if T_AH <= t < T_AH+0.55: ez = max(ez, 1 - 0.35*ss((t-T_AH)/0.4))    # eyes narrow while the sneeze builds
    for a_ in lids: a_.hide_render = ez > 0.3
    for e in (eyeL, eyeR):
        sgn = -1 if e is eyeL else 1
        e.scale = (1, 1, ez)
        for c in e.children: c.hide_render = ez <= 0.3
        e.location.x = sgn*0.38 - sgn*cross + follow
        e.location.z = 1.08 + look_up
    # --- ears: perk up when it lands, flap on the sneeze, happy wiggle
    perk = 0.12*win(t, T_LAND, T_AH, 0.1, 0.2)
    flap = 0.35*math.exp(-max(0, t-T_SNEEZE)*4)*math.sin((t-T_SNEEZE)*30) if t >= T_SNEEZE else 0.0
    wg = 0.18*math.sin(t*14)*win(t, T_BLESS, T_BLESS+1.6, 0.1, 0.3)
    earL.rotation_euler = (0, -(perk + flap + wg), 0); earR.rotation_euler = (0, (perk + flap + wg), 0)
    # --- glitter burst
    for o, v in burst:
        if t < T_SNEEZE: o.location = (0, 0, -5); continue
        u = t - T_SNEEZE
        base = Vector((0, -1.15, 0.8))   # nose position at the moment of the sneeze
        o.location = base + v*u + Vector((0, 0, -2.2*u*u))
        k = max(0.0, 1 - u/2.2); o.scale = (k, k, k)
    # --- snow and stardust drift
    for o, x, y, ph, sp, wph in snow:
        z = 4.4 - ((t*sp + ph) % 4.6)
        o.location = (x + 0.12*math.sin(t*1.3 + wph), y, z)
    for o in dust:
        ph, sp = dph[o.name]; b = dust0[o.name]
        o.location = (b.x + 0.08*math.sin(t*sp + ph), b.y, b.z + 0.12*math.sin(t*sp*0.8 + ph*1.7))

frames = [int(x) for x in FRAMES.split(",")] if FRAMES else range(1, NF+1)
for f in frames:
    t = (f-1)/FPS
    sc.frame_set(f); pose(t)
    sc.render.filepath = f"{OUTDIR}/f_{f:04d}.png"
    bpy.ops.render.render(write_still=True)
print("done")
