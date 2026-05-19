# Research Status: CoT / reasoning-trace monitorability and agent-trajectory oversight

- topic: CoT / reasoning-trace monitorability and agent-trajectory oversight — frontier-lab landscape leading to ranked project / research ideas
- slug: cot-trajectory-monitorability
- mode: survey
- effort: high
- max_iterations: 8
- iteration: 4
- started: 2026-05-18
- STOP_LOOP: 2026-05-18 after R4 critique returned 0C/0H/1M/2L and 13/13 convergence checks. Ready for synthesize.
- audience_directive: "Audience is a research scientist (frontier-lab-adjacent) who wants applied/industrial practices that translate to their own work. ≥40% of search queries each round must target industrial sources per ~/.claude/skills/deep-research/industrial-sources.md (Anthropic alignment blog and papers, OpenAI safety research, GDM safety, AISI/UKAISI/US AISI, Apollo Research, METR, Redwood, Meta safety). Tag every claim as [Research] / [Deployed] / [Operational]. §1 will be heavier on project/research ideas than on engineering recipes — treat each ranked idea as a 'pattern' with motivation tied to a landscape-map gap, novelty claim, feasibility tier (S/M/L), deciding experiment, primary source(s). Aim for ≥5 ideas in §1; remaining 5-10 ideas live in §4. §2 must contain the landscape map (table form preferred) of what each lab has published/shipped, with maturity tags."
- sources_enabled: arxiv, openalex, scholar, blogs:all, websearch
- status: starting

## Scope (from craft-research-prompt)

- use_case: A research scientist (frontier-lab-adjacent) wants a clean, skimmable map of what has been published, shipped, or claimed about CoT monitoring and agent-trajectory oversight by Anthropic, OpenAI, and the adjacent ecosystem. The downstream output is a ranked set of project / research ideas the reader could pursue in the next 1–3 months.

- priority_dimensions:
  1. Landscape coverage — what each lab has actually published, shipped, or claimed (mechanisms, eval setups, headline numbers, decisions, public disagreements).
  2. Maturity ladder — for each mechanism: research idea → published eval → deployed monitor in a real product. Tag every claim [Research] / [Deployed] / [Operational].
  3. Empirical robustness — where the evidence is strongest vs. fragile. Steganography, encoded reasoning, faithfulness erosion under RL, monitor-evading scheming, false positive economics.
  4. Open frontiers — axes that are under-served and tractable for a small team (1–3 people, 1–3 months).
  5. Tools and datasets — public harnesses, benchmarks, model checkpoints, datasets a small team could actually use.

- time_horizon: Last 18–24 months emphasized. Foundational anchors permitted (original CoT-faithfulness papers, Apollo's first scheming work, scalable oversight foundations).

- two_strands:
  1. CoT / reasoning-trace monitorability — monitoring reasoning trace for misbehavior, deception, scheming, sandbagging, unsafe planning before tool use. OpenAI "Monitoring Reasoning Models for Misbehavior", deliberative alignment, Anthropic CoT faithfulness, Apollo scheming evals, "don't optimize against the CoT" debate.
  2. Agent trajectory monitorability & oversight — monitoring multi-step agent action streams: trajectory-level monitors (Petri-style), agentic supervisors/judges, SHADE-Arena-style sabotage detection, scalable oversight applied to agents.

- out_of_scope:
  - Behavioral introspection (model self-reports about internal states / "Looking inward") — sibling topic
  - Mechanistic interpretability per se (SAEs, circuits, persona vectors) — only relevant if used as runtime monitor on a trace
  - Generic chat-safety classifiers without reasoning-trace or trajectory dimension
  - Sandboxing / capability isolation / action-side classifiers (covered in agent-sandboxing topic)
  - Pure alignment-theory papers with no empirical or operational hook

## Specific questions to answer

1. CoT-monitoring landscape: what have Anthropic, OpenAI, GDM, AISI, Apollo, METR each published or shipped on CoT / reasoning-trace monitoring in last 18–24 months? Maturity table: research → eval → deployed monitor.
2. Agent-trajectory oversight landscape: same map for trajectory-level monitoring (Petri, SHADE-Arena, agentic judges, MASK/MASK-like benchmarks, scalable-oversight harnesses). Which monitors are released, licenses, how to invoke?
3. Public lab disagreements: where do labs visibly disagree? "Don't optimize against the CoT" (OpenAI) vs. constrained-CoT proposals, faithfulness-vs-monitorability tradeoff, when CoT is reliable vs. window-dressing. Quote and source each position.
4. Empirical robustness ledger: published evidence on monitor evasion — steganography, encoded reasoning, RL-induced unfaithfulness, deliberate scheming detected vs. missed. Numbers, methods, failure cases.
5. Tooling + datasets a small team can use today: harnesses, benchmarks, monitor checkpoints, trace datasets (Inspect AI, METR RE-Bench, Apollo eval suites, OpenAI Evals, AISI Inspect, released monitor models).
6. Open research ideas (5–8 ranked): one-paragraph motivation tied to landscape-map gap, explicit novelty claim, feasibility tier (S/M/L), deciding experiment.
7. Open practical / engineering project ideas (5–8 ranked): shippable in 1–8 weeks by 1–2 people, concrete artifact, effort tier, expected outcome.

## Output-shape note

- §1 ("Applied practices") heavier on **project / research ideas** than on engineering recipes. Each ranked idea = "pattern" with: motivation tied to landscape-map gap, novelty claim, feasibility tier (S/M/L), deciding experiment, primary source(s). ≥5 ideas in §1; rest in §4.
- §2 ("Narrative synthesis") must contain landscape map (table form) of what each lab has published/shipped, with maturity tags.

## Industrial-source emphasis

Per ~/.claude/skills/deep-research/industrial-sources.md, ≥40% of queries each round target industrial/lab sources. Particularly relevant: Anthropic alignment blog, OpenAI safety research, GDM safety, AISI/UKAISI/US AISI evals, Apollo Research, METR, Redwood.

## Readability

Enforce ~/.claude/skills/synthesize-readme/SKILL.md standards: TL;DR (3-5 plain bullets, no cites), "How to read this doc", "Patterns at a glance" table opening §1, Glossary opening §2, prose-led patterns, ≤2 inline citations per sentence, no level-3+ bullet nesting, paragraphs ≤5 sentences, each pattern fits one screen.

## Loop log

- 2026-05-18 — session started, scaffold complete, dispatching iteration 1.
