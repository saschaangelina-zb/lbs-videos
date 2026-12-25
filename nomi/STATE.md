# Nomi – cute 3D mascot (replaces "It lives in the comments")
- Look: round lilac jelly body with tiny stars inside, fluffy round ears (plush material, no hair particles in animation – too slow), big glossy eyes, teal diamond on forehead, pink blush, small smile, stubby arms/feet. Dark violet night sky, glossy floor, stardust.
- Engine: Blender (pip bpy) Cycles CPU. concept.py builds the scene, anim.py animates (eyes/ears/root empties, closed-eye arcs), compose.py adds text + sound.
- Render cost: ~30 s/frame at 540x960, 10 samples on 2 cores -> build videos a day ahead.
- Sascha's rules: key/area lights must NOT show as reflections on Nomi (visible_glossy = False) – no square light reflection next to the diamond.
- Day 001 (2026-12-09): birth – spark falls, pops into Nomi, sleeps, opens eyes, hops, "Hi. I'm Nomi." / "Will you be my first friend?"
- Day 003 (2026-12-11): hiccups – *hic* hops get higher, holds breath (puffs rounder), '…Did it work?', giant *HIC!* (8.5 s, engine/day003_*.py). Hic bubbles pop out ABOVE her head (never in front of the face). Upload file must be copied to /mnt/user-data/outputs/ for the browser upload.
- Day 004 (2026-12-12): sleepy Nomi – nods off, jolts awake twice ('I'm up!'), third time melts into a sleepy blob, dream bubbles + z's above her head, 'Good night, Nomi.' (8.5 s, engine/day004_*.py). Possible recurring 'Good night' ritual.
- Day 005 (2026-12-13): touch her toes – too round, 2× 'Almost…', 3rd try tips into an accidental somersault, dizzy stars, '…Nailed it.' (8.5 s, engine/day005_*.py). Rolls/flips: rotate root around her centre (0,0,1), see day005_anim.py.

- Day 006 (2026-12-14): hug for you – opens her stubby arms, two hops toward the camera, wind-up, big leap and SQUISH against the screen (glass sheen + hearts), peels off: 'Hug delivered!' (8.5 s, engine/day006_*.py). Arms: separate empties armL/armR, raise by translating up/out along the body (rotation alone hides them in the body). Close-ups: keep Nomi at y ≥ -3.0 or the eyes get cut off.
- Day 007 (2026-12-15): tiny winter hat – slides off her round head twice ('Oops.', 'Nooo!'), ears down -> 'It stays!!', ears spring up *BOING*, hat flips and lands tilted: 'Perfect fit!' (8.5 s, engine/day007_*.py). Hats = own primitives (half sphere + torus brim + pompom), parked at z 9 when unused; floor props at y ≈ -1.25, x ±0.74 stay in frame.
- Day 008 (2026-12-16): can't handle compliments – 'You're cute, Nomi.' / 'Like, REALLY cute.' / 'The CUTEST.' -> blushes redder each time (animate blush material emission/colour + cheek scale, body pink emission), steam, arms too short to hide her face, melts into a blob: '…Thank you.' (8.5 s, engine/day008_*.py). The inner point light must move down with her when she squashes, or it shows as a white spot on top.
- Day 009 (2026-12-18): first snowman – base ball drops next to her, head ball rolls off twice ('Oops.', 'Nooo!'), ears down 'One more try…', 3rd stays 'It stays!!', snow ears + teal pebble diamond + pebble eyes pop on -> it looks like her: 'Wait… Twins!!' (8.5 s, engine/day009_*.py). Snowman spot x 0.74, y -1.25 (base r 0.3, head r 0.2); balls roll out of frame to +x.
- Day 010 (2026-12-19): snowball fight with the viewer – SPLAT on her face, ducks the 2nd ball ('Ha! Missed me!'), her own throw plops in front of her ('…Arms too short.'), 3rd ball lands as a snow hat, giggles: 'Okay… You win!' (8.5 s, engine/day010_*.py). Thrown props: fly() helper with arc; splat = flattened snow sphere on her face; arms on own pivots (from day 006).
- Day 011 (2026-12-20): tree star – tiny Christmas tree drops in, arms too short: throw 1 falls back ('Almost…'), throw 2 lands on top, tips off + *bonk* ('Nooo!'), 'One more try…', mega throw out of frame, star lands on HER head, tree lights twinkle: '…I'm the star now!' (8.5 s, engine/day011_*.py). Nomi offset NX = -0.32 to make room for a tall prop at x 0.78, y -1.2 (tree top z 1.92); star = own bmesh 5-point star (make_star).
- Day 012 (2026-12-21): cookies for Santa – cookie drops into her arms, sneaky glances, 'Just one bite.' / '…Okay, two.' / 'Nom nom nom!' (cookie shrinks in 4 chomps), crumbs on her face, innocent eyes: '…Santa won't mind.' (8.5 s, engine/day012_*.py). Bites = Boolean DIFFERENCE with hidden sphere cutters parented to the cookie (3 spheres r 0.12–0.14 on the rim per bite, parked far away until the chomp); open mouth = dark flattened sphere at (0,-0.95,0.80), hide the smile meanwhile. ~20 s/frame at 540x960.

## Content principle (Sascha, 2026-12-09)
Nomi should become a lovable mascot: every video shows Nomi doing something SWEET or experiencing something FUNNY.
- 8–12 s, the awww/haha moment within the first 2 s.
- Ideas: first snow (flake melts on nose), falls asleep + tiny snore, tiny hat, hugs a star, "Good night from Nomi" ritual;
  too round to jump a puddle -> rolls in, hiccups (hops higher each time), scared of own mirror image, sneezes off its glitter,
  cookie bigger than Nomi; relatable: "Me on Monday", "When someone says they're proud of you" (blushes, glows).
- Running gag: Nomi is too round for everything. Fulfil comment wishes now and then ("You asked, so Nomi tried …").
- Platforms: TikTok + YouTube Shorts, posted automatically at the best time (Sascha 2026-12-09).
- Day 002 (2026-12-10): first snow – flake lands on her nose, cross-eyed, giant glitter sneeze "ACHOO!", "Bless you, Nomi." (8 s, engine/day002_*.py). Nomi is "her".

## Nomi's worlds (Sascha 2026-12-23: more variety, Nomi experiences funny + sweet things in different worlds; goal: the most loved mascot on the internet)
- engine/worlds.py: `exec(open(os.path.join(HERE, "worlds.py")).read()); set_world("snow")` right after exec(anim.py); call `world_tick(t)` every frame (snow falls, bubbles rise, fairy lights twinkle). Preview: `WORLD=snow python3 world_preview.py out.png` (~20 s at 360x640).
- Worlds (lens 38 = wider shot so the world reads; props at x > ±1.3 stay visible):
  - bedroom – cozy room at night: rug, window with moon, bed, lamp, fairy lights. Ideas: bedtime, pillow fight with the pillow, monster under the bed is a sock, good-night ritual, can't reach the light switch.
  - snow – snowy forest clearing at dusk, pine trees, falling snow. Ideas: sledding (rolls instead), snow angel (too round), catching snowflakes on the tongue, building an igloo.
  - kitchen – Nomi on the kitchen table: giant cocoa mug, cookies. Ideas: baking (flour explosion), falls into the marshmallows, tries to drink cocoa bigger than her, pancake flip lands on her head.
  - bath – bubble bath: foam, rubber duck, rising soap bubbles. Ideas: blows a bubble and floats away in it, duck friendship/jealousy, bubble beard, sneezes foam.
  - meadow – sunny spring meadow, flowers, clouds. Ideas: butterfly lands on her nose, smells a flower and sneezes petals, rolls down the hill, cloud shapes ("that one is me!").
  - night – the original starry stage (only for special/emotional moments).
- Rotation rules: never the same world two days in a row; every world at most 2× per week; pick the idea that fits the world; mention the world in title/thumbnail (first frame shows the set). New worlds may be added to worlds.py (own simple shapes only; never touch Nomi).
- Recurring formats to build a fan base: series ("Nomi tries…", "Nomi's first…"), a repeat ritual (Good night from Nomi in the bedroom), viewer wishes ("You asked, so Nomi…"), and later a tiny friend character.
- Sascha 2026-12-23: NO stars stuck on/around Nomi anymore (inner jelly stars and attached stardust are removed in concept.py/anim.py/worlds.py; free stardust only in the night world's background; snow falls only behind her).

- Day 014 (2026-12-23, kitchen): hot cocoa – mug drops into her arms ('Cocoa!'), sip 'HOT HOT HOT!', blow + sip 'Still hot!', giant BLOW shoots the marshmallow onto her head *plop*, cocoa mustache '…Perfect.' (8.5 s, engine/day014_*.py). Mug = empty 'mug' scale 1.6 (hold (0,-1.48,0.40), sip (0,-1.42,0.60)); marshmallow follows mug.matrix_world @ M_LOCAL until launch; mustache = two flattened brown spheres at z 0.885 parented to root; anim writes track_*.json (screen pos of mug/mouth) for steam + blow puffs in compose. ~25 s/frame in the kitchen world.

- Day 015 (2026-12-24, bedroom): waiting for Santa – knit hat (day 7) drops on her head ('Waiting for Santa…'), nods off/jolts 'I'm up!' / 'Still up!!', melts asleep (z's, dream bubbles to the left), present (day 13 build) drops on the rug at (1.28,-0.75) *jingle*: 'Merry Christmas, Nomi.' (8.5 s, engine/day015_*.py). Hat parented to root (follows nods); ~23 s/frame in the bedroom world.

- Day 016 (2026-12-25, snow): catching snowflakes – tongue out, flake 1 on her nose (cross-eyed) '…Nose.', flake 2 on her right ear (flick) '…Ear.', shuffle to x -0.32 'This one!', flake 3 into the open mouth *gulp* 'Got one!!', BRAIN FREEZE (shiver lines in compose, ears up), '…Worth it.' (8.5 s, engine/day016_*.py). Flakes = day-2 build via make_flake(scale); keep them unrotated around x (rotation x 90° makes them edge-on = white line). Ear tip = earR local (0.24,-0.2,0.52). Open mouth r 0.11 + pink tongue sphere. ~18 s/frame (2 procs) in the snow world.

## Posting-Zeit
18:30 Europe/Zurich (start, re-evaluate after day 5).
- Day 013 (2026-12-22): the present – gift box drops into her arms ('A present!'), shake 1 'Is it… a cookie?', shake 2 at her ear '…A BIG cookie?!', reads the tag, holds it out to the camera: 'It's for YOU!' – lid pops off (BOING), heart burst, 'Merry Christmas!' (8.5 s, engine/day013_*.py). Gift = own cubes (box/lid/ribbons, torus bow, tag) under an empty 'gift' with child empty 'lidE'; hold at (0,-1.25,0.28) scale 1.25 keeps the mouth visible; offer pos (0,-2.6,0.42) – higher covers her eyes. Render ~30–40 s/frame today → start rendering by 15:30 at the latest.
