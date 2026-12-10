"""Tiny Kingdoms – diorama edition, full pipeline.
python3 make_dio_video.py --league league.json [--seed S] [--slot evening|night]
Writes /home/claude/tk_upload.mp4 and /home/claude/tk_upload.json
(seed, winner, youtube_title, tiktok_caption, league_after, size)
"""
import sys, os, json, time, argparse, subprocess, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)

ap = argparse.ArgumentParser()
ap.add_argument("--league", default="")
ap.add_argument("--seed", type=int, default=None)
ap.add_argument("--slot", default="evening")
ap.add_argument("--max_mb", type=float, default=2.7)
a = ap.parse_args()

t0 = time.time()
def log(*x): print(f"[{time.time()-t0:6.1f}s]", *x, flush=True)

# deps
import importlib.util
if importlib.util.find_spec("bpy") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "bpy"], check=True)
from sim import run, NAMES
from select_game import analyse, good

league = {"season": 1, "game": 0, "wins": {}, "last": []}
if a.league and os.path.exists(a.league):
    league = json.load(open(a.league))
json.dump(league, open("league_in.json", "w"))

# 1. pick an exciting island
if a.seed is None:
    rng = random.Random(time.time_ns())
    seed = None
    for _ in range(80):
        s = rng.randint(10_000, 9_999_999)
        r = run(s)
        if r is None:
            continue
        if good(analyse(r)):
            seed = s; break
    if seed is None:
        raise SystemExit("no good seed found")
else:
    seed = a.seed
log("seed", seed)

# 2. Blender diorama pre-render
STYLE = os.environ.get("TK_STYLE", "lowpoly")
scene_cmd = ([sys.executable, "lowpoly_scene.py", str(seed), "2160", "3840"] if STYLE == "lowpoly"
             else [sys.executable, "diorama_scene.py", str(seed), "2160", "48"])
subprocess.run(scene_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
assert os.path.exists(f"dio_{seed}_id.npz"), "blender render failed"
log("blender done")

# 3. composite frames
subprocess.run([sys.executable, "dio_render.py", str(seed), "--league", "league_in.json"], check=True)
log("frames done")
subprocess.run([sys.executable, "tka_audio.py", str(seed)], check=True)
meta = json.load(open(f"tka_meta_{seed}.json"))
dur = meta["total"] / 30

# 4. encode to upload size (2-pass), retry smaller if too big
out = "/home/claude/tk_upload.mp4"
target = a.max_mb
for attempt in range(3):
    vb = int((target * 8 * 1024 * 1024 / dur - 64000) / 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"dio_video_{seed}.mp4", "-c:v", "libx264", "-b:v",
                    f"{vb}k", "-pass", "1", "-preset", "slow", "-an", "-f", "mp4", "/dev/null"], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f"dio_video_{seed}.mp4", "-i", f"tka_audio_{seed}.wav",
                    "-c:v", "libx264", "-b:v", f"{vb}k", "-pass", "2", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", out], check=True)
    size = os.path.getsize(out)
    if size <= 2.95 * 1024 * 1024:   # Chrome file_upload limit is ~3.1 MB
        break
    target *= 0.9
log("encoded", size)

# 5. captions (never reveal the winner)
la = json.load(open(f"league_after_{seed}.json"))
g = la["game"]; s_ = la["season"]
rng = random.Random(seed)
yt = rng.choice([
    "6 Kingdoms, 1 Island. Who Wins?",
    "Pick Your Element Before It's Too Late",
    "Only One Kingdom Can Rule This Island",
    "Which Element Conquers the Island?",
    "6 Elements Fight for 1 Island",
    "Can Your Kingdom Survive Until the End?",
])
yt_title = f"{yt} | Season {s_} Game {g} #shorts"
hooks = [
    "Pick your element in the first second and comment it!",
    "Which element are you? Comment before the end!",
    "Choose now – no changing your pick later!",
    "Comment your element. Let's see who called it.",
    "Your element has 35 seconds to survive. Pick one!",
]
tt_caption = (f"{rng.choice(hooks)} Season {s_} · Game {g} 🏝️ "
              "#tinykingdoms #simulation #satisfying #whowins #fyp")
info = dict(seed=seed, winner=NAMES[meta["winner"] - 1], youtube_title=yt_title, tiktok_caption=tt_caption,
            league_after=la, size=size, duration=round(dur, 1))
json.dump(info, open("/home/claude/tk_upload.json", "w"), indent=1)
# still frame for a visual check
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", "8", "-i", out, "-frames:v", "1",
                "/home/claude/tk_check.png"], check=True)
log("done", json.dumps(info))
