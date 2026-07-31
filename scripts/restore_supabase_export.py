#!/usr/bin/env python3
"""Restore exported Austin AVM public tables into a Supabase project."""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
from pathlib import Path

import requests


TABLES = [
    ("benchmark_runs", "id"),
    ("predictions", "id"),
    ("comps_cache", "cache_key"),
    ("neighborhood_cache", "cache_key"),
    ("deals", "id"),
    ("keepalive", "id"),
]


def load_rows(path: Path) -> list[dict]:
    payload = json.loads(path.read_text())
    rows = payload.get("rows", [])
    if len(rows) == 1 and isinstance(rows[0], dict) and "rows" in rows[0]:
        return rows[0]["rows"] or []
    raise ValueError(f"Unexpected export shape: {path}")


def request_json(method: str, url: str, key: str, rows: list[dict]) -> None:
    resp = requests.request(
        method,
        url,
        data=json.dumps(rows, separators=(",", ":")),
        headers={
            "apikey": key,
            "authorization": f"Bearer {key}",
            "content-type": "application/json",
            "prefer": "resolution=merge-duplicates,return=minimal",
        },
        timeout=60,
    )
    if resp.status_code not in (200, 201, 204):
        raise RuntimeError(f"{url} returned HTTP {resp.status_code}: {resp.text}")


def chunks(rows: list[dict], size: int = 250):
    for idx in range(0, len(rows), size):
        yield rows[idx : idx + size]


def main() -> int:
    backup_dir = Path(os.environ.get("BACKUP_DIR", "")).expanduser()
    supabase_url = os.environ.get("SUPABASE_URL", "").rstrip("/")
    service_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get(
        "SUPABASE_SECRET_KEY", ""
    )

    if not backup_dir.is_dir():
        print("BACKUP_DIR must point to the export directory", file=sys.stderr)
        return 2
    if not supabase_url or not service_key:
        print(
            "Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY for the destination project",
            file=sys.stderr,
        )
        return 2

    for table, conflict_key in TABLES:
        rows = load_rows(backup_dir / f"{table}.json")
        if not rows:
            print(f"{table}: 0 rows")
            continue

        encoded_conflict = urllib.parse.quote(conflict_key)
        url = f"{supabase_url}/rest/v1/{table}?on_conflict={encoded_conflict}"
        restored = 0
        for batch in chunks(rows):
            request_json("POST", url, service_key, batch)
            restored += len(batch)
            time.sleep(0.1)
        print(f"{table}: {restored} rows")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
