# Fragile-anchor ledger (single-paper / single-benchmark anchors this README is bottlenecked on)

Maintained per critique iter-1 issue #9 (Medium). Each entry: claim, single source the claim rests on, replication status, what would break this anchor.

(Iter 1: seeded. Populated as research advances.)

- **Anthropic Lindsey "Emergent Introspective Awareness"** — concept-injection introspection ceiling ~20% on Claude Opus 4.1. Single-paper anchor; no public replication on non-Anthropic models. Would break if a comparable study on GPT-5 / Gemini 3 returned <5% or >50%.
- **Persona-vectors deployment numbers** (Anthropic) — only public source for activation-probe-as-deployed-monitor at a frontier lab. Replication status: none external.
- **Binder "Looking Inward" self-prediction accuracy** — single anchor for self-prediction calibration. Would break if cross-model re-test showed accuracy not capability-correlated.
- **Apollo verbalised-awareness rate (Sonnet 3.7 ≈ 12-13%)** — referenced in Claude 4.5 system card; single source. Used here as both a calibration data point and a red-team trigger condition.
- **Apollo+OpenAI 30× anti-scheming reduction (o3 13%→0.4%)** — single source; explicitly caveated by authors as partially attributable to eval-awareness.
- **Goldowsky-Dill deception probes 99% TPR @ 1% FPR** — load-bearing operational number for activation-probe-as-guardian; single benchmark.

Iter-3 additions:

- **Rakuten/Goodfire SAE-probe F1 96% at 10–500× lower inference cost than LLM-judge** — only public enterprise SAE-probe deployment number ([rakuten-sae-probes]). Single industrial case study. Would break if cost ratio collapses to <10× at production scale or accuracy regresses on adversarial PII.
- **Transluce o3 fabrication rates (5.0% zero-shot / 12.8% few-shot)** — single-evaluator measurement on a pre-release o3 model ([transluce-o3]); has not been re-run on post-release o3 publicly.
- **Gemini Production Probes deployment confirmation (Kramár et al. 2026)** — only public retrospective on activation-probe deployment in a frontier-LLM stack ([gemini-production-probes]); short→long context generalisation is the single named failure mode; **no explicit p50/p99 ms latency published — `[evidence-gap]` formally**.
- **Cost-Constrained Runtime Monitors >2× recall vs naive baseline** — single-paper anchor for monitor-stack Pareto ([cost-constrained-monitors]); demonstrated only in code-review setting, not generalised.
- **Liars' Bench black-box detection collapse to ~0.46–0.52 balanced accuracy on private-knowledge lies** — single new benchmark; ceiling is intrinsic-by-construction (no external ground truth) so unlikely to be broken, but range may shift with stronger white-box detectors not yet evaluated.
- **OpenAI Confessions training method** — single OpenAI-internal proof-of-concept on GPT-5-Thinking variant ([openai-confessions]); honesty improvements "modest", no public %s; no external replication.
- **Probe transfer / drift across model versions** — STILL UNSOURCED at the longitudinal level. [gemini-production-probes] documents short→long context shift but not v_n → v_{n+1} drift. Mark `[evidence-gap]` formally and elevate to §4 open frontier.
