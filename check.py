#!/usr/bin/env python3
"""Validate feed-v2.json before publishing."""
import datetime as dt, json, pathlib, sys

root = pathlib.Path(__file__).parent
feed = json.loads((root / "feed-v2.json").read_text())
errors, seen = [], set()
if feed.get("version") != 2:
    errors.append("version must be 2")
for x in feed["items"]:
    name = x.get("id", "?")
    for k in ("id", "publishAt", "title", "artist", "work", "year", "note", "question", "source"):
        if not isinstance(x.get(k), str) or not x[k].strip():
            errors.append(f"{name}: missing {k}")
    if name in seen:
        errors.append(f"{name}: duplicate id")
    seen.add(name)
    try:
        dt.datetime.strptime(x.get("publishAt", ""), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        errors.append(f"{name}: publishAt must look like 2027-01-04T00:00:00Z")
    if x.get("license") not in ("Public domain", "CC0"):
        errors.append(f"{name}: license must be Public domain or CC0")
    for size in ("thumb", "full"):
        path = (x.get("image") or {}).get(size, "")
        if not path.startswith("https://") and not (path and (root / path).is_file()):
            errors.append(f"{name}: image.{size} not found")
print("\n".join(errors) or f"OK: {len(feed['items'])} items")
sys.exit(bool(errors))
