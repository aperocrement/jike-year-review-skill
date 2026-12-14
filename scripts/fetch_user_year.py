#!/usr/bin/env python3
"""Fetch a Jike user's profile and target-year posts via Jike API.

Requires environment variables JIKE_ACCESS_TOKEN and JIKE_REFRESH_TOKEN
(obtainable via the `jike` skill's QR login script).

Usage:
  python3 scripts/fetch_user_year.py --user "https://web.okjike.com/u/<username>" --year 2026 --out-dir ./data
"""

import argparse
import json
import os
import re
import time
from pathlib import Path
from typing import Optional
import requests

API_BASE = "https://api.ruguoapp.com"
HEADERS = {
    "Origin": "https://web.okjike.com",
    "User-Agent": (
        "Mozilla/5.0 (iPhone; CPU iPhone OS 18_5 like Mac OS X) "
        "AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.5 "
        "Mobile/15E148 Safari/604.1"
    ),
    "Accept": "application/json, text/plain, */*",
    "Content-Type": "application/json",
    "DNT": "1",
}


def extract_username(raw: str) -> str:
    raw = raw.strip()
    m = re.search(r"/(?:u|users)/([A-Za-z0-9_-]+)", raw)
    return m.group(1) if m else raw


def refresh_tokens(rt: str, at: str = "") -> tuple:
    r = requests.post(
        f"{API_BASE}/app_auth_tokens.refresh",
        headers={**HEADERS, "x-jike-refresh-token": rt},
        json={},
        timeout=15,
    )
    r.raise_for_status()
    return (
        r.headers.get("x-jike-access-token", at),
        r.headers.get("x-jike-refresh-token", rt),
    )


def api_call(method: str, path: str, tokens: dict, **kwargs):
    hdrs = {**HEADERS, "x-jike-access-token": tokens["at"]}
    r = requests.request(method, f"{API_BASE}{path}", headers=hdrs, timeout=15, **kwargs)
    if r.status_code == 401 and tokens.get("rt"):
        tokens["at"], tokens["rt"] = refresh_tokens(tokens["rt"], tokens["at"])
        hdrs["x-jike-access-token"] = tokens["at"]
        r = requests.request(method, f"{API_BASE}{path}", headers=hdrs, timeout=15, **kwargs)
    r.raise_for_status()
    return r.json() if r.content else {}


def main():
    parser = argparse.ArgumentParser(description="Fetch a Jike user's profile and posts for a target year.")
    parser.add_argument("--user", required=True, help="Jike username or profile URL (https://web.okjike.com/u/...)")
    parser.add_argument("--year", type=int, required=True, help="Target year (fetches down to year-1 for YoY comparison)")
    parser.add_argument("--out-dir", required=True, help="Directory to save profile.json, posts.json, and avatar.jpg")
    parser.add_argument("--max-pages", type=int, default=40, help="Max pagination requests")
    args = parser.parse_args()

    at = os.environ.get("JIKE_ACCESS_TOKEN", "")
    rt = os.environ.get("JIKE_REFRESH_TOKEN", "")
    if not at or not rt:
        raise SystemExit("Missing JIKE_ACCESS_TOKEN / JIKE_REFRESH_TOKEN environment variables.")

    tokens = {"at": at, "rt": rt}
    username = extract_username(args.user)
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    prof = api_call("GET", f"/1.0/users/profile?username={username}", tokens)
    (out_dir / "profile.json").write_text(json.dumps(prof, ensure_ascii=False, indent=2), encoding="utf-8")

    user = prof.get("user") or {}
    avatar_url = (user.get("avatarImage") or {}).get("picUrl")
    if avatar_url:
        r = requests.get(avatar_url, headers={"Referer": "https://web.okjike.com/"}, timeout=20)
        if r.ok:
            (out_dir / "avatar.jpg").write_bytes(r.content)

    cutoff = f"{args.year - 1}-01-01"
    posts = []
    load_more_key: Optional[dict] = None
    for _ in range(args.max_pages):
        body = {"username": username}
        if load_more_key:
            body["loadMoreKey"] = load_more_key
        resp = api_call("POST", "/1.0/personalUpdate/single", tokens, json=body)
        items = resp.get("data") or []
        if not items:
            break
        posts.extend(items)
        oldest = items[-1].get("createdAt") or ""
        if oldest and oldest < cutoff:
            break
        load_more_key = resp.get("loadMoreKey")
        if not load_more_key:
            break
        time.sleep(0.4)

    (out_dir / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Fetched {len(posts)} posts for @{user.get('screenName', username)} -> {out_dir}")


if __name__ == "__main__":
    main()
