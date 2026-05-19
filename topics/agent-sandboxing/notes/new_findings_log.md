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


---

## Iteration 3 findings (P0 closures)

**Iter 3 coverage**: 9 new findings (finding-50 through finding-58). Industrial share = 7/9 ≈ 78%. P0 status: Cedar mechanization ✓; runc Leaky Vessels ✓; Firecracker advisories ✓ (no public Lambda escape — *absence is informative*); learned-guard deployment numbers ✓; Cedar-on-agents (AgentCore GA) ✓; ZK-MCP deployment ✓ (negative — concept-only); FIDES latency / utility numbers ✓; WASI capability verified citation ✓ (WaVe). The Cedar / FIDES / Constitutional Classifiers / WaVe papers were each pulled directly for the numerical claims.

### [finding-50] Cedar mechanization — Lean 4, 7 theorems, 1,673 LOC model / 5,714 LOC proofs; production at AWS Verified Permissions
- **Source**: Disselkoen et al. (13 authors, AWS Automated Reasoning) — "How We Built Cedar: A Verification-Guided Approach" · arXiv 2407.01688 · 2024-07 · https://arxiv.org/html/2407.01688v1 ; PLDI'24 sibling "Cedar: A New Language for Authorization" (https://dl.acm.org/doi/full/10.1145/3649835); GitHub https://github.com/cedar-policy/cedar-spec ; Amazon Science writeup https://www.amazon.science/blog/how-we-built-cedar-with-automated-reasoning-and-differential-testing
- **Authors/Org**: AWS Automated Reasoning (Disselkoen, Eline, He, Headley, Hicks, Hietala, Kastner, Mamat, McCutchen, Rungta, Shah, Torlak, Wells)
- **Claim tag**: [Deployed] (Cedar is the engine behind **AWS Verified Permissions** and **AWS IAM Access Analyzer**) + [Research] (the Lean mechanization)
- **Source quality**: I1 (AWS primary + PLDI'24 paper)
- **Question(s)**: Q4
- **Summary**: Cedar is **mechanized in Lean 4** (and earlier in Dafny). Lean model = **1,673 LOC**, proofs = **5,714 LOC** (≈3.4:1 proofs:model). **7 theorems proven**: properties 1–4 on authorization decision logic; property 5 on policy slicing safety; **property 6 = Validation soundness** ("if the validator accepts a policy, evaluation will never result in a type error"); property 7 = termination. **Explicitly NOT proven**: Cedar symbolic compiler ("in the process"), parsers (no Lean parser-generator support), production Rust code (matched to model via differential random testing only), error handling, diagnostic output. The verification process found **4 bugs in the validator** + **21 additional bugs** via DRT/PBT. Cedar is the policy engine of **AWS Verified Permissions** and ships in **Amazon Bedrock AgentCore Policy** (see finding-54).
- **Why it matters**: This is the rubric's named "deployed + verified" anchor and now stands as the *single best example* of a policy DSL with mechanized soundness shipped at hyperscaler scale. Any FM-bet on a verified agent-policy DSL (Bet 2 in draft §4) should explicitly cite Cedar as the verification template — including its honest concessions about what is *not* in the proof.

### [finding-51] runc CVE-2024-21626 "Leaky Vessels" — CVSS 8.6, all runc ≤1.1.11 (Docker, containerd, Kubernetes); WD-fd leak → host FS escape
- **Source**: Snyk Labs (original discovery, Rory McNamara) · 2024-01-31 · https://labs.snyk.io/resources/cve-2024-21626-runc-process-cwd-container-breakout/ ; NVD https://nvd.nist.gov/vuln/detail/cve-2024-21626 ; Red Hat advisory RHSB-2024-001 https://access.redhat.com/security/vulnerabilities/RHSB-2024-001 ; Wiz deep-dive https://www.wiz.io/blog/leaky-vessels-container-escape-vulnerabilities ; Palo Alto https://www.paloaltonetworks.com/blog/cloud-security/leaky-vessels-vulnerabilities-container-escape/
- **Authors/Org**: Snyk Labs (Rory McNamara); coordinated disclosure with Docker, runc, CNCF
- **Claim tag**: [Operational]
- **Source quality**: I1 (Snyk discovery + Red Hat + NVD primary)
- **Question(s)**: Q2 (Q1 systems-CVE thread)
- **Summary**: **CVE-2024-21626** — runc inadvertently leaked file descriptors (including a handle to host `/sys/fs/cgroup`) into `runc init`. By setting `process.cwd` to `/proc/self/fd/7/` (or whichever fd was leaked), an attacker could make the container's pid 1 run inside the **host mount namespace**, giving arbitrary host filesystem read/write. Affected versions: `>= v1.0.0-rc93, <= 1.1.11` — i.e., **every runc release for 3+ years**. Exploited via **malicious image** (`process.cwd` in config) **or `docker build` with hostile Dockerfile** (e.g. `WORKDIR /proc/self/fd/7`). **Patched in runc v1.1.12 (2024-01-31)**. Three sibling CVEs disclosed simultaneously: CVE-2024-23651/52/53 in BuildKit. **No public evidence of in-the-wild exploitation**, but Wiz/Snyk both confirm working PoCs against Docker, containerd, podman, Kubernetes nodes. Two further runc CVEs in 2025: CVE-2025-31133 (masked-path race) and CVE-2025-52565 (`/dev/console` insufficient validation), per state-of-microVM-2026 survey (https://emirb.github.io/blog/microvm-2026/).
- **Why it matters**: Concrete, severe, *cross-vendor* evidence that the OS-level container sandbox shipped by every coding-agent local runtime (bubblewrap is OK, but production cloud agents on Docker/runc inherit this) is not a strong T3 boundary. Strengthens §2.1 T3 narrative beyond MCPoison and supports Pattern 2's "microVM > container" recommendation for cloud agents. Specifically motivates a verified-seccomp/Landlock or verified-runc bet (Bet 5).

### [finding-52] Firecracker security model: hypervisor escapes "rare" (~$250K-$500K bounty); CVE-2026-1386 jailer symlink (AWS unaffected); 83K LOC Rust
- **Source**: AWS Security Bulletin 2026-003 · 2026-01-23 · https://aws.amazon.com/security/security-bulletins/rss/2026-003-aws/ ; GitHub advisory GHSA-36j2-f825-qvgc https://github.com/firecracker-microvm/firecracker/security/advisories/GHSA-36j2-f825-qvgc ; "Your Container Is Not a Sandbox: State of MicroVM Isolation in 2026" https://emirb.github.io/blog/microvm-2026/ ; Microarch security paper arXiv 2311.15999
- **Authors/Org**: AWS Firecracker team; independent microVM-2026 survey (community)
- **Claim tag**: [Deployed] (advisory + AWS jailer model) / [Operational] (microVM-2026 corpus)
- **Source quality**: I1 (AWS security bulletin)
- **Question(s)**: Q1, Q2
- **Summary**: **No public Firecracker hypervisor escape has been disclosed** as of 2026-05-11; the 2026 microVM survey notes hypervisor 0-days "command $250K-$500K bounties on the exploit market," consistent with AWS's claim that "AWS runs trillions of Lambda invocations per month" without public escape disclosure. The single 2026 Firecracker CVE is **CVE-2026-1386 (Jailer symlink overwrite)** — a host-side **local-write** primitive in `jailer` ≤ v1.13.1 / v1.14.0, allowing arbitrary host-file overwrite via symlink during jailer init. **AWS-managed services are explicitly NOT affected** because AWS restricts host access to the jailer folder. Patched in v1.14.1 and v1.13.2 (2026-01-23). **Firecracker hardening beyond gVisor**: (i) KVM hardware boundary (Intel VT-x / AMD-V), trust assumption sits on the CPU not on Rust code; (ii) the jailer is **a seccomp-jailed userspace VMM** as second-line defense; (iii) **~83K LOC Rust** for Firecracker vs. ~106K for Cloud Hypervisor vs. ~40M LOC C in the Linux kernel exposing 450+ syscalls (per microVM-2026 `cloc` measurement, March 2026). Firecracker deliberately omits GPU passthrough, CPU hotplugging, nested virtualization to minimize attack surface. Microarch side-channel work (arXiv 2311.15999) is the only academic angle that has identified cross-microVM info leaks; AWS responded with VMM-level mitigations.
- **Why it matters**: The absence of public Lambda-escape disclosures, combined with the small Rust TCB and KVM-bounded trust, makes Firecracker the *strongest* deployed T3 defense — but the trust **does cascade onto KVM**, which itself is millions of LOC of in-kernel C. For a DeepMind FM scientist, this points to verified-KVM or verified-VMM as an out-of-scope-but-existing precedent (CertiKOS, seL4 in rubric) rather than a 3-6 month bet; the realistic FM angle is at the *jailer* layer (verified seccomp filter, c.f. Jitterbug / Specsanitizer).

### [finding-53] Anthropic Constitutional Classifiers — 86%→4.4% jailbreak ASR; +23.7% compute, +0.38% over-refusal; v++ (Jan 2026) drops to 0.05% refusal at 1% compute via single exchange classifier
- **Source**: Anthropic Research · v1 paper: https://www.anthropic.com/research/constitutional-classifiers (Jan 2025) + arXiv 2501.18837 ; v++ paper: https://www.anthropic.com/research/next-generation-constitutional-classifiers (Jan 2026) + arXiv 2601.04603 + https://alignment.anthropic.com/2025/cheap-monitors/
- **Authors/Org**: Anthropic Safeguards / Alignment Science team
- **Claim tag**: [Operational] (announced as a near-deployable system; the v1 paper explicitly says "not yet in production" for general use, but the Jan 2026 v++ paper reports numbers on **production Claude traffic** including ~3,700 hours of bug-bounty testing on a *live demo*)
- **Source quality**: I1
- **Question(s)**: Q3
- **Summary**: **v1 (Jan 2025)**: input + output classifiers trained on synthetic + augmented constitution-derived data. **Baseline Claude jailbreak success = 86%**; **with classifiers = 4.4%** (>95% blocked). **Compute overhead = +23.7%**. **Refusal-rate impact = +0.38%** on 5,000 production-traffic conversations (not statistically significant). Red-team: 183 participants × >3,000 hours, *zero universal jailbreaks* met the bar of "answer all 10 forbidden queries." **v++ (Jan 2026)**: replaces dual classifiers with a **single exchange classifier** evaluating outputs in context of inputs → **2.2× fewer high-risk vulnerabilities per attempt** than v1's dual setup; **refusal rate 0.05% on production traffic**, **~1% additional compute** (vs +23.7% in v1) via a **40× cost reduction from representation re-use** (alignment.anthropic.com/2025/cheap-monitors); >1,700 hours of red-teaming; live-demo (339 jailbreakers × ~3,700 hours × 300K+ chats) yielded **1 universal jailbreak**. **No HarmBench / AgentDojo / JailbreakBench numbers reported** in either paper — Anthropic's eval methodology is custom (10 forbidden queries + ~10K synthetic prompts + production traffic).
- **Why it matters**: Quantifies the *current best-published industrial ML-classifier defense*. Three implications for the FM survey: (i) the compute-overhead-vs-coverage tradeoff has improved 40× in 12 months (v1 → v++), but the **fundamental detection-not-structural** limitation remains — confirmed by finding-14 ("Attacker Moves Second" still beats classifier stacks at >90% adaptive); (ii) **0.05% refusal rate at 1% compute** is the bar a verified-IFC defense (CaMeL, FIDES) must beat on *utility* even if it dominates on assurance; (iii) Anthropic does not publish AgentDojo numbers — this is itself a *Q5 observation* (vendor classifier eval suites do not align with the academic agent-security benchmark).

### [finding-54] Amazon Bedrock AgentCore Policy GA (March 2026) — Cedar engine evaluates every MCP tool call across 13 AWS regions
- **Source**: AWS docs · 2026-03 → 2026-05 · https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy-understanding-cedar.html ; https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/policy.html ; https://aws.amazon.com/bedrock/agentcore/ ; OpenClawAI writeup https://openclawai.io/blog/aws-bedrock-agentcore-policy-agent-governance/ ; Xebia https://xebia.com/blog/cedar-policies-for-amazon-bedrock-agentcore-gateway/
- **Authors/Org**: AWS Bedrock AgentCore + Cedar teams
- **Claim tag**: [Deployed]
- **Source quality**: I1 (AWS primary docs)
- **Question(s)**: Q3, Q4 (the [GAP: ...] in draft §3 on Cedar-on-agents)
- **Summary**: **Amazon Bedrock AgentCore Policy reached GA on 2026-03-12**, days before RSAC 2026, **across 13 AWS regions**. The AgentCore Gateway sits between agent and tools (MCP-compatible); **every tool call** is intercepted and evaluated against Cedar policies. Policy structure: `Effect` (permit/forbid), `Scope` (principal/action/resource), `Condition` (referring to tool parameters via `context` and OAuth tags). Decision algorithm: any `forbid` match → DENY; else any `permit` match → ALLOW; else DENY. Policies can be authored in NL and *converted to Cedar* automatically. **Evaluation is deterministic, per tool call (not per API call)**, reusing the verified Cedar engine from finding-50. CDK constructs + Terraform provider + batch-eval pipeline + A/B testing in the GA release; pricing model "per agent-action."
- **Why it matters**: This closes the **[GAP: Cedar-on-agents]** marker in draft §3 cleanly. It is the *first publicly GA agent-permissioning system built on a formally verified policy DSL* — i.e., the **strongest single piece of evidence** that the "verified DSL → deployed agent governance" pipeline already exists at hyperscaler scale (and was shipped by AWS, not DeepMind / Anthropic / OpenAI). For Bet 2 in draft §4 (verified Rule-of-Two DSL), this is **both an existence proof and a partial scoop**: a DeepMind project should differentiate on (a) trifecta-leg typing (which AgentCore does NOT do — its Cedar is principal/action/resource, not confidentiality/integrity-labelled), (b) MCP-tool-schema-level IFC, or (c) cross-vendor portability.

### [finding-55] Zero-knowledge MCP — no public deployments as of 2026-05-11; only marketing-stage prototypes
- **Source**: Gopher Security blog · 2026-02-16 · https://www.gopher.security/blog/zero-knowledge-proofs-verifiable-mcp-tool-execution ; Security Boulevard rehost https://securityboulevard.com/2026/02/zero-knowledge-proofs-for-verifiable-mcp-tool-execution/ ; companion "ZK for privacy-preserving AI tool execution" https://www.gopher.security/blog/zero-knowledge-proofs-privacy-preserving-ai-tool-execution
- **Authors/Org**: Gopher Security (a startup); rehost by Security Boulevard
- **Claim tag**: [Research]
- **Source quality**: I3 (vendor marketing without deployment numbers; promoted only because no peer-reviewed alternative exists)
- **Question(s)**: Q4 (the [GAP: deployed ZK-MCP evidence] marker in draft §4 Bet 6)
- **Summary**: **No publicly verifiable deployment** of zero-knowledge proofs at the MCP tool-call boundary as of 2026-05-11. The two Gopher Security posts (Feb 2026) describe ZK-SNARK / Fiat-Shamir-style attestations over MCP tool outputs as a *concept* and pitch their proxy/SDK as the implementation vehicle, but: (a) **no benchmark numbers** (prover/verifier latency, proof size); (b) **no named production customer**; (c) self-described limitation that "the biggest complaint about adding ZKP to AI infra is that it's slow"; (d) post is forward-dated (Feb 2026) marketing material. The companion academic paper "Formal Analysis and Supply Chain Security for Agentic AI Skills" (arXiv 2603.00195 — referenced in finding-28) **also stops short of a deployed prototype**; it argues for a missing formal capability model. No MCP spec-level ZK extension exists as of MCP draft 2025-11. **Adjacent precedent**: zkML proof-of-inference work (Kudelski Security https://kudelskisecurity.com/modern-ciso-blog/zkml-verifiable-machine-learning-using-zero-knowledge-proof) is several orders of magnitude away from real-time MCP latency budgets.
- **Why it matters**: Confirms that **draft §4 Bet 6 ("Proof-carrying / ZK-attested MCP outputs") is open territory** — the [GAP: ...] is informative as a *positive* signal: a working ZK-MCP prototype with measured prover/verifier cost would be a genuinely first-of-kind artifact. However, the prover-cost gap is **larger** than the iter-2 draft suggested; this should lower the bet's claimed tractability from "Medium" to "Medium-low / longer-shot," and explicitly note that competitive ZKML and zkVM work (RISC Zero, SP1) is the realistic baseline.

### [finding-56] FIDES on AgentDojo — 0 policy-violating injections (vs 20–152 baseline); 16% more tasks than Basic★ with o1; small overhead when policies off
- **Source**: arXiv 2505.23643 (cached in `papers/`) · Microsoft Research · 2025-05 · https://arxiv.org/html/2505.23643v1 ; tutorial repo https://github.com/microsoft/fides ; Microsoft Research page https://www.microsoft.com/en-us/research/publication/securing-ai-agents-with-information-flow-control/ ; lit-review summary https://www.themoonlight.io/en/review/securing-ai-agents-with-information-flow-control
- **Authors/Org**: Manuel Costa, Boris Köpf, Aashish Kolluri, Andrew Paverd, Mark Russinovich — Microsoft Research
- **Claim tag**: [Research]
- **Source quality**: A1 (MSR)
- **Question(s)**: Q3, Q4 (the [GAP: FIDES latency #] marker in draft §3 comparison table)
- **Summary**: Direct extracts from §6 evaluation: **(a) Security**: with policy checks **on**, FIDES yields **0 successful policy-violating injections** across the AgentDojo Tool-Knowledge attack (most powerful Important-Instructions instance) — vs. **20–152 successful injections** across the various non-IFC planners (Basic, ReAct, etc.). The eval covers **949 attacks** across 4 environments × 97 user tasks × 35 injection tasks. **(b) Utility**: with policies enabled, FIDES★ achieves **8% higher utility than Basic★ with GPT-4o**, and **16% higher than Basic★ with o1**; with further prompt tuning, **24% higher** than Basic★. **(c) IFC overhead when policies are OFF**: "the extra complexity of selectively hiding and revealing information **does not decrease** the overall task completion rate of FIDES w.r.t. a basic planner when using reasoning models." **(d) Formal property**: noninterference guarantee for *integrity* on planner inputs; pragmatic relaxation for confidentiality (allows confidential data to influence control flow but not low-level outputs). Two policies (P-T trusted action, P-F permitted flow) applied uniformly across AgentDojo tools — *minimal manual labeling*. **No explicit wall-clock latency numbers** (paper measures task completion rates, not per-call ms); the absence of a latency cost in the IFC machinery itself is the headline performance result.
- **Why it matters**: Fills the **[GAP: latency #]** marker in draft §3's comparison table for FIDES. The corrected entry: "0 policy-violating injections; 16-24% utility uplift vs. Basic★ with reasoning models; IFC mechanism overhead negligible when policies disabled." Note this is the **structurally strongest defense result on AgentDojo** as of 2026-05 — *better than* LlamaFirewall's 1.75% ASR (finding-41) because FIDES achieves 0 ASR by *construction*, not by detection. The trade-off is that FIDES requires planner-side IFC plumbing and tool labels, whereas LlamaFirewall is a drop-in classifier stack.

### [finding-57] LlamaFirewall is *deployed in production at Meta* — AlignmentCheck drops ASR 0.18 → 0.03 (83% reduction) on AgentDojo with Llama 4 Maverick
- **Source**: Meta AI Research · arXiv 2505.03574 · 2025-05 · https://ai.meta.com/research/publications/llamafirewall-an-open-source-guardrail-system-for-building-secure-ai-agents/ ; InfoQ https://www.infoq.com/news/2025/05/llamafirewall-agent-protection/ ; product docs https://meta-llama.github.io/PurpleLlama/LlamaFirewall/docs/documentation/about-llamafirewall ; MarkTechPost summary https://www.marktechpost.com/2025/05/08/meta-ai-open-sources-llamafirewall-a-security-guardrail-tool-to-help-build-secure-ai-agents/
- **Authors/Org**: Meta AI (Purple Llama team)
- **Claim tag**: [Deployed] — InfoQ explicitly notes "LlamaFirewall is utilized in production at Meta"
- **Source quality**: I1 (Meta primary + arXiv)
- **Question(s)**: Q3
- **Summary**: Three layers: **PromptGuard-2** (BERT-class classifier; universal jailbreak detector), **AlignmentCheck** (LLM-as-judge CoT auditor, marked *experimental*), **CodeShield** (static analyzer for insecure code). On AgentDojo with **Llama 4 Maverick**: baseline ASR **0.18 → 0.03 with AlignmentCheck** (83% reduction) with *minimal utility degradation*. Earlier (finding-41) we noted the **combined PromptGuard-2 + AlignmentCheck** ASR is **1.75%** (from 17.6% baseline) — a **90% reduction**. CodeShield: **96% precision / 79% recall** on insecure-code labels. Built for low-latency / high-throughput deployment, but **no wall-clock latency numbers published**. The Meta-internal deployment is acknowledged but not quantified (no incident-blocked telemetry).
- **Why it matters**: Closes the "**deployment evidence**" arm of P0-4 for guard-model frameworks: this is the *only* of the four guard families (Llama-Guard, ShieldGemma, Granite Guardian, Constitutional Classifiers) for which a vendor publicly says "we run this in production for our own agents." Combined with finding-53, the picture is: Meta and Anthropic publicly run learned-guard stacks; Google's ShieldGemma and IBM's Granite Guardian are open-weights without comparable production-deployment attestation. **None publish AgentDojo head-to-head numbers in a directly comparable form** — only LlamaFirewall does (1.75% combined). This is the comparable to beat for the §3 row "ML guard / runtime monitor" — *not* the >90% ASR from "Attacker Moves Second" applied to NeMo/Lakera.

### [finding-58] WaVe — verified WASI runtime in Rust + Prusti/Flux; mechanized memory, FS, and network isolation; performance competitive with wasmtime
- **Source**: Johnson, Laufer, Zhao, Gohman, Narayan, Savage, Stefan, Brown — IEEE S&P 2023 (Distinguished Paper) · https://cseweb.ucsd.edu/~dstefan/pubs/johnson:2023:wave.pdf ; GitHub https://github.com/PLSysSec/wave ; Flux follow-up (PLDI'23) https://ranjitjhala.github.io/static/flux-pldi23.pdf reverifies parts of WaVe with **~14% annotation overhead on average (24% max), reduced to ~0% with Flux** vs Prusti
- **Authors/Org**: UCSD PLSysSec (Stefan, Savage labs) + Mozilla / Bytecode Alliance (Gohman authored the WASI spec)
- **Claim tag**: [Research] (academic prototype; *not* shipped in Wasmtime, but Wasmtime acknowledges it)
- **Source quality**: A1 (S&P'23 Distinguished Paper)
- **Question(s)**: Q4 (the [GAP: verified WASI capability check] marker in draft §1 Pattern 3)
- **Summary**: **WaVe** is a verifiably secure WASI runtime, mechanically proving three isolation properties: **(1) memory safety** — vector/slice accesses bounded, all WebAssembly memory accesses stay within the sandbox region; **(2) filesystem isolation** — symbolic links in filepath components are *fully resolved* to ensure resolved path stays within sandbox; **(3) network isolation** — syscalls used safely against an *explicit OS specification* of syscall effects. Originally verified with **Prusti** (Rust verifier with refinement-style annotations); subsequently reverified with **Flux** (refinement types for Rust, PLDI'23) demonstrating that liquid types reduce spec lines by ~2×, verification time by an order of magnitude, and annotation overhead from up to **24% (average 14%) down to ~0%**. **Performance competitive with industrial Wasm runtimes** (specific overheads not in abstract; per S&P'23 paper, comparable to Wasmtime). **Not shipped in Wasmtime/Wassette**, but WaVe is the existence proof that "verified WASI capability enforcement" is engineering-feasible at near-zero runtime cost. Wasmtime separately maintains a `cap-std` cross-platform capability-oriented stdlib that takes lessons from WaVe.
- **Why it matters**: Closes the **[GAP: verified WASI capability cite]** marker in draft §1 Pattern 3 and §3. The corrected statement is: "**No deployed WASI runtime ships with a mechanized capability proof, but the WaVe prototype (UCSD S&P'23, Distinguished Paper) gives a working existence proof at near-native overhead, suggesting a verified Wassette would be tractable.**" This is also the **strongest direct anchor for Bet 5** (verified seccomp/Landlock profile generator) because WaVe's syscall-spec approach generalizes: a verified compiler from MCP capability manifest → seccomp BPF would follow the same template (spec syscalls' user-memory effects + refinement-type the manifest compiler).



## Iteration 4 findings (targeted gap-fill)

### [finding-59] CaMeL has NO formal theorem — "provable security" is informal / architectural
- **Source**: arXiv 2503.18813 (Debenedetti et al., DeepMind, "Defeating Prompt Injections by Design", v2 24 Jun 2025) https://arxiv.org/abs/2503.18813 ; Simon Willison's annotated walkthrough https://simonwillison.net/2025/Apr/11/camel/ ; Hacker News thread https://news.ycombinator.com/item?id=43733683 ; InfoQ summary https://www.infoq.com/news/2025/04/deepmind-camel-promt-injection/
- **Authors/Org**: Edoardo Debenedetti, Ilia Shumailov, Tianqi Fan, Jamie Hayes, Nicholas Carlini, Daniel Fabian, Christoph Kern, Chongyang Shi, Andreas Terzis, Florian Tramèr — Google DeepMind
- **Claim tag**: [Research]
- **Source quality**: A1 (frontier-lab arXiv preprint, widely-cited)
- **Question(s)**: Q4, AP #9 (name the property)
- **Summary**: After searching the v2 PDF, the arXiv landing page, Simon Willison's deep-dive, InfoQ, and the HN thread, **CaMeL does not state a named formal security theorem** (no "Theorem 1: noninterference," no Lean/Coq mechanization, no formal soundness lemma). The security claim is **architectural**, framed via three classical software-security principles named in the paper: **(1) Control Flow Integrity (CFI), (2) Access Control, (3) Information Flow Control (IFC)** — the design enforces these structurally by extracting control-and-data-flow from the trusted query into a Python-subset program executed by a deterministic interpreter, with capabilities attached to values that the interpreter checks at tool-call sites. The strongest verbatim claims are: *"CaMeL is a practical defense to prompt injection achieving security not through model training techniques but through principled system design"* and *"strong guarantees against unintended actions and data exfiltration."* The "provable security" wording in the abstract refers to the **structural guarantee** ("specific classes of prompt injection attacks simply cannot succeed" because untrusted data never enters the program-flow position), not a mechanized proof. Simon Willison explicitly notes that "coming from security researchers, claiming 'strong guarantees' represents a very high bar" but does not point to a theorem statement either.
- **Why it matters**: **Directly resolves AP #9 in iter-3 critique and resolves the Pattern 4 "named property" gap.** The honest characterization for the draft is: "CaMeL enforces CFI + capability-based access control + IFC by construction over a typed Python subset; the security argument is structural, not mechanized — there is no Lean/Coq/TLA+ proof of noninterference. This is precisely the wedge for **Bet 1 (IFC type system) and Bet 3 (TLA+/P spec)**: take CaMeL's informal-but-principled architecture and produce the mechanized noninterference theorem the paper does not provide." This *strengthens* Bet 1/3 against scoop risk because finding-49 (Bhagwatkar "Firewalls All You Need?") attacks heuristic firewalls, not architectural defenses, and CaMeL's lack of a formal theorem is itself a publishable gap.

### [finding-60] Constitutional Classifiers full citation — Sharma et al. 2025, 43 authors, arXiv 2501.18837; CC++ is arXiv 2601.04603
- **Source**: arXiv 2501.18837 (31 Jan 2025) https://arxiv.org/abs/2501.18837 ; Anthropic research page https://www.anthropic.com/research/constitutional-classifiers ; Anthropic "Next-generation Constitutional Classifiers" https://www.anthropic.com/research/next-generation-constitutional-classifiers ; **CC++ paper** arXiv 2601.04603 (Jan 2026) https://arxiv.org/abs/2601.04603 ; "Cost-Effective Constitutional Classifiers via Representation Re-use" https://alignment.anthropic.com/2025/cheap-monitors/
- **Authors/Org**: Mrinank Sharma (lead) + 42 co-authors (Meg Tong, Jesse Mu, Jerry Wei, Jorrit Kruthoff, Scott Goodfriend, Euan Ong, Alwin Peng, Raj Agarwal, Cem Anil, Amanda Askell, Nathan Bailey, Joe Benton, Emma Bluemke, Samuel R. Bowman, Eric Christiansen, Hoagy Cunningham, Andy Dau, Anjali Gopal, Rob Gilson, Logan Graham, Logan Howard, Nimit Kalra, Taesung Lee, Kevin Lin, Peter Lofgren, Francesco Mosconi, Clare O'Hara, Catherine Olsson, Linda Petrini, Samir Rajani, Nikhil Saxena, Alex Silverstein, Tanya Singh, Theodore Sumers, Leonard Tang, Kevin K. Troy, Constantin Weisser, Ruiqi Zhong, Giulio Zhou, Jan Leike, Jared Kaplan, Ethan Perez), all Anthropic.
- **Claim tag**: [Deployed]
- **Source quality**: I1 (Anthropic primary research) + A1 (arXiv)
- **Question(s)**: Q3 — confirms the iter-2/3 critique's request to anchor the citation behind finding-53's deployment numbers
- **Summary**: Confirms the canonical citation for the Constitutional Classifiers numbers already in finding-53 (86%→4.4% ASR, +23.7% compute, +0.38% over-refusal). The original paper is **Sharma et al., arXiv 2501.18837, 31 Jan 2025**, titled *"Constitutional Classifiers: Defending against Universal Jailbreaks across Thousands of Hours of Red Teaming."* The Jan 2026 followup is **arXiv 2601.04603 ("Constitutional Classifiers++: Efficient Production-Grade Defenses against Universal Jailbreaks")** which is what gives the "0.05% refusal at 1% compute" v++ numbers; this paper introduces the "single exchange classifier" architecture. A *third* artifact, the Anthropic alignment-science blog post "Cost-Effective Constitutional Classifiers via Representation Re-use" (2025), adds the rep-reuse optimization. The Anthropic blog page https://www.anthropic.com/research/constitutional-classifiers contains the 3,000-hours-red-teaming and bug-bounty framing.
- **Why it matters**: Anchors the iter-3 finding-53 with the full citation chain (paper + v++ paper + cost-optimization post). Closes iter-3 critique gap "Anthropic Constitutional Classifiers specifically still not cited as a distinct artifact." For the draft's §3 comparison table and §2.3 narrative, the citation triple is now: Sharma et al. 2025 (2501.18837) for the headline result, Anthropic 2026 (2601.04603) for production v++, and Anthropic alignment-science 2025 for rep-reuse.

### [finding-61] UK AISI ControlArena (Sept 2025) + 5-level ACL framework (Apr 2025); METR Time Horizon 1.1 (Jan 2026)
- **Source**: AISI "How to evaluate control measures for AI agents?" (11 Apr 2025) https://www.aisi.gov.uk/blog/how-to-evaluate-control-measures-for-ai-agents ; AISI "Introducing ControlArena" https://www.aisi.gov.uk/blog/introducing-controlarena-a-library-for-running-ai-control-experiments ; ControlArena docs https://control-arena.aisi.org.uk/ ; UKAISI Red-Team at MATS Summer 2026 https://www.matsprogram.org/stream/ukaisi-red-team ; METR Time Horizon 1.1 (29 Jan 2026) https://metr.org/blog/2026-1-29-time-horizon-1-1/ ; METR research https://metr.org/research/
- **Authors/Org**: UK AI Security Institute (AISI), Alignment Team; METR
- **Claim tag**: [Operational] (AISI ACL framework, ControlArena library) / [Research] (red-team agenda)
- **Source quality**: I1 (AISI, METR — public-sector / non-profit primary)
- **Question(s)**: Q5 anchoring of "what is the canonical published 3-6 month control-eval agenda?"
- **Summary**: **AISI** has published a structured control-eval research agenda anchored by: **(1) Five AI Control Levels** (ACL-0 to ACL-5, scaling from no-scheming-capability to superhuman-scheming) — published 11 April 2025; **(2) ControlArena** (https://control-arena.aisi.org.uk/) — an open-source library of realistic simulated environments where AI agents are given legitimate "main tasks" alongside "side tasks" (covert objectives); red teams attempt to subvert controls while blue teams build them. ControlArena ports prior benchmarks (e.g. AgentDojo is included as a setting) and has been used by Anthropic, Google DeepMind, Redwood Research per the introducing-blog post; **(3) The Alignment Project** research agenda (https://alignmentproject.aisi.gov.uk/research-agenda) outlining specific funded directions; **(4) UKAISI MATS Summer 2026 Red-Team stream** explicitly offers 3-6 month research projects on agent control / red-teaming as a substrate. **METR** complement: **Time Horizon 1.1** (29 Jan 2026) re-estimates effective time horizons for 14 frontier models on a 228-task suite (34% more tasks than TH1.0, 31 tasks ≥8 hours) — METR's autonomy-axis evaluation is the canonical "how capable is the agent" measure that *plugs into* AISI's ACL framework.
- **Why it matters**: This is the **strongest direct anchor for Q5 / the research-bet section**. ControlArena is a deployable substrate a DeepMind scientist can build on in 3-6 months *without* building infrastructure from scratch — it is the practical reframing of the iter-3 Bet 4 "control-eval monitor + temporal logic" into something concretely buildable. The AISI 5-ACL framework also gives a published taxonomy that a formal-methods bet can ground its threat model in (e.g. "we verify the blue-team protocol against ACL-3 attacker capabilities"). Note: this is *not* a single forward-looking "2026 roadmap" publication (the iter-4 prompt asked for one) — instead it is an **operational research program** with a library, taxonomy, and recurring MATS streams. For the draft, this should anchor Bet 4 reframing and add an explicit "the AISI ControlArena ACL-N is the published taxonomy our verified-monitor would target" sentence.

### [finding-62] OpenHands SecurityAnalyzer architecture: four-tier (LLM/Pattern/PolicyRail/Ensemble) × four-level risk × ConfirmRisky gating
- **Source**: OpenHands SDK security guide https://docs.openhands.dev/sdk/guides/security ; arXiv 2511.03690 ("The OpenHands Software Agent SDK") https://arxiv.org/html/2511.03690v1 ; GitHub https://github.com/All-Hands-AI/OpenHands/tree/main/openhands/security ; Issue 10194 (LLM-provided risk) https://github.com/OpenHands/OpenHands/issues/10194
- **Authors/Org**: All-Hands AI (Xingyao Wang et al.); MIT-licensed open source
- **Claim tag**: [Deployed]
- **Source quality**: I2 (open-source production SDK + arXiv companion paper)
- **Question(s)**: Q1, Q3 — exact mechanism behind finding-39's "HIGH-risk human review" gating
- **Summary**: OpenHands SDK V1's security stack is a **two-layer model** with explicit class hierarchy: **Layer 1 — Risk Classification (SecurityAnalyzerBase abstract class)** with `security_risk()` returning a four-valued `SecurityRisk` level (LOW / MEDIUM / HIGH / UNKNOWN). Four concrete subclasses ship: **(a) LLMSecurityAnalyzer** — uses a *separate* LLM instance to score each ActionEvent ("avoids conflicts with the main agent"); cheaper variant has the *main* agent self-annotate via a `security_risk` parameter added to every non-read-only tool schema (issue 10194); **(b) PatternSecurityAnalyzer** — regex against shell-command and injection-pattern signatures; **(c) PolicyRailSecurityAnalyzer** — deterministic rules over per-segment fields, requires *both* threat tokens in the same field to fire (avoids false positives from split heuristics); **(d) EnsembleSecurityAnalyzer** — composes child analyzers, "takes the highest concrete risk across all child analyzers." **Layer 2 — Confirmation Policy**: three policies (`AlwaysConfirm`, `NeverConfirm`, `ConfirmRisky`); **ConfirmRisky defaults to threshold = SecurityRisk.HIGH** but is user-tunable to MEDIUM for stricter posture. When risk ≥ threshold the conversation enters `WAITING_FOR_CONFIRMATION` and the user calls `conversation.reject_pending_actions()` or approves. Default risk labels per docs: LOW = read-only (ls, cat, git log), MEDIUM = project-scoped (file edit, npm install, git commit), HIGH = system-level (`rm -rf`, sudo, `curl | bash`, network requests with secrets, data leaving the environment).
- **Why it matters**: This is the **most detailed open-source-substrate for a formal-methods bet on agent action-gating** currently available. The four-tier × four-level matrix is a small enough state space that a TLA+/Alloy spec of the gating protocol is genuinely 3-6-month tractable, and the EnsembleSecurityAnalyzer's "max over children" composition law is a clean refinement target. **Strengthens Bet 3 (TLA+/P spec of planner-executor)** — instead of speccing CaMeL (which is unreleased internally at DeepMind) one could spec the OpenHands SecurityAnalyzer state machine and prove monotonicity properties (e.g. "adding any analyzer to the ensemble never lowers the gating risk level"). Issue 10194 also reveals the *known instability*: when no analyzer is configured but the LLM emits `security_risk`, the CLI crashes (issue 11309) — a refinement-checking opportunity.

### [finding-63] Anthropic Petri 2.0 (22 Jan 2026): 181 seeds (70 new), 12+ judge dimensions, modular SDK — donated to Meridian Labs (May 2026)
- **Source**: Anthropic alignment-science "Petri 2.0" (22 Jan 2026) https://alignment.anthropic.com/2026/petri-v2/ ; Petri 1.0 https://alignment.anthropic.com/2025/petri/ ; Anthropic X post https://x.com/AnthropicAI/status/2014490502805311959 ; Meridian Labs Inspect Petri https://meridianlabs-ai.github.io/inspect_petri/ ; donation announcement (May 2026) https://www.resultsense.com/news/2026-05-08-anthropic-petri-meridian-labs/ ; WinBuzzer Petri 3.0 https://winbuzzer.com/2026/05/08/donating-our-open-source-alignment-tool-xcxwbn/ ; GitHub https://github.com/safety-research/petri
- **Authors/Org**: Anthropic Alignment Science team (Petri 1.0/2.0); donated to Meridian Labs (Petri 3.0, 2026-05)
- **Claim tag**: [Operational] (Petri 2.0 released as open-source framework, used by Anthropic + trialed by other AI developers per release blog)
- **Source quality**: I1 (Anthropic primary)
- **Question(s)**: Q5 — Anthropic's published agent-control evaluation infrastructure post-2026-04
- **Summary**: **Petri 2.0** released **22 Jan 2026** (not "2026-04 onward" as the iter-4 prompt suggested — the closest later milestone is the **May 2026 donation to Meridian Labs**, which becomes Petri 3.0 / Inspect Petri). Petri 2.0's substrate primitives: **(1) 181 total seed instructions** (70 newly added vs. 1.0, covering collusion in multi-agent settings, conflicts between professional obligations and ethical considerations, sensitive private-info dilemmas, settings where the target can call a helpful-only model lacking safety constraints); **(2) Auditor-target-judge triad** with judges scoring 12+ behavioral dimensions (Claude Opus 4.5, Gemini 3 Pro, GPT-5.1 are listed as supported judges); **(3) Eval-awareness mitigations** — transcript-realism classifiers flag implausible trajectories so the auditor LLM doesn't accidentally cue "this is a test"; **(4) Infrastructure improvements** — reasoning-summary compatibility for modern model APIs, provider routing for open-weights models, CPU optimization for parallel multi-turn audits, modularized codebase for custom workflows. **May 2026 donation** moves further development to Meridian Labs (`Inspect Petri`), with Anthropic retaining contributor status.
- **Why it matters**: Petri 2.0 is the **Anthropic-side counterpart to AISI ControlArena (finding-61)** — a deployable substrate for control evaluation, but oriented toward *misalignment-behavior auditing* (T4) rather than scheming-resistance gameplay. For a formal-methods bet, the auditor-target-judge triad is specifiable as a three-process protocol with safety/liveness invariants ("if the auditor never injects a deceptive cue then judge scores correlate with deployment behavior") — a clean TLA+ target. The seed library can also be re-cast as *test obligations* in a refinement framework. The Meridian Labs donation is **important risk-signaling**: Anthropic is open-sourcing the substrate rather than productizing it, which lowers scoop-collision risk for an external researcher building atop it.
