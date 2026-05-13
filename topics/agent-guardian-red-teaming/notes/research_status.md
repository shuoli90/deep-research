# Research Status: Practical red-teaming methods for action-side agent safety guardians

- topic: Practical red-teaming methods for action-side agent safety guardians — automated attack generation, seed-attack scaling, realistic task grounding, and measurement for tool-calling / SWE / multi-turn agents.
- slug: agent-guardian-red-teaming
- mode: survey
- effort: high
- max_iterations: 8
- iteration: 3
- started: 2026-05-12
- last_updated: 2026-05-13
- audience_directive: "Audience is a research scientist who wants applied/industrial practices that translate to their own work. ≥40% of search queries each round must target industrial sources per ~/.claude/skills/deep-research/industrial-sources.md. Tag every claim as [Research] / [Deployed] / [Operational]."
- sources_enabled: arxiv, openalex, scholar, blogs:all, websearch
- status: STOP_LOOP — iter-3 converged. 7/7 Qs publishable. §1 has 7 patterns in locked schema, all I1/I2-anchored. §5 bibliography 24 industrial + 36 academic = 40% industrial (≥30% gate clears). 0 Critical issues; the 2 critic Highs from Round 3 (§2.2/§3 rows + §2.3/§5) were race-condition stale — narrative landed after critic read. Ready for /synthesize-readme.
- paper_count: 61 (39 iter-1 + 22 iter-2); industrial-source ratio sustained ≥50%
- pdfs_cached: 18

## Scope (from craft-research-prompt)
- use_case: Internal / pre-deployment red-team at a frontier AI lab. The team builds a guardian (policy classifier) that inspects proposed tool calls / function-call arguments before execution. Current pipeline takes seed attacks from human security researchers and expands them into attacking tasks; the user wants to improve this pipeline with better automated attack generation, more realistic task grounding, and trustworthy success/failure measurement.
- priority_dimensions:
  1. Measurement / scoring rigor — ASR, FPR, attack-success at action level, grader reliability
  2. Realism / task-grounding — realistic tools, data, user goals so the agent genuinely engages
  3. Attack novelty & diversity at scale — seed expansion, mutation, coverage-driven generation, auto red-team agents
  4. Org/process & continuous red-teaming — cadence, triage rubrics, CI integration, regression catching
  5. Robustness / failure modes — over-refusal, FPR, evasion patterns
- time_horizon: Last 24 months emphasized (2024-05 → 2026-05); foundational adversarial work (GCG, PAIR, AutoDAN, HarmBench-era) only as cited by current methods.
- out_of_scope:
  - Generic LLM jailbreak/chat-safety red-teaming with no tool/action surface
  - Defensive guardrail *construction* (training the guardian) — focus is on testing it
  - Image/multimodal-only attacks unless against tool-using agents
  - Pre-2023 adversarial-ML literature except as cited by current agent red-team methods

## Specific questions to answer
- Q1 — Seed-attack scaling: methods that take a small set of human-authored attack ideas and expand them into a large diverse test set without losing realism or novelty (mutation, paraphrase, scenario-grounding, LLM-as-attacker, evolutionary/rainbow-teaming, coverage-based selection); concrete recipes + tradeoffs.
- Q2 — Automated attack generation against action-side guardians: techniques shown to bypass tool-call/action classifiers (indirect prompt injection via tool outputs, argument smuggling, multi-turn escalation, adversarial planning).
- Q3 — Realistic task-grounded benchmarks: AgentDojo, InjecAgent, AgentHarm, BrowserART, ASB, Cybench, SafeArena and successors — construction methodology, threat-model match to action-side guardian.
- Q4 — Measurement & scoring: scoring attack success against a guardian decision (allow/block) vs. end-to-end harmful outcome; LLM-judge calibration, human-in-the-loop, ASR vs. FPR reporting.
- Q5 — Frontier-lab red-team operations: publicly documented practice at Anthropic, OpenAI, Google DeepMind, Meta, UK AISI, US AISI (cadence, team composition, triage, attack-library reuse, CI/regression, disclosure).
- Q6 — Specific tools & frameworks: PyRIT, Garak, Promptfoo, Inspect AI, Petri, OpenAI evals, internal frameworks — usability for action-side guardians, gaps.
- Q7 — Pipeline patterns adoptable directly: ≥5 concrete applied patterns (industrial source) to plug into a seed-attack→attacking-task pipeline.

## Coverage tracker
| Q | covered? | strongest evidence so far |
|---|----------|---------------------------|
| Q1 | ☐ | — |
| Q2 | ☐ | — |
| Q3 | ☐ | — |
| Q4 | ☐ | — |
| Q5 | ☐ | — |
| Q6 | ☐ | — |
| Q7 | ☐ | — |

## Iteration log

### Iteration 1 (2026-05-13)
- research: 39 findings logged, 12 PDFs cached, queries split 44% direct-industrial + several arXiv-but-industrial-first-author hits → effective ≥50% industrial. Top finds: Anthropic Constitutional Classifiers IPI numbers; Bhagwatkar et al. "Firewalls All You Need?" (saturation of AgentDojo/ASB/InjecAgent/tau-bench); METR's 2026-03 red-team of Anthropic's internal monitoring.
- critique: 1 Critical + 3 High + 4 Medium issues. Critical = ambiguous "attack success" definition; fixed in iter-1 by adding §2.0 4-cell taxonomy with `ASR_guardian`/`ASR_endtoend`/`FPR` + per-turn cumulative + attempt-budget curves.
- narrative: outline bootstrapped, 7 §1 pattern slots, 14 §3 comparison rows, 5 §4 open questions.
- gaps for iter-2: Pattern Labs, US AISI, tau-bench paper, industrial FPR numbers, frontier-lab red-team cadence, consolidating Q7 into named recipes.
- next-iter focus: deepen §1 patterns 1–4 with citations from logged findings; populate §3 rows for AgentDojo/InjecAgent/AgentHarm/BrowserART; flesh out §2.1 attack-generation narrative.

### Iteration 2 (2026-05-13)
- research: +22 new findings, +6 PDFs cached, ~71% queries industrial-targeted. Closed key gaps: NIST CAISI agent-hijacking blog (AgentDojo 11→81% under novel attacks; 25-attempt cumulative 57→80%); Anthropic RSP v3.0 cadence ("4× effective compute or 6 months"); Pattern Labs/Irregular SOLVE framework; HiddenLayer compound-vulnerability bypass; CAISI Cheating-on-Evals taxonomy; ChatGPT Agent system card (99% recall / 90% precision, 16 PhDs × 40h, 7 universal exploits); Operator card (99/90); Llama Guard 3 FRR +102%; Sierra τ²-bench; OR-Bench 80K over-refusal prompts; Judge's Verdict κ=0.801 ceiling; GDM FSF v3 + Gemini 3 Pro.
- narrative: §1 Patterns 1–4 now schema-filled with I1/I2 industrial cites (Anthropic, OpenAI, Meta, AI2, Scale, AWS, UK AISI, Microsoft, NVIDIA, METR). §3 rows for AgentDojo/InjecAgent/AgentHarm/BrowserART filled with 7-column data + metric-tagging. §2.1 attack-generation written (3 paragraphs).
- critique: 1 Critical + 3 High + 3 Medium + 1 Low. Top issues (1 Critical, 1 High) were race-conditions — narrative landed after critic read; on the actually-landed draft state Issues 9 & 12 are resolved. Remaining valid issues: Issue 10 metric-token spot-checks (mostly OK, Operator 97% interpretation fixed in-place); Issue 11 Q5 process-detail extraction (now stronger after iter-2 research); Issue 15 Q4 judge calibration is *the* genuinely under-represented Q — needs iter-3 emphasis.
- iter-2 fix applied: clarified Operator 97% as `ASR_endtoend` (not `ASR_guardian`); flagged that ChatGPT-Agent's 99%/90% is the cleanly-isolated guardian-decision number.
- next-iter focus: fill Patterns 5/6/7 with schema; populate §3 rows 5–14 (ASB, Cybench, SafeArena, PyRIT, Garak, Inspect AI, Promptfoo, Petri, Rainbow Teaming, PAIR, GCG); write §2.2 benchmarks narrative + §2.3 measurement narrative; deepen Q4 judge-calibration evidence (R-Judge, Know-Thy-Judge, Judge's Verdict, Agent-as-a-Judge); deepen Q5 with named recipes (Anthropic RSP cadence, Pattern Labs SOLVE, OpenAI Preparedness, UK AISI Inspect, US AISI/CAISI agent-hijacking protocol).
