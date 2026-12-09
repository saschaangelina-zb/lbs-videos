# Nomi – cute 3D mascot (replaces "It lives in the comments")
- Look: round lilac jelly body with tiny stars inside, fluffy round ears (plush material, no hair particles in animation – too slow), big glossy eyes, teal diamond on forehead, pink blush, small smile, stubby arms/feet. Dark violet night sky, glossy floor, stardust.
- Engine: Blender (pip bpy) Cycles CPU. concept.py builds the scene, anim.py animates (eyes/ears/root empties, closed-eye arcs), compose.py adds text + sound.
- Render cost: ~30 s/frame at 540x960, 10 samples on 2 cores -> build videos a day ahead.
- Sascha's rules: key/area lights must NOT show as reflections on Nomi (visible_glossy = False) – no square light reflection next to the diamond.
- Day 001 (2026-12-09): birth – spark falls, pops into Nomi, sleeps, opens eyes, hops, "Hi. I'm Nomi." / "Will you be my first friend?"
