#!/usr/bin/env python3
"""Query OpenAlex Works endpoint. Print JSON list of hits to stdout."""
import argparse
import json
import sys

import requests

MAILTO = "shuoli0128@gmail.com"
BASE = "https://api.openalex.org/works"


def reconstruct_abstract(inv_idx):
    if not inv_idx:
        return ""
    positions = []
    for word, idxs in inv_idx.items():
        for i in idxs:
            positions.append((i, word))
    positions.sort()
    return " ".join(w for _, w in positions)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--max", type=int, default=20)
    args = p.parse_args()

    params = {
        "search": args.query,
        "per-page": min(args.max, 200),
        "mailto": MAILTO,
        "select": "id,doi,title,authorships,publication_year,cited_by_count,abstract_inverted_index,primary_location,open_access",
    }
    r = requests.get(BASE, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    out = []
    for w in data.get("results", [])[: args.max]:
        authors = [
            a.get("author", {}).get("display_name")
            for a in w.get("authorships", [])
            if a.get("author")
        ]
        venue = ""
        primary = w.get("primary_location") or {}
        if primary.get("source"):
            venue = primary["source"].get("display_name", "") or ""
        oa = w.get("open_access") or {}
        out.append(
            {
                "openalex_id": w.get("id"),
                "doi": w.get("doi"),
                "title": w.get("title") or "",
                "authors": [a for a in authors if a],
                "year": w.get("publication_year"),
                "cited_by_count": w.get("cited_by_count", 0),
                "abstract": reconstruct_abstract(w.get("abstract_inverted_index")),
                "venue": venue,
                "oa_pdf_url": oa.get("oa_url"),
            }
        )

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
