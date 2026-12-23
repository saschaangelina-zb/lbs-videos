# Nomi – daily video
Files: engine/concept.py builds Nomi + scene (Blender, `pip install --break-system-packages bpy numpy pillow scipy`).
engine/anim.py = animation (Day 001: birth). For a new day copy it to engine/days/dayNNN_anim.py and write a new `pose(t)`
(+ simple props built from primitives with `mat()`/`smooth()`), copy engine/compose.py to engine/days/dayNNN_compose.py and change
texts, timings and sounds. Root empty `root` (squash/hop/tilt), `eyeL/eyeR` (scale z = open/closed, x = look),
`lids` (closed-eye arcs shown when eyes are shut), `earL/earR` (rotation = wiggle). Rules in STATE.md.
1. Previews: `FRAMES=20,60,... RES=360x640 SAMPLES=8 OUTDIR=prev python3 dayNNN_anim.py`, make a contact sheet, look at it, fix.
2. Full: `RES=540x960 SAMPLES=10 OUTDIR=frames python3 dayNNN_anim.py` (about 25–35 s per frame with Nomi on 2 cores; 8–10 s video = ~1–1.5 h).
   Run in the background (nohup) and wait with sleeps under 10 min.
3. `FRAMES_DIR=frames python3 dayNNN_compose.py` -> nomi_dayNNN.mp4 (text style: Fredoka, white/lilac fill, thick dark-violet outline, soft glow).
4. Upload version < 3.6 MB: 720x1280 2-pass H.264 at ~3.2 MB (see itlives runbook formula).

0. WORLD FIRST: pick today's world from STATE.md «Nomi's worlds» (not the same as yesterday, see log.json field `world`), then an idea that fits it.
   In dayNNN_anim.py: after exec(anim.py) call `exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("<world>")`, and `world_tick(t)` in the frame loop.
   Log the world in log.json (`"world": "<name>"`).
