# deepresearch

A per-topic deep-research workspace driven by Claude Code. **One topic → one Claude Code session → one `topics/<slug>/README.md`** containing applied practices, narrative synthesis, comparison tables, open questions, and an annotated bibliography.

**Audience**: research scientists who want **applied/industrial practices**, not just literature reviews. Industrial blogs (Meta, Google, Netflix, Anthropic, Uber, …) and lab tech reports are **first-class sources**, on the same footing as peer-reviewed papers. Every topic's README leads with an **Applied practices & engineering takeaways** section.

## How it works

Each session runs a researcher↔critic loop. The researcher gathers papers and posts; the critic rates evidence, coverage, source quality, and **applicability** (≥30% industrial citations, deployment evidence per major technique, surfaced failure modes, ≥5 actionable patterns). The loop stops when the critic returns no Critical/High issues for two rounds, or an effort-level iteration cap is hit. A final synthesis pass writes the topic README and updates the workspace `INDEX.md`.

Five skills (installed at `~/.claude/skills/`) make up the pipeline:

| Skill | Role |
|---|---|
| `/craft-research-prompt` | Sharpen a rough topic via clarifying questions before launch |
| `/start-research` | Entrypoint — pick effort & mode, scaffold `topics/<slug>/`, dispatch the loop |
| `/research-iterate` | Run one round: parallel researcher + critic + narrative-update subagents |
| `/deep-research`, `/critique-loop` | Subagent prompts used by `/research-iterate` |
| `/synthesize-readme` | Final pass: write `topics/<slug>/README.md` and update `INDEX.md` |
| `/write-proposal` | Optional, for `proposal` mode only |

## Setup (once)

```bash
pip install -r requirements.txt
```

That's it. Skills are installed globally at `~/.claude/skills/`.

## Run one research session

Open **a fresh Claude Code session in this folder** (one session per topic — context bloat hurts loop quality):

```bash
cd /Users/lishuo/Documents/deepresearch
claude
```

### Step 1 — Craft the prompt

```
/craft-research-prompt long-context LLM inference
```

This asks at most 3 clarifying questions:

- **Scope/depth**: broad survey · narrow deep dive · comparison of options · decision support
- **Use case**: what you'll actually apply the findings to (the single most important answer — determines which dimensions matter)
- **Priority dimensions** (multi-select): accuracy · latency · cost · scale · robustness · safety · deployment complexity · reproducibility
- **Time horizon**: last 12 months · last 3 years + foundational · full history

It writes a sharpened prompt to `.pending-research-prompt.md` containing explicit **out-of-scope** bullets and **3-5 specific questions** that become the critic's coverage rubric. Then it offers to chain directly into `/start-research`.

You can skip this step if your topic is already specific (e.g., `"vLLM speculative decoding for self-hosted Llama-3-70B serving at <100ms p99"`).

### Step 2 — Start the loop

```
/start-research long-context LLM inference
```

`/start-research` reads `.pending-research-prompt.md` if present, then asks:

- **Effort**: `low` (3 iter, abstracts only) · `medium` (5 iter, PDFs + blogs on demand — **recommended starting point**) · `high` (8 iter, broad ingestion)
- **Mode**: `survey` (default) · `proposal` (for refining a research proposal — enables novelty/scooping checks)

It scaffolds `topics/<slug>/` and dispatches the iteration loop.

### Step 3 — Watch and intervene if needed

The loop is human-inspectable while running. Useful files under `topics/<slug>/notes/`:

| File | Purpose |
|---|---|
| `research_status.md` | Current iteration count, severity trend, stop conditions. **Write `STOP_LOOP` here to bail out early.** |
| `critique_log.md` | What the critic flagged each round, with severity ratings |
| `new_findings_log.md` | Every paper/post found each round |
| `questions_for_user.md` | Things the loop wants you to decide. Reply by adding `> ANSWER: ...` below the question. |
| `events.jsonl` | Structured event log from the Python helpers |

### Step 4 — Read the final README

When the loop converges, `/synthesize-readme` is invoked automatically. It writes `topics/<slug>/README.md` with five sections (in this order):

1. **Applied practices & engineering takeaways** — ≥5 patterns, each with operational numbers, failure modes, and at least one industrial source. *This section is first because it's the primary value surface.*
2. **Narrative synthesis** — themes, debates, with industrial vs academic perspectives explicitly contrasted
3. **Comparison table** — methods/systems with a `Deployed in prod?` column
4. **Open questions** — split into research questions vs engineering questions
5. **Annotated bibliography** — grouped by tier (T1/T2/T3 academic, I1/I2/I3 industrial)

The workspace `INDEX.md` gets a new line auto-appended.

## Effort levels

| Level | Max iters | Sources | Reading depth |
|-------|-----------|---------|---------------|
| `low` | 3 | arXiv + OpenAlex + top-10 industrial blogs | abstracts + blog index pages |
| `medium` | 5 | + Scholar + full industrial allowlist | PDFs and full blog posts on demand |
| `high` | 8 | + general WebSearch | broad PDF and blog ingestion |

Default to `medium`. `low` is fine for "what's the lay of the land?" but skips PDFs. `high` is rarely worth the cost.

## Source-quality tiers

Every source the critic accepts gets exactly one tier tag. The full rubric is at `~/.claude/skills/deep-research/{source-quality.md,industrial-sources.md}`. Quick reference:

| Tier | What |
|---|---|
| **T1** | Peer-reviewed top-venue papers; foundational surveys |
| **T2** | arXiv preprints from established groups; workshop papers |
| **T3** | Very recent preprints; unknown groups; blog posts (academic-style) |
| **I1** | Lab tech reports / production-systems papers (Llama / Gemini reports, Borg, Spanner, …) |
| **I2** | Credible engineering blogs (Meta / Google / Netflix / Anthropic / Uber / …) |
| **I3** | Individual practitioner blogs (Substacks, Medium, HN) |

Claims are tagged `[Research]` (described in a paper), `[Deployed]` (≥1 I1/I2 source confirms production use), or `[Operational]` (industrial source includes concrete numbers).

## Workspace layout

```
deepresearch/
├── CLAUDE.md                # Operating manual for sessions (read by Claude on start)
├── README.md                # This file
├── INDEX.md                 # Catalog: one line per completed topic
├── requirements.txt         # arxiv, requests, pypdf, scholarly
├── .pending-research-prompt.md   # Transient — written by /craft-research-prompt
├── tools/                   # Python helpers (see below)
└── topics/<slug>/
    ├── README.md            # Final synthesis (5 sections)
    ├── draft.md             # Working draft updated each round
    ├── notes/               # Append-only logs (see Step 3)
    ├── papers/              # Cached PDFs + index.json (idempotent)
    └── blogs/               # Cached industrial blog query results
```

## Python helpers

All under `tools/`. Each prints JSON to stdout, exits non-zero on error. Skills invoke them via `Bash`.

| Script | Purpose |
|---|---|
| `arxiv_search.py "<q>" --max N [--since YYYY]` | Direct arXiv API; proper UA to avoid rate-limits |
| `openalex_search.py "<q>" --max N` | OpenAlex REST API, ~240M works with citation counts |
| `scholar_search.py "<q>" --max N` | Google Scholar via `scholarly`; falls back gracefully on 429 |
| `blog_fetch.py "<q>" [--domains top10\|<csv>] [--topic <slug>]` | Generates `site:<domain> <q>` queries against the curated industrial allowlist; the skill runs each via `WebSearch` |
| `fetch_pdf.py <arxiv_id\|doi> --topic <slug>` | Downloads to `papers/`, idempotent |
| `pdf_to_text.py <path> [--section N]` | pypdf text extraction |
| `log_event.py --topic <slug> --type <kind> --data '<json>'` | Append structured event to `events.jsonl` |

## Tips

- **One topic per fresh session.** Reuse hurts loop quality.
- **Start with `medium` effort.** Bump to `high` only if the first run feels thin.
- **Re-running is cheap.** PDF and OpenAlex caches make a second run on the same topic mostly free of network cost.
- **If §1 of the README feels weak, re-run.** `/synthesize-readme` refuses to finalize if §1 has fewer than 5 industrial-anchored patterns, but the bar is the minimum, not the goal.
- **Edit the pending prompt before launching.** If `/craft-research-prompt` overshoots, pick "let me edit" and modify `.pending-research-prompt.md` directly.
- **The critic is adversarial by design.** Don't tune it to be nicer; tune the researcher to satisfy it.

## Pointers

- Session operating manual: `CLAUDE.md` (read automatically by every Claude Code session in this folder)
- Industrial source allowlist + applicability rubric: `~/.claude/skills/deep-research/industrial-sources.md`
- Academic source-quality tiers: `~/.claude/skills/deep-research/source-quality.md`
- Catalog of completed topics: `INDEX.md`
