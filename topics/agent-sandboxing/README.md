# Sandboxing for code-executing and tool-using LLM agents

*What it secures, where it fails, and what advanced safety/security mechanisms (including formal methods) should come next.*

**Audience**: a research scientist (DeepMind, formal-methods background) scoping a 3–6 month bet. Industrial practice from Anthropic, OpenAI, Google/DeepMind, Microsoft, Meta, and the major coding-agent vendors is **first-class evidence**, not a fallback.

**Threat model abbreviations used below.** **PI** = prompt injection / hijacking (T1); **Exfil** = data exfiltration / unauthorized action (T2); **Escape** = sandbox escape / supply chain (T3); **Scheme** = misalignment / scheming (T4). Each claim is tagged `[Research]` / `[Deployed]` / `[Operational]`.

**Convergence**: 5 iterations (effort=high, cap 8). 63 sources logged; ~80% industrial. Critic verdict: STOP_LOOP at iter 5 with Critical=0, High=0; residual items are polish only.

---

## 1. Applied practices & engineering takeaways

#### Pattern: Run every tool invocation in an ephemeral OS-level sandbox (bubblewrap / Seatbelt / Windows Sandbox)
- **What**: Per-task OS sandbox enforcing fs-confinement (writes confined to cwd or a workspace) and network confinement, inherited by spawned subprocesses; destroyed at session end. Same primitive across every frontier coding-agent vendor in 2025–2026.
- **When to use**: Local-developer-host coding agents (Claude Code, Codex CLI, Cursor, Devin) — the convergent default. Choose this layer first; everything else stacks on top.
- **Operational numbers**: Anthropic reports **84% reduction in permission prompts** under default-on sandboxing on Claude Code [[claude-code-sandbox]]. `sandbox-runtime` open-sourced. Cursor 2.x attaches OS profiles to the *entire subprocess tree* [[cursor-sandbox]].
- **Failure modes**: Mitigates Escape strongly; only **partial** Exfil (the AWS-metadata pivot in the Reco Cursor→EC2 chain happened with the sandbox doing its job [[reco-cursor-ec2]]); **irrelevant** for PI — a prompt-injected agent runs *inside* the sandbox. Recent Claude Code CVE-2025-66479 (`allowedDomains: []` open-by-default) shows even the sandbox primitive itself ships with footguns [[claude-code-cve]].
- **Sources**: [[claude-code-sandbox]] (I1), [[openai-codex-sandbox]] (I1), [[cursor-sandbox]] (I2), [[devin-security]] (I1). Tag: **[Deployed]**.

#### Pattern: Cloud-side ephemeral microVM + default-deny egress firewall + credential brokering
- **What**: Tool execution runs in a fresh Firecracker/gVisor/Kata microVM; a Squid-style egress proxy enforces a domain allowlist; credentials are brokered outside the VM and injected only into permitted outbound calls. Best illustrated end-to-end by GitHub Copilot's coding-agent stack (container + Squid + MCP gateway + LLM proxy) [[github-copilot-agent]].
- **When to use**: Cloud-hosted agents, code-interpreter tools, and any multi-tenant execution. Pick microVM (Firecracker) when KVM is available and isolation is the priority; pick gVisor when serverless density matters and ~10–40% syscall overhead is tolerable.
- **Operational numbers**: Firecracker **125–200 ms cold start** at E2B / Vercel / Modal / Replit [[firecracker-stacks]]; gVisor near-native CPU but **10–40% syscall-heavy / 30–80% FS-heavy overhead**; Kata **150–300 ms boot, 100–300 MiB/pod** [[sandbox-latency]]. Firecracker has had **no public hypervisor escape across trillions of monthly Lambda invocations** (~83K-LOC Rust TCB + KVM trust boundary + seccomp-jailed jailer); the single 2026 advisory (CVE-2026-1386 jailer symlink) did not affect AWS-managed services [[firecracker-posture]].
- **Failure modes**: GitHub's own published architecture flags that its **egress firewall does not cover MCP servers or pre-configured setup steps** [[github-copilot-agent]]. A prompt-injected agent can mis-use *allowed* egress (the EchoLeak exfiltration route was a CSP-permitted Teams proxy [[echoleak]]; the Cursor→EC2 chain used approved shell built-ins and AWS metadata [[reco-cursor-ec2]]). Container path (runc, not microVM) has well-documented escapes — **runc CVE-2024-21626 "Leaky Vessels" (CVSS 8.6)** in every runc 1.0–1.1.11 + sibling BuildKit CVEs + two 2025 follow-ups [[runc-leaky-vessels]].
- **Sources**: [[github-copilot-agent]] (I1), [[firecracker-stacks]] (I2), [[k8s-agent-sandbox]] (I1), [[firecracker-posture]] (I1), [[sandbox-latency]] (I3+A2). Tag: **[Deployed]**.

#### Pattern: Capability-scoped tool execution with WASM/WASI components and isolated MCP servers
- **What**: Tools packaged as WASM components that receive explicit capabilities (file / net / env handles) from the host; the runtime denies any syscall not in the manifest. MCP servers themselves containerized with read-only FS and per-server egress allowlists, following the post-MCPoison best-practices spec.
- **When to use**: When you want **declarative** authority that survives auditing — capabilities double as documentation and as policy. Strongest fit for shared MCP marketplaces.
- **Operational numbers**: Wasmtime cold start **µs-scale**; Cranelift exec ~30% slower than LLVM-WAVM [[sandbox-latency]]. **WaVe** (UCSD, S&P'23 Distinguished Paper) is a verified-in-Prusti (later Flux) WASI runtime mechanizing memory, FS-isolation (with full symlink resolution), and network isolation at performance competitive with Wasmtime and **~0% annotation overhead under Flux** [[wave]]. Microsoft Wassette ships deny-by-default WASI capabilities for MCP tools [[wassette]].
- **Failure modes**: Capabilities constrain *mechanism*, not *intent* — a prompt-injected planner can mis-route an approved capability. **MCP "explicitly does not enforce security at the protocol level"** [[mcp-best-practices]]; the 2025 supply-chain CVE wave (MCPoison / CVE-2025-54136, CurXecute / CVE-2025-54135, Rules File Backdoor) targets the *configuration the agent runs under*, which the WASM boundary doesn't see [[mcpoison]] [[curxecute]].
- **Sources**: [[wassette]] (I1), [[wave]] (A1), [[mcp-best-practices]] (I1/I2). Tag: **[Deployed]** (capability runtime); **[Research]** (verified runtime).

#### Pattern: Dual-LLM / planner-executor with capability-tagged data (CaMeL, FIDES)
- **What**: A **privileged LLM** plans over the trusted user query and emits a typed program; a **quarantined LLM** processes untrusted tool returns; values carry capability / IFC labels propagated by a *deterministic* interpreter that checks policy at every tool call. The interpreter, not the LLM, is the load-bearing primitive.
- **When to use**: When PI resistance is the dominant requirement and you can tolerate a utility tax. The strongest published structural answer to the lethal-trifecta problem; orthogonal to (and dependent on) an OS sandbox underneath.
- **Operational numbers**: **CaMeL** (DeepMind): 77% AgentDojo task success with provable security vs 84% undefended baseline — a **~7pp utility tax** for structural resistance [[camel]]. **FIDES** (Microsoft Research): **0 successful policy-violating injections vs 20–152 baseline** on AgentDojo, **+16–24% utility uplift** vs Basic★ with reasoning models, **IFC overhead negligible** when policies off [[fides]]. CaMeL's central property: privileged LLM never sees untrusted data; structured tool calls preserve capability provenance through the interpreter [[camel]]. FIDES's central property: noninterference for *integrity*, with a pragmatic relaxation for confidentiality [[fides]].
- **Failure modes**: Both are research prototypes — *neither* is a shipped product. CaMeL's "provable security" is **architectural (CFI + access control + IFC enforced structurally)**, not a mechanized noninterference theorem in Lean/Coq/TLA+ [[camel-no-theorem]] — exactly the wedge Bet 1 / Bet 3 below close. Orthogonal to Escape (still needs an OS sandbox) and Scheme (does not address scheming planners).
- **Sources**: [[camel]] (A1), [[fides]] (A1), [[camel-no-theorem]] (A1), [[rule-of-two]] (I2/I3), [[design-patterns]] (A1/A2). Tag: **[Research]** (industrial labs).

#### Pattern: Verified policy-DSL gateway at the tool boundary (Cedar / Bedrock AgentCore Policy)
- **What**: A formally verified authorization DSL evaluates every tool call between agent and tools at a gateway. Policies are `Effect/Scope/Condition` over principal, action, resource, tool-parameter context; deterministic decision algorithm (any `forbid` → DENY; else `permit` → ALLOW; else DENY) replaces detection-style monitoring.
- **When to use**: When you need a **deployable + verified** policy decision point in front of MCP-compatible tools at hyperscaler scale. The "deployed + verified" anchor for the field as of 2026.
- **Operational numbers**: Cedar is **mechanized in Lean 4** (1,673 LOC model, 5,714 LOC proofs, **7 theorems including validation soundness**) [[cedar-lean]]. **Amazon Bedrock AgentCore Policy** went **GA 2026-03 across 13 AWS regions**, intercepting every MCP-compatible tool call through that verified engine [[agentcore-policy]]. Production Rust matched to the Lean model via differential random testing.
- **Failure modes**: Parsers and the symbolic compiler are explicitly *not* in the proof. AgentCore's Cedar is principal/action/resource — **not** confidentiality/integrity-labelled (the trifecta-leg typing remains the open differentiator that Bet 2 targets). Orthogonal to Escape (still needs an OS/microVM sandbox) and to Scheme.
- **Sources**: [[cedar-lean]] (I1), [[agentcore-policy]] (I1). Tag: **[Deployed]**.

#### Pattern: Control evaluations + runtime monitors for scheming (T4 / "Scheme")
- **What**: Treat the agent as potentially misaligned and operate it safely anyway: untrusted-monitor + trusted-monitor pairs, resampling of suspicious outputs, auditing budgets, benchmark-driven control evaluations (BashBench, SHADE-Arena). Paired with internal-feature monitoring (dictionary-learning concepts like deception / sycophancy).
- **When to use**: When you cannot prove alignment but need to ship anyway; this is the only pattern in §1 that *directly* targets the Scheme threat.
- **Operational numbers**: Best published trusted-monitor (Gemini 2.5 Pro on SHADE-Arena) AUC **0.87** — Anthropic itself calls this "likely prohibitively low for practical applications" [[shade-arena]]. **Anthropic Petri 2.0** (released 22 Jan 2026, donated to Meridian Labs May 2026): **181 seeds**, auditor-target-judge triad, 12+ behavioral dimensions, eval-awareness mitigations via realism classifier [[petri]]. **UK AISI ControlArena** is an open-source library of legitimate-task-plus-side-task simulated environments, ports AgentDojo as a setting, in use at Anthropic / Google DeepMind / Redwood; AISI also publishes a 5-level **AI Control Levels framework (ACL-0…ACL-5)** [[aisi-controlarena]]. **METR Time Horizon 1.1** (Jan 2026): 228-task suite, 31 tasks ≥8h [[aisi-controlarena]].
- **Failure modes**: Heuristic + empirical; no formal soundness. SHADE-Arena finding: **CoT removal cripples sabotage success** — chain-of-thought visibility is currently load-bearing for monitor power [[shade-arena]]. Irrelevant to PI (a prompt-injected agent is not "scheming" in the control-eval sense) and to Escape.
- **Sources**: [[redwood-control]] (I2), [[anthropic-strengthening]] (I1), [[shade-arena]] (I1+A2), [[petri]] (I1), [[aisi-controlarena]] (I1), [[controlconf]] (I2). Tag: **[Operational]** (Anthropic deployed scaffold); **[Research]** (Redwood/AISI program).

---

## 2. Narrative synthesis

### Sandbox isolates the wrong boundary for the dominant 2025–2026 threat

The deployed OS-level stack does its job. Every named exploit of consequence in 2025 — **EchoLeak (CVE-2025-32711, CVSS 9.3)** zero-click PI exfiltration of M365 Copilot via Markdown reference images and a CSP-permitted Teams proxy [[echoleak]], the **Reco Cursor→EC2** chain that used approved shell built-ins and AWS metadata [[reco-cursor-ec2]], the **MCPoison** persistence path that mutated a *trusted* MCP config after the user trusted it [[mcpoison]] — happened with the host sandbox containing exactly what it was designed to contain. The threat moved up the stack to *approved* channels. Willison's "lethal trifecta" framing and Meta's "Agents Rule of Two" generalize this: any agent holding private data + untrusted content + external comms is structurally vulnerable, and detection-style defenses can only ride as backstops [[rule-of-two]].

### Industry and academia agree this is structural, not trainable

A rare cross-lab consensus: **"The Attacker Moves Second"** (14 authors across Google / OpenAI / Anthropic / DeepMind) defeats 12 published defenses at **>90% adaptive ASR** [[attacker-moves-second]]. Anthropic's strongest *published* defended browser-agent baseline is **~1% Best-of-N ASR**, with explicit text that "1% is meaningful risk" and "no browser agent is immune" [[anthropic-pi-defenses]]. OpenAI's preparedness lead says prompt injection on AI browsers is "unlikely to ever be fully solved" [[openai-atlas]]. A 78-study meta-analysis finds every tested coding agent (Claude Code, Copilot, Cursor) vulnerable [[attacker-moves-second]]. This is the unusual case where industrial post-mortems and academic adversarial work say the same thing in the same year.

### Structural defenses beat detection — but they aren't shipping yet

Three classes are showing real signal. The **structural / capability defenses** (CaMeL [[camel]], FIDES [[fides]], the six-pattern Beurer-Kellner taxonomy [[design-patterns]], Meta's Rule of Two as the deployable framing [[rule-of-two]]) are the ones with provable resistance properties. The **runtime monitors / "AI firewalls"** — NeMo Guardrails + Lakera Guard [[ai-firewalls]], Meta's **LlamaFirewall** which combined achieves **1.75% ASR on AgentDojo (-90% from 17.6% baseline)** with AlignmentCheck alone dropping ASR **0.18 → 0.03** on Llama 4 Maverick [[llamafirewall]] [[llamafirewall-prod]], Anthropic's **Constitutional Classifiers v++** at **0.05% refusal rate at ~1% compute** on production Claude traffic (a 40× compute reduction over v1) [[constitutional-classifiers]] — are the ones actually deployed. They are operationally useful and set the *utility bar* any structural defense must beat — but **The Attacker Moves Second** [[attacker-moves-second]] and **EchoLeak** [[echoleak]] both show they cannot be load-bearing on their own. The **control evaluations** line (Redwood BashBench + untrusted/trusted monitor protocols [[redwood-control]], Anthropic's SHADE-Arena scaffold + ~10M-feature dictionary-learning monitor [[anthropic-strengthening]] [[shade-arena]], ControlConf 2026 + UK AISI [[controlconf]] [[aisi-controlarena]]) is the only orthogonal answer to the Scheme threat. **Industrial / academic disagreement is small here**: vendors converge on the same Rule-of-Two architecture that the academic IFC literature mathematicizes.

### The deployed primitive stack has converged across vendors — including Google

On local-developer hosts every frontier coding agent ships on the same two primitives: **bubblewrap on Linux + Seatbelt on macOS** (with Windows Sandbox on Windows). Anthropic [[claude-code-sandbox]], OpenAI Codex [[openai-codex-sandbox]], Cursor [[cursor-sandbox]], and Devin [[devin-security]] converge on this design. On cloud / multi-tenant, **Firecracker microVMs** (Replit / E2B / Vercel / Modal / Fly.io) [[firecracker-stacks]] are the convergent primitive, with **gVisor + Kata** behind the GKE-scale "Agent Sandbox" [[k8s-agent-sandbox]]. **Google's contribution to the deployed stack** is now first-class: **Gemini Enterprise Agent Sandbox** ships as a hardened code-execution environment paired with **per-agent cryptographic identities** mapped to authorization fabric, with **Gemini 3 Pro FSF v3.0** claiming increased PI resistance and 12 evaluated agentic failure modes including sandbagging detection [[gemini-agent-sandbox]]. The full deployed stack — sandbox + microVM + egress + tool gateway + LLM proxy + agent-identity authz — is now visible end-to-end in shipped products from Anthropic, OpenAI, GitHub, Cursor, Devin, and Google.

### Formal methods has a wedge — at the interpreter, the policy DSL, and the monitor

Two industrial / industrial-adjacent position papers set the frontier. Tsai & Bagdasarian's HotOS '25 "Contextual Agent Security" (Google) explicitly calls for (a) domain-specific policy DSLs amenable to formal analysis, (b) dynamic policy *prediction* from NL tasks, and (c) verified conformance of agent behavior to declared policies [[hotos-contextual]]. The longer "Systems Security Foundations for Agentic Computing" makes the load-bearing observation that *one cannot prove an LLM will always enforce a policy → the proof obligation must sit on a deterministic mediator* [[systems-foundations]]. The deployed + verified anchor is no longer hypothetical: **AWS Cedar is mechanized in Lean 4 (7 theorems including validation soundness)** [[cedar-lean]], and **Amazon Bedrock AgentCore Policy went GA 2026-03 across 13 AWS regions** intercepting every MCP-compatible tool call through that verified engine [[agentcore-policy]]. **WaVe** demonstrates that a verified WASI runtime is engineering-feasible at near-Wasmtime performance [[wave]]. The remaining open differentiators are *what AgentCore's Cedar does not do* — confidentiality/integrity labelled trifecta-leg typing rather than principal/action/resource — and *what CaMeL's paper does not prove* — a mechanized noninterference theorem over the interpreter [[camel-no-theorem]].

### The field is bottlenecked on evaluation, not defenses

Bhagwatkar et al. (DeepMind-affiliated, "Are Firewalls All You Need?") report a two-firewall design that hits **0% ASR on four leading benchmarks** (AgentDojo, ASB, InjecAgent, tau-Bench) — and *simultaneously* argues those benchmarks have flawed success metrics and implementation bugs, proposing a 3-stage cascading adaptive attack as a stronger eval [[firewalls-all-you-need]]. Combined with **The Attacker Moves Second** [[attacker-moves-second]], the field has explicitly moved from "we need more defenses" to "we need falsifiable evaluation." There is no mechanized, falsifiable specification of *what* "sandbox + firewall" actually defends against — every paper rolls its own attacker. This is the strongest open lane for a formal-methods bet (see Bet 7 below).

---

## 3. Comparison table

Threat columns abbreviated: **PI** (T1 prompt injection), **Exfil** (T2), **Escape** (T3), **Scheme** (T4). ✓ = structural mitigation · ◐ = partial / detection-only · ✗ = does not address.

| Method / system | Source tier | Year | Deployed in prod? | Scale / throughput | Cost / footprint | Key limitation |
|---|---|---|---|---|---|---|
| Claude Code bubblewrap+Seatbelt+proxy [[claude-code-sandbox]] | I1 | 2025 | yes | per-developer; default-on | low; 84% prompt reduction | PI ✗ / Exfil ◐ / Escape ✓ / Scheme ✗ — sandbox-runtime CVE-2025-66479 shows even this primitive ships footguns |
| OpenAI Codex (Seatbelt/bubblewrap/WinSandbox) [[openai-codex-sandbox]] | I1 | 2025 | yes | per-developer + Codex Cloud | low | Same coverage as Claude Code; CVE-2025-61260 CLI injection (CVSS 9.8) |
| GitHub Copilot agent: container + Squid + MCP gateway [[github-copilot-agent]] | I1 | 2025 | yes | GitHub-scale | low-med | **Firewall does not cover MCP servers or pre-configured setup** (published gap); no block-rate telemetry |
| Cursor 2.x per-subprocess OS profile [[cursor-sandbox]] | I2 | 2025 | yes | per-developer; subprocess tree | low | Suite of 2025 CVEs: CurXecute, Mermaid exfil, MCPoison; trust-dialog invariants under-specified |
| Firecracker microVM (E2B / Vercel / Modal / Replit) [[firecracker-stacks]] [[firecracker-posture]] | I2 + I1 | 2025–2026 | yes | trillions of Lambda invocations/mo | **125–200 ms cold start**; ~83K LOC Rust TCB | KVM trust assumption; CVE-2026-1386 jailer symlink (AWS unaffected) |
| gVisor + Kata (K8s "Agent Sandbox") [[k8s-agent-sandbox]] [[sandbox-latency]] | I1 | 2025 | yes (GKE) | sub-s start | gVisor near-native CPU but **10–40% syscall / 30–80% FS overhead**; Kata 150–300 ms boot, 100–300 MiB/pod | Trades isolation for syscall translation cost |
| Wasmtime + WASI capabilities / Microsoft Wassette [[wassette]] [[sandbox-latency]] | I1 | 2025 | yes (early) | µs-scale cold start | Cranelift ~30% slower than LLVM-WAVM at exec | No deployed runtime ships with a mechanized capability proof (see WaVe row) |
| WaVe verified WASI (UCSD) [[wave]] | A1 | 2023 (S&P) | no (research) | competitive with Wasmtime | **~0% annotation overhead under Flux** | Research; not packaged for vendor adoption |
| CaMeL — privileged + quarantined LLMs + capabilities [[camel]] [[camel-no-theorem]] | A1 | 2025 | no (research) | 77% AgentDojo task success | -7pp utility vs undefended baseline | PI ✓ / Exfil ✓ but **no mechanized noninterference theorem** in paper — architectural CFI+AC+IFC only |
| FIDES — dynamic IFC labels (MSR) [[fides]] | A1 | 2025 | no (research) | 0 policy-violating injections vs 20–152 baseline; +16–24% utility vs Basic★ | IFC overhead negligible when policies off | Research prototype; orthogonal to Escape and Scheme |
| Meta Agents Rule of Two [[rule-of-two]] | I2 / I3 | 2025 | yes (architectural framing) | n/a | n/a | Architectural rule; needs a verified policy DSL to be enforceable |
| Cedar / Bedrock AgentCore Policy [[cedar-lean]] [[agentcore-policy]] | I1 | 2024–2026 | yes | GA 2026-03 across 13 AWS regions; every MCP tool call intercepted | Lean 4 model 1,673 LOC + 5,714 LOC proofs | Principal/action/resource — **not** confidentiality/integrity-labelled (Bet 2 target) |
| NeMo Guardrails / Lakera Guard [[ai-firewalls]] | I1 / I2 | 2024–2025 | yes | low-med | low-med | ◐ on static benchmarks; **defeated by adaptive attacks** [[attacker-moves-second]] |
| Meta LlamaFirewall (PromptGuard-2 + AlignmentCheck + CodeShield) [[llamafirewall]] [[llamafirewall-prod]] | I1 | 2025 | yes (Meta prod + OSS) | **1.75% ASR on AgentDojo (-90%)**; AlignmentCheck 0.18→0.03 on Llama 4 Maverick; CodeShield 96%P / 79%R | PromptGuard-2 86M BERT-class; AlignmentCheck no wall-clock published | ◐ under adaptive attack; still detection-style, not structural |
| OpenHands SDK V1 + SecurityAnalyzer [[openhands]] | I2 | 2025 | yes (OSS) | 72% SWE-Bench Verified; 67.9% GAIA val | Event-sourcing overhead "negligible" | 4-tier × 4-level analyzer + ConfirmRisky HIGH default; HITL gating |
| Gemini Enterprise Agent Sandbox + per-agent crypto-ID [[gemini-agent-sandbox]] | I1 | 2025–2026 | yes (Google Cloud GA) | not published | not published | FSF v3 claims "increased PI resistance"; per-action authz via crypto-ID |
| Anthropic Constitutional Classifiers v++ [[constitutional-classifiers]] | I1 + A1 | 2026 | yes (Claude production) | 0.05% refusal at ~1% compute; 40× cost reduction vs v1 | low | Heuristic detection layer; complements but cannot replace structural defenses |
| Anthropic browser-agent classifier + RL [[anthropic-pi-defenses]] | I1 | 2025 | yes (Claude.ai) | **~1% Best-of-N ASR** | low | Vendor explicit: "1% is meaningful risk; no browser agent is immune" |
| Learned guard models (Llama-Guard-3, Granite Guardian 4.1, ShieldGemma) [[llama-guard]] [[granite-guardian]] [[shieldgemma]] | I1 | 2024–2026 | yes (open weights) | Llama-Guard-3-1B-INT4: **440 MB, ≤2.5 s TTFT, >30 tok/s mobile CPU**; Granite Guardian 5B 1.4× speedup; ShieldGemma 2B online | Small classifier footprint | ◐ overall — small-classifier detection layer |
| Redwood Control + BashBench / SHADE-Arena [[redwood-control]] [[anthropic-strengthening]] [[shade-arena]] | I2 + I1 + A2 | 2024–2026 | early (Anthropic) | Best monitor AUC **0.87** (Gemini 2.5 Pro on SHADE-Arena) | n/a | Anthropic itself: "likely prohibitively low for practical applications" |
| AgentSpec (Trigger/Predicate/Enforcement DSL) [[agentspec]] | A2 | 2025 | no | >90% unsafe-action prevention | ms-scale overhead | No mechanized semantics yet (Bet 2 target) |
| ZK-proof MCP tool outputs (speculative) [[zk-mcp-proposal]] [[zk-mcp-status]] | I3 / A2 | 2026 | **no** — only vendor marketing prototypes as of 2026-05-12 | n/a (zkML baselines orders of magnitude over MCP latency) | prover cost high | Treat as exploratory; no public benchmarks, no shipped MCP extensions |

---

## 4. Open questions

### Open research questions

- **No mechanized noninterference theorem for the structural defenses we already ship.** CaMeL's "provable security" is *architectural* (CFI + access control + IFC enforced by a deterministic interpreter), not a mechanized proof [[camel-no-theorem]]. FIDES gives the label calculus but not a full type system over MCP itself [[fides]]. Closing this is a 3–6 month formal-methods project (Bet 1 / Bet 3 below).
- **No verified policy DSL that types the lethal trifecta directly.** AWS Cedar is mechanized [[cedar-lean]] and GA at the agent boundary via AgentCore [[agentcore-policy]], but its types are principal/action/resource — *not* confidentiality / integrity / external-comm labels. A Cedar-inspired DSL with trifecta-leg types and a mechanized "no session holds all three" invariant is open (Bet 2).
- **No unified specification of the planner-executor protocol.** The Beurer-Kellner taxonomy lists six patterns [[design-patterns]] without a common spec. The "Systems Security Foundations" paper explicitly identifies "end-to-end security properties of agent systems" as the open frontier [[systems-foundations]]. A TLA+ / P spec is open (Bet 3).
- **No formal property for control-evaluation monitors.** Redwood's protocols are unverified [[redwood-control]]; Anthropic's monitor scaffold is empirically powerful but heuristic [[anthropic-strengthening]]; ControlConf 2026 lists "untrusted-monitor calibration" as an open problem [[controlconf]] — no published work specifies the monitor's required property in a formal logic (Bet 4).
- **No verified compiler from declared tool capabilities to OS-level seccomp/Landlock profiles.** Wassette declares capabilities at the WASI layer [[wassette]], OpenShell compiles YAML→bubblewrap+seccomp+Landlock+eBPF imperatively [[openshell]], but no soundness statement exists (Bet 5).
- **No falsifiable spec of what "sandbox + firewall" actually defends against.** Bhagwatkar et al. argue current benchmarks are saturated and propose a stronger one [[firewalls-all-you-need]]; "The Attacker Moves Second" defeats 12 defenses at >90% adaptive ASR [[attacker-moves-second]]. A mechanized attacker-and-environment model that makes benchmark adequacy *itself* a proof obligation is the meta-level open question (Bet 7).

### Open engineering questions

- **The firewall placement at the MCP boundary is unsolved across vendors.** GitHub Copilot explicitly notes its Squid firewall does *not* cover MCP servers [[github-copilot-agent]]; the MCP spec "explicitly does not enforce security at the protocol level" [[mcp-best-practices]]; AgentCore Policy [[agentcore-policy]] is the first deployed answer but is AWS-bounded.
- **Vendors publish little operational telemetry.** GitHub gives per-PR firewall transparency but no aggregate block-rate stats [[copilot-firewall-opacity]]; Anthropic publishes ASR on its strongest browser model [[anthropic-pi-defenses]] but not on Claude Code's sandbox-runtime. Comparing deployed stacks empirically is hard for an outside scientist.
- **Sandbox-runtime CVEs in the very products that ship "default-on sandboxing."** Claude Code CVE-2025-66479 (`allowedDomains: []` open-by-default) [[claude-code-cve]], Cursor CurXecute / Mermaid / MCPoison [[curxecute]] [[mcpoison]], OpenAI Codex CLI CVE-2025-61260 [[codex-cli-cve]], the "IDEsaster" 30+ CVE sweep across AI IDEs [[idesaster]]. Sandbox UX, defaults, and trust-dialog logic are an engineering surface in their own right.
- **MCP supply chain is not yet versioned, signed, or attested.** The 2025 MCPoison / Rules File Backdoor / CurXecute incidents are all *configuration* attacks. Versioned manifests, signed policies, and attested tool descriptors are absent in the spec.
- **Control evaluations need substrate access.** Anthropic / Redwood / AISI ControlArena are the working substrates [[aisi-controlarena]] [[redwood-control]]; external researchers need clearer paths in.
- **Cost of structural defenses (IFC plumbing, interpreter latency) at production traffic levels is unmeasured.** CaMeL and FIDES report AgentDojo numbers; neither has published wall-clock or token overhead at frontier-model traffic scale.

### Candidate 3–6 month research bets

These are the prioritized bets from §4 of the iteration draft, with one **recommended pick** based on the field's current bottleneck.

- **Bet 1 — Mechanized IFC type system for MCP tool schemas.** Produce the mechanized noninterference proof that CaMeL itself lacks [[camel]] [[camel-no-theorem]]; soundness theorem in Lean / Dafny over a small-step planner-executor semantics; AgentDojo eval [[agentdojo]]. Win: PLDI/POPL/CCS paper + enforcement shim.
- **Bet 2 — Verified policy DSL for the lethal trifecta.** Cedar-inspired DSL with explicit trifecta-leg types and a mechanized "no session holds all three" invariant; plugged into Aider / OpenHands [[openhands]]; AgentDojo eval. Win: open policy compiler + paper.
- **Bet 3 — TLA+ / P specification of CaMeL planner-executor protocol with model-checked invariants.** Mechanizes what CaMeL doesn't [[camel-no-theorem]]; checked invariants against EchoLeak [[echoleak]] and Reco Cursor [[reco-cursor-ec2]]. Win: CAV / PLDI paper + open spec.
- **Bet 4 — Control-eval-coupled formally specified monitor for T4.** LTL/CTL spec of a trusted-monitor → resample protocol; evaluation on BashBench / SHADE-Arena / Petri 2.0 [[shade-arena]] [[petri]]. Win: ControlConf 2026 + SafeAI paper. Tractability: medium (substrate access gated).
- **Bet 5 — Verified seccomp/Landlock profile generator from MCP tool manifests.** Compiler from typed MCP manifest to seccomp-bpf + Landlock profile; Dafny/Coq soundness statement; integrate into one shipped coding-agent stack. Win: USENIX Security paper + tool.
- **Bet 6 — Proof-carrying / ZK-attested MCP outputs (speculative / longer-shot).** Reference implementation of a small policy as a ZK circuit attached to an MCP response; measured prover/verifier costs; formal capability model [[zk-mcp-proposal]] [[zk-mcp-status]]. Win: workshop paper + repo.
- **Bet 7 — Verified attacker-model benchmark for "sandbox + firewall" claims** *(recommended pick)*. The field has explicitly bottlenecked on evaluation soundness rather than defense ingenuity [[attacker-moves-second]] [[firewalls-all-you-need]]; every other bet needs *something like* this spec to make falsifiable claims. Mechanized attacker-and-environment model in Lean/Dafny/Rocq parameterizing trifecta + tool-call sequence + firewall placement; derived benchmark generator emitting adversarial test cases; replication of the Bhagwatkar two-firewall result against the generated cases. Build on AISI ControlArena + ACL framework + METR Time Horizon 1.1 as the empirical surface [[aisi-controlarena]]. **Differentiated from [[firewalls-all-you-need]]** because that paper stops at "propose a stronger benchmark"; Bet 7 specifies the mechanized attacker-model the benchmarks would falsify. Win: a benchmark whose claims are reviewable as proofs.

**Stop and decide.** Pick Bet 7. Alternates considered only if specific contingencies hold: (a) if framing room around Bhagwatkar et al. shrinks within 4–6 weeks of literature scanning, fall back to Bet 1 (mechanized IFC for MCP) — the only bet that produces both a deployable artifact and a soundness theorem; (b) if SHADE-Arena / BashBench access materializes inside DeepMind, flip to Bet 4 (control-eval-coupled monitor) to push past the Gemini 2.5 Pro AUC-0.87 ceiling [[shade-arena]] with a CoT-invariant hybrid.

---

## 5. Annotated bibliography

Source tiers: **I1** primary vendor doc / peer-reviewed industrial · **I2** vendor blog or lab tech report · **I3** third-party industry post · **A1** top-tier conference / venue · **A2** workshop / arXiv preprint.

### Tier I1 — primary vendor / peer-reviewed industrial

- **[[claude-code-sandbox]]** Claude Code sandboxing · Anthropic · 2025-10 · Anthropic Engineering blog · [link](https://www.anthropic.com/engineering/claude-code-sandboxing) · `I1`
  > Bubblewrap on Linux, Seatbelt on macOS, Windows Sandbox on Windows, with a unix-socket egress proxy. Reports 84% reduction in permission prompts and open-sources `sandbox-runtime`. The cleanest public statement of the vendor-deployed primitive.
- **[[openai-codex-sandbox]]** OpenAI Codex sandboxing docs + GPT-5.2-Codex addendum · OpenAI · 2025-12 · platform docs · [link](https://platform.openai.com/docs/codex/sandboxing) · `I1`
  > Confirms Seatbelt / bubblewrap / Windows Sandbox local stack; Codex Cloud runs in OpenAI-managed containers. Vendor confirmation of cross-lab convergence with Anthropic.
- **[[github-copilot-agent]]** Under the hood: security architecture of GitHub agentic workflows · GitHub Engineering · 2025-11 / 2026-04 · [link](https://github.blog/engineering/) · `I1`
  > End-to-end stack: container + Squid egress firewall + MCP gateway + LLM API proxy + per-PR logging. Explicitly documents that the firewall does *not* cover MCP servers or pre-configured setup steps — the rare public statement of a known gap.
- **[[devin-security]]** Devin Security page + Trust Center · Cognition · 2025 · [link](https://www.cognition.ai/security) · `I1`
  > Per-session ephemeral Linux sandbox destroyed at session end; default-deny egress allowlist. Anchors Pattern 1 on the agent-as-product side.
- **[[k8s-agent-sandbox]]** Kubernetes "Agent Sandbox" over gVisor + Kata · K8s SIGs / Google Cloud / Kata · 2025-11 · [link](https://kubernetes.io/blog/) · `I1`
  > GKE-scale primitive in the same trade-off space as Firecracker; 150–300 ms boot. The cloud-side instantiation of "microVM + egress" at K8s scope.
- **[[wassette]]** Microsoft Wassette · Microsoft · 2025-08+ · [link](https://github.com/microsoft/wassette) · `I1`
  > Deny-by-default WASI capabilities over Wasmtime for MCP tools. The convergent WASM-for-tool-sandbox primitive.
- **[[mcp-best-practices]]** MCP Security Best Practices · Anthropic / MCP working group · 2025 · [link](https://modelcontextprotocol.io/specification/draft/security) · `I1`
  > States explicitly that MCP "does not enforce security at the protocol level," delegating to implementers. Foundational for any MCP-policy bet.
- **[[firecracker-posture]]** Firecracker security posture · AWS Security Bulletin 2026-003 + microVM-2026 survey · AWS · 2026 · `I1`
  > No public hypervisor escape across trillions of monthly Lambda invocations; ~83K LOC Rust TCB; KVM as trust boundary; seccomp-jailed VMM as second line. Single 2026 advisory (CVE-2026-1386, jailer symlink) did not affect AWS-managed services.
- **[[echoleak]]** EchoLeak (CVE-2025-32711) · Aim Security + Microsoft MSRC · 2025-06 · CVSS 9.3 · [link](https://msrc.microsoft.com/) · `I1`
  > First publicly named zero-click PI exfiltration of a deployed agent (M365 Copilot), bypassing Microsoft's XPIA classifier and routing data via reference-style Markdown and a CSP-permitted Teams proxy. The canonical "sandbox is the wrong boundary" exhibit.
- **[[anthropic-pi-defenses]]** Prompt-injection defenses + Opus 4.5 browser extension · Anthropic · 2025-11 · [link](https://www.anthropic.com/research) · `I1`
  > Reports ~1% Best-of-N ASR with explicit text: "1% is meaningful risk; no browser agent is immune." Most candid published baseline.
- **[[openai-atlas]]** OpenAI Atlas / Agent System Card · OpenAI · 2025-07 / 2025-12 · `I1`
  > "Watch mode," explicit confirmations; preparedness lead: "prompt injection unlikely to ever be fully solved."
- **[[anthropic-strengthening]]** Strengthening Red Teams + SHADE-Arena scaffold + ~10M-feature dictionary monitor · Anthropic · 2025–2026 · `I1`
  > Industrial-grade control-eval scaffold; independently red-teamed by METR. Most concrete deployed control-eval substrate.
- **[[shade-arena]]** SHADE-Arena · Anthropic + collaborators · 2025–2026 · `I1+A2`
  > Best trusted monitor (Gemini 2.5 Pro) AUC 0.87 — Anthropic itself flags this as "likely prohibitively low for practical applications." CoT removal cripples sabotage success, a load-bearing empirical finding.
- **[[petri]]** Petri 2.0 · Anthropic Alignment · 2026-01-22; donated to Meridian Labs 2026-05 · [link](https://alignment.anthropic.com/) · `I1`
  > 181 seeds (70 new), auditor-target-judge triad, 12+ behavioral dimensions, eval-awareness mitigations via transcript-realism classifier. Open-sourcing rather than productizing lowers scoop-collision risk for Bet 4.
- **[[aisi-controlarena]]** AISI ControlArena + ACL framework + METR Time Horizon 1.1 · UK AISI / METR · 2025-09 / 2026-01 · [link](https://aisi.gov.uk/) · `I1`
  > Open-source control-eval library with main-task + side-task environments, ports AgentDojo; used at Anthropic / Google DeepMind / Redwood. 5-level AI Control Levels framework. METR 228-task suite, 31 tasks ≥8h. Empirical substrate for Bet 7.
- **[[gemini-agent-sandbox]]** Gemini 3 Pro FSF v3 + Agent Sandbox in Gemini Enterprise · Google · 2025–2026 · [link](https://deepmind.google/) · `I1`
  > Hardened code-execution environment + per-agent cryptographic identities mapped to authz. FSF v3 claims increased PI resistance; 12 evaluated agentic failure modes including sandbagging detection. The Google contribution to the deployed primitive stack.
- **[[deepmind-agi-safety]]** An Approach to Technical AGI Safety and Security · Google DeepMind · 2025-04 · 145 pp · `I1`
  > Two-line-defense framing (model-level + system-level). Maps directly onto Bet 7's "system-level" leverage.
- **[[deepmind-fsf]]** Frontier Safety Framework v3.0 · Google DeepMind · 2025-09 · `I1`
  > Autonomy / cyber / biosecurity / ML R&D Tracked Capability Levels. Internal frame for evaluating a DeepMind FM bet.
- **[[cedar-lean]]** Cedar mechanization · Disselkoen et al. (AWS) · 2024 · arXiv 2407.01688 + PLDI'24 · [link](https://arxiv.org/abs/2407.01688) · `I1`
  > Lean 4 model (1,673 LOC) + proofs (5,714 LOC); 7 theorems including validation soundness; production engine of AWS Verified Permissions; differential random testing against Rust production engine. The canonical "deployed + verified policy DSL" anchor.
- **[[agentcore-policy]]** Amazon Bedrock AgentCore Policy GA · AWS · 2026-03 · [link](https://aws.amazon.com/bedrock/agentcore/) · `I1`
  > GA 2026-03 across 13 AWS regions; Cedar engine intercepts every MCP-compatible tool call; NL→Cedar conversion supported. First GA agent-permissioning system on a formally verified DSL.
- **[[constitutional-classifiers]]** Constitutional Classifiers v1 + v++ · Sharma et al. (43 authors), Anthropic · 2025-01 (arXiv 2501.18837) + 2026-01 (arXiv 2601.04603) · `I1+A1`
  > v1: 86%→4.4% jailbreak ASR. v++ on production Claude traffic: 0.05% refusal rate at ~1% compute (40× cost reduction). Sets the utility bar any structural defense must beat.
- **[[llamafirewall]]** LlamaFirewall — PromptGuard-2 + AlignmentCheck + CodeShield · Meta · 2025 · arXiv 2505.03574 · `I1`
  > Open-source production firewall stack: 1.75% ASR on AgentDojo (-90% from 17.6% baseline); CodeShield 96%P / 79%R. Reproducible industrial baseline.
- **[[llamafirewall-prod]]** LlamaFirewall in production at Meta · InfoQ + Meta engineering · 2025 · `I1`
  > AlignmentCheck drops ASR 0.18 → 0.03 on Llama 4 Maverick; deployed at Meta scale.
- **[[llama-guard]]** Llama Guard 3 · Meta · 2024 · `I1`
  > 1B-INT4 mobile-CPU deployable (440 MB, ≤2.5 s TTFT, >30 tok/s on mobile CPU); 8B-int8 F1 0.936–0.939.
- **[[granite-guardian]]** Granite Guardian 4.1 · IBM Research · 2025 · `I1`
  > GuardBench AUC 0.871 / 0.854; 6 of top-10 GuardBench spots; layer-pruned 8B→5B 1.4× speedup with no accuracy loss.
- **[[shieldgemma]]** ShieldGemma · Google · 2024 · `I1`
  > 2B / 9B / 27B text + 4B vision. Tri-vendor convergence on small-classifier guards.
- **[[anthropic-nist-rfi]]** Anthropic NIST RFI response on agentic security · Anthropic · 2025 · `I1`
  > Model + harness + tools + environment framing; argues model-level defenses are insufficient. Aligns proposal framing.
- **[[anthropic-agentic-misalignment]]** Agentic misalignment + Opus 4.6 Sabotage Risk Report · Anthropic · 2025-06 / 2025-11 · `I1`
  > Blackmail / espionage emerged without prompting for harm. Anchors §2 T4 framing.
- **[[claude-code-cve]]** Claude Code CVE-2025-66479 · Anthropic + Snyk · 2025 · `I1`
  > `allowedDomains: []` was open-by-default; first public sandbox-runtime escape in Claude Code's own stack. Grounds the "sandbox primitive itself ships footguns" framing.
- **[[copilot-firewall-opacity]]** GitHub Copilot firewall management (Apr 2026) · GitHub · 2026-04 · `I1`
  > April 2026 added org-wide firewall management; per-PR transparency but no aggregate denial telemetry. The data-publication gap is itself research-relevant.
- **[[codex-cli-cve]]** OpenAI Codex CLI command injection (CVE-2025-61260, CVSS 9.8) · OpenAI · 2025 · `I2`
  > `.env` + `CODEX_HOME` redirection → silent MCP-driven exec. Patched v0.23.0. *(Vendor-disclosed; tiered I2 by source venue but vendor-attributed.)*

### Tier I2 — vendor blog / lab tech report

- **[[cursor-sandbox]]** Cursor agent sandboxing + self-hosted cloud agents + 2.5 changelog · Cursor · 2025-10 → 2026-01 · `I2`
  > Per-subprocess OS profiles; async subagents motivate multi-trust-domain formalism. Strong driver for Bet 3 (TLA+/P spec of planner-executor).
- **[[firecracker-stacks]]** Firecracker stacks in E2B / Vercel / Modal / Replit / Northflank explainers · vendor blogs · 2025 · `I2`
  > Convergent cloud-isolation primitive at 125–200 ms cold start; Vercel credential brokering. Cuts the "VMs are too slow" argument.
- **[[ai-firewalls]]** NeMo Guardrails (Colang DSL) / Lakera Guard / Palo Alto AI Runtime Security · vendor blogs · 2025 · `I1/I2`
  > Programmable AI-firewall layer. Operationally useful; defeated under adaptive attack per [[attacker-moves-second]].
- **[[redwood-control]]** Redwood AI Control — Greenblatt / Shlegeris + Ctrl-Z + BashBench · Redwood Research · 2024–2026 · `I2`
  > Untrusted/trusted monitor protocols; first agentic control evaluation. Origin of the control-evaluation framing.
- **[[rule-of-two]]** Lethal trifecta (Willison) + Meta Agents Rule of Two · Simon Willison + Meta · 2025-06 / 2025-10 (Bargury writeup 2025-11) · `I2/I3`
  > Structural framing now mainstream at frontier labs: cut a leg architecturally. Currently architectural; needs a verified DSL to be enforceable.
- **[[controlconf]]** ControlConf 2026 + UK AISI empirical-monitoring workstream · UK AISI / Redwood · 2026 · `I2`
  > Organized research agenda for T4; lists untrusted-monitor calibration as an open problem.
- **[[openhands]]** OpenHands SDK V1 + Security Analyzer · All Hands AI · 2025 · arXiv 2511.03690 + docs.openhands.dev · `I2`
  > Per-session docker + HIGH-risk human-review gate; 4-tier (LLM / Pattern / PolicyRail / Ensemble) × 4-level risk × ConfirmRisky policies; 72% SWE-Bench Verified. Pluggable seam for a verified policy DSL.
- **[[curxecute]]** CurXecute / CVE-2025-54135 + Cursor Mermaid exfil / CVE-2025-54132 · Check Point + Pillar · 2025 · `I2/I3`
  > Slack→MCP→`~/.cursor/mcp.json` write triggers exec even on user-rejection; Mermaid `<img>` rendered → image fetch → exfil. Concrete failure modes of "trusted config" assumptions.
- **[[mcpoison]]** MCPoison / CVE-2025-54136 (Check Point) + Rules File Backdoor (Pillar) · 2025 · `I2/I3`
  > Adversarial-config supply-chain attacks on Cursor and Copilot. Anchors §2 supply-chain framing.
- **[[openshell]]** NVIDIA OpenShell + WASM sandboxing arguments · NVIDIA · 2025 · `I2`
  > YAML-to-bubblewrap+seccomp+Landlock+eBPF compiler; positions WASM between containers and regex sanitizers. The compilation target for Bet 5.

### Tier I3 — third-party industry post

- **[[reco-cursor-ec2]]** Hijacking Cursor → EC2 takeover · Reco · 2025 · `I3`
  > Prompt injection → approved shell built-ins → AWS metadata pivot. Concrete demonstration that "approved" channels are the exfil surface.
- **[[idesaster]]** "IDEsaster" — 30+ CVEs across AI IDEs · third-party security researchers · 2025 · `I3`
  > Three reusable attack patterns across AI IDEs: file-op exfil, settings-manipulation RCE, workspace-config exploit.
- **[[sandbox-latency]]** Sandbox cold-start latency table · vendor benchmarks + arXiv · 2025–2026 · `I3+A2`
  > Wasmtime µs / Daytona 27–90 ms / E2B 150 ms / Modal sub-s / Kata 150–300 ms / gVisor near-native CPU with 10–40% syscall and 30–80% FS overhead. Cross-stack head-to-head numbers.
- **[[zk-mcp-status]]** ZK-MCP deployment status · Gopher Security / Security Boulevard · 2026-02 · `I3`
  > Concept-only marketing; no public deployments, no benchmarks, no customers as of 2026-05-12. zkML/zkVM baselines orders of magnitude over MCP latency budgets.
- **[[runc-leaky-vessels]]** runc CVE-2024-21626 "Leaky Vessels" · Snyk Labs + Red Hat + NVD · 2024 + 2025 follow-ups · `I3`
  > CVSS 8.6 container→host FS escape via leaked cgroup fd; affected runc 1.0–1.1.11 (3+ years); siblings in BuildKit; two 2025 follow-ups. Container-vs-microVM trade-off made concrete.

### Tier A1 — top-tier conference / venue

- **[[camel]]** CaMeL — Defeating Prompt Injections by Design · Debenedetti et al., Google DeepMind · 2025-03 · arXiv 2503.18813 · [link](https://arxiv.org/abs/2503.18813) · `A1`
  > Privileged + Quarantined LLMs; capability-tagged DSL; deterministic interpreter; 77% AgentDojo success with provable security vs 84% undefended.
- **[[camel-no-theorem]]** CaMeL has no mechanized noninterference theorem · Debenedetti et al. v2 + Willison annotated walkthrough · 2025-06 · `A1`
  > CaMeL's "provable security" is architectural (CFI + access control + IFC enforced structurally by a deterministic interpreter), not a Lean/Coq/TLA+ proof. The exact wedge for Bets 1 and 3.
- **[[fides]]** FIDES — Dynamic information-flow control for agents · Costa / Köpf et al., Microsoft Research · 2025-05 · arXiv 2505.23643 · `A1`
  > Dynamic confidentiality + integrity labels; selective label-hiding; formal expressiveness analysis. 0 successful policy-violating injections vs 20–152 baseline; +16–24% utility vs Basic★ on reasoning models; IFC overhead negligible when policies off.
- **[[design-patterns]]** Design Patterns for Securing LLM Agents · Beurer-Kellner et al. · 2025-06 · arXiv 2506.08837 · `A1/A2`
  > Six provable-resistance patterns: Action-Selector, Plan-then-Execute, LLM Map-Reduce, Dual LLM, Code-then-Execute, Context-Minimization.
- **[[attacker-moves-second]]** The Attacker Moves Second · 14 authors across Google / OpenAI / Anthropic / DeepMind · 2025 · arXiv 2510.09023 · `A1`
  > 12 published defenses broken at >90% adaptive ASR. The empirical anchor for "PI is structural, not trainable away."
- **[[wave]]** WaVe — Verified WASI runtime · Johnson et al. (UCSD) · 2023 · IEEE S&P'23 Distinguished Paper + Flux PLDI'23 · `A1`
  > Verified-in-Prusti WASI runtime; memory + FS + network isolation mechanized; ~0% annotation overhead under Flux; performance competitive with Wasmtime.
- **[[hotos-contextual]]** Contextual Agent Security · Tsai & Bagdasarian (Google) · HotOS '25 · `A1`
  > Calls for verified domain-specific policy DSLs + dynamic prediction + conformance verification. The frontier position paper.
- **[[agentdojo]]** AgentDojo benchmark · arXiv 2406.13352 · NeurIPS 2024 · `A1`
  > 97 tasks + 629 attacker cases. The de facto evaluation for any new structural defense.
- **[[firewalls-all-you-need]]** Are Firewalls All You Need? · Bhagwatkar et al. (DeepMind-affiliated) · arXiv 2510.05244 · `A1`
  > Two-firewall design hits 0% ASR on 4 leading benchmarks while arguing the benchmarks are flawed; proposes 3-stage cascading adaptive attack as a stronger eval. Reframes Q5: the field is bottlenecked on evaluation, not defenses.

### Tier A2 — workshop / arXiv preprint

- **[[systems-foundations]]** Systems Security Foundations for Agentic Computing · eprint 2025/2173 + arXiv 2512.01295 · 2025-12 · `A2`
  > 11 real-world case studies; identifies deterministic mediators as the FM load-bearing primitive; explicit "cannot prove an LLM enforces a policy."
- **[[agentspec]]** AgentSpec — Trigger/Predicate/Enforcement DSL · Wang / Poskitt / Sun · 2025-03 · arXiv 2503.18666 · `A2`
  > >90% unsafe-action prevention at millisecond overhead; LLM-generated rule synthesis. Closest prototype to Bet 2.
- **[[zk-mcp-proposal]]** ZK proofs for verifiable MCP tool execution + Formal Analysis & Supply Chain for Agentic Skills · arXiv 2603.00195 + Security Boulevard · 2026 · `A2+I3`
  > Fiat-Shamir attestations at MCP boundary; companion paper identifies the missing formal capability model. Foundation for Bet 6.

---

*Session: 5 iterations · 63 sources · ~80% industrial · effort=high · STOP_LOOP at iter 5 (Critical=0, High=0; residuals are polish).*
