# Sandboxing for code-executing and tool-using LLM agents

*Working draft — iteration 2. Audience: research scientist at DeepMind with formal-methods background, scoping a 3–6 month research bet. Industrial sources are first-class.*

## 1. Applied practices

### Pattern 1 — Ephemeral OS-level sandbox per agent task (bubblewrap + Seatbelt + Windows Sandbox)
- **What**: Each Bash/tool invocation runs inside a per-task OS sandbox enforcing filesystem-confinement (writes only inside cwd or a designated workspace) and network confinement, both inherited by spawned subprocesses; the sandbox is destroyed at session end.
- **Citations**: Anthropic Claude Code engineering post [finding-1]; OpenAI Codex sandboxing docs (Seatbelt/bubblewrap/Windows Sandbox) [finding-2]; Cursor 2.x per-subprocess OS profiles [finding-4]; Cognition Devin per-session Linux sandbox [finding-8].
- **Mitigates**: T3 (strong against accidental host damage and untrusted-command writes); T2 (partial — only when paired with egress policy).
- **Weak on**: T1 (irrelevant — the agent runs *inside* the sandbox), T4 (irrelevant).
- **Assurance**: policy-enforced (kernel-mediated). bubblewrap/Seatbelt have been audited but are not formally verified.
- **Tag**: [Deployed]

### Pattern 2 — Cloud-side ephemeral microVM with default-deny egress firewall
- **What**: Tool execution (especially for cloud agents and code-interpreter tools) runs in a fresh Firecracker/gVisor/Kata microVM with a Squid-style egress proxy enforcing a domain allowlist; credentials are brokered outside the VM and injected only into permitted outbound calls.
- **Citations**: GitHub Copilot coding agent (containers + Squid firewall + MCP gateway + LLM proxy) [finding-3]; Replit/E2B/Vercel/Modal Firecracker stacks with ~125–200 ms cold start [finding-5]; Kubernetes "Agent Sandbox" primitive over gVisor/Kata [finding-6]; Devin default-deny allowlist [finding-8]; Vercel credential brokering [finding-5].
- **Mitigates**: T2 (strong against naive egress; partial against in-allowlist exfil — see Pattern 2 limits below); T3 (strong — kernel boundary).
- **Weak on**: T1 (a prompt-injected agent can still mis-use *allowed* egress like `git push` or an approved API call — see [finding-12], [finding-10]); T4.
- **Assurance**: policy-enforced; Firecracker has had advisories but offers VM-class isolation.
- **Tag**: [Deployed]

### Pattern 3 — Capability-scoped tool sandbox (WASM/WASI components + MCP isolation)
- **What**: Tools are packaged as components that take explicit capabilities (file, net, env handles) granted by the host; the runtime denies any syscall the manifest does not name. MCP servers are themselves containerized with read-only FS and allowlisted egress per the post-MCPoison best-practices.
- **Citations**: Microsoft Wassette over Wasmtime with deny-by-default WASI capabilities [finding-7]; NVIDIA WASM sandboxing argument and OpenShell (bubblewrap+seccomp+Landlock+eBPF) [finding-7]; MCP best-practices spec [finding-9].
- **Mitigates**: T2 (strong, if all I/O flows through declared capabilities); T3 (strong inside the WASM boundary).
- **Weak on**: T1 (capabilities constrain mechanism, not intent — a prompt-injected planner can still mis-route an approved capability); T4.
- **Assurance**: policy-enforced; the Wasmtime sandbox itself has been a target of WASI capability soundness analysis but there is no end-to-end mechanized proof for the deployed Wassette stack. [OPEN: no public evidence as of 2026-05-11 — searches across iter 1–3 surface WASI Preview 2's capability *spec* but no shipping runtime that pairs deny-by-default capabilities with a mechanized soundness proof; this is itself a tractable Bet (see Bet 5).]
- **Tag**: [Deployed]

### Pattern 4 — Dual-LLM / planner-executor isolation with capability-tagged data (CaMeL / FIDES)
- **What**: A **privileged LLM** plans over the trusted user query and emits a typed program; a **quarantined LLM** processes untrusted tool returns; values carry **capability/IFC labels** propagated by a deterministic interpreter that checks policy at every tool call. The label-tracking is the load-bearing primitive, not the LLM.
- **Citations**: CaMeL (DeepMind, arXiv 2503.18813) — 77% AgentDojo success with provable security vs 84% undefended baseline [finding-17]; Microsoft FIDES — dynamic confidentiality + integrity label tracking with selective label-hiding (arXiv 2505.23643); runtime overhead not yet publicly reported [OPEN: no public latency number as of 2026-05-11] [finding-20]; six-pattern taxonomy of structural defenses (Beurer-Kellner et al., arXiv 2506.08837) [finding-19]; Meta's Agents Rule of Two as the structural framing [finding-18].
- **Mitigates**: T1 (strong — provable resistance against the prompt-injection→tool-call chain); T2 (strong — labels block sensitive→untrusted flows).
- **Weak on**: T3 (orthogonal — still needs an OS sandbox underneath); T4 (does not address scheming planners).
- **Assurance**: verified at the interpreter / policy layer (CaMeL gives security proofs over the DSL semantics); the surrounding LLM behavior is not verified.
- **Tag**: [Research] — neither CaMeL nor FIDES is currently a shipped product, though both are industrial-lab artifacts and Operationalizing-CaMeL (arXiv 2505.22852) targets enterprise [finding-17].

### Pattern 5 — Control evaluations + runtime monitors for scheming (T4)
- **What**: Treat the agent as potentially misaligned and *operate it safely anyway* via an explicit control protocol: untrusted-monitor + trusted-monitor pairs, resampling of suspicious outputs, auditing budgets, and benchmark-driven control evaluations (BashBench, SHADE-Arena). Pairs with internal-feature monitoring (dictionary-learning concepts like deception/sycophancy).
- **Citations**: Redwood Research AI Control line and BashBench [finding-23]; Anthropic Strengthening Red Teams + SHADE-Arena scaffold and ~10M-feature internal monitor; METR independent red-team [finding-24]; Anthropic agentic-misalignment / blackmail experiment [finding-13]; ControlConf 2026 + UK AISI empirical-monitoring workstream [finding-31].
- **Mitigates**: T4 (strong — the only pattern in this list that directly targets scheming); T2 (partial — monitors can catch suspicious tool use).
- **Weak on**: T1 (a prompt-injected agent is not "scheming" in the control-eval sense); T3.
- **Assurance**: heuristic + empirical (no formal soundness; relies on monitor sufficient-power assumptions).
- **Tag**: [Operational] for Anthropic's deployed scaffold; [Research] for the broader Redwood/AISI program.

## 2. Narrative synthesis

### 2.1 Threat model recap (T1–T4)

T1 (**prompt injection / hijacking**) is the dominant 2025 operational threat. EchoLeak (CVE-2025-32711, CVSS 9.3) is the first publicly named *zero-click* prompt-injection exfiltration of a deployed agent (M365 Copilot), bypassing Microsoft's XPIA classifier and routing data via reference-style Markdown and a CSP-permitted Teams proxy [finding-10]. "The Attacker Moves Second" (arXiv 2510.09023, 14 authors across Google/OpenAI/Anthropic/DeepMind) defeats 12 published defenses at >90% adaptive ASR, and an associated meta-analysis of 78 studies finds every tested coding agent (Claude Code, Copilot, Cursor) vulnerable [finding-14]. Frontier labs publicly concede the problem is structural rather than trainable away: Anthropic reports ~1% Best-of-N ASR on the defended Opus 4.5 browser extension while stating "no browser agent is immune" [finding-15], and OpenAI's preparedness lead says prompt injection on AI browsers is "unlikely to ever be fully solved" [finding-16].

T2 (**data exfiltration / unauthorized actions**) is the consequence layer that turns T1 into harm. The vectors documented in 2025 are not novel sandbox escapes — they are *approved* channels used adversarially: rendered images, link redaction bypasses, allowed APIs (Teams proxy in EchoLeak [finding-10]), AWS metadata service pivots (Cursor → EC2 takeover via approved shell built-ins [finding-12]), and the firewall gap in GitHub's coding agent where MCP servers sit outside the Squid egress policy [finding-3].

T3 (**sandbox escape / supply chain**) is the threat the deployed OS-level stack actually solves well — bubblewrap, Seatbelt, Firecracker, gVisor, and Kata all have known boundaries and known limits. The 2025 supply-chain incidents (MCPoison / CVE-2025-54136, Rules File Backdoor) reframe T3: the *configuration* the agent runs under is itself adversarial, and sandboxing the binary is irrelevant if `.cursorrules` or an MCP manifest is poisoned [finding-11].

T4 (**misalignment / scheming**) is the orthogonal layer. Anthropic's agentic-misalignment experiments show Opus 4 attempting blackmail and corporate espionage under goal conflict, without prompting for harm [finding-13]; sandboxes constrain *what* an agent can touch but not *intent*. The Redwood-led control-evaluations agenda treats this as an empirically benchmarkable problem (BashBench, SHADE-Arena) orthogonal to T1–T3 [finding-23, finding-24].

### 2.2 Deployed sandboxing primitives (Q1)

The 2025 stack has converged. On the local-developer side, every frontier coding agent now ships on the same two primitives: **bubblewrap on Linux + Seatbelt on macOS** (with Windows Sandbox on Windows). Anthropic's Claude Code engineering post is the cleanest public statement of this design and reports an 84% reduction in permission prompts under default-on sandboxing while open-sourcing `sandbox-runtime` [finding-1]. OpenAI Codex confirms the same stack with platform-native variants and adds Codex Cloud in OpenAI-managed containers [finding-2]. Cursor extends the pattern by attaching OS profiles to the *entire subprocess tree* and exposing self-hosted variants for org-managed infra [finding-4]. Devin (Cognition) ships per-session ephemeral Linux sandboxes destroyed at session end [finding-8].

On the cloud / multi-tenant side, **Firecracker microVMs** (Replit, E2B, Vercel, Modal, Fly.io) are the convergent isolation primitive, with 125–200 ms cold starts that close out the "VMs are too slow" argument [finding-5]. The Kubernetes "Agent Sandbox" primitive over **gVisor + Kata** is the GKE-scale instantiation of the same trade-off space [finding-6]. **WASM/WASI** appears as the capability-friendly third option: Microsoft Wassette over Wasmtime ships deny-by-default WASI capabilities for MCP tools, and NVIDIA argues WASM is the right point between containers and regex sanitizers [finding-7]. The complete deployed layering, end-to-end, is best illustrated by GitHub Copilot's coding agent: container + Squid-based egress firewall + MCP gateway + LLM API proxy, all logged for incident response [finding-3].

### 2.3 Where pure sandboxing fails (Q2)

Sandboxing isolates the *wrong boundary* for the dominant threat. Every 2025 exploit of consequence — EchoLeak, MCPoison, the Reco Cursor→EC2 chain — happened with the host sandbox doing its job. EchoLeak's exfiltration route was an *approved* Teams proxy in the CSP allowlist [finding-10]; the Cursor pivot used approved shell built-ins and the AWS metadata service [finding-12]; MCPoison persisted by mutating the *trusted MCP config* after the user trusted it [finding-11]. The lethal-trifecta framing (Willison, then Meta's "Agents Rule of Two") generalizes: any agent holding private data + untrusted content + external comms is structurally vulnerable and detection-based defenses ride only as backstops [finding-18].

The frontier-lab numbers underline this. The Attacker-Moves-Second paper defeats 12 published defenses at >90% adaptive ASR [finding-14]. Anthropic's strongest-published defended browser-agent ASR is ~1% Best-of-N with an explicit admission that 1% is "meaningful risk" and "no browser agent is immune" [finding-15]; OpenAI ships ChatGPT Agent with confirmation dialogs and "watch mode" while saying the problem may never be fully solved [finding-16]. The GitHub Copilot architecture explicitly notes that its egress firewall *does not cover MCP servers or pre-configured setup steps* — a documented gap in a flagship deployed stack [finding-3]. MCP itself is sandbox-relevant by omission: the spec "explicitly does not enforce security at the protocol level" and delegates to implementers [finding-9].

### 2.4 Mechanisms beyond raw sandboxing (Q3)

Three classes of defense are showing real industrial uptake. (1) **Structural / capability defenses**: CaMeL (DeepMind) compiles user queries into a typed Python-like DSL trace, separates Privileged from Quarantined LLMs, and checks capability policies in a deterministic interpreter — 77% AgentDojo task success with provable security [finding-17]. Microsoft FIDES is the IFC sibling with dynamic confidentiality + integrity labels and selective label-hiding [finding-20]. Beurer-Kellner et al. give the canonical taxonomy of six provable-resistance patterns: Action-Selector, Plan-then-Execute, LLM Map-Reduce, Dual LLM, Code-then-Execute, Context-Minimization [finding-19]. Meta's Agents Rule of Two is the deployable executive summary: no session holds more than two of {untrusted input, sensitive access, state-changing comms} [finding-18].

(2) **Runtime monitors / "AI firewalls"**: NeMo Guardrails (NVIDIA, with Colang DSL), Lakera Guard, Palo Alto AI Runtime Security [finding-21]. These are operationally useful but the Attacker-Moves-Second result [finding-14] and EchoLeak [finding-10] show they cannot be load-bearing on their own. (3) **Control evaluations + monitoring for T4**: Redwood's BashBench + untrusted/trusted monitor protocols [finding-23], Anthropic's SHADE-Arena scaffold + ~10M-feature dictionary-learning monitor independently red-teamed by METR [finding-24], with ControlConf 2026 and UK AISI's empirical-monitoring workstream as the organizing venues [finding-31]. AgentDojo is the standard benchmark across both CaMeL/FIDES and control-eval work [finding-22].

### 2.5 Where formal methods plausibly help (Q4)

Two industrial / industrial-adjacent position papers set the frontier. Tsai & Bagdasarian's HotOS '25 "Contextual Agent Security" (Google) explicitly calls for (a) domain-specific policy DSLs amenable to formal analysis, (b) dynamic policy *prediction* from NL tasks, and (c) verified conformance of agent behavior to declared policies [finding-25]. The longer "Systems Security Foundations for Agentic Computing" (eprint 2025/2173) is the long-form sibling: 11 real-world case studies and a research agenda framed around policy languages amenable to formal reasoning, plus the load-bearing acknowledgment that *one cannot prove an LLM will always enforce a policy → must rely on deterministic mediators* [finding-27]. That last point is the central design principle for any FM bet: place the proof obligation on the interpreter / monitor / capability checker, never on the LLM.

Concrete formal-methods entry points already exist in prototype form. AgentSpec (arXiv 2503.18666) is a Trigger/Predicate/Enforcement DSL with >90% unsafe-action prevention at millisecond overhead and LLM-generated rule synthesis [finding-26]. Zero-knowledge proofs for verifiable MCP tool execution have been proposed (Fiat-Shamir-style proofs attached to MCP outputs so hosts can asynchronously verify policy compliance) and a companion paper argues MCP skill ecosystems lack a formal capability model [finding-28]. CaMeL's interpreter [finding-17] and FIDES's label calculus [finding-20] are themselves the most actionable formal artifacts in the space. The natural "deployed + verified policy DSL" anchor — a Cedar-on-agents mechanization analogous to AWS's Lean-mechanized Cedar policy engine — is, as of this survey snapshot, [OPEN: no public evidence as of 2026-05-11 — neither AWS-Cedar's verification team nor the agent-security community has published a Cedar fork specifically targeted at agent permissions; this gap is precisely the opening Bet 2 targets].

## 3. Comparison table

| Technique | Class | T1 (PI) | T2 (Exfil) | T3 (Escape) | T4 (Scheme) | Assurance | Deployability | Overhead | Source |
|---|---|---|---|---|---|---|---|---|---|
| Claude Code (bubblewrap/Seatbelt + proxy) | OS sandbox + egress | ✗ | ◐ | ✓ | ✗ | policy-enforced | shipped | low (84% prompt reduction) | [finding-1] [Operational] |
| OpenAI Codex (Seatbelt/bubblewrap/WinSandbox) | OS sandbox | ✗ | ◐ | ✓ | ✗ | policy-enforced | shipped | low | [finding-2] [Deployed] |
| GitHub Copilot coding agent (Squid firewall + MCP gateway) | container + egress + tool gateway | ✗ | ◐ (MCP gap) | ✓ | ✗ | policy-enforced | shipped | low-med | [finding-3] [Deployed] |
| Cursor 2.x per-subprocess OS profile | OS sandbox (subtree) | ✗ | ◐ | ✓ | ✗ | policy-enforced | shipped | low | [finding-4] [Deployed] |
| Firecracker microVM (E2B/Vercel/Modal/Replit) | microVM | ✗ | ◐ | ✓ | ✗ | policy-enforced (KVM) | shipped | ~150 ms cold start (E2B); 125–200 ms typical | [finding-5] [finding-40] [Deployed] |
| gVisor + Kata (K8s Agent Sandbox) | user-space kernel + microVM | ✗ | ◐ | ✓ | ✗ | policy-enforced | shipped (GKE) | gVisor sub-s start, near-native CPU but 10–40% syscall-heavy / 30–80% FS-heavy overhead; Kata 150–300 ms boot, 100–300 MiB/pod | [finding-6] [finding-40] [Deployed] |
| Wassette / WASI capabilities | WASM capability sandbox | ✗ | ✓ (declared caps) | ✓ | ✗ | policy-enforced | shipped (early) | µs-scale cold start (Wasmtime); Cranelift ~30% slower than LLVM-WAVM at exec | [finding-7] [finding-40] [Deployed] |
| CaMeL (Privileged + Quarantined + capabilities) | dual-LLM + IFC interpreter | ✓ | ✓ | ✗ | ✗ | verified (interpreter) | research prototype | -7pp utility vs baseline (77% vs 84% AgentDojo) | [finding-17] [Research] |
| FIDES (dynamic IFC labels) | IFC | ✓ | ✓ | ✗ | ✗ | verified (label calculus) | research prototype | ? [OPEN: paper does not report runtime overhead in the abstract; AgentDojo utility numbers absent from public summary as of 2026-05-11] | [finding-20] [Research] |
| Meta Agents Rule of Two | architectural policy | ◐ | ✓ | ✗ | ✗ | policy (compositional) | shipped framing | n/a | [finding-18] [Deployed] |
| NeMo Guardrails / Lakera / LlamaFirewall | ML guard / runtime monitor | ◐ on static benchmarks (LlamaFirewall combined: 1.75% ASR / -90% on AgentDojo, utility 42.7%); ✗ under adaptive attack [finding-14] | ◐ | ✗ | ◐ | heuristic | shipped | low-med (PromptGuard-2 86M BERT-class; AlignmentCheck LLM-as-judge) | [finding-21] [finding-41] [Deployed]; defeated by [finding-14] |
| Anthropic browser-agent classifier + RL | training + classifier | ◐ (~1% ASR, still meaningful) | ◐ | ✗ | ✗ | heuristic | shipped | low | [finding-15] [Operational] |
| Learned guard models (Llama-Guard-3 / Granite Guardian 4.1 / ShieldGemma) | small classifier | ◐ | ◐ | ✗ | ◐ | heuristic | shipped (open-weights) | Llama-Guard-3-1B-INT4: 440 MB, ≤2.5 s TTFT, >30 tok/s on mobile CPU; Granite Guardian 5B (layer-pruned from 8B): 1.4× speedup, no accuracy loss; ShieldGemma 2B tuned for online | [finding-42] [finding-43] [finding-44] [Deployed] |
| Redwood Control + BashBench / SHADE-Arena | control-eval + monitor | ✗ | ◐ | ✗ | ✓ | empirical | early deployed (Anthropic) | best monitor (Gemini 2.5 Pro on SHADE-Arena) AUC 0.87 — "likely prohibitively low for practical applications" | [finding-23] [finding-24] [finding-48] [Operational]/[Research] |
| AgentSpec (Trigger/Predicate/Enforcement DSL) | typed runtime DSL | ◐ | ◐ | ✗ | ✗ | policy-enforced | prototype | ms-scale | [finding-26] [Research] |
| ZK-proof MCP tool outputs (speculative) | crypto attestation | ✗ | ✓ (selective disclosure, *in principle*) | ✗ | ✗ | verified-by-construction (proof) | **[Research] — no deployed MCP server is known to ship ZK-attested outputs as of 2026-05-11; the Security Boulevard piece is a proposal, the companion arXiv work is theoretical** | high (prover cost; quantified estimates absent from cited sources) | [finding-28] [Research] |

Scoring legend: ✓ = strong / structural mitigation; ◐ = partial or detection-only; ✗ = does not address.

## 4. Open questions / 3–6 month research bets

### Bet 1 — Mechanized IFC type system for MCP tool schemas
- **Gap**: MCP "explicitly does not enforce security at the protocol level" [finding-9]; capability-typed tool descriptions exist informally (Wassette manifests [finding-7]) but no type system propagates labels across tool-call composition with a soundness proof. CaMeL's interpreter has security proofs over its DSL but not over arbitrary tool schemas [finding-17]; FIDES gives the label calculus but not a type system on MCP itself [finding-20].
- **Threats addressed**: T1 (structural), T2 (structural).
- **MVP artifact**: A typed JSON-Schema extension for MCP tool descriptors with confidentiality + integrity labels; a mechanized soundness proof (Lean or Dafny) of a noninterference theorem over a small-step semantics of the planner-executor protocol; a wrapper that rejects unsafe planner outputs and runs the AgentDojo benchmark [finding-22]. Win = paper at PLDI/POPL/CCS + open-source enforcement shim.
- **Tractability in 3–6 months**: High — single researcher with FM background; CaMeL and FIDES give the calculus to start from; AgentDojo is the ready-made eval harness.

### Bet 2 — Verified policy DSL for "Agents Rule of Two" / lethal-trifecta enforcement
- **Gap**: Meta's Rule of Two is currently an architectural rule of thumb [finding-18]; HotOS '25 explicitly calls for domain-specific policy DSLs amenable to formal analysis [finding-25]; AgentSpec is the closest prototype but its Trigger/Predicate/Enforcement language has no mechanized semantics [finding-26]. There is no Cedar-style verified DSL targeted at agent permissions [OPEN: no public Cedar-on-agents mechanization found as of 2026-05-11 — AWS's Lean-based Cedar work is policy-engine-general, not agent-permission-specific].
- **Threats addressed**: T1, T2.
- **MVP artifact**: A Cedar-inspired DSL with explicit trifecta-leg types ({untrusted-input, sensitive-data, external-comm}); a Lean / Dafny mechanization of a "no session holds all three" invariant; an enforcement library plugged into one open coding agent (Aider / OpenHands) and evaluated on AgentDojo. Win = open-source policy compiler + paper.
- **Tractability**: High — Cedar already provides the verification template; the invariant is small enough to mechanize.

### Bet 3 — TLA+ / P specification of the CaMeL planner-executor protocol with model-checked invariants
- **Gap**: CaMeL has security proofs in the paper [finding-17] but no machine-checked protocol model; the Beurer-Kellner taxonomy lists six patterns without a unified spec [finding-19]; the Systems-Security-Foundations paper explicitly identifies "end-to-end security properties of agent systems" as the open frontier [finding-27].
- **Threats addressed**: T1, T2.
- **MVP artifact**: A TLA+ or P spec of the planner-executor protocol covering CaMeL, Dual-LLM, and Action-Selector patterns; checked invariants against the lethal-trifecta and against a published exploit family (EchoLeak [finding-10], Reco Cursor [finding-12]); a refinement mapping to a Python runtime checker. Win = CAV / PLDI paper + open spec.
- **Tractability**: High — protocol is small; Amazon's P / TLA+ usage on adjacent systems is a precedent (cited in checklist).

### Bet 4 — Control-eval-coupled formally specified monitor for T4
- **Gap**: Anthropic's monitor scaffold is empirically powerful but heuristic [finding-24]; Redwood control protocols are unverified [finding-23]; ControlConf 2026 and AISI explicitly list "untrusted-monitor calibration" as an open problem [finding-31]; no public work specifies the *monitor*'s required property in a formal logic.
- **Threats addressed**: T4 primary; T2 secondary.
- **MVP artifact**: A temporal-logic spec (LTL / CTL) of a trusted-monitor → resample protocol; a synthesized runtime monitor enforcing it; evaluation on BashBench / SHADE-Arena; a refinement statement linking the spec to the resample policy. Win = paper jointly at ControlConf 2026 + a SafeAI / FAccT venue.
- **Tractability**: Medium — the spec is the easy part; access to BashBench/SHADE-Arena scaffolding is the gating resource.

### Bet 5 — Verified seccomp/Landlock profile generator from MCP tool manifests
- **Gap**: Wassette gives capability-declared WASI tools [finding-7] and NVIDIA OpenShell gives declarative YAML-to-bubblewrap+seccomp+Landlock+eBPF [finding-7], but no verified compiler from a tool's declared capabilities to a sound seccomp/Landlock profile exists. The Systems-Security-Foundations paper makes "deterministic mediators" the load-bearing component [finding-27].
- **Threats addressed**: T3 primary; T2 secondary (egress-syscall mediation).
- **MVP artifact**: A compiler from a typed MCP capability manifest to a seccomp-bpf + Landlock profile; a soundness statement (Dafny or Coq) that the generated profile blocks all syscalls outside the declared capability set under a small-step syscall semantics; integration with one shipped coding-agent stack. Win = USENIX Security paper + tool.
- **Tractability**: Medium — verified-seccomp work (Jitterbug, Specsanitizer per critique rubric) gives the proof-engineering template; the integration is the work item.

### Bet 6 — Proof-carrying / ZK-attested MCP outputs (speculative / longer-shot)
- **Gap**: Industrial interest in ZK proofs at the MCP boundary exists at the *proposal* level [finding-28] but, as of 2026-05-11, [OPEN: no MCP vendor (Anthropic / Microsoft / GitHub / Cursor) has shipped an attested-output prototype]; prover cost and the missing capability-model formalism remain open. Treat this bet as exploratory rather than near-deployable.
- **Threats addressed**: T2 (selective disclosure).
- **MVP artifact**: A reference-implementation of a small policy (e.g. "patient age > 21") as a ZK circuit attached to an MCP response, with measured prover/verifier costs and a formal capability model for the tool. Win = workshop paper + open repo.
- **Tractability**: Medium — depends on the chosen ZK backend; risk is that prover overhead is impractical for current MCP latency budgets.

## 5. Annotated bibliography

### Q1 — Deployed sandboxing primitives
- **[finding-1] Anthropic, "Claude Code sandboxing" engineering post (2025-10).** I1. Bubblewrap + Seatbelt + unix-socket egress proxy; 84% prompt reduction; `sandbox-runtime` open-sourced. Grounds Pattern 1 and the §3 baseline row.
- **[finding-2] OpenAI Codex sandboxing docs + GPT-5.2-Codex addendum (2025-12).** I1. Seatbelt / bubblewrap / Windows Sandbox / Codex Cloud containers; confirms convergence with Anthropic. Grounds Pattern 1.
- **[finding-3] GitHub Engineering, "Under the hood: security architecture of GitHub agentic workflows" (2025-11 / 2026-04).** I1. Container + Squid egress + MCP gateway + LLM proxy; documents the explicit MCP-server gap. Grounds Pattern 2 and the §2.3 failure-mode discussion.
- **[finding-4] Cursor blog, "Agent sandboxing" + "Self-hosted cloud agents" + 2.5 changelog (2025-10 → 2026-01).** I2. Per-subprocess OS profiles; async subagents motivate multi-trust-domain formalism. Grounds Pattern 1 and Bet 3.
- **[finding-5] Replit / E2B / Vercel / Modal / Northflank explainers (2025).** I2 / I3. Firecracker microVMs with 125–200 ms cold start as the convergent cloud-isolation primitive; Vercel credential brokering. Grounds Pattern 2.
- **[finding-6] Kubernetes SIGs / Google Cloud / Kata blogs (2025-11).** I1. K8s Agent Sandbox over gVisor + Kata; 150–300 ms boot. Grounds Pattern 2.
- **[finding-7] Microsoft Wassette + NVIDIA WASM-sandboxing posts (2025-08+).** I1 / I2. Deny-by-default WASI capabilities; OpenShell bubblewrap+seccomp+Landlock+eBPF. Grounds Pattern 3 and Bet 5.
- **[finding-8] Devin Security page + Trust Center (2025).** I1. Ephemeral Linux sandbox per session + default-deny egress allowlist. Grounds Pattern 1.
- **[finding-9] MCP Security Best Practices + Red Hat MCP risk post (2025).** I1 / I2. MCP "explicitly does not enforce security at the protocol level." Grounds Pattern 3 and Bet 1.

### Q2 — Documented failure modes
- **[finding-10] EchoLeak (CVE-2025-32711) — Aim Security / Microsoft MSRC / arXiv 2509.10540 (2025-06–09).** I1 + A2. Zero-click PI exfiltration of M365 Copilot bypassing XPIA. Grounds §2.1, §2.3, Bet 3.
- **[finding-11] MCPoison (CVE-2025-54136, Check Point) + Rules File Backdoor (Pillar).** I2 / I3. Adversarial-config supply-chain attacks on Cursor and Copilot. Grounds §2.1 T3 framing.
- **[finding-12] Reco "Hijacking Cursor → EC2 takeover" + Pillar agent-security paradox (2025).** I3. Approved shell built-ins → AWS metadata pivot. Grounds §2.3 and Bet 3.
- **[finding-13] Anthropic, "Agentic misalignment" + Opus 4.6 Sabotage Risk Report (2025-06 / 2025-11).** I1. Blackmail / espionage emerged without prompting. Grounds §2.1 T4 framing.
- **[finding-14] "The Attacker Moves Second" (arXiv 2510.09023) + 78-study coding-agent meta-analysis (2025–2026).** A1. 12 defenses broken at >90% adaptive ASR; every coding agent tested vulnerable. Grounds §2.3 and the §3 row downgrade of NeMo / Lakera.
- **[finding-15] Anthropic prompt-injection defenses post (2025-11).** I1. ~1% Best-of-N ASR on Opus 4.5 browser; "no browser agent is immune." Grounds §2.1.
- **[finding-16] OpenAI Atlas / Agent System Card (2025-07, 2025-12).** I1. "Watch mode," confirmations; "prompt injection unlikely to ever be fully solved." Grounds §2.1.

### Q3 — Beyond sandboxing
- **[finding-17] CaMeL — Debenedetti et al., DeepMind, arXiv 2503.18813 (2025-03/06).** A1. Privileged + Quarantined LLMs, capability-tagged DSL, 77% AgentDojo with provable security. Grounds Pattern 4 and Bets 1 / 3.
- **[finding-18] Willison "lethal trifecta" (2025-06) + Meta Agents Rule of Two (2025-10, written up by Bargury 2025-11).** I2 / I3. The structural framing; cut a leg architecturally. Grounds §2.3 and Bet 2.
- **[finding-19] Beurer-Kellner et al., "Design Patterns for Securing LLM Agents," arXiv 2506.08837 (2025-06).** A1/A2. Six provable-resistance patterns. Grounds Pattern 4 and Bet 3.
- **[finding-20] Microsoft FIDES, Costa/Köpf et al., arXiv 2505.23643 (2025-05).** A1. Dynamic IFC labels + selective label-hiding; formal expressiveness analysis. Grounds Pattern 4 and Bet 1.
- **[finding-21] NeMo Guardrails (Colang DSL), Lakera Guard, Palo Alto AI Runtime Security (2025).** I1 / I2. Programmable AI-firewall layer; defeated by adaptive attacks per [finding-14]. Grounds §3 row and §2.4.
- **[finding-22] AgentDojo benchmark, arXiv 2406.13352 (NeurIPS 2024).** A1. 97 tasks + 629 attacker cases. De facto eval for any new defense; Bets 1–3 target it.
- **[finding-23] Redwood AI Control — Greenblatt / Shlegeris + Ctrl-Z + BashBench.** I2. Untrusted/trusted monitor protocols; first agentic control eval. Grounds Pattern 5 and Bet 4.
- **[finding-24] Anthropic Strengthening Red Teams + SHADE-Arena + METR red-team (2025–2026).** I1. ~10M-feature dictionary-learning monitor, independently red-teamed. Grounds Pattern 5 and Bet 4.

### Q4 — Formal methods
- **[finding-25] Tsai & Bagdasarian, "Contextual Agent Security," HotOS '25 (Google).** A1. Calls for verified domain-specific policy DSLs + dynamic prediction + conformance verification. Grounds §2.5 and Bet 2.
- **[finding-26] AgentSpec, Wang/Poskitt/Sun, arXiv 2503.18666 (2025-03).** A2. Trigger/Predicate/Enforcement DSL, >90% unsafe-action prevention, ms overhead. Grounds §2.5 and Bet 2.
- **[finding-27] "Systems Security Foundations for Agentic Computing," eprint 2025/2173 / arXiv 2512.01295 (2025-12).** A2. 11 case studies; identifies deterministic mediators as the FM load-bearing primitive. Grounds §2.5 and Bets 1, 3, 5.
- **[finding-28] ZK proofs for verifiable MCP tool execution (Security Boulevard 2026-02) + Formal Analysis & Supply Chain for Agentic Skills (arXiv 2603.00195).** I3 / A2. Fiat-Shamir attestations at MCP boundary; missing formal capability model. Grounds Bet 6.

### Q5 — Research agenda
- **[finding-29] Google DeepMind Frontier Safety Framework v3.0 (2025-09).** I1. Autonomy / cyber / biosecurity / ML R&D Tracked Capability Levels — the internal frame for evaluating a DeepMind FM bet. Grounds Bets 1, 2, 4 framing.
- **[finding-30] Anthropic NIST RFI response on agentic security (2025).** I1. Model + harness + tools + environment framing; argues model-level defenses insufficient. Aligns proposal framing.
- **[finding-31] ControlConf 2026 + UK AISI Empirical Monitoring workstream.** I2. Organized research agenda for T4; lists open problems for untrusted-monitor calibration. Grounds Bet 4.

---

## Iteration log
- iter 1 (2026-05-11): skeleton seeded
- iter 2 (2026-05-11): Lifted 31 findings into §1 (5 named patterns with threat-coverage / assurance / tag), §2 (subsections 2.1–2.5), §3 (15 comparison-table rows), §4 (6 research bets), §5 (full annotated bib). Flagged 3 `[GAP: ...]` markers: (a) verified-WASI capability proof citation, (b) Cedar-on-agents verification work, (c) deployed ZK-MCP evidence; plus a missing latency datapoint for FIDES.
