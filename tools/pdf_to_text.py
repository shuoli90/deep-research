#!/usr/bin/env python3
"""Extract text from a PDF using pypdf. Prints plain text to stdout."""
import argparse
import sys
from pathlib import Path

from pypdf import PdfReader


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("--section", type=int, help="0-indexed page to extract (default: all)")
    p.add_argument("--max-pages", type=int, default=200)
    args = p.parse_args()

    path = Path(args.path)
    if not path.exists():
        sys.stderr.write(f"file not found: {path}\n")
        return 2

    reader = PdfReader(str(path))
    pages = reader.pages

    if args.section is not None:
        if args.section >= len(pages):
            sys.stderr.write(f"section {args.section} out of range ({len(pages)} pages)\n")
            return 2
        print(pages[args.section].extract_text() or "")
        return 0

    for i, page in enumerate(pages[: args.max_pages]):
        sys.stdout.write(f"\n--- page {i} ---\n")
        sys.stdout.write(page.extract_text() or "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
