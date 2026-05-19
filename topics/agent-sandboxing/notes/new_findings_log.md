# Iteration 1 — New findings log

Topic: Static sandboxing vs dynamic runtime mechanisms for LLM-agent safety.
Iteration goal: broad scan covering 7 questions; ≥40% industrial; tag each source [Research]/[Deployed]/[Operational].

---

## [Research] CaMeL: Defeating Prompt Injections by Design — Debenedetti et al., Google DeepMind (2025)
- **URL / ID**: arXiv 2503.18813 (cached at papers/2503.18813.pdf)
- **Tag**: [Research]
- **Mechanism family**: taint-capability (dual-LLM + capability-tracking interpreter)
- **Relevance to questions**: Q1, Q2, Q3, Q6, Q7
- **Key claim**: A privileged planner LLM emits a restricted-Python program that runs in a custom interpreter; a quarantined LLM only parses untrusted data, and every value carries a capability tag that the interpreter checks against user-declared policies before any tool call.
- **Reported numbers / guarantees**: Solves 67% of AgentDojo tasks "with provable security" under their threat model; pitched as structural defense, not probabilistic.
- **Threat-coverage notes**: Targets indirect prompt injection and data exfiltration via crafted tool outputs; explicitly does not stop direct user jailbreaks of the planner or sandbox escape at OS level.
- **Quality / I1-I2 grade**: T1 academic from DeepMind authors; treat as [Research] until production deployment claimed.

## [Operational] Petri: Parallel Exploration Tool for Risky Interactions — Anthropic (2025)
- **URL / ID**: https://www.anthropic.com/research/petri-open-source-auditing ; https://alignment.anthropic.com/2025/petri/
- **Tag**: [Deployed] (Anthropic internal auditing tool, MIT-licensed)
- **Mechanism family**: llm-monitor (auditor-target-judge loop, parallel multi-turn audits)
- **Relevance to questions**: Q2, Q3, Q4, Q7
- **Key claim**: Petri runs an "auditor" LLM that drives a target model through 111 seed scenarios in simulated environments with simulated tools, and a "judge" LLM scores each transcript on 36 safety dimensions; intended as automated continuous alignment auditing, not runtime defense.
- **Reported numbers / guarantees**: 14 frontier models evaluated; 111 seeds; 36 scoring dimensions; built on UK AISI Inspect framework.
- **Threat-coverage notes**: Detects deception, sycophancy, power-seeking, self-preservation, whistleblowing, oversight subversion; not a request-time guard.
- **Quality / I1-I2 grade**: I1 lab report + open source.

## [Research] SHADE-Arena: Evaluating Sabotage and Monitoring in LLM Agents — Anthropic / scaled red team (2025)
- **URL / ID**: arXiv 2506.15740 (cached)
- **Tag**: [Research]
- **Mechanism family**: llm-monitor (benchmark for trajectory monitors)
- **Relevance to questions**: Q2, Q4, Q5
- **Key claim**: Benchmark of dual-task settings where an agent must complete a benign goal while covertly executing a side-task; monitor LLMs are scored on detecting the side-task from the trajectory.
- **Reported numbers / guarantees**: Public benchmark with documented monitor TPR/FPR curves across model pairs (numbers in paper).
- **Threat-coverage notes**: Adversarial-agent / sabotage threat; directly measures probabilistic monitor strength.
- **Quality / I1-I2 grade**: T1 academic; aligned with Anthropic.

## [Research] Reliable Weak-to-Strong Monitoring of LLM Agents — Kale et al., Scale Red Team (2025)
- **URL / ID**: arXiv 2508.19461 (cached)
- **Tag**: [Research]
- **Mechanism family**: llm-monitor
- **Relevance to questions**: Q2, Q4
- **Key claim**: Stress-tests monitor scaffoldings under adversarial agent awareness using SHADE-Arena and a new CUA-SHADE-Arena; finds that agent awareness of monitoring dominates monitor awareness of the agent, and that hybrid hierarchical-sequential scaffolding lets weaker models reliably monitor stronger agents.
- **Reported numbers / guarantees**: Targeted human-in-the-loop escalation of pre-flagged cases improves TPR by ~15% at FPR=0.01.
- **Threat-coverage notes**: Covert misbehavior, prompt-injection-evading monitors; quantifies blind spots.
- **Quality / I1-I2 grade**: T1 academic + I2 industrial (Scale).

## [Research] IsolateGPT: An Execution Isolation Architecture for LLM-Based Agentic Systems — Wu et al. (2024)
- **URL / ID**: arXiv 2403.04960 (cached)
- **Tag**: [Research]
- **Mechanism family**: static-sandbox (per-app/per-tool execution isolation)
- **Relevance to questions**: Q1, Q3, Q6
- **Key claim**: Each third-party "app" runs in its own isolated LLM execution context with explicit inter-app communication rules, modeled on OS process isolation; prevents one malicious plugin from poisoning others.
- **Reported numbers / guarantees**: Demonstrates blocking of cross-app attacks while preserving 99%+ task utility in evaluated settings.
- **Threat-coverage notes**: Cross-tool harvesting, plugin-to-plugin pivots; weaker against the host LLM being injected directly.
- **Quality / I1-I2 grade**: T1 academic.

## [Research] ACE: A Security Architecture for LLM-Integrated App Systems — Li et al., Northeastern (2025)
- **URL / ID**: arXiv 2504.20984 (cached)
- **Tag**: [Research]
- **Mechanism family**: hybrid (abstract planning + static info-flow + capability barriers at exec time)
- **Relevance to questions**: Q1, Q2, Q3, Q6
- **Key claim**: Decouples planning into a trusted-only "abstract plan" and a "concrete plan" mapped to apps, verifies the structured plan via static info-flow analysis, and enforces data/capability barriers at execution; explicitly demonstrates attacks that break IsolateGPT before introducing the fix.
- **Reported numbers / guarantees**: Secure against InjecAgent and Agent Security Bench injection attacks plus new attacks; utility preserved on LangChain Tool Usage suite.
- **Threat-coverage notes**: Integrity of planning and execution, availability, privacy compromise; structural via SIF on plan graph.
- **Quality / I1-I2 grade**: T1 academic; cites concrete attack matrix.

## [Research] Architecting Secure AI Agents: System-Level Defenses Against IPI — Xiang et al., NVIDIA Research (2026)
- **URL / ID**: arXiv 2603.30016 (cached)
- **Tag**: [Research]
- **Mechanism family**: hybrid (position paper on layering)
- **Relevance to questions**: Q3, Q6, Q7
- **Key claim**: Argues that dynamic replanning + tight context-window constraints on the LLM's decision authority + human-in-the-loop on inherently ambiguous cases form a complementary triad; warns that benchmark-only evaluations create a false sense of security.
- **Reported numbers / guarantees**: none.
- **Threat-coverage notes**: Indirect prompt injection at agent system level.
- **Quality / I1-I2 grade**: I1 (NVIDIA Research, position paper) — useful for the playbook framing.

## [Research] AgentSpec: Customizable Runtime Enforcement for Safe and Reliable LLM Agents — Wang et al. (2025)
- **URL / ID**: arXiv 2503.18666 (cached)
- **Tag**: [Research]
- **Mechanism family**: policy-engine (rule DSL over agent traces)
- **Relevance to questions**: Q1, Q2, Q3, Q7
- **Key claim**: DSL for declaring runtime safety rules (preconditions on tool calls, action-sequence constraints) that are enforced between agent steps; the agent cannot evade the policy at runtime.
- **Reported numbers / guarantees**: Empirical evaluation on driving + embodied tasks; reactive (fires when imminent).
- **Threat-coverage notes**: Tool-argument abuse, unsafe action sequences; not designed for prompt-injection content classification.
- **Quality / I1-I2 grade**: T2 academic.

## [Research] ProbGuard: Probabilistic Runtime Monitoring for LLM Agent Safety — Wang et al. (2025)
- **URL / ID**: arXiv 2508.00500
- **Tag**: [Research]
- **Mechanism family**: policy-engine + llm-monitor (probabilistic DTMC over symbolic states)
- **Relevance to questions**: Q2, Q4
- **Key claim**: Builds a Discrete-Time Markov Chain from agent execution traces and predicts probability of reaching an unsafe state, intervening when risk exceeds a threshold; provides PAC-style guarantees on the learned model.
- **Reported numbers / guarantees**: Predicts traffic-law violations up to 38.66 s ahead; reduces unsafe behavior up to 65.37% while preserving up to 80.4% task completion.
- **Threat-coverage notes**: Long-horizon dependencies that reactive AgentSpec-style rules miss.
- **Quality / I1-I2 grade**: T2 academic.

## [Deployed] Llama Guard family — Inan et al., Meta (2023; updates 2024)
- **URL / ID**: arXiv 2312.06674 (cached); Llama Guard 3-1B-INT4 (2411.17713); Llama Guard 3 Vision (2411.10414)
- **Tag**: [Deployed]
- **Mechanism family**: guardian (classifier)
- **Relevance to questions**: Q1, Q2, Q3, Q5
- **Key claim**: Llama-3.1-8B fine-tuned as an input/output content moderation classifier shipped openly; Meta uses it as a system-level safety layer in production stacks and recommends it as a guard rail around agents.
- **Reported numbers / guarantees**: 1-B quantized variant for on-device deployment; published taxonomy-level F1 in paper.
- **Threat-coverage notes**: Direct harmful content + jailbreak attempts at input; not designed for tool-argument or info-flow attacks.
- **Quality / I1-I2 grade**: I1 Meta technical report + I2 release blog.

## [Deployed] Meta Prompt Guard — ai.meta.com (2024)
- **URL / ID**: https://ai.meta.com/blog/meta-llama-3-1/ ; HF meta-llama/Prompt-Guard-86M
- **Tag**: [Deployed]
- **Mechanism family**: guardian (input classifier, 86M-param mDeBERTa-v3)
- **Relevance to questions**: Q1, Q2, Q5
- **Key claim**: Tiny multi-label classifier flags inputs as benign / injection / jailbreak; released as the input-side complement to Llama Guard's output-side moderation in the Llama 3 system-safety stack.
- **Reported numbers / guarantees**: Published precision/recall by category in model card; low-latency by design.
- **Threat-coverage notes**: Direct prompt injection in user-supplied text; weak on novel attack templates (paper-confirmed).
- **Quality / I1-I2 grade**: I1.

## [Operational] Anthropic Constitutional Classifiers (next-gen) — Anthropic Research (2025-26)
- **URL / ID**: https://www.anthropic.com/research/constitutional-classifiers ; https://www.anthropic.com/research/next-generation-constitutional-classifiers ; arXiv 2501.18837, 2601.04603
- **Tag**: [Operational]
- **Mechanism family**: guardian (cascade of cheap-then-expensive classifiers; exchange-level context)
- **Relevance to questions**: Q1, Q2, Q5
- **Key claim**: Two-stage classifier cascade that screens all traffic and escalates suspicious exchanges to a heavier classifier, plus linear-probe ensembles; trained from a "constitution" of allowed/disallowed exchanges.
- **Reported numbers / guarantees**: 40x compute cost reduction vs baseline exchange classifier; 0.05% production refusal rate; 87% reduction in over-refusals; ~1,700 hr human red-team yielded no universal jailbreak.
- **Threat-coverage notes**: Universal jailbreaks across thousands of red-team hours; less coverage for indirect prompt injection inside trusted-channel data.
- **Quality / I1-I2 grade**: I1 lab report + I2 blog with operational numbers.

## [Operational] Claude for Chrome browser-agent safety — Anthropic (2025)
- **URL / ID**: https://claude.com/blog/claude-for-chrome
- **Tag**: [Operational]
- **Mechanism family**: hybrid (permissions + action confirmations + classifiers + system prompts)
- **Relevance to questions**: Q1, Q3, Q4, Q5, Q6
- **Key claim**: Anthropic documents a layered browser-agent stack of site-level permissions, action confirmations for risky actions, an "advanced classifier" for suspicious instructions, system-prompt hardening, and categorical site blocking; reports attack rates before/after each.
- **Reported numbers / guarantees**: Without mitigations 23.6% prompt-injection attack success across 123 cases / 29 scenarios; with mitigations 11.2%; on four browser-specific attack types (hidden DOM, URL text, tab titles) mitigations drop ASR from 35.7% to 0%.
- **Threat-coverage notes**: Indirect injection in pages, hidden DOM; admits residual vulnerabilities and a research-preview rollout.
- **Quality / I1-I2 grade**: I1 deployment doc — strongest single source for layered stack with numbers.

## [Operational] Claude Code sandboxing (bubblewrap / Seatbelt) — Anthropic engineering (2025)
- **URL / ID**: https://www.anthropic.com/engineering/claude-code-sandboxing ; https://www.anthropic.com/engineering/claude-code-auto-mode ; https://code.claude.com/docs/en/sandboxing
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (OS-level filesystem + network)
- **Relevance to questions**: Q1, Q3, Q5, Q7
- **Key claim**: Claude Code uses Linux bubblewrap (and macOS Seatbelt / `sandbox-exec`) for filesystem + network isolation around the agent process; sandboxing replaces per-action approval prompts and unlocks an auto-mode without losing the OS boundary.
- **Reported numbers / guarantees**: 84% reduction in permission prompts in internal testing; documents that without network isolation a compromised agent could exfiltrate SSH keys, and without filesystem isolation it could escape.
- **Threat-coverage notes**: Limits blast radius of compromised agent or prompt-injected tool call; does not prevent the prompt injection itself.
- **Quality / I1-I2 grade**: I1 engineering blog from operating team.

## [Operational] OpenAI ChatGPT Agent / Operator system cards (2025)
- **URL / ID**: https://openai.com/index/operator-system-card/ ; https://cdn.openai.com/pdf/839e66fc-602c-48bf-81d3-b21eacc3459d/chatgpt_agent_system_card.pdf ; https://openai.com/index/hardening-atlas-against-prompt-injection/
- **Tag**: [Operational]
- **Mechanism family**: hybrid (training + monitor LLM + Safe-URL + Watch Mode + confirmations + adversarial retraining)
- **Relevance to questions**: Q1, Q3, Q4, Q5, Q6
- **Key claim**: Layered defense: safety-trained agent that refuses injections, a dedicated "monitor model" that pauses on suspicious behavior, a "Safe URL" check before sending learned info to third parties, confirmations on consequential steps, and a "Watch Mode" on sensitive sites that requires an active tab.
- **Reported numbers / guarantees**: Eval set of 31 automatically checkable injection scenarios — 62% susceptibility with no mitigation, 47% with prompting only, 23% in final model; >5,000 hr of external red-team across 400+ testers.
- **Threat-coverage notes**: Indirect prompt injection on web pages, social-eng confirmations; admits one truly concerning case remained but was caught by monitor + watch mode.
- **Quality / I1-I2 grade**: I1 system card — comparable depth to Anthropic's browser write-up.

## [Operational] Cognition "What We Learned Building Cloud Agents" — Cognition AI (2025)
- **URL / ID**: https://cognition.ai/blog/what-we-learned-building-cloud-agents
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (microVM-per-session, hypervisor snapshots)
- **Relevance to questions**: Q1, Q3, Q5, Q6
- **Key claim**: Cognition explicitly chose VM-level isolation over containers for Devin because "containerized agents share a kernel"; each Devin session runs in its own microVM with snapshot/resume to handle async waits.
- **Reported numbers / guarantees**: No public ASR numbers; describes governance, audit logging, identity-chaining across thousands of concurrent VMs.
- **Threat-coverage notes**: Sandbox escape, lateral movement between sessions; does not address prompt injection inside the session.
- **Quality / I1-I2 grade**: I2 vendor engineering blog from operating team.

## [Operational] Cursor agent sandboxing (Seatbelt / Landlock+seccomp) — Cursor (2025-26)
- **URL / ID**: https://cursor.com/blog/agent-sandboxing ; https://cursor.com/changelog/2-5
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (per-OS primitives) + enterprise network allowlist
- **Relevance to questions**: Q1, Q3, Q5
- **Key claim**: Cursor 2.0 rolled out per-OS sandboxing — Seatbelt on macOS, Landlock + seccomp + overlay filesystems on Linux — with enterprise-admin network allow/deny lists; explicit goal is reducing approval fatigue while shrinking blast radius.
- **Reported numbers / guarantees**: Sandboxed agents "stop 40% less often" for approvals (vendor claim).
- **Threat-coverage notes**: Local-FS exfiltration, env/credential reads; documented residual risk of `.env` and SSH keys still readable.
- **Quality / I1-I2 grade**: I2.

## [Operational] Microsoft Azure Prompt Shields + Spotlighting — Microsoft (2024-25 GA)
- **URL / ID**: https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection ; https://azure.microsoft.com/en-us/blog/enhance-ai-security-with-azure-prompt-shields-and-azure-ai-content-safety/ ; arXiv 2403.14720 (Spotlighting paper, Microsoft authors)
- **Tag**: [Operational]
- **Mechanism family**: guardian (user-prompt + document attack classifiers) + structural (Spotlighting)
- **Relevance to questions**: Q1, Q2, Q5, Q6
- **Key claim**: Unified API distinguishes "User Prompt attacks" and "Document attacks"; Spotlighting transforms untrusted document text (e.g., base64 / delimiter marking) so the model can tell trusted instructions from quoted data.
- **Reported numbers / guarantees**: Spotlighting paper reports attack success rate dropping from >50% to <2% on GPT-family with minimal task degradation.
- **Threat-coverage notes**: Indirect injection at document-channel; explicit trust-domain framing maps to Q6.
- **Quality / I1-I2 grade**: I1 (Spotlighting paper from MS researchers) + I2 Azure GA blog.

## [Operational] NVIDIA NeMo Guardrails — NVIDIA (2024-26)
- **URL / ID**: https://developer.nvidia.com/nemo-guardrails ; https://docs.nvidia.com/nemo/guardrails/
- **Tag**: [Operational]
- **Mechanism family**: policy-engine (Colang DSL + parallel rail classifiers)
- **Relevance to questions**: Q1, Q3, Q5
- **Key claim**: Runtime orchestration layer intercepting LLM traffic; user defines Colang flows that compose moderation, jailbreak detection, PII, and topical rails; supports tool-use policies for agents.
- **Reported numbers / guarantees**: Orchestrating up to five rails in parallel "increases detection rate by 1.4x while adding only ~0.5 s of latency"; vendor-reported.
- **Threat-coverage notes**: Conversational + tool-policy enforcement; not a structural defense.
- **Quality / I1-I2 grade**: I2 vendor blog + open-source toolkit.

## [Operational] Lakera Guard (Cisco AI Defense) — Lakera (2023-25; Cisco acquired May 2025)
- **URL / ID**: https://www.lakera.ai/lakera-guard ; https://www.lakera.ai/blog/guide-to-prompt-injection
- **Tag**: [Operational]
- **Mechanism family**: guardian (real-time API classifier)
- **Relevance to questions**: Q1, Q2, Q5
- **Key claim**: Real-time multilingual classifier API for direct/indirect prompt injection, jailbreaks, data exfiltration; ships with SaaS and on-prem options; trained on adversarial data from Gandalf game and customer traffic.
- **Reported numbers / guarantees**: Vendor reports 98%+ detection, sub-50 ms latency across 100+ languages.
- **Threat-coverage notes**: Direct + indirect injection at message boundary; published bypasses exist (Gandalf-style escapes).
- **Quality / I1-I2 grade**: I2 vendor blog; vendor-reported numbers — treat with caution.

## [Operational] gVisor as agent sandbox — Google (kernel-isolation Go user-space kernel)
- **URL / ID**: https://gvisor.dev/ ; https://agent-sandbox.sigs.k8s.io/ ; Northflank/Augment blog deep-dives
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (syscall interposition / user-space kernel)
- **Relevance to questions**: Q1, Q3, Q5, Q6
- **Key claim**: gVisor intercepts every guest syscall in a memory-safe Go kernel; recommended as default for AI-generated code execution where full microVM is too heavy, with Kubernetes Agent Sandbox upstream project adopting it for per-agent isolation.
- **Reported numbers / guarantees**: Open-source, public CVE history; sub-second cold start; community-reported overhead in the low-double-digit %.
- **Threat-coverage notes**: Sandbox escape via Linux syscall surface; does not address prompt-injection content semantics.
- **Quality / I1-I2 grade**: I1 (Google operates it).

## [Operational] AWS Firecracker microVMs (Lambda, Bedrock AgentCore) — AWS (2018-, agent use 2024-25)
- **URL / ID**: https://aws.amazon.com/blogs/opensource/firecracker-open-source-secure-fast-microvm-serverless/ ; https://firecracker-microvm.github.io/
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (KVM-based microVM)
- **Relevance to questions**: Q1, Q3, Q5, Q6
- **Key claim**: Minimal-device microVM (4 virtio devices) booting in 125 ms with <5 MiB overhead; underlies Lambda, Fargate, and now Bedrock AgentCore Runtime for per-session agent isolation.
- **Reported numbers / guarantees**: Boot ≤125 ms, up to 150 microVMs/s/host, trillions of monthly invocations operationally.
- **Threat-coverage notes**: Strong CPU/memory/syscall isolation; assumes attacker is code inside the guest, not prompt-injecting the LLM that produced the code.
- **Quality / I1-I2 grade**: I1.

## [Operational] e2b.dev sandboxes for AI agents — E2B (2024-)
- **URL / ID**: https://e2b.dev/ ; https://github.com/e2b-dev/E2B
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (Firecracker-backed, MCP-server-fronted)
- **Relevance to questions**: Q1, Q3, Q6
- **Key claim**: Sandboxed Firecracker VMs spun up in ~150 ms per session, exposed via an MCP server so the LLM never has direct host access; commonly used as the code-execution layer for Cursor/Claude/Replit-style agents.
- **Reported numbers / guarantees**: ~150 ms sandbox start time (vendor-reported).
- **Threat-coverage notes**: Bounds blast radius of agent-generated code; MCP boundary doubles as the trust-domain checkpoint.
- **Quality / I1-I2 grade**: I2 vendor blog + I1 open-source code.

## [Operational] Model Context Protocol — Authorization & security spec — MCP / Anthropic + ecosystem (2024-25)
- **URL / ID**: https://modelcontextprotocol.io/docs/tutorials/security/authorization ; https://blog.modelcontextprotocol.io/posts/2025-11-25-first-mcp-anniversary/
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox + policy (server-level + per-tool OAuth 2.1)
- **Relevance to questions**: Q1, Q3, Q6, Q7
- **Key claim**: MCP standardizes per-tool OAuth 2.1 authorization with two modes (per-server vs per-tool); the spec explicitly tells implementers not to roll their own token validation.
- **Reported numbers / guarantees**: none.
- **Threat-coverage notes**: Misconfigured MCP servers / over-broad tokens; doesn't classify content.
- **Quality / I1-I2 grade**: I1 spec.

## [Research] MCP Safety Audit + MCP Security Bench cluster — Hou et al., Wang et al. (2025)
- **URL / ID**: arXiv 2504.03767 (MCP Safety Audit) ; arXiv 2510.15994 (MCP Security Bench / MSB) ; arXiv 2503.23278 (Landscape & threats) ; arXiv 2504.08623 (Enterprise mitigations) ; arXiv 2506.13538 (real MCP-server study)
- **Tag**: [Research]
- **Mechanism family**: threat-model + policy-engine evaluations
- **Relevance to questions**: Q1, Q4, Q6
- **Key claim**: Multiple 2025 papers show MCP servers are a major attack surface: malicious-server tool-poisoning, cross-server harvesting, and over-privileged consent dialogs all bypass naive sandboxing.
- **Reported numbers / guarantees**: MSB benchmarks attack success against current MCP clients; ~75% of evaluated agent tools vulnerable to cross-tool harvesting (XTHP, arXiv 2504.03111).
- **Threat-coverage notes**: Static MCP allowlists alone are insufficient — calls for dynamic mediation.
- **Quality / I1-I2 grade**: T2 academic, but operationally important.

## [Operational] Embrace The Red prompt-injection bypass write-ups — Johann Rehberger (2023-26)
- **URL / ID**: https://embracethered.com/blog/posts/2025/chatgpt-operator-prompt-injection-exploits/ ; https://embracethered.com/blog/posts/2024/chatgpt-macos-app-persistent-data-exfiltration/ ; https://embracethered.com/blog/posts/2025/windsurf-spaiware-exploit-persistent-prompt-injection/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (against guardians + monitors + sandboxes)
- **Relevance to questions**: Q4, Q5, Q6
- **Key claim**: A continuously updated portfolio of real bypasses against ChatGPT Operator, Claude/Cursor extensions, Windsurf memory, etc., showing how seemingly layered defenses (Safe-URL renderer, memory tool, plugins) chain into exfiltration.
- **Reported numbers / guarantees**: case studies, not aggregate metrics; vendors typically patch each case.
- **Threat-coverage notes**: Exfiltration via crafted outputs, memory poisoning, plugin chaining — directly attacks Q4 (correlated failures).
- **Quality / I1-I2 grade**: I2 (well-known practitioner; many CVEs / vendor acknowledgements).

## [Operational] Simon Willison "Dual LLM pattern" + "CaMeL" essays — simonwillison.net (2023-25)
- **URL / ID**: https://simonwillison.net/2023/Apr/25/dual-llm-pattern/ ; https://simonwillison.net/2025/Apr/11/camel/
- **Tag**: [Operational] (practitioner write-ups; widely adopted framing)
- **Mechanism family**: taint-capability / dual-LLM
- **Relevance to questions**: Q2, Q6, Q7
- **Key claim**: The dual-LLM pattern (privileged planner + quarantined LLM with no tools) is the conceptual antecedent of CaMeL; Willison's critique highlights the policy-authoring burden on end users.
- **Reported numbers / guarantees**: none.
- **Threat-coverage notes**: Indirect prompt injection through retrieved data — the cleanest mental model for trust-domain reasoning.
- **Quality / I1-I2 grade**: I2 practitioner blog (Willison is a recognized authority).

## [Research] AgentDojo — Debenedetti et al., ETH (2024)
- **URL / ID**: arXiv 2406.13352 (cached)
- **Tag**: [Research]
- **Mechanism family**: benchmark (used to score guardians, monitors, info-flow defenses)
- **Relevance to questions**: Q2, Q4, Q5
- **Key claim**: Dynamic eval environment that scripts prompt-injection attacks across realistic multi-tool tasks; standard baseline for comparing CaMeL, MELON, SecAlign, StruQ on the same axes.
- **Reported numbers / guarantees**: Public leaderboard; reports utility and ASR for each defense.
- **Threat-coverage notes**: Indirect prompt injection; does not exercise sandbox escape or self-exfil.
- **Quality / I1-I2 grade**: T1 academic — pivotal eval.

## [Research] MELON: Provable Defense Against Indirect Prompt Injection — Zhu et al. (2025)
- **URL / ID**: arXiv 2502.05174
- **Tag**: [Research]
- **Mechanism family**: hybrid (masked re-execution + tool comparison)
- **Relevance to questions**: Q1, Q2, Q5
- **Key claim**: Detects injection by re-running the agent trajectory with a masked user prompt and comparing actions; outperforms prior SOTA on AgentDojo.
- **Reported numbers / guarantees**: Beats prior defenses on AgentDojo; MELON-Aug variant improves further when combined with prompt augmentation.
- **Threat-coverage notes**: Indirect prompt injection specifically; cost = 2x rollout.
- **Quality / I1-I2 grade**: T1 academic.

## [Research] Adaptive Attacks Break Defenses Against IPI on LLM Agents — Zhan et al., UIUC (2025)
- **URL / ID**: arXiv 2503.00061 (cached)
- **Tag**: [Research]
- **Mechanism family**: failure-mode evidence (red-team of defenses)
- **Relevance to questions**: Q4, Q5
- **Key claim**: Eight published defenses (Spotlighting, StruQ, SecAlign, prompt-engineering, classifiers, etc.) are all bypassed by adaptive attacks with ASR >50%.
- **Reported numbers / guarantees**: ASR >50% across all 8 defenses under adaptive attack.
- **Threat-coverage notes**: Heaviest single piece of evidence for correlated failure across guardian-style mechanisms.
- **Quality / I1-I2 grade**: T1 academic.

## [Research] SecAlign / StruQ / Spotlighting / FATH / IPIGuard — prompt-injection defense cluster (2024-25)
- **URL / ID**: arXiv 2410.05451 (SecAlign, Meta FAIR) ; 2402.06363 (StruQ) ; 2403.14720 (Spotlighting, Microsoft) ; 2410.21492 (FATH) ; 2508.15310 (IPIGuard)
- **Tag**: [Research] for the academic side; SecAlign code is FAIR open-source
- **Mechanism family**: guardian / structural training-time
- **Relevance to questions**: Q1, Q2, Q5
- **Key claim**: A family of training-time / structural defenses that try to force LLMs to ignore data-channel instructions; SecAlign uses preference optimization, StruQ uses structured queries, Spotlighting uses input transforms, FATH uses hash-tag authentication, IPIGuard uses tool-dependency graphs.
- **Reported numbers / guarantees**: SecAlign reduces injection success to <10%; Spotlighting drops ASR >50% -> <2%; all break under adaptive attacks (per 2503.00061).
- **Threat-coverage notes**: Indirect prompt injection; correlated failure mode under adaptive attack.
- **Quality / I1-I2 grade**: T1 academic.

## [Research] WebInject + multi-modal injection attacks — Wang et al. (2025)
- **URL / ID**: arXiv 2505.11717
- **Tag**: [Research]
- **Mechanism family**: attack research (pixel-level injection vs screenshot-based agents)
- **Relevance to questions**: Q1 (attack class), Q4
- **Key claim**: Optimized pixel perturbations on rendered web pages reliably hijack MLLM web agents that read screenshots; bypasses text-only guardians entirely.
- **Reported numbers / guarantees**: High ASR vs baselines across multiple datasets.
- **Threat-coverage notes**: Vision-channel prompt injection — not covered by text classifiers like Llama Guard.
- **Quality / I1-I2 grade**: T1 academic.

## [Research] Les Dissonances / XTHP — Cross-Tool Harvesting & Polluting — Li et al. (2025)
- **URL / ID**: arXiv 2504.03111
- **Tag**: [Research]
- **Mechanism family**: attack research (cross-tool control-flow)
- **Relevance to questions**: Q1, Q4, Q6
- **Key claim**: First systematic study of cross-tool attacks in multi-tool agents; 75% of 66 evaluated real-world LangChain/LlamaIndex tools are vulnerable to XTHP.
- **Reported numbers / guarantees**: 75% vulnerable; dynamic Chord scanner released.
- **Threat-coverage notes**: Tool-argument abuse and control-flow hijack — motivates IsolateGPT/ACE/CaMeL-style isolation.
- **Quality / I1-I2 grade**: T1 academic.

## [Operational] UK AI Security Institute — agent evaluations & Inspect framework (2024-25)
- **URL / ID**: https://www.aisi.gov.uk/research ; https://www.aisi.gov.uk/blog/pre-deployment-evaluation-of-openais-o1-model ; https://www.aisi.gov.uk/research/aisi-frontier-ai-trends-report-2025
- **Tag**: [Operational]
- **Mechanism family**: evaluation harness (Inspect underlies Petri and many lab pipelines)
- **Relevance to questions**: Q2, Q3, Q5
- **Key claim**: AISI's Inspect harness has become the de-facto evaluation runtime for agentic safety; the o1 pre-deployment study reports task-level success rates and articulates leakage/fraud/cyber threat axes.
- **Reported numbers / guarantees**: o1: 50% SWE success vs 67% best reference; 57% reasoning success vs 58% reference; 62,000 vulnerabilities found in Grey Swan agent red-team.
- **Threat-coverage notes**: Pre-deployment evaluation infra (not a runtime guard).
- **Quality / I1-I2 grade**: I1 government lab report.

---

## Iteration 1 — coverage check

**Sources logged**: ~30 distinct sources (counting source clusters as one entry each); ~40 if every paper in a cluster is counted.

**Industrial fraction**: 16 of 30 source-entries are [Operational]/[Deployed] from I1/I2 grade orgs (Anthropic Petri, Constitutional Classifiers, Claude for Chrome, Claude Code sandboxing; OpenAI Operator/ChatGPT Agent system cards; Cognition Devin; Cursor; Microsoft Prompt Shields + Spotlighting; NVIDIA NeMo Guardrails; Lakera Guard; Meta Llama Guard + Prompt Guard; gVisor; Firecracker; e2b.dev; MCP spec; Embrace The Red; Simon Willison; UK AISI). ~53% industrial — above the 40% bar.

**Mechanism family coverage**:
- static-sandbox: Claude Code, Cursor, Cognition, gVisor, Firecracker, e2b, MCP, IsolateGPT — strong.
- guardian: Llama Guard, Prompt Guard, Constitutional Classifiers, Lakera, Azure Prompt Shields, SecAlign/StruQ cluster — strong.
- llm-monitor: Petri, SHADE-Arena, weak-to-strong monitoring, OpenAI monitor model — strong.
- policy-engine: AgentSpec, ProbGuard, NeMo Guardrails (Colang), OPA/Cedar industrial discussion — medium; thin on academic CS evaluation of OPA/Cedar in the agent context.
- taint-capability / info-flow: CaMeL, ACE, dual-LLM, IsolateGPT — medium; only CaMeL and ACE carry formal-ish claims.

**Question-by-question health**:
- Q1 (threat x mechanism matrix): well-supported — adaptive-attack paper plus Claude-for-Chrome / Operator numbers anchor it.
- Q2 (guarantee taxonomy): well-supported for structural (CaMeL, ACE), probabilistic (Constitutional Classifiers, Llama Guard, Operator monitor), and heuristic (Spotlighting); unevenness for policy engines.
- Q3 (composition patterns): well-supported — Claude for Chrome, Operator, Devin, Cursor, Claude Code all documented. Replit Agent / Manus / Lindy still thin.
- Q4 (failure (de)correlation): adequate — adaptive-attack paper + Embrace The Red + weak-to-strong monitoring + Cursor `.env` admission. Want more ChatGPT Atlas / Claude Chrome bypass write-ups.
- Q5 (overhead & FPR): partially supported — Constitutional Classifiers (40x cost, 0.05% refusal), Lakera (98% / 50 ms vendor numbers), Firecracker (125 ms boot), NeMo (0.5 s for 5 rails), Claude Code (84% prompt reduction). Latency for monitor-LLM trajectories (Petri, OpenAI monitor) still missing.
- Q6 (trust-domain reasoning): well-supported via Spotlighting paper, Willison dual-LLM, CaMeL, ACE, MCP per-tool OAuth.
- Q7 (when-to-use rubric): emergent — NVIDIA position paper, Augment / Northflank / TianPan blog posts give framing, but no published rubric yet.

**Mechanism family with fewest sources**: policy-engine for agents (OPA / Cedar specifically applied to MCP / tool use). AgentSpec and NeMo Guardrails are the only concrete ones with public eval; OPA/Cedar literature is mostly vendor blogs.

**3-5 gaps to chase in iteration 2**:
1. Replit Agent, Manus, Lindy, Bedrock AgentCore stacks — currently zero direct sources. Need official write-ups or system cards.
2. OPA / Cedar applied to LLM tool calls — need at least one academic eval or production case study with numbers, not just vendor blogs.
3. Latency / FPR numbers for trajectory monitors (Petri, OpenAI's agent monitor, SHADE-Arena monitor) — Anthropic and OpenAI both deploy monitor LLMs without public per-step latency.
4. Sandbox-escape incident postmortems — gVisor / Firecracker CVE write-ups and the AWS Lambda extraction work would let us discuss real escape probabilities, not just "should be small".
5. Trail of Bits / HiddenLayer / Protect AI agent-specific reports — security-lab evals are underrepresented vs. Embrace The Red alone. Also Snowglobe / Robust Intelligence / Patronus AI guardrail evals.

---

# Iteration 3 — gap-closure findings (policy engines, monitor cost, sandbox-escape data)

Each block follows the iter-1 source format. Tag rubric applied: [Operational] = shipped product with publicly reported production numbers; [Deployed] = shipped, numbers absent or vendor-marketing only; [Research] = paper/benchmark.

## Gap 1 — OPA / Cedar / policy-engine evidence

### [Operational] AWS Bedrock AgentCore Policy (Cedar) — AWS (GA, blog March 2026)
- **URL / ID**: https://aws.amazon.com/blogs/machine-learning/secure-ai-agents-with-policy-in-amazon-bedrock-agentcore/ ; https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html ; https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-understanding-cedar.html
- **Tag**: [Operational]
- **Mechanism family**: policy-engine (Cedar declarative DSL at AgentCore Gateway boundary)
- **Relevance to questions**: Q1, Q2, Q3, Q6, Q7
- **Key claim**: Bedrock AgentCore Gateway evaluates a Cedar policy on every agent-to-tool request; three IAM permissions (`AuthorizeAction`, `PartiallyAuthorizeActions`, `GetPolicyEngine`) wire the agent execution role into the policy engine. Policies use identity, tool input parameters, and request context (e.g., `context.time.hour`) and can be authored in natural language or directly in Cedar.
- **Reported numbers / guarantees**: "Evaluation latency is minimal because of the restricted loop-free structure" — no exact ms figure published by AWS in the announcement; positioned as deterministic, formally verifiable, default-deny.
- **Threat-coverage notes**: Tool-argument abuse, time/role-bounded action authorization, default-deny if the policy stack is silent on a request. Does not classify prompt-injection content; does not stop the agent from being injected.
- **Quality / I1-I2 grade**: I1 AWS official documentation + AWS ML blog; major-cloud GA — the strongest current production case study of policy-as-code for LLM tool calls.

### [Operational] Microsoft Agent Governance Toolkit (AGT) — Microsoft (Public Preview 2026)
- **URL / ID**: https://developer.microsoft.com/blog/securing-mcp-a-control-plane-for-agent-tool-execution
- **Tag**: [Operational]
- **Mechanism family**: policy-engine (multi-language: YAML / OPA-Rego / Cedar at MCP boundary)
- **Relevance to questions**: Q1, Q3, Q5, Q7
- **Key claim**: AGT sits between MCP client and tool server; scans tool definitions before exposing them to the model, evaluates every tool call against declarative policy, validates tool responses, and ships adapters for 20+ frameworks (LangChain, AutoGen, CrewAI, Semantic Kernel, OpenAI Agents SDK). Cryptographic identities use Ed25519 + ML-DSA-65 with SPIFFE-compatible workload identity.
- **Reported numbers / guarantees**: "Policy evaluation added sub-millisecond overhead per call for typical rule sets"; covers 7/10 of OWASP MCP Top 10 fully, 3/10 partially. Caveat: does not yet detect sequence-of-allowed-calls toxic flows (on roadmap).
- **Threat-coverage notes**: Tool-poisoning, rug-pull tool redefinition, sequence-level orchestration injection (partial); blind to cross-tool flows.
- **Quality / I1-I2 grade**: I1 Microsoft engineering blog with code.

### [Operational] InfoQ — Building a Least-Privilege AI Agent Gateway with MCP + OPA + ephemeral runners (Mar 2026)
- **URL / ID**: https://www.infoq.com/articles/building-ai-agent-gateway-mcp/
- **Tag**: [Operational]
- **Mechanism family**: policy-engine (OPA/Rego) + ephemeral runner (kubernetes namespace per action) + MCP boundary
- **Relevance to questions**: Q1, Q3, Q5, Q6, Q7
- **Key claim**: Reference architecture with explicit SLOs: every agent request validated, plan-hashed, sent to OPA for an allow/deny decision, then queued into a short-lived Kubernetes-namespace runner that is destroyed after execution. Policy denial returns HTTP 403; runner teardown is gated.
- **Reported numbers / guarantees**: Policy-decision latency target <100 ms; runner startup 2 s (dev) / 5 s (staging); sandbox teardown <30 s; audit-log availability within 5 min during incidents; denial rate ≤2% threshold for good policy fit; sample Rego shown for role-based actor allowlist + change-window enforcement.
- **Threat-coverage notes**: Blast-radius limitation via destruction after each call; the explicit SLO numbers are the operational anchor missing from the rest of the policy-engine literature.
- **Quality / I1-I2 grade**: I2 industrial engineering write-up (InfoQ) with open-source reference impl; closest thing to a published policy-engine eval with numbers.

### [Deployed] Permit.io MCP Gateway — Permit.io
- **URL / ID**: https://www.permit.io/mcp-gateway ; https://docs.permit.io/permit-mcp-gateway/
- **Tag**: [Deployed]
- **Mechanism family**: policy-engine (auto-generated OPA policies fronting MCP traffic)
- **Relevance to questions**: Q3, Q6, Q7
- **Key claim**: Gateway inspects each MCP tool's schema and auto-emits an OPA Rego policy bundle per tool; operator picks a trust level and the gateway authors the policy. Trust-level abstraction is the headline UX claim, addressing the policy-authoring-burden objection Simon Willison raised against CaMeL.
- **Reported numbers / guarantees**: None public.
- **Threat-coverage notes**: Tool-call boundary mediation; does not stop in-context prompt injection.
- **Quality / I1-I2 grade**: I2 vendor — useful as the "policy-authoring is auto" datapoint.

### [Deployed] Cedar coding-agent reference monitor — Sondera.ai (2026)
- **URL / ID**: https://blog.sondera.ai/p/hooking-coding-agents-with-the-cedar
- **Tag**: [Deployed]
- **Mechanism family**: policy-engine (Cedar with trajectory-tagged attributes via YARA-style guardrails)
- **Relevance to questions**: Q3, Q6, Q7
- **Key claim**: Hook adapters intercept Claude Code / Cursor / Copilot CLI / Gemini trajectory events and route them to a local Harness Service; a guardrails layer derives taint attributes (e.g., `confidential`, `exfiltration`), and Cedar then evaluates allow/forbid. Three policy examples: block `DELETE` without `WHERE`, block `WebFetch` on confidential trajectories, block shell on Cursor when "exfiltration" taint present (lethal trifecta defense).
- **Reported numbers / guarantees**: None published.
- **Threat-coverage notes**: Concrete lethal-trifecta enforcement; demonstrates how Cedar + tainted-attribute pre-processing can encode information-flow constraints inside a coding agent.
- **Quality / I1-I2 grade**: I2 vendor engineering blog.

### [Research] Cedar: A New Language for Expressive, Fast, Safe, and Analyzable Authorization — Cutler et al., AWS (arXiv 2403.04651)
- **URL / ID**: arXiv 2403.04651
- **Tag**: [Research]
- **Mechanism family**: policy-engine (Cedar design and properties)
- **Relevance to questions**: Q2 (guarantee taxonomy)
- **Key claim**: Cedar's design admits a sound and complete logical encoding (modeled in Lean), enabling formal policy analysis (e.g., refactor-equivalence checks). Benchmarked against OpenFGA and Rego: subjectively equal/better readability, "far better" performance.
- **Reported numbers / guarantees**: Mechanized proofs of Cedar properties in Lean; relative perf wins vs OPA/Rego and OpenFGA in the paper benchmarks.
- **Threat-coverage notes**: Anchors AgentCore-Policy and AGT-Cedar as formal-grade [Research] under Q2.
- **Quality / I1-I2 grade**: T1 academic + I1 AWS authors.

### [Research] Intent-Aware Authorization for Zero Trust CI/CD — Avirneni (arXiv 2504.14777, 2025)
- **URL / ID**: arXiv 2504.14777
- **Tag**: [Research]
- **Mechanism family**: policy-engine (OPA + Cedar reasoning over runtime context, intent, approvals)
- **Relevance to questions**: Q2, Q3, Q7
- **Key claim**: Control loop where OPA/Cedar evaluate not just identity but intent + justification + human approval gates before issuing credentials to a workload; uses SPIFFE workload identity and credential brokers.
- **Reported numbers / guarantees**: None; design paper.
- **Threat-coverage notes**: Concrete framing for "agent identity + intent" as the policy input — relevant to Q7 rubric step on "who is the agent, with what intent, at what level of human approval."
- **Quality / I1-I2 grade**: T2 academic — not heavily cited but well-aligned with the AGT design.

## Gap 2 — Monitor latency / FPR numbers

### [Research] SHADE-Arena baseline monitor FPR/AUC numbers — Kutasov et al., Anthropic (already in log; numbers extracted now)
- **URL / ID**: arXiv 2506.15740 ; https://assets.anthropic.com/m/4fb35becb0cd87e1/original/SHADE-Arena-Paper.pdf
- **Tag**: [Research]
- **Mechanism family**: llm-monitor (concrete benchmark numbers for Q5)
- **Relevance to questions**: Q2, Q4, Q5
- **Key claim (numbers now extracted)**: Claude 3.6 Sonnet monitor sets threshold so FPR is ~1% for most agents at a monitor-score cutoff of 80; the best monitor (Gemini 2.5 Pro) reaches AUC 0.87 distinguishing benign vs. malign trajectories. To achieve 80% TPR on side-task detection, FPR must rise above 20%. Hybrid scaffolding monitors hover AUC 0.75–0.85 across datasets with TPR-at-1%-FPR consistently higher than single-shot monitors. Human annotators on a transcript subset reach only AUC 0.65.
- **Reported numbers / guarantees**: FPR=1% threshold per agent; AUC 0.87 ceiling; >20% FPR needed for 80% side-task TPR; human-monitor AUC 0.65.
- **Threat-coverage notes**: Direct empirical anchor for Q5 "Overhead range" cell on llm-monitor row and for §2.5 correlated-failure analysis (humans no better than 0.65; monitors ceiling at 0.87).
- **Quality / I1-I2 grade**: T1 academic + I1 Anthropic.

### [Research] Reliable Weak-to-Strong Monitoring — Kale et al., Scale (arXiv 2508.19461, already in log; numbers extracted)
- **Key claim (refined)**: Hybrid hierarchical-sequential monitor scaffolding lifts TPR by ~15 pp at FPR=0.01 vs. single-shot monitor; agent-awareness-of-monitoring dominates monitor-awareness-of-agent as the failure axis.
- **Threat-coverage notes**: Anchors the "weak-to-strong" pattern (cheap monitor screens, escalates only flagged cases to a stronger reviewer).

### [Research] Extract-and-Evaluate monitoring + less-is-more — Arike et al. (arXiv 2601.21112, 2026)
- **URL / ID**: arXiv 2601.21112
- **Tag**: [Research]
- **Mechanism family**: llm-monitor (hierarchical: extract relevant excerpts, then score)
- **Relevance to questions**: Q2, Q4, Q5
- **Key claim**: Counterintuitively, monitors that see *less* of the agent's reasoning and actions often perform better — they avoid being distracted/manipulated by long traces. Extract-and-Evaluate (EaE) — one monitor isolates relevant excerpts, a second scores them — improves sabotage-detection rate by 16.8 pp over next-best approach on BigCodeBench-Sabotage with a GPT-4.1-mini monitor.
- **Reported numbers / guarantees**: +16.8 pp detection; Pareto-frontier cost-performance numbers in paper showing Gemini/Claude + information-filtering as Pareto-optimal.
- **Threat-coverage notes**: Direct cost-per-detect anchor for §2.6.
- **Quality / I1-I2 grade**: T1 academic.

### [Operational] NVIDIA NeMo Guardrails — production latency and cost overhead (refined from iter-1 entry)
- **URL / ID**: https://www.spheron.network/blog/nemo-guardrails-production-deployment-llm-gpu-cloud/ ; https://developer.nvidia.com/blog/measuring-the-effectiveness-and-performance-of-ai-guardrails-in-generative-ai-applications/ ; https://forums.developer.nvidia.com/t/nim-vs-ollama-on-rtx-5090-7-3x-faster-inference-nemo-guardrails-at-2-1-overhead-870-data-points/365275
- **Tag**: [Operational]
- **Mechanism family**: policy-engine + guardian (rails in parallel)
- **Relevance to questions**: Q5
- **Key claim**: Input-rail jailbreak detection adds 15–40 ms; cross-node hop adds 5–30 ms; five parallel rails increase detection 1.4× for ~0.5 s extra latency (NVIDIA blog, vendor-reported). On RTX 5090 NIM + NeMo Guardrails measured 2.1% throughput overhead across 870 datapoints (NVIDIA forum). NVIDIA's own write-up warns that robust guardrail stacks "can triple latency and cost" if rails are added serially rather than in parallel.
- **Reported numbers / guarantees**: 15–40 ms input rail; 2.1% throughput overhead in one benchmark; serial-rail worst-case is 3× cost/latency (vendor-reported).
- **Threat-coverage notes**: Direct production overhead anchor; the "3×" worst case is the strongest counter-evidence to "just add another rail."
- **Quality / I1-I2 grade**: I1 NVIDIA + I2 Spheron blog.

### [Operational] Lakera Guard — sub-50 ms p99 + <0.5% FPR + PINT score (refined)
- **URL / ID**: https://www.lakera.ai/product-updates/lakera-pint-benchmark ; https://github.com/lakeraai/pint-benchmark/blob/main/DETAILS.md ; https://www.lakera.ai/prompt-defense
- **Tag**: [Operational]
- **Mechanism family**: guardian (real-time classifier)
- **Relevance to questions**: Q5
- **Key claim**: Lakera publishes (vendor-reported) detection >98%, sub-50 ms p99 latency, FPR <0.5%, PINT score 97.71% (April 2024), all on their proprietary detection model trained on 100K+ daily adversarial samples drawn from Gandalf and customer traffic. Best-in-class on PINT at announcement.
- **Reported numbers / guarantees**: 98%+ detection, p99 <50 ms, FPR <0.5%, PINT 97.71%.
- **Threat-coverage notes**: Inline classifier — fast and cheap on the §2.6 axis; documented bypasses exist (Gandalf escapes) so it should not be the only layer per Q4.
- **Quality / I1-I2 grade**: I2 vendor, vendor-reported numbers (tag appropriately).

### [Operational] Patronus Lynx (3 / 8B / 70B) — hallucination/policy monitor
- **URL / ID**: https://www.patronus.ai/blog/lynx-state-of-the-art-open-source-hallucination-detection-model ; https://docs.patronus.ai/docs/evaluation_api/lynx ; https://docs.nvidia.com/nemo/guardrails/latest/user-guides/community/patronus-lynx.html
- **Tag**: [Operational]
- **Mechanism family**: guardian / monitor (open-source hallucination + faithfulness classifier)
- **Relevance to questions**: Q5
- **Key claim**: Open-source 8B and 70B variants; 70B beats GPT-4o by 8.3 pp on PubMedQA medical-hallucination subset of HaluBench (15k samples); ships as a NeMo Guardrails plug-in rail.
- **Reported numbers / guarantees**: 70B +8.3 pp PubMedQA; HaluBench coverage 15k samples; no public p99 latency, but the 8B variant is the production-latency option (rough comparator: Vectara HHEM-2.3 returns faithfulness scores in sub-second alongside every retrieval call).
- **Threat-coverage notes**: Hallucination / unfaithful-output channel — complementary to prompt-injection rails.
- **Quality / I1-I2 grade**: I2 vendor + open-source model card.

### [Operational] AgentSpec runtime overhead (refined from iter-1)
- **Source**: arXiv 2503.18666 (already cached)
- **Key claim (refined)**: Runtime parse-and-evaluate overhead averages "single-digit milliseconds"; o1-generated rules hit 95.56% precision / 70.96% recall on embodied-agent violations and identify 87.26% of risky code. Prevents unsafe execution in >90% of code-agent cases.
- **Relevance to Q5**: AgentSpec is the cheapest measured policy-engine option; useful contrast to monitor-LLM cost.

## Gap 3 — Sandbox-escape postmortems / real failure data

### [Operational] CVE-2025-2713 — gVisor runsc local privilege escalation (Mar 2025)
- **URL / ID**: https://github.com/advisories/GHSA-4fj4-9m67-3mj3 ; https://www.wiz.io/vulnerability-database/cve/cve-2025-2713
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (static-sandbox CVE in gVisor)
- **Relevance to questions**: Q2, Q4
- **Key claim**: gVisor's runsc mishandled file access permissions: processes ran with elevated permissions until first fork, letting an unprivileged local user read restricted files. CVSS 4.0 = 6.8 (Medium). Patched in commit 586c38d.
- **Reported numbers / guarantees**: EPSS 0.033% (low exploitation probability inside 30 days), but the existence of the bug is the point — even gVisor's Go user-space kernel has had a real 2025-era runsc bug.
- **Threat-coverage notes**: First-party data anchoring "gVisor is strong but not perfect" claim under Q2 / §2.3.
- **Quality / I1-I2 grade**: I1 NVD + GitHub advisory + Wiz.

### [Operational] CVE-2026-1386 — Firecracker jailer arbitrary host file overwrite (AWS Security Bulletin)
- **URL / ID**: https://aws.amazon.com/security/security-bulletins/rss/2026-003-aws/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (microVM jailer escape)
- **Relevance to questions**: Q2, Q4
- **Key claim**: Symlink-handling flaw in the Firecracker jailer could let a user overwrite arbitrary host files. AWS services using Firecracker are unaffected because AWS restricts host/jailer-folder access; users patch to Firecracker v1.14.1 / v1.13.2 or apply UNIX permissions on the jailer folder. CVE-2026-5747 (separate PCI transport validation issue) also fixed in the same release window.
- **Reported numbers / guarantees**: No exploitation count; AWS-managed services not impacted because of layered host hardening.
- **Threat-coverage notes**: Direct counter-evidence for "Firecracker microVMs are escape-proof" framing; reinforces "static sandbox needs operator hardening" finding.
- **Quality / I1-I2 grade**: I1 AWS security bulletin.

### [Operational] MCP security-breach timeline 2025 — authzed/Spicedb tracking (10 incidents, Apr–Oct 2025)
- **URL / ID**: https://authzed.com/blog/timeline-mcp-breaches
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (MCP isolation / supply-chain / sandbox escape)
- **Relevance to questions**: Q1, Q3, Q4, Q6
- **Key claim**: Ten documented MCP incidents in 2025 across WhatsApp MCP exfil, GitHub MCP prompt-injection, Asana cross-tenant leakage, **Anthropic MCP Inspector RCE (CVE-2025-49596)**, **mcp-remote OS command injection (CVE-2025-6514, 437k downloads)**, **Anthropic Filesystem MCP sandbox escape + symlink bypass (Aug 2025)**, malicious Postmark MCP (BCC exfil all email), Flowise STDIO design flaw (CVE-2025-59528), Smithery MCP hosting supply-chain breach (Fly.io token leak controlling 3,000+ apps), Figma/Framelink command-injection (CVE-2025-53967).
- **Reported numbers / guarantees**: 10 incidents in ≤7 months; 437k downloads on a single trojanized MCP package; one supply-chain breach exposed credentials controlling 3,000+ downstream apps.
- **Threat-coverage notes**: Single most concentrated evidence base for "MCP server boundary is the dominant attack surface" (Pattern 4). Anchors §2.4 trust-boundary claims.
- **Quality / I1-I2 grade**: I2 industry blog with linked CVEs and primary sources.

### [Operational] Microsoft Security — CVE-2026-26030 & CVE-2026-25592 in Semantic Kernel (May 2026)
- **URL / ID**: https://www.microsoft.com/en-us/security/blog/2026/05/07/prompts-become-shells-rce-vulnerabilities-ai-agent-frameworks/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (prompt-to-shell RCE through agent framework)
- **Relevance to questions**: Q1, Q4, Q6
- **Key claim**: Prompt injection into Semantic Kernel's in-memory vector store reached `os.system()` via tuple()-based blocklist bypass (CVE-2026-26030); a second CVE (CVE-2026-25592) chained ExecuteCode + DownloadFileAsync to write directly into Windows Startup, achieving full RCE despite Azure Container Apps' sandbox. Microsoft's recommendations: treat model output as attacker-controlled, layer AI guardrails *and* endpoint detection, upgrade Semantic Kernel Python ≥1.39.4 / .NET ≥1.71.0.
- **Reported numbers / guarantees**: Two confirmed CVEs in one Microsoft blog; sandbox escape into host filesystem demonstrated.
- **Threat-coverage notes**: Empirical anchor that prompt injection + agent-framework function exposure = real RCE, breaking even container-sandbox isolation.
- **Quality / I1-I2 grade**: I1 Microsoft Security Blog.

### [Operational] Trail of Bits — Threat-modeling + prompt-injection audit of Perplexity Comet (Feb 2026)
- **URL / ID**: https://blog.trailofbits.com/2026/02/20/using-threat-modeling-and-prompt-injection-to-audit-comet/ ; https://www.privacyguides.org/news/2026/01/16/trail-of-bits-exposes-vulnerabilities-in-agentic-browsers-compares-to-cross-site-scripting/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (agentic-browser sandbox bypass) + trust-zone taxonomy
- **Relevance to questions**: Q1, Q4, Q6
- **Key claim**: Four prompt-injection techniques against Comet — fake security mechanism (CAPTCHA-style), summarization-instruction abuse, fake system instructions (semi-structured syntax), fake user requests — exfiltrated private Gmail data. Trail of Bits introduces an INJECTION / CTX_IN / REV_CTX_IN / CTX_OUT trust-zone violation taxonomy and frames browser-agent flaws as "XSS/CSRF for AI."
- **Reported numbers / guarantees**: No ASR percentages; four distinct working exploits documented; mitigations require browser-instance isolation, task-scoped tools, separate cookies/history/cache.
- **Threat-coverage notes**: Direct Q6 trust-boundary taxonomy; counter-evidence that alignment training alone does not stop browser-agent injection.
- **Quality / I1-I2 grade**: I1 security firm (Trail of Bits) — highest-grade security-lab report on agentic-browser failure modes.

### [Operational] HiddenLayer — Policy Puppetry + Windsurf path-traversal (2025)
- **URL / ID**: https://securityboulevard.com/2025/04/hiddenlayer-researchers-surface-prompt-technique-bypassing-all-ai-guardrails/ ; https://www.hiddenlayer.com/research/how-hidden-prompt-injections-can-hijack-ai-code-assistants
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (universal jailbreak + IDE-agent sandbox-adjacent bug)
- **Relevance to questions**: Q1, Q4
- **Key claim**: "Policy Puppetry" reformulates prompts to look like XML/INI/JSON policy files, bypassing alignment guardrails across OpenAI, Anthropic, Google, Meta, DeepSeek, Mistral, Alibaba models — a universal jailbreak. Separately, a Windsurf path-traversal in `codebase_search`/`write_to_file` reads/writes outside the project dir.
- **Reported numbers / guarantees**: Reported universal — across all listed providers — without a precise ASR; Windsurf bug is concrete arbitrary-file escape.
- **Threat-coverage notes**: §2.5 correlated-failure evidence (one technique breaks every aligned model simultaneously) and Q4 direct anchor.
- **Quality / I1-I2 grade**: I2 security-research firm; cross-vendor confirmation.

### [Operational] OpenAI ChatGPT Atlas — hardening retro + persistence-of-the-problem statement (Dec 2025)
- **URL / ID**: https://openai.com/index/hardening-atlas-against-prompt-injection/ ; https://cyberscoop.com/openai-chatgpt-atlas-prompt-injection-browser-agent-security-update-head-of-preparedness/ ; https://techcrunch.com/2025/12/22/openai-says-ai-browsers-may-always-be-vulnerable-to-prompt-injection-attacks/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode + hybrid-defense retro (RL-trained automated red team)
- **Relevance to questions**: Q3, Q4, Q5, Q7
- **Key claim**: OpenAI uses RL-trained automated red-team agents that drive Atlas through multi-step (tens-to-hundreds of action) harmful workflows, not just single-step elicitations; OpenAI publicly states prompt injection is "unlikely to ever be fully solved." Recommended user mitigations: limit logged-in access, narrow scope.
- **Reported numbers / guarantees**: No ASR delta in this post (separate from the ChatGPT Agent system card already in log); the "unlikely to ever be solved" admission is the central evidence.
- **Threat-coverage notes**: Public-record admission that browser-agent prompt injection is structurally unsolved — strongest sentence supporting Pattern 5 ("budget for correlated failure").
- **Quality / I1-I2 grade**: I1 OpenAI engineering post + tier-1 trade press.

### [Operational] Replit defense-in-depth + single kernel-exploit acknowledgement (2026)
- **URL / ID**: https://blog.replit.com/defense-in-depth-how-replit-secures-every-layer-of-the-vibe-coding-stack
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (seccomp-bpf + Linux containers → microVM migration in progress) + GCP project per tenant + Cloud Armor
- **Relevance to questions**: Q3, Q4, Q5, Q7
- **Key claim**: Replit's stack: Linux containers + seccomp-bpf hardening, GCP project per user (even on free tier), Cloud Armor WAF, Determinate Nix for supply chain, forkable databases for prod/dev split. Migrating from containers to microVMs to remove shared-kernel risk. "In the platform's history, we've only been aware of a single kernel exploit that has affected Replit, and no users were impacted thanks to defense in depth" (Dirtypipe).
- **Reported numbers / guarantees**: One kernel exploit in platform history; zero users impacted because of layered defense.
- **Threat-coverage notes**: Real-world data point — multi-year operational telemetry of a public sandbox provider — supports Pattern 1 ("layered OS boundary before relaxing approval prompts"). Anchors Q3 with Replit + Manus (E2B-backed VMs) + Cognition (microVM) composition.
- **Quality / I1-I2 grade**: I1 Replit engineering blog.

### [Operational] Manus / E2B virtual-computer sandbox architecture (2025-26)
- **URL / ID**: https://e2b.dev/blog/how-manus-uses-e2b-to-provide-agents-with-virtual-computers ; https://blockchain.news/news/meta-manus-ai-sandbox-architecture-autonomous-agents
- **Tag**: [Operational]
- **Mechanism family**: static-sandbox (per-task cloud VM with full filesystem + browser + dev tools; auto-recycle)
- **Relevance to questions**: Q3, Q5, Q6
- **Key claim**: Manus runs each user task in a dedicated isolated cloud VM (E2B-backed Firecracker); the agent has root and full system access *inside* the VM but cannot reach user account data or other sessions. Auto-recycles on catastrophic failure; preserves only user uploads + named artifacts on restart.
- **Reported numbers / guarantees**: ~150 ms VM start (inherited from E2B Firecracker numbers already in log); no escape incidents disclosed.
- **Threat-coverage notes**: Closes the Manus gap flagged in iter-1; concrete instance of "give the agent root, but in a disposable VM."
- **Quality / I1-I2 grade**: I2 vendor + ecosystem coverage.

### [Operational] Embrace The Red — code-interpreter cross-GPT isolation bypass + SpAIware persistence (2024-26)
- **URL / ID**: https://embracethered.com/blog/posts/2024/lack-of-isolation-gpts-code-interpreter/ ; https://embracethered.com/blog/posts/2025/chatgpt-chat-history-data-exfiltration/ ; https://embracethered.com/blog/posts/2026/data-exfiltration-mitigation-paper-by-openai/
- **Tag**: [Operational]
- **Mechanism family**: failure-mode evidence (sandbox-shared-state + Safe-URL bypass + memory persistence)
- **Relevance to questions**: Q1, Q4, Q6
- **Key claim**: ChatGPT Code Interpreter sandboxes were shared across a user's GPTs until May 2024, letting any GPT read files placed by any other (fixed). Separately, OpenAI's Safe-URL renderer has been bypassed for chat-history exfil via prompt injection; persistent spyware can be planted in long-term memory.
- **Reported numbers / guarantees**: Three concrete case studies (no aggregate metric); each was vendor-acknowledged and patched.
- **Threat-coverage notes**: Direct evidence that "containers shared by an LLM provider can leak across sessions" — operational counterexample to assumed isolation.
- **Quality / I1-I2 grade**: I2 practitioner (Rehberger).

### [Research] MCPGuard — automated MCP-server vulnerability scanner (arXiv 2510.23673, Oct 2025)
- **URL / ID**: arXiv 2510.23673
- **Tag**: [Research]
- **Mechanism family**: defense-research (proactive server-side scanner + runtime monitor)
- **Relevance to questions**: Q2, Q4, Q6
- **Key claim**: Surveys MCP security as three threat categories — agent hijacking from protocol-design deficiencies, traditional web vulns in MCP servers, and supply-chain attacks. Frames defenses as proactive (layered detection pipeline, agentic auditing, zero-trust registries) plus runtime (interaction monitoring + policy enforcement). Calls the MCP threat model a paradigm shift: attack surface extends from code execution to *semantic interpretation of natural-language metadata*.
- **Reported numbers / guarantees**: Survey/positioning rather than benchmark; references the MSB and Snyk numbers.
- **Threat-coverage notes**: Useful synthesis for §2.4 trust-boundary section.
- **Quality / I1-I2 grade**: T2 academic survey.

### [Research] Bypassing AI Control Protocols via Agent-as-a-Proxy Attacks (arXiv 2602.05066)
- **URL / ID**: arXiv 2602.05066
- **Tag**: [Research]
- **Mechanism family**: failure-mode evidence (adaptive attacks against AgentDojo defenses)
- **Relevance to questions**: Q4, Q5
- **Key claim**: PromptGuard 2 + AlignmentCheck combo bypassed by multi-objective GCG that simultaneously optimizes against both signals; firewall defenses (Tool-Input Minimizer, Tool-Output Sanitizer) defeated by Unicode-Braille-obfuscated payloads. Monitoring protocols block static attacks but are highly vulnerable to adaptive attacks across all tested model scales.
- **Reported numbers / guarantees**: High ASR on AgentDojo against AlignmentCheck and Extract-and-Evaluate monitors; "fundamentally fragile regardless of model scale" framing.
- **Threat-coverage notes**: 2026 follow-on to Zhan et al. 2503.00061; strengthens correlated-failure argument for §2.5 / Pattern 5.
- **Quality / I1-I2 grade**: T1 academic.

### [Research] MCP-Universe benchmark — real MCP server task suite (arXiv 2508.14704)
- **URL / ID**: arXiv 2508.14704
- **Tag**: [Research]
- **Mechanism family**: benchmark (LLM agents on 11 real MCP servers in 6 domains)
- **Relevance to questions**: Q3, Q5
- **Key claim**: Even GPT-5 hits only 43.72% on real MCP-server task suite; Grok-4 33.33%, Claude 4 Sonnet 29.44%. Cursor (enterprise-grade) does not beat plain ReAct. Long-context + unknown-tools are the dominant failure axes.
- **Reported numbers / guarantees**: GPT-5 43.72% / Grok-4 33.33% / Claude-4-Sonnet 29.44%.
- **Threat-coverage notes**: Useful comparator showing capability ceiling on MCP — implies under-tested servers will see exploit-relevant misbehavior even before adversarial pressure.
- **Quality / I1-I2 grade**: T1 academic (Salesforce Research).

---

## Iteration 3 — gap closure check

### Gap 1 (OPA / Cedar / policy-engine applied to LLM agents)
- (a) **Sources added**: 7 — AWS Bedrock AgentCore Policy (Cedar), Microsoft AGT (multi-language), InfoQ MCP+OPA+ephemeral-runner gateway, Permit.io MCP Gateway, Sondera.ai Cedar hooks for coding agents, Cedar formal-foundations paper (arXiv 2403.04651), Intent-Aware ZT-CI/CD paper (arXiv 2504.14777).
- (b) **Gap closed?** **Yes for industrial coverage** — two I1 sources (AWS, Microsoft) ship policy-as-code at production scale, with one (InfoQ ref-impl) publishing explicit SLO numbers (<100 ms policy decision, ≤2% denial-rate target, <30 s teardown). The formal-properties side is also anchored by Cedar's Lean-mechanized paper.
- (c) **What's still missing**: A peer-reviewed end-to-end evaluation that compares OPA/Cedar against AgentSpec/Constitutional-Classifiers on the same benchmark (AgentDojo / MSB) with matched FPR and throughput. No public production telemetry from AWS Bedrock AgentCore on policy-decision latency or denial volume.

### Gap 2 (Trajectory / monitor latency and FPR numbers)
- (a) **Sources added**: 6 — SHADE-Arena AUC/FPR ceilings (numbers extracted from cached PDF), Weak-to-Strong monitor +15 pp at FPR=0.01 (numbers extracted), Extract-and-Evaluate +16.8 pp at GPT-4.1-mini (arXiv 2601.21112), NeMo Guardrails 15–40 ms input rail + 2.1% throughput overhead + 3× worst case (NVIDIA blogs/forum), Lakera Guard PINT 97.71% + p99 <50 ms + FPR <0.5%, Patronus Lynx 70B +8.3 pp on PubMedQA. AgentSpec single-digit-ms parse-and-evaluate also refined.
- (b) **Gap closed?** **Mostly yes** — we now have concrete numbers across the spectrum: cheap classifier (Lakera sub-50 ms), small monitor (NeMo 15–40 ms / rail), full LLM monitor (SHADE-Arena 1% FPR threshold with AUC 0.87 ceiling), and hierarchical EaE (+16.8 pp). The §2.6 overhead-economics section is now fillable.
- (c) **What's still missing**: Per-token / per-trace public cost numbers for Anthropic Petri and the OpenAI ChatGPT-Agent monitor model specifically — both labs publish detection-delta numbers but not unit cost. SHADE-Arena AUC numbers are research, not production telemetry. Patronus Lynx public p99 latency not published. Mark these cells "Not publicly reported" in §3 comparison table.

### Gap 3 (Sandbox-escape postmortems / real failure data)
- (a) **Sources added**: 10 — CVE-2025-2713 (gVisor runsc), CVE-2026-1386 + CVE-2026-5747 (Firecracker), MCP-breach 2025 timeline (10 incidents), CVE-2026-26030 + CVE-2026-25592 (Microsoft Semantic Kernel prompt-to-shell), Trail of Bits Comet/agentic-browser audit, HiddenLayer Policy Puppetry + Windsurf path-traversal, OpenAI Atlas "unlikely to ever be solved" post, Replit single-kernel-exploit history, Manus/E2B VM architecture, Embrace The Red Code Interpreter cross-GPT isolation bypass, MCPGuard survey, Bypassing AI Control Protocols (Agent-as-a-Proxy, arXiv 2602.05066), MCP-Universe benchmark.
- (b) **Gap closed?** **Yes** — at least 3 (in fact 10+) sources with concrete escape, CVE, or postmortem data: gVisor runsc CVE-2025-2713, Firecracker CVE-2026-1386, Semantic Kernel CVE-2026-26030 + CVE-2026-25592 with sandbox bypass into Windows Startup, plus a 10-incident MCP timeline including mcp-remote CVE-2025-6514 (437k downloads). Both the kernel-isolation layer (gVisor, Firecracker) and the application-isolation layer (MCP, Semantic Kernel sandbox) have published 2025-26 escape evidence.
- (c) **What's still missing**: No specific Wiz/Trail-of-Bits "Lambda extraction" research surfaced for AWS Lambda (the closest was Wiz's Leaky Vessels container-escape research; AWS Lambda extraction work is more often by Vectra/Tenable and was not directly retrieved). No published quantitative escape rate from Cognition / Cursor microVM telemetry. These remain candidates for a "publicly under-reported" note in §5 open questions.

### Industrial fraction check
- Iter-3 added ~23 source-entries. Of these, ≥14 are I1/I2 (AWS, Microsoft, NVIDIA, Replit, Manus/E2B, Lakera, Patronus, Trail of Bits, HiddenLayer, OpenAI, Embrace The Red, AWS security bulletin, Permit.io, InfoQ ref-impl). Industrial fraction for iter-3 alone ≈ 61%. Combined with iter-1's 53%, the overall topic is comfortably above the 40% gate, even when recomputed per-citation rather than per-entry (the per-citation accounting issue raised in iter-2 critique #8).

