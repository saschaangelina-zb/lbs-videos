"""TEMPLATE (copy this for new videos). Example: 'Skye: I'm on my way!' (series '5 min away').

Structure that works for Peglas:
  0.0-0.8 s  HOOK: the title is readable from the very first frame (top third of the screen)
  ...        one clear situation, max 2-3 characters, pixel scene from scenes.py
  end        punchline + short hold (loop-friendly), 8-14 s in total
Run:  python3 template_latest.py sheet   -> preview contact sheet (look at it!)
      python3 template_latest.py         -> renders ../out/<OUT>.mp4 with original music
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import pg, scenes
from pg import W, H, INK, WHITE, COL, text_raw, back_out, bubble, name_pill

OUT = "skye_on_my_way"
DUR = 11.0
SCENE = "bedroom"; NIGHT = True
FEET = scenes.feet(SCENE)
OUTFITS = ["dress", "tshirt", "jacket", "hoodie", "dress", "sneaker", "tshirt", "dress"]
ICON = {n: pg.icon(n, 14) for n in set(OUTFITS)}


def title(d, t):
    a = back_out(min(1, t / 0.25))
    d.rectangle([0, 0, W, 300], fill=(18, 12, 32))
    text_raw(d, W / 2, 70 - int(30 * (1 - a)), "Skye:", 70, WHITE, sh=INK)
    text_raw(d, W / 2, 160 - int(30 * (1 - a)), "I'm on my way!", 96, COL["skye"], sh=INK, off=8)


def render(t):
    im = scenes.render(SCENE, t, night=NIGHT)
    d = ImageDraw.Draw(im)
    talking = 2.2 < t < 3.2 or 9.6 < t < 10.4
    st = pg.blink_state(t, seed=2, talking=talking)
    bob = 0
    if 4.2 < t < 8.6: bob = abs(math.sin(t * 9)) * 18          # frantic outfit change
    pg.put(im, "skye", 6, W / 2, FEET, state=st, bob=bob)
    d = ImageDraw.Draw(im)
    if 1.0 < t < 3.6: bubble(d, W / 2, 380, "Maddie: Where are you??", 52, fill=WHITE)
    if 2.2 < t < 3.6: bubble(d, W / 2, 520, "On my way!", 60, fill=(150, 220, 130))
    if 3.6 < t < 8.6:
        q = back_out(min(1, (t - 3.6) / 0.25))
        text_raw(d, W / 2, 680, "Reality:", int(84 * q), (255, 212, 71), sh=INK, off=7)
    if 4.2 < t < 8.6:                                            # outfits flipping above her head
        ic = ICON[OUTFITS[int((t - 4.2) / 0.55) % len(OUTFITS)]]
        im.alpha_composite(ic, (int(W / 2 + 230), int(FEET - 760)))
        text_raw(d, W / 2, 800, f"Outfit {int((t - 4.2) / 0.55) + 1}...", 56, WHITE, sh=INK)
    if t > 8.6: bubble(d, W / 2, 380, "Maddie: SKYE.", 64, fill=WHITE, col=COL["maddie"])
    if t > 9.6: bubble(d, W / 2, 540, "5 min!!", 64, fill=(150, 220, 130))
    title(d, t)
    return im.convert("RGB")


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, "..", "out")
    os.makedirs(out, exist_ok=True)
    if sys.argv[1:] == ["sheet"]:
        pg.sheet(render, [0.3, 1.5, 2.8, 4.0, 6.0, 9.0, 10.5], os.path.join(out, OUT + "_sheet.png")); print("sheet ok")
    else:
        wav = os.path.join(out, OUT + ".wav")
        pg.music(DUR, wav, bpm=112, mood="cute", seed=7,
                 sfx=[(1.0, "pop"), (2.2, "pop"), (3.6, "whoosh")] + [(4.2 + i * 0.55, "tick") for i in range(8)] + [(8.6, "ding"), (9.6, "boing")],
                 duck=[(8.6, 9.5)])
        pg.encode(render, DUR, os.path.join(out, OUT + ".mp4"), audio=wav); os.remove(wav)
        print(os.path.join(out, OUT + ".mp4"))
