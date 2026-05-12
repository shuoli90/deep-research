#!/usr/bin/env python3
"""Query arXiv API directly (Atom feed). Print JSON list of hits to stdout.

Uses a proper User-Agent per arXiv etiquette to avoid 429 throttling.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import xml.etree.ElementTree as ET
from urllib.parse import urlencode

import requests

ENDPOINT = "https://export.arxiv.org/api/query"
UA = "deepresearch/0.1 (mailto:shuoli0128@gmail.com)"
NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


def fetch(query: str, max_results: int) -> str:
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    url = f"{ENDPOINT}?{urlencode(params)}"
    last_err = None
    for attempt in range(4):
        try:
            r = requests.get(url, headers={"User-Agent": UA}, timeout=30)
            if r.status_code == 429:
                last_err = "429"
                time.sleep(5 + 5 * attempt)
                continue
            r.raise_for_status()
            return r.text
        except requests.RequestException as e:
            last_err = str(e)
            time.sleep(3 + 3 * attempt)
    raise RuntimeError(f"arxiv fetch failed after retries: {last_err}")


def parse(xml_text: str, since_year: int | None) -> list[dict]:
    root = ET.fromstring(xml_text)
    out = []
    for entry in root.findall("atom:entry", NS):
        entry_id = (entry.findtext("atom:id", default="", namespaces=NS) or "").strip()
        # entry id looks like http://arxiv.org/abs/2005.11401v2 — pull short id
        short_id = entry_id.rsplit("/", 1)[-1]
        published = (entry.findtext("atom:published", default="", namespaces=NS) or "").strip()
        year = int(published[:4]) if published[:4].isdigit() else None
        if since_year and year and year < since_year:
            continue
        title = " ".join((entry.findtext("atom:title", default="", namespaces=NS) or "").split())
        summary = " ".join((entry.findtext("atom:summary", default="", namespaces=NS) or "").split())
        authors = [
            (a.findtext("atom:name", default="", namespaces=NS) or "").strip()
            for a in entry.findall("atom:author", NS)
        ]
        pdf_url = ""
        for link in entry.findall("atom:link", NS):
            if link.attrib.get("title") == "pdf":
                pdf_url = link.attrib.get("href", "")
                break
        if not pdf_url:
            pdf_url = f"https://arxiv.org/pdf/{short_id}.pdf"
        primary_cat = entry.find("arxiv:primary_category", NS)
        primary = primary_cat.attrib.get("term") if primary_cat is not None else None
        cats = [c.attrib.get("term") for c in entry.findall("atom:category", NS)]
        out.append(
            {
                "arxiv_id": short_id,
                "title": title,
                "authors": authors,
                "abstract": summary,
                "published": published[:10],
                "pdf_url": pdf_url,
                "entry_url": entry_id,
                "primary_category": primary,
                "categories": cats,
            }
        )
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--max", type=int, default=20)
    p.add_argument("--since", type=int, help="earliest publication year (inclusive)")
    args = p.parse_args()

    xml_text = fetch(args.query, args.max)
    out = parse(xml_text, args.since)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
