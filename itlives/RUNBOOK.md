# It lives in the comments – daily automatic run

Everything for this account lives in `itlives/`. The rest of this repo belongs to Last Ball Standing – do not touch it.

## Daily run
0. If `itlives/log.json` has `no_run_before` and today's date (Europe/Zurich) is earlier than it: do nothing at all, end with one line. (Used to skip a day.)
1. `git clone --depth 1 https://github.com/saschaangelina-zb/lbs-videos`, `cd lbs-videos`. Read `itlives/STATE.md` and `itlives/log.json`.
2. **Read the comments** (Claude in Chrome on Sascha's computer, Chrome is logged in to TikTok):
   - Open https://www.tiktok.com/@itlivesinthecomments, open the newest video, open the comments, read ALL of them
     (scroll to the end, open replies). Also check every video posted since `last_read_video` in `log.json`.
   - Note for each comment: visible name, text, emojis, whether it is an image/sticker (describe it, never copy it).
   - Ignore only Sascha's own creator comments (account itlivesinthecomments).
   - Also note views, likes and comment count of the last 3 videos.
   - If Chrome / the computer is not reachable: do NOT make up comments. Make a short video where the creature waits
     ("It's waiting for you…") with the open goal, post it, and catch up on all missed comments in the next run.
3. **Write today's video**: copy `itlives/engine/template_latest.py` to `itlives/engine/archive/dayNNN.py` and change the
   timeline, items, reactions, labels, CTA and DAY number. Follow every rule in `STATE.md`. Use the archive scripts for
   ready-made effects (black hole `day11`, freeze/shatter `day12b`, panel `day13`, censor/peas `day14`,
   diamond+fusion+magic background `day15c`, salt/shrink `day16`, water/puddle/buffet `day17b`, burger/wings `day18`).
   First render preview stills (`PREV=1.0,3.0,... python3 ...`), look at them, fix overlaps, then render the full video.
4. Move the result to `videos/itlives_dayNNN.mp4`, commit + push (`git -c push.negotiate=true push origin main`).
   URL: `https://raw.githubusercontent.com/saschaangelina-zb/lbs-videos/main/videos/itlives_dayNNN.mp4`
5. **Post with Buffer** (organization "My organization" 6b113446cf1d021e4da90c81): list_channels, use the TikTok channel
   whose name is itlivesinthecomments (NOT lastballstanding4). create_post, schedulingType automatic, mode shareNow,
   text = caption, assets = [{video:{url}}], metadata.tiktok.isAiGenerated = true (made by an AI, as on all previous posts).
   Caption: 1–3 short lines, capitalised sentence starts, thank and tag the commenters, the CTA, then
   `#itlivesinthecomments #digitalcreature #fyp`.
6. Update `log.json` (day, date, file, caption, comments used, buffer post id, stats of older videos) and `STATE.md`
   (new traits, open goals, story line), commit + push.
7. Send Sascha a short summary (what the creature ate, the CTA, the numbers of the last videos).

## Weekly (Sunday run)
Compare views/likes/comments per video in `log.json`, write 3 lines of learnings into `STATE.md` ("What works"),
and adjust the next week's CTAs and transformations accordingly.
