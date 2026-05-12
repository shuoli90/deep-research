#!/usr/bin/env python3
"""Industrial-blog query generator.

Emits the list of `site:<domain> <query>` strings the deep-research skill should
issue via WebSearch / WebFetch — one per curated I1/I2 industrial domain.

This is a query generator, not a scraper: DuckDuckGo and Google reliably flag
direct scrapers as bots. The skill that calls this script runs the emitted
queries through its own WebSearch tool, which is the intended Claude Code path.

Pass --topic to also cache the generated query list under
topics/<slug>/blogs/queries-<sha>.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

WORKSPACE = Path("/Users/lishuo/Documents/deepresearch")

# (domain, company, tier)
ALLOWLIST = [
    ("engineering.fb.com", "Meta", "I2"),
    ("ai.meta.com", "Meta AI", "I2"),
    ("research.google", "Google Research", "I2"),
    ("blog.research.google", "Google Research", "I2"),
    ("cloud.google.com", "Google Cloud", "I2"),
    ("anthropic.com", "Anthropic", "I2"),
    ("openai.com", "OpenAI", "I2"),
    ("deepmind.google", "DeepMind", "I2"),
    ("netflixtechblog.com", "Netflix", "I2"),
    ("eng.uber.com", "Uber", "I2"),
    ("medium.com/airbnb-engineering", "Airbnb", "I2"),
    ("stripe.com/blog/engineering", "Stripe", "I2"),
    ("huggingface.co/blog", "Hugging Face", "I2"),
    ("developer.nvidia.com/blog", "NVIDIA", "I2"),
    ("blog.cloudflare.com", "Cloudflare", "I2"),
    ("discord.com/blog/engineering", "Discord", "I2"),
    ("slack.engineering", "Slack", "I2"),
    ("medium.com/pinterest-engineering", "Pinterest", "I2"),
    ("engineering.linkedin.com", "LinkedIn", "I2"),
    ("github.blog", "GitHub", "I2"),
    ("shopify.engineering", "Shopify", "I2"),
    ("databricks.com", "Databricks", "I2"),
    ("eng.lyft.com", "Lyft", "I2"),
    ("dropbox.tech", "Dropbox", "I2"),
    ("spotify.engineering", "Spotify", "I2"),
    ("aws.amazon.com/blogs/architecture", "AWS", "I2"),
    ("azure.microsoft.com/en-us/blog", "Microsoft Azure", "I2"),
]

TOP10 = {d for d, _, _ in ALLOWLIST[:10]}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("query")
    p.add_argument("--max", type=int, default=20, help="max queries to emit")
    p.add_argument(
        "--domains",
        help="comma-separated allowlist filter; 'top10' restricts to the first 10",
    )
    p.add_argument("--topic", help="topic slug; if set, writes the query list to blogs/")
    args = p.parse_args()

    if args.domains == "top10":
        active = [t for t in ALLOWLIST if t[0] in TOP10]
    elif args.domains:
        want = {d.strip() for d in args.domains.split(",")}
        active = [t for t in ALLOWLIST if t[0] in want]
    else:
        active = ALLOWLIST

    queries = []
    for domain, company, tier in active[: args.max]:
        queries.append(
            {
                "query": f"site:{domain} {args.query}",
                "domain": domain,
                "company": company,
                "tier": tier,
            }
        )

    if args.topic:
        blogs_dir = WORKSPACE / "topics" / args.topic / "blogs"
        blogs_dir.mkdir(parents=True, exist_ok=True)
        key = hashlib.sha256(args.query.encode()).hexdigest()[:16]
        (blogs_dir / f"queries-{key}.json").write_text(
            json.dumps(queries, indent=2, ensure_ascii=False)
        )

    json.dump(queries, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
