#!/usr/bin/env python3
"""Merge _modscan_batch.json into _boards.json. Checkpoint helper.

Batch format: {"BoardName": ["mod1",...], "DeadBoard": null, ...}
- list  -> moderators=list, checked_at=DATE
- null  -> moderators=null, checked_at=DATE, error="讀取失敗"
Updates top-level `checked` to count of boards with checked_at != None.
Prints summary: applied count, new empty boards, new errors, total checked.
"""
import json, os, sys

DATE = "2026/06/22"
BASE = os.path.dirname(os.path.abspath(__file__))
BOARDS = os.path.join(BASE, "_boards.json")
BATCH = os.path.join(BASE, "_modscan_batch.json")

d = json.load(open(BOARDS))
batch = json.load(open(BATCH))
idx = {b["board"]: b for b in d["boards"]}

applied = []
new_empty = []
new_err = []
missing = []
for name, mods in batch.items():
    b = idx.get(name)
    if b is None:
        missing.append(name)
        continue
    if mods is None:
        b["moderators"] = None
        b["checked_at"] = DATE
        b["error"] = "讀取失敗"
        new_err.append(name)
    else:
        b["moderators"] = mods
        b["checked_at"] = DATE
        b.pop("error", None)
        if len(mods) == 0:
            new_empty.append(name)
    applied.append(name)

checked = sum(1 for b in d["boards"] if b.get("checked_at") is not None)
d["checked"] = checked
json.dump(d, open(BOARDS, "w"), ensure_ascii=False)

print(f"applied={len(applied)} total_checked={checked}/{d['total']}")
if new_empty:
    print("new_empty:", " ".join(new_empty))
if new_err:
    print("new_err:", " ".join(new_err))
if missing:
    print("MISSING(not in boards):", " ".join(missing))
