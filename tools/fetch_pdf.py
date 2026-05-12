#!/usr/bin/env python3
"""Download an arXiv PDF or a DOI-resolved open-access PDF into the topic cache.

Idempotent: re-running with the same id is a no-op if the file already exists.
Updates topics/<slug>/papers/index.json with metadata.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import requests

WORKSPACE = Path("/Users/lishuo/Documents/deepresearch")


def safe_id(raw: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", raw)


def fetch_arxiv(arxiv_id: str, out_path: Path) -> str:
    url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
    r = requests.get(url, timeout=60, headers={"User-Agent": "deepresearch/0.1"})
    r.raise_for_status()
    out_path.write_bytes(r.content)
    return url


def fetch_doi(doi: str, out_path: Path) -> str:
    """Resolve DOI via OpenAlex; download the OA PDF if one exists."""
    api = f"https://api.openalex.org/works/doi:{doi}"
    r = requests.get(api, params={"mailto": "shuoli0128@gmail.com"}, timeout=30)
    r.raise_for_status()
    w = r.json()
    oa = (w.get("open_access") or {}).get("oa_url")
    if not oa:
        raise RuntimeError(f"no open-access PDF for DOI {doi}")
    pdf = requests.get(oa, timeout=60, headers={"User-Agent": "deepresearch/0.1"})
    pdf.raise_for_status()
    out_path.write_bytes(pdf.content)
    return oa


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("ident", help="arXiv id (e.g. 2005.11401) or DOI (10.xxx/yyy)")
    p.add_argument("--topic", required=True, help="topic slug")
    args = p.parse_args()

    topic_dir = WORKSPACE / "topics" / args.topic / "papers"
    topic_dir.mkdir(parents=True, exist_ok=True)
    index_path = topic_dir / "index.json"
    index = json.loads(index_path.read_text()) if index_path.exists() else {}

    sid = safe_id(args.ident)
    out_path = topic_dir / f"{sid}.pdf"

    is_doi = args.ident.startswith("10.") and "/" in args.ident

    if out_path.exists():
        sys.stderr.write(f"already cached: {out_path}\n")
        print(str(out_path))
        return 0

    if is_doi:
        source = fetch_doi(args.ident, out_path)
        index[args.ident] = {"kind": "doi", "path": str(out_path), "source_url": source}
    else:
        source = fetch_arxiv(args.ident, out_path)
        index[args.ident] = {"kind": "arxiv", "path": str(out_path), "source_url": source}

    index_path.write_text(json.dumps(index, indent=2, sort_keys=True))
    print(str(out_path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
