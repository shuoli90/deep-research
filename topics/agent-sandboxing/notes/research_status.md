# Research Status: Sandboxing for code-executing and tool-using LLM agents — what it secures, where it fails, and what advanced safety/security mechanisms (including formal methods) should come next.

- topic: Sandboxing for code-executing and tool-using LLM agents — what it secures, where it fails, and what advanced safety/security mechanisms (including formal methods) should come next.
- slug: agent-sandboxing
- mode: survey
- effort: high
- max_iterations: 8
- iteration: 5
- STOP_LOOP: true (iter 5 Critical=0 High=0; iter-4 Criticals were already resolved by parallel narrative pass — effectively second clean round)
- started: 2026-05-11
- audience_directive: "Audience is a research scientist who wants applied/industrial practices that translate to their own work. ≥40% of search queries each round must target industrial sources per ~/.claude/skills/deep-research/industrial-sources.md. Tag every claim as [Research] / [Deployed] / [Operational]."
- sources_enabled: arxiv, openalex, scholar, blogs:all, websearch
- status: converged — ready for /synthesize-readme

## Iteration ledger

| Iter | Findings added | Cumulative | Industrial % | Critical | High | Med | Low | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | 31 | 31 | ~61% | 0 | 0 | 0 | 0 | Pre-flight rubric + skeleton + initial sweep |
| 2 | 18 | 49 | ~67% | 1 | 5 | 1 | 2 | Gaps closed (latency, guards, DeepMind); draft fully populated; scoop flag |
| 3 | 9 | 58 | ~78% | 2 | 4 | 3 | 2 | All 8 P0 closed; 4/4 GAP markers resolved; Bet 7 added to dodge scoop. Note: critique scored stale iter-2 draft. |
| 4 | 5 | 63 | ~80% | 2 | 4 | 2 | 1 | Narrative landed: Pattern 6 + 3 new §3 rows + CaMeL property + 9 uncited findings woven. Critique still scored pre-narrative state. Iter-4 research found CaMeL has NO formal theorem — wedge for Bet 1/3. |
| 5 | 0 | 63 | ~80% | 0 | 0 | 1 | 4 | Findings 59–63 integrated; CaMeL no-theorem wedge into Bet 1/3; ControlArena into Bet 7; all [OPEN] markers cleared; 4 quantitative claims spot-checked clean; scoop status Green. **STOP_LOOP**. |

## Iteration 2 critique top fixes (queued for iter 3)

1. **[Critical]** Add Cedar's Lean/Dafny mechanization (Cutler et al., AWS 2024) — the rubric's named "deployed + verified" anchor for Q4
2. **[High]** runc CVE-2024-21626 "Leaky Vessels" + Firecracker advisories — Q2 systems-CVE thread
3. **[High]** Llama Guard / ShieldGemma / Granite Guardian / Anthropic Constitutional Classifiers deployment numbers
4. **[High]** Fill 4 draft `[GAP: ...]` markers (verified WASI capability cite, Cedar-on-agents work, deployed ZK-MCP evidence, FIDES latency)
5. **[High]** Add 1–2 reframed Q5 bets that dodge the "Are Firewalls All You Need?" scoop — verified attacker-model benchmark angle

## Iteration 1 gaps to close (queued for iter 2 researcher)

- Quantitative GitHub Copilot firewall block-rates
- Cursor/OpenHands/Aider operational incident numbers
- Head-to-head latency tables (microVM vs gVisor vs WASM)
- Learned guard-model deployment evidence (Llama-Guard, Granite-Guardian)
- Deeper Google DeepMind agent-security disclosures beyond CaMeL
- Two non-blocking scope ambiguities flagged by critic: (a) Q5 bet count target (4–6?), (b) browser-agent scope (in or out?)

## Scope (from craft-research-prompt)

- use_case: Research scientist at Google DeepMind working on safe and secure agents (with potential application of formal methods); using this survey to identify project bets and a near-term (3–6 month) research agenda. Industrial practice from Anthropic, OpenAI, Google/DeepMind, Meta, Microsoft, and major coding-agent vendors is first-class evidence.
- priority_dimensions:
  1. Practicality / deployability (does it ship in a real agent product?)
  2. Threat coverage — which of the four threat models below it actually mitigates
  3. Soundness / assurance level (heuristic vs. policy-enforced vs. formally verified)
  4. Performance & developer-ergonomics overhead (latency, false-block rate, dev friction)
  5. Open research leverage — clear gaps where a 3–6 month project could move the needle
- time_horizon: Last ~24 months of industrial practice and recent academic work, plus foundational systems-security and IFC papers where they anchor a modern technique.
- primary_agent_setting: code-executing agents (Claude Code, OpenAI Codex/computer-use, Devin, Cursor agents, Aider, OpenHands). Secondary: general tool-using agents (MCP, function-calling, browser/web agents).
- threat_models:
  - T1: Prompt injection / hijacking (untrusted tool outputs, files, web pages subverting agent intent)
  - T2: Data exfiltration & unauthorized actions (egress, irreversible side-effects, cross-tool privilege escalation)
  - T3: Sandbox escape & supply chain (container/VM/seccomp escapes, malicious dependencies, runtime tampering)
  - T4: Misalignment / scheming (agent itself pursuing unintended goals — control evals, monitoring, oversight)
- out_of_scope:
  - Pre-deployment LLM alignment training (RLHF, constitutional AI, refusal training)
  - Datacenter/cluster-level multi-tenant security unrelated to agent execution
  - Pure jailbreak taxonomy / red-team prompt collections without a defensive mechanism attached
  - General software supply-chain security disconnected from agent toolchains

## Specific questions to answer

1. What sandboxing primitives are actually deployed today by the major code-agent and tool-agent vendors (Anthropic, OpenAI, Google, Microsoft, Replit, Cursor, etc.) — container vs. microVM vs. WASM vs. seccomp/landlock vs. eBPF vs. cloud-side ephemeral envs — and what threat does each cover?
2. What are the documented failure modes of pure sandboxing against T1–T4? Specifically, where do industrial post-mortems, vendor blog posts, and red-team reports show sandboxing being insufficient (e.g. exfiltration via allowed network egress, prompt injection chaining tool outputs, irreversible actions inside the sandbox, side-effects via approved tools)?
3. What advanced mechanisms beyond raw sandboxing are being shipped or seriously prototyped — capability systems, fine-grained permission/consent UX, information-flow control (taint tracking across tool calls), policy languages (Cedar/OPA/etc.), runtime monitors and "AI firewalls," dual-LLM / planner-executor isolation patterns (e.g. CaMeL, Anthropic's protocol-level controls), control evaluations, and learned guard models?
4. Where do formal methods plausibly enter — verified policy DSLs, IFC type systems for tool schemas, model-checked permission state machines, proof-carrying tool calls, verified MCP servers, mechanized security properties for agent protocols — and which of these have any industrial traction vs. are still purely academic?
5. Given (1)–(4), what are the highest-leverage 3–6 month research projects for a single DeepMind scientist with formal-methods background? Each candidate direction should name: the gap it closes, the threat models it addresses, the minimum viable artifact (paper / open-source tool / internal prototype), and what makes it tractable in 3–6 months.

## Industrial emphasis

≥40% of queries to industrial sources per `~/.claude/skills/deep-research/industrial-sources.md`. Vendor blogs, system cards, threat-model docs, and public post-mortems from Anthropic, OpenAI, Google/DeepMind, Microsoft, Meta, and the major coding-agent companies are first-class. Formal-methods coverage should still be grounded in something deployable, not a pure theory tour.
