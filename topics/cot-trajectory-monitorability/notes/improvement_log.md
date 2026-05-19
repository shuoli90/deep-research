# Improvement log

## Iter 1 — 2026-05-18

Scaffolded draft.md: 5 sections, TL;DR, How-to-read, Patterns table, Glossary, 7 patterns in §1, 8-row landscape map, 4 disagreements with quotes, 6-row comparison table, 7 specific questions, 8-item backlog, 5-section bibliography across 60+ references.

## Iter 2 — 2026-05-18

Critique R2 returned 0 Critical / 3 High / 5 Medium / 4 Low. Targeted research returned 7 new GDM findings + concrete FP/economics numbers + arXiv verification (all 12 verified; 1 attribution corrected).

Applied:
1. Corrected *Monitoring Monitorability* (arXiv 2512.18311) attribution METR → OpenAI+Apollo.
2. Updated DeepMind landscape row with Emmons monitorability metric, Gemini 3 Pro 99.98% legibility, Kaufmann RL-reward framework.
3. Updated Comparison Table with AISI 6% FN at 1% FPR, METR 5% FPR convention, Anthropic Claude Code monitor 10% coverage / 4% scan-failure.
4. Updated row with Constitutional Classifiers v1 +0.38% / v2 0.05% over-refusal.
5. Tightened §4 Q3 with the new numbers.
6. Added P2 secondary primary sources.
7. Added 5 new GDM bibliography entries.

Deferred to iter 3/4: R2 H#1 (in-bibliography verification annotation), R2 H#3 (ControlArena date), R2 M#1-3, M#5, R2 L#1-4.

## Iter 3 — 2026-05-18

Critique R3 returned 0 Critical / 1 High / 4 Medium / 4 Low. New High: dense GDM cell with 4 inline citations (≤2 cites/sentence violation). Targeted research returned 3 new scalable-oversight findings, 3 agentic-judge papers with concrete numbers, and quote verification (2 quotes need correction).

## Iter 4 — 2026-05-18 (this iteration)

Applied 16 targeted fixes:
1. Split dense GDM landscape-map cell into two cleaner sub-cells, removing inline arXiv IDs from the table (deferred to §5).
2. Added covert-action, trusted-monitor, and Defer-to-Resample to glossary.
3. Added verbatim quotes for disagreements #3 (Adaptive Attacks) and #4 (Obfuscate-Reasoning + Apollo) — both were paraphrased in iter-1.
4. Fixed disagreement #1 OpenAI quote prefix to verbatim wording from openai.com/index/chain-of-thought-monitoring.
5. Fixed disagreement #2 Anthropic quote source from blog → arXiv 2505.05410 with the full verbatim text.
6. Renamed P3 ControlArena source to "(UK AISI + Redwood, v15+, 2025-2026)".
7. Tightened P1 success criterion to a two-criterion target anchored on the best published trajectory monitor (Gemini 2.5 Pro), not the Claude-3.6-Sonnet baseline.
8. Tightened P2 patterns-table cell to measurable ≥6-model, ≥2-quarter, bootstrap-CI target.
9. Added Reliable Weak-to-Strong Monitoring (arXiv 2508.19461) finding to §2 robustness Strong list and to §5 bibliography.
10. Added GDM Hopman/Lindner finding (scheming propensity rises 25 pp under visible oversight) to §2 Strong list — resolves orphan-bibliography concern.
11. Added stego-paraphrasing-recency caveat + Illegible-CoT (Jose 2025) to §2 Fragile list.
12. Retagged [Anthropic 2024a] Sabotage Evals: [Operational, used in RSP] → [Deployed].
13. Retagged [OpenAI 2025a] Baker et al.: [Operational stance] → [Deployed].
14. Retagged [UK AISI 2024b] AgentHarm: [Operational] → [Deployed].
15. Split §3 comparison-table row 5 into two rows: Deliberative-Alignment (OpenAI) vs. Constitutional Classifiers (Anthropic). Resolves the iter-2-introduced content-blur.
16. Added threat-model qualifier to CoT-monitor row catch-rate cell ("pre-obfuscation-RL"). Added §5 academic-section header verifying all arXiv IDs as of 2026-05-18.

Tightened §4 backlog patterns P8/P9/P14/P15 with deciding-experiment clauses.

Expected R4 outcome: 0 High; Medium/Low close to 0. If critique confirms, set STOP_LOOP.
