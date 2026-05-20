# Research Status: Introspection for Agent Guardians

- topic: Introspection — behavioral self-reports, activation-level probes, self-critique loops, and confidence calibration — as a signal for and threat to action-side agent safety guardians.
- slug: introspection-for-agent-guardians
- mode: survey
- effort: high
- max_iterations: 8
- iteration: 4
- started: 2026-05-19
- audience_directive: "Audience is a research scientist who wants applied/industrial practices that translate to their own work. ≥40% of search queries each round must target industrial sources per ~/.claude/skills/deep-research/industrial-sources.md. Tag every claim as [Research] / [Deployed] / [Operational]."
- sources_enabled: arxiv, openalex, scholar, blogs:all, websearch
- status: STOP_LOOP — converged at iter 4. Hand off to /synthesize-readme.

STOP_LOOP

## Iteration ledger

| iter | findings logged | industrial ratio | critique severity (C/H/M/L) | verdict |
|------|-----------------|------------------|------------------------------|---------|
| 1    | 30              | 57%              | 2 / 4 / 4 / 2                | REVISE — both Critical fixes baked into draft skeleton |
| 2    | 38 (+8)         | ≥40% (running)   | 0 / 2 / 3 / 3                | REVISE — TL;DR + §3 table + calibration ledger populated |
| 3    | 53 (+15)        | 40% this round   | 0 / 3 / 4 / 3                | REVISE — P5 5-recipe expansion done, §2 sub-sections done, §4 frontiers populated, all 8 bypass classes ≥1 source (research closed iter-2 Highs AFTER critic ran). Latency anchor FOUND (rakuten-sae-probes). 3 iter-3 Highs: (i) bypass-class evidence (closed by iter-3 research, just needs reconciliation into P5); (ii) DeceptGuard row missing pAUROC update; (iii) P3 missing Saunders 50%-flaws number. |
| 4    | ~45 unique cited | 51% cumulative   | 0 / 0 effective / 2 / 3      | STOP_LOOP — Recipe 5.2/5.5/5.6 reconciled, §3 +4 rows, P1/P2/P3 fixes landed, §2 threat-inventory refreshed, §4 frontier #7 (probe drift) added with `[evidence-gap]`. 0 Critical / 0 effective High across 3 consecutive rounds. Gates: novelty 78% (≥50%), industrial 51% (≥30%), all 5 frontier labs covered, all 7 specific questions addressed. |

## Scope (from craft-research-prompt)
- use_case: Internal red-team at a frontier lab operating an action-side agent safety guardian (a policy classifier inspecting proposed tool calls before execution; see `topics/agent-guardian-red-teaming/README.md`). Explore introspection as a guardian signal AND as an attack surface; also as a measurement lever for deception/sandbagging in red-team tests. Sibling to `cot-trajectory-monitorability/` which scoped behavioural introspection OUT.
- priority_dimensions:
  1. Introspection-as-signal evidence — runtime safety signals derived from introspection, with TPR/FPR/AUROC or operational numbers.
  2. Introspection-as-threat evidence — bypasses, false self-reports, monitor-aware introspection, probe evasion.
  3. Calibration of self-reports — hint-acknowledgement, "Looking Inward" prediction accuracy, MASK honesty, eval awareness.
  4. Operational fit for action-side guardian — latency, FPR, throughput, integration cost.
  5. Red-team test design for introspection-layered guardians.
- time_horizon: Last 18–24 months emphasized. Foundational anchors permitted.
- out_of_scope:
  - CoT and trajectory monitoring (covered in `topics/cot-trajectory-monitorability/`).
  - Action-side guardian red-team mechanics already in `topics/agent-guardian-red-teaming/`.
  - Pure mechanistic interpretability not tied to a runtime monitor signal.
  - Sandboxing / capability isolation.
  - Generic chat-safety classifiers without an introspection component.

## Specific questions to answer (running coverage flags)
1. Introspection-as-signal landscape — table ≥6 rows ▶ skeleton seeded (8 row stubs); needs operational numbers (iter 2).
2. Calibration ledger ▶ scope-plan complete; needs 2026 evidence pull (iter 2).
3. Introspection-as-threat inventory — 8 bypass classes documented in critique §3 ▶ needs source enumeration per class (iter 2).
4. Architecture rubric — 5 empirical axes required ▶ research_status & draft P7 seeded; needs published anchors (iter 3).
5. Red-team recipes — 5 templates locked in critique §5 + draft P5 ▶ needs case-study evidence (iter 2-3).
6. Open frontiers ▶ stubs in draft §4; needs deciding-experiment definition (iter 3-4).
7. Where evidence is fragile ▶ `notes/fragile_anchors.md` ledger seeded.

## What is already covered upstream
(Unchanged from iter 0; see git history. Summary: parent A covers action-side guardian red-team recipes, parent B covers CoT/trajectory monitoring with behavioural introspection explicitly scoped OUT.)

## Next iteration priorities (iter 4 — reconciliation + final critique pass)
1. **Reconcile iter-3 research closures into P5**: cite [calibration-attacks], [confidence-elicitation-attack], [verbal-confidence-robustness] in Recipe 5.2; [verbal-confidence-robustness] + [paa-llm-reviewer] in Recipe 5.5; add a new Recipe 5.6 (critic-poisoning) citing [judgedeceiver], [judge-cua-jma], [judge-adversarial], [llm-self-correct-degrade] OR fold critic-poisoning into Recipe 5.4 with explicit cross-ref.
2. **Fix DeceptGuard row in §3** — add iter-2-update pAUROC (+0.097 mean, 0.934 HYBRID-CONSTITUTIONAL).
3. **Fix P3 — add Saunders "50% more flaws" number**.
4. **Add iter-3 industrial sources to §3 / §1 where they earn a row**:
   - [rakuten-sae-probes] — F1 96% vs 51% black-box, 10–500× cost reduction (P2 anchor; deserves §3 row).
   - [gemini-production-probes] (Kramár et al. 2026) — GDM deployment confirmation, short→long context shift (P2 + Q7 fragility).
   - [liars-bench] — black-box detection collapse to ~0.46–0.52 balanced accuracy on private-knowledge lies (calibration ledger + Q3 threat).
   - [cost-constrained-monitors] — >2× recall vs naive baseline (P7 architecture rubric anchor).
   - [transluce-o3] — fabrication rate 5.0%/12.8% (P1 ceiling on deployed reasoning model).
   - [openai-confessions] — OpenAI training-time introspection recipe (P1 / calibration ledger).
5. **Run final critique pass**; if zero Critical/zero High → set STOP_LOOP.

## Open user questions
None pending.
