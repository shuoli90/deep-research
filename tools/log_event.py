#!/usr/bin/env python3
"""Append a structured event to topics/<slug>/notes/events.jsonl."""
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

WORKSPACE = Path("/Users/lishuo/Documents/deepresearch")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--topic", required=True)
    p.add_argument("--type", dest="event_type", required=True)
    p.add_argument("--data", default="{}", help="JSON-encoded payload")
    args = p.parse_args()

    try:
        payload = json.loads(args.data)
    except json.JSONDecodeError as e:
        sys.stderr.write(f"log_event: --data is not valid JSON ({e})\n")
        return 2

    notes_dir = WORKSPACE / "topics" / args.topic / "notes"
    notes_dir.mkdir(parents=True, exist_ok=True)
    path = notes_dir / "events.jsonl"

    record = {
        "ts": dt.datetime.now(dt.timezone.utc).isoformat(),
        "type": args.event_type,
        "data": payload,
    }
    with path.open("a") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    print(str(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
