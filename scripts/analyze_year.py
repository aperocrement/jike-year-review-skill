#!/usr/bin/env python3
"""Analyze a user's exported Jike posts JSON for a target year.

Usage:
  python3 scripts/analyze_year.py --input posts.json --year 2026 [--top 15]
"""

import argparse
import json
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path


def load_posts(path: Path) -> list:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return raw
    if isinstance(raw, dict):
        return raw.get("data") or raw.get("posts") or []
    raise ValueError(f"Unsupported JSON root type: {type(raw)}")


def main():
    parser = argparse.ArgumentParser(description="Analyze Jike posts for Year-in-Review curation.")
    parser.add_argument("--input", required=True, help="Path to exported Jike posts JSON file")
    parser.add_argument("--year", type=int, default=datetime.now().year, help="Target year (default: current year)")
    parser.add_argument("--top", type=int, default=15, help="Number of top-liked posts to display")
    parser.add_argument("--dump-all", action="store_true", help="Print chronological summary of all posts in target year")
    args = parser.parse_args()

    posts = load_posts(Path(args.input))
    tz8 = timezone(timedelta(hours=8))

    by_year = Counter()
    by_month = Counter()
    by_hour = Counter()
    topics = Counter()
    year_posts = []

    for item in posts:
        if not isinstance(item, dict):
            continue
        ts = item.get("createdAt")
        if not ts:
            continue
        dt = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(tz8)
        by_year[dt.year] += 1
        if dt.year == args.year:
            by_month[dt.month] += 1
            by_hour[dt.hour] += 1
            t = (item.get("topic") or {}).get("content")
            if t:
                topics[t] += 1
            year_posts.append((dt, item))

    year_posts.sort(key=lambda x: x[0])
    total = len(year_posts)
    prev_total = by_year.get(args.year - 1, 0)
    yoy = f"{((total - prev_total) / prev_total * 100):+.0f}%" if prev_total else "N/A"
    late_night = sum(v for h, v in by_hour.items() if h >= 23 or h <= 4)
    with_pics = sum(1 for _, it in year_posts if it.get("pictures"))
    peak_month, peak_count = (by_month.most_common(1)[0] if by_month else (0, 0))

    print(f"=== YEARLY COUNTS (Target: {args.year}) ===")
    for y in sorted(by_year):
        marker = "  <-- target" if y == args.year else ""
        print(f"  {y}: {by_year[y]}{marker}")

    print(f"\n=== {args.year} OVERVIEW ===")
    print(f"  Total posts : {total} (YoY vs {args.year - 1}: {yoy})")
    print(f"  With photos : {with_pics} ({(with_pics / total * 100) if total else 0:.0f}%)")
    print(f"  Late night  : {late_night} (23:00-04:59)")
    print(f"  Peak month  : {peak_month}月 ({peak_count} posts)")

    print(f"\n=== {args.year} MONTHLY COUNTS ===")
    print("  " + " ".join(f"{m:02d}m:{by_month[m]}" for m in range(1, 13)))

    print(f"\n=== {args.year} TOP TOPICS ===")
    for t, c in topics.most_common(12):
        print(f"  {t}: {c}")

    print(f"\n=== {args.year} TOP {args.top} BY LIKES ===")
    top_liked = sorted(year_posts, key=lambda x: x[1].get("likeCount", 0), reverse=True)[: args.top]
    for dt, it in top_liked:
        txt = (it.get("content") or "").replace("\n", " ").strip()
        tp = (it.get("topic") or {}).get("content") or ""
        pid = it.get("id") or ""
        pics = len(it.get("pictures") or [])
        lk = it.get("likeCount", 0)
        cm = it.get("commentCount", 0)
        dstr = dt.strftime("%m-%d %H:%M")
        print(f"  [{dstr}] L{lk} C{cm} P{pics} [{tp}] {txt[:80]}")
        print(f"    url: https://m.okjike.com/originalPosts/{pid}")

    if args.dump_all:
        print(f"\n=== ALL {args.year} POSTS ({total}) ===")
        for idx, (dt, it) in enumerate(year_posts, 1):
            txt = (it.get("content") or "").replace("\n", " ").strip()
            tp = (it.get("topic") or {}).get("content") or ""
            pics = len(it.get("pictures") or [])
            lk = it.get("likeCount", 0)
            pid = it.get("id") or ""
            dstr = dt.strftime("%m-%d %H:%M")
            print(f"{idx:03d} [{dstr}] L{lk} P{pics} [{tp}] ({pid}) {txt[:90]}")


if __name__ == "__main__":
    main()
