# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

This workspace is a **deep-research environment** designed to run one Claude Code session per topic. Each session executes a researcher↔critic loop and produces `topics/<slug>/README.md` with five sections: applied practices, narrative synthesis, comparison table, open questions, and an annotated bibliography.

The audience is a **research scientist** who wants **applied/industrial practices** they can use directly. Industrial blogs and lab tech reports are first-class sources, not a fallback.

## How a session runs

When invoked in this folder, route the user through these skills (all installed at `~/.claude/skills/`):

0. **`/craft-research-prompt <rough idea>`** *(recommended pre-flight)* — asks 2-3 clarifying questions (scope, use case, priority dimensions, time horizon), produces a sharpened prompt with explicit out-of-scope and "specific questions to answer", writes it to `.pending-research-prompt.md`, and offers to launch `/start-research` directly.
1. **`/start-research <topic>`** — entry point. Reads `.pending-research-prompt.md` if present (deletes after). Asks for effort level (`low`/`medium`/`high`) and mode (`survey`/`proposal`), scaffolds `topics/<slug>/`, writes config + audience directive + scope into `notes/research_status.md`, then dispatches the loop.
2. **`/research-iterate`** — runs one iteration: parallel `/critique-loop` + `/deep-research` + narrative-update subagents, then fixes the highest-priority issue. Re-invoke until `notes/research_status.md` contains `STOP_LOOP` or the iteration cap is hit.
3. **`/synthesize-readme <slug>`** — converts the converged state into the final `README.md` and updates the workspace `INDEX.md`. Enforces ≥5 applied-practice patterns and ≥30% industrial citations.

`/write-proposal` is available for `proposal` mode if the user wants to refine a research proposal rather than survey a topic.

## Loop termination

The critic decides via `/critique-loop`'s diminishing-returns rule (2+ rounds without Critical/High issues → `STOP_LOOP`). Effort level provides a hard cap (3/5/8 iterations).

## Layout

```
deepresearch/
├── INDEX.md              # one line per completed topic (auto-updated)
├── requirements.txt      # arxiv, requests, pypdf, scholarly
├── tools/                # Python helpers callable via Bash from skills
└── topics/<slug>/
    ├── README.md         # final synthesis (5 sections)
    ├── draft.md          # working draft updated by research-iterate
    ├── notes/
    │   ├── new_findings_log.md
    │   ├── critique_log.md
    │   ├── research_status.md   # canonical session state; check STOP_LOOP here
    │   ├── questions_for_user.md
    │   └── events.jsonl
    ├── papers/           # cached PDFs + papers/index.json
    └── blogs/            # cached industrial blog posts
```

## Helper scripts (call via Bash, never hand-rolled)

All under `tools/`. Each emits JSON to stdout.
- `arxiv_search.py "<q>" --max N [--since YYYY]`
- `openalex_search.py "<q>" --max N`
- `scholar_search.py "<q>" --max N` (rate-limited; fall back to OpenAlex on 429)
- `blog_fetch.py "<q>" --max N [--domains <csv>] [--topic <slug>]` — emits `site:<domain> <q>` queries against the curated industrial allowlist; the skill runs each via `WebSearch`
- `fetch_pdf.py <arxiv_id|doi> --topic <slug>` — idempotent
- `pdf_to_text.py <path> [--section N]`
- `log_event.py --topic <slug> --type <kind> --data '<json>'`

Run `pip install -r requirements.txt` once before the first session.

## Rules for sessions

- Never silently merge industrial and academic claims. Tag each claim `[Research]`, `[Deployed]`, or `[Operational]`.
- `/synthesize-readme` will refuse to finalize if §1 has fewer than 5 patterns, each tied to an I1/I2 source. If that gate fails, run another iteration rather than producing a half-empty README.
- Cached PDFs and blog posts are persistent across re-runs — `fetch_pdf.py` and `blog_fetch.py` are idempotent.
- Industrial source allowlist and applicability rubric live at `~/.claude/skills/deep-research/industrial-sources.md`. Update there, not in individual topic folders.

## What is NOT in scope here

- This workspace is not a website, library, or service. There is no build/test/lint command.
- The skills do the work; this folder is data + tooling. The only "code" is the Python helpers in `tools/`.
