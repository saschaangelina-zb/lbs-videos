# Peglas – STATE (who we are, what works)

Peglas (peglas.com) is Sascha's pixel-character brand. Platforms: TikTok **@peglas5**, Instagram **_peglas_**, YouTube channel **Peglas** – every daily video goes to all three.
Goal right now: make the **characters loved** (followers, comments, people recognising running gags).
Sales come later – do NOT advertise phone cases. A case may appear only incidentally (e.g. in a selfie). EXCEPTION: AD MODE below (22 Dec 2026 – 4 Jan 2027) overrides this; the scheduled task prompt was updated accordingly on 23 Dec.
Claude runs this account: decides content, analyses, improves. Sascha checks in now and then.

## !!! AD MODE 22 Dec 2026 - 4 Jan 2027 (extended on 24 Dec) (Sascha's decision, 22 Dec) !!!
Sascha (24 Dec): if this ad phase does not work, he will stop the Peglas project. Post reliably every day, honest verdict on 4 Jan.
Sascha wants pure advertising until 4 Jan 2027 incl. (still ONE post per platform per day - Sascha agreed on 22 Dec that 2 posts/day hurt reach) for the cases, NO entertainment content, no paid budget (organic only).
This overrides "do NOT advertise phone cases" and the content rules below for this period.
- Every daily video is an ad built from assets/cases/<key>.png (the real case mockups). Never edit the case/sprite files.
- Look: white background + checker bands in the character colour (same as the case itself). Short: 10-14 s.
- Template: engine/archive/peglas_2026-12-22_ad_find_your_case.py (args: render|sheet  key1,key2,..  suffix).
  Rotate formats, e.g.: "Find your Peglas case" (girls / boys / mixed), "Case of the day" (one character, case big,
  character hops out, 3 reasons), "Which case matches your bestie? Tag her", "POV: your phone gets a glow-up"
  (plain phone -> Peglas case), "Name a better phone case" , "Gift idea under X" (only if the price is known from Shopify).
- End card always: "peglas.com". Caption: short, capitalized, CTA "Link in bio" / "peglas.com", 3-5 hashtags
  (#phonecase #pixelart #iphonecase #peglas + one trend tag).
- Track daily in log.json: views, likes, profile views, link-in-bio clicks if visible, and Shopify orders/sessions
  (Shopify connector) since 22 Dec. Success = at least 3-5 orders by 4 Jan. Report the totals in the Sunday report
  and a final verdict on 4 Jan 2027 (continue / stop / change).
- YouTube: identity confirmation solved (works again since 25 Dec) - post every ad there too (strongest platform).
- Ads so far: 24 Dec find your case (girls), 25 Dec POV glow-up (mixed), 26 Dec case of the day Skye (script takes key: skye/mateo/sasha reasons), 27 Dec tag your bestie (3 girl duos), 28 Dec glow-up boys edition (script archive/peglas_2026-12-28_ad_glow_up_boys.py), 29 Dec name a better phone case (PENDING - Chrome offline 29+30+31 Dec + 1 Jan, post first next run).
  Learning: big real case in frame 1 wins (IG 123 vs 12). Glow-up (before/after) reaches most (YT 1.1K). Tag your bestie YT 922. Next: Name a better phone case, case of the day Mateo/Kenzo.

## The cast (10 characters, never redraw or edit the sprite files)
Girls
- **Sasha** (pink, brown curls) – loves the spotlight, selfies, iced latte. Hates waiting, being left on read, bad wifi.
  Running gag: takes 200 selfies. Never call her "main character".
- **Sienna** (lilac, space buns) – loves loud music, the dance floor, glitter. Hates boring plans, Mondays, silence.
  Running gag: dances everywhere.
- **Skye** (green, blonde bob) – loves new outfits, big shades, avo toast. Hates being on time, rain, basic fits.
  Running gag: ALWAYS "5 min away" (series "Skye: 5 min away").
- **Ivy** (orange, red braid, freckles) – loves painting, skating, thrifting. Hates being told no, dress codes, fake people.
  Running gag: spends all the money (thrifting).
- **Maddie** (red, black ponytail) – loves real talk, hot sauce, fresh kicks. Hates small talk, slow walkers, pineapple pizza.
  Running gag: the "mom friend", brutally honest.
Boys (must read clearly masculine)
- **Enzo** (brown, leather jacket) – black coffee, vinyl, leather jackets. Hates cheesy lines, being rushed. Gag: falls in love every week, smooth talker (series "Enzo falls in love every single day", ep. 1 on 11 Dec).
- **Jaylen** (red, curls, tank top) – basketball, game day, gym playlist. Hates losing, rainy courts. Gag: makes everything a competition.
- **Blaze** (blue, spiky blond) – energy drinks, fireworks, video games. Hates sitting still, homework, plans. Gag: chaos, steals your food.
- **Mateo** (grey, long black hair, goatee) – iced matcha, hoodies, lo-fi. Hates drama, loud people, alarm clocks. Gag: replies "k" 3 days later, calm/unbothered.
- **Kenzo** (olive, braids, green jacket) – gold chains, sneaker drops, hip hop. Hates fake brands, wrinkled fits, copycats. Gag: rates your outfit, drip.
Known ship that worked: Maddie x Mateo.

## Audience (TikTok analytics, 29 Nov – 5 Dec 2026)
- 88 % female, 10 % male. 98.5 % of views from For You. Profile views tiny (19/week), 8 followers.
- People search: "pixel art für handyhülle", "phonk pixel edit", pixel phone case (RU/AR too).

## Numbers so far (views / likes)
- "Which one are you?" (first video, 25 Nov) 1.7K / 24  ← best
- Red flags vs green flags – girls 691 / 18; Kenzo crew file 657 / 19; dating app (ships) 662 / 13; birth year 676 / 13
- Almost every other video: 600–690 views (TikTok's first test pool) – nothing broke out yet.
- Videos with 0–5 views were nearly all **the 2nd+ post of the same day** (26/27 Nov: 5 posts/day; 1–4 Dec).
- Weak: case-focused videos, long videos (30–40 s), luxury "brand film" style (not Peglas).

## What works / rules learned
1. **Max ONE post per day.** More = TikTok stops distributing.
2. Short: 8–14 s. Hook readable in the first frame (top third). Loop-friendly ending.
3. Relatable, funny, sympathetic situations; running gags; easy comments (numbers, "which one are you", tag a friend).
4. Not always all 10: one character alone, only girls, only boys, a duo. Female audience → girl friendships, boys "as seen by girls" (your type, red/green flags) do well.
5. Look: 2.5D pixel style (Sascha's choice): `engine/stage.py` sets with depth, light and a slow camera move. Never flat backgrounds, never 3D or smooth 2D.
   DEFAULT BACKGROUND = neutral Peglas background in the character's colour, NOT a studio scene (no spotlights, no props, no street). Two variants, ALTERNATE them (Sascha, 18 Dec 2026): (a) pastel checker `studio_<key>` and (b) the 'crew file / Tag the friend' look `grid_<key>`: pure WHITE background (like the phone cases) with two horizontal checker bands in the full character colour in the character's colour behind the body. Groups: studio_girls / studio_boys or grid_girls / grid_boys. In videos that cut from character to character, the colour switches with the character. Street sets are banned. Other sets (party, cafe, bedroom …) only when the story clearly needs them, never two days in a row.
6. Text on screen and captions in English; every sentence starts with a capital letter. Avoid apostrophes in big pixel text if it looks odd.
7. Closed eyes = simple lines (the rig's "blink" frame). Don't show the website game as a reason to visit.
8. Own original music only (pg.music); no copyrighted characters, brands, songs or real people.

## Series / ideas backlog (update this)
- Enzo falls in love every single day (ep. 1 cafe 11 Dec, ep. 2 POV love meter/tea 18 Dec)
- Skye: 5 min away (done: snow 7 Dec, Secret Santa 14 Dec, Christmas dinner/cafe 21 Dec; next: at the cinema, at her own birthday, the bus leaves …)
- Mateo replies 3 days later (ep. 1 playlist 8 Dec, ep. 2 snowman 15 Dec) · Blaze steals your food · Sasha selfie count · Kenzo rates outfits · Maddie the mom friend (ep. 1 bag/night out 16 Dec)
- Which one is your type? (girls / boys) · Tag the friend who… · Which one are you on Monday / at a party / at 3 am
- Girls group chat · Dating-app ships, vote · Red/green flags · Pause the video (pick a character) – keep short
- December: neutral background with snow particles, Secret Santa, "what they want for Christmas", New Year resolutions

## Distribution status (21 Dec 2026)
- 21 Dec: skye_dinner (Skye ep. 3, Maddie + Skye, cafe set = background test) posted on TikTok + Instagram. YouTube NOT posted
  (4th day): Google identity confirmation for hello@peglas.com - Sascha must sign in again in the Peglas Chrome.
  Compare with the ~250 TT / ~210 IG plateau of the neutral backgrounds. Next ideas: Sasha selfie count at Christmas,
  New Year resolutions, Mateo ep. 3. Next neutral background: grid_<key>.

## Distribution status (20 Dec 2026)
- 20 Dec: jaylen_blaze_date (boys duo vote, studio_boys + snow) posted on TikTok + Instagram. YouTube NOT posted (3rd day):
  Google identity confirmation for hello@peglas.com - Sascha must sign in again in the Peglas Chrome.
  Next background: grid_<key>. Next ideas: Sasha selfie count at Christmas, Skye ep. 3, New Year resolutions,
  one test in a richer set (cafe) to compare with the neutral backgrounds (all ~250 on TT since 15 Dec).

## Distribution status (19 Dec 2026)
- 19 Dec: mateo_maddie_gift (ship duo, grid_maddie + snow) posted on TikTok + Instagram. YouTube NOT posted (2nd day):
  Google identity confirmation for hello@peglas.com - Sascha must sign in again in the Peglas Chrome.
  Enzo ep. 2 flopped (TT 256 / 0 likes, IG 178). Next background: studio_<key> (alternate). Next ideas: boys duo Jaylen x Blaze,
  Skye ep. 3 (solo/duo), Sasha selfie count at Christmas, New Year resolutions (whole crew, big faces in 2 rows?).

## Distribution status (18 Dec 2026)
- 17 Dec: no Peglas post. 18 Dec: enzo_tea (Enzo ep. 2, POV love meter, studio_enzo checker + snow) posted on TikTok + Instagram.
  YouTube NOT posted: Studio asks for a Google re-sign-in (Sascha must sign in again in the Peglas Chrome).
  Maddie ep. 1 flopped (TT 236, IG 147) -> prefer love/relationship gags (Enzo, Mateo). Next background: grid_<key> (alternate).
  Next ideas: Sasha selfie count at Christmas (grid_sasha), boys duo Jaylen x Blaze, Skye ep. 3 solo, Mateo ep. 3.

## Distribution status (16 Dec 2026)
- 16 Dec: maddie_mom_friend (Maddie mom friend ep. 1, solo, scale 7) built + posted by Claude on all three.
  Big single face confirmed (Mateo ep. 2: YT 983, 111 % view duration). Next ideas: Enzo ep. 2, Sasha selfie count at Christmas,
  boys duo Jaylen x Blaze (big faces, max 2 characters), Skye ep. 3 only as solo/duo big shot.

## Distribution status (15 Dec 2026)
- 15 Dec: mateo_snowman (Mateo replies ep. 2) built + posted by Claude on all three. Learning: small group shots flop off TikTok,
  open with ONE big face. Next ideas: Maddie mom friend ep. 1 (solo/duo, big), Enzo ep. 2, Sasha selfie count at Christmas,
  boys duo Jaylen x Blaze. Albanian-song edit (manual, needs trend sound) is ready for Sascha – not on a day Claude already posted.

## Distribution status (14 Dec 2026)
- 14 Dec: skye_secret_santa built + posted by Claude on all three. Next ideas: Mateo replies ep. 2, Maddie mom friend ep. 1,
  Enzo ep. 2 (Enzo strong on IG 1.5K), boys-only Christmas video (Jaylen/Blaze/Kenzo).

## Distribution status (13 Dec 2026)
- All finished videos are posted. 07–11 Dec: TikTok/IG/YT by Sascha; enzo_every_day (11 Dec) posted by Claude 13 Dec on all three.
- Backlog clear -> from 14 Dec build a new video every day again. Next ideas: Skye 5 min away ep. 2 (best on IG/YT),
  Mateo replies ep. 2, Enzo ep. 2 (girls pick him back?), Maddie mom friend ep. 1, girls-only Secret Santa.
- Older unused ideas: tag_the_friend, pause_your_year (archive scripts) – only if re-rendered in the 2.5D style.
- Numbers 13 Dec: YouTube 28 subs / 22K views in 28 days (strongest), TikTok 9 followers (stuck at 650–700 per video), IG 3 followers (Skye reel 1.7K).
