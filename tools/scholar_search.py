#!/usr/bin/env python3
"""Query Google Scholar via the scholarly library.

WARNING: scrapes Scholar; rate-limited and ToS-sensitive. Falls back gracefully
(emits empty list + stderr note) on rate-limit / network errors. Call sparingly.
"""
import argparse
import json
import sys

try:
    from scholarly import scholarly, MaxTriesExceededException
except ImportError:
    sys.stderr.write("scholarly not installed; run: pip install scholarly\n")
    print("[]")
    sys.exit(0)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--max", type=int, default=10)
    args = p.parse_args()

    out = []
    try:
        search = scholarly.search_pubs(args.query)
        for _ in range(args.max):
            try:
                r = next(search)
            except StopIteration:
                break
            bib = r.get("bib", {})
            out.append(
                {
                    "title": bib.get("title", ""),
                    "authors": bib.get("author", []),
                    "year": bib.get("pub_year"),
                    "venue": bib.get("venue", ""),
                    "abstract": bib.get("abstract", ""),
                    "citations": r.get("num_citations", 0),
                    "url": r.get("pub_url") or r.get("eprint_url"),
                }
            )
    except MaxTriesExceededException:
        sys.stderr.write("scholar_search: rate-limited by Google Scholar; returning partial results\n")
    except Exception as e:  # noqa: BLE001
        sys.stderr.write(f"scholar_search: error ({e.__class__.__name__}: {e}); returning partial results\n")

    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
