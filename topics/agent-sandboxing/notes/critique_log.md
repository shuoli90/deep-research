# Critique Log — agent-sandboxing

## Iteration 1 — Pre-flight coverage rubric

This rubric is the gold-standard checklist later critique rounds will score the draft against. It is intentionally specific: vague "a paper on IFC" or "some vendor blog" does not satisfy a checklist item.

### 1. Required-evidence checklist (per specific question)

**Q1 — Sandboxing primitives actually deployed by major vendors**
A credible answer MUST cite primary, dated sources from each of these (3–6 minimum):
- Anthropic Claude Code sandboxing / "computer use" safety docs and engineering blog posts (filesystem + bash tool restrictions, network rules, container model).
- OpenAI Codex / o1-and-after code interpreter + Responses API / Agents SDK execution environment docs; OpenAI "Operator" / computer-use system card.
- Google / DeepMind: Project IDX / Gemini Code Assist execution sandbox, Vertex AI code-execution tool docs, and any DeepMind safety publications on agent execution isolation.
- Microsoft: GitHub Copilot Workspace / Copilot Coding Agent sandbox, Azure Container Apps "dynamic sessions" for AI code interpreter, Microsoft Research / MSRC writeups on agent isolation.
- Replit Agent / Replit "Nix + Firecracker" execution model; E2B (Firecracker microVMs for AI); Modal; Daytona; Cursor's agent execution model; Devin (Cognition) sandbox; OpenHands (All Hands AI) runtime; Aider's local-shell model.
- Underlying primitives that any survey must name and compare: gVisor, Firecracker, Kata Containers, runc/Docker default, nsjail/bubblewrap, seccomp-bpf, Linux Landlock, eBPF/Tetragon/Cilium, WASM/WASI + WasmEdge/Wasmtime, Deno permissions, Pyodide, browser sandboxes (Chromium site isolation) for browser-agent use.

**Q2 — Documented failure modes of pure sandboxing against T1–T4**
Must include named incidents, named CVEs, or named red-team reports — not generic "prompt injection is bad" prose:
- Simon Willison's running catalogue of prompt-injection exfiltration via markdown image / link / tool-output channels (multiple 2023–2025 posts), and the "lethal trifecta" framing (private data + untrusted content + exfil channel).
- Documented exfiltration vectors against Microsoft Copilot / 365 (EchoLeak / ASCII smuggling / Copilot Studio writeups by Embrace The Red, Zenity, Aim Security), GitHub Copilot Chat indirect-injection PoCs, Slack AI exfil (PromptArmor 2024), ChatGPT plugin/connector exfil PoCs.
- gVisor / Firecracker / runc CVE history relevant to AI sandboxes (e.g. runc CVE-2024-21626 "Leaky Vessels," prior Firecracker advisories) — concrete evidence that "VM-class" isolation is not free.
- Anthropic / OpenAI / DeepMind public post-mortems or system cards admitting residual risks (e.g. Anthropic Claude Code "we still warn users about prompt-injection from tool output," OpenAI computer-use system card limitations section, DeepMind Frontier Safety Framework relevant agentic-misuse evals).
- MCP-specific failure modes: rogue MCP server / tool-description injection ("tool poisoning") writeups by Invariant Labs, Anthropic MCP security guidance, npm-supply-chain attacks on MCP servers.
- Irreversible-action / "approved tool used badly" cases: agents `rm -rf`ing repos, force-pushing, leaking secrets via legitimate egress (curl, git push, posting to issues).

**Q3 — Advanced mechanisms beyond raw sandboxing**
Must cover, by name:
- CaMeL — Debenedetti et al. (Google DeepMind, 2025), "Defeating Prompt Injections by Design" (planner/executor split with capability tokens).
- Dual-LLM pattern (Simon Willison, 2023) and its descendants; "Spotlighting" (Hines et al., Microsoft, 2024).
- Information-flow / taint tracking for tool calls: f-secure-LLM, taint-tracking proposals from MSR, Invariant Labs' Guardrails / Trace, NVIDIA NeMo Guardrails, LLM Guard, Lakera Guard, ProtectAI Rebuff.
- Policy languages applied to agents: Cedar (AWS) for agent permissioning, Open Policy Agent (OPA) / Rego, AWS Verified Permissions, Google Zanzibar-style relationship ABAC for tools, Permit.io / Oso for agent authz.
- Runtime monitors / "AI firewalls": Prompt Security, Robust Intelligence (Cisco) AI Defense, Palo Alto AI Runtime Security, Lasso Security, Protect AI Layer, Microsoft Prompt Shields / Azure AI Content Safety.
- Capability systems and fine-grained permission UX: Anthropic Claude Code permission prompts and `--dangerously-skip-permissions` semantics, Cursor agent approval modes, OpenHands trajectory approvals, ChatGPT "Operator" handoff confirmations.
- Control evaluations & monitoring (T4): Redwood Research "AI Control" line (Greenblatt et al., 2023–2025), Anthropic Alignment Science "sabotage evaluations" and "alignment audits," UK AISI agent evals, METR autonomy/uplift evals.
- Learned guard models: Llama Guard 1/2/3 (Meta), ShieldGemma (Google), Granite Guardian (IBM), OpenAI moderation/safety classifiers, Anthropic's classifier-based "Constitutional Classifiers."
- Architectural patterns: planner-executor with typed tool schemas, "tool sandboxing" via per-call ephemeral creds (AWS STS / GCP short-lived tokens), per-session OAuth scopes.

**Q4 — Where formal methods plausibly enter**
Must distinguish [Research] vs. [Deployed], and cite by name:
- Verified policy DSLs: Cedar's Lean/Dafny mechanization (Cutler et al., AWS, 2024) and "Cedar: A New Language for Authorization" — a rare deployed+verified example to anchor the section.
- IFC / type systems for tool calls: FlowCert, Jeeves, Jif legacy + recent revivals; Saghafian / Yang et al. type-based prompt-injection defenses; SecGPT, IsolateGPT (Wu et al., NDSS 2024); "Prompt Injection as Implicit Information Flow" line of work.
- Model-checking / state machines for agent protocols: any TLA+ / P / Alloy spec of MCP, function-calling, or planner-executor; Amazon's use of P / TLA+ on adjacent systems as a precedent.
- Proof-carrying / certified tool calls: proof-carrying code lineage (Necula), recent "proof-carrying answers" or signed-attestation proposals; SLSA / Sigstore as deployed analogues.
- Verified MCP servers / verified sandbox monitors: any work on verifying seccomp filters (e.g. Jitterbug / Specsanitizer), verified eBPF (PREVAIL), verified hypervisors (CertiKOS, seL4) as anchors — note industrial traction is currently low.
- Mechanized security properties for agent protocols: noninterference for tool-using agents, robust delegation (ARC, Christiano et al.), capabilities + IFC composed.

**Q5 — Highest-leverage 3–6 month projects for one DeepMind scientist**
Must produce ≥3 candidate bets, each with: gap closed, threat models addressed (T1–T4 mapping), MVP artifact, and tractability argument. Acceptable shapes:
- A verified mini-policy-DSL for MCP tool permissions (Cedar-style) with a noninterference theorem and a working enforcement shim.
- An IFC type system over MCP tool schemas with a soundness proof and a wrapper that rejects unsafe planner outputs.
- A TLA+/P spec of the planner-executor (CaMeL-style) protocol with checked invariants against known prompt-injection patterns, plus a runtime checker.
- A control-eval benchmark wedded to a formally specified monitor (combining Redwood-style red-teaming with a verified guard).
- A verified seccomp/Landlock profile generator for code-agent sandboxes with a soundness statement against a syscall threat model.

### 2. Anti-patterns to flag in later iterations

The critic will downgrade the draft if any of these appear:
1. Citing jailbreak/prompt-injection taxonomies (e.g. pure red-team papers, "100 jailbreaks" collections) as if they were defenses; defenses must be tied to a deployable or prototyped mechanism.
2. Conflating [Research] prototypes with [Deployed] systems — e.g. presenting CaMeL or IsolateGPT as "what Anthropic ships." Every claim must carry the correct tag.
3. Missing the comparison table that scores techniques across T1–T4 plus the five priority dimensions; or a table that has rows but no scores per threat.
4. Recommending research bets that obviously need >6 months, a large eng team, or proprietary infra access (e.g. "build a verified hypervisor for agents").
5. Treating prompt-injection mitigation as solved or near-solved. Industrial consensus (Willison, Anthropic, MS) is that it is not; the draft must reflect that.
6. Skipping performance / ergonomics overhead numbers (latency, false-block rate, dev friction). At least one quantitative datapoint per major technique class.
7. <30% industrial citations, or <5 applied-practice patterns in §1, or any §1 pattern not tied to an I1/I2 source — `/synthesize-readme` will refuse to finalize.
8. Over-indexing on one vendor (e.g. only Anthropic, only OpenAI). The Q1 checklist requires ≥4 distinct vendor stacks compared.
9. Naming "formal methods" without naming a specific property (noninterference, safety, liveness, refinement) and a specific tool/logic (Lean, Coq, Dafny, TLA+, P, Alloy, Z3, CBMC).
10. Burying MCP-specific risks; MCP is the dominant tool-protocol surface in 2025 and must get explicit treatment.

### 3. Scooping / novelty watchlist

Likely-overlapping efforts and venues to check the chosen research bet against before committing:
- Simon Willison's blog (simonwillison.net) and Pivotal/Newsletter posts — he is the de-facto curator of prompt-injection defenses and dual-LLM patterns; expect rapid commentary on any new mitigation.
- Anthropic Alignment Science team (sabotage evals, alignment audits, classifier-based defenses) and Anthropic's MCP security work.
- Redwood Research "AI Control" agenda (Greenblatt, Shlegeris, et al.) — the canonical T4 research program.
- Google DeepMind safety teams (CaMeL authors; Frontier Safety Framework team) and Google AgentSpace / Vertex agent security — direct internal competitors for any DeepMind-flavored bet.
- OpenAI safety/preparedness team (Operator/computer-use system cards, prompt-injection mitigations); Microsoft AI Red Team & Azure AI safety (Prompt Shields, Spotlighting).
- UK AI Safety Institute and US AISI agent-evals working groups; METR.
- Academic venues racing on this: IEEE S&P, USENIX Security, NDSS, CCS (systems side); NeurIPS/ICML SafeAI / SoLaR / RegML workshops; PLDI/POPL for the IFC-type-system angle; CAV for the verified-policy angle.
- Industrial labs to monitor specifically: Invariant Labs, Embrace The Red, Zenity Labs, Aim Security, PromptArmor, Lakera, Robust Intelligence — they tend to publish exploit-then-defense pairs that scoop academic followups.

### 4. Severity scale & STOP_LOOP rule

**Critical** = factually wrong claim, a required-evidence checklist item entirely missing, or a research-bet recommendation that violates the 3–6 month / single-scientist constraint. **High** = significant gap in §1 (applied practices) or in any of the 5 specific questions — e.g. a vendor stack missing from Q1, fewer than 3 candidate bets in Q5, missing T1–T4 mapping in the comparison table, or an untagged claim that mixes [Research] and [Deployed]. **Medium** = source-quality issues (industrial citation share <30–40%, weak/secondary sources where primary exists, missing dates), or missing quantitative overhead numbers. **Low** = wording, formatting, citation polish. **STOP_LOOP** is set in `research_status.md` after 2 consecutive iterations with zero Critical and zero High findings; effort=high also caps the loop at 8 iterations regardless.

### 5. Pre-flight verdict

Scope is well-formed and ready to proceed. Two minor ambiguities to flag but NOT block on:
- (a) Q5 asks for "highest-leverage" bets but does not cap the number — the rubric assumes ≥3 candidate bets with the gap/threat/MVP/tractability template; later iterations should confirm with the user if they want more or fewer.
- (b) "Browser/web agents" is listed as secondary in `primary_agent_setting` but the threat models (especially T1, T2) are arguably most acute there; iteration 2+ should decide whether browser-agent sandboxing (Chromium site isolation, BrowserBase, Anthropic computer-use vision) gets its own subsection or is folded into Q1/Q2.

**Iter 1 severity counts**: Critical=0 High=0 Medium=0 Low=0 (pre-flight only)

---

## Iteration 2 critique

Scoring the 31 findings + skeleton draft against the iter 1 rubric. Note: draft.md is still placeholder-only (no patterns yet), so this critique is principally about the findings log; the "fix top issue" pass for iter 2 needs to start materializing §1 + §3 from the now-substantial evidence pile.

### Per-question coverage scorecard

**Q1 — Deployed sandboxing primitives**
- Required-evidence coverage (vendor stacks): Anthropic Claude Code [f1] ✓, OpenAI Codex [f2] ✓, GitHub Copilot agent [f3] ✓, Cursor [f4], Replit/E2B/Vercel/Modal Firecracker [f5] ✓, gVisor + Kata in K8s "Agent Sandbox" [f6] ✓, Microsoft Wassette + NVIDIA OpenShell [f7] ✓, Devin [f8] ✓, MCP spec [f9] ✓. **Missing must-cites**: (a) Google / DeepMind specific execution-sandbox primitive (Vertex AI code-execution tool, Project IDX / Gemini Code Assist sandbox) — only Frontier Safety Framework [f29] appears, which is governance not primitive; (b) **Azure Container Apps "dynamic sessions"** for AI code interpreter — named in rubric, absent from findings; (c) **OpenAI computer-use / Operator system card** sandbox description — only Codex side covered; (d) **Aider local-shell model** and **OpenHands runtime** explicit citations — listed in rubric, missing; (e) named underlying primitives **Linux Landlock, eBPF/Tetragon, Pyodide, Deno permissions, Chromium site-isolation** — only Landlock appears as a passing mention inside [f7].
- Source-tag accuracy: [f1] Claude Code tagged [Operational] — defensible (engineering post about a shipped product with deployment numbers); could equally be [Deployed]. [f5] Vercel/E2B/Modal tagged [Deployed] — correct. [f7] Wassette tagged [Deployed] — Wassette is "released as open source" with a runtime, fair, though it's not the same as "shipped inside an agent product." Borderline; consider [Operational] split.
- Industrial %: 9/9 industrial (I1/I2). ✓ well above 40%.
- Severity: **High** — multiple named must-cite stacks missing (Google/Vertex, Azure Container Apps dynamic sessions, OpenHands/Aider, OpenAI Operator).

**Q2 — Documented failure modes**
- Required-evidence coverage: EchoLeak [f10] ✓, MCPoison + Rules File Backdoor [f11] ✓, Cursor → EC2 (Reco/Pillar) [f12] ✓, Anthropic agentic-misalignment / blackmail [f13] ✓, Attacker Moves Second + 78-study meta [f14] ✓, Anthropic browser-agent 1% ASR [f15] ✓, OpenAI Atlas "may never be fully solved" [f16] ✓. **Missing must-cites**: (a) Simon Willison's catalog of markdown/image-channel exfil PoCs (only the lethal-trifecta framing [f18] is present, none of the named exfil-vector posts); (b) **runc CVE-2024-21626 "Leaky Vessels"** and Firecracker advisories — the entire systems-CVE thread is absent (Q2 rubric explicitly required this); (c) **Slack AI exfil (PromptArmor 2024)** and **ChatGPT plugin/connector exfil PoCs** by named researchers — Embrace The Red, Zenity post-mortems beyond EchoLeak — none cited; (d) irreversible-action incidents (`rm -rf`, force-push, secret leak via legitimate egress) named — only [f12] partially.
- Source-tag accuracy: [f13] Anthropic agentic-misalignment tagged [Research] — correct (it is a research-lab eval, not a deployed system). [f15] Anthropic browser tagged [Operational] — defensible; this is a launched extension. [f10] EchoLeak [Operational] — correct (real CVE).
- Industrial %: ~6/7 industrial (only [f14] is A1). ≈86%. ✓
- Severity: **High** — runc/Firecracker CVE thread missing is a Critical-adjacent omission for a sandboxing survey; Slack/Copilot-365 exfil catalog is also missing.

**Q3 — Mechanisms beyond raw sandboxing**
- Required-evidence coverage: CaMeL [f17] ✓, Lethal Trifecta + Rule of Two [f18] ✓, Design Patterns (Beurer-Kellner) [f19] ✓, FIDES (Microsoft IFC) [f20] ✓, NeMo Guardrails + Lakera [f21] ✓, AgentDojo [f22] ✓, Redwood AI Control [f23] ✓, Anthropic Strengthening Red Teams + SHADE-Arena [f24] ✓. **Missing must-cites**: (a) **Spotlighting (Hines et al., MS 2024)** — named in rubric, absent; (b) **policy-language deployments for agents**: Cedar / OPA / AWS Verified Permissions / Permit.io / Oso — entirely missing as Q3 references (only AgentSpec [f26] under Q4); (c) **learned guard-model deployment evidence**: Llama Guard 1/2/3, ShieldGemma, Granite Guardian, Anthropic Constitutional Classifiers — explicitly named in rubric, none cited (research_status.md gap (iv) already flagged this); (d) **IsolateGPT / SecGPT (Wu et al., NDSS 2024)** — listed in rubric, absent; (e) ephemeral-credential pattern (AWS STS / GCP short-lived tokens) — absent as a named Q3 mechanism beyond Vercel's "credential brokering" mention in [f5].
- Source-tag accuracy: [f17] CaMeL tagged [Research] — correct (no shipped product yet). [f21] NeMo / Lakera [Deployed] — correct. [f18] Meta Rule of Two tagged [Deployed] — Meta's framework is published guidance with reported internal use; arguably [Operational] (a stated principle) rather than [Deployed] (a product-level enforcement) — minor.
- Industrial %: roughly 4/8 I1-I2 (NeMo/Lakera, Rule-of-Two, Anthropic SHADE, AgentDojo industrial-adjacent). The taxonomy/IFC heart of Q3 is academic. Below 40%? Closer to 50% if Rule-of-Two and Redwood count as I2.
- Severity: **High** — learned-guard-model evidence missing (a checklist item) + no policy-language deployments cited.

**Q4 — Formal methods entry points**
- Required-evidence coverage: HotOS '25 Contextual Agent Security [f25] ✓, AgentSpec [f26] ✓, "Systems Security Foundations for Agentic Computing" [f27] ✓, ZK proofs + supply-chain formal analysis [f28] ✓. **Missing must-cites**: (a) **Cedar's Lean/Dafny mechanization (Cutler et al., AWS 2024)** — the single most important "deployed + verified" anchor named in the rubric, absent; (b) **IFC/type-system line** — IsolateGPT / SecGPT (Wu et al. NDSS 2024), FlowCert, Jeeves revivals — none cited; (c) **verified seccomp / eBPF**: Jitterbug, PREVAIL — absent (the [f7] OpenShell mention is purely descriptive); (d) **TLA+/P/Alloy spec of MCP or planner-executor** — none located, but rubric asked to look; (e) **proof-carrying code lineage (Necula) → modern proof-carrying answers / SLSA-Sigstore analogues** — absent.
- Source-tag accuracy: [f17] CaMeL also flagged as Q4 — fair (capability/IFC bridge). [f20] FIDES Q3+Q4 — correct. [f25] HotOS [Research] — correct (position paper).
- Industrial %: 1/4 industrial (only [f28] half). Q4 has the lowest industrial share, which is *expected* given the topic, but the missing Cedar-verified anchor would push it up.
- Severity: **Critical** — Cedar's verified mechanization is the rubric's named exemplar for "deployed + verified" and its absence makes the Q4 narrative unbalanced toward pure research.

**Q5 — Research-leverage / gaps**
- Required-evidence coverage: Frontier Safety Framework v3 [f29] ✓, Anthropic NIST RFI [f30] ✓, ControlConf + AISI [f31] ✓. **Missing must-cites / outputs**: The rubric requires ≥3 candidate bets each with {gap, T1–T4 mapping, MVP artifact, tractability}. **Zero concrete bets exist anywhere yet** — neither in findings nor in the draft. [f25], [f27], [f17], [f20] provide the *substrate* for bets but no synthesis has produced bet objects.
- Source-tag accuracy: [f29] FSF [Deployed] — correct (a governance framework in operational use). [f30] Anthropic NIST RFI [Deployed] — borderline; this is a policy document, not a deployed mechanism. Recommend re-tag to [Operational] (a publicly stated frame).
- Industrial %: 3/3 industrial. ✓
- Severity: **High** — no actual bet objects produced; this is the highest-leverage gap iter 2's fix-pass must close.

### Cross-cutting checks

**Anti-pattern hits** (from iter 1 list 1–10):
- AP #6 (missing performance/ergonomics overhead numbers per technique class): partially hit. We have latency for Firecracker [f5: 125–200 ms] and gVisor/Kata [f6: 150–300 ms boot, 100–300 MiB/pod] and millisecond-scale for AgentSpec [f26], plus AgentDojo task-success deltas [f17: 77% vs 84%]. But no overhead data for: WASM/Wassette tool execution, NeMo Guardrails, runtime classifiers (Anthropic browser defense latency cost), CaMeL interpreter overhead. **Severity: Medium**.
- AP #9 (naming "formal methods" without a specific property + tool/logic): partially hit. [f27] talks about "policy languages amenable to formal reasoning" without naming a tool. [f28] names Fiat-Shamir ZK proofs (good). [f17] CaMeL has "provable security" but the property is left implicit in our finding (the original paper does specify it; our finding should). **Severity: Low** — easy to fix in synthesis.
- AP #10 (burying MCP-specific risks): not hit. [f9] [f11] [f28] explicitly treat MCP. ✓
- AP #2 (conflating [Research] with [Deployed]): no clear violations spotted. ✓
- AP #3 (missing T1–T4 scoring in comparison table): the table is still a placeholder, will hit if iter 2 fix-pass doesn't populate it. **Severity: High (pending)**.
- AP #4 (recommending >6-mo / large-team bets): N/A yet — no bets exist to over-scope.
- AP #5 (treating PI as solved): not hit. [f14] [f15] [f16] all anchor the "not solved" framing. ✓
- AP #7 (<30% industrial citations): not hit. Aggregate ≈61%. ✓
- AP #8 (over-indexing one vendor): not hit. Anthropic (5), OpenAI (2), Google/DeepMind (3), MS (3), Meta (1), GitHub (1), Cursor (1), Replit/E2B (1 combined), Devin (1), NVIDIA (1), Lakera (shared 1). Spread is healthy.

**Comparison-table feasibility**: With current findings, ~8 rows are populatable: bubblewrap/Seatbelt (Claude Code, Codex), Firecracker microVM (Replit/E2B/Vercel/Modal), gVisor (K8s Agent Sandbox), Kata Containers, WASM/Wassette, egress-allowlist proxy (Copilot Squid, Devin), CaMeL (capability/IFC), FIDES (IFC), NeMo/Lakera (runtime monitor), Redwood Control (T4 control eval), AgentSpec (policy DSL). However: **(a) T1–T4 score columns will be educated guesses for several rows (e.g. FIDES vs T4 is undefined); (b) Overhead column has gaps for WASM, NeMo, Anthropic browser defense; (c) Assurance column needs care — CaMeL "provable security" needs the actual property named.** Feasible to populate at Medium confidence; one more iteration on overhead numbers (research_status iter-2 gap (iii)) would raise to High confidence.

**Claim grounding spot-check** (most consequential claims):
- [f1] "84% reduction in permission prompts" — Anthropic's engineering post does state this for internal deployment of sandbox-runtime. ✓
- [f15] "~1% ASR on Claude Opus 4.5 browser extension" — sourced to Anthropic's prompt-injection-defenses page. Plausible, matches reported framing; *but the finding combines training-time RL + runtime classifier as a single claim — the actual page may attribute the gain primarily to RL training, not classifiers.* Flag for verification in synthesis. **Severity: Low** but verify.
- [f17] "77% AgentDojo task success with provable security, vs 84% undefended" — CaMeL paper reports utility numbers; the exact 77 vs 84 split needs cross-check against the paper's table (some writeups quote slightly different numbers depending on subset). **Severity: Low** but verify before quoting in §3 table.
- [f14] "Attacker Moves Second bypasses 12 published defenses with >90% ASR" — matches the paper's headline claim. ✓

**Scooping check**: Watchlist orgs in the last ~60 days (Mar–May 2026):
- Anthropic: Sabotage Risk Report (Opus 4.6), Strengthening Red Teams, METR red-team report (2026-03) — all about *their* monitoring stack, not a competing survey of agent sandboxing per se. No direct scoop.
- Google DeepMind: FSF v3 updated April 2026 — governance, not a sandboxing survey. CaMeL follow-up "Operationalizing CaMeL" (arXiv 2505.22852, but that's actually 2025 — the arXiv numbering 2505 = May 2025). No fresh DeepMind survey of sandboxing.
- Microsoft: FIDES (May 2025) — adjacent, not scooping.
- "Systems Security Foundations for Agentic Computing" [f27] (Dec 2025 / arXiv 2512.01295) is the **biggest scoop risk**: it is essentially a position-survey on policy languages + formal reasoning for agent security, with 11 case studies, from a multi-institution team. **This is a comparable survey from the last 6 months.** Not strictly inside the 60-day window, but close enough that the DeepMind scientist's own bet must differentiate clearly from it. **Scoop status: Yellow flag — must position against [f27].**

**Out-of-scope creep**: None of the 31 findings drift into RLHF/CAI, pure jailbreak taxonomy, datacenter-tenant security, or generic supply-chain. [f11] MCPoison touches supply chain but is correctly framed as an *agent-toolchain* attack. ✓

### Severity rollup

- Q1: High (4 named vendor stacks missing)
- Q2: High (runc/Firecracker CVEs missing; named PoC catalog incomplete)
- Q3: High (learned guard models entirely missing; no policy-language deployments)
- Q4: Critical (Cedar verified mechanization absent — the rubric's named "deployed+verified" anchor)
- Q5: High (no concrete bets yet)
- Cross-cutting: AP #6 Medium, AP #3 pending High, scoop yellow flag for [f27]

**Iter 2 severity counts**: Critical=1 High=5 Medium=1 Low=2

Critical+High = 6 → not a STOP_LOOP candidate. Top fix for iter 2's fix-pass: **close the Q4 Critical (add Cedar's Lean/Dafny mechanization + named-property triple for CaMeL/FIDES) and produce a first cut of ≥3 Q5 bets** — these two together unblock §4 and §5 of the draft and let iter 3 focus on the comparison table + remaining must-cites (Llama Guard, runc CVEs, OpenAI Operator/Vertex sandbox).

---

## Iteration 3 critique

### 1. Status of iter 2 top fixes

1. **[Critical] Cedar Lean/Dafny mechanization (AWS 2024)** — **OPEN**. No finding 32–49 covers Cedar's verified mechanization. The Q4 rubric's named "deployed+verified" anchor is still missing. The `[GAP: ...]` marker in Bet 2 ("confirm no Cedar-on-agents verification") was not resolved by a positive citation either.
2. **[High] runc CVE-2024-21626 "Leaky Vessels" + Firecracker advisories** — **OPEN**. No systems-CVE finding for runc/Firecracker was added. Finding-37 (Claude Code CVE-2025-66479) and finding-33 (IDEsaster, 30+ CVEs) are agent-layer CVEs, not the runtime-primitive CVE thread the Q2 rubric required.
3. **[High] Llama Guard / ShieldGemma / Granite Guardian / Anthropic Constitutional Classifiers** — **CLOSED (partial)**. Findings 41 (LlamaFirewall), 42 (Llama Guard 3), 43 (Granite Guardian 4.1), 44 (ShieldGemma) provide tri-vendor evidence. Anthropic Constitutional Classifiers specifically still not cited as a distinct artifact (finding-15 covers a different Anthropic defense).
4. **[High] Fill 4 draft `[GAP: ...]` markers** — **OPEN (all 4 still present in draft.md)**. The findings log grew to 49 entries but the draft itself was *not re-edited* in iter 3: Pattern 3, §2.5, Bet 2, Bet 6 still carry their `[GAP: ...]` text verbatim. FIDES latency datapoint also not added.
5. **[High] Reframed Q5 bets dodging the "Firewalls All You Need?" scoop** — **PARTIAL**. Finding-49 surfaces the scoop paper itself (Bhagwatkar et al., DeepMind-affiliated) and explicitly motivates "verified-benchmark / formal-attacker model" reframing — but the *draft's Bets 1–6 were not rewritten* to absorb this. The reframing exists in finding-49's "why it matters" prose, not in §4.

**Net**: 1 of 5 fixes meaningfully closed; the draft has not absorbed iter 3's 18 new findings at all. This is a draft-incorporation gap as much as a research gap.

### 2. Draft-level audit

**§1 Applied practices (5 patterns)**
- All 5 patterns are tied to I1/I2 sources. ✓
- DeepMind-scientist trust scores (1–5): P1 (OS sandbox) **5** — boring, deployed, well-cited; P2 (microVM + egress) **5**; P3 (WASI capabilities) **3** — still has unresolved `[GAP]` and Wassette deployment scale is light; P4 (CaMeL/FIDES) **4** — well-grounded but the "verified" claim needs the actual property named (noninterference? robust delegation?) per AP #9; P5 (control evals) **4** — solid, but the [Operational]/[Research] split tag is honest.
- Tag honesty: ✓ Pattern 4 is correctly [Research]; Pattern 5's split-tag is honest; Pattern 1's [Deployed] is fine.
- **AP #9 hit**: Pattern 4 says "verified at the interpreter / policy layer (CaMeL gives security proofs over the DSL semantics)" without naming the property (noninterference vs. capability-safety vs. robust delegation) or the proof tool. **Severity: Low**.

**§2 Narrative synthesis**
- Every subsection 2.1–2.5 is grounded in finding citations. ✓ No hand-waving paragraphs.
- §2.5 still ends on the un-resolved `[GAP: ...]` Cedar marker. **Severity: Medium** (visible to readers, undermines the FM-section credibility).
- §2.2 misses the new finding-45 (Gemini Enterprise Agent Platform Agent Sandbox + cryptographic agent ID) which is *the* deployed Google primitive the iter-2 critique flagged as a must-cite for Q1. Iter 3 found it (finding-45) but did not weave it into §2.2. **Severity: High** (named must-cite missing from the deployed-primitives section despite the evidence existing).
- §2.5 should cite finding-46 (DeepMind's "Approach to Technical AGI Safety," Apr 2025, two-line-defense framing) as the canonical internal-DeepMind agenda paper. Currently absent. **Severity: Medium**.

**§3 Comparison table — spot-checks**
- Claude Code row: "low (84% prompt reduction)" — checked against finding-1: 84% is correctly stated. ✓
- CaMeL row: "-7pp utility vs baseline" (77 vs 84) — finding-17 says exactly 77 vs 84. ✓
- FIDES row: latency cell still `[GAP: latency #]`. Iter-3 findings did not close this. **Severity: Medium**.
- NeMo/Lakera row: "defeated by [finding-14]" framing is supported by finding-14. ✓
- **Missing rows** given new findings: LlamaFirewall (finding-41: ASR 1.75% with combined Minimizer+Sanitizer — directly comparable to AgentDojo baselines and explicitly cited by finding-49). OpenHands V1 with Security Analyzer (finding-39: HIGH-risk gating). Gemini Enterprise Agent Sandbox (finding-45: cryptographic agent ID). **Severity: High** — three first-class deployed/research rows omitted; the comparison table is the survey's load-bearing artifact and these omissions are visible.

**§4 Research bets — overlap and tractability**
- Bets 1 (IFC type system for MCP), 2 (verified DSL for Rule-of-Two), 3 (TLA+/P spec of CaMeL), 5 (verified seccomp/Landlock), 6 (ZK-MCP) are meaningfully different.
- **Bet 1 vs Bet 3 partial overlap**: both target the CaMeL planner-executor pattern with FM (Bet 1 = type-system soundness, Bet 3 = model-checked protocol invariants). Defensible as different artifacts (type system vs spec) but should be tightened in synthesis. **Severity: Low**.
- **Scoop-dodge**: Bet 4 (control-eval monitor + temporal logic) is the only one that touches T4 in a non-firewall way; *none* of the 6 bets has been rewritten to absorb finding-49's "benchmark-hardening / verified-attacker-model" reframing. The closest is Bet 4, but it does not name the verified-attacker-model angle. **Severity: High** — iter-2 fix #5 was explicitly to reframe ≥1 bet against the scoop, and that did not happen.
- **Tractability for single scientist in 3–6 months**: Bet 5 (verified seccomp compiler) is the most likely to bust scope — verified-seccomp work (Jitterbug) is ~12-month projects with sizeable proof engineering; flagging as **Severity: Medium**, recommend scope-cut to "verified soundness of a *single* capability translation rule, not the full compiler."
- **AP #4 risk**: Bet 6 (ZK-MCP) is acknowledged as "longer-shot" — honest but borderline. ✓

**§5 Bibliography**
- All findings 1–31 are cited in §1–§4. ✓
- **Findings 32–49 (the 18 iter-3 additions) are entirely absent from §1–§5**. The bibliography stops at finding-31. This is the central iter-3 gap: the research log advanced, the draft did not. **Severity: Critical** — synthesize-readme will refuse to finalize if §1 patterns aren't tied to the latest evidence, and the comparison table is missing rows for findings 39, 41, 45 specifically.

### 3. Cross-cutting checks

- **Anti-pattern hits**: AP #6 (overhead numbers) — improved by finding-40's latency table, but **the draft does not yet reference finding-40**; the §3 table still shows old per-row latency figures. Severity: Medium. AP #9 (FM property naming) — still partial in Pattern 4. AP #3 (T1–T4 scoring in table) — table is populated, ✓.
- **Out-of-scope creep**: None. ✓
- **Industrial % per question**: Q1: 9/9 industrial → with finding-39 (I2), finding-45 (I1) added, still ≥80%. Q2 with findings 33–38 added: ~13/14 industrial, ≥90%. Q3 with 41–44 added: ~10/12 industrial, ≥80%. Q5 with 46–48 added: 6/6 industrial. **Aggregate now ≈70%**. ✓ well above 40%.
- **Scoop status**: Finding-49 (Bhagwatkar et al., 2025-10, DeepMind-affiliated) is a **direct scoop signal** for any "yet another defense" bet. The draft does not yet acknowledge it. Also: finding-27 (Systems Security Foundations, 2025-12) remains a yellow-flag comparable-survey scoop. **Scoop status: Yellow → Orange** if Bets 1–3 are not reframed.

### 4. Severity rollup

- §5 bibliography missing 18 findings: **Critical (1)** — draft staleness blocks /synthesize-readme.
- §3 comparison table missing LlamaFirewall, OpenHands, Gemini Enterprise rows: **High (1)**.
- §2.2 missing finding-45 (Gemini Enterprise Agent Sandbox) — named must-cite Q1: **High (1)**.
- §4 bets not reframed against finding-49 scoop: **High (1)**.
- Cedar Lean/Dafny still missing (iter-2 Critical, unaddressed): **Critical (1)** — but now Medium-leaning because the rest of Q4 is well-populated; keeping it at Critical per rubric.
- runc CVE-2024-21626 still missing: **High (1)**.
- Pattern 4 unnamed FM property (AP #9): **Low (1)**.
- §2.5 still ends on `[GAP]` Cedar marker; FIDES latency `[GAP]` in §3: **Medium (1)** combined.
- DeepMind "Approach to Technical AGI Safety" (finding-46) not in §2.5: **Medium (1)**.
- AP #6 latency table (finding-40) not woven into §3: **Medium (1)**.
- Bet 1/Bet 3 partial overlap; Bet 5 scope risk: **Low (1)** combined.

**Iter 3 severity counts**: Critical=2 High=4 Medium=3 Low=2

### 5. STOP_LOOP signal

Critical+High = 6 (same as iter 2). **NOT a STOP_LOOP candidate.** Per the diminishing-returns rule, STOP_LOOP requires *two consecutive* iterations with Critical+High = 0; iter 3 is the opposite. **Prediction**: iter 4 will *not* hit STOP_LOOP either, because the dominant problem is now draft-incorporation (18 unincorporated findings, 4 unresolved GAPs, scoop unreflected) rather than research-coverage. If iter 4 focuses exclusively on rewriting §1–§5 to absorb findings 32–49 — drop Bet 1/3 overlap, reframe one bet against finding-49, name CaMeL's actual property, add 3 missing comparison rows, weave in finding-40 latency table, add Cedar-search-result one way or the other (positive cite or explicit "no published Cedar-on-agents work as of iter-4 search") — then iter 5 is a credible STOP_LOOP candidate. Effort=high cap is 8 iterations, leaving margin.

**Top fix for iter 3's fix-pass**: do nothing new in research; instead, **a single comprehensive draft revision pass** that (a) wires findings 32–49 into §1–§5 in their proper places, (b) closes the 4 `[GAP: ...]` markers (positive citation if found in iter 3 sweep; explicit "no evidence located" note otherwise), (c) rewrites Bet 1 or Bet 4 against finding-49's verified-attacker-model framing, and (d) names CaMeL/FIDES's specific property in Pattern 4.
