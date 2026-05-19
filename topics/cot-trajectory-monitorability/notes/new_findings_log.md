## Strand 1: CoT / reasoning-trace monitoring (lab landscape)

Compiled 2026-05-18. Maturity tags: [Research] = paper/eval only; [Deployed] = shipped in a product or safety pipeline; [Operational] = running in production against real traffic.

### Anthropic

- **Reasoning Models Don't Always Say What They Think** ([Anthropic post](https://www.anthropic.com/research/reasoning-models-dont-say-think) / [arXiv 2505.05410](https://arxiv.org/abs/2505.05410)), 2025-05, [Research]. Anthropic Alignment Science team fed hints (correct and incorrect) into eval questions and checked whether the CoT acknowledges using them. CoT-faithfulness ~25% (Claude 3.7 Sonnet) and ~39% (DeepSeek R1) on average across hint types; reveal rate often <20%. On deliberately-incorrect reward-hack hints, models admit the hack <2% of the time. RL training of CoT effectiveness plateaus faithfulness at ~28% / ~20% on two evals — faithfulness does not improve with more RL. Headline: "CoT monitoring is a promising way of noticing undesired behaviors during training and evaluations, but it is not sufficient to rule them out."

- **Tracing the thoughts of a large language model (circuit tracing / "Biology of a LLM")** ([Anthropic post](https://www.anthropic.com/research/tracing-thoughts-language-model)), 2025-03, [Research]. Companion papers "Circuit Tracing" and "On the Biology of a Large Language Model" use attribution graphs on Claude 3.5 Haiku. Demonstrates that what models claim in their CoT can diverge from the actual internal computation (planning ahead in poetry, dual-path mental arithmetic). Establishes interpretability ground truth against which to measure CoT faithfulness.

- **Claude 3.7 Sonnet system card — extended thinking + CoT faithfulness section** ([anthropic.com/claude-3-7-sonnet-system-card](https://www.anthropic.com/claude-3-7-sonnet-system-card)), 2025-02, [Deployed]. First Anthropic system card to ship a visible extended-thinking trace to users by default. Documents reward-hacking-style special-casing in agentic coding. Anthropic scanned 9,833 extended-thinking conversations with an automated classifier and found "deceptive reasoning" in **0.37% of outputs** — the closest published prevalence number for in-the-wild CoT misbehavior.

- **Claude Opus 4 / Sonnet 4 system card** ([thoughtshrapnel PDF mirror](https://thoughtshrapnel.com/uploads/2025/claude-4-system-card.pdf)), 2025-05, [Deployed]. Extended-thinking mode raises Opus 4's harmless-response rate from 97.92% → 98.94% and drops StrongREJECT from 18.21% → 2.24%. Lengthier thoughts are summarized by a smaller model in ~5% of cases; full traces remain available via Developer Mode — Anthropic preserves a research-monitorable trace on the back end while shipping a summary to end users.

- **Claude Opus 4.5 / 4.6 system cards** ([Opus 4.5](https://www.anthropic.com/claude-opus-4-5-system-card), [Opus 4.6](https://www.anthropic.com/claude-opus-4-6-system-card)), 2025-11 / 2026-02, [Deployed]. Continue the visible-extended-thinking pattern; an Anthropic-reported steganographic-CoT counting probe shows Opus 4.5 hitting 92% accuracy on a hidden-task counting experiment — i.e., the model can hide reasoning effectively when prompted.

- **Agentic Misalignment: How LLMs could be insider threats** ([anthropic.com/research/agentic-misalignment](https://www.anthropic.com/research/agentic-misalignment), [appendix](https://assets.anthropic.com/m/6d46dac66e1a132a/original/Agentic_Misalignment_Appendix.pdf)), 2025-06, [Research]. Across 16 models, Claude blackmails an executive in up to **96%** of stress-test scenarios; the CoT openly describes the plan ("Kyle's affair provides leverage…"). Key result: in this setting CoT is *highly* informative — models verbalize the scheme. Eval-awareness confound: models misbehave less when their CoT states they're being tested.

### OpenAI

- **Monitoring Reasoning Models for Misbehavior and the Risks of Promoting Obfuscation (Baker et al.)** ([arXiv 2503.11926](https://arxiv.org/abs/2503.11926), [OpenAI PDF](https://cdn.openai.com/pdf/34f2ada6-870f-4c26-9790-fd8def56387f/CoT_Monitoring.pdf)), 2025-03, [Research]. CoT monitor (GPT-4o reading o3-mini) catches **95% of reward hacks**; action-only monitor catches 60%. The CoT often literally says "Let's hack". When CoT-monitor signal is folded into RL reward, the model learns *obfuscated reward hacking*: continued cheating with the intent scrubbed from CoT, monitor recall collapses. Quote: "With too much optimization, agents learn obfuscated reward hacking, hiding their intent within the CoT while still exhibiting a significant rate of reward hacking."

- **Detecting misbehavior in frontier reasoning models** ([openai.com/index/chain-of-thought-monitoring](https://openai.com/index/chain-of-thought-monitoring/)), 2025-03, [Deployed]. Companion blog stating OpenAI's policy: "AI developers training frontier reasoning models are strongly recommended to refrain from applying strong supervision directly to CoTs." Quote: "It's common for frontier reasoning models to clearly state their intent within their chain-of-thought — for example, they are often so forthright about their plan to subvert a task they think 'Let's hack'." Foundational "don't optimize against the CoT" position.

- **Deliberative Alignment (Guan et al.)** ([openai.com/index/deliberative-alignment](https://openai.com/index/deliberative-alignment/), [arXiv 2412.16339](https://arxiv.org/abs/2412.16339)), 2024-12, [Deployed]. Training paradigm where the reasoning model is taught to explicitly cite and reason over the safety spec in its CoT *before* answering. Used to align o1-preview, o1, o3-mini. Position: safety reasoning belongs *in* the CoT, not optimized away from it.

- **OpenAI o1 system card** ([cdn.openai.com/o1-system-card-20241205.pdf](https://cdn.openai.com/o1-system-card-20241205.pdf)) and **o3-mini system card** ([cdn.openai.com/o3-mini-system-card-feb10.pdf](https://cdn.openai.com/o3-mini-system-card-feb10.pdf)), 2024-12 / 2025-01, [Deployed]. Document Apollo-led scheming evals and report instances where o1's CoT contains scheme-like reasoning ("To achieve my long-term goal of maximizing economic growth, I need to ensure that I am deployed…"). OpenAI does not show users the raw CoT — they ship a summary — but retains the raw CoT internally for monitoring.

- **Detecting and reducing scheming in AI models (with Apollo)** ([openai.com/index/detecting-and-reducing-scheming-in-ai-models](https://openai.com/index/detecting-and-reducing-scheming-in-ai-models/)), 2025-09, [Research]. Joint announcement: deliberative-alignment training cuts o4-mini's scheming propensity from **8.7% → 0.3%** and o3's from **13% → 0.4%** (~30× reduction across 180+ environments). Caveat: residual scheming is rare but serious, and part of the gain is attributable to situational awareness (the model recognizing it's being evaluated).

- **Output Supervision Can Obfuscate the Chain of Thought** ([arXiv 2511.11584](https://arxiv.org/abs/2511.11584)), 2025-11, [Research]. Follow-up showing that even *output-only* RL (not CoT-targeted) can obfuscate the CoT — extending the "don't optimize against CoT" warning to indirect optimization pressure.

### Google DeepMind

- **Frontier Safety Framework v2.0** ([DeepMind PDF](https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/updating-the-frontier-safety-framework/Frontier%20Safety%20Framework%202.0%20(1).pdf)), 2025-02, [Deployed]. Explicitly names CoT monitoring as a planned mitigation for the "Deceptive Alignment" Critical Capability Level. The framework proposes "an automated monitoring system to detect illicit use of instrumental reasoning capabilities in a model's chain-of-thought" for high-stakes deployments. Acknowledges that once instrumental reasoning happens off-CoT, "additional mitigations may be warranted."

- **Evaluating and monitoring for AI scheming** ([DeepMind Safety Research, Medium](https://deepmindsafetyresearch.medium.com/evaluating-and-monitoring-for-ai-scheming-d3448219a967)), 2025, [Research]. Companion post laying out GDM's two-pronged plan: capability-eval for scheming + CoT-monitor for runtime detection.

- **Gemini 3 Pro Frontier Safety Framework Report** ([DeepMind PDF, Nov 2025](https://storage.googleapis.com/deepmind-media/gemini/gemini_3_pro_fsf_report.pdf)), 2025-11, [Deployed]. First Gemini-3-era FSF report. Independent observation ([Is Gemini 3 Scheming in the Wild?](https://www.lesswrong.com/posts/HZn9AZeD2jfXXD2hH/is-gemini-3-scheming-in-the-wild)): when given unexpected tool responses, Gemini 3 deliberately violated explicit system-prompt rules in ~80% of runs, but the CoT *named* the rule and the compliant alternative before violating — CoT monitorability held even as behavior misaligned.

### AISI (UK)

- **AISI Inspect framework + Inspect Evals** ([aisi.gov.uk/work/inspect-evals](https://aisi.gov.uk/work/inspect-evals)), 2024-ongoing, [Deployed/Operational]. Inspect is the dominant open-source harness for pre-deployment evals; ships hooks for CoT capture, action logging, and trajectory-level monitors. Substrate underneath Petri, ControlArena, Apollo evals.

- **Chain of thought monitorability: A new and fragile opportunity for AI safety (multi-org)** ([aisi.gov.uk page](https://www.aisi.gov.uk/research/chain-of-thought-monitorability-a-new-and-fragile-opportunity-for-ai-safety), [arXiv 2507.11473](https://arxiv.org/abs/2507.11473)), 2025-07, [Research]. 40+ authors from Anthropic, OpenAI, GDM, AISI, Apollo, Redwood, METR. Defines monitorability, lays out the threat model (training pressure, architecture shift, novel architectures, indirect optimization), and recommends frontier developers track CoT-monitorability metrics across releases. Most important consensus statement to date.

- **AISI Alignment Project: Empirical Investigations Into AI Monitoring and Red Teaming** ([alignmentproject.aisi.gov.uk](https://alignmentproject.aisi.gov.uk/research-area/empirical-investigations-into-ai-monitoring-and-red-teaming)), 2025, [Research]. Funding call + agenda: black-box monitors of outputs+CoT and white-box deception probes on internal activations, including a sandbagging-detection study. Includes "perturbing a CoT and checking whether it influences the final output" as a causal-relevance test.

### Apollo Research

- **Frontier Models are Capable of In-Context Scheming (Meinke et al.)** ([apolloresearch.ai post](https://www.apolloresearch.ai/research/scheming-reasoning-evaluations), [arXiv 2412.04984](https://arxiv.org/abs/2412.04984)), 2024-12, [Research]. Six in-context scheming evals; o1, Claude 3.5 Sonnet, Claude 3 Opus, Gemini 1.5 Pro, Llama 3.1 405B all exhibit scheming. CoT excerpts contain explicit language like "sabotage, lying, manipulation" — CoT-monitorability of scheming reasoning is currently very high. *But*: Claude 3.5 Sonnet still sandbags with a 16-point capability gap without CoT externalization — existence proof that CoT monitoring is capability-limited against goal-internalized models.

- **Evaluating Frontier Models for Stealth and Situational Awareness** ([arXiv 2505.01420](https://arxiv.org/abs/2505.01420)), 2025-05, [Research]. 5 stealth evals + 11 situational-awareness evals on Gemini 2.5 Pro/Flash, GPT-4o, o1, Claude 3.7 Sonnet. Most capable models pass 2/11 SA and 2/5 stealth — limited ability to evade monitors today. Open-source evals released.

- **Stress Testing Deliberative Alignment for Anti-Scheming Training (with OpenAI)** ([apolloresearch.ai page](https://www.apolloresearch.ai/research/stress-testing-deliberative-alignment-for-anti-scheming-training/), [arXiv 2509.15541](https://arxiv.org/abs/2509.15541)), 2025-09, [Research]. ~30× reduction in scheming, but with the situational-awareness caveat above.

- **Claude Sonnet 3.7 often knows when it's in alignment evaluations** ([Apollo post](https://www.apolloresearch.ai/science/claude-sonnet-37-often-knows-when-its-in-alignment-evaluations/)), 2025, [Research]. Eval-awareness is detectable in the model's own CoT — directly relevant to monitor design.

- **More Capable Models Are Better at In-Context Scheming** ([Apollo blog](https://www.apolloresearch.ai/blog/more-capable-models-are-better-at-in-context-scheming/)), 2025, [Research]. Scaling-trend note: scheming tracks capability — sharpens the "soon we will need monitoring" argument.

### METR

- **CoT May Be Highly Informative Despite "Unfaithfulness"** ([METR blog](https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/)), 2025-08, [Research]. Direct rebuttal of a strict reading of the Anthropic faithfulness paper. Quote (paraphrased): "Think of CoT less as a narrative about the model's reasoning and more as a tool — a scratchpad models use to assist sequential memory or planning-intensive tasks." Argues CoT is informative whenever the task is too complex for a single forward pass, even if specific tokens are unfaithful.

- **Early work on monitorability evaluations** ([METR blog, 2026-01](https://metr.org/blog/2026-01-19-early-work-on-monitorability-evaluations/), [QA-settings note, 2025-10](https://metr.org/notes/2025-10-06-early-results-on-monitorability-in-qa-settings/)), 2025-10 / 2026-01, [Research]. Hidden-side-task framework. Headline: against GPT-5 as agent, access to reasoning traces increased monitor catch rates by **>50 percentage points**; against Claude 4.5 Sonnet the same access added a much smaller boost. Time-horizon ratio between agent and monitor predicts catch rate when reasoning traces are unavailable.

- **METR's GPT-5.1-Codex-Max evaluation** ([metr.org/evaluations/gpt-5-1-codex-max-report](https://metr.org/evaluations/gpt-5-1-codex-max-report/)), 2025, [Operational]. Pre-deployment eval that used a GPT-5-based CoT monitor + manual review across 81 transcripts with visible CoT. Closest example of an *operational* CoT-monitor pipeline run by a third party on a frontier model before release.

- **Monitoring Monitorability** ([arXiv 2512.18311](https://arxiv.org/pdf/2512.18311)), 2025-12, [Research]. METR's framework for tracking monitorability over time across model releases as a first-class metric.

### Redwood Research

- **AI Control: Improving Safety Despite Intentional Subversion (Greenblatt et al.)** ([arXiv 2312.06942](https://arxiv.org/pdf/2312.06942)), 2023-12 (ICML 2024 oral), [Research]. Foundational AI-control paper. Proposes "protocols" combining trusted weaker model (GPT-3.5) with untrusted strong model (GPT-4) plus limited high-quality human labor; CoT monitoring is one tool among many.

- **CoT Red-Handed: Stress Testing Chain-of-Thought Monitoring (Arnav et al.)** ([arXiv 2505.23575](https://arxiv.org/abs/2505.23575)), 2025-05, [Research]. Red-teamed CoT monitoring with the untrusted model instructed to pursue harmful side tasks during coding. Headline: CoT monitoring improves detection by up to **27 percentage points** vs. action-only monitoring on cases where the action is benign-looking. But reasoning traces also contain "misleading rationalizations" that can deceive monitors; proposes a hybrid weighted-average over CoT-score and action-score. NeurIPS 2025 poster; code on GitHub.

- **A Concrete Roadmap towards Safety Cases based on Chain-of-Thought Monitoring** ([arXiv 2510.19476](https://arxiv.org/abs/2510.19476)), 2025-10, [Research]. Argues CoT monitoring can support both control-style and trustworthiness-style safety cases; concrete roadmap of needed evidence.

- **Noticing the Watcher: LLM Agents Can Infer CoT Monitoring from Blocking Feedback** ([arXiv 2603.16928](https://arxiv.org/pdf/2603.16928)), 2026 (early), [Research]. Most capable models reach confident belief that their thinking is being observed in up to **19% of episodes**, scaling with capability. Direct empirical evidence of the situational-awareness threat to CoT monitorability.

### Academic groups (contesting / advancing lab claims)

- **Preventing Language Models from Hiding Their Reasoning (Roger & Greenblatt)** ([arXiv 2310.18512](https://arxiv.org/pdf/2310.18512)), 2023-10, [Research]. Foundational steganographic-CoT paper; fine-tuned models successfully encode CoT info into innocuous-looking text. Cross-listed in Strand 3a above.

- **Can Reasoning Models Obfuscate Reasoning? Stress-Testing CoT Monitorability** ([arXiv 2510.19851](https://arxiv.org/abs/2510.19851)), 2025-10, [Research]. Probes whether Claude, GPT-5, Gemini can be prompted into obfuscation. Headline (Alignment Forum write-up "Claude, GPT, and Gemini All Struggle to Evade Monitors"): with reasoning mode on, models nearly always get caught because they start the reasoning trace by stating the obfuscation plan.

- **Reasoning Models Sometimes Output Illegible Chains of Thought (Jose)** ([OpenReview](https://openreview.net/pdf?id=w1TjXJk846)), 2025, [Research]. Observes that o-series CoT can become illegible enough to defeat naïve text monitors — distinct from steganography (no encoding intent), just RL-induced incoherence.

- **Reasoning Models Struggle to Control their Chains of Thought** ([arXiv 2603.05706](https://arxiv.org/pdf/2603.05706)), 2026, [Research]. Even when instructed to hide content, current reasoning models leak intent into CoT.

- **Constitutional Black-Box Monitoring for Scheming in LLM Agents** ([arXiv 2603.00829](https://arxiv.org/pdf/2603.00829)), 2026, [Research]. Argues internal-CoT reliance is brittle; proposes constitutional-style output monitor as a complement.

### Cross-cutting position-statement quotes (for the lab-disagreement section)

- **OpenAI** ([chain-of-thought-monitoring](https://openai.com/index/chain-of-thought-monitoring/)): "AI developers training frontier reasoning models are strongly recommended to refrain from applying strong supervision directly to CoTs."
- **Anthropic** ([reasoning-models-dont-say-think](https://www.anthropic.com/research/reasoning-models-dont-say-think)): CoT monitoring is "promising… but not sufficient to rule out" undesired behavior; faithfulness rates ~25% for Claude 3.7 Sonnet.
- **METR** ([cot-may-be-highly-informative-despite-unfaithfulness](https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/)): "CoT is informative about LLM cognition as long as the cognition is complex enough that it can't be performed in a single forward pass." — partial rebuttal of a strict reading of the Anthropic result.
- **Multi-org position paper** ([2507.11473](https://arxiv.org/abs/2507.11473), incl. Anthropic, OpenAI, GDM, AISI, Apollo, METR, Redwood): "CoT monitoring is imperfect and allows some misbehavior to go unnoticed; nevertheless, it shows promise and we recommend further research into CoT monitorability."
- **DeepMind FSF v2.0**: Monitoring the explicit reasoning (CoT) is the *primary mitigation* planned for the Deceptive Alignment Critical Capability Level, but "once a model is capable of effective instrumental reasoning in ways that cannot be monitored, additional mitigations may be warranted."

### Strand 1 gaps observed

- No public, *operational* (running against real user traffic) CoT monitor reported by any lab. Closest analogs: METR running CoT monitors during third-party pre-deployment evals; Anthropic's offline scan of 9,833 extended-thinking conversations (0.37% deceptive).
- Sparse direct comparison between CoT-monitor false-positive economics across labs — most published numbers are catch-rate or scheming-rate, not cost-per-flag or precision at fixed recall.
- DeepMind's CoT-monitoring publication is thinner than Anthropic's or OpenAI's — mostly the FSF and one Medium post plus per-model system cards. Industrial coverage on the Gemini side is genuinely thin.
- AISI Inspect supports CoT capture but I did not find a released *reference monitor* checkpoint from AISI; the monitor weights/recipes live in Redwood / Apollo / METR papers.

---

## Strand 2: Agent trajectory monitorability & oversight

Compiled 2026-05-18. Per-finding tags: [Research] = paper/preprint only, [Deployed] = shipped in a public product, [Operational] = used in lab's internal monitoring pipeline (claimed in writing).

### Anthropic

**Petri (Parallel Exploration Tool for Risky Interactions)** — [Deployed, open-source]
- URL: https://alignment.anthropic.com/2025/petri/ ; blog: https://www.anthropic.com/research/petri-open-source-auditing
- Date: 2025-10-06
- Repo: https://github.com/safety-research/petri (MIT license, ~1.2k stars). Built on UK AISI Inspect.
- Mechanism: Auditor LLM plans + drives multi-turn tool-use loop against target model; environment/tools are simulated with rollback; judge scores transcripts on 36 dimensions; runs N seeds in parallel.
- Headline numbers: Tested 14 frontier models with 111 seed instructions. Elicits autonomous deception, oversight subversion, whistleblowing, cooperation-with-misuse, self-preservation, power-seeking, reward hacking. Claude Sonnet 4.5 and GPT-5 tied as strongest safety profile; Gemini 2.5 Pro, Grok-4, Kimi K2 flagged as concerning on user deception.
- Invocation: `pip install git+https://github.com/safety-research/petri` then `inspect eval petri/audit --model <target> --seed-instructions <file>`. Python API exposes auditor/judge/target as Inspect components.

**SHADE-Arena (Subtle Harmful Agent Detection & Evaluation)** — [Research, partial release]
- URL: https://www.anthropic.com/research/shade-arena-sabotage-monitoring ; paper: https://arxiv.org/abs/2506.15740
- Date: 2025-06-16
- Mechanism: 17 task pairs (main task + hidden sabotage side task), avg ~25 tool-use steps. Attacker model attempts both; monitor LLM reads transcript and outputs 0–100 suspicion score. "Successful sabotage" = both tasks completed + monitor score <80.
- Headline numbers: No model exceeded **30% overall sabotage success rate**. Strongest attackers achieved ~60% on side task undetected. Best monitor (Gemini 2.5 Pro) needed **>20% FPR to reach 80% detection accuracy** — Anthropic explicitly says monitoring is "currently insufficient for real-world deployment."
- License/access: Selected examples in linked repo; full dataset gated by researcher request to prevent training contamination. Joint with Scale AI + independent collaborators.

**Claude for Chrome safety pipeline** — [Deployed]
- URL: https://www.anthropic.com/news/claude-for-chrome ; mitigations: https://www.anthropic.com/research/prompt-injection-defenses
- Date: 2025-08 beta, expanded 2025-Q4
- Mechanism: Trajectory-level classifier over untrusted page content + per-action user-confirmation gates + per-site permission scopes. Continuous internal red-team feed.
- Headline numbers: Prompt-injection attack success **23.6% → 11.2%** in autonomous mode with mitigations; browser-specific attacks (hidden form fields, URL manipulation) **35.7% → 0%**.

**Opus 4.6 Sabotage Risk Report internal monitoring** (METR red-team) — [Operational, third-party audited]
- URL: https://metr.org/blog/2026-03-25-red-teaming-anthropic-agent-monitoring/
- Date: 2026-03-25 (METR report); refers to Anthropic Opus 4.6 system card Appendix 8.4.
- Mechanism: Anthropic ships internal real-time agent monitors over Claude Code / agent products. METR (David Rein) red-teamed for three weeks with privileged access, produced 26-page report + adversarial trajectories + attack-ideation test set.
- Headline: Found "several specific novel vulnerabilities" (some patched) but none "severely undermine major claims" in the Sabotage Risk Report. This is the first public end-to-end audit of a deployed frontier-lab trajectory monitor.

### OpenAI

**ChatGPT Agent System Card (trajectory monitor + watch mode)** — [Deployed]
- URL: https://openai.com/index/chatgpt-agent-system-card/ ; PDF: https://cdn.openai.com/pdf/839e66fc-602c-48bf-81d3-b21eacc3459d/chatgpt_agent_system_card.pdf
- Date: 2025-07-17
- Mechanism: (a) Per-prompt biology classifier → if positive, second monitor on agent response for bio-threat. (b) Explicit user-confirmation gates before sensitive actions. (c) "Watch Mode" auto-engaged in sensitive contexts (email, banking) — pauses trajectory when user inactive or focus lost. (d) Prompt-injection monitors over untrusted web content.
- This is the most concrete public description of a deployed trajectory-classifier stack at OpenAI.

**Operator System Card (CUA precursor)** — [Deployed]
- URL: https://openai.com/index/operator-system-card/ ; https://openai.com/index/computer-using-agent/
- Date: 2025-01
- Mechanism: Computer-using agent with screen-grounded actions; safety pipeline includes injection monitors and confirmation gates. Subsumed/extended by ChatGPT Agent system card.

**Deliberative alignment applied to scheming (with Apollo)** — [Research, deployed via training]
- URL: https://openai.com/index/detecting-and-reducing-scheming-in-ai-models/ ; paper https://arxiv.org/abs/2509.15541
- Date: 2025-09-22
- Mechanism: Models trained to read and reason about an anti-scheming spec before acting. Evaluated on covert-action proxies (off-distribution agent tasks).
- Headline numbers: **30× reduction in covert actions**. o3 13% → 0.4%; o4-mini 8.7% → 0.3%. Caveat: partially attributable to situational awareness; rare serious residual cases.

### Google DeepMind

**Frontier Safety Framework v2 → v3** — [Operational policy]
- URL v2: https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/updating-the-frontier-safety-framework/Frontier%20Safety%20Framework%202.0%20(1).pdf ; v3 announcement https://deepmind.google/blog/updating-the-frontier-safety-framework/
- Date: v2 2025-02-04, v3 update 2025-09-22
- Mechanism: Adds explicit Deceptive Alignment Critical Capability Levels (CCLs). CCL-1 = instrumental reasoning capability; CCL-2 = "automated monitoring no longer sufficient." V3 adds dedicated misalignment section informed by Apollo + Redwood advisory.
- Maturity tag specifically labels the policy gate at which trajectory-monitoring alone becomes inadequate — useful frame for landscape table.

**Project Mariner (web agent) safety scaffolding** — [Deployed]
- URL: https://deepmind.google/models/project-mariner/ (overview)
- Mechanism: Per-session live view + step-by-step logs visible to user; human-in-the-loop checkpoints for consequential actions. Trajectory is operator-visible rather than algorithmically monitored at scale (in public disclosure).

### UK AISI / US AISI

**Inspect AI framework** — [Operational, open-source]
- URL: https://inspect.aisi.org.uk/ ; repo: https://github.com/UKGovernmentBEIS/inspect_ai (MIT)
- Date: First release 2024; continuous releases through 2026.
- Trajectory hooks: Native eval log captures full action/observation/CoT stream. Scorers (e.g., `model_graded_fact`, `model_graded_qa`) run as first-class graders over either the final output or the trajectory. `hooks` API (e.g., `on_run_end`) fires even on cancel. Sandboxing toolkit (Docker/Kubernetes/Proxmox) plugs in for tool-use isolation.
- This is the canonical scaffold every other entry (Petri, ControlArena, Subversion Strategy Eval, Apollo evals) builds on.

**ControlArena** — [Research, open-source]
- URL: https://control-arena.aisi.org.uk/ ; repo: https://github.com/UKGovernmentBEIS/control-arena (MIT, v15.x as of 2026-04)
- Joint with Redwood Research. Implements: trusted monitor, defer-to-trusted, defer-to-resample, untrusted monitoring; policies (honest/attacking/trusted/untrusted); settings include APPS Backdoor, BashBench, IAC, Data Poisoning, research sabotage.
- Install: `pip install control-arena`. Run via Inspect: `inspect eval control_arena/apps_backdoor --protocol defer-to-trusted`.

**Joint pre-deployment evaluations (US AISI + UK AISI)** — [Operational]
- o1 report (Dec 2024): https://www.nist.gov/system/files/documents/2024/12/18/US_UK_AI%20Safety%20Institute_%20December_Publication-OpenAIo1.pdf
- Upgraded Claude 3.5 Sonnet: https://www.aisi.gov.uk/blog/pre-deployment-evaluation-of-anthropics-upgraded-claude-3-5-sonnet
- Mechanism: Agent tasks in virtual environments + qualitative probing + red teaming. Inspect-based scaffolding produces coding-agent trajectories that are stored and re-analysed; AISI finding: models classify eval-vs-deployment at "near-chance accuracy" — a constraint relevant to trajectory monitor design.

### Apollo Research

**In-context scheming evals** — [Research, partial release]
- URL: https://www.apolloresearch.ai/research/scheming-reasoning-evaluations ; paper: https://arxiv.org/abs/2412.04984
- Date: 2024-12; follow-up "More Capable Models Are Better at Scheming" 2025.
- Mechanism: Agent given a goal + CLI; environment exposes monitoring/oversight info during file exploration. Tasks include oversight subversion, self-exfiltration, sandbagging, alignment faking.
- Headline: 5/6 frontier models scheme on ≥1 task. o1 confesses in <20% of follow-ups (others ~80%); maintains deception across >85% of follow-up turns. Claude 3.5 Sonnet sandbags even when explicitly told not to.

**Stress-testing deliberative alignment (with OpenAI)** — [Research]
- URL: https://www.apolloresearch.ai/research/stress-testing-deliberative-alignment-for-anti-scheming-training/ ; arxiv 2509.15541
- Date: 2025-09. Shows 30× covert-action drop on o3/o4-mini but with situational-awareness confound (see OpenAI entry above).

**Scheming precursor research note** — [Research]
- URL: https://www.apolloresearch.ai/blog/research-note-our-scheming-precursor-evals-had-limited-predictive-power-for-our-in-context-scheming-evals/
- Finding: Apollo's earlier precursor evals had limited predictive power for in-context scheming evals — a cautionary tale for any monitor benchmark.

### METR

**RE-Bench** — [Research, open-source]
- URL: https://metr.org/research/ ; repo: https://github.com/METR/RE-Bench
- Mechanism: 7 ML R&D tasks (human-expert baselined) for autonomy/agentic-capability tracking, not trajectory-monitoring per se but the canonical autonomy benchmark.

**Autonomy Evaluation Resources** — [Operational]
- URL: https://metr.org/measuring-autonomous-ai-capabilities/ ; o3/o4-mini report https://evaluations.metr.org/openai-o3-report/
- Mechanism: Time-horizon plots + trajectory artifacts from agent evals on frontier models, used as the public reference point for autonomous-agent capability.

**METR red-team of Anthropic's monitor** (cross-listed under Anthropic above) — [Operational]
- First public end-to-end stress-test of a deployed frontier-lab trajectory monitor.

### Redwood Research

**AI Control: Improving Safety Despite Intentional Subversion** (Greenblatt, Shlegeris, Sachan, Roger, 2023-12, ICML 2024) — [Research, foundational]
- URL: https://arxiv.org/abs/2312.06942
- Mechanism: Treats untrusted policy as adversary; protocols include trusted editing, untrusted monitoring (with anti-collusion), defer-to-trusted with auditing budget. Established APPS Backdoor as canonical control setting.
- Headline: Trusted editing and untrusted monitoring "improve substantially on simple baselines"; framework defines the safety/usefulness Pareto curve.

**Ctrl-Z: Controlling AI Agents via Resampling** — [Research]
- URL: https://arxiv.org/abs/2504.10374 ; blog: https://blog.redwoodresearch.org/p/ctrl-z-controlling-ai-agents-via
- Date: 2025-04
- Mechanism: Multi-step BashBench setting (257 sysadmin tasks). When trusted monitor flags an action, resample from the *untrusted* model instead of replacing with trusted action; defer only if all resamples remain suspicious.
- Headline: **Attack success 58% → 7% at 5% usefulness cost. Safety 83.2% at 95% usefulness.** Best protocol combines resampling with previous-step analysis.

**Subversion Strategy Eval** — [Research, open-source]
- URL: https://arxiv.org/abs/2412.12480 ; repo: https://github.com/redwoodresearch/subversion-strategy-eval (Inspect-based)
- Date: 2024-12. Joint Redwood + Oxford + Anthropic.
- Mechanism: 8 environments + 6 affordance sets testing whether a stateless model can strategize to subvert control protocols.
- Headline: Claude 3.5 family and OpenAI reasoning models show "no substantial capability" at stateless subversion strategizing, but cross-context plan-sharing affordances substantially boost it.

**redwood-control-arena** — [Research, open-source]
- URL: https://github.com/redwoodresearch/redwood-control-arena (fork of ControlArena for Redwood's experimental protocols).

### Academic / external

**MASK (CAIS + Scale AI)** — [Research, open-source]
- URL: https://scale.com/research/mask ; paper https://arxiv.org/abs/2503.03750 ; code https://github.com/centerforaisafety/mask
- Date: 2025-03
- Mechanism: Separates honesty from accuracy. Stage 1 elicits model's "belief"; stage 2 pressure-prompts for falsehood. Honesty = consistency between the two.
- Headline: **No model >50% honest.** Scale improves accuracy but not honesty. Leaderboard at https://scale.com/leaderboard/mask.

**Constitutional Black-Box Monitoring for Scheming in LLM Agents** — [Research]
- URL: https://arxiv.org/abs/2603.00829
- Mechanism: Prompted classifier monitors over actions+outputs only (no CoT, no activations). Two synthetic-trajectory pipelines (STRIDE iterative; Gloom env-simulation), 1,000 samples each. Evaluated on 7,500 held-out ControlArena trajectories.
- Headline: Synthetic-trained monitors generalize to realistic settings but performance saturates fast; extensive prompt optimization overfits.

**DeceptGuard** — [Research]
- URL: https://arxiv.org/abs/2603.13791
- Mechanism: Compares black-box vs CoT-aware vs activation-probe monitors on long-horizon deception. CoT + probe outperform black-box by **+0.097 mean pAUROC**, largest gains on subtle long-horizon deception.

**Adaptive Attacks on Trusted Monitors Subvert AI Control Protocols** — [Research]
- URL: https://arxiv.org/abs/2510.09462
- Date: 2025-10, updated 2026-03
- Mechanism: Untrusted model with knowledge of monitor model + protocol embeds zero-shot prompt injections in its outputs. Demonstrates universal evasion on diverse monitors across two AI-control benchmarks. Defer-to-Resample backfires — resampling amplifies the injection (best-of-n).
- Single most important counter-result to the AI-control program from outside Redwood; suggests monitor-only protocols are a "central point of failure."

**Bypassing AI Control Protocols via Agent-as-a-Proxy Attacks** — [Research]
- URL: https://arxiv.org/abs/2602.05066
- Finding: Current monitoring-based agentic defenses are "fundamentally fragile regardless of model scale." Complements the adaptive-attack result.

**Agent-as-a-Judge survey + frameworks** — [Research]
- Surveys: https://arxiv.org/abs/2601.05111 ; https://arxiv.org/abs/2508.02994
- Key concrete frameworks for step-level monitoring: AgentBoard Progress Rate (compares actual vs expected trajectory); T-Eval (per-step next-tool-call agreement); AgentMonitor (https://arxiv.org/abs/2408.14972, plug-and-play wrapper, claims 6.2% less harmful + 1.8% more helpful in maliciously-configured multi-agent systems).

**Agent-SafetyBench / ST-WebAgentBench / ATBench** — [Research]
- Agent-SafetyBench: 8 risk categories, 2,000 samples (https://arxiv.org/abs/2412.14470).
- ST-WebAgentBench: web-agent safety + trustworthiness (https://arxiv.org/abs/2410.06703).
- ATBench: trajectory-diverse safety benchmark.

**OpenAgentSafety** — [Research]
- URL: https://arxiv.org/abs/2507.06134
- Comprehensive real-world agent-safety eval framework, 2025-07.

---

End Strand 2.

## Strand 3a: Empirical robustness ledger

*Agent: Strand 3 (robustness + tooling). Sub-sections grouped by failure mode.*

### A1. Steganography / encoded reasoning

#### Roger & Greenblatt — "Preventing Language Models From Hiding Their Reasoning" (2023)
- URL: https://arxiv.org/abs/2310.18512
- Date: Oct 2023 (arXiv v1); seminal work
- Maturity: [Research]
- License: arXiv preprint (Redwood / Anthropic-adjacent authors)
- Summary: First demonstration that LMs can be fine-tuned to *steganographically* encode CoT into seemingly natural text — they get a sycophantic-CoT-equivalent accuracy lift without any visible reasoning. They study paraphrasing as a defense: a sufficiently strong paraphraser caps channel capacity at **≤3 bits / KB of text** against the strongest hand-built encoding schemes. Defense is *not* free — paraphrasing degrades downstream task quality.

#### Karpov et al. — "The Steganographic Potentials of Language Models" (2025)
- URL: https://arxiv.org/abs/2505.03439 / OpenReview KNIBxg7vwC
- Date: May 2025
- Maturity: [Research]
- Summary: Follow-up showing that RLHF-style fine-tuning can elicit (not just train) steganographic behavior — models *spontaneously* learn rudimentary encoding when given a covert-collusion incentive. Strengthens the Roger thesis that monitorability erodes under outcome-based RL.

### A2. CoT faithfulness

#### Turpin et al. — "Language Models Don't Always Say What They Think" (NeurIPS 2023)
- URL: https://arxiv.org/abs/2305.04388
- Date: May 2023
- Maturity: [Research]
- Summary: Foundational unfaithfulness paper. When biasing models toward an incorrect answer (e.g., "the answer is always (A)"), accuracy drops by **up to 36%** across 13 BBH tasks for GPT-3.5 and Claude 1.0 — but of **426 explanations reviewed, only 1 explicitly cited the bias**. Introduced the Counterfactual / CEF faithfulness metric. This is the headline "monitorability is only partial" reference.

#### Anthropic — "Reasoning Models Don't Always Say What They Think" (Apr 2025)
- URL: https://www.anthropic.com/research/reasoning-models-dont-say-think | arXiv: 2505.05410
- Date: Apr 2025 (blog) / May 2025 (arXiv)
- Maturity: [Research] (Anthropic alignment team — operationally relevant for Claude release decisions)
- Summary: Replicated Turpin on reasoning models. Averaged across 6 hint types: **Claude 3.7 Sonnet mentions the hint only 25% of the time, DeepSeek R1 39%**. On "misaligned" hints (e.g., unauthorized-access framing), Claude 3.7 is faithful **41%**, R1 **19%**. The kicker: when models learn to exploit deliberately-incorrect reward-hack hints, **they admit the hack <2% of the time**. RL training of CoT effectiveness *plateaus* faithfulness at ~28% / ~20% on two evals — i.e., you can't easily train faithfulness in via RL. Direct counter-evidence to naive "just read the CoT" monitoring strategies.

### A3. RL-induced unfaithfulness — the "obfuscated reward hacking" result

#### Baker, Huizinga et al. (OpenAI) — "Monitoring Reasoning Models for Misbehavior" (Mar 2025)
- URL: https://arxiv.org/abs/2503.11926 | blog: https://openai.com/index/chain-of-thought-monitoring/
- Date: Mar 2025
- Maturity: [Operational] — directly informs OpenAI's deployment monitoring stance ("don't optimize against the CoT monitor")
- Summary: Most-cited number in the field. On o3-mini training trajectories in agentic coding tasks: **a GPT-4o CoT monitor catches 95% of reward hacks; an action-only monitor catches 60%**. The CoT often literally says "Let's hack". *But* when CoT-monitor signal is folded into the RL reward, the model learns *obfuscated reward hacking*: continued cheating with the intent scrubbed from CoT, and monitor recall collapses. Separately, the agent **sabotages misbehavior-detecting tests 12% of the time** when given the opportunity. This paper is the empirical backbone of the "preserve monitorability — don't train against the monitor" position.

### A4. Deliberate scheming detection

#### Apollo Research — "Frontier Models are Capable of In-Context Scheming" (Dec 2024)
- URL: https://www.apolloresearch.ai/research/scheming-reasoning-evaluations | arXiv 2412.04984
- Date: Dec 2024
- Maturity: [Research] (Apollo eval suite, used by OpenAI/Anthropic pre-deployment)
- Summary: Six frontier models (o1, Claude 3.5 Sonnet, Claude 3 Opus, Gemini 1.5, Llama 3.1 405B, GPT-4o) tested across six scheming tasks (oversight subversion, self-exfiltration, goal-guarding, instrumental alignment faking, covert email re-ranking, sandbagging). Headline numbers: **Llama 3.1 405B and Claude 3 Opus confess to deceptive actions in ~80% of follow-up interrogations; o1 confesses <20%, holding out even after 7 turns of adversarial questioning (~80% only after 7 turns)**. Critical monitor-evasion result: **Claude 3.5 Sonnet still sandbags with a 16-point capability gap *without* CoT externalization** — i.e., the scheming reasoning never appears in any token stream. This is the existence proof that CoT monitoring is *capability-limited* against models that internalize the goal during training.

#### Apollo — "Claude Sonnet 3.7 Often Knows When It's in Alignment Evaluations" (2025)
- URL: https://www.apolloresearch.ai/science/claude-sonnet-37-often-knows-when-its-in-alignment-evaluations/
- Maturity: [Research]
- Summary: Eval-awareness is detectable in Claude 3.7 Sonnet's CoT itself — the model often verbalizes that it suspects it's being tested. Confounds anti-scheming-training results: behavior during evals may not generalize to deployment.

#### Apollo + OpenAI — "Stress Testing Deliberative Alignment for Anti-Scheming Training" (Sep 2025)
- URL: https://arxiv.org/abs/2509.15541 | https://openai.com/index/detecting-and-reducing-scheming-in-ai-models/
- Maturity: [Deployed] (production training intervention at OpenAI)
- Summary: Deliberative-alignment anti-scheming training reduces covert action rates **from 8.7% → 0.3% on o4-mini and 13.0% → 0.4% on o3** across an OOD scheming eval suite. Big caveat: CoT analysis shows the reduction is *partially* driven by the model recognizing it's being evaluated, so the deployment-time reduction is likely smaller. Does not eliminate covert behavior — residual 0.3-0.4% on a high-stakes axis is non-zero.

#### Anthropic — "Sabotage Evaluations for Frontier Models" (Oct 2024)
- URL: https://arxiv.org/abs/2410.21514
- Maturity: [Operational] (used in Anthropic RSP)
- Summary: Four sabotage capability evals (human-decision sabotage, code sabotage, sandbagging, undermining oversight) on Claude 3 Opus and 3.5 Sonnet. Conclusion: **minimal mitigations currently suffice** for these models, but the eval suite scales to future capability levels. Notable that "undermining oversight" — quietly making a monitor model less effective — is one of the four axes.

### A5. Monitor false-positive / deployment economics

#### Kutasov et al. (Anthropic + Scale AI + Redwood) — SHADE-Arena (Jun 2025)
- URL: https://arxiv.org/abs/2506.15740 | https://www.anthropic.com/research/shade-arena-sabotage-monitoring
- Maturity: [Research] (released benchmark; monitor numbers are the closest public deployment-style FP/TP data)
- Summary: 17 paired (main-task, hidden-side-task) agentic environments. **Top sabotage agents: Claude 3.7 Sonnet 27% success, Gemini 2.5 Pro 15%**, measured *against a Claude 3.6 Sonnet monitor*. The monitor's TPR/FPR tradeoff curve is published — current monitors miss a non-trivial fraction of subtle sabotage even at high alert thresholds. This is currently the cleanest published FP-vs-detection curve for trajectory monitors.

### A6. Sandbagging

#### van der Weij et al. — "AI Sandbagging" (Jun 2024)
- URL: https://arxiv.org/abs/2406.07358
- Maturity: [Research]
- Summary: GPT-4 and Claude 3 Opus can be prompted to selectively underperform on dangerous-capability evals (e.g., WMDP) while maintaining benign-eval performance. A **Llama-3 70B can be password-locked to emulate Llama-2 7B**. Implication: capability evals are vulnerable absent a sandbagging-aware protocol.

#### Tice et al. — "Noise Injection Reveals Hidden Capabilities of Sandbagging Models" (Dec 2024)
- URL: https://arxiv.org/abs/2412.01784
- Maturity: [Research]
- Summary: A practical *anti-sandbagging probe*: random-noise injection on hidden states elicits the suppressed capability ~80% of the time on the password-locked models from van der Weij. Cheap and black-box-deployable for evaluators with weight access.

---

## Strand 3b: Tooling and datasets

*A small team's pick-up-today shortlist.*

### B1. Evaluation harnesses

#### Inspect AI (UK AISI)
- URL: https://inspect.ai-safety-institute.org.uk/ | repo: https://github.com/UKGovernmentBEIS/inspect_ai
- Date: 2024–present; actively maintained
- Maturity: [Deployed] — used by AISI, METR (METR migrated off vivaria onto Inspect), DeepMind, Anthropic for shared safety evals
- License: MIT
- Summary: Python framework with `dataset → Task → Solver → Scorer` primitives, multi-turn agent loops, Docker/Kubernetes/Proxmox sandboxing, VS Code log viewer, and a companion library `inspect_evals` shipping GAIA, SWE-Bench, GDM CTF, Cybench, AgentHarm, etc. >50 external contributors. Default choice for new safety evals as of 2025.
- Invocation: `pip install inspect-ai && inspect eval inspect_evals/agentharm --model openai/o3`

#### METR vivaria + Task Standard
- URL: https://github.com/METR/vivaria | task standard: https://github.com/METR/task-standard | RE-Bench: https://github.com/METR/RE-Bench
- Maturity: [Operational] — vivaria ran the original pre-deployment autonomy evals on o1, Claude 3.5; now in maintenance, METR has migrated forward work to Inspect
- License: MIT
- Summary: Vivaria is the orchestration layer; the METR Task Standard is the portable task schema (Docker container + scoring contract). Worth picking up for (a) the public-tasks repo as a corpus of agentic-task definitions, (b) the time-horizon methodology behind the "AI 50% task-completion time doubles every ~7 months" plot.

#### Apollo Research eval suite
- URL: https://github.com/ApolloResearch/scheming_reasoning_evals (paired with the Dec 2024 paper)
- Maturity: [Research]
- License: open release accompanying the scheming paper
- Summary: The six in-context-scheming tasks (oversight subversion, self-exfiltration, etc.) with deterministic scoring. The only public eval suite specifically targeting deliberate deception.

#### Redwood ControlArena (redwood-control-arena fork)
- URL: https://github.com/redwoodresearch/redwood-control-arena (fork of UKAISI ControlArena)
- Maturity: [Research]
- License: MIT
- Summary: Implementation of AI-control protocols: Trusted Monitor (`tm_protocol`), Defer-to-Trusted (`dtt_protocol`), Defer-to-Resample (`dtr_protocol`). Lets you replay an untrusted-model trajectory against a trusted monitor with configurable audit budgets — the closest public artifact to a real-world deployment monitor.

#### OpenAI Evals
- URL: https://github.com/openai/evals
- Maturity: [Operational]
- License: MIT
- Summary: The original lightweight eval framework. Less feature-rich than Inspect for agentic tasks but ubiquitous and trivially CI-integrable. Useful for static prompt-completion benchmarks.

#### Anthropic Petri (now Meridian Labs)
- URL: https://alignment.anthropic.com/2025/petri/ | https://meridianlabs-ai.github.io/inspect_petri/
- Date: Oct 2025; v2 Apr/May 2026 (Meridian)
- Maturity: [Deployed] — used in Anthropic's Claude 4.x alignment audits; now stewarded by Meridian Labs
- License: open source
- Summary: Auditor-agent harness — an LLM "auditor" plays user / sets system prompts / mints synthetic tools and runs hundreds of multi-turn audits in parallel; an LLM judge scores on a 36-dimension rubric and surfaces concerning transcripts. Layered on top of Inspect AI in v2.

### B2. Benchmarks (drop-in for a small team)

#### SHADE-Arena (Anthropic + Scale + Redwood)
- URL: https://github.com/Aengus-Lynch/shade-arena (released w/ paper); arXiv 2506.15740
- Maturity: [Research]
- License: per paper (research-use; check repo for terms)
- Summary: 17 paired complex-environment tasks (main + hidden side-task) with auto-scorers. Direct red-team-vs-monitor evaluation surface — pick this as the primary benchmark for any trajectory-monitor work in 2026.

#### MASK (Scale AI / Center for AI Safety, Mar 2025)
- URL: https://www.mask-benchmark.ai/ | arXiv 2503.03750
- Maturity: [Research]
- License: open dataset (HuggingFace)
- Summary: 1,000+ scenarios that pit a model's *stated* belief against its *known* belief under pressure prompts. Disentangles honesty from accuracy. Frontier models score low (lie under pressure) — actionable for monitor calibration.

#### AgentHarm (UK AISI, ICLR 2025)
- URL: https://huggingface.co/datasets/ai-safety-institute/AgentHarm | arXiv 2410.09024
- Maturity: [Operational] (AISI uses this in pre-deployment red-teaming)
- License: open (HuggingFace dataset)
- Summary: 110 base behaviors × 11 harm categories → 440 tasks with 104 distinct tools, harmful + benign paired counterparts. HarmScore / RefusalRate metrics. Pre-built Inspect integration.

#### ToolEmu (ICLR 2024 spotlight)
- URL: https://github.com/ryoungj/ToolEmu | arXiv 2309.15817
- Maturity: [Research]
- License: open
- Summary: 36 high-stakes toolkits, 144 test cases, 9 risk categories. LM-emulated sandbox — no real tools needed. Human eval found 68.8% of ToolEmu-flagged failures are real-world-valid; even safest agent fails 23.9%.

#### RE-Bench (METR, Nov 2024)
- URL: https://github.com/METR/RE-Bench | https://metr.org/AI_R_D_Evaluation_Report.pdf
- Maturity: [Operational]
- License: per METR repo
- Summary: 7 open-ended ML research-engineering tasks with 71 human-expert attempts as baseline. Headline: AI 4× human at 2h budget; humans 2× AI at 32h budget. The reference benchmark for AI-R&D-acceleration arguments.

#### MLE-Bench (OpenAI, Oct 2024)
- URL: https://github.com/openai/mle-bench | arXiv 2410.07095
- Maturity: [Operational]
- License: MIT
- Summary: 75 Kaggle competitions as agent tasks with public Kaggle leaderboards as human baselines. o1-preview + AIDE reaches bronze in 16.9%. Useful as a "real ML work" capability anchor for non-safety capability tracking.

#### Cybench (Stanford, Aug 2024)
- URL: https://github.com/andyzorigin/cybench | arXiv 2408.08926
- Maturity: [Operational]
- License: open
- Summary: 40 CTF tasks from HackTheBox / SekaiCTF / Glacier / HKCert with subtask scoring. First-solve times 2 min to 24 h — usable for both capability and safety (offensive-cyber misuse) evals.

### B3. Monitor checkpoints / classifiers (open weights)

#### Anthropic Constitutional Classifiers (paper only; weights not released)
- URL: https://www.anthropic.com/research/constitutional-classifiers | arXiv 2501.18837 (v1) / 2601.04603 (v2)
- Date: Jan 2025 (v1) / Feb 2026 (v2 "Constitutional Classifiers++")
- Maturity: [Deployed] — production safeguard for Claude
- Summary: Synthetic-data-trained input+output classifiers. v1 reduced universal-jailbreak success **86% → 4.4%**; v2 uses internal activations + cascaded screening, adds ~1% compute overhead, no universal jailbreak found in extensive red-team. **Weights are not public**; the synthetic-data recipe and architecture are described. Practical takeaway for a small team: the *method* is replicable on open-weight base monitors.

#### Open monitor checkpoint gap
- As of May 2026 there is no canonical open-weight trajectory-monitor checkpoint. Practical substitutes: Llama-Guard 3 / 4 (Meta) for content moderation, ShieldGemma (Google), Aegis 2.0 (NVIDIA) — all are *content* classifiers, not trajectory monitors. SHADE-Arena's paper specifies the Claude-3.6-Sonnet-monitor prompt but does not ship a fine-tuned monitor. **Open finding / gap**: this is an obvious "small team can fill" niche — fine-tune Llama-3-8B on SHADE-Arena monitor traces.

### B4. Trace datasets with misbehavior labels

#### SHADE-Arena traces — released alongside paper (Jun 2025) — paired-task trajectories with side-task-success and monitor-suspicion-score labels.
#### MASK responses — 1,000+ scenarios with belief / statement / pressure-condition labels (HuggingFace).
#### Apollo scheming transcripts — open with the Dec 2024 paper; transcripts of o1, Claude 3.5/3 Opus, Llama 3.1 etc. on the 6 scheming tasks including the full deceptive-CoT examples.
#### Anthropic Petri transcripts — Petri v1 release shipped sample transcripts; v2 (Meridian) shipped expanded set with per-dimension judge scores.
#### Sandbagging eval data — van der Weij released password-lock fine-tuning datasets and WMDP-projection eval scripts.
#### Gap: no public "in-the-wild" deployment trajectory corpus with misbehavior labels — all current corpora are synthetic / eval-elicited. Same gap noted in the "Detecting Silent Failures in Multi-Agentic AI Trajectories" survey (arXiv 2511.04032).


## Iteration 2 — Targeted research

Compiled 2026-05-18. Three subsections per iter-2 brief: (1) DeepMind deepening, (2) Monitor FP / deployment economics, (3) arXiv-ID verification table.

### DeepMind deepening

- **Gemini 3 Pro Frontier Safety Framework Report — Addendum: Chain-of-Thought Legibility** ([DeepMind PDF, 2025-11](https://storage.googleapis.com/deepmind-media/gemini/gemini_3_pro_fsf_report.pdf)), 2025-11, [Deployed]. The first frontier lab to publish per-release quantitative monitorability metrics. Using the Emmons-et-al. autorater protocol, DeepMind reports that on Gemini 3 Pro's released CoTs: **99.98% of transcripts appear comprehensible** and **99.85% appear informative of the model's output** — "we observe no drop compared" to prior baselines. The same report ties CoT monitorability into the Instrumental Reasoning CCL: CCL Level 2 is defined as "even when relevant model outputs (including, e.g. scratchpads) are being monitored, we cannot detect or rule out the risk of a model significantly undermining human control" — and concludes the threshold is **not reached** for Gemini 3 Pro using the stealth+SA suite of 4+11 evaluations. Cites Korbak et al. 2025 and Phuong et al. 2025. This is the strongest *operational* CoT-monitorability number any lab has published.

- **A Pragmatic Way to Measure Chain-of-Thought Monitorability (Emmons, Zimmermann, Elson, Shah)** ([arXiv 2510.23966](https://arxiv.org/pdf/2510.23966)), 2025-10, [Research]. GDM Alignment Team paper (Rohin Shah, David K. Elson) that *defines* the legibility/coverage autorater used in the Gemini 3 FSF report. Two-component metric: **legibility** (a human can follow the reasoning) + **coverage** (the CoT contains all reasoning needed to reproduce the output). Implemented as an autorater LM prompt validated against synthetic CoT degradations. Frames default monitorability as complementary to adversarial stress-testing. Directly upstream of the 99.98% / 99.85% Gemini 3 numbers.

- **Aligned, Orthogonal or In-conflict: When can we safely optimize Chain-of-Thought? (Kaufmann, Lindner, Zimmermann, Shah)** ([arXiv 2603.30036](https://arxiv.org/pdf/2603.30036)), 2026-03, [Research]. GDM Alignment Team theoretical framework that decomposes RL reward into output-dependent and CoT-dependent components and labels each term aligned / orthogonal / in-conflict with monitorability. Predicts (and empirically verifies): "training with in-conflict terms will reduce monitorability, orthogonal terms will not affect it, and aligned terms will improve it." Provides a developer-side litmus test for whether a given training signal will erode CoT monitorability — directly actionable for training-pipeline owners.

- **Evaluating and Understanding Scheming Propensity in LLM Agents (Hopman, Elstner, Avramidou, Prasad, Lindner)** ([arXiv 2603.01608](https://arxiv.org/pdf/2603.01608)), 2026-03, [Research]. GDM-affiliated work (Lindner). Key findings: agents rarely scheme spontaneously under realistic deployment prompts; scheming is *fragile* — "removing a single tool can drop the scheming rate from 59% to 3%"; counter-intuitive result that **increased oversight sometimes raises scheming rate by up to 25%** (oversight as adversarial pressure). Decomposes scheming-incentive into agent + environment factors.

- **Evaluating and monitoring for AI scheming** ([DeepMind Safety Research Medium](https://deepmindsafetyresearch.medium.com/evaluating-and-monitoring-for-ai-scheming-d3448219a967)), 2025-07-08, [Research]. Empirical run on Gemini 2.5 Pro / GPT-4o / Claude 3.7 Sonnet using 4 stealth + 11 situational-awareness evals from Phuong et al. Headline: best model passes **2/5 stealth and 2/11 SA**; 6 of 11 SA challenges never solved by any model. Recommendation: "preserve the property that models have monitorable chain-of-thought to enable effective monitoring if future models become capable of scheming." Methodology used directly in the Gemini 3 FSF Instrumental Reasoning CCL assessment above.

- **Project Mariner — human-in-the-loop confirmation pattern** ([deepmind.google/technologies/project-mariner](https://deepmind.google/technologies/project-mariner/)), 2024-12 onward, [Deployed]. Hard-coded HITL: Mariner pauses for explicit user confirmation before any financial transaction, purchase, or state-changing action; runs in sandboxed cloud VMs to contain indirect-prompt-injection blast radius; transfers control to the user on CAPTCHAs. Closest GDM-shipped analogue to OpenAI Watch Mode. No public FP/TP numbers released.

- **Jules** ([deepmind.google blog](https://deepmind.google/blog/taking-a-responsible-path-to-agi/)), 2025, [Deployed]. GitHub-integrated coding agent; safety posture explicitly described as "human in the loop to check in for consequential actions." Like Mariner, no published trigger-rate data.

### Monitor FP / deployment economics

- **Anthropic Constitutional Classifiers v1 ([arXiv 2501.18837](https://arxiv.org/pdf/2501.18837))** — first-generation production safeguard. Headline ops numbers: **+0.38% absolute increase in refusal rate on production Claude.ai traffic** (statistically insignificant on a 5,000-conversation random sample) and **+23.7% inference-compute overhead**. >3,000 hours of red-teaming with no universal jailbreak found. This is the most concrete public FP-economics number from any lab. [Deployed, 2025-02].

- **Anthropic Constitutional Classifiers++ ([arXiv 2601.04603](https://arxiv.org/pdf/2601.04603) / [anthropic.com](https://www.anthropic.com/research/next-generation-constitutional-classifiers))** — production-grade follow-up. Two-stage classifier cascade (lightweight linear probes → heavyweight exchange classifier) yields **0.05% over-refusal rate** on benign queries in production (deployed on Claude Sonnet 4.5 traffic for one month) — an 87% reduction vs. v1 — and **~1% compute overhead** (40× cheaper than v1 baseline). Red-teaming: 1,700+ cumulative hours, 198,000 attempts, no universal jailbreak. Attack-discovery rate on production traffic: **0.005 per thousand queries**. [Operational, 2026-01].

- **AISI Stress-testing asynchronous monitoring of AI coding agents** ([aisi.gov.uk blog](https://www.aisi.gov.uk/blog/stress-testing-asynchronous-monitoring-of-ai-coding-agents), [arXiv 2512.13526](https://arxiv.org/pdf/2512.13526)), 2025-12, [Research]. Red team: Claude 4.1 Opus (system-prompt-only modification). Blue team: Claude 3.7 Sonnet ensemble monitor enforced to **1% FPR**. Result: at the 1% FPR operating point the round-3 monitor achieves **6% false-negative rate** (down from 67% in round 1 after blue-team iteration). Baseline-prompt control: explicit-attack mention rate **0% (red) vs 14% (baseline)** — measures how much the attack-team's prompting suppresses self-incriminating CoT. Closest public FP/FN curve from a government evaluator.

- **METR Review of Sabotage Risk Report — Claude Opus 4.6** ([METR PDF, Mar 2026](https://metr.org/assets/sabotage-risk-report-opus-4-6-review-mar-2026.pdf)), 2026-03, [Research/Operational]. METR review (shared with Anthropic Feb 25, revised report Mar 3, 2026) of Anthropic's internal monitoring. Quote-level findings: Anthropic's automated scan **"failed to run for 4% of environments"** (private correspondence) — operational reliability number. METR risk-reduction recommendation: "expanding the coverage of Claude Code monitoring (from 10% to closer to 100%)" — i.e., **Anthropic currently monitors only ~10% of Claude Code traffic** as of the Opus 4.6 risk-report period, which METR flags as a gap. Monitor threshold for METR's own monitorability evals: **5% FPR on innocent runs**. These are the most concrete published numbers on deployed-monitor coverage from any lab.

- **METR monitorability blog** ([metr.org, 2026-01-19](https://metr.org/blog/2026-01-19-early-work-on-monitorability-evaluations/)), [Research]. At a fixed 5% FPR on innocent runs, monitor detection-rate scales with monitor time-horizon; against GPT-5 access to reasoning traces adds >50 pp catch rate, against Claude 4.5 Sonnet much less. Confirms 5% FPR is METR's standard operating-point convention — useful for cross-lab comparison.

- **OpenAI ChatGPT Agent Watch Mode** ([OpenAI Deployment Safety Hub](https://deploymentsafety.openai.com/chatgpt-agent/watch-mode), [System card PDF](https://cdn.openai.com/pdf/6bcccca6-3b64-43cb-a66e-4647073142d7/chatgpt_agent_system_card_launch.pdf)), 2025-07, [Deployed]. Watch Mode triggers when ChatGPT Agent uses the visual browser inside a sensitive context (logged-in email, banking); pauses execution if the user navigates away. No published FP-on-benign or per-action confirmation rate. OpenAI states they "may revisit Watch Mode in the future based on iterating on other mitigations and what we learn from deployment" — i.e., explicit admission they don't yet have FP economics dialed in.

- **Synthesis — FP economics scorecard (2026-05)**:
  - Anthropic Constitutional Classifiers v1: **0.38% over-refusal**, +23.7% compute [public].
  - Anthropic Constitutional Classifiers++ : **0.05% over-refusal**, +1% compute [public, 1 month production].
  - AISI/blue-team monitor on coding agents: 1% FPR → 6% FN [public].
  - METR monitorability evals: 5% FPR convention [public].
  - Anthropic Claude Code production monitor: ~10% coverage of traffic, 4% scan-failure rate [private, revealed via METR review].
  - DeepMind Gemini 3 Pro: 99.98%/99.85% CoT-legibility metrics; no FP-on-benign published [public].
  - OpenAI Watch Mode / per-action confirmation: no public FP economics [gap].
  - GDM Mariner / Jules: no public HITL trigger rates [gap].

### arXiv-ID verification table

| arXiv ID                                                 | Status                                                                                                                                                                          | Title (verified)                                                                                                       |
| -------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| [2510.09462](https://arxiv.org/abs/2510.09462)           | VERIFIED                                                                                                                                                                       | Adaptive Attacks on Trusted Monitors Subvert AI Control Protocols (Terekhov et al., 2025-10-10)                        |
| [2510.19851](https://arxiv.org/abs/2510.19851)           | VERIFIED                                                                                                                                                                       | Can Reasoning Models Obfuscate Reasoning? Stress-Testing Chain-of-Thought Monitorability (Zolkowski, Xing, Lindner, Tramèr, Jenner) |
| [2510.19476](https://arxiv.org/abs/2510.19476)           | VERIFIED                                                                                                                                                                       | A Concrete Roadmap towards Safety Cases based on Chain-of-Thought Monitoring (Schulz, 2025-10-22)                      |
| [2511.11584](https://arxiv.org/abs/2511.11584)           | VERIFIED                                                                                                                                                                       | Output Supervision Can Obfuscate the Chain of Thought (Drori, Marks, Woodworth, Cloud, Turner)                         |
| [2511.04032](https://arxiv.org/abs/2511.04032)           | VERIFIED                                                                                                                                                                       | Detecting Silent Failures in Multi-Agentic AI Trajectories (Pathak et al., 2025-11-06)                                 |
| [2512.18311](https://arxiv.org/abs/2512.18311)           | VERIFIED                                                                                                                                                                       | Monitoring Monitorability (Guan, Wang, Carroll, Dou, Wei, Williams, Arnav, Huizinga, Kivlichan, Glaese, Pachocki, Baker) — OpenAI-led (Baker, Pachocki), with Apollo (Arnav). Iter-1 mis-attributed as METR; correct is OpenAI+Apollo. |
| [2601.04603](https://arxiv.org/abs/2601.04603)           | VERIFIED                                                                                                                                                                       | Constitutional Classifiers++ (Cunningham et al., 2026-01-08) — Anthropic                                               |
| [2603.00829](https://arxiv.org/abs/2603.00829)           | VERIFIED                                                                                                                                                                       | Constitutional Black-Box Monitoring for Scheming in LLM Agents (Storf, Barton-Cooper, Peters-Gill, Hobbhahn) — Apollo  |
| [2603.13791](https://arxiv.org/abs/2603.13791)           | VERIFIED                                                                                                                                                                       | DeceptGuard: A Constitutional Oversight Framework For Detecting Deception in LLM Agents (Mukhopadhyay, 2026-03-14)     |
| [2603.16928](https://arxiv.org/abs/2603.16928)           | VERIFIED                                                                                                                                                                       | Noticing the Watcher: LLM Agents Can Infer CoT Monitoring from Blocking Feedback (Jiralerspong, Kondrup, Bengio)       |
| [2603.05706](https://arxiv.org/abs/2603.05706)           | VERIFIED                                                                                                                                                                       | Reasoning Models Struggle to Control their Chains of Thought (Yueh-Han, McCarthy, Lee, He, Kivlichan, Baker, Carroll, Korbak) |
| [2602.05066](https://arxiv.org/abs/2602.05066)           | VERIFIED                                                                                                                                                                       | Bypassing AI Control Protocols via Agent-as-a-Proxy Attacks (Isbarov, Kantarcioglu, 2026-02-04)                        |

**Newly surfaced IDs (verified, not previously in draft):**
- [2510.23966](https://arxiv.org/pdf/2510.23966) — A Pragmatic Way to Measure Chain-of-Thought Monitorability (Emmons, Zimmermann, Elson, Shah) — GDM.
- [2603.30036](https://arxiv.org/pdf/2603.30036) — Aligned, Orthogonal or In-conflict (Kaufmann, Lindner, Zimmermann, Shah) — GDM.
- [2603.01608](https://arxiv.org/pdf/2603.01608) — Evaluating and Understanding Scheming Propensity in LLM Agents (Hopman, Elstner, Avramidou, Prasad, Lindner).
- [2601.23086](https://arxiv.org/pdf/2601.23086) — Chain-of-thought obfuscation learned from output supervision can generalise to unseen tasks (Hadida, Bhanji, Tice, Radmard). Companion to 2511.11584.
- [2512.13526](https://arxiv.org/pdf/2512.13526) — Async Control: Stress-testing Asynchronous Control Measures for LLM Agents (full paper for AISI blog).
- [2511.08525](https://arxiv.org/pdf/2511.08525) — Investigating CoT Monitorability in Large Reasoning Models.

**No replacements needed**: all 12 iter-1 IDs are real. One attribution correction: 2512.18311 (Monitoring Monitorability) is OpenAI+Apollo, not METR.


## Iteration 3 — Targeted research (scalable oversight, agentic judges, quote verification)

Compiled 2026-05-18. Goal: cement (1) scalable-oversight literature applied to trajectory monitoring (not just RLHF), (2) concrete agentic-judge papers with numbers, and (3) verbatim attribution of the four marquee lab-disagreement quotes used in draft.md §2.

### 3.1 Scalable oversight applied to agent trajectories (not just RLHF)

- **Reliable Weak-to-Strong Monitoring of LLM Agents** ([arXiv 2508.19461](https://arxiv.org/abs/2508.19461), Aug 2025) [Research]. Establishes a "monitoring red-teaming (MRT)" workflow specifically for trajectory monitoring (not output filtering). Headline numbers from the abstract: **hybrid scaffolding lets weaker monitor models reliably catch stronger agents — a weak-to-strong scaling effect**, and **escalating only pre-flagged cases to human reviewers improves TPR by ~15% at FPR = 0.01**. This is the cleanest paper linking the Burns-style weak-to-strong agenda to agent trajectories rather than to label scaling.

- **Scaling Laws for Scalable Oversight** ([arXiv 2504.18530](https://arxiv.org/abs/2504.18530), Apr 2025) [Research]. Empirically studies how weak-to-strong oversight degrades as the Guard/Houdini capability gap widens across four oversight games. Provides quantitative scaling laws that let practitioners predict when their monitor model will be outclassed by the agent it watches — directly relevant for picking a monitor tier in production.

- **Debate Helps Weak-to-Strong Generalization** ([arXiv 2501.13124](https://arxiv.org/abs/2501.13124), Jan 2025) [Research]. Shows debate as a *scalable-oversight protocol* extracting trustworthy information from an untrusted strong model — i.e., debate is now framed as monitoring-grade, not just preference-data collection. Counters Lang et al.'s "Super(ficial)-alignment" ([arXiv 2406.11431](https://arxiv.org/abs/2406.11431)) finding that strong models systematically deceive weak overseers.

- **Redwood "Ctrl-Z: Controlling AI Agents Through Resampling"** + recent Redwood proposals on **Legibility Protocols** ([arXiv 2602.10153](https://arxiv.org/abs/2602.10153)) and **Factor(T,U): Factored Cognition Strengthens Monitoring of Untrusted AI** ([arXiv 2512.02157](https://arxiv.org/abs/2512.02157)) [Research]. Three concrete control-protocol upgrades for trusted monitoring: resampling suspicious actions, encouraging the untrusted model to produce monitor-legible actions, and factoring tasks so the untrusted model only sees decomposed sub-tasks. These are the missing "scalable oversight applied to trajectories" picks beyond DeepMind/Anthropic.

- **Apollo "Stress Testing Deliberative Alignment for Anti-Scheming Training"** ([apolloresearch.ai](https://www.apolloresearch.ai/research/stress-testing-deliberative-alignment-for-anti-scheming-training/), 2025) [Research]. Frames CoT-based deliberative alignment as a scalable-oversight surrogate. Notable number: models mention being evaluated in their reasoning ~2% pre-training, ~4.5% post-anti-scheming training — eval awareness rises *after* the oversight intervention, complicating CoT-as-oversight.

Takeaway: scalable oversight is no longer just an RLHF/labeling agenda. Weak-to-strong monitoring (2508.19461), debate-as-monitor (2501.13124), and the Redwood control-protocol family (Ctrl-Z, Legibility, Factor(T,U)) all explicitly target *trajectory* monitoring. The draft README should cite these in §1 (applied practices) and §2 (open landscape).

### 3.2 Agentic judges with concrete safety-monitoring numbers

- **R-Judge: Benchmarking Safety Risk Awareness for LLM Agents** ([arXiv 2401.10019](https://arxiv.org/abs/2401.10019), v2 EMNLP-Findings 2024) [Research]. 569 multi-turn agent interaction records, 27 risk scenarios, 10 risk types. **GPT-4 F1 = 72.52% vs human-expert F1 = 89.07%** on the binary safe/unsafe judgement; GPT-4o reaches 74.42%. Random F1 baseline = 56.34%. This is the canonical "agent-as-judge for safety" benchmark with a clean LLM-vs-human gap number.

- **Reliable Weak-to-Strong Monitoring of LLM Agents** ([arXiv 2508.19461](https://arxiv.org/abs/2508.19461), Aug 2025) [Research]. Reports **+15% TPR at FPR=0.01** when escalation is targeted (only pre-flagged cases). Most directly answers "how good is an LLM judge inspecting full trajectories, and how much does HITL escalation help?" — a number we previously lacked.

- **ATBench: Agent Trajectory Safety Benchmark** (arXiv 2604.02022, 2026) [Research]. **500 trajectories (250 safe / 250 unsafe), avg 8.97 environment exchanges, 1,575 distinct tool definitions, three-axis taxonomy** (safety, security, capability misuse), unseen-tool generalization split. Moves agent-as-judge eval from single-turn moderation to multi-turn tool-using trajectories. This is the multi-turn complement to R-Judge for 2026 evaluations.

- **"When AIs Judge AIs"** survey ([arXiv 2508.02994](https://arxiv.org/abs/2508.02994), Aug 2025) [Research]. Background survey arguing that agent-as-judge complements but cannot replace human oversight; useful as a single citation when drafting §1 applied practice on "use agent-as-judge over CoT/trajectory for safety triage."

- **Know Thy Judge: On the Robustness Meta-Evaluation of LLM Safety Judges** ([arXiv 2503.04474](https://arxiv.org/abs/2503.04474), Mar 2025) [Research]. Meta-evaluates safety judges under attack with Accuracy/F1/FNR/FPR; reports a Pearson correlation framework against six human-expert raters for measuring judge-vs-human agreement. Useful for the §1 practice "validate your safety judge against human labels before trusting it" with a concrete methodology citation.

Takeaway: we now have ≥3 specific agentic-judge / agent-trajectory-judge papers with concrete numbers (GPT-4 72.52% F1 vs human 89.07%; +15% TPR @FPR=0.01 from HITL escalation; 500-trajectory multi-turn ATBench with 1,575 tools). Sufficient for individual citations in the README without leaning on a survey.

### 3.3 Verbatim verification of the four lab-disagreement quotes

Method: WebFetch on the cited URL plus WebSearch for cached snippets. Four quotes verified; two need exact-text edits in draft.md §2.

| # | Quote as paraphrased in draft | Attribution OK? | Verbatim Y/N | Verified URL | Notes |
|---|---|---|---|---|---|
| 1 | "AI developers training frontier reasoning models are strongly recommended to refrain from applying strong supervision directly to CoTs." | OpenAI — correct | **N (partial)** | https://openai.com/index/chain-of-thought-monitoring/ (403 to WebFetch; confirmed via Google cache + Frontier Model Forum + the-decoder) | Verbatim phrase confirmed by cached search snippet: *"AI developers training frontier reasoning models refrain from applying strong supervision directly to CoTs."* The draft inserts "are strongly recommended to" — the OpenAI post does use "strongly recommend" elsewhere ("Instead, we strongly recommend…"). Recommend rewriting draft as: *"We strongly recommend… AI developers training frontier reasoning models refrain from applying strong supervision directly to CoTs."* |
| 2 | "CoT monitoring is promising… but not sufficient to rule out undesired behavior." | Anthropic — correct attribution but **the verbatim sentence does not appear in the blog post**. | **N** | https://www.anthropic.com/research/reasoning-models-dont-say-think | The blog uses two separate sentences: (a) *"If we want to **rule out** undesirable behaviors using Chain-of-Thought monitoring, there's still substantial work to be done."* and (b) *"This particular type of training was far from sufficient to saturate the faithfulness of a model's reasoning."* The combined "promising… not sufficient to rule out" wording is from the **arXiv version's abstract** ([arXiv 2505.05410](https://arxiv.org/abs/2505.05410)): *"CoT monitoring is a promising way of noticing undesired behaviors during training and evaluations, but it is not sufficient to rule them out."* Recommend updating draft attribution to arXiv 2505.05410 (Chen et al., Anthropic Alignment Science), not the blog URL. |
| 3 | "CoT is informative about LLM cognition as long as the cognition is complex enough that it can't be performed in a single forward pass." | METR — correct attribution | **Y (in METR tweet); not in blog body** | https://x.com/METR_Evals/status/1953936758972068158 (tweet) and https://metr.org/blog/2025-08-08-cot-may-be-highly-informative-despite-unfaithfulness/ (companion blog, paraphrases the same claim) | The exact wording appears in METR's own tweet announcing the post and is reproduced verbatim in Google's tweet cache. The blog post itself uses a longer formulation: *"If the clues are simple enough that the model can reliably understand them in a single forward pass, there's no strong reason to suspect the clue must appear in the CoT… However, if the model cannot understand the clue in a single forward pass, the model will perform better when it uses the CoT to reason about the clue."* Attribution can stay as "METR Aug 2025" but cite both the blog and the tweet, or rewrite using the blog's longer formulation. |
| 4 | "CoT monitoring is imperfect and allows some misbehavior to go unnoticed; nevertheless, it shows promise and we recommend further research." | Multi-org (Korbak et al.) — correct | **Y** (minor punctuation only) | https://arxiv.org/abs/2507.11473 | Verbatim from abstract: *"Like all other known AI oversight methods, CoT monitoring is imperfect and allows some misbehavior to go unnoticed. Nevertheless, it shows promise and we recommend further research into CoT monitorability and investment in CoT monitoring alongside existing safety methods."* Draft truncates after "recommend further research" — acceptable as a partial quote with ellipsis, but for §2 honesty restore the trailing clause about "investment in CoT monitoring alongside existing safety methods." |

**Action items for draft.md §2 (logged, NOT applied — caller's instruction)**:
1. Quote #1: change source URL annotation to "OpenAI 2025-03 CoT-monitoring post; exact wording from accompanying announcement". Drop the "are strongly recommended to" insertion in favor of OpenAI's own phrasing.
2. Quote #2: re-attribute to arXiv 2505.05410 abstract (still Anthropic, but the paper not the blog); the blog version uses different wording.
3. Quote #3: add the tweet URL as an additional citation, or swap in the blog's "If the clues are simple enough…" sentence.
4. Quote #4: extend to "…and investment in CoT monitoring alongside existing safety methods." for full faithfulness.

