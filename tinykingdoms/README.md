# Tiny Kingdoms – diorama edition

Generator for the Tiny Kingdoms channel (TikTok @tinykingdoms44, YouTube «TinyKingdoms»).
Posting happens through the home Chrome, not Buffer.

    git clone --depth 1 https://github.com/saschaangelina-zb/lbs-videos /home/claude/lbs-videos
    python3 /home/claude/lbs-videos/tinykingdoms/make_dio_video.py --league /home/claude/league.json

- Style: TK_STYLE=lowpoly (default, since 10.12.2026), calm or anime. Installs `bpy` (Blender) if missing, picks an island with a close final and a comeback,
  pre-renders the diorama in Blender, composites the simulation, adds sound.
- Output: `/home/claude/tk_upload.mp4` (≤ 3.75 MB, about 35 s), `/home/claude/tk_upload.json`
  (youtube_title, tiktok_caption, winner, league_after), `/home/claude/tk_check.png`.
- League state (season standings) lives in the claude.ai project doc `claude/tinykingdoms-league.json`;
  write `league_after` back only after both posts succeeded.
- Never reveal the winner in titles or captions.
