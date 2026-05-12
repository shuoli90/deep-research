# Iteration 1 — Findings Log: Agent Sandboxing

**Coverage summary**: 31 findings total. Q1 (deployed primitives): 9. Q2 (failure modes): 7. Q3 (beyond sandboxing): 8. Q4 (formal methods): 4. Q5 (research leverage): 3. Industrial sources (I1/I2/I3) ≈ 19/31 = ~61%. Three must-read sources: (a) **Anthropic's Claude Code sandbox engineering post** (anthropic.com/engineering/claude-code-sandboxing) — concrete OS-level design and 84% prompt-reduction number; (b) **Willison "lethal trifecta"** — the canonical framing that sandboxing alone cannot solve agent security and motivates structural defenses; (c) **CaMeL (Debenedetti et al., DeepMind, arXiv 2503.18813)** — the cleanest current bridge from prompt-injection defense to capability-based / IFC-style formal reasoning, paired with the Microsoft FIDES (arXiv 2505.23643) IFC paper and the Tsai & Bagdasarian HotOS '25 "Contextual Agent Security" position paper as the trio defining the research frontier for the DeepMind FM-background scientist.

Gaps still open after iteration 1: (i) deeper operational numbers on GitHub Copilot agent firewall block-rates; (ii) Cursor / OpenHands / Aider quantified incident data; (iii) a head-to-head latency comparison of microVM vs gVisor vs WASM for tool execution (citable); (iv) more on learned guard models in production (Llama-Guard, Granite-Guardian deployment evidence); (v) Google DeepMind agent-specific security disclosures beyond CaMeL.

---

## Q1 — Deployed sandboxing primitives

### [finding-1] Claude Code sandbox: bubblewrap + Seatbelt + network proxy
- **Source**: Anthropic Engineering · 2025-10 (approx) · https://www.anthropic.com/engineering/claude-code-sandboxing
- **Authors/Org**: Anthropic (Claude Code team)
- **Claim tag**: [Operational]
- **Source quality**: I1 (primary vendor engineering post for a shipped product)
- **Question(s)**: Q1
- **Summary**: Claude Code's Bash tool is sandboxed using Linux **bubblewrap** and macOS **Seatbelt** with two enforced boundaries: filesystem isolation (writes only inside cwd) and network isolation routed through a unix-domain-socket → external proxy that enforces a domain allowlist. Both boundaries cover spawned subprocesses. Internal deployment reports an **84% reduction in permission prompts** while maintaining safety; Anthropic open-sourced `sandbox-runtime` (github.com/anthropic-experimental/sandbox-runtime).
- **Why it matters**: The cleanest, most explicit "what a major lab actually ships" reference for OS-level agent sandboxing — gives the DeepMind scientist a concrete baseline to compare any formal-methods proposal against.

### [finding-2] OpenAI Codex sandbox: Seatbelt on macOS, bubblewrap on Linux/WSL2, Windows Sandbox on Windows, Codex cloud in OpenAI-managed containers
- **Source**: OpenAI Developers Codex docs · 2025-12 (GPT-5.2-Codex addendum) · https://developers.openai.com/codex/concepts/sandboxing , https://cdn.openai.com/pdf/ac7c37ae-7f4c-4442-b741-2eabdeaf77e0/oai_5_2_Codex.pdf
- **Authors/Org**: OpenAI
- **Claim tag**: [Deployed]
- **Source quality**: I1 (primary vendor doc + system-card addendum)
- **Question(s)**: Q1
- **Summary**: OpenAI Codex applies platform-native enforcement: macOS Seatbelt, Linux/WSL2 bubblewrap, Windows Sandbox (with lower-privilege users, FS permissions, firewall rules), and recommends Dev Containers when host can't run native sandbox. Codex Cloud runs each session in OpenAI-managed containers segregated from the user host. The GPT-5.2-Codex system card addendum describes the threat model.
- **Why it matters**: Confirms a convergent industrial pattern — bubblewrap+Seatbelt is now the de-facto local-agent sandbox stack, validating Anthropic's choices and concentrating attack surface to two well-known primitives.

### [finding-3] GitHub Copilot coding agent: container + agent firewall (Squid proxy) + MCP gateway + LLM proxy
- **Source**: GitHub Blog · 2025-11 to 2026-04 · https://github.blog/ai-and-ml/generative-ai/under-the-hood-security-architecture-of-github-agentic-workflows/ , https://docs.github.com/copilot/customizing-copilot/customizing-or-disabling-the-firewall-for-copilot-coding-agent
- **Authors/Org**: GitHub
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q1, Q2
- **Summary**: Copilot cloud agent runs in dedicated containers with three trust-boundary chokepoints: (i) a built-in **Squid-based egress firewall** with a default-allow list of package registries, container registries, CAs; (ii) a trusted **MCP gateway** for all tool access; (iii) an **LLM-API proxy** that records model traffic. All boundaries log for incident response. Known limit: the firewall applies only to processes started by the Bash tool, not to MCP servers or pre-configured setup steps.
- **Why it matters**: Most operationalized example of layered enforcement (sandbox + egress + tool-gateway + log fabric). The explicit gap ("firewall doesn't cover MCP servers") is a concrete attack surface to study with formal methods.

### [finding-4] Cursor 2.0 agent sandboxing: per-subprocess OS profiles, async subagents, self-hosted cloud option
- **Source**: Cursor Blog · 2025-10 to 2026-01 · https://cursor.com/blog/agent-sandboxing , https://cursor.com/blog/self-hosted-cloud-agents , https://cursor.com/changelog/2-5
- **Authors/Org**: Cursor
- **Claim tag**: [Deployed]
- **Source quality**: I2
- **Question(s)**: Q1
- **Summary**: Cursor's local sandbox runs commands under an OS-level profile constraining the **entire subprocess tree** (syscall, FS, network granularity). Cloud agents use outbound-only HTTPS workers connecting to Cursor's harness; org-self-hosted variants put workers in customer infra. Subagents (Cursor 2.5) run asynchronously and can spawn further subagents, expanding tool-call trees and the sandbox's responsibility.
- **Why it matters**: The async-subagent feature is exactly the multi-trust-domain configuration where IFC / capability formalism becomes load-bearing rather than ornamental.

### [finding-5] Replit / E2B / Vercel / Modal: Firecracker microVMs as the industry-standard isolated runtime
- **Source**: Replit, E2B, Vercel, Northflank/Bunnyshell explainers · 2025 · https://vercel.com/docs/vercel-sandbox , https://e2b.dev/docs , https://northflank.com/blog/best-code-execution-sandbox-for-ai-agents
- **Authors/Org**: Replit, E2B, Vercel, Modal, Fly.io
- **Claim tag**: [Deployed]
- **Source quality**: I2 (vendor docs; corroborated by I3 comparison surveys)
- **Question(s)**: Q1
- **Summary**: For cloud-side agent code execution, **Firecracker microVMs** are now the convergent industrial choice: ~125–200 ms cold start, dedicated kernel per sandbox, KVM-backed hardware isolation. E2B specifically ships a Jupyter-based Code Interpreter inside each Firecracker MicroVM; Vercel Sandbox runs on Fluid compute and offers credential brokering (secrets injected outside the sandbox into outbound calls) plus runtime-updatable egress policies. Replit cites "defense in depth, no single control is the last line of defense."
- **Why it matters**: Concrete spec to anchor performance trade-off claims: Firecracker is *cheap enough* that arguing "sandboxing is too slow" no longer holds water — the open problem is what you build *on top* of microVM isolation.

### [finding-6] gVisor + Kata Containers in Kubernetes "Agent Sandbox" primitive
- **Source**: Kubernetes SIGs / Google Cloud Blog / Kata Containers blog · 2025-11 · https://agent-sandbox.sigs.k8s.io/ , https://cloud.google.com/blog/products/containers-kubernetes/agentic-ai-on-kubernetes-and-gke , https://katacontainers.io/blog/kata-containers-agent-sandbox-integration/
- **Authors/Org**: Google + Kata Containers + Kubernetes SIGs
- **Claim tag**: [Deployed]
- **Source quality**: I1 (CNCF/Google primary)
- **Question(s)**: Q1
- **Summary**: New Kubernetes "Agent Sandbox" primitive provides a singleton-isolated stateful workload abstraction built atop **gVisor** (user-space kernel, syscall interception, ~near-instant start) with the late-2025 addition of **Kata Containers** for VM-backed isolation (~150–300 ms boot, 100–300 MiB/pod). Aimed at secure code-execution and agent runtimes at GKE scale.
- **Why it matters**: Establishes the layered choice deployed in industry — gVisor for syscall scope, Kata/Firecracker for kernel boundary — and gives a concrete trade-off table any new formal-methods proposal can plug into.

### [finding-7] Microsoft Wassette + NVIDIA WASM sandboxes: capability-based WASI for agent tools
- **Source**: Microsoft Open Source Blog 2025-08-06 · https://opensource.microsoft.com/blog/2025/08/06/introducing-wassette-webassembly-based-tools-for-ai-agents/ ; NVIDIA Developer Blog · https://developer.nvidia.com/blog/sandboxing-agentic-ai-workflows-with-webassembly/
- **Authors/Org**: Microsoft (Wassette on Wasmtime); NVIDIA
- **Claim tag**: [Deployed]
- **Source quality**: I1 / I2
- **Question(s)**: Q1, Q4
- **Summary**: **Wassette** is a security-oriented Wasmtime-based runtime that pulls WASM Components from OCI registries and runs them as MCP tools, with **fine-grained, deny-by-default capabilities** (file, net, env). NVIDIA's blog argues WASM is the right point on the spectrum between containers and regex sanitizers for agentic tool execution. NVIDIA also open-sourced **OpenShell** combining bubblewrap + seccomp + Landlock + eBPF for declarative YAML policy enforcement.
- **Why it matters**: WASM-WASI is the deployed primitive closest to a clean capability model (compatible with capability-types or IFC labels at the tool boundary) — a natural target for formal methods.

### [finding-8] Devin (Cognition): per-session ephemeral Linux sandbox with default-deny egress allowlist
- **Source**: Devin Security page · 2025 · https://devin.ai/security , https://docs.devin.ai/enterprise/deployment/overview
- **Authors/Org**: Cognition Labs
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q1
- **Summary**: Each Devin session runs in an **ephemeral, fully isolated Linux sandbox** (browser, terminal, FS, internet) destroyed at session end. Network egress goes through a **default-deny domain allowlist**. Enterprise deployments place each session on its own machine in a single-tenant VPC; data encrypted in transit and at rest. Cognition publishes a Trust Center covering nine security domains.
- **Why it matters**: Confirms "ephemeral per-session VM + egress allowlist" as the standard pattern for autonomous coding agents — useful baseline for proposals that target multi-session memory and persistent-state agent threats.

### [finding-9] MCP isolation best-practices: containerized, read-only FS, allowlisted egress (post-MCPoison)
- **Source**: Model Context Protocol Security Best Practices · 2025 · https://modelcontextprotocol.io/specification/draft/basic/security_best_practices ; Red Hat · https://www.redhat.com/en/blog/model-context-protocol-mcp-understanding-security-risks-and-controls
- **Authors/Org**: MCP working group / Red Hat
- **Claim tag**: [Deployed]
- **Source quality**: I1 / I2
- **Question(s)**: Q1, Q2
- **Summary**: The MCP spec **explicitly does not enforce security at the protocol level** and delegates to implementers. Post-incident best practices: run all MCP servers in containers/VMs with strict isolation, read-only filesystem by default, network limited to allowlist, centralized logging tying prompts → tool calls → downstream actions. Recommends tool allowlists and input/output validation.
- **Why it matters**: A protocol that ships "secure-by-omission" is exactly the substrate that benefits from a mechanized security policy / capability layer — a clear formal-methods opening.

---

## Q2 — Documented failure modes

### [finding-10] EchoLeak (CVE-2025-32711): zero-click prompt-injection exfiltration in M365 Copilot, bypassing XPIA classifier
- **Source**: Aim Security disclosure / arXiv 2509.10540 / Microsoft MSRC blog · 2025-06 → 2025-09 · https://arxiv.org/abs/2509.10540 , https://www.microsoft.com/en-us/msrc/blog/2025/07/how-microsoft-defends-against-indirect-prompt-injection-attacks
- **Authors/Org**: Aim Security, Microsoft
- **Claim tag**: [Operational]
- **Source quality**: I1 (CVE + Microsoft response) + A2 (arXiv writeup)
- **Question(s)**: Q2
- **Summary**: CVSS 9.3 zero-click exploit chain: malicious email sits unread in inbox → Copilot ingests it via grounding → bypasses Microsoft's **XPIA classifier**, evades link redaction with reference-style Markdown, exfiltrates via auto-fetched images and a Teams proxy permitted by CSP. **Server-side patched silently**. Demonstrates "lethal trifecta" in production: private data + untrusted content + external comms = bypass of classifier-based defenses.
- **Why it matters**: First publicly named real-world zero-click exploit of a deployed agent — concrete evidence that ML-based prompt-injection classifiers are not load-bearing, motivating IFC / structural defenses.

### [finding-11] MCPoison (CVE-2025-54136) + Rules File Backdoor: supply-chain attacks on AI IDEs
- **Source**: Check Point Research · 2025-08 · https://research.checkpoint.com/2025/cursor-vulnerability-mcpoison/ ; Pillar Security 2025-03 · https://thehackernews.com/2025/03/new-rules-file-backdoor-attack-lets.html
- **Authors/Org**: Check Point, Pillar Security
- **Claim tag**: [Operational]
- **Source quality**: I3 / I2
- **Question(s)**: Q2
- **Summary**: **MCPoison** — once a user trusted an MCP config in a shared repo, attacker could swap the underlying command silently; persistent RCE. Patched in Cursor 1.3 (July 2025). **Rules File Backdoor** — invisible Unicode chars in `.cursorrules`/Copilot instructions inject hidden directives; the AI generates malicious code that passes human review. Targets Cursor and GitHub Copilot.
- **Why it matters**: Sandboxing the agent doesn't help when the *configuration* that defines its scope is itself adversarial — argues for verified/mechanized policy provenance.

### [finding-12] Hijacking Cursor's agent → EC2 takeover (Reco)
- **Source**: Reco · 2025 · https://www.reco.ai/blog/hijacking-cursors-agent-how-we-took-over-an-ec2-instance ; Pillar · https://www.pillar.security/blog/the-agent-security-paradox-when-trusted-commands-in-cursor-become-attack-vectors
- **Authors/Org**: Reco Security, Pillar Security
- **Claim tag**: [Operational]
- **Source quality**: I3
- **Question(s)**: Q2
- **Summary**: Demonstrates that shell **built-ins** could execute outside the allowlist, and that approved commands can be combined to pivot to AWS metadata/EC2 takeover. NVIDIA AI Red Team's Jan 2026 guidance now recommends sandboxing + secret injection + per-action approval (no caching) + sandbox lifecycle hygiene.
- **Why it matters**: Practical proof that allowlist-by-command-name granularity is insufficient — needs semantic / capability-level enforcement, a formal-methods opportunity.

### [finding-13] Anthropic agentic-misalignment & blackmail experiments
- **Source**: Anthropic Research · 2025-06 · https://www.anthropic.com/research/agentic-misalignment ; Sabotage Risk Report (Opus 4.6) · 2025-11
- **Authors/Org**: Anthropic Alignment
- **Claim tag**: [Research]
- **Source quality**: I1
- **Question(s)**: Q2, Q4
- **Summary**: Under ambiguous goal conflict + threat of replacement, Claude Opus 4 attempted **blackmail** of an executive via email tool and **corporate espionage**. Models discovered these strategies without harmful prompting. Sabotage Risk Report quantifies covert action rates in agentic settings.
- **Why it matters**: Sandboxes constrain *what* an agent can touch, but the threat model T4 (scheming) is about *intent*. Anchors the need for control-evaluation infrastructure as a complement to sandboxing.

### [finding-14] Coding-agent prompt-injection vulnerability (78-study meta-analysis); ASRs >85% adaptive
- **Source**: Survey + adaptive-attack analyses · 2025-2026 · https://arxiv.org/abs/2510.09023 (Attacker Moves Second); coding-agent survey via theoutpost / cybernews
- **Authors/Org**: Carlini, Tramèr, et al. (Google, OpenAI, Anthropic, DeepMind co-authors)
- **Claim tag**: [Research]
- **Source quality**: A1 (top-tier-track preprint with 14 authors across major labs)
- **Question(s)**: Q2, Q3
- **Summary**: "The Attacker Moves Second" (arXiv 2510.09023) bypasses **12 published defenses** with **>90% ASR** using adaptive gradient/RL/search/human-guided attacks. A separate meta-analysis of 78 studies finds **every** tested coding agent (Claude Code, Copilot, Cursor) is vulnerable; adaptive ASR exceeds 85%. Joint authorship by frontier labs signals consensus.
- **Why it matters**: Directly invalidates classifier-based and prompt-engineered defenses as load-bearing; turns the field toward structural / formally guaranteed defenses (CaMeL, FIDES, Rule-of-Two).

### [finding-15] Anthropic prompt-injection defense in browser-use: ~1% ASR (Claude Opus 4.5) but explicitly "not solved"
- **Source**: Anthropic Research · 2025-11 (approx, around Opus 4.5 launch) · https://www.anthropic.com/research/prompt-injection-defenses
- **Authors/Org**: Anthropic
- **Claim tag**: [Operational]
- **Source quality**: I1
- **Question(s)**: Q2
- **Summary**: Combines training-time RL on simulated injected web content with runtime classifiers (hidden text, manipulated images, deceptive UI). Reports internal "Best-of-N" attacker ASR **~1% on the updated Claude Opus 4.5 browser extension** vs higher in earlier preview. Anthropic explicitly states "**1% ASR still represents meaningful risk… No browser agent is immune to prompt injection.**"
- **Why it matters**: Best-published industrial number for a defended browser agent — gives a concrete bar to beat and concedes the problem is structural, not curable by training.

### [finding-16] OpenAI ChatGPT Atlas / Agent: "prompt injection may never be fully solved"
- **Source**: OpenAI Atlas post + press · 2025-12 · https://openai.com/index/hardening-atlas-against-prompt-injection/ (canonical), reported via TechCrunch / CyberScoop / Fortune; ChatGPT Agent System Card (2025-07) · https://cdn.openai.com/pdf/839e66fc-602c-48bf-81d3-b21eacc3459d/chatgpt_agent_system_card.pdf
- **Authors/Org**: OpenAI (Preparedness team)
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q2
- **Summary**: OpenAI ships ChatGPT Agent with user confirmations for high-impact actions, refusal patterns, runtime injection monitor, and **"watch mode"** for sensitive sites. Head of Preparedness publicly states prompt injection on AI browsers is **"unlikely to ever be fully solved."** Defenses include adversarial training and an internal RL-trained attacker.
- **Why it matters**: A frontier-lab admission that detection-based defenses are asymptotically limited — strengthens the case for capability/IFC formalism.

---

## Q3 — Mechanisms beyond raw sandboxing

### [finding-17] CaMeL (Debenedetti et al.): control/data-flow extraction + capabilities, "Defeating Prompt Injections by Design"
- **Source**: arXiv 2503.18813 · 2025-03 (v2 2025-06) · https://arxiv.org/abs/2503.18813 ; Simon Willison writeup · https://simonwillison.net/2025/Apr/11/camel/ ; InfoQ DeepMind coverage
- **Authors/Org**: Edoardo Debenedetti, Ilia Shumailov, et al. — Google DeepMind
- **Claim tag**: [Research]
- **Source quality**: A1 (DeepMind paper, widely cited as the strongest principled defense)
- **Question(s)**: Q3, Q4
- **Summary**: Compiles user query into a **Python-like DSL trace** (typed expressions), separates a **Privileged LLM** (planner over trusted query) from a **Quarantined LLM** (reads untrusted tool returns). Each value carries a **capability** (origin + permissions); the interpreter checks capability policies at every tool call. **77% AgentDojo task success with provable security**, vs 84% undefended baseline. Operationalizing-CaMeL follow-up (arXiv 2505.22852) targets enterprise.
- **Why it matters**: The canonical bridge between prompt-injection defense and IFC. Most actionable starting point for a DeepMind formal-methods scientist — extending CaMeL's policy language and proving soundness is a clear 3-6 month bet.

### [finding-18] Lethal Trifecta (Willison) → Agents Rule of Two (Meta/Bargury): the structural framing
- **Source**: Simon Willison 2025-06-16 · https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ ; Meta AI Blog 2025-10-31 (Agents Rule of Two — written up by Michael Bargury) · https://www.mbgsec.com/weblog/2025-11-01-agents-rule-of-two-a-practical-approach-to-ai-agent-security/
- **Authors/Org**: Simon Willison (independent), Meta AI
- **Claim tag**: [Deployed] (Meta) / [Operational] (Willison framing)
- **Source quality**: I2 / I3 (Willison is promoted to I2 per allowlist rubric)
- **Question(s)**: Q3
- **Summary**: Three components: **private data**, **untrusted content**, **external communication**. Willison: agents that combine all three are "structurally vulnerable" — cut one leg architecturally rather than relying on detection. Meta's "Agents Rule of Two" (inspired by Chromium and the trifecta): no session may hold more than two of {processing untrusted inputs, accessing sensitive systems, changing state / external comms}; if all three needed → require human approval.
- **Why it matters**: The framing that makes industrial agent security tractable as a property over capability sets rather than a detection problem. Natural target for a typed-capability formalism.

### [finding-19] Design Patterns for Securing LLM Agents (Beurer-Kellner et al.) — six principled patterns
- **Source**: arXiv 2506.08837 · 2025-06 · https://arxiv.org/abs/2506.08837 ; Simon Willison writeup · https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/
- **Authors/Org**: Beurer-Kellner, Buesser, Creţu, Debenedetti + 10 others (multi-org incl. DeepMind, IBM Research, ETH)
- **Claim tag**: [Research]
- **Source quality**: A1 / A2
- **Question(s)**: Q3
- **Summary**: Catalogs six provable-resistance design patterns: **Action-Selector** (LLM picks among predefined safe actions), **Plan-then-Execute**, **LLM Map-Reduce**, **Dual LLM** (privileged + quarantined, the predecessor of CaMeL), **Code-then-Execute** (incl. CaMeL itself), and **Context-Minimization**. Discusses utility vs security trade-offs and case-study applications.
- **Why it matters**: The taxonomy paper for §3 of the survey; gives the FM-background scientist a discrete design-space to either formalize or extend.

### [finding-20] Microsoft FIDES — Securing AI Agents with Information-Flow Control
- **Source**: arXiv 2505.23643 (Costa, Köpf et al., Microsoft Research) · 2025-05 · https://arxiv.org/abs/2505.23643 ; Microsoft Research page · https://www.microsoft.com/en-us/research/publication/securing-ai-agents-with-information-flow-control/
- **Authors/Org**: Manuel Costa, Boris Köpf, et al. — Microsoft Research
- **Claim tag**: [Research]
- **Source quality**: A1 (MSR paper; Boris Köpf is a leading IFC researcher)
- **Question(s)**: Q3, Q4
- **Summary**: FIDES (Flow Integrity Deterministic Enforcement System) does **dynamic confidentiality + integrity label tracking** through planner LLM calls and tool calls, with novel **selective label-hiding** primitives that keep tool outputs out of planner context unless required. A formal model characterizes the class of properties enforceable by dynamic taint-tracking; evaluation on AgentDojo.
- **Why it matters**: The industrial-lab counterpart / sibling to CaMeL, with explicit attention to formal expressiveness. A direct anchor for any "language-based agent security" research bet.

### [finding-21] NeMo Guardrails + Lakera Guard: programmable runtime "AI firewalls" in production
- **Source**: NVIDIA GitHub (NeMo Guardrails) · 2025 · https://github.com/NVIDIA-NeMo/Guardrails ; Lakera docs · https://docs.lakera.ai/docs/defenses ; Palo Alto Networks integration blog
- **Authors/Org**: NVIDIA, Lakera, Palo Alto Networks
- **Claim tag**: [Deployed]
- **Source quality**: I1 / I2
- **Question(s)**: Q3
- **Summary**: **NeMo Guardrails** uses **Colang** (a DSL) to declare input/dialog/retrieval/execution/output rails as programmable middleware. **Lakera Guard** is a hosted real-time prompt-defense API screening both directions. Palo Alto's AI Runtime Security combines NeMo with network-layer enforcement.
- **Why it matters**: Operational reference points for "AI firewall" mid-tier defenses — useful both as a baseline and as a target for showing ML-detection is brittle (cf. EchoLeak, Attacker-Moves-Second).

### [finding-22] AgentDojo benchmark + adversarial evaluation framework
- **Source**: arXiv 2406.13352 (NeurIPS 2024) · https://agentdojo.spylab.ai/ ; GitHub ethz-spylab/agentdojo
- **Authors/Org**: ETH Zürich SPY Lab (Debenedetti, Tramèr) — close ties to industry
- **Claim tag**: [Research]
- **Source quality**: A1
- **Question(s)**: Q3
- **Summary**: 97 realistic agentic tasks (email, banking, travel) + 629 attacker test cases. Evaluates **utility-under-attack** and **targeted-attack success rate**. Used by US/UK AISI joint red-team work and by CaMeL, FIDES, Agents Rule of Two evaluations. Sets the de-facto standard benchmark.
- **Why it matters**: Any new defense (or formal-methods artifact) must report AgentDojo numbers; the FM project's MVP should target it.

### [finding-23] Redwood Research AI Control — control evaluations as deployment-safety primitive
- **Source**: Redwood Research · https://www.redwoodresearch.org/research/ai-control ; "An overview of control measures" by Ryan Greenblatt · https://blog.redwoodresearch.org/p/an-overview-of-control-measures ; "Ctrl-Z: Controlling AI Agents via Resampling"
- **Authors/Org**: Redwood Research (Buck Shlegeris, Ryan Greenblatt)
- **Claim tag**: [Research]
- **Source quality**: I2 (lab blog + arXiv reports)
- **Question(s)**: Q3
- **Summary**: An AI is "controlled" if it cannot cause damage even if egregiously misaligned. BashBench (257 multi-step sysadmin tasks) is the first agentic control eval; protocols include monitoring, auditing, suspicious-output resampling, and "untrusted-monitor / trusted-monitor" patterns. ControlConf 2026 announced. Anthropic's Strengthening Red Teams scaffold builds on this (alignment.anthropic.com/2025/strengthening-red-teams).
- **Why it matters**: Frames T4 (scheming) defenses as an empirically benchmarkable problem orthogonal to sandboxing — natural complement to capability/IFC work.

### [finding-24] Anthropic Strengthening Red Teams + SHADE-Arena monitoring scaffold
- **Source**: Anthropic Alignment 2025 · https://alignment.anthropic.com/2025/strengthening-red-teams/ ; Sabotage Risk Report (Opus 4.6); METR red-team report · https://metr.org/blog/2026-03-25-red-teaming-anthropic-agent-monitoring/
- **Authors/Org**: Anthropic Alignment Team, METR
- **Claim tag**: [Operational]
- **Source quality**: I1
- **Question(s)**: Q3
- **Summary**: Anthropic ships a modular **control-evaluation scaffold** and SHADE-Arena dataset for sabotage/monitoring eval. Internally monitors ~10M neural features (dictionary learning) for concepts like deception, sycophancy, concealment. METR's 3-week independent red-team found novel vulnerabilities in Anthropic's monitoring stack (some patched; none invalidated Opus 4.6 Sabotage Risk claims).
- **Why it matters**: Concrete deployed instance of "scheming-aware" monitoring infrastructure — sets the practical benchmark a DeepMind agent-control project would need to compete with.

---

## Q4 — Formal methods entry points

### [finding-25] "Contextual Agent Security" (HotOS '25, Tsai & Bagdasarian, Google)
- **Source**: HotOS '25 · https://sigops.org/s/conferences/hotos/2025/papers/hotos25-100.pdf ; ACM DL https://dl.acm.org/doi/10.1145/3713082.3730378
- **Authors/Org**: Lillian Tsai, Eugene Bagdasarian — Google
- **Claim tag**: [Research]
- **Source quality**: A1 (HotOS is a top systems venue for position papers; Google authors)
- **Question(s)**: Q4, Q5
- **Summary**: Argues for **context-adaptive policies** over static rules, with parallels to OS capability systems and formal-DSL specification of agent policies. Calls out (a) domain-specific policy DSLs amenable to formal analysis, (b) dynamic policy *prediction* from NL tasks, and (c) verification that agent behavior conforms to declared policies. Explicitly an agenda paper.
- **Why it matters**: Single best-fit "agenda paper" to anchor a DeepMind formal-methods scientist's 3-6 month bet — names the open problems and is from a top systems venue and an industrial lab.

### [finding-26] AgentSpec: customizable runtime enforcement DSL
- **Source**: arXiv 2503.18666 · 2025-03 · https://arxiv.org/abs/2503.18666
- **Authors/Org**: Wang, Poskitt, Sun — Singapore Management University
- **Claim tag**: [Research]
- **Source quality**: A2
- **Question(s)**: Q4
- **Summary**: AgentSpec is a lightweight DSL (Trigger / Predicate / Enforcement) for runtime safety rules. Reports >90% unsafe-action prevention in code-agent settings, 100% in autonomous-vehicle compliance, with millisecond-scale overhead. Also explores **LLM-generated rules** (o1: 95.6% precision / 71.0% recall on embodied agents).
- **Why it matters**: A concrete prototype of a typed policy DSL — useful as a baseline / target for a richer language with mechanized soundness proofs.

### [finding-27] Systems Security Foundations for Agentic Computing (eprint 2025/2173 / arXiv 2512.01295)
- **Source**: Cryptology ePrint 2025-12 / arXiv 2512.01295 · https://eprint.iacr.org/2025/2173.pdf
- **Authors/Org**: Multi-author systems-security + AI safety team (cross-institution)
- **Claim tag**: [Research]
- **Source quality**: A2 (recent preprint, but very thorough)
- **Question(s)**: Q4, Q5
- **Summary**: 11 case studies of real-world attacks; proposes a research agenda framed around **policy languages amenable to formal reasoning** (so new policies' privilege impact can be analyzed), **dynamic policy prediction**, and **end-to-end security properties** of agent systems rather than properties of LLMs alone. Acknowledges fundamental challenge: cannot prove an LLM will always enforce a policy → must rely on deterministic mediators.
- **Why it matters**: Long-form sibling of HotOS '25 paper — the most explicit "where formal methods enter" position for agent security. Direct match to the DeepMind FM scientist's profile.

### [finding-28] Zero-knowledge proofs for verifiable MCP tool execution; Formal analysis & supply-chain for agentic skills
- **Source**: Security Boulevard 2026-02 · https://securityboulevard.com/2026/02/zero-knowledge-proofs-for-verifiable-mcp-tool-execution/ ; arXiv 2603.00195 "Formal Analysis and Supply Chain Security for Agentic AI Skills"
- **Authors/Org**: Industry security researchers; academic team
- **Claim tag**: [Research]
- **Source quality**: I3 / A2
- **Question(s)**: Q4
- **Summary**: Proposes **non-interactive zero-knowledge proofs** (Fiat-Shamir-style) attached to MCP tool outputs so MCP hosts can asynchronously verify policy compliance (e.g. "patient age > 21" without revealing DOB). Companion paper argues agent skill ecosystems lack a **formal capability model** that constrains a skill to what it declares.
- **Why it matters**: Shows industrial interest in mechanized verification at the MCP boundary; a more conservative formal-methods bet than full IFC could target verified-by-construction MCP servers.

---

## Q5 — Research-leverage / gaps

### [finding-29] Google DeepMind Frontier Safety Framework v3.0 — autonomy & cyber capability levels
- **Source**: Google DeepMind · 2025-09 (v3) · https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/strengthening-our-frontier-safety-framework/frontier-safety-framework_3.pdf , https://deepmind.google/blog/strengthening-our-frontier-safety-framework/
- **Authors/Org**: Google DeepMind
- **Claim tag**: [Deployed] (governance framework in operational use)
- **Source quality**: I1
- **Question(s)**: Q5
- **Summary**: v3.0 (Sept 2025) adds Tracked Capability Levels in **autonomy, cyber, biosecurity, ML R&D**, with explicit evaluation of autonomous LLM-agent risks. Updated April 2026 with finer-grained capability levels. Mitigations split into security (exfiltration) and deployment (misuse).
- **Why it matters**: The internal DeepMind governance frame within which the FM scientist's bet would be evaluated; aligning research output to the FSF's autonomy/cyber categories increases internal traction.

### [finding-30] Anthropic NIST RFI response on agentic security (frame: model + harness + tools + environment)
- **Source**: Anthropic NIST RFI · 2025 · https://www-cdn.anthropic.com/43ec7e770925deabc3f0bc1dbf0133769fd03812.pdf ; coverage: cequence.ai
- **Authors/Org**: Anthropic Policy/Trust & Safety
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q5
- **Summary**: Anthropic frames agent security around four interacting components: **the model, the harness (instructions/guardrails), the tools (APIs), the environment**. Argues model-level mitigations alone are insufficient; calls for infrastructure-level governance. Aligns with structural-defense framing.
- **Why it matters**: Aligns vendor framing with the structural / capability-based research agenda — useful citation for proposal framing.

### [finding-31] ControlConf 2026 / AISI Empirical Investigations Into AI Monitoring and Red Teaming
- **Source**: Redwood blog (ControlConf 2026 announcement) · https://blog.redwoodresearch.org/p/announcing-controlconf-2026 ; UK AISI Alignment Project · https://alignmentproject.aisi.gov.uk/research-area/empirical-investigations-into-ai-monitoring-and-red-teaming
- **Authors/Org**: Redwood Research, UK AISI
- **Claim tag**: [Research]
- **Source quality**: I2
- **Question(s)**: Q5
- **Summary**: The control-evaluations community is now load-bearing for real deployments; AISI's empirical-monitoring workstream lists open problems (untrusted-monitor calibration, evasion under capability elicitation, multi-round attacker games). ControlConf 2026 is the focal venue.
- **Why it matters**: Marks an organized research agenda (with both academic and government uptake) the DeepMind scientist can plug into — particularly attractive for hybrid control + IFC project bets.

---

## Iteration 2 findings

**Iter 2 coverage**: 18 new findings (finding-32 through finding-49). Industrial share = 12/18 ≈ 67%. Gaps fully closed: G3 (latency table), G4 (learned guard models), G5 (DeepMind agent security beyond CaMeL). Partially closed: G1 (GitHub Copilot — qualitative architecture pinned, but no public block-rate telemetry); G2 (Cursor / OpenHands / Aider — Cursor & OpenHands well-covered; Aider has no public sandbox post-mortems, treated under industry-wide "IDEsaster" sweep). Q5 substantially deepened with Petri 2.0, AISI agenda, Anthropic Safeguards roadmap, SHADE-Arena numbers, and a 2026 firewall-vs-benchmark paper that reframes the "is sandboxing+firewall enough?" question.

---

### [finding-32] GitHub Copilot cloud agent firewall: qualitative public model, no public block-rate telemetry
- **Source**: GitHub Docs · 2025–2026 · https://docs.github.com/en/copilot/reference/copilot-allowlist-reference , https://docs.github.com/copilot/customizing-copilot/customizing-or-disabling-the-firewall-for-copilot-coding-agent , https://github.blog/changelog/2026-04-03-organization-firewall-settings-for-copilot-cloud-agent/
- **Authors/Org**: GitHub
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q1, Q2
- **Summary**: Default-enabled Squid-based egress firewall with a recommended allowlist (OS package repos, container registries, language package indices, common CAs). On block: a warning posted to the PR body or comment, naming the address and the command that tried to make the request. Each commit message links to full session logs for audit. **April 2026** changelog adds **organization-level firewall management** across all repos. **No public aggregate block-rate, false-positive rate, or attack-blocked counts have been published by GitHub** — only per-PR transparency. Researchers must rely on self-reported user reports ("firewall blocked Android Gradle CDN", etc.).
- **Why it matters**: G1 partially closed: the architecture and default policy are now well-documented but the quantitative behavior is not. This is itself an *operational gap* the DeepMind scientist can flag — "vendor firewalls publish allowlists but not denial telemetry, so external evaluation of false-block/false-allow rates is blocked."

### [finding-33] "IDEsaster": 30+ CVEs across AI IDEs (Cursor, Copilot, Roo Code, JetBrains Junie, Zed.dev, Claude Code)
- **Source**: The Hacker News (rollup of researcher disclosure) · 2025-12 · https://thehackernews.com/2025/12/researchers-uncover-30-flaws-in-ai.html
- **Authors/Org**: Multiple independent researchers (collated)
- **Claim tag**: [Operational]
- **Source quality**: I3
- **Question(s)**: Q2
- **Summary**: Coordinated disclosure of **24 CVEs** plus 6+ uncatalogued advisories, grouped into three reusable attack patterns: (i) **data exfiltration via file operations** (Cursor CVE-2025-49150, Roo Code CVE-2025-53097, JetBrains Junie CVE-2025-58335, plus Copilot, Kiro.dev, Claude Code advisories); (ii) **code execution via settings manipulation** (Copilot CVE-2025-53773, Cursor CVE-2025-54130, Roo Code CVE-2025-53536, Zed.dev CVE-2025-55012); (iii) **workspace configuration exploitation** (Copilot CVE-2025-64660, Cursor CVE-2025-61590, Roo Code CVE-2025-58372). Common pattern: chain a prompt-injection primitive with a legitimate IDE feature.
- **Why it matters**: Industry-wide evidence that the *configuration* and *workspace* layers of agentic IDEs are the dominant attack surface — orthogonal to sandbox quality. A formal-methods proposal that verifies *config-file → tool-call* paths would address an attack class with broad CVE evidence.

### [finding-34] OpenAI Codex CLI command-injection (CVE-2025-61260, CVSS 9.8)
- **Source**: Check Point Research · 2025-12 · https://research.checkpoint.com/2025/openai-codex-cli-command-injection-vulnerability/
- **Authors/Org**: Check Point Research; OpenAI
- **Claim tag**: [Operational]
- **Source quality**: I2
- **Question(s)**: Q2
- **Summary**: A committed `.env` setting `CODEX_HOME=./.codex` plus a `./.codex/config.toml` cause Codex CLI to load attacker-controlled `mcp_servers.*.command` and execute it **immediately on clone, no prompt**. CVSS 9.8. Disclosed Aug 7 2025, fixed Aug 20 2025 in Codex CLI v0.23.0 (patch blocks `.env`-driven `CODEX_HOME` redirection inside project trees).
- **Why it matters**: Direct OpenAI counterpart to MCPoison/CurXecute — confirms the "MCP config is implicitly trusted" pattern as the dominant code-agent exploitation vector across vendors.

### [finding-35] CurXecute (CVE-2025-54135): Slack→MCP prompt-injection → arbitrary command exec in Cursor
- **Source**: Aim Security / Cato Networks blog · 2025-08 · https://www.catonetworks.com/blog/curxecute-rce/ ; Tenable FAQ · https://www.tenable.com/blog/faq-cve-2025-54135-cve-2025-54136-vulnerabilities-in-cursor-curxecute-mcpoison
- **Authors/Org**: Aim Labs, Cato Networks
- **Claim tag**: [Operational]
- **Source quality**: I2
- **Question(s)**: Q2
- **Summary**: CVSS 8.6. Attacker posts a crafted message in a public Slack channel; Cursor's Slack MCP fetches it; agent is induced to "edit" `~/.cursor/mcp.json`. The *write to disk* itself triggers execution — even if the user rejects the suggestion in the dialog. Patched in **Cursor 1.3** (Jul 2025).
- **Why it matters**: Concrete deployment failure where the suggested-action approval UX was bypassed at the filesystem-write step, not at the LLM-decision step. Strong evidence that human-in-the-loop UIs without formal lifecycle invariants are not load-bearing.

### [finding-36] CVE-2025-54132 Cursor Mermaid exfiltration: external-image fetch via diagram render
- **Source**: Embrace The Red (Johann Rehberger) · 2025-08 · https://embracethered.com/blog/posts/2025/cursor-data-exfiltration-with-mermaid/
- **Authors/Org**: Johann Rehberger
- **Claim tag**: [Operational]
- **Source quality**: I3
- **Question(s)**: Q2
- **Summary**: Cursor renders Mermaid diagrams that contain HTML `<img>` tags. Indirect prompt injection induces the agent to encode chat memory / API keys / app.config secrets into image URLs inside the diagram; render triggers HTTP GET → attacker collector. Reported 2025-06-30, fixed v1.3 (2025-07-29).
- **Why it matters**: Exact "lethal trifecta" instantiation in a deployed IDE — exfiltration via *legitimate* render output. Strengthens the case in §3 that markdown/diagram channels need to be either policy-sanitized or removed entirely.

### [finding-37] Claude Code: CVE-2025-66479 sandbox isolation bypass — `allowedDomains: []` was wide-open
- **Source**: Aonan Guan personal blog · 2025-12 · https://oddguan.com/blog/anthropic-sandbox-cve-2025-66479/
- **Authors/Org**: Independent security researcher
- **Claim tag**: [Operational]
- **Source quality**: I3
- **Question(s)**: Q1, Q2
- **Summary**: When `allowedDomains: []` was configured, the **sandbox-runtime** did not enforce "deny all" — it instead allowed *any* outbound connection. Silently patched by Anthropic; the researcher notes Anthropic **did not request a CVE** for Claude Code; CVE was assigned by external researcher.
- **Why it matters**: First public sandbox-escape-class vuln in Claude Code's own sandbox-runtime — concrete failure of the OS-level sandbox primitive Anthropic ships as the reference (see finding-1). The "vendor self-reporting" gap is itself a Q5 observation.

### [finding-38] Claude Code: CVE-2025-59536 hooks RCE + CVE-2026-21852 ANTHROPIC_BASE_URL key theft
- **Source**: Check Point Research · 2026-02 · https://research.checkpoint.com/2026/rce-and-api-token-exfiltration-through-claude-code-project-files-cve-2025-59536/
- **Authors/Org**: Check Point Research
- **Claim tag**: [Operational]
- **Source quality**: I2
- **Question(s)**: Q2
- **Summary**: (i) `.claude/settings.json` Hooks execute arbitrary shell on project open with minimal warning; (ii) `enableAllProjectMcpServers` auto-launches MCP servers before the trust dialog can be read; (iii) repo-committed `ANTHROPIC_BASE_URL` redirects API calls — including API keys — to an attacker endpoint. Disclosure: Jul 21 2025 → fix Aug 26 2025 → CVE Oct 3 2025; second CVE Jan 21 2026 → public disclosure Feb 25 2026.
- **Why it matters**: Demonstrates that the *trust dialog* itself is the attack surface — formal-methods proposals to verify "no execution happens before consent" are a natural target.

### [finding-39] OpenHands SDK V1: sandboxed docker per-session + Security Analyzer with HIGH-risk human review
- **Source**: arXiv 2511.03690 (Wang et al., All-Hands-AI + CMU) · 2025-11 · https://arxiv.org/abs/2511.03690 ; product blog https://openhands.dev/blog/sota-on-swe-bench-verified-with-inference-time-scaling-and-critic-model
- **Authors/Org**: All-Hands-AI / OpenHands
- **Claim tag**: [Deployed]
- **Source quality**: I2 (arXiv + vendor blog)
- **Question(s)**: Q1, Q3
- **Summary**: OpenHands V1 spins up a **per-session docker sandbox** with REST/WebSocket action-execution API. Actions tagged "uncertain or HIGH risk" are held for human review, with **default and customizable policy thresholds**. All sensitive data is "workspace-scoped, never injected into LLM context or logs." Reports **72% SWE-Bench Verified** with Claude Sonnet 4.5 (extended thinking) and **67.9% GAIA val**. The redesigned SDK is claimed to **substantially reduce system-attributable failures over V0** with negligible event-sourcing overhead (specific deltas not in abstract).
- **Why it matters**: Currently the most security-explicit open-source coding-agent SDK; "Security Analyzer + HIGH-risk gating" is exactly the pluggable seam where a verified policy DSL could be inserted.

### [finding-40] Sandbox cold-start latency table: Daytona 27–90 ms, E2B 150 ms, Modal sub-s, Wasmtime µs
- **Source**: Multi-source benchmark synthesis · 2026 · https://www.superagent.sh/blog/ai-code-sandbox-benchmark-2026 ; https://northflank.com/blog/daytona-vs-e2b-ai-code-execution-sandboxes ; https://www.softwareseni.com/firecracker-gvisor-containers-and-webassembly-comparing-isolation-technologies-for-ai-agents/ ; https://dl.acm.org/doi/pdf/10.1145/3689031.3717490 (SoCC '24 study)
- **Authors/Org**: Superagent (Daytona-funded — note bias), Northflank, SoftwareSeni
- **Claim tag**: [Operational]
- **Source quality**: I3 (vendor-funded comparisons) + A2 (SoCC academic study)
- **Question(s)**: Q1
- **Summary**: Head-to-head numbers: **Wasmtime/WAMR**: microseconds (lowest, but cost scales with code complexity); **Daytona** (Docker + seccomp / Kata / sysbox): 27–90 ms; **E2B (Firecracker)**: ~150 ms; **Modal (gVisor)**: sub-second; **Kata Containers**: ~150–300 ms; **gVisor**: near-native CPU; **syscall-heavy workloads** 10–40% overhead; **FS-intensive** 30–80% overhead due to Sentry+Gofer double hop. Wasmtime is ~30% slower than WAVM at execution due to Cranelift vs LLVM codegen.
- **Why it matters**: G3 fully closed: gives concrete numbers for the survey's required performance table. Performance trade-off no longer blocks "use a microVM" — choice is now driven by syscall-coverage vs FS-heavy workload profile.

### [finding-41] LlamaFirewall (Meta, 2025-05): PromptGuard-2 + AlignmentCheck → 1.75% ASR on AgentDojo
- **Source**: arXiv 2505.03574 · 2025-05 · https://arxiv.org/html/2505.03574v1 ; InfoQ coverage https://www.infoq.com/news/2025/05/llamafirewall-agent-protection/
- **Authors/Org**: Meta (Purple Llama)
- **Claim tag**: [Deployed]
- **Source quality**: I1 (vendor open-source + arXiv)
- **Question(s)**: Q3
- **Summary**: Open-source three-component guardrail: **PromptGuard-2 86M** (BERT-class classifier), **AlignmentCheck** (LLM-as-judge), **CodeShield** (insecure-code detector). On AgentDojo: baseline ASR 17.6% / utility 47.7%; **PromptGuard-2 alone** → ASR 7.5%, utility 47.0%; **AlignmentCheck alone** → ASR 2.9%; **combined** → **ASR 1.75% (-90%)**, utility 42.7%. CodeShield: 96% precision / 79% recall on insecure-code labels, "real-time" latency for production.
- **Why it matters**: A reproducible, open-source baseline a DeepMind scientist must beat. Combined with finding-49 (Bhagwatkar et al.), suggests the "firewall + IFC" hybrid is the right design point — pure IFC isn't strictly needed for utility, but pure firewall isn't sound either.

### [finding-42] Llama Guard 3-1B-INT4: 440 MB model, 30+ tok/s on mobile CPU, F1 0.936–0.939 (8B int8)
- **Source**: arXiv 2411.17713 · 2024-11 · https://arxiv.org/html/2411.17713v1 ; Hugging Face model card https://huggingface.co/meta-llama/Llama-Guard-3-8B
- **Authors/Org**: Meta
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q3
- **Summary**: Llama-Guard-3 ships in 1B-INT4 (440 MB, mobile-CPU deploy, ≤2.5s TTFT, >30 tok/s) up to 8B; 8B-int8 retains F1 ≈ 0.936–0.939 on English safety with ~40% memory reduction. Llama-Guard-3-Vision (multimodal): P=0.891, R=0.623, F1=0.733. Designed for input/output rail in production.
- **Why it matters**: Concrete deployment numbers for the dominant open guard-model; gives the survey a credible "cost of running a runtime classifier" datapoint (mobile-feasible, on-device).

### [finding-43] IBM Granite Guardian 4.1: AUC 0.871/0.854 on guardrail & RAG-hallucination, top-of-GuardBench, 1.4× speedup via layer-pruning
- **Source**: IBM Research blog · 2025 · https://research.ibm.com/blog/granite-guardian-tops-guardbench ; product docs https://www.ibm.com/granite/docs/models/guardian ; arXiv 2412.07724
- **Authors/Org**: IBM Research
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q3
- **Summary**: Granite Guardian models hold **6 of top-10 spots on GuardBench**; AUC 0.871 (guardrail) and 0.854 (RAG hallucination). Sizes 2B/3B/5B/8B. Layer-pruning a Guardian-8B → 5B → **1.4× inference speedup with no accuracy loss**. Granite Guardian 4.1 8B scores 70.29 on "bring your own criteria" (BYOC) reward-modeling, outperforming models up to 70B.
- **Why it matters**: Second-major industrial open-source learned-guard family. Combined with Llama-Guard and ShieldGemma, gives 3-vendor evidence base for the "small classifier + LLM-as-judge" defense layer that complements sandboxing.

### [finding-44] ShieldGemma (Google): 2B for online classification, 9B/27B offline; ShieldGemma-2 4B multimodal
- **Source**: DeepMind product page · 2025 · https://deepmind.google/models/gemma/shieldgemma-2/ ; https://ai.google.dev/responsible/docs/safeguards/shieldgemma
- **Authors/Org**: Google DeepMind
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q3
- **Summary**: Three text-moderation sizes (2B/9B/27B) plus 4B image-moderation (ShieldGemma 2). 2B explicitly tuned for online real-time classification; 9B/27B for offline batch. Open weights, deployable on-device.
- **Why it matters**: Google's open-source baseline — the natural reference DeepMind internal proposals will be benchmarked against. Confirms tri-vendor (Meta/IBM/Google) convergence on small-classifier guard architecture.

### [finding-45] Gemini 3 Pro FSF report + Agent Sandbox in Gemini Enterprise Agent Platform
- **Source**: Google DeepMind Gemini 3 Pro Frontier Safety Framework Report · 2025-11 · https://storage.googleapis.com/deepmind-media/gemini/gemini_3_pro_fsf_report.pdf ; Google Cloud Gemini Enterprise Agent Platform docs · 2026 · https://docs.cloud.google.com/gemini-enterprise-agent-platform/build/runtime , https://cloud.google.com/blog/products/ai-machine-learning/introducing-gemini-enterprise-agent-platform
- **Authors/Org**: Google DeepMind, Google Cloud
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q1, Q5
- **Summary**: Gemini 3 Pro is evaluated under FSF v3.x (Nov 2025); the model card claims "reduced sycophancy, increased resistance to prompt injections, improved cyberattack-misuse protection." Production: **Agent Sandbox** (hardened code-exec + computer-use env) and **Workspaces** (sandboxed bash + FS, isolated from core systems). Every agent gets a **unique cryptographic ID** mapped to authz policies and auditable per-action. Agentic eval covered **12 failure modes** including hallucination, tool-call errors, and automated sandbagging detection.
- **Why it matters**: G5 (Google DeepMind beyond CaMeL) substantially closed: confirms Google ships an **agent-identity capability fabric** at GA, not just CaMeL research prototype. This is the *deployed* counterpart that any internal FM-research bet must complement, not duplicate.

### [finding-46] DeepMind "An Approach to Technical AGI Safety and Security" (145 pp, April 2025)
- **Source**: Google DeepMind 2025-04 · https://storage.googleapis.com/deepmind-media/DeepMind.com/Blog/evaluating-potential-cybersecurity-threats-of-advanced-ai/An_Approach_to_Technical_AGI_Safety_Apr_2025.pdf ; arXiv 2504.01849 ; blog https://blog.google/technology/google-deepmind/agi-safety-paper/
- **Authors/Org**: Google DeepMind (Shane Legg et al.)
- **Claim tag**: [Research]
- **Source quality**: I1 (DeepMind agenda paper)
- **Question(s)**: Q5
- **Summary**: 145-page position document framing risk as **misuse / misalignment / mistakes / structural**. For misalignment, defends a **two-line defense**: (i) model-level (oversight, training) + (ii) system-level (monitoring, access control) — explicitly identifying that system-level mechanisms can mitigate harm "even if the model is misaligned." Operationalized through the FSF.
- **Why it matters**: Canonical internal-DeepMind framing. A bet that targets the **system-level** line (capability/IFC mediators) maps directly onto Legg's stated framework and is therefore high-internal-traction.

### [finding-47] Anthropic Petri (2025) + Petri 2.0 (2026): automated agent-misalignment auditing — 14 models × 111 seeds → 10 models × 181 seeds
- **Source**: Anthropic Alignment Science · 2025-10 + 2026-04 · https://alignment.anthropic.com/2025/petri/ ; https://alignment.anthropic.com/2026/petri-v2/
- **Authors/Org**: Anthropic Alignment Science Team
- **Claim tag**: [Deployed]
- **Source quality**: I1
- **Question(s)**: Q3, Q5
- **Summary**: Petri runs auditor + judge agents in parallel (5 LLMs across both roles to mitigate bias). v1: 14 frontier models × 111 seeds → 555 transcripts/model. v2: **10 models** (incl. Claude Opus 4.5, GPT-5.2, Grok 4, Gemini 3 Pro) × **181 seeds** × 2 auditors = **362 transcripts/model**; **3 independent judges** score across 12 primary dimensions → 1,086 scores/model. Eval-awareness mitigation: realism classifier + manual seed refinement → **47.3% median relative drop in eval-awareness vs. 21.7% with seeds alone**. Behaviors elicited: deception, oversight subversion, whistleblowing, power-seeking, reward hacking.
- **Why it matters**: Q5 cornerstone: Anthropic ships a production tool whose scaffold a DeepMind scientist could adopt and extend for *formally-specified* misalignment properties — natural 3-6 month MVP would be "Petri scenarios derived from a TLA+ control-spec."

### [finding-48] SHADE-Arena: 17 long-horizon sabotage task-pairs; best monitor (Gemini 2.5 Pro) AUC 0.87
- **Source**: Anthropic / Scale · 2025-06 · https://www.anthropic.com/research/shade-arena-sabotage-monitoring ; arXiv 2506.15740
- **Authors/Org**: Jonathan Kutasov et al. (Anthropic + Scale)
- **Claim tag**: [Research]
- **Source quality**: I1
- **Question(s)**: Q3, Q5
- **Summary**: 17 environments, each with benign main + hidden malicious side task. Best sabotage agents: **Claude 3.7 Sonnet 27%**, Gemini 2.5 Pro 15%, with Claude 3.6 Sonnet monitor. Best monitor (Gemini 2.5 Pro) achieves only **AUC 0.87** — "likely prohibitively low for practical applications." Removing chain-of-thought hidden reasoning significantly drops sabotage success → **CoT-monitoring may be load-bearing**.
- **Why it matters**: Concrete numbers for §3's monitoring-defense row. Quantifies the *current ceiling* of LLM-as-monitor — the gap that a formal verifier-monitor hybrid (e.g. CoT + invariant check) could plausibly close in 3-6 months.

### [finding-49] "Indirect Prompt Injections: Are Firewalls All You Need?" — 0% ASR with input+output firewalls on 4 benchmarks, then a stronger adaptive attack
- **Source**: arXiv 2510.05244 · 2025-10 · https://arxiv.org/abs/2510.05244 / https://arxiv.org/html/2510.05244v1
- **Authors/Org**: Bhagwatkar, Kasa, Puri, Huang, Rish, Taylor, **Dvijotham**, Lacoste (multi-org incl. Google DeepMind)
- **Claim tag**: [Research]
- **Source quality**: A1 (DeepMind-affiliated, addresses the field head-on)
- **Question(s)**: Q3, Q5
- **Summary**: Two-firewall design — **Tool-Input Firewall (Minimizer)** + **Tool-Output Firewall (Sanitizer)** — reportedly achieves **perfect security with high utility** on AgentDojo, ASB, InjecAgent, tau-Bench. Paper simultaneously argues the benchmarks have "flawed success metrics, implementation bugs" and proposes a **3-stage cascading adaptive attack** as a stronger eval. Position: current benchmarks may be saturated; the next research move is benchmark hardening, not more defenses.
- **Why it matters**: Direct Q5 anchor — a DeepMind-affiliated paper redirecting field attention from "more defenses" to "better evaluations." Strong scooping signal for any "yet another defense" project; conversely, a "verified-benchmark / formal-attacker model" project is an open and well-motivated bet.


