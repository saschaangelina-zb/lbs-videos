# Still of Nomi in a world:  WORLD=bedroom RES=360x640 SAMPLES=12 python3 world_preview.py out.png
import bpy, os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "anim.py")).read().split("# glowing spark")[0]
exec(src)
exec(open(os.path.join(HERE, "worlds.py")).read())
set_world(os.environ.get("WORLD", "night"))
for a_ in lids: a_.hide_render = True
world_tick(float(os.environ.get("T", "1.0")))
sc.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
