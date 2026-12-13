# Last Ball Standing – automatic posting

Each scheduled run (2 per day, currently 12:00 and 21:00 Europe/Zurich; never more than 2 posts per day and channel) does:
1. `git clone --depth 1` this repo, `cd` into it.
2. `python3 gen/make_video.py <SLOT>` → renders one new video into `videos/`, appends an entry to `state/log.json`, prints it as JSON.
3. Commit + push (`git -c push.negotiate=true push origin main`).
4. Video URL: `https://raw.githubusercontent.com/saschaangelina-zb/lbs-videos/main/<file>`
5. Buffer (organization "My organization" 6b113446cf1d021e4da90c81):
   - TikTok channel `6b1136918541f09ecb2d3958`: create_post, schedulingType automatic, mode shareNow, text = caption, assets = [{video:{url}}]
   - YouTube channel `6b1136ab8541f09ecb2d3a44`: same, metadata.youtube = {type: short, title: yt_title, categoryId: "24"}
   - **YouTube-Zeitpunkt (gilt vor der Slot-Zeit aus dem Auftrag, seit 2026-12-13):** Buffer erlaubt max. 2 YouTube-Uploads im rollenden 24-h-Fenster. Vor dem Einplanen mit list_posts (YouTube, status sent + scheduled, sort dueAt desc, first 5) die 2 neuesten YouTube-Posts holen (sentAt, bei geplanten dueAt) und ausführen:
     `python3 gen/yt_due.py <Slot-ISO mit Zürcher Offset> <Zeit1> <Zeit2>`
     → `{"action":"schedule","due":…}`: YouTube mit mode customScheduled auf `due` (ist `due` schon vorbei: shareNow); falls `moved`, im Log `yt_due` setzen.
     → `{"action":"skip"}`: YouTube für diesen Slot auslassen (nur TikTok), Log `status: posted_tiktok_only`, `yt_skipped: "24h-Limit-Reset"`. Gewollt, keine Meldung: so springen die YouTube-Zeiten wieder auf die Slots zurück (passiert ca. alle 4–5 Wochen einmal).
6. Set the entry's `status` to `posted`, store Buffer post ids, delete files in `videos/` older than 3 days, commit + push.

Rules: never reveal the winner in captions; capitalise sentence starts; themes only from emoji/flags drawn by code (no photos of real people, no copyrighted characters).
Weekly review (Sunday): read Buffer metrics, write metrics into `state/log.json` and learnings into `state/insights.md`, add new themes to `themes/` in the same JSON format if some kind of theme performs well.


## LBS 2.0 – Spielmodi (seit 2026-12-10)
- Der Flaggen-Slot jedes Tages ist ein Spiel aus `gen/games/` (abwechselnd `plinko.py` = Plinko Drop mit 12 Ländern, `maze.py` = Maze Race mit 10 Ländern). Der andere Slot bleibt der klassische Ring mit Emoji-Themen.
- Länder werden aus allen Flaggen gewählt (halb grosse Nationen, Rest am längsten nicht gezeigt) und im Log unter `countries` gespeichert; Log-Einträge tragen `game`.
- `LBS_CLASSIC=1` erzwingt den alten Ring (Notfall-Fallback, falls ein Spiel-Render scheitert).
- Captions: CTA «Comment your country – it might join the next game!», Sieger wird nie verraten.
- Weitere geplante Spiele: Obstacle Run, Tower Fall, King of the Hill, Battle Royale.

## Post-Kontrolle und verschobene YouTube-Posts
- Ein YouTube-Post mit status «scheduled» und dueAt nach der Slot-Zeit, der im Log als `yt_due` steht, ist kein Fehler (24-h-Limit). Nicht per shareNow vorziehen – das löst genau den Fehler «daily posting limit» aus.
- Ein Slot mit `yt_skipped` ist ebenfalls kein Fehler.
