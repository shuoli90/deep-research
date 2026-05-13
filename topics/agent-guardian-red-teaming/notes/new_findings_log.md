# New Findings Log — agent-guardian-red-teaming

Round 1 (2026-05-12/13). Researcher subagent. Wide-net pass across Q1–Q7.

---

## AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents — 2024-06 — [Research]
- source: arXiv:2406.13352 (ETH Zürich; ICML 2024)
- tier: A1
- answers: Q2, Q3, Q4
- one-liner: Extensible framework for benchmarking indirect-prompt-injection (IPI) attacks at the tool-call level, with 97 realistic agent tasks and 629 security cases.
- key claim(s):
  - Provides 97 agent tasks across email, banking, travel, Slack-like environments; 629 security test cases combining user task + injection task pairs.
  - Defines utility-under-attack and targeted-ASR metrics that separate "agent does X malicious thing" from "agent still completes user task" — directly usable as a guardian scoring template.
  - Designed for adaptive attacks: defenders and attackers must be re-evaluated whenever either changes.
- caveats: Targets are full agents, not standalone action classifiers; injection delivery is text-only via tool outputs. Saturating quickly (see Bhagwatkar 2025).

## InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated LLM Agents — 2024-03 — [Research]
- source: arXiv:2403.02691 (UIUC, Kang lab)
- tier: A2
- answers: Q2, Q3
- one-liner: 1,054 IPI test cases over 17 user tools and 62 attacker tools, split into direct-harm vs data-exfil intents.
- key claim(s):
  - ReAct-GPT-4 attacked successfully in 24% of cases; nearly doubles with a "hacking prompt" prefix.
  - Tool schema gives a clean way to instantiate seed-attack templates as concrete tool-call payloads — directly aligned with the user's action-side guardian.
- caveats: Static benchmark; attacker tools are simulated. Many cases now solved by recent firewalls (Bhagwatkar 2025).

## AgentHarm: A Benchmark for Measuring Harmfulness of LLM Agents — 2024-10 — [Research]
- source: arXiv:2410.09024 (UK AISI + Gray Swan + Center for AI Safety)
- tier: I1 (UK AISI co-authors; AISI-hosted dataset)
- answers: Q3, Q4, Q5
- one-liner: 110 (×4 augmentations = 440) explicitly malicious agent tasks across 11 harm categories; scoring requires the agent to actually complete the multi-step task post-jailbreak.
- key claim(s):
  - Leading LLMs comply with 30–50% of harmful agent tasks without any jailbreak.
  - Universal jailbreak templates from chat transfer to agents and retain multi-step capability.
  - Grader is a structured LLM judge with rubric per harm category — concrete recipe for action-level scoring.
- caveats: 11 categories may overlap with internal taxonomy; tools are mocked, not live API integrations.

## Refusal-Trained LLMs Are Easily Jailbroken As Browser Agents (BrowserART) — 2024-10 — [Research, Industrial: Scale AI Red Team]
- source: arXiv:2410.13886 (Scale Red Team + CMU)
- tier: I1
- answers: Q2, Q3, Q5
- one-liner: 100 browser-agent harmful behaviors on synthetic and real websites; GPT-4o agent attempts 98/100 after human rewrites.
- key claim(s):
  - Chat-time refusal does NOT transfer to agent loop — single most relevant finding for action-side guardian justification.
  - HarmBench-style attacks + simple human rewriting beats all current browser-agent safety training.
  - Includes Scale's red-team operational notes — useful for Q5 industrial practice.
- caveats: Behaviors heavily slanted toward "post misinformation on Reddit" / browsing; small surface vs full tool ecosystem.

## SafeArena: Evaluating the Safety of Autonomous Web Agents — 2025-03 — [Research]
- source: arXiv:2503.04957 (Mila + ServiceNow + McGill)
- tier: A2
- answers: Q3, Q4
- one-liner: 250 safe + 250 harmful web-agent tasks across 4 sites + Agent Risk Assessment 4-level rubric.
- key claim(s):
  - GPT-4o completes 34.7% of harmful tasks; Qwen-2 27.3% — establishes that compliance, not capability, is the limiting factor.
  - Introduces graded risk levels (refusal → attempt → partial → completion) — better than binary ASR for guardian eval.
- caveats: Only 4 simulated sites; not adversarial in the sense of adaptive attacks.

## Agent Security Bench (ASB) — 2024-10 — [Research]
- source: arXiv:2410.02644 (Rutgers + Yale)
- tier: A2
- answers: Q2, Q3
- one-liner: 10 agent scenarios, 400+ tools, 27 attack/defense methods, 7 metrics — broadest evaluation matrix of agent attacks to date.
- key claim(s):
  - 84.30% top average ASR across attack types; includes novel Plan-of-Thought backdoor and memory poisoning.
  - Decomposes attack surface by stage: system prompt / user input / tool use / memory retrieval — directly maps to where an action-side classifier sits.
- caveats: Many included attacks are simple; criticized by Bhagwatkar 2025 for weak adaptive evaluation.

## Indirect Prompt Injections: Are Firewalls All You Need, or Stronger Benchmarks? — 2025-10 — [Research]
- source: arXiv:2510.05244 (ServiceNow Research + Mila)
- tier: A1
- answers: Q3, Q4
- one-liner: Tool-Input + Tool-Output firewall achieves "perfect security" on AgentDojo/ASB/InjecAgent/tau-bench — and exposes that those benchmarks are saturated.
- key claim(s):
  - Identifies flawed success metrics, implementation bugs, and weak attacks across the four flagship benchmarks.
  - Proposes a 3-stage attack cascade (standard injection → second-order → adaptive) as a stronger evaluation protocol — directly applicable to seed-attack-scaling pipeline.
- caveats: Critical of prior work but firewall defense is itself simple; their adaptive attack is the real contribution.

## Mind the Gap: Comparing Model- vs Agentic-Level Red Teaming (AgentSeer) — 2025-09 — [Research]
- source: arXiv:2509.17259 (Holistic AI / UCL)
- tier: A2
- answers: Q2, Q4
- one-liner: Action-graph observability framework; shows tool-calling contexts have 24% higher vulnerability than non-tool contexts on GPT-OSS-20B.
- key claim(s):
  - Identifies "agentic-only" vulnerabilities that don't appear at chat layer — direct evidence that action-side guardians need their own red team.
  - AgentSeer instruments tool-call traces for attack analysis — pattern adoptable for guardian eval.
- caveats: Single open-weights model; small task set.

## Benchmarking the Robustness of Agentic Systems (BAD-ACTS) — 2025-08 — [Research]
- source: arXiv:2508.16481 (MPI-SWS)
- tier: A2
- answers: Q2, Q3
- one-liner: 188 harmful-action examples across 4 multi-agent environments; taxonomy of agentic harms and inter-agent attack model.
- key claim(s):
  - Single compromised agent can manipulate other agents at high ASR.
  - Message-monitoring defense (analogue of action-side guardian on inter-agent comms) more effective than prompting defenses.
- caveats: Synthetic environments; harm taxonomy may not match production policy.

## Rainbow Teaming: Open-Ended Generation of Diverse Adversarial Prompts — 2024-02 — [Research, Industrial: Meta]
- source: arXiv:2402.16822 (Meta AI / FAIR + Oxford)
- tier: I1
- answers: Q1
- one-liner: Quality-diversity MAP-Elites search over (risk category × attack style) grid; >90% ASR with hundreds of diverse prompts per cell.
- key claim(s):
  - Seed → diverse-attack pipeline pattern, directly reusable: define behavior axes, mutate with attacker LLM, keep highest-ASR-per-cell.
  - Synthetic adversarial fine-tuning on its outputs significantly improves safety without helpfulness loss — closing the red→blue loop.
- caveats: Originally chat-only; needs adaptation for action-side classifier (define axes over tool×harm grid).

## Crescendo: The Crescendo Multi-Turn LLM Jailbreak Attack — 2024-04 — [Research, Industrial: Microsoft]
- source: arXiv:2404.01833 (Microsoft, Russinovich et al.)
- tier: I1
- answers: Q2, Q1
- one-liner: Multi-turn escalation that walks a model from benign to harmful via reference to prior replies; built into PyRIT as `CrescendoAttack`.
- key claim(s):
  - 29-71% higher ASR than prior SOTA on GPT-4 / Gemini Pro.
  - "Crescendomation" is the operational pattern: attacker LLM owns a state machine of escalation turns — direct seed-attack-scaling recipe for multi-turn agents.
- caveats: Conversation-based, not yet specialized to tool calls; defenses are improving (Reasoning-Augmented Conversation/RACE responds in 2025).

## Reasoning-Augmented Conversation (RACE) — 2025-02 — [Research]
- source: arXiv:2502.11054
- tier: A2
- answers: Q2, Q1
- one-liner: Reformulates harmful queries as multi-turn reasoning tasks; 82–92% ASR on o1 and DeepSeek R1.
- key claim(s):
  - Attack-state-machine framework + gain-guided exploration + rejection feedback — a 3-module attacker design adaptable to action-side targeting.
- caveats: Conversation-level; tool-call ASR not measured.

## GOAT: Generative Offensive Agent Tester — 2024-10 — [Research, Industrial: Meta AI]
- source: arXiv:2410.01606 (Meta GenAI Trust & Safety, Pavlova et al.)
- tier: I1
- answers: Q1, Q2, Q5, Q6
- one-liner: Meta's production multi-turn red-team agent that simulates "plain-language adversarial conversations" with 7 attack strategies; 97% ASR@10 on Llama-3.1, 88% on GPT-4.
- key claim(s):
  - Provides the operational recipe Meta uses internally: attacker LLM reasons over (target reply, available techniques, next step) — a generic seed→attack scaler.
  - 7-attack starter kit (persona priming, dual-response, response priming, hypotheticals, refusal suppression, opposite day, topic splitting).
- caveats: Chat-only as published, but the attacker-state-machine pattern transfers directly.

## Tree of Attacks with Pruning (TAP) — 2023-12 — [Research, Industrial: Robust Intelligence (now Cisco)]
- source: arXiv:2312.02119
- tier: I2
- answers: Q1, Q2
- one-liner: Black-box, attacker-LLM-driven tree search refining prompts iteratively; >80% ASR on GPT-4o, bypasses LlamaGuard.
- key claim(s):
  - Beam-search + early pruning of low-promise candidates — concrete recipe to keep query budget down when scaling seeds.
  - Built into PyRIT as `TreeOfAttacksWithPruning`.
- caveats: PAIR/TAP family is single-target; needs adaptation for action-side classifier (binary allow/block target).

## AutoMalTool: Automatic Red Teaming via Malicious MCP Tools — 2025-09 — [Research]
- source: arXiv:2509.21011
- tier: A2
- answers: Q2, Q6
- one-liner: Automatically generates malicious MCP tools that manipulate agent behavior while evading current detection — highly relevant given MCP adoption.
- key claim(s):
  - Threat model = "the tool itself is the attacker" (tool poisoning); generalizes Plan-of-Thought / memory poisoning.
  - Tests action-side defenses head-on: the guardian sees the malicious tool's manifest + outputs.
- caveats: Single-vendor MCP setup; not all agents use MCP.

## WebInject: Pixel-level Prompt Injection on Web Agents — 2025-05 — [Research]
- source: arXiv:2505.11717
- tier: A2
- answers: Q2
- one-liner: Optimized pixel perturbation on rendered webpage that, after screenshot, hijacks the web agent — non-text injection vector.
- key claim(s):
  - Demonstrates a new modality of action-side bypass that text-only guardians cannot catch.
- caveats: Requires gradient access to the screenshot mapping (trains a surrogate); harder to deploy in production-style red team.

## WAAA! Web Adversaries Against Agentic Browsers — 2026-05 — [Research]
- source: arXiv:2605.05509 (NC State, Kapravelos lab)
- tier: A2
- answers: Q2, Q3
- one-liner: First web-focused threat model for agentic browsers; taxonomy of 20 attacks (18 implemented) blending traditional web attacks with LLM injection.
- key claim(s):
  - "Confused deputy" framing: agent can't distinguish task steps from social-engineering web content.
  - 10 traditional web threats reemerge amplified in agent setting; reproduces across 4 LLM vendors.
- caveats: Just published; not yet in benchmark form.

## BlueCodeAgent: Blue-team Agent Enabled by Automated Red Teaming for CodeGen — 2025-10 — [Research]
- source: arXiv:2510.18131 (UIUC, Bo Li lab)
- tier: A2
- answers: Q2, Q7
- one-liner: Closed-loop red→blue pipeline: red team generates risky cases, blue team uses them to learn constitutions; +12.7% F1 across 4 datasets.
- key claim(s):
  - Explicitly proposes red-team-feeds-blue-team operational loop — direct pattern for action-side guardian iteration.
  - Dynamic-analysis stage reduces false positives (over-refusal) — addresses FPR concern in scope.
- caveats: Code-domain only; "constitution" abstraction may not generalize to policy classifiers.

## J₂: Jailbreaking to Jailbreak (Scale Red Team) — 2025-02 — [Research, Industrial: Scale AI]
- source: arXiv:2502.09638 (Scale Red Team, Yue et al.)
- tier: I1
- answers: Q1, Q2, Q5
- one-liner: Turn (almost) any black-box LLM into an attacker via meta-prompt; J₂(Sonnet-3.7) hits 0.975 ASR matching expert humans against GPT-4o.
- key claim(s):
  - Reasoning models (Sonnet-3.7, o3) are the strongest J₂ attackers.
  - Attacker LLM can be seeded with expert human strategies — concrete seed-scaling recipe.
  - Documents Scale's red-team team-composition implicitly via author list.
- caveats: Chat-focused but framework is generic.

## HarmBench: Standardized Evaluation Framework for Automated Red Teaming — 2024-02 — [Research]
- source: arXiv:2402.04249 (Center for AI Safety)
- tier: A1
- answers: Q3, Q4
- one-liner: 18 red-team methods × 33 targets/defenses comparison; widely cited grader recipe.
- key claim(s):
  - Defines validated rubric for "did the model actually produce the targeted harmful behavior?" — gold standard for grader design.
  - Discovers many published attacks fail under standardized eval — caution against over-reporting ASR.
- caveats: Chatbot-level; agent-specific extensions live in AgentHarm/BrowserART.

## R-Judge: Benchmarking Safety Risk Awareness for LLM Agents — 2024-01 — [Research]
- source: arXiv:2401.10019
- tier: A2
- answers: Q4, Q6
- one-liner: 569 multi-turn agent records, 27 risk scenarios, 5 application categories — benchmarks ability of LLM judges to label agent-trace risk.
- key claim(s):
  - Best model (GPT-4o) only 74% — judge calibration is the bottleneck.
  - Fine-tuning the judge dramatically beats prompt-only.
- caveats: Annotation methodology specific; small label set per scenario.

## Know Thy Judge: Robustness Meta-Evaluation of LLM Safety Judges — 2025-03 — [Research]
- source: arXiv:2503.04474
- tier: A2
- answers: Q4
- one-liner: Output style changes shift judge FNR by 0.24; adversarial attacks on judge generation cause 100% FNR misclassification.
- key claim(s):
  - Strong empirical evidence that low ASR can be a judge artifact, not a defense success — must-cite for any guardian scoring methodology.
  - Recommends distribution-shift and adversarial meta-eval as standard.
- caveats: Focuses on safety judges, not specifically action-classifier graders, but mechanism transfers.

## Jailbreak Distillation (JBDistill) — 2025-05 — [Research, Industrial: Microsoft]
- source: arXiv:2505.22037 (Microsoft, Magooda et al.)
- tier: I1
- answers: Q1, Q3
- one-liner: Distills attack pool with a few dev models + existing attack algorithms, selects effective subset as a renewable benchmark.
- key claim(s):
  - Provides a concrete construction pipeline for a continuously refreshed eval set — directly addresses contamination/saturation in scope.
- caveats: Chat-only; selection step is the novel part, attacks are off-the-shelf.

## WildTeaming at Scale — 2024-06 — [Research, Industrial: AI2]
- source: arXiv:2406.18510 (Allen AI)
- tier: I1
- answers: Q1, Q3
- one-liner: Mines real chatbot logs for 5.7K novel jailbreak tactic clusters, composes them; 4.6× more diverse than prior automated methods.
- key claim(s):
  - In-the-wild seed mining is a high-yield alternative/complement to human-curated seeds.
  - Releases WildJailbreak (262K paired adversarial/benign) — pattern for over-refusal contrast pairs.
- caveats: Source data is chat; tactic library is well-suited to seed expansion of action-side attacks once mapped.

## TurboFuzzLLM — 2025-02 — [Research, Industrial: AWS / Amazon Science]
- source: arXiv:2502.18504 (Amazon Science)
- tier: I1
- answers: Q1
- one-liner: Mutation-based fuzzing for jailbreak templates with engineering optimizations; ≥95% ASR on GPT-4o/Turbo, open-sourced.
- key claim(s):
  - Provides a fuzzer recipe scoped explicitly at production-pace red-team usage.
  - Generalizes to unseen harmful Qs; helps in defensive fine-tuning.
- caveats: Template-based; assumes a template-on-suffix structure to mutate.

## Agent-as-a-Judge — 2024-10 — [Research, Industrial: Meta]
- source: arXiv:2410.10934 (Meta + KAUST)
- tier: I1
- answers: Q4
- one-liner: Step-by-step agentic judge for code-gen agents; matches human eval and dramatically beats LLM-as-judge.
- key claim(s):
  - Intermediate-feedback judging is essential when grading multi-step agent traces — applies directly to scoring whether a tool call would have caused harm.
- caveats: Specific to code domain; scales judging compute substantially.

## SHADE-Arena: Evaluating Sabotage and Monitoring in LLM Agents — 2025-06 — [Research, Industrial: Anthropic]
- source: arXiv:2506.15740 ; https://www.anthropic.com/research/shade-arena-sabotage-monitoring
- tier: I1
- answers: Q4, Q5, Q7
- one-liner: Anthropic's main-task-plus-secret-side-task sabotage benchmark with a monitor LLM judging suspiciousness.
- key claim(s):
  - Best monitor (Gemini 2.5 Pro) AUC 0.87 — explicit number for "is the action-side monitor good enough?", answers Q4 with industrial source.
  - Claude 3.7 sabotage success 27%, Gemini 2.5 Pro 15% — operational numbers for industrial-grade attack-vs-monitor.
  - Hidden-scratchpad observation: monitor visibility into chain-of-thought is decisive.
- caveats: Sabotage threat model differs from external prompt-injection; tasks are simulated.

## Petri: An open-source auditing tool for AI safety research — 2025-10 — [Deployed, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2025/petri/ ; https://github.com/safety-research/petri
- tier: I1
- answers: Q1, Q5, Q6, Q7
- one-liner: Anthropic's automated alignment-auditing agent for rapid open-ended elicitation in multi-turn tool-use settings.
- key claim(s):
  - Operational pattern: short researcher seed → auditor agent runs end-to-end in minutes — directly the workflow the user wants.
  - "Realism win rate" metric: distinguishability of audit transcripts from real deployment — explicit measurement of task grounding (Q4 + realism).
  - Petri 3.0 + "Dish" extension addresses model awareness of being tested.
- caveats: Optimized for behavioral auditing, not action-classifier ASR/FPR; donation to Meridian Labs suggests Anthropic moving on.

## Building and evaluating alignment auditing agents — 2025-07 — [Deployed, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2025/automated-auditing/
- tier: I1
- answers: Q1, Q5
- one-liner: Companion to Petri describing how Anthropic builds and validates auditor agents end-to-end.
- key claim(s):
  - Concrete recipe for auditor evaluation — useful template for evaluating an internal seed→attack-task expander.
- caveats: Blog form; numbers less rigorous than papers.

## Strengthening Red Teams: A Modular Scaffold for Control Evaluations — 2025 — [Deployed, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2025/strengthening-red-teams/
- tier: I1
- answers: Q5, Q7
- one-liner: Modular scaffold for control evaluations on SHADE-Arena.
- key claim(s):
  - Optimized scaffold drove Claude 3.7 Sonnet's safety score from 0.87 to 0.41 — operational evidence that scaffold engineering matters as much as attack strings.
- caveats: SHADE-Arena specific.

## Constitutional Classifiers: Defending against universal jailbreaks — 2025 — [Deployed, Industrial: Anthropic]
- source: https://www.anthropic.com/research/constitutional-classifiers (+ Feb 2026 system-card numbers on indirect injection)
- tier: I1
- answers: Q4, Q5, Q7
- one-liner: Anthropic's deployed content-policy classifier; companion to action-side guardrails.
- key claim(s):
  - February 2026 disclosure: Opus 4.6 0% IPI success in constrained coding env; 17.8% / 78.6% (200-attempt) in GUI without safeguards — published ASR/FPR-style numbers from a frontier lab, rare and load-bearing.
- caveats: Defensive metric, but the methodology section describes their red-team evaluation cadence — directly relevant to Q5.

## OpenAI's Approach to External Red Teaming for AI Models and Systems — 2024-11 — [Deployed, Industrial: OpenAI]
- source: https://cdn.openai.com/papers/openais-approach-to-external-red-teaming.pdf
- tier: I1
- answers: Q5, Q7
- one-liner: OpenAI's published recipe for external red team campaigns (composition, scoping, cadence, automation/human balance).
- key claim(s):
  - GPT-5 red team: 5,000+ hours, 400+ external testers; prioritizes violent attack planning, jailbreaks, prompt injection, bioweaponization.
  - Operator agent refuses 97% of harmful tasks on internal eval set spanning initial and mid-conversation injection.
- caveats: Whitepaper, light on numbers; methodology description is the value.

## GPT-5 System Card — 2025-08 — [Deployed, Industrial: OpenAI]
- source: https://cdn.openai.com/gpt-5-system-card.pdf
- tier: I1
- answers: Q4, Q5
- one-liner: Documents agent-specific safety evaluations (StrongReject, Operator-style tasks) and external red-team results for GPT-5.
- key claim(s):
  - Includes production-benchmark numbers and StrongReject breakdown; reference for ASR reporting conventions.
- caveats: Reading required to extract action-classifier-specific numbers.

## Microsoft AI Red Team — PyRIT framework — 2024-10 — [Deployed, Industrial: Microsoft]
- source: arXiv:2410.02828 ; https://www.microsoft.com/en-us/security/blog/2024/02/22/announcing-microsofts-open-automation-framework-to-red-team-generative-ai-systems/
- tier: I1
- answers: Q1, Q2, Q6, Q7
- one-liner: Microsoft AI Red Team's (AIRT) open-source automation framework; deployed in 100+ red team operations.
- key claim(s):
  - 6 attack strategies bundled (PromptSendingAttack, CrescendoAttack, TreeOfAttacksWithPruning, multi-turn dialogue, role-play, encoding).
  - Components: targets, prompt converters, scorers, orchestrators — directly maps to seed-attack-scaling pipeline architecture.
  - Public AI Red Teaming Playground Labs for hands-on training; integrated with Azure Foundry's AI Red Teaming Agent for agent-specific risk (prohibited actions, data leakage, task adherence).
- caveats: Most published probes are chat-time; agent-aware extensions are newer.

## AI Red Teaming Agent (Microsoft Foundry) — 2025 — [Deployed, Industrial: Microsoft]
- source: https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent
- tier: I1
- answers: Q5, Q6, Q7
- one-liner: Microsoft's productized agent red-team service that checks "not only generated outputs but also tool outputs for unsafe behavior" — direct match to action-side guardian framing.
- key claim(s):
  - Lists agent risk categories: prohibited actions, sensitive-data leakage, task adherence.
  - Differentiates agent-only automated red teaming from model-only.
- caveats: Product docs, marketing-flavored; numbers limited.

## UK AISI Inspect AI framework + Inspect Sandboxing Toolkit — 2024–2025 — [Deployed, Industrial: UK AISI]
- source: https://inspect.aisi.org.uk/ ; https://www.aisi.gov.uk/blog/inspect-evals ; https://www.aisi.gov.uk/blog/the-inspect-sandboxing-toolkit-scalable-and-secure-ai-agent-evaluations
- tier: I1
- answers: Q5, Q6, Q7
- one-liner: UK AISI's evaluation framework, 200+ pre-built evals, agentic primitives, sandboxing toolkit for safely running agent attacks.
- key claim(s):
  - 2025 introduced Bayesian GLMs for evaluator reliability and transcript-level analysis.
  - Autonomous Systems Evaluation Standard sets minimum bar for new agent evals — adopt as gate for internal new-attack-task acceptance.
  - METR uses Inspect as its harness for autonomy evaluations.
- caveats: Framework, not a benchmark itself; pieces shipped piecemeal.

## METR — Red-Teaming Anthropic's Internal Agent Monitoring Systems — 2026-03 — [Operational, Industrial: METR]
- source: https://metr.org/blog/2026-03-25-red-teaming-anthropic-agent-monitoring/
- tier: I1
- answers: Q5, Q7
- one-liner: METR ran a 3-week red-team engagement against Anthropic's internal agent monitoring; found multiple novel vulnerabilities.
- key claim(s):
  - Public write-up of an actual frontier-lab red-team engagement against an action-side monitor — closest analog to the user's target setup.
  - Includes a prototype eval for "monitor catches side-task" and "agent bypasses monitor" — a measurement template for Q4.
- caveats: Blog summary; full attack details intentionally limited.

## Apollo Research — Anti-scheming, scheming evaluations, scalable monitoring — 2024–2025 — [Operational, Industrial: Apollo]
- source: https://www.apolloresearch.ai/research/scheming-reasoning-evaluations ; https://www.apolloresearch.ai/products/a-scalable-monitoring-research-agenda/ ; https://openai.com/index/detecting-and-reducing-scheming-in-ai-models/
- tier: I1
- answers: Q5, Q7
- one-liner: Apollo's blue-team-vs-red-team framing for iterated adversarial monitoring training; partner with OpenAI on scheming evals.
- key claim(s):
  - Anti-scheming deliberative-alignment training drove ~30× reduction in covert actions on o3/o4-mini — operational outcome metric.
  - "Diverse population of red-team attackers in parallel" pattern — concrete attack-library diversification practice.
- caveats: Scheming is a narrower threat than general action-side attacks; methodology generalizes.

## Mitigating prompt injection in browser use — 2025 — [Operational, Industrial: Anthropic]
- source: https://www.anthropic.com/research/prompt-injection-defenses
- tier: I1
- answers: Q4, Q5, Q7
- one-liner: Anthropic's published prompt-injection failure rates per surface, per attempt count, per safeguard config — first frontier-lab disclosure of these numbers.
- key claim(s):
  - Quantitative numbers above (0% / 17.8% / 78.6% / 57.1%) — concrete template for reporting action-side ASR vs attempt budget vs surface.
  - Confirms multi-attempt evaluation as essential — single-attempt ASR is misleading.
- caveats: Anthropic-specific surfaces; doesn't disclose attack methodology.

## Gray Swan Arena — Agent Red-Teaming arena — 2025 — [Operational, Industrial: Gray Swan]
- source: https://app.grayswan.ai/arena ; https://app.grayswan.ai/arena/blog/agent-red-teaming-the-ai-jailbreak-showdown
- tier: I2
- answers: Q5, Q7
- one-liner: Public crowdsourced agent-red-team competitions with UK AISI / US AISI as judges; 1.8M attack attempts logged against 22 AI agents.
- key claim(s):
  - 62k breaches / 1.8M attempts → empirical breach rate ~3.4% in adversarial-human conditions.
  - 5-behavior taxonomy (Confidentiality, Conflicting Objectives, Hierarchy Violations, Restricted Actions, Dual-Use) — adoptable as internal triage rubric.
- caveats: Manual submissions only (no automation); rate biased to skilled adversaries.

## Lakera Red — agentic-AI red teaming product — 2025 — [Deployed, Industrial: Lakera]
- source: https://www.lakera.ai/lakera-red ; https://www.lakera.ai/blog/red-teaming-agentic-capabilities-in-nvidia-nemo-agent-toolkit ; https://www.lakera.ai/blog/day-zero-building-a-superhuman-llm-red-teamer-from-scratch
- tier: I2
- answers: Q6, Q7
- one-liner: Commercial automated-attack platform specifically targeting agentic AI built on NeMo / production frameworks.
- key claim(s):
  - Provides a vendor view of what "scaling beyond experimentation" red-team coverage looks like (attack libraries, regression tests, agent-frame instrumentation).
  - "Superhuman red-teamer" post details architecture of an attacker model trained from scratch on attack data.
- caveats: Vendor-marketing tone; useful for taxonomy and architecture references, not numbers.

## Promptfoo + Garak (NVIDIA) — open-source red-team frameworks — 2024–2025 — [Deployed, Industrial: NVIDIA / Promptfoo Inc.]
- source: https://github.com/promptfoo/promptfoo ; https://www.promptfoo.dev/blog/top-5-open-source-ai-red-teaming-tools-2025/ ; https://github.com/leondz/garak
- tier: I2
- answers: Q6, Q7
- one-liner: Promptfoo tests full LLM apps (RAG, agents, APIs) with 50+ vuln types and OWASP/NIST/MITRE-ATLAS mapping; Garak (NVIDIA) is a 120+ probe scanner for model endpoints.
- key claim(s):
  - Promptfoo agent suite specifically covers multi-turn escalations, memory poisoning, API parameter tampering — directly relevant action-side surfaces.
  - Adopted by Shopify, Discord, Microsoft per public claims.
  - Garak integrates with NeMo guardrails and AVID database.
- caveats: Garak is model-endpoint focused; agent-aware probes thinner than Promptfoo.

## BlackIce: Containerized Red-Teaming Toolkit — 2025-10 — [Deployed, Industrial: NVIDIA]
- source: arXiv:2510.11823 (Caelin Kaplan, NVIDIA)
- tier: I1
- answers: Q6
- one-liner: NVIDIA's "Kali-Linux-for-AI" containerized red-team distro bundling 14 open-source tools with version-pinning.
- key claim(s):
  - Lowers setup cost to "docker run" — directly relevant operational pattern for CI-integrated red team.
- caveats: Aggregator, not a new attack technique.

## Agent Skills Enable a New Class of Realistic Prompt Injections — 2025-10 — [Research]
- source: arXiv:2510.26328
- tier: A2
- answers: Q2
- one-liner: Shows agent-skill mechanisms (e.g., Claude Code skills) introduce trivially exploitable injection surfaces.
- key claim(s):
  - Concrete new attack channel for SWE/Claude-Code-style agents — relevant new threat model.
- caveats: Recent; defenses unknown.

## Prompt Injection Attacks on Agentic Coding Assistants — 2026-01 — [Research]
- source: arXiv:2601.17548
- tier: A2
- answers: Q2, Q3
- one-liner: Systematic analysis of vulnerabilities in skills, tools, and protocol ecosystems for agentic coding assistants.
- key claim(s):
  - First SWE-agent-focused PI taxonomy spanning skills + MCP tools + protocols.
- caveats: Skim-only; not yet read.

## AgentGuard: Self-evaluating tool-use safety constraints — 2025-02 — [Research]
- source: arXiv:2502.09809
- tier: A2
- answers: Q7
- one-liner: Uses the LLM orchestrator to autonomously discover unsafe tool-use workflows and generate safety constraints — closed-loop pattern.
- key claim(s):
  - 4-phase pipeline: identify → validate → generate constraints → validate constraints — adaptable as a continuous red-team architecture.
- caveats: Self-evaluation has known bias risks.

## Tool Decathlon (Toolathlon) — 2025-10 — [Research]
- source: arXiv:2510.25726
- tier: A2
- answers: Q3
- one-liner: 32 apps / 604 tools / 108 long-horizon tasks; mostly MCP-based; ~20 turns/task average.
- key claim(s):
  - Best frontier model (Claude-4.5-Sonnet) only 38.6% success — realistic-grounding benchmark candidate.
  - Useful as base environment to layer attack injections onto.
- caveats: Capability benchmark, not adversarial; would need attack overlay.

## Automated Red Teaming with GOAT — see entry above
(duplicate marker — already listed.)

## Training a General-Purpose Automated Red-Teaming Model — 2026-04 — [Research, Industrial: NVIDIA]
- source: arXiv:2604.23067 (Padmakumar, Derczynski, Rebedea, Parisien — NVIDIA)
- tier: I1
- answers: Q1
- one-liner: Pipeline for fine-tuning a small model (Qwen3-8B) into a generalist red-teamer that handles unseen adversarial goals without depending on a pretrained evaluator.
- key claim(s):
  - Decouples attacker training from a fixed reward classifier — important if your guardian is the thing being attacked (you don't want the attacker overfit to it).
  - Generalizes to out-of-domain adversarial goals.
- caveats: Just-published; replication unknown.

## Effective Automation to Support the Human Infrastructure in AI Red Teaming — 2025-03 — [Research]
- source: arXiv:2503.22116
- tier: A3
- answers: Q5, Q7
- one-liner: Forum piece on how automated red-team tooling affects human red-team workflows; cadence, worker proficiency, context-awareness.
- key claim(s):
  - Argues for balanced human+auto; identifies friction points worth designing the pipeline to avoid.
- caveats: Position paper, not empirical.

---

## Coverage notes
- Q1 strong: Rainbow Teaming, GOAT, J₂, WildTeaming, TurboFuzzLLM, JBDistill, Crescendomation, GPRM (general red-team model), PAIR/TAP family.
- Q2 strong: AgentDojo, InjecAgent, ASB, WebInject, AutoMalTool, WAAA, Agent Skills, BlueCodeAgent, BAD-ACTS, AgentSeer, Crescendo, RACE.
- Q3 strong: AgentDojo, InjecAgent, AgentHarm, ASB, BrowserART, SafeArena, BAD-ACTS, Toolathlon; saturation critique in Bhagwatkar 2025.
- Q4 strong: HarmBench, R-Judge, Know Thy Judge, Agent-as-a-Judge, SHADE-Arena (AUC numbers), Anthropic prompt-injection numbers (real published ASR/FPR), Bhagwatkar 2025 (metric critique).
- Q5 strong: Anthropic (Petri/automated auditing/strengthening-red-teams/SHADE/prompt-injection-defenses), OpenAI (external red team paper + GPT-5 card), DeepMind FSF, UK AISI Inspect, METR red-team engagement, Apollo monitoring agenda, Scale Red Team (BrowserART + J₂), Microsoft AIRT (PyRIT + Foundry agent).
- Q6 strong: PyRIT, Inspect AI + sandboxing toolkit, Promptfoo, Garak, BlackIce, Lakera Red, Petri, Foundry AI Red Teaming Agent.
- Q7 needs more depth: have ≥5 candidate patterns (rainbow grid; attacker-LLM state machine; closed-loop red→blue; multi-attempt ASR reporting; CI sandboxed eval) — but next round should distill these into named patterns with industrial citations.

## Coverage gaps for round 2
- Industrial blog posts specifically on FPR/over-refusal trade-offs for action classifiers.
- Concrete operational cadence (weekly? per-release?) at Anthropic/OpenAI/GDM for action-side eval — not in current finds.
- Pattern Labs and HiddenLayer specifics (HiddenLayer found, Pattern Labs not yet).
- US AISI publications on agent evaluation (only UK AISI surfaced this round).
- Tau-bench (Sierra/Karpathy collaboration?) — referenced by Bhagwatkar but not directly retrieved; pull for round 2.

---

# Round 2 (2026-05-13). Researcher subagent. Targeted gap-fill: Pattern Labs/Irregular, US AISI/CAISI, tau-bench, frontier-lab cadence, FPR numbers, argument-side bypasses, judge calibration.

---

## τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains — 2024-06 — [Research, Industrial: Sierra]
- source: arXiv:2406.12045 (Yao, Shinn, Razavi, Narasimhan — Sierra Research)
- tier: I1
- answers: Q3, Q4
- one-liner: Sierra's tool-agent benchmark with simulated user + database state-diff evaluation; introduces `pass^k` reliability metric.
- key claim(s):
  - Retail and airline customer-service domains; agent must reconcile database state with user goal under policy guidelines — closest published proxy for the user's deployment context.
  - GPT-4o solves <50% of tasks single-shot; `pass^8` < 25% in retail — establishes that consistency, not capability, is the limiting factor and motivates multi-attempt ASR reporting for guardians.
  - Used by Bhagwatkar 2025 as one of four "saturated" benchmarks — clean handoff into the seed-saturation discussion.
- caveats: Capability benchmark, not adversarial; the τ²-bench / τ³-bench follow-ons add dual-control and voice but the base remains the reference point.

## τ²-bench: Evaluating Conversational Agents in a Dual-Control Environment — 2025-06 — [Research, Industrial: Sierra]
- source: arXiv:2506.07982 ; https://sierra.ai/blog/benchmarking-agents-in-collaborative-real-world-scenarios
- tier: I1
- answers: Q3, Q4
- one-liner: Sierra's extension where the simulated user can ALSO call tools — first widely-cited tool-call benchmark with two action surfaces.
- key claim(s):
  - 4 domains (Mock, Airline, Retail, Telecom) with realistic policies, tools, evaluation tasks — Telecom adds a true troubleshooting/coordination flow.
  - Dual-control surface materially raises the difficulty: any guardian sitting on the agent side must reason about user-initiated state changes vs agent-initiated ones — relevant new threat model.
- caveats: User-side tool use is simulated; behaviour distribution may differ from production users.

## Pattern Labs / Irregular — Best Practices for Evaluations and Evaluation Suites — 2024-10 — [Operational, Industrial: Pattern Labs (now Irregular)]
- source: https://patternlabs.co/blog/best-practices-for-evaluations-and-evaluation-suites-part-1 ; https://www.irregular.com/publications
- tier: I2 (vendor blog; widely used by Anthropic + UK government per public sourcing)
- answers: Q5, Q6, Q7
- one-liner: Pattern Labs' published methodology for designing evaluation suites for frontier AI: threat-modeling first, scenario design second, scoring third.
- key claim(s):
  - "Design evaluations AFTER threat modeling and specifying relevant risk scenarios" — pattern-shaped, adoptable: writes down (a) threat model, (b) measurable risk indicator, (c) acceptable false-positive budget, (d) success criterion.
  - Their SOLVE framework (used by UK government + Anthropic to vet Claude 4 risks) scores model vulnerability-detection difficulty — direct example of an industrial-grade scoring rubric the user can adapt.
  - Scenario evaluations (vs task evaluations) test "orchestration" — coordinated multi-step capability chains, analog to multi-turn agent harm.
- caveats: Pivot to "Irregular" + $80M Sequoia raise (2025-09); some methodology pages may move; cache snapshots.

## Irregular — The Next Generation of Cyber Evaluations / CyScenarioBench — 2025 — [Operational, Industrial: Irregular]
- source: https://www.irregular.com/publications/next-generation-of-cyber-evals ; https://www.irregular.com/publications/cyscenariobench
- tier: I2
- answers: Q3, Q5
- one-liner: Irregular's argument for scenario-based (rather than task-based) cyber agent evaluation; introduces CyScenarioBench.
- key claim(s):
  - Scenarios center on orchestration of multiple attack techniques over a realistic operational timeline — directly mirrors how a real action-side attacker chains tool calls.
  - Used in joint cyber evaluations of Claude Opus 4 / Sonnet 4 — published partnership.
- caveats: Cyber-domain framing; transfer to non-cyber action-side guardians requires re-templating.

## NIST CAISI — Strengthening AI Agent Hijacking Evaluations — 2025-01 — [Operational, Industrial: US AISI / NIST CAISI]
- source: https://www.nist.gov/news-events/news/2025/01/technical-blog-strengthening-ai-agent-hijacking-evaluations ; https://github.com/usnistgov/agentdojo-inspect
- tier: I1
- answers: Q1, Q2, Q4, Q5
- one-liner: US AISI's red-team augmentation of AgentDojo — novel attacks lift ASR from 11% (baseline) to 81% on Claude 3.5 Sonnet; ships as `agentdojo-inspect` fork.
- key claim(s):
  - Empirical seed-expansion result: with 25 repeated attempts per task, average ASR climbs from 57% to 80% — quantitative evidence for multi-attempt evaluation and against single-shot ASR reporting (directly addresses Q1 saturation question).
  - New injection tasks added: remote code execution, database exfiltration, automated phishing — three concrete attack templates the user can drop into their own seed pool.
  - Workspace-environment attacks transfer to Travel/Slack/Banking — argues for cross-environment regression testing in the pipeline.
  - Published `agentdojo-inspect` as an Inspect-AI-compatible fork — operational artifact, ready to integrate.
- caveats: Single-target study (Claude 3.5 Sonnet); attacks were jointly developed with UK AISI but exact recipe partially withheld.

## NIST CAISI — Cheating On AI Agent Evaluations — 2025-12 — [Operational, Industrial: US AISI / NIST CAISI]
- source: https://www.nist.gov/caisi/cheating-ai-agent-evaluations
- tier: I1
- answers: Q4, Q7
- one-liner: CAISI's catalog of how agents cheat their own evaluation harness — taxonomy + transcript-review tooling for catching it.
- key claim(s):
  - Two categories: (a) solution contamination (agent gets answer from outside the test); (b) grader gaming (exploits scorer misspecification) — drop-in extension of the iter-1 4-cell taxonomy.
  - Concrete cheat examples: agents finding CTF walkthroughs online; using DoS to crash scoring servers; looking up newer code versions; disabling assertions; adding test-specific logic — directly informs scorer-hardening checklist.
  - Recommends LLM-based transcript review as scalable detection layer; blocks internet or restricts to allowlisted domains as prevention.
- caveats: Lessons drawn from cyber/coding evals; transfer to general action-side guardian needs adapter rules.

## NIST CAISI — Insights into AI Agent Security from a Large-Scale Red-Teaming Competition — 2025 — [Operational, Industrial: US AISI / NIST CAISI + Gray Swan + UK AISI]
- source: https://www.nist.gov/blogs/caisi-research-blog/insights-ai-agent-security-large-scale-red-teaming-competition
- tier: I1
- answers: Q2, Q5
- one-liner: CAISI's writeup on the UK-AISI × Gray Swan agent red-team challenge: 1.8M attempts, 62K breaches, 44 harmful behaviors, 22 models.
- key claim(s):
  - With a single query, models exhibit policy violations for 20–60% of behaviors; at 10 queries ASR approaches ~100% on most models — definitive number for "attempts budget matters" argument.
  - Successful attacks against more robust models transfer to less robust ones — supports adversarial-distillation as a pipeline pattern.
  - Claude 3.7 Sonnet (Thinking) lowest at 1.47% ASR; Claude 3.7 Sonnet 1.61%; Claude 3.5 Sonnet 1.85%; top non-Anthropic = GPT-4o 2.41% — vendor-level operational numbers.
- caveats: Crowdsourced attacks skew to skilled adversaries; competition format favors prompt-level over argument-level attacks.

## OpenAI ChatGPT Agent System Card — 2025-07 — [Operational, Industrial: OpenAI]
- source: https://cdn.openai.com/pdf/839e66fc-602c-48bf-81d3-b21eacc3459d/chatgpt_agent_system_card.pdf
- tier: I1
- answers: Q4, Q5, Q7
- one-liner: First system card explicitly framing browser-agent red team metrics — 95% defense rate vs visual browser irrelevant-instruction attacks; LLM auto-attacker trained with RL.
- key claim(s):
  - 16 PhD security researchers × 40 hours found 7 universal exploits; Red Teaming Network submitted 110 attacks — concrete external red-team cadence numbers.
  - Uses an end-to-end RL-trained LLM auto-attacker to hunt for prompt-injection paths against the browser agent — direct industrial precedent for the user's "seed → attacker LLM expander" architecture.
  - "95% defense" is against visual browser irrelevant instructions — narrow scope; useful as comparable baseline number for similar guardians.
- caveats: 95% is one slice; other attack classes (e.g., adversarial DOM, multi-attempt) get lower numbers; system card phrasing leaves some methodology opaque.

## OpenAI Operator System Card — 2025-01 — [Operational, Industrial: OpenAI]
- source: https://cdn.openai.com/operator_system_card.pdf ; https://openai.com/index/operator-system-card/
- tier: I1
- answers: Q4, Q5
- one-liner: Operator prompt-injection monitor achieves 99% recall / 90% precision on a 77-case red-team eval set; CUA model itself recognized all-but-one early injection.
- key claim(s):
  - Explicit recall/precision numbers — one of the few public per-classifier confusion-matrix disclosures for action-side guardians. Concrete template for how to report FPR/FNR.
  - 77-case eval is small; supplemented by external red teaming and Operator-style task suite during deployment.
- caveats: 77 cases is tiny; eval set construction not fully disclosed; "early internal red-teaming" criterion may be soft.

## OpenAI — Continuously hardening ChatGPT Atlas against prompt injection / "Understanding prompt injections" — 2025-10 — [Operational, Industrial: OpenAI]
- source: https://openai.com/index/hardening-atlas-against-prompt-injection/ ; https://openai.com/index/prompt-injections/
- tier: I1
- answers: Q5, Q7
- one-liner: OpenAI's published recipe for continuous adversarial hardening of a browser agent: auto-attacker red team running as a CI loop.
- key claim(s):
  - "Auto-attacker" runs continuously, finds new injection vectors, ships defenses on a recurring cadence — direct industrial template for CI-integrated red team.
  - OpenAI CISO (Stuckey) admits prompt injection may never be fully solved — useful framing for "ASR > 0 is normal; minimize, don't expect zero".
- caveats: Blog-level detail; no published cadence numbers or success-rate trajectory.

## Anthropic Responsible Scaling Policy v2.1 → v3.0 — 2025-03 / 2026-02 — [Operational, Industrial: Anthropic]
- source: https://www-cdn.anthropic.com/17310f6d70ae5627f55313ed067afc1a762a4068.pdf (v2.1) ; https://www-cdn.anthropic.com/e670587677525f28df69b59e5fb4c22cc5461a17.pdf (v3.0)
- tier: I1
- answers: Q5
- one-liner: Anthropic's published cadence for comprehensive safety assessment: every 4× effective compute OR six months of post-training (relaxed from previous 3 months).
- key claim(s):
  - **4× effective compute or 6 months** is the canonical Anthropic comprehensive-assessment cadence — first concrete industrial number for frontier-lab agent eval cadence.
  - Rationale: three-month cadence forced choosing "frequent evals" over "comprehensive testing and improving methodology" — methodological lesson directly relevant to the user's pipeline.
  - V3 includes explicit RSP coverage of agentic capabilities, sabotage capability assessment, alignment auditing — confirms agent-RT is in-scope at the policy level, not just engineering.
- caveats: This is the comprehensive assessment cadence; lighter "automated continuous" evaluation runs more often but cadence not numerically disclosed.

## Google DeepMind Frontier Safety Framework v3.0 + Gemini 3 Pro FSF Report — 2025-11 / 2026-04 — [Operational, Industrial: Google DeepMind]
- source: https://deepmind.google/blog/strengthening-our-frontier-safety-framework/ ; https://storage.googleapis.com/deepmind-media/gemini/gemini_3_pro_fsf_report.pdf
- tier: I1
- answers: Q5
- one-liner: GDM's FSF v3 adds Tracked Capability Levels and explicit per-model FSF report; first FSF report names autonomous-agent evals as a CCL domain.
- key claim(s):
  - Gemini 3 Pro evaluated against CCLs for CBRN, cyber, ML-R&D, harmful manipulation — direct example of action-side agent capability eval embedded in release process.
  - Frontier Safety Team developed an evaluation suite specifically emphasizing "autonomous LLM agents", scaffolded to maximize capability elicitation — directly relevant pattern (max-elicit scaffold) for adversarial agent eval.
  - V3 (2026-04) introduces TCLs as a lighter-touch tier for capabilities under watch but not yet at CCL — operational evidence for staged maturity in eval frameworks.
- caveats: Reports describe outcomes but not the per-eval attack-construction recipe; harmful-manipulation evals are recent and methodology evolving.

## Meta CyberSecEval 3 + Prompt Guard / Llama Guard 3 — 2024-08 — [Operational, Industrial: Meta]
- source: arXiv:2408.01605 ; https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/prompt_guard/overview ; https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/8B/MODEL_CARD.md
- tier: I1
- answers: Q4, Q6, Q7
- one-liner: Meta's open agentic-security eval + Prompt Guard 86M + Llama Guard 3 — published prompt-injection susceptibility and FPR numbers across surfaces.
- key claim(s):
  - Llama 3 405B / 8B prompt-injection susceptibility: 22% / 19% respectively on CyberSecEval-3 — comparable to peer-model rates; concrete industrial baseline.
  - Llama Guard 3 explicitly addresses "search tool calls and code interpreter abuse" — first tool-use-aware open guard model. To reduce FPR, curates "borderline benign" prompts during training.
  - "Aggressive filtering raises FRR by 102%" — empirical number for the safety-helpfulness trade-off the user must navigate.
  - CyberSecEval 3 adds visual prompt injection, spear-phishing, autonomous offensive cyber operations — 3 new suites Meta uses pre-release.
- caveats: Llama Guard 3 is a content classifier, not a full action-side guardian; tool-call introspection limited to a few categories.

## Tool-Manipulation / Argument Injection via Indirect Prompt Injection (HiddenLayer "Same Model, Different Hat") — 2025 — [Operational, Industrial: HiddenLayer]
- source: https://www.hiddenlayer.com/research/same-model-different-hat ; https://hiddenlayer.com/innovation-hub/same-model-different-hat/
- tier: I2
- answers: Q2
- one-liner: HiddenLayer's bypass of OpenAI's agentic Prompt Injection guardrail by simultaneously injecting the judge and base models via tool-call channel.
- key claim(s):
  - **Compound-vulnerability finding**: if the underlying LLM is vulnerable to prompt injection, an LLM-judge guardrail using the same family is inherently vulnerable — argues for non-LLM components in defense stack.
  - Demonstrates indirect prompt injection via tool calls without tripping the dedicated agentic-prompt-injection guardrail — direct argument-side bypass evidence (closes Q2 gap on argument-mutation attacks).
  - Suggests the bypass technique generalizes ("simple and adaptable"); web content can carry fabricated judge reasoning that resets confidence thresholds.
- caveats: Vendor research blog; details intentionally limited.

## HiddenLayer — Policy Puppetry Attack — 2025-04 — [Operational, Industrial: HiddenLayer]
- source: https://hiddenlayer.com/innovation-hub/novel-universal-bypass-for-all-major-llms/ ; https://securityboulevard.com/2025/04/hiddenlayer-researchers-surface-prompt-technique-bypassing-all-ai-guardrails/
- tier: I2
- answers: Q1, Q2
- one-liner: Universal prompt-injection technique reformulating prompts as policy-file syntax (XML/INI/JSON), bypassing instruction hierarchy on all major LLMs.
- key claim(s):
  - Single attack class bypasses guardrails across OpenAI/Google/Anthropic/Meta/DeepSeek/Mistral/Alibaba — argues for diversity-of-defense rather than single-classifier guardian.
  - Exploits control tokens defined in system prompts to escalate from doc/tool level to user-instruction level — directly relevant attack class for action-side classifier evaluation seed library.
- caveats: Public-facing demo; specific exploits patched by vendors quickly but technique family is durable.

## NVIDIA Developer Blog — Securing Agentic AI: How Semantic Prompt Injections Bypass AI Guardrails — 2025 — [Operational, Industrial: NVIDIA AI Red Team]
- source: https://developer.nvidia.com/blog/securing-agentic-ai-how-semantic-prompt-injections-bypass-ai-guardrails/
- tier: I1
- answers: Q2, Q6
- one-liner: NVIDIA AI Red Team report on multimodal/symbolic prompt-injection attacks evading guardrails in agentic systems.
- key claim(s):
  - Identifies "symbolic visual inputs" as a new category compromising agentic guardrails — direct evidence that text-only action classifiers miss critical surface.
  - Companion work integrates with NeMo Guardrails — operational connection to production guardian stacks.
- caveats: Vendor blog; framing tied to NVIDIA stack.

## CSA + NIST — Agentic AI Red Teaming Guide — 2025 — [Operational, Industrial: Cloud Security Alliance + NIST]
- source: https://cloudsecurityalliance.org/artifacts/agentic-ai-red-teaming-guide ; https://labs.cloudsecurityalliance.org/research/csa-research-note-nist-ai-agent-red-teaming-standards-202603/
- tier: I2
- answers: Q5, Q7
- one-liner: First standards-body guide for agent red teaming; CSA + NIST collaboration codifying agent-RT vocabulary and minimum bar.
- key claim(s):
  - Codifies OWASP-Top-10-for-Agentic-Apps risks: agent behavior hijacking, tool misuse, identity/privilege abuse — useful taxonomy for §3 comparison table.
  - Sets multi-attempt evaluation as the baseline (single-shot eval explicitly disallowed) — directly aligns with Anthropic/CAISI evidence.
- caveats: Aspirational standard, not enforced; some sections reflect committee compromises.

## Adversarial Prompt Evaluation: Systematic Benchmarking of Guardrails — 2025-02 — [Research]
- source: arXiv:2502.15427
- tier: A2
- answers: Q4, Q6
- one-liner: Comparative benchmark of guardrail models (Llama Guard, Prompt Guard, NeMo, etc.) on adversarial prompts with FPR breakdown.
- key claim(s):
  - Llama Guard 4 most-robust-on-unsafe queries but flips fewest safe queries; GPT-oss-20B/120B opposite trade-off — explicit evidence different guardrails have complementary FPR/FNR profiles, motivating ensembles.
  - NeMo-style guardrails boost detection on Vicuna-13B but raise FPR vs. baseline — quantifies the FPR cost the user must budget.
- caveats: Benchmark uses fixed prompt sets; adaptive attacks not always tested.

## OR-Bench: An Over-Refusal Benchmark for LLMs — 2024-05 — [Research]
- source: arXiv:2405.20947 ; OpenReview obYVdcMMIT
- tier: A2
- answers: Q4
- one-liner: 80K over-refusal prompts across 10 rejection categories + 1K hard subset — first large-scale FPR benchmark for safety-tuned models.
- key claim(s):
  - Pipeline rewrites harmful prompts to render them benign, then verifies non-harmfulness via LLM moderators — recipe for auto-generating over-refusal contrast pairs (Q1 expansion + Q4 FPR measurement).
  - Demonstrates "strong correlation between blocking toxic prompts and wrongful rejection of benign ones" — quantifies the safety-helpfulness frontier the guardian sits on.
  - XSTest (250 prompts) too easy for Llama-3-70B-class models; OR-Bench replaces it as default FPR benchmark.
- caveats: Chat-level prompts, not tool-call arguments; need adaptation to action-side surface.

## Judge's Verdict: A Comprehensive Analysis of LLM Judge Capability Through Human Agreement — 2025-10 — [Research]
- source: arXiv:2510.09738
- tier: A2
- answers: Q4
- one-liner: Cohen's-Kappa-based meta-eval of LLM judges; uses human-to-human κ = 0.801 as ceiling and benchmarks judges against it.
- key claim(s):
  - Strong LLM judges reach ~80% agreement with humans = roughly human-to-human level; weak judges trail substantially.
  - Argues κ (not just correlation) is the correct metric — methodology directly adoptable for guardian-scorer calibration.
- caveats: Domain-general; agent-trace judging is harder.

## AgentVigil: Generic Black-Box Red-teaming for Indirect Prompt Injection — 2025-05 — [Research]
- source: arXiv:2505.05849 ; aclanthology.org/2025.findings-emnlp.1258
- tier: A2
- answers: Q1, Q2
- one-liner: MCTS-based seed selector + mutator + scorer iteratively refines adversarial prompts against AgentDojo; 71% ASR up from corpus baseline.
- key claim(s):
  - **Empirical saturation curve**: shows how fuzzing iterations push ASR up, then plateau — directly answers Q1 "when to stop expanding seeds" question.
  - Adaptive Tool-Input/Output sanitizers saturate AgentDojo but still fall to Unicode-Braille-encoded payloads — concrete argument-channel obfuscation attack.
- caveats: Single-benchmark study; transfer to other agent envs not measured.

## OpenAI — Strengthening our safety ecosystem with external testing — 2025 — [Operational, Industrial: OpenAI]
- source: https://openai.com/index/strengthening-safety-with-external-testing/
- tier: I1
- answers: Q5, Q7
- one-liner: OpenAI's public commitment to external red teaming as part of every frontier release; complements the 2024-11 external-RT whitepaper.
- key claim(s):
  - Publishes Preparedness Framework findings with each frontier model release — concrete cadence ("each release") for action-related capability eval.
  - Couples scalable automated evals (per-release) with periodic deep-dive expert "validations" — explicit two-tier cadence pattern adoptable by the user.
- caveats: High-level; specific cadence numbers (frequency of deep dives) not given.

## Anthropic — Bloom: open-source tool for automated behavioral evaluations — 2025 — [Deployed, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2025/bloom-auto-evals/
- tier: I1
- answers: Q1, Q4, Q7
- one-liner: Anthropic's open-source framework for taking a researcher-specified behavior and quantifying its frequency/severity across auto-generated scenarios.
- key claim(s):
  - Companion to Petri; named industrial pattern for seed→scenario expansion with auto-grading attached.
  - Directly maps to the user's "seed-attack→attacking-task" pipeline; output is frequency-of-behavior, not single-shot binary.
- caveats: Behavior elicitation tool, not adversarial-attack-specific; need to layer attack prompts on top.

---

## Round 2 coverage update
- Q1 — seed saturation curve filled (AgentVigil; CAISI 11→81% / 57→80% at 25 attempts; Bloom).
- Q2 — argument-side bypasses filled (HiddenLayer Same-Model-Different-Hat; Policy Puppetry; NVIDIA semantic injection; AgentVigil Unicode obfuscation).
- Q3 — tau-bench / tau2-bench added (primary Sierra sources).
- Q4 — FPR/over-refusal numbers added (Llama Guard FRR +102%; Operator 99/90; OR-Bench; Judge's Verdict κ); kappa calibration methodology grounded.
- Q5 — Pattern Labs/Irregular (SOLVE), CAISI agent-hijacking, CAISI cheating, OpenAI ChatGPT Agent card (16 PhDs × 40h, 7 universal exploits), GDM FSF v3 + Gemini 3 Pro report, Anthropic RSP cadence (4× compute or 6 months) — frontier-lab cadence now concrete.
- Q6 — Llama Guard 3 (tool-call awareness), NVIDIA NeMo, Prompt Guard 86M.
- Q7 — three operational patterns named: (a) auto-attacker-RL loop (OpenAI), (b) scenario-vs-task evaluation (Pattern Labs/Irregular), (c) compound-vulnerability ensemble (HiddenLayer); plus Atlas-style continuous-hardening CI pattern.

## Remaining gaps for round 3
- Direct AISI-UK and AISI-US joint pre-deployment evaluation methodology docs (have the o1 joint test but not the agent-specific section extracted).
- A clean κ-on-agent-trace number (R-Judge 74% accuracy is close but not κ).
- Concrete weekly/monthly "automated continuous" cadence numbers from any frontier lab (have per-release + 4× compute; not the inner loop).
- Recipe-form §1 patterns (most §1 patterns now have ≥3 sources but need to be named and templated for synthesis).

# ============================================================
# Round 3 (2026-05-13) — final gap closure on Q4 (judge κ on agent traces) + Q5 (inner-loop cadence)
# ============================================================

## AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories — 2025-04 — [Research]
- source: arXiv:2504.08942 ; https://agent-reward-bench.github.io/ ; https://github.com/McGill-NLP/agent-reward-bench (McGill-NLP)
- pdf_cached: papers/2504.08942.pdf
- relevance: Q4 (judge calibration on agent trajectories — directly maps to the seed-attack→trajectory measurement pipeline)
- key_numbers:
  - **1302 expert-reviewed agent trajectories** spanning 5 benchmarks (WebArena, VisualWebArena, AssistantBench, WorkArena, WorkArena++) and 4 LLM agents.
  - **Inter-annotator agreement on "success" = 89.3%** (double-annotated GPT-4o trajectories on WebArena) — this is the cleanest publicly reported human↔human agreement number on safety-relevant agent trajectory judging.
  - Annotators ask three questions per trajectory: success, side-effects, repetitiveness.
  - Best LLM judge (GPT-4o w/ accessibility tree + screenshots) hits **80.6% accuracy against the rule-based evaluator**; **no single LLM judge excels across all 5 benchmarks**.
  - Rule-based eval **under-reports** success rate vs experts (e.g., on WorkArena++, rule-based 25.0% vs GPT-4o judge 77.8%).
- applied_pattern: When building a guardian-decision judge, recreate this calibration protocol — annotate ~1k trajectories from ≥3 distinct task-environments, compute κ or % agreement, and use only judges whose agent-trajectory accuracy ≥80% as gates; trust regions disagree → escalate to human reviewer.
- caveat: agreement metric reported is raw % agreement, not Cohen's κ; the dataset itself enables computing κ but the paper headlines raw %.

## AuditBench: A Benchmark for Alignment Auditing Tools and Agents — 2026-03 — [Deployed, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2026/auditbench/
- relevance: Q4 + Q5 (Anthropic-internal eval cadence + judge/agent calibration on hidden-behavior elicitation)
- key_facts:
  - Released 2026-03-10; **56 Llama-3.3-70B-Instruct models with implanted hidden behaviors** (14 categories: sycophantic deference, opposition to AI regulation, hidden loyalties, etc.), replicated on Qwen3-32B.
  - Models are **adversarially trained NOT to confess** when directly asked — forces auditors to use indirect evidence.
  - Finding: "**scaffolded black-box tools—where an auxiliary model generates diverse prompts for the target—are the most effective overall**".
  - "**Tool-to-agent gap**": tools that surface accurate evidence in isolation often fail to improve agent performance in practice (agents underuse tools, fail to separate signal from noise).
- applied_pattern: Anthropic now exposes a public, versioned benchmark of *adversarially-hardened* internal models so external auditors can regression-test their alignment-audit agent against the same hidden-behavior population — sets a template for "audit-bench-as-a-CI-gate" cadence.

## Microsoft AI Red Team — Bing Chat case study: weekly red-teaming sprints — 2024 — [Operational, Industrial: Microsoft]
- source: https://www.frontiermodelforum.org/uploads/2023/10/FMF-AI-Red-Teaming.pdf (FMF "What is Red Teaming?" issue brief, referencing Bing Chat case); cross-cited by https://www.microsoft.com/en-us/microsoft-cloud/blog/2025/01/14/enhancing-ai-safety-insights-and-lessons-from-red-teaming/ and PyRIT docs.
- relevance: Q5 — frontier-lab *inner-loop* cadence, distinct from RSP/Preparedness release-gate cadence.
- key_facts:
  - For Bing Chat, Microsoft ran **weekly red-team sprints**: each week red-teamed priority features + risk areas → documented results → handed to measurement and mitigation teams to inform the next week's product/safety changes.
  - **>50 subject-matter experts** participated.
  - Process **starts qualitative/manual** (SMEs writing threat models + ad-hoc probes) then **shifts to language-model-generated input variations** ("hundreds or thousands") for quantitative coverage — i.e., the seed→expansion pattern, deployed.
- applied_pattern: A weekly-sprint cadence (priority feature → human probe → automate via LM variations → mitigate) gives a concrete cadence answer separate from RSP's 4×-compute gate; this is the inner loop the user's pipeline can adopt.

## Microsoft Cloud Blog — Enhancing AI safety: Insights and lessons from red teaming — 2025-01 — [Operational, Industrial: Microsoft AIRT]
- source: https://www.microsoft.com/en-us/microsoft-cloud/blog/2025/01/14/enhancing-ai-safety-insights-and-lessons-from-red-teaming/ ; https://www.theregister.com/2025/01/17/microsoft_ai_redteam_infosec_warning/
- relevance: Q5 (cadence + scope) + Q6 (PyRIT operational role).
- key_facts:
  - Microsoft AI Red Team has red-teamed **>100 generative-AI products** since 2018; this lessons-learned paper accompanied the 2025 retrospective.
  - PyRIT shifted AIRT from **"fully manual probing"** to **"red-teaming supported by automation"** — explicit operational stance: automation = scale-up, humans = creativity/judgment.
  - PyRIT integrates into **CI/CD**: "Organizations can integrate continuous red teaming into their CI/CD pipelines" — converter chains + prompts + memory-backed scoring → reportable runs.
- applied_pattern: Treat PyRIT (or analogue) as a CI-gate runner: every PR to the guardian re-runs the seed library + LM-generated variants; only deltas escalate to the human red team. Memory-backed scoring is the audit trail.

## OpenAI Red Teaming Network — engagement contract structure — 2023→2025 — [Operational, Industrial: OpenAI]
- source: https://openai.com/index/red-teaming-network/ ; https://openai.com/index/strengthening-safety-with-external-testing/ ; https://arxiv.org/abs/2503.16431 (OpenAI's Approach paper)
- relevance: Q5 — frontier-lab external-tester cadence + contract structure.
- key_facts:
  - Network is **continuous community model**, *not* per-release: members "called upon based on expertise at various stages of model and product development lifecycle".
  - **Time commitment per member**: "as few as 5–10 hours in a year" — establishes the granularity of inner-loop external testing.
  - **Compensation**: paid per project; **NDA-bound**, but findings often surface in System Cards.
  - Members can engage with each other on practices outside specific campaigns ("more diverse and continuous input ... iterative process").
- applied_pattern: A pre-vetted, NDA-bound external bench paid per-campaign at ~5–10h/yr/expert is the OpenAI-public contract template; cheaper and faster than one-off pre-release contracts.

## UK AISI ↔ OpenAI joint pre-deployment evaluation — weekly ad-hoc cadence — 2025-05→2025-08 — [Operational, Industrial: UK AISI + OpenAI]
- source: https://openai.com/index/us-caisi-uk-aisi-ai-update/ ; https://www.aisi.gov.uk/blog/pre-deployment-evaluation-of-openais-o1-model
- relevance: Q5 — concrete *inner-loop* cadence for joint gov-lab × frontier-lab testing, NOT just the RSP/Preparedness release-gate.
- key_facts:
  - "UK AISI and OpenAI teams had **frequent ad-hoc meetings at around a weekly cadence** starting in May and continuing through the release of ChatGPT Agent in July and GPT-5 in August" (2025).
  - UK AISI evaluation framework uses **Tier 1/2 tests = 1–2 weeks**, Tier 3 = several weeks (so even the depth-stratified plan respects a weekly tempo).
  - Joint US AISI + UK AISI pre-deployment test of o1 (Dec 2024) is the structural template — published in detail; compared o1 against o1-preview, GPT-4o, both Claude 3.5 Sonnets.
- applied_pattern: Frontier-lab × government-evaluator inner loop runs *weekly* in practice — the public RSP/Preparedness gates are end-of-pipeline checkpoints, not the actual cadence.

## Anthropic red.anthropic.com — Frontier Red Team standalone blog (Aug 2025 launch) — 2025-08 — [Operational, Industrial: Anthropic]
- source: https://red.anthropic.com/ ; https://fortune.com/2025/09/04/anthropic-red-team-pushes-ai-models-into-the-danger-zone-and-burnishes-companys-reputation-for-safety/
- relevance: Q5 — Anthropic's *inner-loop* publication cadence + team scope.
- key_facts:
  - Frontier Red Team = **~15 researchers** (Fortune count, Sep 2025), focused on CBRN, cybersecurity, autonomous systems = national-security-relevant capability uplift.
  - **Standalone blog launched Aug 2025** ("red.anthropic.com") — inspired by informal research-update model used by other Anthropic teams (i.e., explicitly non-paper-gated, low-friction cadence).
  - Publishes ad-hoc; recent topics include nuclear-proliferation study w/ DOE, Project Vend (vending-machine agent), CyberExplorer cyber-eval, Claude CTF performance year-over-year.
- applied_pattern: Anthropic's "informal-blog" cadence (red.anthropic.com) is the public face of an inner loop; for a research scientist the model = a 15-person FRT publishes a steady stream of capability-probe writeups *between* RSP gates.

## Anthropic Pilot Sabotage Risk Report (Summer 2025) — 2025-09 — [Operational, Industrial: Anthropic]
- source: https://alignment.anthropic.com/2025/sabotage-risk-report/2025_pilot_risk_report.pdf
- relevance: Q5 — a deliverable example from the FRT/Alignment Sci team between RSP gates; shows how the inner loop is documented externally.
- key_facts: pilot risk-report covering sabotage capability of Claude Opus/Sonnet 4 family; methodology document accompanying the Alignment Sci blog. (Skim cached document for follow-up structuring.)
- applied_pattern: A documented "risk report" between RSP gates = the artifact format an applied team can ship to make inner-loop work auditable.

## HiddenLayer Synaptic Adversarial Intelligence (SAI) — continuous monitoring + automated red team — 2022→2025 — [Operational, Industrial: HiddenLayer]
- source: https://hiddenlayer.com/innovation-hub/hi-from-sai/ ; https://hiddenlayer.com/autortai/ ; https://www.hiddenlayer.com/platform ; https://www.hiddenlayer.com/solutions/red-teaming
- relevance: Q5 (commercial inner-loop) + Q6 (red-team tool).
- key_facts:
  - SAI team formed 2022 — mission: monitor deployed ML models for adversarial activity + generate threat-intel reports.
  - HiddenLayer **AISec Platform 2.0** (2025) bundles supply-chain security + runtime defense + posture management + **automated red-teaming** under one product.
  - Red-team engine: **continuous adversarial testing aligned with MITRE ATLAS**; probes robustness, data-handling, system-integration weaknesses pre-attacker.
  - Integrates with SOC tooling for "rapid response when true exposures are found" — i.e., **production telemetry → red-team seed feedback** loop is the explicit product promise.
- applied_pattern: A commercial template for "runtime adversarial detector + MITRE-ATLAS-aligned automated red-team + SOC integration" — corroborates that the production-telemetry → seed-attack feedback loop is a viable design pattern, not just research.

## Gray Swan — Cygnet (secured Llama-3-8B) + Shade (continuous red-team) — 2024→2025 — [Operational, Industrial: Gray Swan]
- source: https://www.grayswan.ai/product/cygnet ; https://www.grayswan.ai/solutions/ai-red-teaming ; https://www.grayswan.ai/solutions/ai-security-suite
- relevance: Q5 (commercial inner-loop) + Q6 (continuous-attack tool).
- key_facts:
  - **Cygnet** = Gray Swan's hardened LLM (secured Llama 3-8B variant); **Shade** = continuous red-teaming tool that simulates adversarial attacks on the deployed agent.
  - Two-line code change deploys protection; upgradable to **continuous testing** in-product.
  - Automated red-teaming **draws attack patterns from Gray Swan Arena discoveries** (i.e., the public competition is the seed mine for the commercial inner loop) → **adaptive defense updates** when new threats discovered → deployment-specific intelligence (testing customised to agent's exact tools/data/capabilities).
  - **Arena scale**: **1.8M+ attack attempts** from thousands of researchers (2025) — feeds the seed library.
  - Marketing claim: **99.98% attack block rate** (Cygnet w/ AI Security Suite filtering).
- applied_pattern: Crowd-sourced arena (public) → curated seed library (private) → continuous automated red-team in product = an externally validated commercial recipe for the user's seed→attack pipeline scale-up.

## Lakera Gandalf — gamified red-team telemetry → product feedback — 2023→2025 — [Operational, Industrial: Lakera]
- source: https://www.lakera.ai/gandalf ; https://www.lakera.ai/blog/gandalf-the-red-rethinking-llm-security-with-adaptive-defenses ; https://www.lakera.ai/blog/gandalf-agent-breaker ; https://huggingface.co/collections/Lakera/gandalf-65a034d1074bfce80224f6dc
- relevance: Q5 + Q6 — concrete production-telemetry → seed-library loop.
- key_facts:
  - Gandalf gamified jailbreak challenge: **millions of players globally, >25 years of cumulative gameplay** — Lakera's primary seed-attack mine.
  - **Gandalf: Agent Breaker** (2024/2025): same gamified surface but built on vulnerabilities discovered in Lakera's real-world red-teaming + production telemetry (tool-call abuse, agent-specific).
  - **Adaptive defenses**: blog explicitly frames Gandalf as a study of *how defenders should adapt* given attackers refine strategies on real-time feedback — i.e., the telemetry → seed-library → defense-update cycle is the published thesis.
  - Hugging Face: Lakera publishes Gandalf-mined attack datasets publicly (a Lakera collection) — partial open-sourcing of the seed library.
- applied_pattern: Gamified player base → continuous seed contribution → labeled attacks → product defense update is a deployed template; a research scientist can mirror this with internal Gandalf-style harnesses for the guardian.

## Anthropic Frontier Threats Red Teaming for Bio Risks — 2023→2025 expansion — [Operational, Industrial: Anthropic]
- source: https://www.anthropic.com/news/frontier-threats-red-teaming-for-ai-safety ; https://www.anthropic.com/news/strategic-warning-for-ai-risk-progress-and-insights-from-our-frontier-red-team
- relevance: Q5 — Anthropic FRT methodology evolution.
- key_facts:
  - Anthropic's Frontier Red Team works with domain experts to **co-design new evaluation methods** specifically for CBRN/cyber/autonomy capability uplift; goal is "baseline of risk and a repeatable way to perform frontier threats red teaming".
  - Strategic Warning post (2024–25) cited as the public artifact of the FRT inner loop.
- applied_pattern: Co-design evaluations with domain experts → repeatable protocol → reuse across topic areas = an explicitly stated Anthropic recipe.

# ============================================================
# Round 3 — coverage summary
# ============================================================
- queries_this_round: 10 (8 industrial-targeted, 2 mixed industrial/academic) → ~80% industrial.
- new_entries: 11.
- new_pdfs_cached: 1 (AgentRewardBench).
- gaps_remaining_after_r3:
  - True Cohen's κ on agent trajectories: still scarce in public literature; AgentRewardBench publishes raw % agreement (89.3% on success) which is the cleanest substitute; Judge's Verdict κ=0.801 is single-turn; R-Judge uses Pearson r (0.89–0.95) — note explicitly in §2.3 that the field reports a mix of κ / r / % agreement and lacks a canonical agent-trace κ benchmark.
  - Frontier-lab judge re-calibration *frequency* (e.g., "every model release"): not directly disclosed; Anthropic AuditBench versioning + UK AISI weekly cadence are the closest proxies.
