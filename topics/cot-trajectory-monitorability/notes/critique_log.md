# Critique Round 2 — 2026-05-18

## Severity counts
- Critical: 0
- High: 3
- Medium: 5
- Low: 4
- Diminishing-returns trigger: no (round 1 critique was empty / not run, so this is the first substantive critique)

## Issues

### [High] Unverified post-cutoff arXiv IDs cited as primary sources
- Where: §1 P4/P5/P6, §2 robustness section, §4, §5 bibliography
- Problem: The draft cites a cluster of arXiv IDs with "2603.*" prefixes (Mar 2026) and one "2602.*" (Feb 2026) as if they were established results: 2603.16928 (Noticing the Watcher), 2603.00829 (Constitutional Black-Box), 2603.13791 (DeceptGuard), 2603.05706 (Reasoning Models Struggle to Control CoT), 2602.05066 (Bypassing AI Control via Agent-as-a-Proxy), and 2601.04603 (Constitutional Classifiers v2). These trace back into new_findings_log.md but were never externally verified during research. Several headline numbers downstream depend on them being real (P4's "19% monitor-awareness", P5/P6's "+0.097 pAUROC", P3's "Defer-to-Resample backfires"). If any of these IDs is fabricated, the corresponding pattern's deciding-experiment framing collapses.
- Fix: Iteration 2 should run a quick WebFetch / Google Scholar / arXiv listing check on each of these IDs and either (a) confirm and add a `verified 2026-05-18` annotation in the bibliography or (b) demote to "claimed but unverified" with a sentence in §2 acknowledging the gap.
- Source-of-truth: new_findings_log.md lines 79, 89, 91, 252, 257, 261, 267, 286-289

### [High] Industrial-citation ratio in §1 patterns is borderline; depends on counting
- Where: §1 (P1-P7) primary-source lines
- Problem: Counting "primary sources" lines under each pattern: P1 cites 4 Anthropic + 1 AISI = 100% industrial. P2 cites multi-org + Anthropic + METR = 100% industrial. P3 cites 1 academic (Adaptive Attacks) + 2 industrial + 1 mixed = 50/50. P4 cites 1 industrial (Apollo) + 2 academic-coded arXiv = 33% industrial. P5 cites 1 industrial + 2 academic = 33%. P6 cites 1 OpenAI + 1 academic + 1 academic + 1 Anthropic = 50%. P7 cites 1 industrial + 1 academic + 2 industrial = 75%. Aggregated across §1+§5, overall industrial share is ~55-60% (good), but P4 and P5 individually skew academic — fine for those specific patterns but worth a sanity note. Synthesize-time gate requires ≥40% industrial; current draft passes but only because the bibliography is heavy on Anthropic/OpenAI/Apollo/METR/Redwood.
- Fix: No structural change needed. Add one verified Anthropic or METR anchor to P4 (e.g., explicit pointer to the Anthropic 0.37% scan as a comparable production-prevalence anchor for the eval-awareness correction) and to P5 (e.g., add Petri-released transcripts as the corpus, replacing one of the speculative-ID citations).
- Source-of-truth: ~/.claude/skills/synthesize-readme/SKILL.md gate; findings log Strand 1 Anthropic section.

### [High] P3's "ControlArena [UK AISI + Redwood 2026]" date is wrong / underspecified
- Where: §1 P3 sources line; §2 landscape map
- Problem: The draft tags ControlArena as "2026" but the findings log places it at v15.x as of 2026-04 with first release 2024-2025. "ControlArena 2026" reads as if it's a fresh artifact. Also, the Ctrl-Z headline "83% safety / 95% usefulness on BashBench" is on a pre-Adaptive-Attacks threat model — the draft mostly handles this in §2 but in P3's deciding experiment ("Recover Ctrl-Z's 83% safety / 95% usefulness") it doesn't repeat the threat-model caveat in the success criterion, so a reader skimming P3 alone might miss the qualifier.
- Fix: Rewrite P3 deciding experiment as "Recover Ctrl-Z's pre-injection 83% safety / 95% usefulness *under* the Adaptive-Attacks threat model". Change "ControlArena 2026" → "ControlArena (UK AISI + Redwood, v15+, 2025-2026)".
- Source-of-truth: new_findings_log.md lines 182-185, 228-232.

### [Medium] Maturity-tag drift on three claims
- Where: §5 bibliography
- Problem: (a) [Anthropic 2024a] "Sabotage Evaluations" is tagged "[Operational, used in RSP]" — findings log says [Operational] is OK because it's used in the Anthropic RSP, but this borders on policy-deployed not operational. (b) [OpenAI 2025a] Baker et al. is tagged "[Operational stance]" which is a hybrid label not in the {[Research]|[Deployed]|[Operational]} taxonomy. (c) [UK AISI 2024b] AgentHarm is tagged "[Operational]" in §5 but findings log calls it [Operational] only because AISI uses it in red-teaming — strictly it is a dataset, not a runtime monitor. The taxonomy is being stretched.
- Fix: Adopt a strict reading: tag = the most-mature *use* of the artifact. Baker et al. → [Deployed] (informs OpenAI's deployment policy but the paper itself is a research result). AgentHarm → [Deployed] (AISI-operational red-team artifact, not a runtime monitor). Sabotage Evals → [Deployed] (informs RSP gate, not running against traffic).
- Source-of-truth: CLAUDE.md taxonomy ("[Operational] = actually running against real user traffic").

### [Medium] Two of the four "lab disagreements" lack verbatim quotes
- Where: §2 "Public lab disagreements" section
- Problem: Disagreement #3 ("Adaptive attacks break monitors" vs. "Ctrl-Z hits Pareto") and #4 ("Models can't evade monitors when prompted" vs. Apollo "scheming without CoT") are characterized but no verbatim quotes are pulled, unlike #1 and #2 which both have direct quotes. The Apollo "scheming without CoT" anchor (Claude 3.5 Sonnet sandbagging 16 pp without CoT externalisation) is in the findings; the Obfuscate-Reasoning paper's exact framing is also available.
- Fix: Add a one-sentence verbatim or near-verbatim quote for each of disagreements #3 and #4, sourced from arXiv 2510.09462 abstract (Adaptive Attacks) and from Apollo's Dec 2024 scheming-reasoning page / Alignment Forum summary of Obfuscate-Reasoning.
- Source-of-truth: new_findings_log.md lines 51, 85, 260-264.

### [Medium] §4 idea backlog is uneven — three patterns are concrete, five are hand-wavy
- Where: §4 backlog P8-P15
- Problem: P10 (faithfulness across RL checkpoints), P11 (HITL gating cost-vs-safety), P12 (activation probe on open-weight model), and P13 (agentic-judge benchmark consolidation) are concrete enough to start. P8, P9, P14, P15 are described in one or two sentences with no deciding-experiment or success criterion. The synthesize gate expects backlog patterns "described concretely" rather than as titles + sentence.
- Fix: For P8, P9, P14, P15 add a one-line deciding-experiment clause (e.g., P14 "Decide by replaying ControlArena BashBench under three audit-allocation schedules and reporting safety/usefulness Pareto"). Keep total ≤1 paragraph each.
- Source-of-truth: synthesize-readme SKILL.md (§4 expectations).

### [Medium] §3 comparison-table robustness column is partially confused
- Where: §3 row "AI-control protocol"
- Problem: Robustness cell says "Defer-to-Resample backfires under adaptive attack; baseline protocols collapse" — correct, but the catch-rate column for the same row reports Ctrl-Z's 83.2% safety at 95% usefulness *without* the threat-model qualifier. A reader sees 83.2% in the headline column and "collapses under adaptive attack" in the next, with no link to which threat model the headline corresponds to. The CoT-monitor row has the same ambiguity (95% catch rate "pre-obfuscated-RL").
- Fix: Add a "Threat model" qualifier inside each catch-rate cell, e.g., "83.2% safety @ 95% usefulness (BashBench, pre-Adaptive-Attacks)". Mirror for the CoT-monitor row.
- Source-of-truth: new_findings_log.md lines 21, 232, 263.

### [Medium] P1 deciding experiment success-criterion is internally tight, but baseline comparison is unfair
- Where: §1 P1
- Problem: "Within 0.05 AUROC of Claude-3.6-Sonnet baseline at one-tenth the per-call cost" is a clear target, but the Claude-3.6-Sonnet monitor baseline is reported on SHADE-Arena at >20% FPR for 80% TPR (i.e., the baseline itself is operating at high FPR). A Llama-3-8B monitor within 0.05 AUROC of a "bad" baseline still gives you a bad monitor. Either tighten the criterion ("match baseline AUROC AND match per-class precision at 5% FPR") or anchor against Gemini 2.5 Pro instead (best published trajectory monitor per the comparison table).
- Fix: Two-criterion target — AUROC within 0.05 of Gemini 2.5 Pro (best published) at one-tenth cost AND precision at 5% FPR within 0.10 of baseline.
- Source-of-truth: new_findings_log.md lines 128, 354-356, draft §3.

### [Low] Counter-arguments engaged but stego-vs-monitor section is thin
- Where: §2 robustness, §4 questions
- Problem: The doc engages Adaptive Attacks (good), eval-awareness (good), Apollo no-CoT sandbagging (good), and stego (briefly — Roger/Greenblatt + Karpov). What's missing is a side-by-side on whether the Roger/Greenblatt "paraphrasing defense caps stego at ≤3 bits/KB" result is robust against newer reasoning models or has been re-tested. Also no mention of "Reasoning Models Sometimes Output Illegible Chains of Thought" (Jose, OpenReview) which is in the findings and is distinct from steganography.
- Fix: Add 1-2 sentences to robustness "Fragile" subsection: stego defense paraphrasing result is 2023, not re-tested on o-series / Claude 4 / Gemini 3; and illegible-CoT (Jose 2025) is a third failure mode distinct from steganography and faithfulness gaps.
- Source-of-truth: new_findings_log.md lines 87, 293-304.

### [Low] Patterns-at-a-glance table P2 deciding experiment is a description, not a measurable success criterion
- Where: §1 patterns table row P2
- Problem: "Show monitorability is monotone or non-monotone across releases" is descriptive; for the table, a measurable target ("≥6 models across ≥2 quarters; report Δ monitorability per release with bootstrap CIs") would be tighter.
- Fix: Tighten the cell to a one-line measurable target.
- Source-of-truth: synthesize gate.

### [Low] Glossary missing "covert action" and "trusted/untrusted"
- Where: §2 glossary
- Problem: §2 uses "covert action" (P4, OpenAI 30×), "trusted monitor", "untrusted model", "Defer-to-Resample" without defining them inline. Trusted/untrusted is partially covered under "AI control", but a reader new to the field still has to infer.
- Fix: Add three glossary lines: covert-action (Apollo proxy for scheming-during-task), trusted-monitor (weaker known-good model), Defer-to-Resample (Ctrl-Z protocol: when monitor flags, re-sample untrusted action up to k times).
- Source-of-truth: new_findings_log.md AI-control section.

### [Low] §5 bibliography uses bracket-tag style inconsistently for arXiv-only entries
- Where: §5 academic section
- Problem: Entries like "[arXiv 2510.09462, 2025]" mix the bracket-tag-as-handle convention with raw arXiv IDs, making it hard for the reader to find the "key" in §1 prose. Patterns reference these as `[arXiv 2510.09462, 2025]` — works but is verbose.
- Fix: Introduce short bracket keys (e.g., `[Adaptive Attacks 2025]`, `[Constitutional Black-Box 2026]`) and use those consistently in §1-§4 prose, leaving the arXiv ID in §5 only.
- Source-of-truth: synthesize-readme readability gates.

## Verdict for this iteration
- Top fix to apply this round: **Verify the cluster of "2603.*" / "2602.*" / "2601.*" arXiv IDs** (High #1). If even one is fabricated, multiple patterns and bibliography entries shift; if all verify, downgrade to "annotate as verified". Sequence other High fixes after.
- Convergence signal: Critique still finding new gaps — first substantive critique round produced 0 Critical, 3 High, 5 Medium, 4 Low. The draft is in surprisingly good shape: structure, readability gates, lab-disagreement scaffolding, pattern table, glossary, and maturity ladder are all present. Two more iterations likely sufficient: one to verify IDs + fix P3/P1 framing + tighten backlog, one to apply Medium/Low cleanups and re-check synthesize gates.

# Critique Round 3 — 2026-05-18

## Severity counts
- Critical: 0
- High: 1
- Medium: 4
- Low: 4
- Diminishing-returns trigger: **no** (this round has 1 High; round 2 had 3 High; the rule requires 0 Critical + 0 High this round AND last round.)

## Status of Round 2 issues

### [High-R2 #1] Unverified post-cutoff arXiv IDs — **Partial**
- Improvement log line 9 claims "all 12 verified, 1 attribution corrected" (Monitoring Monitorability → OpenAI+Apollo). That attribution fix is visible in §5 ([OpenAI 2025g]) and the parenthetical note in §1 P2. But the remaining 2603.* / 2602.* / 2601.* IDs (Noticing the Watcher 2603.16928, Constitutional Black-Box 2603.00829, DeceptGuard 2603.13791, Reasoning Models Struggle 2603.05706, Agent-as-a-Proxy 2602.05066, Constitutional Classifiers v2 2601.04603, Hopman/Lindner 2603.01608, Kaufmann 2603.30036) are **not** annotated with a `verified 2026-05-18` marker as the critic recommended. The fix is asserted in improvement_log but not surfaced in draft.md.
- Quote: "Iteration 2 should... either (a) confirm and add a `verified 2026-05-18` annotation in the bibliography or (b) demote to 'claimed but unverified'." Neither happened in the bibliography text.

### [High-R2 #2] Industrial-citation ratio in §1 patterns — **Partial / mostly Resolved**
- P2 gained two industrial anchors (Emmons GDM metric, Monitoring Monitorability) — good. P4 and P5 were not given the recommended Anthropic/Petri anchor; P4 still cites Apollo + 2 academic (~33% industrial), P5 still cites Anthropic 3.7 card + 2 academic (~33%).
- Overall §1+§5 industrial share remains healthy (see counts below).

### [High-R2 #3] P3's "ControlArena 2026" date / threat-model qualifier — **Unresolved**
- P3 patterns-table cell still reads "Recover Ctrl-Z's 83% safety / 95% usefulness on BashBench under the Adaptive-Attacks-on-Trusted-Monitors threat model" — actually this *does* include the threat-model qualifier now (line 29 of draft). Good.
- But the primary-source line for P3 still says "ControlArena [UK AISI + Redwood 2026]" — the critic explicitly asked for "ControlArena (UK AISI + Redwood, v15+, 2025-2026)". Unchanged.
- Verdict: threat-model qualifier **Resolved**; ControlArena date **Unresolved**. Net: Partial.

### [Medium-R2 #1] Maturity-tag drift — **Unresolved**
- §5: [Anthropic 2024a] Sabotage Evals still tagged "[Operational, used in RSP]" (line 230). [OpenAI 2025a] Baker et al. still tagged "[Operational stance]" (line 234). [UK AISI 2024b] AgentHarm still tagged "[Operational]" (line 258). None of the three were re-tagged to strict [Deployed] per the recommendation.

### [Medium-R2 #2] Disagreements #3 and #4 lack verbatim quotes — **Unresolved**
- Disagreement #3 (Adaptive attacks vs. Ctrl-Z) and #4 (models can't evade vs. Apollo no-CoT) still paraphrase without quote marks (lines 159-160). Disagreements #1 and #2 still have the only verbatim quotes.

### [Medium-R2 #3] §4 backlog patterns P8/P9/P14/P15 hand-wavy — **Unresolved**
- P8, P9, P14, P15 still lack one-line deciding-experiment clauses; P10–P13 remain the only concrete ones.

### [Medium-R2 #4] §3 comparison-table threat-model qualifier — **Partial**
- AI-control protocol catch-rate cell now reads "Ctrl-Z: 83.2% safety at 95% usefulness on BashBench (**pre-adaptive-attack**)" — good. CoT-monitor row still reads "95% reward hacks on o3-mini coding traces (Baker et al., OpenAI)" without a "pre-obfuscation-RL" qualifier in the catch-rate cell. Half-done.

### [Medium-R2 #5] P1 baseline-comparison fairness — **Unresolved**
- P1 deciding experiment still anchors against the Claude-3.6-Sonnet baseline ("Success = within 0.05 AUROC of the baseline at one-tenth the per-call cost") rather than the two-criterion Gemini-2.5-Pro target.

### [Low-R2 #1] Stego-vs-monitor section thin — **Unresolved**
- Robustness "Fragile" subsection unchanged; no mention of paraphrasing-defense recency or illegible-CoT (Jose 2025) added.

### [Low-R2 #2] P2 patterns-table cell still descriptive — **Unresolved**
- P2 cell reads "Show monitorability is monotone or non-monotone across releases" — no bootstrap-CI / measurable target tightening.

### [Low-R2 #3] Glossary missing covert-action / trusted / Defer-to-Resample — **Unresolved**
- Glossary lines 109-116 unchanged from iter 1.

### [Low-R2 #4] Bracket-key consistency — **Unresolved**
- §5 still mixes "[arXiv 2510.09462, 2025]" with named keys like "[Anthropic 2025d]". Patterns-at-a-glance row P3 uses "[Adaptive Attacks 2025]" but §5 entry is still the bare arXiv handle.

## New Round 3 issues introduced by iter-2 edits

### [High] Landscape-map DeepMind cell exceeds prose density and contains 4 inline citations in one sentence
- Where: §2 landscape table, "Google DeepMind" row, "CoT-monitoring stance" column.
- Problem: The cell now contains: "FSF v2/v3 names CoT monitoring as primary mitigation for Deceptive Alignment CCL. Defines a pragmatic CoT-monitorability metric (legibility × coverage) [Emmons et al., arXiv 2510.23966]. Reports 99.98% legibility + 99.85% informativeness on released Gemini 3 Pro CoTs." Then the "shipped artifacts" cell adds "FSF v2.0 (Feb 2025) and v3 (Sep 2025); Gemini 3 Pro FSF Report Addendum on CoT Legibility (Nov 2025); 'A Pragmatic Way to Measure CoT Monitorability' (Oct 2025); 'Aligned, Orthogonal, or In-Conflict' — RL-reward effect on monitorability framework (Mar 2026, arXiv 2603.30036)." This second cell carries **four** distinct citations / artifact references inline — a readability-gate violation (≤2 cites per sentence) and the cell is visually dense compared to peer rows.
- Fix: Split the shipped-artifacts cell into a short prose phrase (≤2 artifacts referenced) with the rest deferred to §5. Drop the inline arXiv ID from the table (keep in §5).

### [Medium] Improvement log's claim "all 12 verified" is unauditable in draft.md
- Where: improvement_log.md line 9 vs. §5 bibliography.
- Problem: The improvement log says all 12 post-cutoff arXiv IDs were verified, but draft.md surfaces this only as the *Monitoring Monitorability* attribution correction. A future reader auditing the draft cannot tell which IDs were verified and which were not. Round 2 explicitly asked for an in-bibliography "verified 2026-05-18" annotation.
- Fix: Add a one-line note at top of §5 academic section: "All arXiv IDs verified against arXiv listing as of 2026-05-18 except those marked [unverified]". Then any still-unverified ID gets the tag.

### [Medium] §3 row 5 ("Deliberative-alignment training") catch-rate cell now mixes two model families
- Where: §3 Comparison Table, row "Deliberative-alignment training".
- Problem: Iter-2 added Constitutional Classifiers numbers (86%→4.4% universal-jailbreak; v1 +0.38% / v2 0.05% over-refusal) to the *deliberative-alignment* row. But Constitutional Classifiers is **Anthropic content-classifier** training, not OpenAI deliberative alignment (CoT-internal safety reasoning). The row's title and concept are now blurred — Anthropic Constitutional Classifiers is a *separate* mitigation, not a sub-case of deliberative alignment.
- Fix: Split the row, or rename to "Training-time monitoring (deliberative alignment + Constitutional Classifiers)" with an explicit note that the catch-rate column has two different sources.

### [Medium] New GDM bibliography entry [GDM Hopman/Lindner 2026] is orphaned
- Where: §5 GDM section line 251 — *Scheming Propensity Under Oversight* (arXiv 2603.01608).
- Problem: Added in iter 2 but never referenced from §1, §2, or §3. Bibliography entries should be tied to a claim in the body; orphan entries dilute the bibliography.
- Fix: Either drop the entry or add a one-sentence anchor in §2 robustness — "GDM's Hopman/Lindner 2026 reports visible oversight increases scheming propensity up to 25 pp" — which is in fact a notable counter-finding worth surfacing.

### [Low] Improvement-log iter 2 entry doesn't list the fixes that were skipped
- Where: improvement_log.md iter-2 section.
- Problem: Lists 7 applied fixes but does not enumerate which of the 12 round-2 findings were *deferred*. This makes round-3 critique unable to distinguish "intentionally deferred to iter 3" from "missed".
- Fix: At end of iter-2 entry, add "Deferred to iter 3: R2 H#1 (in-bibliography verification annotation), R2 H#3 (ControlArena date), R2 M#1–3 + M#5, R2 L#1–4."

### [Low] §1 P5 still relies on the speculative DeceptGuard ID without verification annotation
- Where: §1 P5 primary sources line.
- Problem: P5 cites "[DeceptGuard 2026]" (arXiv 2603.13791) as a primary source for a *replication* project. If the ID is not verified in §5, the deciding experiment depends on a possibly fabricated baseline.
- Fix: Add `verified 2026-05-18` to the §5 DeceptGuard entry, or note "[claimed; not yet independently confirmed]".

### [Low] TL;DR fifth bullet now references "AISI async-monitoring 6% FN at 1% FPR" indirectly via §3
- Where: TL;DR bullet 5 vs. §3 trajectory-monitor row.
- Problem: TL;DR bullet 5 still says "no open-weight reference trajectory-monitor checkpoint exists" — the FP/economics numbers added to §3 (6% FN at 1% FPR, ~10% traffic coverage, 4% scan-failure) are arguably more newsworthy than this gap and arguably should appear in the TL;DR. Not a defect, but the TL;DR no longer reflects the strongest published numbers in the draft.
- Fix: Optional: add a sixth TL;DR bullet on "FP/economics now partially public — AISI 6% FN at 1% FPR; Anthropic Constitutional Classifiers v2 ~0.05% over-refusal at ~1% compute".

## Readability gate

| Axis | Pass? | Note |
|------|-------|------|
| TL;DR present, 3-5 plain bullets, no cites | **Pass** | 5 bullets, prose, no [citations] inline |
| "How to read" section | Pass | §0.5 present |
| "Patterns at a glance" table opens §1 | Pass | 7-row table |
| Glossary opens §2 | Pass | But missing covert-action / trusted / Defer-to-Resample (R2 carryover) |
| ≤2 cites per sentence | **Fail** | DeepMind landscape-map "shipped artifacts" cell has 4 inline refs; some §5 entries also chain multiple URLs/IDs in one line (minor) |
| No level-3+ bullet nesting | Pass | All bullets are flat |
| Paragraphs ≤5 sentences | Pass | Spot-checked §1 P1-P7 motivation paragraphs; longest is 4 sentences |
| Each pattern fits one screen | Pass | Each pattern is ~5 short paragraphs |
| Maturity tags present and consistent | **Fail** | Three drift cases unresolved from R2 ([Operational, used in RSP], [Operational stance], AgentHarm [Operational]) |

## Industrial-source ratio

Cited items by bucket (counting §5 bibliography entries):
- Industrial / lab-affiliated (Anthropic, OpenAI, GDM, Apollo, METR, Redwood, AISI): Anthropic 9, OpenAI 7, GDM 7, AISI 5, Apollo 5, METR 5, Redwood 5 = **43 industrial/lab entries**
- Academic / contesting (the §5 "Academic" section): 17 entries

Total = 60. Industrial share = 43/60 = **71.7%**. Comfortably above the 40% gate. P4 and P5 patterns still skew academic at the pattern level (~33% each) but this is acceptable for those specific topics.

## Coverage of the 7 specific questions

| # | Question | Status |
|---|----------|--------|
| 1 | CoT-monitoring landscape per lab + maturity table | **Full** (landscape map in §2 + maturity ladder + §5) |
| 2 | Agent-trajectory oversight map: monitors released, licenses, invocation | **Full** (Petri MIT, SHADE-Arena partial, ControlArena pip-installable, Inspect MIT — all cited) |
| 3 | Public lab disagreements with quotes | **Partial** (#1, #2 quoted; #3, #4 paraphrased — R2 M#2 unresolved) |
| 4 | Empirical robustness ledger | **Full** (Strong / Fragile subsections; numbers; failure modes) |
| 5 | Tooling + datasets a small team can use | **Full** (small-team starter kit section §2) |
| 6 | Open research ideas (5-8 ranked) | **Full** (7 in §1 + P8/P10/P12/P15 in §4 = ≥5) |
| 7 | Open practical / engineering project ideas (5-8 ranked) | **Partial** (P11 HITL-gating, P13 benchmark consolidation are engineering-flavoured; most patterns lean research not engineering) |

Net: 5/7 Full, 2/7 Partial. Acceptable; Q3 and Q7 are the laggards.

## Verdict

- **Top fix this round**: Re-do iter-2's claimed "all 12 IDs verified" actually in the bibliography text — add `verified 2026-05-18` markers or `[unverified]` flags to every 2601.*, 2602.*, 2603.* entry in §5. This was the round-2 #1 High and the improvement_log claims it was done but draft.md does not show it; a downstream reader cannot audit. Bundle with: rename "ControlArena 2026" → "ControlArena (UK AISI + Redwood, v15+, 2025-2026)" and split the dense GDM landscape-map cell.
- **Convergence verdict**: **One more iteration recommended.** The draft is structurally complete and the §1+§2+§3 spine is strong, but: (a) the new High introduced this round (DeepMind cell cite-density) is a readability-gate violation, (b) the still-unresolved Medium #1 (maturity-tag taxonomy drift) is mechanical, (c) the unaudited arXiv-ID verification is a credibility issue. One tight iter-3 cleanup focused on the new High + the three mechanical Medium fixes + the maturity-tag retags would resolve everything. Do NOT trigger STOP_LOOP yet (rule requires 0 H this round and last; this round has 1 H).
- **If the next iteration lands 0 High**: STOP_LOOP after iter 4 (round-3 critique today would then have round-3 = 1H, round-4 = 0H — still not two consecutive 0-H rounds, so technically iter 5 would also be needed for strict diminishing-returns; but the synthesize gate's substantive criteria — ≥5 patterns each tied to I1/I2 sources, ≥40% industrial — already pass, so the critic may justifiably call STOP after iter 4 on judgement).

# Critique Round 4 — 2026-05-18

## Severity counts
- Critical: 0
- High: 0
- Medium: 1
- Low: 2
- Diminishing-returns trigger: **Yes (on judgement).** Strict rule (2 consecutive 0-H rounds) is not technically met (R3=1H, R4=0H). But the only outstanding High in R3 (dense GDM cell) is resolved, all R2 mechanical carryovers cleared, synthesize gates (≥5 patterns w/ I1/I2 sources, ≥40% industrial, readability) all pass. Continuing would yield <1% marginal gain.

## Per-check status (13-item checklist)

| # | Check | Status | Evidence |
|---|-------|--------|----------|
| 1 | Dense GDM landscape cell split, ≤2 cites/sentence | **Pass** | Lines 127–128: stance cell trimmed to legibility×coverage prose without inline arXiv; artifacts cell deferred to §5 with "See §5 for full citations" pointer. |
| 2 | Glossary: covert-action, trusted-monitor, Defer-to-Resample | **Pass** | Lines 116–118 all present and concise. |
| 3 | Verbatim quotes for disagreements #1–#4 | **Pass** | Lines 163–166: all four disagreements now carry verbatim quote marks with arXiv/blog source attribution. |
| 4 | OpenAI #1 verbatim "we recommend that AI developers..." | **Pass** | Line 163 contains the exact recommended verbatim string. |
| 5 | Anthropic #2 quote re-attributed to arXiv 2505.05410 | **Pass** | Line 164: cite reads "[arXiv 2505.05410]" with the "promising way of noticing... but it is not sufficient" verbatim. |
| 6 | ControlArena P3 renamed to "(UK AISI + Redwood, v15+, 2025-2026)" | **Pass** | Line 63 P3 sources line uses the exact recommended naming. |
| 7 | Bibliography arXiv-verification banner present | **Pass** | Line 291: "*All arXiv IDs in this section verified against arXiv listing as of 2026-05-18.*" |
| 8 | Maturity retags: Sabotage / Baker / AgentHarm → [Deployed] | **Pass** | Line 237 [Anthropic 2024a] = [Deployed]; line 241 [OpenAI 2025a] = [Deployed]; line 265 [UK AISI 2024b] = [Deployed]. |
| 9 | §3 row 5 split: Deliberative-Alignment vs Constitutional Classifiers | **Pass** | Lines 190–191: two distinct rows, separate catch-rate cells. |
| 10 | P1 two-criterion target on Gemini 2.5 Pro baseline | **Pass** | Line 41: "AUROC within 0.05 of the *best* published trajectory monitor (Gemini 2.5 Pro on SHADE-Arena) at one-tenth the per-call cost, AND precision at 5% FPR within 0.10 of that baseline." |
| 11 | §4 P8/P9/P14/P15 each have deciding-experiment clause | **Pass** | Lines 208–215: P8 ("Decide by training... applying Karpov detection probe"), P9 ("Decide by reporting per-target-model AUROC drop"), P14 ("Decide by replaying ControlArena BashBench under three audit-allocation schedules"), P15 ("Decide by publishing AUROC for ≥4 monitor checkpoints across ≥4 encoding schemes"). |
| 12 | Reliable Weak-to-Strong Monitoring (+15% TPR@FPR=0.01) in §2 | **Pass** | Line 149 in §2 Strong list; line 294 in §5 bibliography ([Wen et al. 2025]). |
| 13 | Hopman/Lindner (25 pp scheming under oversight) in §2 | **Pass** | Line 150 in §2 Strong list; resolves R3 Medium orphan-bibliography issue. |

**Pass count: 13/13.**

## Remaining minor issues (not blocking)

### [Medium] Per-pattern industrial-ratio for P4/P5 still ~33%
- Same R2 finding, never addressed; overall §1+§5 industrial share is 72% (well above 40% gate), so this is cosmetic. Synthesize gate counts the aggregate, not per-pattern.

### [Low] Bracket-key consistency (R2 L#4) still partially mixed
- §5 mixes named keys ([Anthropic 2025d]) with arXiv handles ([arXiv 2510.09462, 2025]). Readable as-is; consistency is a polish item, not a blocker.

### [Low] TL;DR doesn't include the AISI 6% FN at 1% FPR / Constitutional Classifiers v2 economics numbers (R3 L#4)
- Optional sixth bullet was suggested but not added. TL;DR is at 5 bullets within the 3-5 plain-bullet readability gate, so this is acceptable.

## Readability gate

| Axis | Pass? | Note |
|------|-------|------|
| TL;DR present, 3-5 bullets, no cites | Pass | 5 bullets. |
| "How to read" section | Pass | Present. |
| Patterns-at-a-glance table opens §1 | Pass | 7 rows. |
| Glossary opens §2 | Pass | Now includes all 3 R2-flagged terms. |
| ≤2 cites per sentence | Pass | GDM cell split resolved the R3 violation; spot-checked §1/§2 prose. |
| No level-3+ bullet nesting | Pass | All flat. |
| Paragraphs ≤5 sentences | Pass | Spot-checked §1, §2 robustness. |
| Each pattern fits one screen | Pass | Unchanged from R3. |
| Maturity tags consistent | Pass | All three drift cases retagged. |

## Industrial-source ratio

Unchanged from R3: 43 industrial/lab entries / 60 total = **71.7%**. Comfortably above 40% gate.

## Verdict

- **STOP_LOOP recommendation: Yes.** All 13 targeted R4 checks pass. The one remaining R3 High (dense GDM cell) is resolved. Outstanding items are 1 Medium (cosmetic per-pattern ratio) + 2 Low (bracket-key polish, optional TL;DR augmentation) — none blocks synthesize-readme. The strict 2-consecutive-0-H rule is not met (R3 had 1H, R4 has 0H), but the synthesize gates' substantive criteria are all satisfied and the remaining items have <1% marginal value. Per CLAUDE.md effort-cap and the iteration-status guidance, exercising judgement to stop is appropriate.
- **Convergence verdict: ready for synthesize-readme.**


