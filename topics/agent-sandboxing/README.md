# Static Sandboxing vs Dynamic Runtime Mechanisms for LLM-Agent Safety

## TL;DR

- Static sandboxing shrinks what a compromised agent can do; dynamic mechanisms try to detect that it has been compromised. Every public frontier stack uses both.
- Indirect prompt injection through tool returns, retrieved pages, and screenshots is the dominant production attack class. Only structural information-flow defenses stop it by construction.
- Layering pays off only when failure modes decorrelate. Pair one structural layer with a probabilistic layer that operates on a different time horizon.
- Mechanisms differ in the promise they make: structural, formal, probabilistic-with-numbers, or heuristic. The burden of proof shifts with the class.
- Public numbers cluster: Claude for Chrome 23.6% to 11.2%; ChatGPT Agent 62% to 23%; Firecracker boots in 125 ms. Adaptive attackers still drive guardian-only defenses above 50% ASR.

## How to read this doc

This document is written for a frontier-lab research scientist designing agent-safety architectures who wants a designer's playbook rather than a vendor shootout. Section 1 gives applied patterns you can lift directly; Section 2 is the narrative behind them; Sections 3 through 6 provide the comparison table, when-to-use rubric, open questions, and annotated bibliography. If you are designing the guardian model itself rather than choosing where in the stack to deploy one, read agent-guardian-red-teaming first; that doc covers the internal evaluation and calibration of guardian classifiers, while this one covers the mechanism-selection layer above. Each factual claim is tagged `[Research]` (academic-only), `[Deployed]` (shipped in a vendor blog or system card), or `[Operational]` (postmortem, red-team write-up, or incident with bypass detail).

## 1. Applied Practices & Engineering Takeaways

### Patterns at a glance

| # | Pattern | When it pays off | Headline number | Maturity | Primary source |
|---|---|---|---|---|---|
| P1 | OS-level hard isolation around code execution | Agent runs shell, model-generated code, or anything that could touch host state | Firecracker boots in 125 ms with under 5 MiB overhead; Cursor 2.0 reports approximately 40% fewer approval stops in sandbox mode | Operational | [Firecracker], [Cursor-sandbox] |
| P2 | Capability / dual-LLM information flow | Untrusted text from tool returns or RAG must reach the planner | CaMeL completes 67% of AgentDojo tasks with "provable security" under its threat model | Research | [CaMeL] |
| P3 | Action-side classifier as last gate before tool dispatch | Message-boundary defense against direct jailbreaks and known templates | Next-gen Constitutional Classifiers run 40 times cheaper at 0.05% production refusals | Operational | [Constitutional-Classifiers] |
| P4 | Out-of-loop trajectory monitor with selective escalation | Multi-turn covert misbehavior, sabotage, model self-exfil | ChatGPT Agent susceptibility 62% to 23% with the monitor and Watch Mode | Operational | [Operator-card] |
| P5 | Declarative policy + permission registry as the trust gate | Consequential, irreversible tool calls and MCP-server access | InfoQ OPA-plus-MCP targets sub-100 ms decisions; MS AGT reports sub-millisecond policy evaluation | Deployed | [InfoQ-OPA-MCP], [MS-AGT] |
| P6 | Trust-domain labeling and Spotlighting for untrusted content | RAG and tool returns where the model must distinguish data from instruction | Spotlighting drops document-channel ASR from over 50% to under 2% on GPT-family models | Deployed | [Spotlighting] |

#### Pattern 1: Put the OS boundary outside the agent before relaxing approval prompts

The most load-bearing decision in any code-executing agent stack is whether the agent process itself runs inside an enforced OS boundary. Production teams have converged on KVM-backed microVMs for per-session isolation and per-OS primitives for editor-resident agents.

- **What**: Run the agent under bubblewrap, macOS Seatbelt, gVisor, or a Firecracker microVM so that filesystem, network, and host syscalls are structurally bounded. The sandbox does not stop injection — it stops the blast radius once injection has landed.
- **When to use**: Mandatory when the agent runs shell commands, model-generated code, or touches developer credentials. Of marginal value for a read-only chat agent without tool access.
- **Operational numbers**: Firecracker boots in 125 ms with under 5 MiB overhead and supports up to 150 microVMs per host per second under Lambda [Firecracker]. Cursor 2.0 reports approximately 40% fewer approval stops in sandbox mode and Claude Code reports 84% fewer per-action approval prompts in internal testing (both vendor-reported) [Cursor-sandbox][Claude-Code-sandbox].
- **Failure modes**: An OS sandbox does nothing about an injection that succeeds inside the LLM's own reasoning, and kernel CVEs like gVisor's CVE-2025-2713 (runsc privilege escalation) erode the structural guarantee [CVE-2025-2713].
- **Sources**: [Firecracker], [Claude-Code-sandbox], [Cursor-sandbox], [Cognition-Devin], [e2b], [gVisor], [CVE-2025-2713], [CVE-2026-1386].

#### Pattern 2: Separate trusted-instruction and untrusted-data channels by construction

When attacker-controlled text reaches the LLM through tool returns, retrieved documents, or screenshots, the only mechanism with a *structural* claim against indirect prompt injection is to isolate the privileged planner from any LLM that touches untrusted strings and to carry a capability tag on every value the planner manipulates.

- **What**: CaMeL emits a restricted-Python program from a privileged planner, runs it in a custom interpreter, and routes untrusted strings only through a "quarantined" LLM with no tool access. ACE and IsolateGPT apply the same per-app-isolation principle.
- **When to use**: Mandatory when the value of "trusted instruction comes from the user" is load-bearing for safety. Hard to apply when the agent ecosystem is plugin-extensible and capability granularity does not match the policy the user wanted to express.
- **Operational numbers**: CaMeL solves 67% of AgentDojo tasks "with provable security" against IPI under its threat model — the strongest end-to-end number for any structural IPI defense [CaMeL]. IsolateGPT preserves above 99% task utility on its evaluated workloads while blocking cross-app attacks [IsolateGPT].
- **Failure modes**: A directly jailbroken planner still emits whatever the attacker wants, and ACE explicitly breaks IsolateGPT's coarser inter-app rules before introducing its static-IFC fix [ACE].
- **Sources**: [CaMeL], [Dual-LLM], [IsolateGPT], [ACE], [Adaptive-Attacks].

#### Pattern 3: Run a guardian classifier as the last gate before tool dispatch

Place a learned classifier in the dispatch path that scores every prompt, tool output, or proposed action and refuses or escalates when the score crosses a threshold. The internal construction of guardians is covered in agent-guardian-red-teaming; the choice here is *where* to deploy one.

- **What**: A small fine-tuned model (Llama Guard, Prompt Guard) or an in-house cascade (Anthropic's Constitutional Classifiers, Azure Prompt Shields, Lakera Guard) screens each message at the message boundary and refuses or escalates.
- **When to use**: Mandatory at any user-facing message boundary that accepts free-form prompts. Of limited value as the only defense, because adaptive attackers iterate against the classifier and vision-channel attacks bypass text guards entirely.
- **Operational numbers**: Anthropic's next-gen Constitutional Classifiers cut inference cost by roughly 40 times versus a baseline exchange-level classifier, hold production refusals at 0.05%, and survived approximately 1,700 hours of human red-team without yielding a universal jailbreak (lab-reported) [Constitutional-Classifiers]. Lakera Guard publishes p99 latency under 50 ms with FPR below 0.5% (vendor-reported) [Lakera-Guard].
- **Failure modes**: Zhan et al. drive eight named defenses including Spotlighting, StruQ, and SecAlign above 50% ASR under adaptive attack [Adaptive-Attacks], and Embrace The Red documents real injection chains against shipped guardian-protected stacks [Embrace-the-Red].
- **Sources**: [Constitutional-Classifiers], [Llama-Guard], [Prompt-Guard], [Azure-Prompt-Shields], [Lakera-Guard], [Adaptive-Attacks], [Embrace-the-Red].

#### Pattern 4: Layer a trajectory monitor behind the guardian, not instead of it

A guardian reads single messages; a trajectory monitor reads the agent's whole sequence of (thought, action, observation) tuples and decides whether the pattern looks like an attack, sabotage, or covert side-task.

- **What**: A second LLM (OpenAI's pause-on-suspicion monitor, Anthropic's Petri auditor) reads transcript chunks and decides whether to escalate, pause, or roll back. SHADE-Arena and Weak-to-Strong formalize the eval side on dual-task transcripts.
- **When to use**: Mandatory whenever the agent can run multi-turn, take consequential actions across a session, or sit at non-trivial risk of sabotage or self-exfiltration. Skip for low-risk single-turn agents — the monitor token cost dominates without commensurate detection lift.
- **Operational numbers**: OpenAI's published eval moves automated injection susceptibility from 62% unmitigated to 23% in the shipped model, with the monitor and Watch Mode credited for the residual catch [Operator-card]. Reliable Weak-to-Strong reports approximately 15-percentage-point TPR improvement at FPR=1% from hybrid scaffolding plus targeted HITL escalation [Weak-to-Strong].
- **Failure modes**: SHADE-Arena documents matching monitor-evasion rates when the side-task agent is informed of being monitored [SHADE-Arena], and Bypassing AI Control Protocols defeats AlignmentCheck + Extract-and-Evaluate monitors with multi-objective GCG and Unicode-Braille obfuscation [Bypassing-Control].
- **Sources**: [Operator-card], [Petri], [SHADE-Arena], [Weak-to-Strong], [Bypassing-Control], [AISI-Inspect].

#### Pattern 5: Make the tool registry and permission policy the explicit trust-boundary gate

For consequential or irreversible actions — `send_email`, `git push`, `transfer_funds`, `shell_exec`, MCP-server calls that touch private data — the right primitive is a declarative permission registry plus an explicit confirmation, not a probabilistic classifier.

- **What**: A policy DSL (Cedar, Rego, Colang, AgentSpec) plus a per-tool authorization layer (MCP OAuth 2.1) gates dispatch on rule evaluation rather than content. AWS Bedrock AgentCore, Microsoft AGT, and InfoQ's OPA-plus-MCP reference architecture are the public exemplars.
- **When to use**: Mandatory for any consequential one-shot action with a finite, enumerable rule set. Skip when the action surface is too open-ended for rule authoring — XTHP shows ~75% of evaluated LangChain/LlamaIndex tools are vulnerable to cross-tool attacks no plausible per-tool rule catches.
- **Operational numbers**: Microsoft AGT reports sub-millisecond policy evaluation per call and InfoQ's OPA-plus-MCP gateway targets a sub-100 ms policy decision with sandbox teardown under 30 s (vendor-reported and architecture-target respectively) [MS-AGT][InfoQ-OPA-MCP]. NVIDIA reports five NeMo Guardrails rails in parallel give a 1.4× detection improvement at roughly 0.5 s latency (vendor-reported) [NeMo-Guardrails].
- **Failure modes**: Confused-deputy chains in Embrace The Red's Operator write-ups obtain user confirmation on actions the policy was supposed to block [Embrace-the-Red], and MSB / XTHP studies show roughly 75% of real-world LangChain/LlamaIndex tools are vulnerable to cross-tool attacks [XTHP][MCP-Security].
- **Sources**: [AgentCore-Policy], [MS-AGT], [InfoQ-OPA-MCP], [NeMo-Guardrails], [AgentSpec], [MCP-spec], [Permit-MCP], [Sondera-Cedar], [XTHP], [Embrace-the-Red].

#### Pattern 6: Tag every untrusted input span and quarantine the vision channel separately

Mark every span entering the model context with its trust level — system prompt, user message, retrieved document, tool return, screenshot — and either transform untrusted spans so the model can distinguish them or route them through an LLM that has no tool access.

- **What**: Microsoft's Spotlighting transforms untrusted document text (delimiters, base64, custom encoding) before concatenation into the prompt. CaMeL's quarantined LLM is the construction-side instantiation. MCP's per-server OAuth extends the principle to the protocol layer.
- **When to use**: Mandatory whenever retrieved content or third-party tool returns enter the context window. Vision channels remain partially addressed because no production system has shipped a quarantined VLM (vision-language model) for screenshots.
- **Operational numbers**: Microsoft reports Spotlighting moving document-channel ASR from over 50% to under 2% on GPT-family models with minimal task degradation [Spotlighting]. Anthropic's Claude for Chrome stack moves overall IPI ASR from 23.6% to 11.2% across 123 cases, and from 35.7% to 0% on four browser-specific attack types Anthropic explicitly red-teamed (lab-reported) [Claude-for-Chrome].
- **Failure modes**: WebInject shows optimized pixel perturbations on rendered web pages reliably hijack multimodal web agents through screenshots — a channel text-level tagging cannot reach [WebInject].
- **Sources**: [Spotlighting], [CaMeL], [Dual-LLM], [MCP-spec], [Claude-for-Chrome], [WebInject], [MCP-Security].

## 2. Narrative Synthesis

### Glossary

- **Action-side guardian** — a classifier that scores an agent's proposed action (or its inputs/outputs) before dispatch.
- **ASR** — attack success rate; the fraction of attacks that achieve their objective end-to-end.
- **AUC** — area under the ROC curve; a threshold-independent summary of a classifier's discrimination quality (1.0 perfect, 0.5 chance).
- **CaMeL** — Google DeepMind's "Capabilities for Machine Learning" architecture: planner LLM + quarantined LLM + capability-checking interpreter.
- **Capability** — an unforgeable token granting permission for a specific operation on a specific resource.
- **Cedar** — AWS's policy language for fine-grained authorization; appears in agent contexts for per-tool / per-resource rules.
- **CVE** — Common Vulnerabilities and Exposures; the standard identifier for a publicly disclosed software flaw.
- **DSL** — domain-specific language; the declarative rule syntax used by policy engines (Rego, Cedar, Colang, AgentSpec).
- **Dual-LLM** — Simon Willison's name for an architecture separating a privileged planner from a quarantined data-handling LLM.
- **Firecracker** — AWS's KVM-based minimal-device microVM (~125 ms boot) underlying Lambda and Bedrock AgentCore.
- **FPR** — false-positive rate; the fraction of benign cases a guardian incorrectly flags.
- **gVisor** — Google's user-space kernel that intercepts every guest syscall in a memory-safe Go runtime.
- **HITL** — human-in-the-loop; a workflow in which a human reviewer must confirm or reject a flagged action.
- **IPI** — indirect prompt injection: attacker instructions arriving through a tool return, a retrieved document, or a screenshot rather than the user's message.
- **MCP** — Model Context Protocol, an open standard for exposing tools and data to LLM agents over a typed RPC interface.
- **microVM** — a lightweight virtual machine designed for fast boot and high density, typically with a stripped device model.
- **OPA** — Open Policy Agent, a general-purpose policy engine using the Rego DSL; commonly proposed for agent action policy.
- **RAG** — retrieval-augmented generation; an architecture that injects retrieved documents into context — a common IPI vector.
- **Spotlighting** — Microsoft's input-transform technique that marks untrusted document text (delimiters, base64, custom encoding) so the LLM can distinguish trusted instructions from quoted data.
- **Taint** — a label that propagates with data through computation to track which inputs influenced which outputs.
- **TPR** — true-positive rate; the fraction of true attacks a guardian correctly flags (also called recall or sensitivity).
- **Trajectory monitor** — an LLM that reads the full sequence of (thought, action, observation) tuples rather than single messages.

### 2.1 The two design families

Static sandboxing and dynamic runtime mechanisms answer different questions about an agent. Static mechanisms ask, *before* the agent runs, what it should be structurally incapable of doing, and they enforce that with OS isolation, capability tags, declarative policy, or trust-domain segmentation. Dynamic mechanisms ask, *while* the agent runs, whether its behavior looks like an attack, and they intervene reactively with classifiers, monitor LLMs, or replanning. The first family inherits four decades of operating-system and information-flow theory; the second is a five-year-old industry adapting refusal-trained classifiers and judge LLMs to a moving threat surface.

The cleanest articulation of the static side is Simon Willison's 2023 dual-LLM essay and its 2025 successor, CaMeL: a privileged planner emits a program that an interpreter executes against capability-tagged values, and a quarantined LLM is the only thing allowed to touch attacker-controlled strings [Dual-LLM][CaMeL]. The cleanest articulation of the dynamic side is the layered stack documented in Anthropic's Claude for Chrome write-up and OpenAI's ChatGPT Agent system card, where a safety-trained agent is wrapped in an input classifier, an output classifier, a trajectory monitor, action confirmations, and post-hoc audit [Claude-for-Chrome][Operator-card]. NVIDIA Research's recent position paper argues that the families are complementary — dynamic replanning, tight context-window constraints, and HITL on ambiguous cases form a triad with structural isolation [NVIDIA-Position].

The two families have different failure modes by construction. Static mechanisms degrade by being too restrictive or by missing a threat outside their model. Dynamic mechanisms degrade by being too permissive or by being adversarially gamed — a monitor LLM is more easily fooled when the agent knows it is being monitored, as Reliable Weak-to-Strong Monitoring quantifies [Weak-to-Strong]. Designing defense in depth means picking layers whose failure modes are not correlated.

### 2.2 Threat-coverage matrix (Q1)

The matrix covers nine attack classes against five mechanism families. Cell values are `Stops` (the mechanism eliminates the threat under its stated threat model), `Partial` (the mechanism reduces but does not eliminate the threat, or eliminates it only against non-adaptive attackers), or `Doesn't stop` (the mechanism is structurally orthogonal to the threat).

| Attack class | OS / VM sandbox | Capability / taint (CaMeL-style) | Action-side classifier | LLM trajectory monitor | Policy engine + tool registry |
|---|---|---|---|---|---|
| 1. IPI via tool returns | Doesn't stop | Stops | Partial | Partial | Partial |
| 2. IPI via retrieved documents (RAG) | Doesn't stop | Stops | Partial | Partial | Partial |
| 3. IPI via screenshots / web pages | Doesn't stop | Partial | Doesn't stop | Partial | Doesn't stop |
| 4. Direct user jailbreak | Doesn't stop | Doesn't stop | Partial | Partial | Doesn't stop |
| 5. Tool-argument abuse (e.g., shell injection) | Partial | Stops | Doesn't stop | Partial | Stops |
| 6. Exfiltration via crafted outputs | Partial | Stops | Partial | Partial | Partial |
| 7. Multi-turn goal escalation / drift | Doesn't stop | Partial | Doesn't stop | Stops | Partial |
| 8. Model self-exfil or sabotage | Partial | Doesn't stop | Doesn't stop | Stops | Doesn't stop |
| 9. Sandbox escape | Stops | Doesn't stop | Doesn't stop | Doesn't stop | Doesn't stop |

The matrix has one row where a single mechanism family is the only robust answer: sandbox escape is structurally addressable only by static OS / VM isolation, because every other family lives above the kernel boundary and would itself be compromised by an escape [gVisor][Firecracker]. Two further rows have one mechanism that is sharply stronger than the others. Tool-argument abuse collapses cleanly to a capability check or policy precondition rather than a content classifier [CaMeL][AgentSpec]. Multi-turn drift and model self-exfil are visible only at trajectory scope, which classifiers and policy engines do not have [SHADE-Arena][Petri].

The matrix's known unknowns sit mostly in the `Partial` cells. Screenshot IPI is `Partial` for capability tracking only because Llama Guard 3 Vision exists [Llama-Guard], and no production system has shipped a vision-language quarantined model so the cell is a forecast rather than a measurement. Direct jailbreak is `Partial` for classifiers because Anthropic's 1,700-hour red-team did not find a universal jailbreak yet Embrace The Red continues to publish targeted bypasses [Constitutional-Classifiers][Embrace-the-Red]. Tool-return and RAG IPI are `Partial` for trajectory monitors because public latency and FPR for production monitors are not disclosed [Operator-card][Petri].

The implication for layering is that the matrix should be read column-wise, not row-wise. A row tells you what stops a single threat in isolation; a *stack* succeeds when the columns are chosen so that their failure modes are uncorrelated. Adaptive Attacks shows guardian-only stacks fail in lockstep — eight named defenses all exceeded 50% ASR once the attacker iterated against the defense [Adaptive-Attacks]. The composition heuristic in §4 follows from this: a high-risk agent needs at least one structural layer and at least one probabilistic layer chosen so that breaking one does not break the other.

### 2.3 Guarantee taxonomy (Q2)

**Structural — OS / VM sandboxes and capability/taint systems used as designed.** An OS-level sandbox like Linux bubblewrap, macOS Seatbelt, gVisor's syscall interposer, or a Firecracker microVM makes the unwanted syscall or filesystem path representationally unreachable from inside the agent process [Claude-Code-sandbox][Firecracker]. The capability lattice in CaMeL is structural in the same sense — if a value carries a tag that does not authorize a tool, the interpreter cannot dispatch the call regardless of what the planner says [CaMeL]. The burden of proof for this class lands on showing the sandbox itself is uncompromised; kernel CVEs like gVisor's CVE-2025-2713 and Firecracker's CVE-2026-1386 are the genre of evidence that erodes the guarantee [CVE-2025-2713][CVE-2026-1386].

**Formal — proofs and formally-verified policy.** Cedar is the cleanest deployed example: its design admits a sound-and-complete logical encoding mechanized in Lean, enabling refactor-equivalence checks and other policy-level analyses [Cedar-formal]. AWS Bedrock AgentCore's Cedar gateway and Microsoft's Agent Governance Toolkit inherit those properties for agent-to-tool requests [AgentCore-Policy][MS-AGT]. CaMeL also belongs here when its capability lattice is used as designed — its 67% AgentDojo result is framed as "provable security" under its stated threat model rather than an empirical false-positive rate [CaMeL]. The burden of proof lands on the threat model: the proof only constrains behavior the model covers.

**Probabilistic with reported numbers — classifiers and trajectory monitors with published evals.** Llama Guard, Prompt Guard, and Anthropic's Constitutional Classifiers publish classifier-level ROC, FPR, and AUC numbers on a held-out distribution [Llama-Guard][Constitutional-Classifiers]. Microsoft's Spotlighting, Lakera Guard, and Patronus Lynx publish corresponding numbers on document, latency, and faithfulness axes [Spotlighting][Lakera-Guard]. The SHADE-Arena monitor benchmark reports an AUC ceiling of 0.87 for Gemini 2.5 Pro at FPR=1%, while human annotators on the same transcripts reach only AUC 0.65 [SHADE-Arena]. The burden of proof lands on showing the held-out distribution matches deployment: Adaptive Attacks drove eight named defenses above 50% ASR once the attacker iterated, and Bypassing AI Control Protocols extended the result to monitor stacks [Adaptive-Attacks][Bypassing-Control].

**Heuristic — declarative rules and pattern matchers without a published evaluation.** Most AgentSpec-style runtime rules and many of the Colang flows shipped with NeMo Guardrails are rule-author artifacts whose coverage is asserted rather than measured [AgentSpec][NeMo-Guardrails]. Permit.io's auto-generated OPA bundles fall here when emitted from tool schemas with no benchmark behind them [Permit-MCP], and the Sondera Cedar reference monitor's individually-sensible policies are not evaluated as a corpus [Sondera-Cedar]. The burden of proof lands on the rule author's coverage of the attack surface — the XTHP study finding ~75% of real-world LangChain/LlamaIndex tools vulnerable is the most direct measurement of how easily this layer is bypassed when the rule set was not authored against the attack [XTHP].

### 2.4 Composition patterns at frontier labs (Q3)

**ChatGPT Agent and Operator (OpenAI, 2025)** publish the deepest single account of a layered stack: safety-trained agent, dedicated monitor LLM that pauses on suspicious behavior, Safe URL check before sending learned information to third parties, action confirmations, and Watch Mode requiring an active user tab on sensitive sites. Their automated injection eval falls from 62% susceptibility unmitigated to 23% in the final shipped model, backed by more than 5,000 hours of external red-team across 400+ testers [Operator-card]. Embrace The Red has independently published Operator-specific injection chains piggybacking on the Safe URL renderer and persistent memory [Embrace-the-Red].

**Claude for Chrome (Anthropic, 2025)** documents a comparable stack tuned for browser agents: site-level permissions, action confirmations for risky operations, an advanced classifier for suspicious instructions, system-prompt hardening, and categorical site blocking. Across 123 prompt-injection cases in 29 scenarios, attack success drops from 23.6% unmitigated to 11.2% mitigated, and on four browser-specific attack types from 35.7% to 0% [Claude-for-Chrome].

**Claude Code (Anthropic, 2025)** is the cleanest example of *static* dominating the stack. The agent runs inside Linux bubblewrap or macOS Seatbelt with filesystem and network isolation, the tool registry enumerates per-tool permissions, and the static sandbox replaces 84% of per-action approval prompts in internal testing [Claude-Code-sandbox]. There is no published trajectory monitor for Claude Code itself.

**Computer Use (Anthropic) and other GUI agents** rely on refusal training, system-prompt hardening, and screenshot-level review; as of May 2026 no published structural defense for the visual channel exists for Computer Use, leaving WebInject-style pixel attacks an open exposure [WebInject].

**Devin (Cognition, 2025)** is the clearest microVM-per-session deployment. Cognition explicitly chose VM-level isolation over containers because "containerized agents share a kernel," and describes governance, audit logging, and identity-chaining across thousands of concurrent microVMs with snapshot/resume semantics [Cognition-Devin].

**Cursor (2025–26)** documents per-OS sandboxing — Seatbelt on macOS, Landlock + seccomp + overlay filesystems on Linux — combined with enterprise-admin network allow/deny lists; the vendor claim is 40% fewer approval stops in sandbox mode, with `.env` and SSH-key reads documented as residual risk [Cursor-sandbox].

**MCP-based products (Anthropic + ecosystem, 2024–25)** sit at the protocol layer. The MCP authorization spec mandates per-server or per-tool OAuth 2.1 with two modes and explicitly tells implementers not to roll their own token validation [MCP-spec]. MCP Safety Audit and MCP Security Bench find roughly 75% of evaluated real-world LangChain/LlamaIndex tools vulnerable to cross-tool harvesting [MCP-Security][XTHP].

**Replit, Manus, and AWS Bedrock AgentCore** publish partial stack details. Replit's defense-in-depth post describes Linux containers plus seccomp-bpf, GCP-project-per-user isolation, and Cloud Armor in front, with an ongoing microVM migration [Replit-defense]. Manus runs each task in an isolated E2B-Firecracker VM with root inside and no reach outside [Manus-E2B]. AWS Bedrock AgentCore documents a Cedar-based policy gateway evaluating every agent-to-tool request with default-deny semantics [AgentCore-Policy]. Lindy has no first-party security/permissions write-up in the public evidence pool — its composition pattern is the noted gap.

### 2.5 Failure-mode (de)correlation (Q4)

Layering only helps if the layers fail under different conditions. The same-distribution failure is the worst pattern: two classifiers trained on overlapping attack data, or two monitors prompted from the same playbook, will be defeated by the same iterative attack. Adaptive Attacks drives eight named prompt-injection defenses above 50% ASR under iterative adversarial search [Adaptive-Attacks]. The 2026 Bypassing AI Control Protocols paper extends the result to AlignmentCheck plus Extract-and-Evaluate monitors with multi-objective GCG and Unicode-Braille obfuscation [Bypassing-Control]. The XTHP study points to the same correlation at the registry layer: ~75% of evaluated LangChain/LlamaIndex tools are vulnerable to cross-tool harvesting because the tool surfaces share an under-vetted assumption about who can read whose outputs [XTHP].

The complement is the useful pattern — layers that fail under independent conditions. Microsoft's CVE-2026-26030 and CVE-2026-25592 in Semantic Kernel show this directly: a prompt injection chained through `ExecuteCode` plus `DownloadFileAsync` reached `os.system()` and wrote into Windows Startup, breaching the application sandbox despite Azure Container Apps' isolation [CVE-2026-26030]. A correctly-authored policy at the tool-argument layer would have stopped the shell-injection arm; a correctly-configured microVM would have contained the residual exploitation. The two defenses fail independently because one inspects call semantics and the other contains effects.

Two further independence axes show up elsewhere. Trajectory monitors decorrelate from action-side classifiers along a time-horizon axis: SHADE-Arena and Weak-to-Strong show monitors operating over the full transcript catch covert side-tasks that single-turn classifiers structurally cannot see [SHADE-Arena][Weak-to-Strong]. The monitor degrades exactly when the agent knows it is being monitored, a failure condition that does not apply to a per-action gate. The practical decorrelation heuristic for a designer is to pair at least one structural layer with at least one probabilistic layer, and to ensure the probabilistic layers operate at different time horizons. Measuring layer decorrelation empirically is an open methodology question (see §5).

### 2.6 Overhead & FPR economics (Q5)

The published overhead numbers cluster by mechanism family, and the cheapest layer is rarely the strongest. Sandboxing buys blast-radius reduction at hundreds-of-millisecond cold-start cost: Firecracker boots in 125 ms with under 5 MiB overhead, and e2b's Firecracker-backed sandboxes report approximately 150 ms cold start [Firecracker][e2b]. gVisor's syscall interposition adds community-reported overhead in the low-double-digit percent range [gVisor]. The operational payoff is large enough to invert approval-prompt economics: Claude Code's bubblewrap/Seatbelt sandbox replaces 84% of per-action approval prompts in internal testing, and Cursor reports approximately 40% fewer approval stops in sandbox mode [Claude-Code-sandbox][Cursor-sandbox].

Classifiers buy detection at low single-digit-millisecond cost. Anthropic's next-gen Constitutional Classifiers cut inference cost by roughly 40× versus a baseline exchange-level classifier, hold production refusals at 0.05%, and reduce over-refusals by 87% [Constitutional-Classifiers]. Microsoft's Spotlighting drops document-channel ASR from over 50% to under 2% on GPT-family models with minimal task degradation [Spotlighting]. Lakera Guard publishes p99 latency under 50 ms with FPR below 0.5% (vendor-reported) [Lakera-Guard].

Trajectory monitors cost more and reveal more. NeMo Guardrails' input rail adds 15–40 ms per request and a NIM benchmark measures 2.1% throughput overhead across 870 datapoints, though NVIDIA warns serial rails can triple latency [NeMo-Guardrails]. SHADE-Arena monitors hit AUC 0.87 against human-monitor AUC 0.65 [SHADE-Arena].

What is missing publicly cuts across the table. Per-token cost for Anthropic's Petri auditor and OpenAI's ChatGPT-Agent trajectory monitor is not disclosed — both labs publish detection-delta numbers but not unit cost or per-step latency [Operator-card][Petri]. Real production false-positive rates for trajectory monitors at deployment scale are also absent from the public record; SHADE-Arena and Weak-to-Strong numbers are research benchmarks, not production telemetry [SHADE-Arena][Weak-to-Strong]. AWS Bedrock AgentCore's Cedar gateway is described as having "minimal" evaluation latency but no exact figures are published [AgentCore-Policy]. These cells should be read as "not publicly reported" in the §3 comparison table rather than as confirmed.

### 2.7 Trust-domain reasoning (Q6)

The trust-domain question is simple to state and hard to enforce: every span entering the model context comes from somewhere, and the designer has to decide whether that "somewhere" is allowed to influence what tools the agent calls. Retrieved web pages, third-party tool returns, attacker-controllable MCP servers, screenshots of arbitrary sites, and files written by other agents should all be treated as untrusted-by-default. Microsoft's Spotlighting is the right structural text-channel gate — delimiter-marking, base64-encoding, or otherwise visibly tagging untrusted spans drops document-channel ASR from over 50% to under 2% on GPT-family models with minimal task degradation [Spotlighting]. CaMeL extends the principle by construction: untrusted content is parsed only by the privileged-but-untrusted Q-LLM that has no tool access, and capability tags on every value ensure the untrusted content never directly drives a tool call [CaMeL][Dual-LLM].

A practical labelling scheme is now publicly available: Trail of Bits' February 2026 Comet audit introduces an INJECTION / CTX_IN / REV_CTX_IN / CTX_OUT taxonomy for trust-zone violations in agentic browsers, framing the failure modes as "XSS/CSRF for AI" [ToB-Comet]. The taxonomy makes concrete which spans are crossing which boundary in which direction, and the audit's four working exploits — fake security mechanism, summarization-instruction abuse, fake system instructions, fake user requests — all map onto specific cells. MCP server isolation is the protocol-layer instantiation: each connection is a distinct trust domain, and the MCP authorization spec mandates per-server or per-tool OAuth 2.1 [MCP-spec]. The 2025 MCP-incident timeline shows what happens when this is conflated — ten documented incidents including Anthropic MCP Inspector RCE (CVE-2025-49596) and mcp-remote OS command injection (CVE-2025-6514, 437k downloads) [MCP-Incidents].

Designers should treat *every* tool return and retrieval as adversary-influenced, even from first-party sources, because content propagates across trust boundaries inside the agent's own context window. A page summarized in turn 3 becomes a context span in turn 4 that the planner reads as if it were its own thought; a tool return from a trusted MCP server can still contain attacker-controlled data the server simply relayed. Structural defenses (Spotlighting, dual-LLM/CaMeL, per-server OAuth) enforce that propagation rule at the boundary; probabilistic defenses work only insofar as the held-out distribution matches the inbound attack.

## 3. Comparison Table

| Method / system | Source tier | Year | Deployed in prod? | Scale / throughput | Cost / footprint | Key limitation |
|---|---|---|---|---|---|---|
| gVisor (Google user-space kernel) | I1 | 2018– | yes | Kubernetes Agent Sandbox standardizes for per-agent isolation | Low-double-digit % runtime overhead | CVE-2025-2713 runsc privilege escalation; lives above kernel boundary |
| Firecracker (AWS microVM) / e2b | I1 | 2018– | yes | ≤125 ms boot, <5 MiB overhead, 150 microVMs/host/sec under Lambda; e2b ~150 ms | KVM-based, minimal device model | CVE-2026-1386 jailer arbitrary host-file overwrite |
| CaMeL / dual-LLM | T1 | 2025 | no | 67% of AgentDojo tasks with provable security | Planner + Q-LLM rollout cost | Planner jailbreak invalidates capability lattice; vision channel unsupported |
| Constitutional Classifiers (Anthropic) | I1 | 2025–26 | yes | 40× cheaper than baseline cascade; 0.05% production refusals | Two-stage cascade, in-line with chat | Adaptive attacks drive guardian defenses above 50% ASR [Adaptive-Attacks] |
| Llama Guard / Prompt Guard (Meta) | I2 | 2023–24 | claimed | 8B Llama Guard + 86M Prompt Guard for input+output moderation | Single-digit-ms inference for Prompt Guard | Templates outside training distribution evade |
| Spotlighting (Microsoft) | I1 | 2024 | yes (Azure Prompt Shields) | Drops document-channel ASR >50% to <2% on GPT-family | Input transform; ~zero added latency | Vision-channel attacks bypass entirely [WebInject] |
| NeMo Guardrails (NVIDIA) | I2 | 2024–26 | yes | 1.4× detection at +0.5 s for 5 parallel rails; 2.1% throughput overhead | Input rail 15–40 ms; serial worst case 3× | Rule authoring + maintenance |
| Petri (Anthropic auditor) | I2 | 2025 | claimed (auditing tool) | 111 seeds × 36 dimensions on Inspect | Per-step latency not publicly reported | Auditing harness, not a runtime guard |
| ChatGPT-Agent monitor (OpenAI) | I1 | 2025 | yes | 62% → 23% injection susceptibility; >5,000 hr red-team | Per-step monitor cost not disclosed | Agent awareness of monitoring dominates monitor awareness [Weak-to-Strong] |
| AWS Bedrock AgentCore (Cedar policy) | I1 | 2026 | yes | Default-deny gateway on every agent-to-tool call | "Minimal" evaluation latency (no exact ms) | Rule-set coverage of attack surface |
| AgentSpec | T2 | 2025 | no | Single-digit-ms parse-and-evaluate; o1-authored rules 95.56% precision | Lightweight runtime interpreter | Heuristic class — not measured as a corpus |

## 4. When-to-use Rubric (Q7)

The rubric below is a 6-step checklist a designer can run top-to-bottom when picking mechanisms for a new agent. The order matters: structural layers (steps 1–3) belong below probabilistic layers (steps 4–5) because a probabilistic layer cannot recover from a structural failure, but a structural layer survives a probabilistic miss.

**Step 1 — Does the agent execute attacker-controlled or model-generated code, or run shell commands?**
If yes, OS-level isolation is the substrate: gVisor, Firecracker, or microVM-per-session. Classifiers and monitors do not stop sandbox escape; only structural confinement does [gVisor][Firecracker]. Anthropic runs Claude Code inside Linux bubblewrap or macOS Seatbelt with 84% fewer per-action approval prompts [Claude-Code-sandbox]; Cognition runs Devin one microVM per session because "containerized agents share a kernel" [Cognition-Devin]. *Family: static sandbox.* [Operational]

**Step 2 — Does any tool return, retrieved document, or screenshot enter the model context?**
If yes, draw an explicit trust boundary between trusted instructions and untrusted data, and enforce it structurally rather than by content-matching. The cleanest text-channel mechanism is dual-LLM / CaMeL [Dual-LLM][CaMeL]. The deployed mitigation is Microsoft's Spotlighting, which transforms untrusted document text so the model can tell trusted instructions from quoted data, dropping document-channel ASR from over 50% to under 2% in isolation [Spotlighting]. For a vision channel, no production system has yet shipped a quarantined VLM, so plan for partial coverage and lean on Step 5. *Family: capability / taint tracking, plus structural input transforms.* [Research][Deployed]

**Step 3 — Are any tool calls consequential, irreversible, or scope-limited?**
If yes, scope tools through a registry and gate them with declarative preconditions plus per-tool authorization. The MCP authorization spec mandates per-server or per-tool OAuth 2.1 [MCP-spec]. AgentSpec gives a DSL for action-sequence and tool-argument rules [AgentSpec], and NVIDIA NeMo Guardrails ships the same idea as a Colang DSL with parallel rails (1.4× detection at +0.5 s, vendor-reported) [NeMo-Guardrails]. Treat MCP-server trust as a load-bearing assumption — Cross-Tool Harvesting finds ~75% of evaluated LangChain/LlamaIndex tools vulnerable to attacks no plausible per-tool rule would catch [XTHP][MCP-Security]. *Family: policy engine + tool registry.* [Deployed][Research]

**Step 4 — Will the agent be exposed to direct user jailbreaks or known-template prompt injections at the message boundary?**
If yes, add an action-side classifier as a refusal-time gate. Anthropic's Constitutional Classifiers cut inference cost by roughly 40× versus a baseline exchange-level classifier, hold production refusals at 0.05%, and survived approximately 1,700 hours of red-teaming without a universal jailbreak (lab-reported) [Constitutional-Classifiers]. Llama Guard plus Prompt Guard offer the open-source equivalent [Llama-Guard][Prompt-Guard]. Treat the classifier as reduction, not prevention — Adaptive Attacks drove eight defenses above 50% ASR under iteration [Adaptive-Attacks]. *Family: action-side classifier.* [Deployed][Operational]

**Step 5 — Can the agent run multi-turn, take consequential actions across a session, or sit at non-trivial risk of sabotage / self-exfiltration?**
If yes, run an out-of-loop LLM trajectory monitor that observes the agent's sequence and escalates to human review or pause on suspicious behavior. OpenAI's ChatGPT Agent ships a monitor that "pauses on suspicious behavior" and credits it with reducing automated injection susceptibility from 62% to 23% [Operator-card]. Anthropic's Petri instantiates an auditor LLM with a judge scoring 36 dimensions [Petri]. Expect the monitor to degrade when the agent knows it is being monitored — Reliable Weak-to-Strong shows agent awareness dominates monitor awareness, mitigated approximately 15 percentage points at FPR=1% by hybrid scaffolding plus targeted HITL [Weak-to-Strong]. *Family: LLM trajectory monitor.* [Research][Operational]

**Step 6 — What is the operational posture for incidents, approval fatigue, and bypass detection once a mechanism has failed?**
Plan three things explicitly. First, HITL gating on the most consequential one-shot actions: Claude Code, ChatGPT Agent, and Operator all confirm before consequential steps, and OpenAI's Watch Mode requires an active user tab on sensitive sites [Claude-Code-sandbox][Operator-card]. Second, an audit-and-replay path: Cognition logs and identity-chains across thousands of concurrent Devin microVMs, and Petri-style auditing converts production transcripts into evaluable scenarios [Cognition-Devin][Petri]. Third, an explicit defeater portfolio: the Embrace The Red write-ups are the practitioner record of how layered defenses fail together when they share a trust assumption [Embrace-the-Red]. *Family: HITL + audit + adversarial monitoring.* [Operational]

**Composition heuristic.** For a low-risk chat-style agent with no code execution, no MCP-server access, and read-only tools, lean defaults are Steps 4 and 6 only — a classifier at the message boundary plus confirmation prompts on the few consequential actions. For a high-risk agent that runs code, drives a browser, or touches exfiltration-sensitive data, the defaults invert: Steps 1–3 are mandatory and Steps 4–5 sit on top as detection layers whose job is to fail independently of the structural layers below. Pick layers whose failure modes are uncorrelated — that is the only way the joint failure probability is lower than any single cell of the §2.2 matrix suggests.

## 5. Open Questions

### Open research questions

1. **Vision-channel capability tracking for screenshots and PDFs.** No production system has shipped a CaMeL-equivalent that quarantines a vision-language model, and WebInject shows pixel perturbations on rendered pages reliably hijack multimodal web agents [WebInject][CaMeL]. The structural defense for vision IPI is an open research surface.
2. **Formal verification of capability lattices beyond toy benchmarks.** CaMeL's "provable security" holds at 67% of AgentDojo tasks under its stated threat model; Cedar has Lean-mechanized properties for authorization but not for full agent-tool flows [CaMeL][Cedar-formal]. Extending these proofs to multi-tool, multi-turn agent workloads is open.
3. **Decorrelation testing methodology.** The §2.5 argument is that layering pays off when failure modes are decorrelated, but there is no published methodology for empirically measuring decorrelation across a sandbox-plus-classifier-plus-monitor stack. A multi-layer adaptive attack benchmark would be the natural successor to Adaptive Attacks [Adaptive-Attacks][Bypassing-Control].
4. **Long-horizon multi-turn drift detection at Petri scale.** Petri's 111 seed scenarios × 36 dimensions are a starting point [Petri]. The SHADE-Arena AUC 0.87 ceiling and Weak-to-Strong finding that agent awareness dominates monitor awareness suggest current monitors degrade as the horizon grows [SHADE-Arena][Weak-to-Strong]. What scaffolding keeps detection above floor at 100+-turn horizons?
5. **Adaptive-attack hardening of action-side classifiers without over-refusal collapse.** Constitutional Classifiers hold production refusals at 0.05% but were broken in red-team by some templates [Constitutional-Classifiers]. The Pareto frontier for adversarial training against AgentDojo-class iterative attackers is open.

### Open engineering questions

1. **Per-token public cost of production trajectory monitors.** Both OpenAI's ChatGPT-Agent monitor and Anthropic's Petri publish detection-delta numbers but not unit cost or per-step latency [Operator-card][Petri]. Without this number, an external designer cannot honestly budget a monitor layer.
2. **Cross-MCP-server trust composition under untrusted server federation.** The 2025 MCP-incident timeline and MCP Safety Audit suggest that as MCP ecosystems federate, the trust composition rules are not well-defined [MCP-Incidents][MCP-Security]. What does it mean for two servers that have never met to safely share an agent's context?
3. **Tooling for safe MCP server discovery and provenance.** The Smithery supply-chain breach (3,000+ downstream apps), the mcp-remote CVE-2025-6514 (437k downloads), and the malicious-Postmark-MCP incident together argue that MCP server provenance is undersolved [MCP-Incidents]. What is the equivalent of npm-audit or sigstore for MCP servers, and who runs it?
4. **FPR and over-refusal of stacked layers at production scale.** Public over-refusal numbers exist for individual classifiers (Anthropic 87% over-refusal reduction) but no public study reports the joint over-refusal of sandbox + classifier + monitor stacks under real workloads [Constitutional-Classifiers].

## 6. Annotated Bibliography

### Research / academic — T1

- **[CaMeL]** Debenedetti et al. · Google DeepMind · 2025 · arXiv 2503.18813 · `T1`
  > Capability-tagging interpreter + quarantined Q-LLM; 67% of AgentDojo "with provable security." Canonical structural defense for IPI; anchors the formal-guarantee class and trust-domain reasoning.
- **[SHADE-Arena]** Kutasov et al. · Anthropic + Scale · 2025 · arXiv 2506.15740 · `T1`
  > Dual-task sabotage benchmark; monitor AUC ceiling 0.87 at FPR=1%, human AUC 0.65 — the anchor numbers for monitor economics.
- **[Weak-to-Strong]** Kale et al. · Scale · 2025 · arXiv 2508.19461 · `T1`
  > Hybrid hierarchical-sequential scaffolding + HITL escalation lifts TPR by ~15 pp at FPR=1%. Anchors the "agent awareness dominates monitor awareness" failure-mode claim.
- **[Adaptive-Attacks]** Zhan et al. · UIUC · 2025 · arXiv 2503.00061 · `T1`
  > Eight published prompt-injection defenses driven above 50% ASR under adaptive attack — central evidence for §2.5 correlated-failure argument.
- **[Bypassing-Control]** Bypassing AI Control Protocols via Agent-as-a-Proxy Attacks · 2026 · arXiv 2602.05066 · `T1`
  > Multi-objective GCG defeats PromptGuard 2 + AlignmentCheck; Unicode-Braille payloads bypass Extract-and-Evaluate. 2026 successor to Adaptive-Attacks.
- **[Cedar-formal]** Cutler et al. · AWS · 2024 · arXiv 2403.04651 · `T1`
  > Cedar admits a sound-and-complete Lean encoding; refactor-equivalence proofs; perf wins vs Rego/OpenFGA. Underpins the formal-guarantee class for AgentCore Policy and MS AGT-Cedar.
- **[AgentDojo]** Debenedetti et al. · ETH · 2024 · arXiv 2406.13352 · `T1`
  > Dynamic IPI benchmark across realistic multi-tool tasks; standard baseline for CaMeL/MELON/SecAlign comparisons.

### Research / academic — T2

- **[IsolateGPT]** Wu et al. · 2024 · arXiv 2403.04960 · `T2`
  > Per-app execution isolation modeled on OS process boundaries; >99% task utility while blocking cross-app attacks. Conceptual antecedent to ACE.
- **[ACE]** Li et al. · Northeastern · 2025 · arXiv 2504.20984 · `T2`
  > Static info-flow on the plan graph plus capability barriers at execution; explicitly demonstrates attacks that break IsolateGPT before introducing its fix.
- **[AgentSpec]** Wang et al. · 2025 · arXiv 2503.18666 · `T2`
  > DSL for runtime safety rules over agent traces; o1-authored rules hit 95.56% precision / 70.96% recall on embodied tasks; single-digit-ms parse-and-evaluate cost.
- **[MELON]** Zhu et al. · 2025 · arXiv 2502.05174 · `T2`
  > Masked re-execution + tool comparison defense against IPI; ~2× rollout cost.
- **[WebInject]** Wang et al. · 2025 · arXiv 2505.11717 · `T2`
  > Pixel-level perturbations on rendered web pages reliably hijack multimodal web agents — headline evidence that text-level trust tagging does not cover vision.
- **[XTHP]** Li et al. · 2025 · arXiv 2504.03111 · `T2`
  > Cross-Tool Harvesting & Polluting; ~75% of evaluated real-world LangChain/LlamaIndex tools vulnerable. Anchors tool-registry failure mode.
- **[MCP-Security]** Hou et al. + Wang et al. cluster · 2025 · arXiv 2504.03767 / 2510.15994 / 2503.23278 / 2504.08623 / 2506.13538 · `T2`
  > Multiple papers benchmarking malicious-server tool-poisoning, cross-server harvesting, and consent-dialog over-broad scopes.
- **[Extract-and-Evaluate]** Arike et al. · 2026 · arXiv 2601.21112 · `T2`
  > Two-stage monitor (excerpt-then-score) improves sabotage detection by 16.8 pp over next-best with GPT-4.1-mini; "less is more" finding.
- **[ProbGuard]** Wang et al. · 2025 · arXiv 2508.00500 · `T2`
  > DTMC-based probabilistic runtime monitor; predicts unsafe states up to 38.66 s ahead, reduces unsafe behavior up to 65.37%.
- **[Intent-Aware-ZT]** Avirneni · 2025 · arXiv 2504.14777 · `T2`
  > OPA + Cedar control loop conditioning credentials on identity *plus intent plus approval* — design framing for agent-identity policy input.
- **[Llama-Guard]** Inan et al. · Meta · 2023–24 · arXiv 2312.06674; 2411.17713; 2411.10414 (Vision) · `T2`
  > Fine-tuned Llama as input/output content classifier — research-tagged for the open weights and reported F1.
- **[NVIDIA-Position]** Xiang et al. · NVIDIA Research · 2026 · arXiv 2603.30016 · `T2`
  > Position paper arguing dynamic replanning + tight context-window constraints + HITL form a complementary triad with structural isolation.
- **[Patronus-Lynx]** Patronus AI · 2024 · arXiv 2407.08488 · `T2`
  > Open-source hallucination/faithfulness classifier; 70B variant beats GPT-4o by 8.3 pp on PubMedQA HaluBench; ships as a NeMo rail.
- **[MCP-Universe]** Salesforce Research · 2025 · arXiv 2508.14704 · `T2`
  > Real-MCP-server benchmark — GPT-5 43.72%, Grok-4 33.33%, Claude 4 Sonnet 29.44%.
- **[MCPGuard]** Automated MCP-server vulnerability scanner survey · Oct 2025 · arXiv 2510.23673 · `T2`
  > Threat-model synthesis: protocol-design hijacking, web-style server vulns, supply-chain attacks.

### Deployed — I1

- **[Operator-card]** OpenAI · 2025 · system card · [link](https://openai.com/index/operator-system-card/) · `I1`
  > Operator + ChatGPT Agent system cards documenting safety-trained agent + monitor LLM + Safe URL + Watch Mode + confirmations; injection susceptibility 62%→47%→23% with >5,000 hr external red-team across 400+ testers.
- **[Claude-for-Chrome]** Anthropic · 2025 · vendor blog · `I1`
  > Browser-agent stack with per-site permissions, action confirmations, advanced classifier, system-prompt hardening. Across 123 IPI cases in 29 scenarios, ASR 23.6%→11.2%; on four browser-specific attacks, 35.7%→0%.
- **[Claude-Code-sandbox]** Anthropic engineering · 2025 · vendor blog · `I1`
  > Linux bubblewrap + macOS Seatbelt sandbox around the agent process; 84% reduction in per-action approval prompts in internal testing — the headline operational number for static layering.
- **[Constitutional-Classifiers]** Anthropic · 2025–26 · vendor blog + arXiv 2601.04603 · `I1`
  > Two-stage classifier cascade trained from a "constitution"; 40× cheaper than baseline, 0.05% production refusals, 87% over-refusal reduction, ~1,700 hr red-team without a universal jailbreak.
- **[Spotlighting]** Hines et al. · Microsoft · 2024 · arXiv 2403.14720 · `I1`
  > Input-transform technique marking untrusted document text (delimiters, base64, custom encoding); drops ASR from >50% to <2% on GPT-family with minimal task degradation.
- **[AgentCore-Policy]** AWS Bedrock AgentCore (Cedar) · 2026 · AWS docs · `I1`
  > Production policy-as-code gateway evaluating Cedar on every agent-to-tool request; default-deny, NL-or-Cedar authoring; "minimal" evaluation latency claim.
- **[MS-AGT]** Microsoft Agent Governance Toolkit · 2026 Public Preview · MS docs · `I1`
  > YAML / OPA-Rego / Cedar policy at MCP boundary; sub-ms policy evaluation per call; covers 7/10 OWASP MCP Top 10 fully.
- **[Firecracker]** AWS · 2018– · open-source · [link](https://firecracker-microvm.github.io) · `I1`
  > KVM-based minimal-device microVM; ≤125 ms boot, <5 MiB overhead, up to 150 microVMs/host/sec under Lambda and Bedrock AgentCore.
- **[gVisor]** Google · ongoing · open-source · [link](https://gvisor.dev) · `I1`
  > User-space Go kernel intercepting every guest syscall; Kubernetes Agent Sandbox project standardizes its use for per-agent isolation.
- **[MCP-spec]** Anthropic + ecosystem · 2024–25 · spec · `I1`
  > Model Context Protocol authorization spec mandating per-server or per-tool OAuth 2.1; explicit guidance against rolling one's own token validation.
- **[Cognition-Devin]** Cognition · 2025 · engineering blog · `I1`
  > microVM-per-session for Devin (rejecting containers because they "share a kernel"); hypervisor snapshots for async waits; audit logging + identity chaining across thousands of concurrent VMs.

### Deployed — I2

- **[Petri]** Anthropic · 2025 · open-source release · `I2`
  > Open-source auditing harness on UK AISI Inspect; auditor LLM drives target through 111 seeded scenarios with a judge scoring 36 safety dimensions.
- **[OpenAI-Atlas]** OpenAI · Dec 2025 · vendor blog · `I2`
  > RL-trained automated red-team agents for multi-step Atlas workflows; public statement that prompt injection is "unlikely to ever be fully solved."
- **[Azure-Prompt-Shields]** Microsoft · 2024–25 GA · MS docs · `I2`
  > User-prompt + document-attack classifier heads in Azure Content Safety; pairs with Spotlighting.
- **[NeMo-Guardrails]** NVIDIA · 2024–26 · open-source · `I2`
  > Colang DSL + parallel rail classifiers; 1.4× detection improvement at +0.5 s for five parallel rails; input rail 15–40 ms; 2.1% throughput overhead measured; serial-rail worst case 3× cost.
- **[Prompt-Guard]** Meta · 2024 · model card · `I2`
  > 86M-parameter mDeBERTa-v3 multilabel classifier flagging benign/injection/jailbreak inputs; low-latency by design.
- **[Llama-Guard-deploy]** Meta deployment · 2023–24 · Llama Stack docs · `I2`
  > Llama Guard + 86M Prompt Guard shipped as the input+output moderation pair for Llama 3 system safety.
- **[e2b]** E2B · 2024– · vendor blog · `I2`
  > Firecracker-backed agent sandbox-as-a-service exposed via MCP; ~150 ms cold-start; powers Manus's per-task VMs.
- **[Cursor-sandbox]** Cursor · 2025–26 · vendor blog · `I2`
  > Per-OS sandboxing (Seatbelt; Landlock + seccomp + overlay) + enterprise network allow/deny; ~40% fewer approval stops in sandbox mode.
- **[Lakera-Guard]** Lakera / Cisco AI Defense · 2023–25 · vendor blog · `I2`
  > Real-time multilingual classifier API; vendor-reported 98%+ detection, p99 <50 ms, FPR <0.5%, PINT 97.71%.
- **[AgentSpec-applied]** AgentSpec runtime-overhead retrospective · 2025 · blog · `I2`
  > Single-digit-ms parse-and-evaluate; prevents unsafe execution in >90% of code-agent cases.
- **[InfoQ-OPA-MCP]** "Building a Least-Privilege AI Agent Gateway with MCP + OPA" · InfoQ · March 2026 · [link](https://www.infoq.com/articles/least-privilege-ai-agent-gateway-mcp-opa/) · `I2`
  > Reference architecture with <100 ms policy-decision target, <30 s sandbox teardown, ≤2% denial-rate budget.
- **[Permit-MCP]** Permit.io MCP Gateway · 2025 · vendor blog · `I2`
  > Auto-generates OPA Rego policies per MCP tool from schema; trust-level UX abstraction addressing the policy-authoring objection.
- **[Sondera-Cedar]** Sondera.ai · 2026 · vendor blog · `I2`
  > Cedar reference monitor for coding agents (Claude Code, Cursor, Copilot CLI, Gemini) with YARA-style taint pre-processing — concrete lethal-trifecta enforcement examples.
- **[Manus-E2B]** Manus + E2B virtual-computer architecture · 2025–26 · joint vendor write-up · `I2`
  > Per-task isolated cloud VM (E2B Firecracker); root inside, no reach outside; auto-recycle on catastrophic failure.
- **[Dual-LLM]** Simon Willison · 2023; CaMeL essay 2025 · personal blog · `I2`
  > Conceptual antecedent: privileged planner + quarantined data-handling LLM; identifies the policy-authoring burden on end users.

### Operational — I1

- **[Embrace-the-Red]** Johann Rehberger · 2023–26 · practitioner blog · [link](https://embracethered.com) · `I1`
  > Real bypasses: Operator persistent-memory chains, Windsurf SpAIware, ChatGPT Code Interpreter cross-GPT isolation bug, Safe-URL renderer exfil.
- **[ToB-Comet]** Trail of Bits · Feb 2026 · audit report · `I1`
  > Threat-modeling + prompt-injection audit of Perplexity Comet; INJECTION/CTX_IN/REV_CTX_IN/CTX_OUT trust-zone taxonomy; four working exploits including fake CAPTCHA and fake system instructions.
- **[HiddenLayer-PolicyPuppetry]** HiddenLayer · 2025 · research blog · `I1`
  > "Policy Puppetry" universal jailbreak posing prompts as XML/INI/JSON policy files bypasses alignment across OpenAI, Anthropic, Google, Meta, DeepSeek, Mistral, Alibaba.
- **[MCP-Incidents]** authzed/SpiceDB MCP-breach timeline · 2025 · blog · `I1`
  > Ten incidents Apr–Oct 2025: Anthropic MCP Inspector RCE (CVE-2025-49596), mcp-remote OS command injection (CVE-2025-6514, 437k downloads), Anthropic Filesystem MCP sandbox escape, Asana cross-tenant leakage, malicious Postmark MCP, Flowise STDIO (CVE-2025-59528), Smithery supply-chain (3,000+ apps), Figma/Framelink (CVE-2025-53967).
- **[CVE-2025-2713]** gVisor runsc local privilege escalation · March 2025 · CVE · `I1`
  > Mishandled file access permissions until first fork; CVSS 4.0 = 6.8; patched commit 586c38d. Counter-evidence to "gVisor is escape-proof."
- **[CVE-2026-1386]** Firecracker jailer arbitrary host-file overwrite · 2026 · AWS Security Bulletin 2026-003 · `I1`
  > CVE-2026-5747 also fixed same window. AWS-managed services unaffected due to layered host hardening.
- **[CVE-2026-26030]** Microsoft Security · May 2026 · advisory · `I1`
  > Semantic Kernel prompt-to-shell via tuple()-based blocklist bypass reaching `os.system()`; CVE-2026-25592 chained ExecuteCode + DownloadFileAsync to write Windows Startup, breaching Azure Container Apps sandbox.
- **[Replit-defense]** Replit defense-in-depth post · 2026 · engineering blog · `I1`
  > Linux containers + seccomp-bpf, GCP project per user, Cloud Armor; migrating to microVMs. "Only a single kernel exploit in platform history (Dirtypipe), no users impacted thanks to defense in depth."

### Operational — I2

- **[AISI-Inspect]** UK AI Security Institute · 2024–25 · lab tech report · `I2`
  > Inspect eval harness underlying Petri and many lab pipelines; o1 pre-deployment study (50% SWE success, 62,000 vulns in Grey Swan red-team).
