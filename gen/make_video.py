"""Pick the next theme, render one Last Ball Standing video and print post data as JSON.
usage: python3 gen/make_video.py SLOT   (SLOT = full hour of the post, e.g. 12 or 21)
"""
import json, os, sys, glob, datetime, subprocess, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.join(ROOT, "gen")); sys.path.insert(0, ".")
import sim

SLOT = sys.argv[1] if len(sys.argv) > 1 else "12"
LOG = os.path.join(ROOT, "state", "log.json")
log = json.load(open(LOG)) if os.path.exists(LOG) else []
today = datetime.date.today(); n_run = len(log)

PALS = [
 dict(top=[60,14,10],bottom=[20,6,4],glow=[80,40,10],accent=[255,190,40],accent2=[255,90,60],ring=[255,170,40],ringfinal=[255,60,40],stroke=[150,40,0],ballbg=[255,245,225]),
 dict(top=[18,60,30],bottom=[6,24,12],glow=[40,80,30],accent=[255,210,60],accent2=[120,230,120],ring=[150,240,90],ringfinal=[255,120,40],stroke=[20,70,20],ballbg=[235,250,225]),
 dict(top=[8,16,50],bottom=[4,6,20],glow=[30,50,110],accent=[255,210,60],accent2=[90,160,255],ring=[120,180,255],ringfinal=[255,200,60],stroke=[10,30,90],ballbg=[255,255,255]),
 dict(top=[40,10,70],bottom=[10,4,30],glow=[90,30,120],accent=[255,230,60],accent2=[255,80,200],ring=[255,230,60],ringfinal=[255,80,200],stroke=[110,20,140],ballbg=[255,250,230]),
 dict(top=[6,30,50],bottom=[2,8,20],glow=[30,120,110],accent=[120,255,200],accent2=[150,120,255],ring=[120,255,200],ringfinal=[170,130,255],stroke=[10,60,70],ballbg=[255,255,255]),
 dict(top=[10,20,40],bottom=[4,8,16],glow=[20,60,90],accent=[90,255,170],accent2=[255,120,40],ring=[90,255,170],ringfinal=[255,120,40],stroke=[0,60,50],ballbg=[245,250,255]),
 dict(top=[22,8,40],bottom=[6,4,18],glow=[50,20,80],accent=[255,70,170],accent2=[60,230,255],ring=[60,220,255],ringfinal=[255,40,120],stroke=[200,30,120],ballbg=[255,255,255]),
 dict(top=[30,60,120],bottom=[10,16,40],glow=[60,90,150],accent=[255,220,90],accent2=[120,200,255],ring=[200,230,255],ringfinal=[255,200,60],stroke=[20,40,100],ballbg=[235,245,255]),
 dict(top=[10,40,30],bottom=[60,8,12],glow=[60,20,20],accent=[255,215,90],accent2=[230,40,50],ring=[240,60,60],ringfinal=[255,215,90],stroke=[120,10,20],ballbg=[255,250,240]),
 dict(top=[50,20,5],bottom=[15,5,2],glow=[90,50,10],accent=[255,140,30],accent2=[255,220,120],ring=[255,140,30],ringfinal=[255,60,30],stroke=[120,40,0],ballbg=[255,245,230]),
 dict(top=[5,35,45],bottom=[2,10,18],glow=[10,90,100],accent=[0,240,220],accent2=[255,90,150],ring=[0,240,220],ringfinal=[255,90,150],stroke=[0,70,80],ballbg=[240,255,255]),
 dict(top=[35,35,35],bottom=[8,8,8],glow=[70,70,70],accent=[255,255,255],accent2=[255,200,0],ring=[255,255,255],ringfinal=[255,200,0],stroke=[60,60,60],ballbg=[255,255,255]),
]
MELS = ["ode", "cancan", "mountain", "danube", "twinkle", "greensleeves", "sakura", "jingle"]
BGS = ["bokeh", "stars", "dots", "both"]
CAP = ["{hint} Who's your pick? 👇", "Pick yours before it starts 👀 {hint}", "{hint} Comment your favorite 👇",
       "Only one survives the ring. {hint} 👇", "Watch till the end 👀 {hint}"]


def season_ok(slug):
    m, d = today.month, today.day
    if slug == "christmas": return m == 12 and d <= 26
    if slug == "newyear": return (m == 12 and d >= 27) or (m == 1 and d <= 3)
    if slug == "winter": return m in (12, 1, 2)
    return True


themes = {os.path.basename(p)[:-5]: json.load(open(p)) for p in glob.glob(os.path.join(ROOT, "themes", "*.json"))}
last_used = {}
for i, e in enumerate(log): last_used[e["theme"]] = i
recent = [e["theme"] for e in log[-8:]]
cands = [s for s in themes if season_ok(s) and s not in recent]
if not cands: cands = [s for s in themes if season_ok(s)]
cands.sort(key=lambda s: last_used.get(s, -1))
# prefer themes that performed well (views stored in log by the weekly review), else least recently used
perf = {}
for e in log:
    if e.get("views") is not None and not e.get("partial"): perf.setdefault(e["theme"], []).append(e["views"])
# one flag theme + one emoji theme per day; which half of the day gets the flags alternates daily,
# so theme kind and posting time can be compared separately in the weekly review
is_flags = lambda s: all(len(c) == 3 and c.isupper() for c, _ in themes[s]["items"])
evening = SLOT.isdigit() and int(SLOT) >= 17
want_flags = (today.toordinal() % 2 == 0) == evening
cands = [s for s in cands if is_flags(s) == want_flags] or cands

# ---- LBS 2.0: the flag slot of each day is a game mode (Plinko Drop / Maze Race, alternating),
# the other slot stays the classic ring with emoji themes.  Comparison happens in the weekly review.
GAMES = ["plinko", "maze"]
if want_flags and os.environ.get("LBS_CLASSIC") != "1":
    names = {}
    for T_ in themes.values():
        for c, nm in T_["items"]:
            if len(c) == 3 and c.isupper(): names.setdefault(c, nm)
    names["MEX"] = "Mexico"
    games_done = [e for e in log if e.get("game")]
    game = GAMES[len(games_done) % len(GAMES)]
    N = 12 if game == "plinko" else 10
    used = {}
    for i, e in enumerate(log):
        for c in e.get("countries", []): used[c] = i
    big = ["USA", "BRA", "MEX", "GER", "IND", "PHI", "IDN", "TUR", "ARG", "FRA", "ITA", "ESP", "GBR", "JPN", "KOR", "POR"]
    rng = random.Random(n_run * 31 + 7)
    pool = sorted(names, key=lambda c: (used.get(c, -1), rng.random()))
    picks = [c for c in pool if c in big][:N // 2]
    picks += [c for c in pool if c not in picks][:N - len(picks)]
    rng.shuffle(picks)
    items = [[c, names[c]] for c in picks]
    itp = "/tmp/game_items.json"; json.dump(items, open(itp, "w"))
    os.environ["GAME_ITEMS"] = itp; env = dict(os.environ)
    sys.path.insert(0, "games")
    import importlib
    mod = importlib.import_module(game)
    best = None
    off = (n_run * 997 + 123) % 90000
    for seed in range(off, off + 40):
        if game == "plinko":
            t, el, w = mod.run_headless(seed)
            if w is None: continue
            sc = -abs(t - 21) - (5 if t > 25 else 0)
        else:
            t, el, w, L = mod.run_headless(seed)
            if w is None: continue
            sc = -abs(L - 42)
        if best is None or sc > best[0]: best = (sc, seed, round(t, 1), round(el[0], 1))
    _, seed, round_s, first_out = best
    os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
    name = f"lbs_{today:%Y%m%d}_{SLOT}_{game}"
    raw = f"/tmp/{name}_raw.mp4"; final = os.path.join(ROOT, "videos", name + ".mp4")
    r = subprocess.run(["python3", f"games/{game}.py", str(seed), raw], env=env, capture_output=True, text=True)
    if r.returncode:
        # fallback: classic ring so the slot is never empty
        print("GAME RENDER FAILED, falling back to classic ring:\n" + r.stderr[-1500:], file=sys.stderr)
        sys.exit(subprocess.run(["python3", os.path.abspath(__file__), SLOT], env=dict(os.environ, LBS_CLASSIC="1")).returncode)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", final], check=True)
    os.remove(raw)
    GCAP = {"plinko": ["Find your country before the drop 👀 Comment yours – it might join the next game! 👇",
                       "Every round the red bins change. Comment your country – it might join the next game! 👇"],
            "maze": ["The lava monster eats the last one 👀 Comment your country – it might join the next game! 👇",
                     "Who escapes the maze? Comment your country – it might join the next game! 👇"]}
    caption = GCAP[game][len(games_done) // 2 % 2] + "\n#countries #flags #" + ("plinko" if game == "plinko" else "mazegame") + \
              " #lastballstanding #marblerace #satisfying #fyp"
    yt_title = ("Plinko Drop: Which Country Survives? 🏆 #shorts" if game == "plinko" else "Maze Race: Which Country Escapes? 🏆 #shorts")
    entry = dict(date=str(today), slot=SLOT, theme=game, game=game, countries=picks, file=f"videos/{name}.mp4", seed=seed,
                 round_s=round_s, first_out=first_out, caption=caption, yt_title=yt_title, status="rendered", views=None)
    log.append(entry); json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(entry, ensure_ascii=False)); sys.exit(0)
pool = cands[:6]
if perf and random.random() < 0.5:
    pool.sort(key=lambda s: -(sum(perf.get(s, [0])) / max(1, len(perf.get(s, [0])))))
slug = pool[0]
T = themes[slug]
cfg = dict(T)
cfg["pal"] = PALS[(n_run * 5 + hash(slug) % 7) % len(PALS)]
cfg["melody"] = MELS[n_run % len(MELS)]
cfg["bg"] = BGS[n_run % len(BGS)]
cfg["bgseed"] = n_run + 11
cfg["floaters"] = [c for c in T.get("floaters", []) if c != "️"]
cfgp = f"/tmp/theme_{slug}.json"; json.dump(cfg, open(cfgp, "w"), ensure_ascii=False)

n = len(T["items"]); br = 58 if n >= 8 else 64 if n >= 6 else 70
sim.BR = br; items = [(str(k), str(k)) for k in range(n)]
off = (n_run * 997 + 123) % 90000
best = None
# (latest first elimination, shortest round, longest round, longest pause, shortest final); second row = fallback
# 2026-12-13: first elimination within ~1 s (TikTok avg watch 7.1 s vs 5.6 s when first out >= 1.5 s)
for first, tmin, tmax, pause, fin in ((1.1, 16, 22, 6, 2), (2, 16, 22, 6, 2), (3, 14, 26, 8, 1)):
    for gg in (0.9, 1.2, 1.6):
        for seed in range(off, off + 250):
            t, el, w = sim.run_headless(seed, gap0=22, gap_growth=gg, items=items)
            if w is None: continue
            gaps = [b - a for a, b in zip([0] + el, el)]
            if el[0] < first and tmin < t < tmax and max(gaps) < pause and gaps[-1] > fin:
                sc = -abs(t - 19) - max(gaps) + gaps[-1] - el[0]
                if best is None or sc > best[0]: best = (sc, seed, gg, round(t, 1), round(el[0], 1))
        if best: break
    if best: break
_, seed, gg, round_s, first_out = best
os.makedirs(os.path.join(ROOT, "videos"), exist_ok=True)
name = f"lbs_{today:%Y%m%d}_{SLOT}_{slug}"
raw = f"/tmp/{name}_raw.mp4"; final = os.path.join(ROOT, "videos", name + ".mp4")
env = dict(os.environ, THEME=cfgp, BALL_R=str(br), GG=str(gg), G0="22")
r = subprocess.run(["python3", "auto.py", str(seed), raw], env=env, capture_output=True, text=True)
if r.returncode: print(r.stderr[-2000:], file=sys.stderr); sys.exit(1)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-c:v", "libx264", "-preset", "veryfast", "-crf", "25",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", final], check=True)
os.remove(raw)
import re
hint = " ".join(x[:1].upper() + x[1:] for x in re.split(r"(?<=[.?!])\s+", T["hint"].strip().lower()))
if not hint.endswith((".", "?", "!")): hint += "."
caption = CAP[n_run % len(CAP)].format(hint=hint) + "\n" + T["tags"] + " #lastballstanding #marblerace #satisfying #fyp"
yt_title = f"Who Wins? {T['title'].title()} 🏆 #shorts"
entry = dict(date=str(today), slot=SLOT, theme=slug, file=f"videos/{name}.mp4", seed=seed, gg=gg,
             melody=cfg["melody"], bg=cfg["bg"], round_s=round_s, first_out=first_out, caption=caption, yt_title=yt_title, status="rendered", views=None)
log.append(entry); json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
print(json.dumps(entry, ensure_ascii=False))
