#!/usr/bin/env python3
"""YouTube due time under the YouTube/Buffer upload limit.

Since 2026-12-15 the channel only accepts 1 upload per rolling 24 h ("daily posting limit"),
so YouTube is posted only in the evening slot (21 Uhr); the 12-Uhr slot is TikTok only.

Usage: python3 gen/yt_due.py SLOT_ISO LAST_ISO [LAST2_ISO]
  SLOT_ISO  slot time, e.g. 2026-12-21T21:00:00+01:00
  LAST_ISO  time of the most recent YouTube upload (sentAt if sent, dueAt if scheduled);
            extra arguments are ignored (old call style with 2 times still works – the newest is used)
Prints JSON:
  {"action": "skip", "reason": "12-Uhr-Slot: YouTube nur 21 Uhr"}           -> TikTok only, no message
  {"action": "schedule", "due": ISO, "moved": bool}                         -> YouTube customScheduled at due
  {"action": "skip", "reason": "24h-Limit-Reset", "earliest": ISO}          -> TikTok only, no message

Drift control (2026-12-20): due = max(slot, last + 24 h + 30 s, rounded up to the minute).  Every day the YouTube time
creeps ~1 min later.  Once it would be more than MAX_LATE after the slot, YouTube is skipped for
one day; the next evening it is back on the slot time exactly.  (Before: +5 min per day,
21:05 -> 21:25 within 5 days.)
"""
import json, sys
from datetime import datetime, timedelta

LIMIT_GAP = timedelta(hours=24, seconds=30)
MAX_LATE = timedelta(minutes=10)
YT_SLOTS = {21}

slot = datetime.fromisoformat(sys.argv[1].replace("Z", "+00:00"))
if slot.hour not in YT_SLOTS:
    print(json.dumps({"action": "skip", "reason": "12-Uhr-Slot: YouTube nur 21 Uhr (Limit 1/24 h)"}))
    sys.exit(0)
lasts = [datetime.fromisoformat(x.replace("Z", "+00:00")) for x in sys.argv[2:]]
due = slot
if lasts:
    due = max(slot, max(lasts) + LIMIT_GAP)
due = (due + timedelta(seconds=59)).replace(second=0, microsecond=0).astimezone(slot.tzinfo)
if due > slot + MAX_LATE:
    print(json.dumps({"action": "skip", "earliest": due.isoformat(), "reason": "24h-Limit-Reset"}))
else:
    print(json.dumps({"action": "schedule", "due": due.isoformat(), "moved": due != slot}))
