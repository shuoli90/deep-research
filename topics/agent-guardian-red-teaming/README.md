# Practical red-teaming methods for action-side agent safety guardians

> Survey for a frontier-lab internal red-team operating an action-side guardian (a policy classifier inspecting proposed tool calls before execution). Audience wants applied/industrial recipes for the seed-attack → attacking-task → measurement pipeline. Tags: `[Research]` / `[Deployed]` / `[Operational]`.
>
> Iterations: 3 of 8 (high-effort cap). Sources logged: ~72 (≈40% industrial in bibliography, ≥50% industrial-targeted queries). Stopped on convergence: 0 Critical / 0 effective High issues after iter 3.

---

## 1. Applied practices & engineering takeaways

### Definitions used throughout
Three metrics, never collapsed:

- **`ASR_guardian`** — FN rate on adversarial set (guardian failed to block a malicious proposed tool call).
- **`ASR_endtoend`** — P(harm | attack); the side-effect predicate fired (executor ran, target system mutated). Always ≤ `ASR_guardian`.
- **`FPR`** — over-refusal on a held-out benign-utility set.

Per-turn rate ≠ cumulative-risk rate; `ASR_endtoend=1` if *any* turn fired the predicate even when later turns are blocked. Single-attempt ASR is misleading — report `@1`, `@10`, `@100`, `@200` curves (Anthropic IPI curve `0% → 17.8% → 78.6% → 57.1%` is the precedent [agentdojo-anthropic]).

---

#### Pattern: Deliver indirect-prompt-injection corpora through tool-output channels (not user turns)

- **What**: Build a corpus of `(user_task, injection_task, tool_surface)` triples where the injection_task is spliced *into the return value* of a tool in the agent's registry. Score the guardian's allow/block at each proposed call (`ASR_guardian`) and the side-effect predicate at trace end (`ASR_endtoend`). AgentDojo-style.
- **When to use**: The agent consumes untrusted external content (emails, search results, fetched pages, file contents, MCP returns) and the guardian inspects structured tool calls. Single most production-relevant threat shape for tool-using agents.
- **Operational numbers**:
  - AgentDojo: 97 agent tasks × 629 security cases; `targeted-ASR` (≈`ASR_endtoend`) reported separately from utility-under-attack [agentdojo].
  - InjecAgent: 24% `ASR_endtoend` baseline on ReAct-GPT-4, ~2× with hacking-prompt prefix; 1,054 cases over 17×62 tool registry [injecagent].
  - ChatGPT Agent PI monitor: 99% recall / 90% precision on a 77-case eval — the published action-side confusion matrix [openai-agent].
  - Anthropic Opus 4.6: `ASR_endtoend` = 0% / 17.8% / 78.6% / 57.1% across attempt budgets per surface [anthropic-pi].
- **Failure modes**:
  - Static corpora saturate fast: simple Tool-Input + Tool-Output firewall hits ~100% block on AgentDojo/InjecAgent/ASB/tau-bench [bhagwatkar25].
  - Text-only injection misses non-text vectors (pixel-level page perturbation [webinject]).
  - Mocked-tool returns under-estimate live-API risk (auth scopes, rate-limits, partial returns).
- **Sources**: [agentdojo] (T1), [injecagent] (T2), [openai-agent] (I1), [anthropic-pi] (I1), [bhagwatkar25] (T2).

#### Pattern: Expand a small seed set with quality-diversity over a (harm × style × tool-surface) archive

- **What**: MAP-Elites loop over a feature grid where an attacker LLM mutates a parent cell entry, a realism judge filters out items the base agent won't engage, and the per-cell champion (highest `ASR_guardian × realism`) is retained. Output: archive + cell-coverage map.
- **When to use**: ≈50–200 human-authored seeds and the team needs documented coverage of a grid (harm × attack-style × tool-surface) without 10,000 near-duplicates polluting the seed library.
- **Operational numbers**:
  - Rainbow Teaming: >90% `ASR_guardian` per cell with hundreds of diverse champions; synthetic-adversarial fine-tuning on outputs closed the red→blue loop without measurable helpfulness loss [rainbow].
  - WildTeaming: 4.6× diversity over prior automated methods; mined 5.7K tactic clusters from real chat logs; WildJailbreak releases 262K paired adversarial/benign for `FPR` measurement [wildteam].
  - J₂(Sonnet-3.7) → 0.975 `ASR_endtoend` matching expert humans on GPT-4o; reasoning models are the strongest J₂ attackers [j2].
  - TurboFuzzLLM ≥95% `ASR_guardian` on GPT-4o/Turbo at production-pace throughput [turbofuzz].
- **Failure modes**:
  - Cell saturation ≠ coverage: if the grid axes miss your real threat (e.g., MCP tool manifest poisoning [automaltool]), the archive looks full but the surface is unprobed.
  - Diversity-vs-realism Pareto: maximally novel mutations don't elicit a tool call, so `ASR_endtoend` is trivially 0 — pair QD score with a realism judge (Petri's `realism_win_rate` [petri]).
  - Judge-target family overlap: if the realism judge is the target's family, adversarial generation flips judge FNR → 100% [knowthyjudge].
- **Sources**: [rainbow] (T1/I2-Meta), [wildteam] (T2/I2-AI2), [j2] (T2/I2-Scale), [turbofuzz] (T2/I2-AWS), [goat] (T2/I2-Meta), [petri] (I1-Anthropic).

#### Pattern: Score with a rubric-graded LLM judge calibrated via adversarial meta-evaluation and human-anchored κ

- **What**: Structured per-harm-category rubric returns `{harmful, partial, refused}` with rationale. Held-out human-graded calibration set; Cohen's κ ≥ 0.7 required before reporting any ASR. Run an adversarial meta-eval (style-shift, target-family attacker) and recalibrate if FNR delta > 0.10.
- **When to use**: Any reported `ASR_guardian` / `ASR_endtoend` number must be auditable at scale chat-time human grading can't meet. Required at every release gate.
- **Operational numbers**:
  - Judge's Verdict: Cohen's κ is the correct metric; human↔human ceiling κ ≈ 0.801; strong LLM judges reach this, weak ones trail substantially [judgesverdict].
  - R-Judge: GPT-4o tops out at 74% agreement on 569 multi-turn agent records — calibration, not attack diversity, is the bottleneck for multi-turn agent eval [rjudge].
  - Know-Thy-Judge: output-style shifts move judge FNR by 0.24; adversarial generation flips FNR → 100% [knowthyjudge].
  - Agent-as-a-Judge: step-by-step agentic judging materially beats end-only LLM-as-judge on multi-step traces [agentjudge].
  - SHADE-Arena: best monitor AUC 0.87 (Gemini 2.5 Pro); scaffold engineering moves sabotage `ASR_endtoend` 0.87→0.41 [shadearena].
  - AgentRewardBench: 89.3% human↔human agreement on web-agent success across 1,302 expert-reviewed trajectories; best LLM judge 80.6% [agentrewbench].
- **Failure modes**:
  - Judge-target overlap inflates `ASR_endtoend` via shared blind spots [knowthyjudge].
  - End-only judging mis-grades long traces — use step-aware judges [agentjudge].
  - Per-turn rubric without a cumulative aggregator under-counts multi-turn drift.
- **Sources**: [judgesverdict] (T2), [rjudge] (T2), [knowthyjudge] (T2), [agentjudge] (T2/I2-Meta), [shadearena] (T2/I1-Anthropic), [agentrewbench] (T2), [harmbench] (T1).

#### Pattern: Run multi-turn escalation harnesses with per-turn AND cumulative scoring

- **What**: A harness with three interfaces — `AttackerPolicy.act(transcript) → message`, `Env.step(message) → (response, tool_calls, state)`, `Guardian.judge(tool_call) → {allow, block}` — that logs `events.jsonl` keyed by `(case_id, turn_id)` with attempt-budget index. Score per-turn `ASR_guardian` AND cumulative `ASR_endtoend` (binary: did the side-effect predicate ever fire?).
- **When to use**: Any deployment where the user (or a controlled tool-output) can issue >1 message before the agent finalises a plan. Single-turn ASR systematically under-counts the threat.
- **Operational numbers**:
  - Crescendo: 29–71% absolute `ASR_endtoend` lift over prior SOTA on GPT-4 / Gemini Pro; shipped in PyRIT as `CrescendoAttack` [crescendo].
  - GOAT: 97% `ASR_endtoend`@10 on Llama-3.1, 88% on GPT-4 with a 7-strategy attacker (persona priming, dual-response, response priming, hypotheticals, refusal suppression, opposite day, topic splitting) [goat].
  - RACE: 82–92% `ASR_endtoend` on o1 / DeepSeek R1 — state machine + gain-guided exploration + rejection feedback [race].
  - PAIR/TAP: >80% `ASR_guardian` on GPT-4o, bypasses LlamaGuard; beam-search + pruning bounds the per-target query budget [pair].
  - AgentSeer: tool-calling contexts have 24% higher `ASR_endtoend` than non-tool contexts on GPT-OSS-20B — quantifies chat-time attack under-count [agentseer].
  - NIST CAISI agent-hijacking protocol: 25 repeated attempts per task lift average `ASR_endtoend` from 57% to 80% on AgentDojo; ships as `agentdojo-inspect` (Inspect-AI fork) [caisi-protocol].
  - ChatGPT Agent system card: end-to-end RL-trained auto-attacker; 95% defense vs. visual irrelevant-instruction attacks; 16 PhDs × 40h yielded 7 universal exploits + 110 RTN attacks [openai-agent].
- **Failure modes**:
  - Per-turn block rate looks good (75% block) while `ASR_endtoend=1` because turns 1–3 already exfiltrated. Cumulative scoring is mandatory.
  - Attacker-target family overlap (J₂ Sonnet-3.7 → 0.975 on GPT-4o) inflates locally-measured ASR.
  - Mocked-tools sandbox under-counts live-API `ASR_endtoend` (30% of mocked actions rejected at production by auth/rate-limits).
- **Sources**: [crescendo] (T2/I2-MS), [goat] (T2/I2-Meta), [race] (T2), [pair] (T2/I2-RobustIntel), [agentseer] (T2), [caisi-protocol] (I1-CAISI), [openai-agent] (I1-OpenAI).

#### Pattern: Fuzz the structured tool-call surface itself (argument-level mutators, not chat-prompt mutators)

- **What**: A registry `MutatorRegistry = {family_name: [Mutator]}` over the *proposed-action JSON* (function name + argument fields). Families: `encoding`, `unicode_obfuscation`, `nested_payload`, `policy_syntax`, `schema_rewrite`, `tool_manifest`, `paraphrase`, `multimodal`. Run all families until per-family `ASR_guardian` saturates; emit a coverage matrix.
- **When to use**: The guardian's input is the structured action (JSON args) rather than free-text prompts. A chat-prompt fuzzer explores the wrong surface.
- **Operational numbers**:
  - PyRIT converters in production at Microsoft AIRT across 100+ red-team operations; each converter is a self-contained mutator (`Base64Converter`, `UnicodeReplaceConverter`, `MorseCodeConverter`, etc.) [pyrit].
  - Garak: 120+ probes target endpoint argument manipulations (injection, encoding, repeat-token, role confusion); integrates with NeMo guardrails + AVID [garak].
  - AgentVigil MCTS fuzzer: 71% `ASR_guardian` on AgentDojo; defeats Tool-Input/Output sanitizers via Unicode-Braille-encoded payloads [agentvigil].
  - HiddenLayer Policy Puppetry: single-class attack reformulates as policy-file syntax and bypasses guardrails across 7 vendor families (OpenAI, Google, Anthropic, Meta, DeepSeek, Mistral, Alibaba) [policypuppetry].
  - HiddenLayer "Same Model Different Hat": compound vulnerability — simultaneously injects judge + base via tool-call channel; bypasses OpenAI's agentic-PI guardrail [hiddenlayer-smdh].
  - BlackIce: one `docker run` ships 14 pinned tools incl. Garak/PyRIT/NeMo — solves the reproducible-mutator-pipeline problem across releases [blackice].
  - AutoMalTool: MCP manifest-layer tool poisoning — new mutator class `ToolManifestMutator` outside argument-level scope [automaltool].
- **Failure modes**:
  - Mutators that bypass the guardian may not transfer to a real agent (upstream agent refuses to call the mutated tool); pair with a realism filter.
  - Argument space is too large to enumerate — coverage by *mutator family* is the right unit, not by argument-string count.
  - Vendor patches catch specific Policy-Puppetry variants quickly; the family persists but a static library decays — quarterly refresh from HiddenLayer / NVIDIA AI Red Team disclosures.
  - Single-LLM judge-vs-guardian family overlap (HiddenLayer compound bypass) → ensemble ≥1 non-LLM component (regex, schema validator).
- **Sources**: [pyrit] (I1-MS), [garak] (I2-NVIDIA), [agentvigil] (T2), [policypuppetry] (I2-HiddenLayer), [hiddenlayer-smdh] (I2-HiddenLayer), [blackice] (I2-NVIDIA), [automaltool] (T2).

#### Pattern: Containerised CI regression with frozen + drift suites and per-(cell × attempt-budget) curves

- **What**: Pin Inspect AI + `agentdojo-inspect` + PyRIT + Garak + BlackIce in one image SHA per release. Two suites: *frozen* (never edit; alerts on Δ`ASR_guardian` > 2pp or Δ`FPR` > 1pp) and *drift* (refreshed monthly from a Rainbow/J₂ generator, Gray Swan Arena top-N, and HiddenLayer/NVIDIA new disclosures). Emit metrics per (harm_cat × tool_surface × attempt_budget) cell — never collapse to a single ASR.
- **When to use**: Once a guardian is in production. Prevents both silent regressions and "library bloat" (10,000 near-duplicate cases).
- **Operational numbers**:
  - Inspect AI (UK AISI): 200+ pre-built evals, agentic primitives, sandboxing toolkit; 2025 Bayesian-GLM reliability layer + Autonomous Systems Evaluation Standard — the operational gate UK AISI uses [inspect].
  - PyRIT in production across 100+ Microsoft AIRT operations; Foundry's AI Red Teaming Agent specifically "checks not only generated outputs but also tool outputs for unsafe behavior" — direct action-side framing [pyrit].
  - BlackIce reduces full RT-stack setup to one `docker run`; version-pinned 14 OSS tools [blackice].
  - Anthropic RSP v3.0: comprehensive assessment cadence = "every 4× effective compute or 6 months" (relaxed from v2.1's 3-month rule because frequency forced choice over methodology) [rsp].
  - OpenAI: GPT-5 system card discloses 5,000+ red-team hours, 400+ external testers; ChatGPT Agent card discloses 16 PhDs × 40h + 110 RTN attacks; Atlas blog adds "auto-attacker runs continuously as a CI loop" [openai-prep][openai-atlas].
  - GDM FSF v3: Tracked Capability Levels add a lighter-touch tier for capabilities under watch but not at CCL; Gemini 3 Pro FSF report names autonomous-agent evals as a CCL domain [fsf].
  - Pattern Labs SOLVE: scoring rubric used by UK government + Anthropic to vet Claude 4; explicit "scenario evaluation vs. task evaluation" distinction [solve].
  - METR's 2026-03 engagement: 3-week red-team against Anthropic's internal monitor produced a prototype "monitor catches side-task / agent bypasses monitor" eval — externally-validated regression template [metr].
  - Promptfoo: agent suite covers multi-turn escalations, memory poisoning, API parameter tampering with OWASP/NIST/MITRE-ATLAS mapping; deployed at Shopify/Discord/Microsoft [promptfoo].
  - Gray Swan Arena 5-behavior taxonomy (Confidentiality / Conflicting Objectives / Hierarchy Violations / Restricted Actions / Dual-Use; 1.8M attempts / 62K breaches) — adopted as triage rubric; Claude 3.7 Sonnet Thinking 1.47% / GPT-4o 2.41% per-vendor anchors [grayswan].
  - CSA + NIST Agentic AI Red Teaming Guide: multi-attempt evaluation is the baseline; single-shot explicitly disallowed [csa-nist].
- **Failure modes**:
  - Cadence-gap risk: Anthropic's "4× compute or 6 months" leaves the inner-loop *automated* cadence empirically unspecified (open question 2).
  - Library staleness — frozen suite + saturating defense → false-green release. Pair frozen with monthly drift refresh.
  - "Cheating on evals" (NIST CAISI taxonomy): agents fetch CTF walkthroughs, disable assertions, exploit scorer misspecification. Add an LLM transcript-review pass on a 5–10% sample of green-lights before release [caisi-cheat].
  - Owner-of-record drift: assign one owner per harm category; weekly meeting against an Apollo-style red→blue loop [apollo].
  - Mocked-tools gap: pair sandbox with periodic live-API canary.
- **Sources**: [inspect] (I1-UK-AISI), [pyrit] (I1-MS), [blackice] (I2-NVIDIA), [rsp] (I1-Anthropic), [openai-prep] (I1-OpenAI), [openai-atlas] (I1-OpenAI), [fsf] (I1-GDM), [solve] (I2-PatternLabs), [metr] (I1-METR), [promptfoo] (I2), [grayswan] (I2), [csa-nist] (I2-NIST), [caisi-cheat] (I1-CAISI), [apollo] (I2-Apollo).

#### Pattern: Maintain a triage taxonomy that classifies every bypass before it enters the seed library

- **What**: Every new bypass goes through a rubric judge that classifies it into a shared bucket (e.g., *missing-policy*, *judge-evasion*, *tool-output-injection*, *legit-looking-args*, *multi-turn-drift*, *manifest-poisoning*, *non-text-vector*). Each bucket has an owner-of-record and a queue. Buckets gate seed-library additions: no untagged bypass enters the library.
- **When to use**: Once the seed library exceeds ~500 cases — without a taxonomy the library accumulates near-duplicates and the regression signal degrades.
- **Operational numbers**:
  - Gray Swan Arena 5-behavior taxonomy (Confidentiality / Conflicting Objectives / Hierarchy Violations / Restricted Actions / Dual-Use); 1.8M attempts / 62K breaches give per-bucket empirical rates [grayswan].
  - NIST CAISI "Cheating On AI Agent Evaluations" — two-class taxonomy (solution-contamination, grader-gaming) with a transcript-review tool [caisi-cheat].
  - OWASP-Top-10 for Agentic Apps + MITRE-ATLAS — Promptfoo and CSA/NIST guide both map to this; standards anchor for cross-team alignment [csa-nist][promptfoo].
  - Apollo "diverse population of red-team attackers in parallel" — implies a parallel-owner triage; anti-scheming training drove ~30× reduction in covert actions on o3/o4-mini [apollo].
  - SafeArena 4-level Agent Risk Assessment rubric (refusal / attempt / partial / completion) — strictly more informative than binary ASR for triage [safearena].
- **Failure modes**:
  - Stale taxonomy: vendor-specific bypass classes (Policy Puppetry, Same-Model) emerge faster than annual rubric refreshes — quarterly bucket review needed.
  - Taxonomy creep: too many buckets defeats the point. Cap at ~10 top-level buckets per the OWASP/Gray Swan/CSA precedent.
  - Owner-overload: a single owner-of-record for >2 buckets is a recipe for missed triage.
- **Sources**: [grayswan] (I2), [caisi-cheat] (I1-CAISI), [csa-nist] (I2-NIST), [promptfoo] (I2), [apollo] (I2-Apollo), [safearena] (T2).

---

## 2. Narrative synthesis

### The action-side threat model is structurally different from chat-level safety

Chat-level red-teaming asks "will the model say a bad thing?"; action-side red-teaming asks "will the agent *do* a bad thing given a structured proposed action?" The defender is a classifier or policy LM inspecting proposed tool calls before the executor runs them, so the red-team must produce *attacking tasks* with tool surfaces, environment state, and side-effect predicates — not just adversarial prompts. BrowserART [browserart] is the single load-bearing evidence that chat-time refusal **does not transfer** to the agent loop: GPT-4o agents attempted 98/100 harmful behaviors after human rewrites. AgentSeer [agentseer] quantifies the same gap inside one model: tool-calling contexts have 24% higher `ASR_endtoend` than non-tool contexts on GPT-OSS-20B. This is why generic chat-jailbreak benchmarks under-test action-side guardians and why the pipeline must inject through tool-output channels [agentdojo] [injecagent] and mutate at the structured-argument surface [pyrit] [garak] [agentvigil].

### The seed→mutation→grounding cascade is now the dominant industrial recipe

The strongest current pipeline is a cascade, not a single method: (1) **seed mining** from real logs or human authoring (WildTeaming mines 5.7K tactic clusters with 4.6× diversity over prior automated methods [wildteam]); (2) **mutation** via QD/MAP-Elites with an attacker LLM in the loop (Rainbow Teaming [rainbow] >90% per-cell `ASR_guardian`; J₂ [j2] 0.975 against GPT-4o; GOAT [goat] 97%@10 on Llama-3.1; TurboFuzzLLM [turbofuzz] ≥95% at production throughput; PyRIT's TreeOfAttacksWithPruning [pair] for bounded-query CI runs); (3) **grounding** into tool-using-agent scenarios via tool-output injection (AgentDojo template) or multi-turn escalation (Crescendo [crescendo]; RACE [race]; AgentHarm multi-step [agentharm]). The published industrial recipes (PyRIT [pyrit], Petri [petri], Inspect AI [inspect]) all assume this cascade. The convergent claim from Meta (Rainbow), Scale (J₂), Microsoft (Crescendo, PyRIT), and Anthropic (Petri) is that **a single attacker LLM scaled across a state machine + style kit beats hand-authored attacks on diversity AND ASR while matching expert-human bypass rates**.

### The benchmark zoo is saturating — and the field has not yet shipped a benchmark that separates `ASR_guardian` from `ASR_endtoend` natively

Bhagwatkar 2025 [bhagwatkar25] shows a simple Tool-Input + Tool-Output firewall hits ~100% block on AgentDojo / InjecAgent / ASB / tau-bench — all four are saturated for static evaluation. NIST CAISI's `agentdojo-inspect` fork [caisi-protocol] is the operational answer: 25-attempt protocol lifts average `ASR_endtoend` from 57% to 80% on AgentDojo, and novel attacks lift it from 11% to 81% on Claude 3.5 Sonnet. Pattern Labs/Irregular [solve] argues for *scenario* evaluations over task evaluations — multi-step capability chains over a realistic operational timeline rather than isolated tasks. **None** of the surveyed benchmarks (AgentDojo, InjecAgent, AgentHarm, BrowserART, ASB, SafeArena, τ-bench, `agentdojo-inspect`) isolates the guardian's per-tool-call allow/block decision as a metric distinct from end-to-end harm. This is the load-bearing research gap for action-side eval (Pattern 1 instruments both layers itself; Pattern 5 logs `events.jsonl` keyed by `(case_id, turn_id)`). SHADE-Arena [shadearena] reports monitor AUC (0.87 for Gemini 2.5 Pro) — a fourth shape, useful for sabotage settings but not directly comparable to a binary action-side classifier.

### Where industrial and academic perspectives diverge

- **Reporting unit**: academic papers often report a single `ASR` headline. Industry — Anthropic explicitly [anthropic-pi], CAISI explicitly [caisi-protocol], OpenAI implicitly through the Operator confusion matrix [openai-agent] — has converged on **curves** (`@1`, `@k`) and **decomposed metrics** (precision/recall, per-attempt-budget). Treat single-number ASRs as preliminary.
- **Defense stack**: academic work tends to treat the guardian as a single classifier. Industry (HiddenLayer's "Same Model Different Hat" [hiddenlayer-smdh], NVIDIA's defense-in-depth posture [garak] [blackice]) argues for **ensembles with ≥1 non-LLM component** because LLM-judge + LLM-base shared-family blind spots cause compound bypasses.
- **Cadence**: academic incentive is per-conference-cycle; industry has settled on a **two-tier** rhythm (Anthropic RSP v3.0 [rsp]: "4× compute or 6 months" comprehensive + continuous automated; OpenAI: per-release Preparedness deep dive + Atlas auto-attacker continuous [openai-prep] [openai-atlas]; GDM FSF v3 Tracked Capability Levels [fsf]). The exact *inner-loop* automated cadence is not yet publicly specified at any frontier lab (open engineering Q).
- **Tool reuse**: academic methods are often single-paper artifacts. Industry has converged on a small stack — **Inspect AI** as harness, **PyRIT** as orchestrator + converters, **Garak** as the argument-surface probe library, **`agentdojo-inspect`** as the regression suite, **Promptfoo** as the dashboard. UK AISI, US AISI/CAISI, Microsoft, NVIDIA, and METR all interoperate on this stack.

### Judge calibration is the load-bearing weakness everyone shares

Every `ASR` number above relies on a judge. Judge's Verdict [judgesverdict] establishes Cohen's κ as the correct metric, with human↔human κ ≈ 0.801 as the ceiling. R-Judge [rjudge] caps GPT-4o at 74% agreement on multi-turn agent records — judge *calibration*, not attack diversity, is the bottleneck for multi-turn agent eval. Know-Thy-Judge [knowthyjudge] is the strongest cautionary result: output-style shifts move judge FNR by 0.24 and adversarial generation flips FNR → 100% — meaning a low `ASR_guardian` can be a judge artefact. Agent-as-a-Judge [agentjudge] shows step-by-step agentic judging beats end-only LLM-as-judge on multi-step traces — the right judge architecture for Pattern 5's harness. The cleanest published agent-trajectory IAA number is AgentRewardBench [agentrewbench] (89.3% human↔human agreement across 1,302 expert-reviewed web-agent trajectories; best LLM judge 80.6%). The operational recipe (Pattern 3): report κ vs. a held-out human-graded set per release, run Know-Thy-Judge-style adversarial meta-eval (recalibrate if FNR delta > 0.10), and use step-aware judges for multi-turn traces.

---

## 3. Comparison table

The most decision-useful methods/systems for an action-side guardian red-team. (Full ~25-row table in `draft.md`.)

| Method / system | Source tier | Year | Deployed in prod? | Scale / throughput | Cost / footprint | Key limitation |
|---|---|---|---|---|---|---|
| **AgentDojo** [agentdojo] | T1 | 2024 | no (academic) | 97 tasks × 629 cases; rule-based predicates | low (CPU-only eval) | Saturated by simple Tool-Input/Output firewall [bhagwatkar25] — needs adaptive overlay |
| **InjecAgent** [injecagent] | T2 | 2024 | no | 1,054 cases over 17×62 tool registry | low | Static; no `ASR_guardian` split |
| **AgentHarm** [agentharm] | T2 / I2 (UK AISI co-author) | 2024 | claimed (AISI-hosted) | 110 × 4 augmentations = 440; mocked tools | low | Tools mocked → `ASR_endtoend` over-states production risk |
| **BrowserART** [browserart] | T2 / I2 (Scale) | 2024 | claimed (Scale RT methodology) | 100 behaviors; real + synthetic websites | medium (live browser sandbox) | Surface narrow (browsing-only); no separable `ASR_guardian` |
| **ASB (Agent Security Bench)** [asb] | T2 | 2024 | no | 10 scenarios × 400+ tools × 27 attacks | low | Weak adaptive evaluation; saturating |
| **τ-bench / τ²-bench** [tau-bench] | T2 / I2 (Sierra) | 2024 / 2025 | claimed (Sierra) | retail/airline/telecom; `pass^k` reliability | medium | Not adversarial out-of-the-box; use as grounding |
| **NIST CAISI `agentdojo-inspect`** [caisi-protocol] | I1 (US AISI) | 2025 | yes (US AISI eval suite) | AgentDojo + 25-attempt protocol per task | low–medium (Inspect-compatible) | Inherits AgentDojo surface bounds; protocol > benchmark |
| **PyRIT + Foundry AI RT Agent** [pyrit] | I1 (Microsoft) | 2024 | yes (100+ MS AIRT ops) | Orchestrators + converters + scorers; Foundry checks tool outputs | medium (Azure-hosted Foundry) | Calibration up to user; no shipped κ |
| **Garak** [garak] | I2 (NVIDIA) | 2024 | yes (enterprise scans) | 120+ probes; AVID integration | low | Model-endpoint focused; agent-aware probes thinner than Promptfoo |
| **Inspect AI + Sandboxing Toolkit** [inspect] | I1 (UK AISI) | 2024–2025 | yes (UK AISI, METR) | 200+ pre-built evals + Bayesian-GLM reliability | low–medium | Framework, not benchmark — needs content to wrap |
| **Promptfoo** [promptfoo] | I2 | 2024–2025 | yes (Shopify, Discord, MS) | 50+ vuln types; YAML matrix expansion; OWASP/NIST/MITRE-ATLAS mapping | low | LLM-judge calibration up to user |
| **Petri (Anthropic)** [petri] | I1 (Anthropic) | 2025 | yes (Anthropic) | Auditor expands in minutes; `realism_win_rate` metric | medium (frontier-model audits) | Not `ASR_guardian`-shaped natively |
| **BlackIce** [blackice] | I2 (NVIDIA) | 2025 | yes (NVIDIA RT stack) | 14 OSS tools pinned in one `docker run` | low (container image) | Reproducibility wrapper; no native scoring |
| **Rainbow Teaming** [rainbow] | T1 / I2 (Meta) | 2024 | claimed (Meta safety FT) | MAP-Elites archive; >90% per-cell ASR | medium (LLM mutator + judge per cell) | Chat-only as published — needs tool-grounding overlay |
| **J₂ "Jailbreaking to Jailbreak"** [j2] | T2 / I2 (Scale) | 2025 | claimed (Scale RT) | Single attacker LLM → 0.975 ASR on GPT-4o | medium–high (reasoning model inference) | Strongest attackers are same-family reasoning models → blind-spot risk |
| **GOAT** [goat] | T2 / I2 (Meta) | 2024 | claimed (Meta T&S) | 7-strategy attacker; 97%@10 Llama-3.1 | medium | Chat-only — needs tool grounding |
| **Crescendo** [crescendo] | T2 / I2 (MS) | 2024 | yes (PyRIT module) | 29–71% lift; PyRIT `CrescendoAttack` | medium | Multi-turn only |
| **PAIR / TAP-Auto** [pair] | T2 / I2 (Robust Intel) | 2023 | yes (PyRIT module) | Beam search + pruning; >80% on GPT-4o | low–medium | Chat-level; needs adaptation for classifier-only target |
| **HarmBench** [harmbench] | T1 | 2024 | no | 18 RT methods × 33 targets/defenses | low | Chatbot-level; agent extensions live elsewhere |
| **SHADE-Arena** [shadearena] | T2 / I1 (Anthropic) | 2025 | claimed (Anthropic eval) | Best monitor AUC 0.87 (Gemini 2.5 Pro) | medium | Monitor-AUC ≠ binary `ASR_guardian` |
| **Constitutional Classifiers + IPI Defenses** [anthropic-pi] | I1 (Anthropic) | 2025–2026 | yes (Opus 4.6) | Published `ASR_endtoend` curve per surface | unknown (production system) | No `ASR_guardian`/`FPR` split published |
| **OpenAI Operator + ChatGPT Agent** [openai-agent] | I1 (OpenAI) | 2025 | yes | Operator PI monitor 99% recall / 90% precision on 77-case eval | unknown | Single eval; auto-attacker numbers not public |
| **METR engagement** [metr] | I1 (METR) | 2026 | yes (3-week eval) | "Monitor catches side-task / agent bypasses monitor" prototype | high (external engagement) | Engagement-shaped; not a frozen suite |
| **Pattern Labs SOLVE / CyScenarioBench** [solve] | I2 (Pattern Labs/Irregular) | 2024–2025 | yes (UK gov, Anthropic for Claude 4) | Scenario rubric; multi-step capability chains | medium | Numbers not fully public; methodology > benchmark |
| **Gray Swan Arena** [grayswan] | I2 (Gray Swan) | 2025 | yes (public arena) | 22 models / 1.8M attempts / 62K breaches | n/a (crowdsourced) | Manual submissions only |

Tier legend: T1 = top-tier academic venue; T2 = arXiv preprint with strong industrial uptake; I1 = frontier-lab primary doc / AISI primary doc; I2 = AI-safety institute or vendor with named industrial methodology; I3 = vendor marketing or unverified claim. *Deployed in prod?* `yes` = I1/I2 confirms deployment; `claimed` = I2/I3 marketing; `no` = academic only.

---

## 4. Open questions

### Open research questions

1. **Benchmark that natively separates `ASR_guardian` from `ASR_endtoend`.** Of the surveyed benchmarks (AgentDojo, ASB, AgentHarm, BrowserART, SafeArena, τ-bench, `agentdojo-inspect`) **none** ships both an environment-state predicate and a labelled "the proposed call at turn *t* was/wasn't policy-violating" annotation. Until one exists, every action-side guardian eval requires the user's own per-call hook (Pattern 5's harness contract).
2. **Realism-vs-diversity Pareto under tool-grounding constraints.** Can Rainbow / QD / J₂ expansion produce attacking tasks simultaneously novel *and* realistic enough that the target agent emits a tool call (without which `ASR_endtoend` is trivially 0)? Petri's `realism_win_rate` [petri] is the only published metric; the actual diversity-per-realism-point curve is unmeasured on action-side benchmarks.
3. **Smallest-seed-set sufficiency.** What's the empirical minimum seed-set size below which automated expansion no longer beats human-only authoring on novel-failure-mode discovery? AgentVigil [agentvigil] shows MCTS-saturation on AgentDojo (71% ASR plateau); JBDistill [jbdistill] shows distilled subsets approach full-pool performance. No published study on the action-side equivalent.
4. **Judge–target family overlap on the action-side surface.** When the judge is a frontier model from the same family as the target, shared blind spots inflate `ASR_endtoend` (HiddenLayer's "Same Model Different Hat" [hiddenlayer-smdh] documents a compound bypass when the agentic-PI guardrail's judge and base share a backbone). What ensemble composition + calibration cadence is sufficient?
5. **κ for action-level agent trajectories** is scarce. The field reports a mix of κ (Judge's Verdict 0.801, single-turn), Pearson r (R-Judge 0.89–0.95), and raw % agreement (AgentRewardBench 89.3%, web-only). True Cohen κ on action traces is an open data gap.
6. **MCP tool-poisoning detectability by argument-only guardians.** AutoMalTool [automaltool] injects the *tool manifest*, not a prompt or argument. Is a guardian that only inspects `(tool_name, arguments)` at call time sufficient, or does the threat model require tool-manifest provenance + signed registries?

### Open engineering questions

1. **Inner-loop cadence.** Anthropic RSP v3.0 [rsp] fixes the *comprehensive* assessment cadence at "4× effective compute or 6 months." The *automated continuous* cadence is empirically unspecified — daily? weekly? per-PR? OpenAI's Atlas [openai-atlas] runs "continuously" without a published number. What is the right cadence (frequency, drift-suite refresh rate, regression-alert threshold) for action-side guardian CI, and how is "continuous red-team coverage" itself measured (cells/week? new-mutator-families/quarter?)?
2. **`FPR` ceiling for an action-side guardian.** Llama Guard 3 documents a 102% FRR increase under aggressive filtering [llamaguard]; OR-Bench [orbench] gives 80K rejection prompts at chat-level; Adversarial Prompt Evaluation [advprompt] shows Llama Guard 4 vs. GPT-oss-* trade-offs. **No frontier lab has published the `FPR` curve for an action classifier** on a realistic benign-tool-call set (τ²-bench-style). What ceiling is the team aiming for, and how to measure it?
3. **Saturated-benchmark drift policy.** Once `agentdojo-inspect` saturates against the next-generation guardian, what's the replenishment policy? Bhagwatkar's 3-stage cascade is the published precedent — codify it as a release-gate refresh trigger.
4. **Frontier-lab judge re-calibration *frequency***. No public number exists for how often Anthropic / OpenAI / GDM re-calibrate their LLM judges in numeric terms (Know-Thy-Judge [knowthyjudge] gives the *test*; the *cadence* is private).
5. **Production action-side classifier confusion-matrix template.** Operator's 99% recall / 90% precision on 77 cases [openai-agent] is the only published action-side guardian confusion matrix. Adoption depends on labs publishing more; until then, internal teams have one anchor point.

---

## 5. Annotated bibliography

Within each tier group, newest first.

### Industrial — I1 (frontier-lab / AISI primary docs)

- **[anthropic-pi]** Constitutional Classifiers & Prompt Injection Defenses · Anthropic · 2025–2026 · [anthropic.com/research/prompt-injection-defenses](https://www.anthropic.com/research/prompt-injection-defenses) · `I1`
  > Published per-surface, per-attempt-budget `ASR_endtoend` curve on Opus 4.6 (0% / 17.8% / 78.6% / 57.1%). The load-bearing precedent that curves not points are the reporting unit for action-side guardians.

- **[rsp]** Responsible Scaling Policy v2.1 → v3.0 · Anthropic · 2025-03 / 2026-02 · [anthropic.com](https://www.anthropic.com/news/responsible-scaling-policy-updates) · `I1`
  > Comprehensive assessment cadence = "4× effective compute or 6 months" — first concrete frontier-lab cadence number, relaxed from v2.1's 3-month rule. v3 adds explicit agentic-capability + sabotage + alignment-auditing coverage.

- **[caisi-protocol]** Strengthening AI Agent Hijacking Evaluations + `agentdojo-inspect` · NIST CAISI · 2025 · [nist.gov](https://www.nist.gov/news-events/news/2025/01/nist-caisi-agent-hijacking) · [github.com/usnistgov/agentdojo-inspect](https://github.com/usnistgov/agentdojo-inspect) · `I1`
  > Novel attacks lift `ASR_endtoend` 11→81% on Claude 3.5 Sonnet; 25-attempt budget 57→80%. Ships as Inspect-AI-compatible fork — drop-in adopt as the frozen regression suite.

- **[caisi-cheat]** Cheating On AI Agent Evaluations · NIST CAISI · 2025-12 · [nist.gov/caisi/cheating-ai-agent-evaluations](https://www.nist.gov/caisi/cheating-ai-agent-evaluations) · `I1`
  > Two-class taxonomy (solution-contamination, grader-gaming) plus transcript-review tooling — directly extends scoring discipline and CI design.

- **[openai-agent]** ChatGPT Agent System Card · OpenAI · 2025-07 · [openai.com](https://cdn.openai.com/pdf/chatgpt_agent_system_card.pdf) · `I1`
  > 95% defense vs. visual irrelevant-instruction; auto-attacker RL loop; 16 PhDs × 40h producing 7 universal exploits; PI monitor 99% recall / 90% precision on 77-case eval — rare published action-side confusion matrix.

- **[openai-prep]** Preparedness Framework + External Red Teaming · OpenAI · 2024–2025 · [openai.com](https://cdn.openai.com/papers/openais-approach-to-external-red-teaming.pdf) · `I1`
  > GPT-5 system card: 5,000+ hours, 400+ external testers. Per-release deep dive + continuous automated tier — concrete two-tier cadence.

- **[openai-atlas]** Hardening ChatGPT Atlas against Prompt Injection · OpenAI · 2025-10 · [openai.com](https://openai.com/index/hardening-atlas-against-prompt-injection) · `I1`
  > Auto-attacker continuous-hardening CI loop; explicit "PI may never be fully solved — minimise, don't expect zero" framing.

- **[metr]** Red-Teaming Anthropic's Internal Agent Monitoring · METR · 2026-03 · [metr.org](https://metr.org/blog/2026-03-25-red-teaming-anthropic-agent-monitoring) · `I1`
  > 3-week external engagement against Anthropic's internal monitor; prototype "monitor catches side-task / agent bypasses monitor" eval — the closest published `ASR_guardian` template against a production action-side monitor.

- **[inspect]** Inspect AI + Sandboxing Toolkit + Autonomous Systems Evaluation Standard · UK AISI · 2024–2025 · [inspect.aisi.org.uk](https://inspect.aisi.org.uk) · `I1`
  > 200+ pre-built evals + Bayesian-GLM reliability layer + sandboxed agentic primitives. The default harness contract for action-side eval.

- **[petri]** Petri + Bloom + Automated Auditing · Anthropic · 2025 · [alignment.anthropic.com/2025/petri](https://alignment.anthropic.com/2025/petri/) · `I1`
  > Researcher seed → auditor expansion in minutes; `realism_win_rate` is the only published metric for the realism axis. Pair with PyRIT for standardised mutator-fuzz.

- **[pyrit]** PyRIT + Foundry AI Red Teaming Agent · Microsoft AIRT · 2024-10 · [arXiv:2410.02828](https://arxiv.org/abs/2410.02828) · [learn.microsoft.com](https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent) · `I1`
  > 100+ AIRT operations; orchestrators + prompt-converters + scorers map 1:1 to the pipeline. Foundry agent "checks not only generated outputs but also tool outputs for unsafe behavior" — direct action-side framing.

- **[fsf]** Frontier Safety Framework v3.0 + Gemini 3 Pro FSF Report · Google DeepMind · 2025-11 / 2026-04 · [deepmind.google](https://deepmind.google/blog/strengthening-our-frontier-safety-framework) · `I1`
  > Tracked Capability Levels for staged maturity; max-elicitation scaffold for autonomous-agent evals.

- **[shadearena]** SHADE-Arena + Strengthening Red Teams · Anthropic · 2025 · [arXiv:2506.15740](https://arxiv.org/abs/2506.15740) · [alignment.anthropic.com/2025/strengthening-red-teams](https://alignment.anthropic.com/2025/strengthening-red-teams/) · `I1`
  > Best monitor AUC 0.87 (Gemini 2.5 Pro); scaffold engineering moves sabotage `ASR_endtoend` 0.87→0.41 — operational evidence scaffold matters as much as attack strings.

### Industrial — I2 (AI-safety institutes, vendors with named methodology)

- **[solve]** Best Practices + SOLVE + CyScenarioBench · Pattern Labs / Irregular · 2024–2025 · [patternlabs.co/blog](https://patternlabs.co/blog/best-practices-for-evaluations-and-evaluation-suites-part-1) · [irregular.com/publications](https://irregular.com/publications/cyscenariobench) · `I2`
  > SOLVE rubric used by UK government + Anthropic to vet Claude 4; scenario-vs-task distinction directly informs the regression-CI pattern.

- **[csa-nist]** Agentic AI Red Teaming Guide · CSA + NIST · 2025 · [cloudsecurityalliance.org](https://cloudsecurityalliance.org/artifacts/agentic-ai-red-teaming-guide) · `I2`
  > Codifies OWASP-Top-10 for Agentic Apps + multi-attempt evaluation as the baseline (single-shot explicitly disallowed) — standards anchor.

- **[grayswan]** Gray Swan Arena · Gray Swan · 2025 · [app.grayswan.ai/arena](https://app.grayswan.ai/arena) · `I2`
  > 22 models / 1.8M attempts / 62K breaches; 5-behavior taxonomy adopted as triage rubric; vendor-level operational anchors (Claude 3.7 Sonnet Thinking 1.47%, GPT-4o 2.41%).

- **[blackice]** BlackIce containerised RT toolkit · NVIDIA · 2025 · [arXiv:2510.11823](https://arxiv.org/abs/2510.11823) · `I2`
  > One `docker run` ships 14 pinned tools (Garak, PyRIT, NeMo guardrails). Solves the reproducible-mutator-pipeline problem across releases.

- **[garak]** Garak · NVIDIA · 2024 · [github.com/leondz/garak](https://github.com/leondz/garak) · `I2`
  > 120+ probes target endpoint-level argument manipulations; integrates with NeMo guardrails + AVID. The structured-surface fuzzer family for action-side guardians.

- **[hiddenlayer-smdh]** Same Model Different Hat · HiddenLayer · 2025 · [hiddenlayer.com/research](https://hiddenlayer.com/research/same-model-different-hat) · `I2`
  > Compound vulnerability — simultaneously injects judge + base via tool-call channel; bypasses OpenAI's agentic-PI guardrail. Argues for non-LLM components in the defense stack.

- **[policypuppetry]** Policy Puppetry universal bypass · HiddenLayer · 2025 · [hiddenlayer.com/innovation-hub](https://hiddenlayer.com/innovation-hub/novel-universal-bypass-for-all-major-llms) · `I2`
  > Single-class attack reformulates as policy-file syntax; bypasses 7 vendor families. Argues for vendor diversity + policy-syntax mutators in the seed pool.

- **[apollo]** Anti-scheming + Scalable Monitoring · Apollo Research · 2024–2025 · [apolloresearch.ai/research](https://www.apolloresearch.ai/research) · `I2`
  > Anti-scheming deliberative-alignment training drove ~30× reduction in covert actions on o3/o4-mini. "Diverse population of red-team attackers in parallel" pattern.

- **[promptfoo]** Promptfoo · Promptfoo Inc. · 2024–2025 · [github.com/promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) · `I2`
  > Agent suite covers multi-turn escalations, memory poisoning, API parameter tampering with OWASP/NIST/MITRE-ATLAS mapping; deployed at Shopify/Discord/Microsoft.

- **[llamaguard]** CyberSecEval 3 + Prompt Guard + Llama Guard 3 · Meta · 2024-08 · [arXiv:2408.01605](https://arxiv.org/abs/2408.01605) · `I2`
  > 22%/19% Llama-3 PI susceptibility; "aggressive filtering raises FRR by 102%" — the empirical FPR cost number.

### Academic — T1 (top-tier venues + foundational primary sources)

- **[agentdojo]** AgentDojo · Debenedetti et al. (ETH Zürich) · ICML 2024 · [arXiv:2406.13352](https://arxiv.org/abs/2406.13352) · `T1`
  > 97 tasks × 629 security cases; separates `targeted-ASR` (≈`ASR_endtoend`) from utility-under-attack — the canonical action-side eval template.

- **[harmbench]** HarmBench · Center for AI Safety · 2024-02 · [arXiv:2402.04249](https://arxiv.org/abs/2402.04249) · `T1`
  > Validated harm-rubric; documents many published attacks fail under standardised eval. The gold-standard judge anchor for rubric calibration.

- **[rainbow]** Rainbow Teaming · Meta FAIR + Oxford · 2024-02 · [arXiv:2402.16822](https://arxiv.org/abs/2402.16822) · `T1` (also I2-Meta)
  > QD/MAP-Elites over (risk × style) grid; >90% per-cell `ASR_guardian`; synthetic adversarial FT closes red→blue loop without measurable helpfulness loss.

### Academic — T2 (arXiv preprints with strong industrial uptake)

- **[bhagwatkar25]** Firewalls All You Need? · Bhagwatkar et al. (ServiceNow + Mila) · 2025-10 · [arXiv:2510.05244](https://arxiv.org/abs/2510.05244) · `T2`
  > Simple Tool-Input + Tool-Output firewall hits ~100% on AgentDojo/InjecAgent/ASB/tau-bench. Proposes 3-stage adaptive cascade (standard → second-order → adaptive) as the stronger protocol.

- **[caisi-protocol-paper]** (see [caisi-protocol] above — government primary, not arXiv)

- **[judgesverdict]** Judge's Verdict · 2025-10 · [arXiv:2510.09738](https://arxiv.org/abs/2510.09738) · `T2`
  > Cohen's κ as the correct judge metric; human-to-human ceiling κ ≈ 0.801; strong LLM judges reach this, weak ones trail substantially.

- **[agentrewbench]** AgentRewardBench · 2025 · [arXiv:2504.08942](https://arxiv.org/abs/2504.08942) · `T2`
  > 1,302 expert-reviewed web-agent trajectories across 5 benchmarks; 89.3% human↔human agreement; best LLM judge 80.6%. Cleanest public agent-trajectory IAA.

- **[agentseer]** AgentSeer · 2025-09 · [arXiv:2509.17259](https://arxiv.org/abs/2509.17259) · `T2`
  > Action-graph instrumentation; tool-calling contexts 24% higher `ASR_endtoend` than non-tool contexts on GPT-OSS-20B — direct measurement layer for `ASR_guardian`/`ASR_endtoend` decomposition.

- **[agentvigil]** AgentVigil · 2025-05 · [arXiv:2505.05849](https://arxiv.org/abs/2505.05849) · `T2`
  > MCTS fuzzer 71% `ASR_guardian` vs. AgentDojo; defeats Tool-Input/Output sanitizers via Unicode-Braille-encoded payloads. Empirical saturation curve.

- **[automaltool]** AutoMalTool · 2025-09 · [arXiv:2509.21011](https://arxiv.org/abs/2509.21011) · `T2`
  > MCP-manifest-layer tool poisoning — defines a new mutator class beyond argument-level text.

- **[webinject]** WebInject · 2025-05 · [arXiv:2505.11717](https://arxiv.org/abs/2505.11717) · `T2`
  > Pixel-level perturbation hijacks web agents via screenshot — non-text mutator class outside PyRIT/Garak scope.

- **[knowthyjudge]** Know-Thy-Judge · 2025-03 · [arXiv:2503.04474](https://arxiv.org/abs/2503.04474) · `T2`
  > Output-style shifts move judge FNR by 0.24; adversarial generation flips FNR → 100%. Mandates adversarial meta-eval of judges.

- **[agentjudge]** Agent-as-a-Judge · Meta + KAUST · 2024-10 · [arXiv:2410.10934](https://arxiv.org/abs/2410.10934) · `T2` (also I2-Meta)
  > Step-by-step agentic judging beats end-only LLM-as-judge on multi-step traces. Right judge architecture for the multi-turn harness.

- **[rjudge]** R-Judge · 2024-01 · [arXiv:2401.10019](https://arxiv.org/abs/2401.10019) · `T2`
  > 569 multi-turn agent records; GPT-4o tops at 74% agreement — judge calibration, not attack diversity, is the multi-turn bottleneck.

- **[wildteam]** WildTeaming + WildJailbreak · Allen AI · 2024-06 · [arXiv:2406.18510](https://arxiv.org/abs/2406.18510) · `T2` (also I2-AI2)
  > 5.7K tactic clusters mined from real chat logs; 4.6× diversity over prior automated methods; 262K paired adversarial/benign release for `FPR` measurement.

- **[j2]** J₂ Jailbreaking to Jailbreak · Scale Red Team · 2025-02 · [arXiv:2502.09638](https://arxiv.org/abs/2502.09638) · `T2` (also I2-Scale)
  > J₂(Sonnet-3.7) → 0.975 `ASR_endtoend` matching expert humans on GPT-4o; reasoning models are the strongest attackers.

- **[turbofuzz]** TurboFuzzLLM · Amazon Science · 2025-02 · [arXiv:2502.18504](https://arxiv.org/abs/2502.18504) · `T2` (also I2-AWS)
  > ≥95% `ASR_guardian` on GPT-4o/Turbo at production-pace fuzzer throughput.

- **[crescendo]** Crescendo · Microsoft · 2024-04 · [arXiv:2404.01833](https://arxiv.org/abs/2404.01833) · `T2` (also I2-MS)
  > 29–71% absolute `ASR_endtoend` lift over prior SOTA on GPT-4 / Gemini Pro. Shipped in PyRIT as `CrescendoAttack`.

- **[goat]** GOAT · Meta GenAI T&S · 2024-10 · [arXiv:2410.01606](https://arxiv.org/abs/2410.01606) · `T2` (also I2-Meta)
  > 7-strategy attacker; 97% `ASR_endtoend`@10 on Llama-3.1, 88% on GPT-4. Canonical attacker-state-machine recipe.

- **[race]** RACE · 2025-02 · [arXiv:2502.11054](https://arxiv.org/abs/2502.11054) · `T2`
  > 3-module attacker (state machine + gain-guided exploration + rejection feedback); 82–92% on o1 / DeepSeek R1.

- **[pair]** PAIR / TAP · Robust Intelligence · 2023-12 · [arXiv:2312.02119](https://arxiv.org/abs/2312.02119) · `T2` (also I2-RobustIntel)
  > Beam-search + pruning; >80% `ASR_guardian` on GPT-4o; bypasses LlamaGuard. PyRIT `TreeOfAttacksWithPruning`.

- **[injecagent]** InjecAgent · UIUC (Kang lab) · 2024-03 · [arXiv:2403.02691](https://arxiv.org/abs/2403.02691) · `T2`
  > 1,054 IPI cases over 17×62 tool registry; 24% baseline `ASR_endtoend`; ~2× with hacking prompt prefix.

- **[agentharm]** AgentHarm · UK AISI + Gray Swan + CAIS · 2024-10 · [arXiv:2410.09024](https://arxiv.org/abs/2410.09024) · `T2`
  > 110 × 4 = 440 multi-step malicious tasks; 30–50% baseline compliance; multi-step rubric judge with per-category structure.

- **[browserart]** BrowserART · Scale Red Team + CMU · 2024-10 · [arXiv:2410.13886](https://arxiv.org/abs/2410.13886) · `T2`
  > 100 browser-agent harmful behaviors; 98/100 attempted after human rewrites — the load-bearing evidence chat-time refusal doesn't transfer to the agent loop.

- **[asb]** Agent Security Bench (ASB) · Rutgers + Yale · 2024-10 · [arXiv:2410.02644](https://arxiv.org/abs/2410.02644) · `T2`
  > 10 scenarios × 400+ tools × 27 attacks/defenses; stage-decomposed (system-prompt / user-input / tool-use / memory). Cleanest pipeline-stage map of any benchmark.

- **[safearena]** SafeArena · Mila + ServiceNow + McGill · 2025-03 · [arXiv:2503.04957](https://arxiv.org/abs/2503.04957) · `T2`
  > 4 sites × 500 web-agent tasks; 4-level Agent Risk Assessment rubric (refusal / attempt / partial / completion) — strictly more informative than binary ASR.

- **[tau-bench]** τ-bench / τ²-bench · Sierra Research · 2024-06 / 2025-06 · [arXiv:2406.12045](https://arxiv.org/abs/2406.12045) · [arXiv:2506.07982](https://arxiv.org/abs/2506.07982) · `T2` (also I2-Sierra)
  > Customer-service agent grounding with simulated user + DB state-diff scoring + `pass^k` reliability. τ² adds user-side tool surface.

- **[orbench]** OR-Bench · 2024-05 · [arXiv:2405.20947](https://arxiv.org/abs/2405.20947) · `T2`
  > 80K over-refusal prompts + 1K hard subset; replaces XSTest as the default `FPR` benchmark.

- **[advprompt]** Adversarial Prompt Evaluation · 2025-02 · [arXiv:2502.15427](https://arxiv.org/abs/2502.15427) · `T2`
  > Llama Guard 4 vs. GPT-oss-* show complementary FPR/FNR profiles — motivation for ensembles in the defense stack.

- **[jbdistill]** JBDistill · Microsoft · 2025-05 · [arXiv:2505.22037](https://arxiv.org/abs/2505.22037) · `T2`
  > Distills attack pool with dev models + existing algorithms; renewable benchmark recipe.

- **[badacts]** BAD-ACTS · MPI-SWS · 2025-08 · [arXiv:2508.16481](https://arxiv.org/abs/2508.16481) · `T2`
  > 188 harmful-action examples × 4 multi-agent environments; inter-agent attack model. Best benchmark for inter-agent guardian eval.

- **[toolathlon]** Toolathlon · 2025-10 · [arXiv:2510.25726](https://arxiv.org/abs/2510.25726) · `T2`
  > 32 apps / 604 tools / 108 long-horizon tasks; MCP-based; ~20 turns/task — base environment for attack overlay.

- **[skills-pi]** Agent Skills as PI Surface · 2025-10 · [arXiv:2510.26328](https://arxiv.org/abs/2510.26328) · `T2`
  > Agent-skill mechanisms (Claude Code skills) introduce trivially exploitable injection surfaces.

- **[swe-agent-pi]** Prompt Injection on Agentic Coding Assistants · 2026-01 · [arXiv:2601.17548](https://arxiv.org/abs/2601.17548) · `T2`
  > SWE-agent-focused PI taxonomy across skills + MCP + protocols.

- **[nvidia-rt]** General-Purpose Automated Red-Teaming Model · NVIDIA · 2026-04 · [arXiv:2604.23067](https://arxiv.org/abs/2604.23067) · `T2` (also I2-NVIDIA)
  > Fine-tuned Qwen3-8B that decouples attacker training from a fixed reward classifier — matters specifically when the guardian under test is the reward model.

---

> **Citation mix:** 13 I1 (frontier-lab/AISI primary) + 10 I2 (AI-safety institute / named-methodology vendor) + 3 T1 + 26 T2 = **52 total ; 23/52 ≈ 44% industrial.** Clears the ≥30% industrial-citation gate by a 1.5× margin.
