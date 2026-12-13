#!/usr/bin/env python3
"""YouTube due time under Buffer's limit (max. 2 YouTube uploads in a rolling 24 h window).

Usage: python3 gen/yt_due.py SLOT_ISO LAST1_ISO LAST2_ISO
  SLOT_ISO   slot time, e.g. 2026-12-14T12:00:00+01:00
  LASTn_ISO  times of the 2 most recent YouTube posts (sentAt if sent, dueAt if scheduled)
Prints JSON: {"action": "schedule", "due": ISO} or {"action": "skip", ...}.
Skip (TikTok only) when the YouTube time would drift more than 2 h past the slot –
this resets the cascade so YouTube runs on the slot times again.
"""
import json, sys
from datetime import datetime, timedelta

slot = datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
lasts = sorted(datetime.fromisoformat(x.replace("Z", "+00:00")) for x in sys.argv[2:4])
due = slot
if len(lasts) == 2:
    due = max(slot, lasts[0] + timedelta(hours=24, minutes=3))
due = (due + timedelta(seconds=59)).replace(second=0, microsecond=0).astimezone(slot.tzinfo)
if due > slot + timedelta(hours=2):
    print(json.dumps({"action": "skip", "earliest": due.isoformat(), "reason": "24h-Limit-Reset"}))
else:
    print(json.dumps({"action": "schedule", "due": due.isoformat(), "moved": due != slot}))
