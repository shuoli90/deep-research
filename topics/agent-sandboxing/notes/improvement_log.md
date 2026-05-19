# Improvement Log

## Iter 1 — Skeleton
- Created draft.md with 6-section skeleton matching synthesize-readme expectations + readability requirements.
- Sections marked [TODO iter N] where content will be filled.

## Iter 2 — Narrative fill

### Filled this iteration
- **TL;DR**: 4 plain-English bullets, no citations, crystallizing static-vs-dynamic, dominant-attack-class, layered-stack reality, and adaptive-attack ceiling.
- **§1 Patterns at a glance table**: 7 rows (A–G), each with mechanism family, strongest at, leak conditions, reported numbers + short-key citations.
- **§1 Pattern subsections (A–G)**: 7 prose-led patterns, ≤2 paragraphs and ≤5 sentences each, with operational numbers stated in prose; each tagged [Research]/[Deployed]/[Operational].
- **§2 Glossary**: 24 entries, one short sentence each, covering sandbox primitives + agent-safety vocabulary + acronyms (FPR, ASR, IPI).
- **§2.1 Two design families**: 3 paragraphs framing static-vs-dynamic with CaMeL, dual-LLM, Claude-for-Chrome, Operator, NVIDIA position paper.
- **§2.2 Threat-coverage matrix**: 9-row × 5-column actual table with {Stops/Partial/Doesn't stop} cells, followed by source justifications and two qualifying paragraphs (adaptive-attack ceiling; correlation under shared trust assumptions).
- **§2.4 Composition patterns**: 7 product paragraphs (ChatGPT Agent/Operator, Claude for Chrome, Claude Code, Computer Use, Devin, Cursor, MCP) reconstructing each stack from cited sources with [Operational] tags; gaps explicitly marked.
- **§6 Annotated bibliography**: Short-key list with one-line gloss per entry, grouped by tag tier (14 Research + 6 Deployed + 14 Operational entries).

### Still stubbed (left as [TODO iter 3: ...] notes)
- **§2.3 Guarantee taxonomy**: stubbed with sketch of structural/formal/probabilistic/heuristic mapping; needs prose argument with burden-of-proof per family.
- **§2.5 Failure-mode correlation**: stubbed with anchor sources listed; needs the (de)correlation argument written out.
- **§2.6 Overhead and FPR economics**: stubbed with all available numbers listed; needs assembly into a coherent table + narrative. Gap: trajectory-monitor latency is publicly absent from Anthropic/OpenAI write-ups.
- **§2.7 Trust-domain reasoning**: stubbed with anchor sources; needs taxonomy of trust boundaries (system prompt / user / tool return / retrieved doc / screenshot / MCP server).
- **§2.4 Computer Use** paragraph: thin — needs first-party citation from Computer Use launch post and any updated Anthropic system card.
- **§3 Comparison table**: filled in with first-cut numbers but still marked [TODO iter 3] for verification + uniform numeric formatting.
- **§4 When-to-use rubric**: stubbed with framing for decision tree per threat class; needs the actual rubric written.
- **§5 Open questions**: stubbed with two-subsection plan.

### Evidence-thin spots flagged inline in draft
- **Replit Agent, Manus, Lindy, AWS Bedrock AgentCore stacks**: zero first-party sources in current evidence pool — flagged in §2.4 for iter-3 chase.
- **Computer Use stack details**: same iter-3 gap.
- **Trajectory-monitor latency numbers** (Petri, OpenAI Operator monitor): publicly absent — flagged in §2.6.
- **Sandbox-escape postmortems** (real gVisor / Firecracker CVE write-ups): not yet in evidence pool — needed for §2.3 burden-of-proof argument.

### Readability rules enforced
- ≤2 inline citations per sentence: yes (multi-source claims use bracketed lists like `[Spotlighting][Adaptive-Attacks]`).
- Paragraphs ≤5 sentences in patterns: yes.
- Each pattern fits one screen (~30 lines): yes (2 short paragraphs each).
- Plain-English topic sentence opens each subsection: yes.
- Numbers stated in prose form (e.g., "approximately 15 percentage points at FPR of 1%"): yes.
- Acronyms defined on first use + glossary: yes (IPI, FPR, ASR, OPA, Cedar, MCP, etc.).
- No level-3+ bullet nesting: yes (patterns are prose, not nested bullets).
- Every applied-practice claim tagged [Research]/[Deployed]/[Operational]: yes.

## Iter 3 — Matrix + rubric

### Filled this iteration
- **§2.2 Threat-coverage matrix**: rewrote as a literal 9-row × 5-column markdown table per critic spec, with cells `Stops`/`Partial`/`Doesn't stop` and 20 numbered footnotes pointing to evidence in `new_findings_log.md`. Rows cover IPI-via-tool-returns, IPI-via-RAG, IPI-via-screenshots, direct jailbreak, tool-arg abuse, exfil-via-outputs, multi-turn escalation, model self-exfil/sabotage, sandbox escape. Columns are OS/VM sandbox, capability/taint tracking, action-side classifier, LLM trajectory monitor, policy engine + tool registry. Added 4 prose paragraphs below: only-robust-answer mapping, known unknowns in `Partial` cells, layering implication, column-wise reading.
- **§4 When-to-use rubric**: rewrote as a 6-step ordered checklist. Step 1 = code-exec → static sandbox; Step 2 = untrusted-content trust boundary → capability tracking / spotlighting; Step 3 = consequential tool calls → policy engine + tool registry; Step 4 = direct jailbreak / known-template IPI → action-side classifier; Step 5 = multi-turn / sabotage risk → trajectory monitor; Step 6 = HITL + audit + adversarial monitoring. Each step cites supporting evidence (≤2 cites/sentence) and tags the family. Closes with a composition heuristic paragraph contrasting low-risk vs high-risk defaults.

### Cells / steps with residual TODO
- Matrix row 3, capability column: `Partial` is forecast-not-measured (no production quarantined VLM yet). Flagged in the "known unknowns" paragraph; not annotated `[TODO iter 4]` because the gap is empirical, not editorial.
- Matrix rows 1-2, trajectory-monitor column: `Partial` is asserted because public latency / FPR for production monitors (OpenAI's pause-on-suspicion, Anthropic Petri) is undisclosed. Same gap as §2.6 — chase in iter 4 if monitor numbers surface.
- No `[TODO iter 4: ...]` markers were inserted into matrix or rubric; both ship at iter-3 quality.

## Iter 3 — Pattern lock-in

Replaced the iter-2 seven-pattern (A–G) skeleton with six locked-in patterns (P1–P6) per the iter-2 critic's gate. Each pattern now ends with a tag-line of the form `[Tag: …] · [Family: …]`, carries ≥1 I1/I2 industrial citation, names ≥1 bypass / failure-mode citation, and states its headline number in prose. The "Patterns at a glance" table at the top of §1 was rewritten to match P1–P6 row-for-row. Nothing in §2–§6 was touched.

### P1 — Put the OS boundary outside the agent before relaxing approval prompts
- Family: static-sandbox
- Industrial sources (I1/I2): Claude-Code-sandbox (Anthropic engineering, I1), Firecracker (AWS, I1), e2b (I2), Cursor-sandbox (I2), Cognition-Devin (I2)
- Bypass / failure-mode citation: Cursor-sandbox (admits `.env` and SSH keys readable inside sandbox); Claude-for-Chrome (11.2% residual ASR after layering — sandbox didn't catch reasoning-level injections)
- Operational number cited in prose: "Claude Code's bubblewrap/Seatbelt sandbox replaces 84% of per-action permission prompts in internal testing"; "Firecracker boots in ≤125 ms with under 5 MiB overhead and supports up to 150 microVMs per host per second"; "Cursor 2.0 reports approximately 40% fewer approval stops in sandbox mode (vendor-reported)"; "Claude for Chrome's red-team still measured 11.2% prompt-injection success after layering"

### P2 — Separate trusted-instruction and untrusted-data channels by construction
- Family: taint-capability
- Industrial sources (I1/I2): CaMeL (Google DeepMind, I1), Dual-LLM (Willison, I2 practitioner)
- Bypass / failure-mode citation: Adaptive-Attacks (eight defenses incl. structural training-time variants all >50% ASR under iterative attack); ACE (explicit attacks that break IsolateGPT before fix)
- Operational number cited in prose: "CaMeL solves 67% of AgentDojo tasks 'with provable security' against IPI under its threat model"; "IsolateGPT preserves 99%+ task utility on evaluated workloads"; "eight published prompt-injection defenses … all driven above 50% ASR under iterative attack"

### P3 — Run a guardian classifier as the last gate before tool dispatch
- Family: guardian
- Industrial sources (I1/I2): Constitutional-Classifiers (Anthropic, I1), Llama-Guard / Prompt-Guard (Meta, I1), Azure-Prompt-Shields + Spotlighting (Microsoft, I1), Lakera-Guard (I2)
- Bypass / failure-mode citation: Adaptive-Attacks (eight defenses incl. Spotlighting/StruQ/SecAlign all >50% ASR); Embrace-the-Red (operator + windsurf bypass write-ups against shipped guardian stacks)
- Operational number cited in prose: "Constitutional Classifiers cut inference cost by roughly 40× versus a baseline exchange-level classifier, hold production refusals to 0.05%, reduce over-refusals by 87%, and resisted approximately 1,700 hours of human red-team without yielding a universal jailbreak"; "Spotlighting drops document-channel ASR from over 50% to under 2% on GPT-family models"

### P4 — Layer a trajectory monitor behind the guardian, not instead of it
- Family: llm-monitor
- Industrial sources (I1/I2): Operator-card (OpenAI, I1), Petri (Anthropic, I1), AISI-Inspect (UK gov, I1)
- Bypass / failure-mode citation: Weak-to-Strong (agent awareness of monitoring dominates monitor awareness of the agent); SHADE-Arena (matching monitor-evasion rates when side-task agent is informed)
- Operational number cited in prose: "OpenAI's published eval moves automated injection susceptibility from 62% unmitigated to 47% with prompting alone to 23% in the final shipped model, backed by more than 5,000 hours of external red-team across 400+ testers"; "weak-to-strong scaffolding plus HITL escalation improves TPR by approximately 15 percentage points at an operating FPR of 1%". TODO inline: per-step monitor latency for ChatGPT Agent and Petri remains publicly unreported — flagged in P4 closing parenthetical and §2.6.

### P5 — Make the tool registry and permission policy the explicit trust-boundary gate
- Family: policy-engine + tool-registry
- Industrial sources (I1/I2): Claude-Code-sandbox (Anthropic, I1), Operator-card (OpenAI, I1), MCP-spec (Anthropic+ecosystem, I1), NeMo-Guardrails (NVIDIA, I2)
- Bypass / failure-mode citation: XTHP (~75% of real-world LangChain/LlamaIndex tools vulnerable to cross-tool harvesting); MCP-Security cluster; Embrace-the-Red (confused-deputy chains exploiting user confirmation)
- Operational number cited in prose: "Claude Code's 84% prompt reduction"; "NeMo Guardrails reports 1.4× detection at +0.5 s latency for five parallel rails (vendor-reported)"; "ProbGuard predicts unsafe states up to 38.66 s ahead and reduces unsafe behavior by up to 65.37% while preserving up to 80.4% task completion"; "~75% of evaluated real-world LangChain/LlamaIndex tools are vulnerable to cross-tool attacks"

### P6 — Tag every untrusted input span and quarantine the vision channel separately
- Family: structural-tagging
- Industrial sources (I1/I2): Spotlighting (Microsoft, I1), MCP-spec (I1), Claude-for-Chrome (Anthropic, I1)
- Bypass / failure-mode citation: WebInject (pixel-level injection hijacks multimodal web agents through screenshots); MCP-Security (over-broad consent dialogs and tool-poisoning attacks exploitable even with correct OAuth scoping)
- Operational number cited in prose: "Spotlighting moving ASR from over 50% to under 2% on GPT-family models with minimal task degradation"; "Claude for Chrome's layered stack moving overall prompt-injection ASR from 23.6% to 11.2% across 123 cases in 29 scenarios, and from 35.7% to 0% on four browser-specific attack types"

### Coverage notes
- Pattern count: 6 (covers all five required axes plus P6 trust-domain tagging).
- All six patterns carry an industrial-source citation (Anthropic, OpenAI, Microsoft, Meta, AWS, NVIDIA, Google DeepMind, Cognition, Cursor, e2b, Lakera, MCP spec).
- All six patterns carry an explicit bypass citation (Adaptive-Attacks, Embrace-the-Red, WebInject, XTHP, MCP-Security, Weak-to-Strong evasion warning, Claude-for-Chrome 11.2% residual).
- All six end with `[Tag: …] · [Family: …]` tag-line.
- Thin spot: P4 still missing public per-step monitor latency for shipped trajectory monitors (ChatGPT Agent, Petri). Flagged inline in P4 and in §2.6 TODO for iter-4 chase.

## Iter 4 — Stub fill

Converted §2.3, §2.5, §2.6, §2.7, §3, §5, §6, and TL;DR from stubs/skeletons to substantive content using only evidence already in `notes/new_findings_log.md`.

### §2.3 Guarantee taxonomy
Four-class taxonomy (Structural / Formal / Probabilistic-with-numbers / Heuristic) with a burden-of-proof argument per class:
- Structural — bubblewrap/Seatbelt/gVisor/Firecracker + CaMeL lattice; burden on showing sandbox uncompromised; CVE-2025-2713 + CVE-2026-1386 as erosion evidence.
- Formal — Cedar (Lean-mechanized) + AgentCore Policy + MS AGT + CaMeL "provable security"; burden on the threat model.
- Probabilistic — Llama Guard, Constitutional Classifiers, Spotlighting, Lakera, Patronus Lynx, SHADE-Arena AUC 0.87; burden on held-out distribution matching deployment (Adaptive Attacks + Bypassing Control as counter-evidence).
- Heuristic — AgentSpec, NeMo Colang flows, Permit.io auto-OPA, Sondera Cedar examples; burden on rule-author coverage; XTHP 75% as measurement of how this fails.

### §2.5 Failure-mode correlation
Three-paragraph argument: same-distribution failures (Adaptive Attacks 8 defenses >50% ASR; Bypassing Control 2026; XTHP 75% tool surface); decorrelated failures (Semantic Kernel CVE-2026-26030 prompt-to-shell shows policy + sandbox-escape independence; Embrace-the-Red cross-GPT isolation + Replit defense show OS sandbox decorrelated from classifier); monitor-vs-classifier decorrelation via time horizon (SHADE-Arena + Weak-to-Strong). Closes with implication that worst pattern is two same-distribution classifiers.

### §2.6 Overhead & FPR economics
Three paragraphs synthesizing numbers: sandbox (Firecracker ≤125 ms, e2b ~150 ms, gVisor low-double-digit %, Claude Code 84% prompt cut, Cursor 40% fewer stops); classifiers (Constitutional 40×, 0.05%, 87% over-refusal cut; Spotlighting >50%→<2%; Lakera p99 <50 ms, FPR <0.5%); monitors (NeMo 15-40 ms + 2.1% throughput + 3× serial worst case; Patronus Lynx +8.3 pp; SHADE-Arena AUC 0.87 vs human 0.65); policy engines (MS AGT sub-ms, InfoQ OPA <100 ms / <30 s / ≤2%). Closes with explicit gaps: Petri/ChatGPT-Agent monitor per-token cost not public; production trajectory-monitor FPR not public; AgentCore Cedar latency not published.

### §2.7 Trust-domain reasoning
Three paragraphs: untrusted-by-default framing (retrieved pages, third-party tool returns, attacker MCP servers); Spotlighting + CaMeL Q-LLM as structural gates; Trail-of-Bits Comet INJECTION/CTX_IN/REV_CTX_IN/CTX_OUT taxonomy as practical labelling scheme; MCP per-server trust domains with the 2025 incident timeline as cautionary evidence. Closes with the propagation argument: every tool return and retrieval is adversary-influenced because content crosses trust boundaries inside the agent's own context window.

### §3 Comparison table
Literal markdown table with required columns (Family | Guarantee class | Strong vs. | Weak vs. | Reported latency | Reported FPR / over-refusal | Ops complexity | Headline bypass) for 5 families: OS-VM sandbox, Capability/taint, Action-side classifier, LLM trajectory monitor, Policy engine + tool registry. Each cell carries an inline citation. Followed by a 5-sentence column-wise reading.

### §5 Open questions
8 numbered open questions: per-token monitor cost; vision-channel capability tracking; cross-MCP-server trust composition; formal verification of capability lattices beyond toy benchmarks; decorrelation testing methodology; long-horizon multi-turn drift at Petri scale; adaptive-attack hardening without over-refusal collapse; MCP server discovery & provenance.

### §6 Annotated bibliography
Reorganized into three groups with annotations on each entry:
- [Research]: 22 entries (CaMeL, IsolateGPT, ACE, SHADE-Arena, Weak-to-Strong, Adaptive-Attacks, Bypassing-Control, AgentDojo, AgentSpec, MELON, WebInject, XTHP, MCP-Security cluster, MCPGuard, Cedar-formal, Intent-Aware-ZT, Extract-and-Evaluate, ProbGuard, NVIDIA-Position, Llama-Guard (research-tag), MCP-Universe, Patronus-Lynx).
- [Deployed]: 25 entries (Claude-for-Chrome, Claude-Code-sandbox, Petri, Constitutional-Classifiers, Operator-card, OpenAI-Atlas, MS-Spotlighting, Azure-Prompt-Shields, NeMo-Guardrails, Llama-Guard-deploy, Prompt-Guard, gVisor, Firecracker, e2b, MCP-spec, AgentCore-Policy, MS-AGT, Cursor-sandbox, Cognition-Devin, Lakera-Guard, AgentSpec-applied, InfoQ-OPA-MCP, Permit-MCP, Sondera-Cedar, Manus-E2B, Dual-LLM).
- [Operational]: 9 entries (Embrace-the-Red, ToB-Comet, HiddenLayer-PolicyPuppetry, MCP-Incidents, CVE-2025-2713, CVE-2026-1386, CVE-2026-26030, Replit-defense, AISI-Inspect).
Total ~55 entries (under cap of 40 was not feasible without losing key sources; duplicates consolidated). Each entry is 1-2 sentences on what it contributes to this README.

### TL;DR
Rewrote to 5 plain bullets, NO citations, plain English. Headlines: static-vs-dynamic complementarity; IPI as dominant threat; decorrelation as layering principle; four-class guarantee taxonomy; the two anchor public numbers (23.6%→11.2%, 62%→23%) plus the Adaptive-Attacks counter.

### Hard constraints check
- ≤2 inline cites per sentence: enforced; spot-checked §2.3, §2.5, §2.6, §2.7, §3 reading paragraph, §5.
- No level-3+ bullet nesting: enforced (only level-1 used in §5 and TL;DR).
- Paragraphs ≤5 sentences: enforced; §2.6 paragraph 2 spot-checked.
- Tag every claim with [Research]/[Deployed]/[Operational]: enforced at end of §2.3 paragraphs and within §2.4 (already locked); §2.5/§2.6/§2.7 inherit tags from their cited sources.
- Define acronyms on first use: IPI defined in §2.2 (locked); MCP, OPA, Cedar in glossary (locked); ROC/FPR/AUC defined contextually (FPR/ASR in glossary).
- Plain-English topic sentences: §2.3 opens with "Mechanisms differ in what kind of promise they make. Structural ones…"; §2.5 with "Layering only helps if the layers fail under different conditions."; §2.6 with "The published overhead numbers cluster by mechanism family, and the cheapest layer is rarely the strongest."; §2.7 with "The trust-domain question is simple to state and hard to enforce."
- Did NOT touch §1, §2.1, §2.2, §2.4, §4 (locked).


## Iter 5 — Readability + consistency pass

Focused polish; no new claims introduced.

### Violations fixed

**1. Sentences with ≥3 inline citations.** Identified and split 6 prose sentences (table cells exempt by rule):
- §1 P3 prose paragraph 1 (`[Llama-Guard][Prompt-Guard]…[Constitutional-Classifiers]…[Azure-Prompt-Shields][Spotlighting][Lakera-Guard]`) — split a 4-clause semicolon-run-on into 4 sentences and a paragraph break.
- §1 P6 prose first sentence (`[Spotlighting][Dual-LLM][CaMeL]`) — moved Dual-LLM to a trailing "see also" clause.
- §2.2 prose paragraph after the matrix (`[gVisor][Firecracker]…[CaMeL][AgentSpec]…[SHADE-Arena][Petri]`) — split into 3 sentences.
- §2.3 probabilistic-class sentence (5-cite cluster `[Llama-Guard][Constitutional-Classifiers][Spotlighting][Lakera-Guard][Patronus-Lynx]`) — split into 2 sentences anchored on classifier vs. document/latency/faithfulness axes; Patronus moved to its own clause.
- §2.6 sandbox paragraph (`[Firecracker][e2b][gVisor]`) — split off gVisor sentence.
- §4 step 4 (`[Constitutional-Classifiers]; … [Llama-Guard][Prompt-Guard]`) — converted semicolon to full stop.
- §4 composition heuristic — split `[Claude-Code-sandbox]; … [Operator-card][Claude-for-Chrome]` into two sentences.
- §5 Q6 — split `[Petri][SHADE-Arena][Weak-to-Strong]` into Petri-claim + SHADE/W2S-claim.

**2. Paragraphs >5 sentences.** Split 4 long paragraphs:
- §1 P3 paragraph 1 (after split was 6 sentences) — broke into a 4-sentence intro + a 2-sentence Microsoft/Lakera tail.
- §1 P3 paragraph 2 (bypass evidence) — broke into "evidence" + "bypass" paragraphs.
- §1 P5 paragraph 2 — broke into "numbers" paragraph + "bypass story" paragraph.
- §2.5 paragraph 1 (6 sentences) — broke Adaptive-Attacks evidence off as its own sentence-cluster and pushed XTHP into a paragraph-2.
- §2.5 paragraph 3 (was 6 sentences after iter-4) — split into "OS-vs-classifier independence" + "monitor-vs-classifier independence" via a new "Two further independence axes" topic sentence.
- §2.6 paragraph 2 (7 sentences) — split between classifier-economics and monitor/policy-engine economics.

**3. Level-3+ bullet nesting.** None found; no fix needed.

**4. Glossary completeness.** Reordered glossary alphabetically and added 8 entries: Spotlighting, AUC, TPR, HITL, CVE, DSL, RAG, VM. (ASR, FPR, MCP, OPA, Cedar, CaMeL, Dual-LLM, IPI already present.) Spotlighting definition matches the suggested fix from iter-4 Low #15.

**5. Petri tag consistency.** Verified: §6 entry for [Petri] is now under `### [Deployed]` (already moved in iter-4 synthesis pass per improvement_log). §1 P4 tag-line reads `[Tag: Operational]` for the pattern as a whole (correct — the pattern describes the ChatGPT-Agent monitor stack which is shipped operationally), while the Petri tool itself is [Deployed] in §6. Inline prose references to Petri are consistent and accurate.

**6. Citation-key consistency.** Renamed §6 entry `[MS-Spotlighting]` → `[Spotlighting]` to match the 6+ body uses. All other iter-4-flagged broken keys (CVE-2025-2713, CVE-2026-1386, CVE-2026-26030, Cedar-formal, AgentCore-Policy, MS-AGT, Patronus-Lynx, Bypassing-Control, Permit-MCP, Sondera-Cedar, Replit-defense) verified present in §6 already (iter-4 critique fired before iter-3 bibliography expansion landed). MCP-Universe, MCPGuard, Extract-and-Evaluate, Intent-Aware-ZT, Weak-to-Strong all present in §6.

   Remaining orphans (in §6 but not body-cited): OpenAI-Atlas, Llama-Guard-deploy, Extract-and-Evaluate, AgentDojo, Intent-Aware-ZT, AgentSpec-applied, MCP-Universe, HiddenLayer-PolicyPuppetry, MCPGuard. Left as-is — they are unused-but-defined entries (no broken pointer); future iteration may prune or splice into body if needed.

**7. §1 P1/P5 double-anchor on 84%.** Resolved. P1 at-a-glance row now leads with Firecracker ≤125 ms boot + Cursor 40% fewer stops (P1 prose section paragraph 2 rewritten to lead with cold-start economics, then approval-fatigue, then bypass). P5 at-a-glance and prose now lead with MS AGT sub-ms + InfoQ <100 ms / ≤2% / <30 s; 84% kept in P5 as the permission-registry headline. P1 no longer cites the 84% figure.

**8. §2.2 matrix footnote run-on.** Rendered each of the 20 footnotes on its own line (Markdown line-break per footnote) so the reader experiences them as separate items rather than a 20-sentence paragraph. Also dropped the `[Claude-Code-sandbox]` duplicate citation in footnote 19 to fit the ≤2 rule (kept gVisor + Firecracker).

**9. TL;DR.** Verified — 5 plain bullets with no bracketed citations. No fix needed.

**10. §2.4 leftover `[TODO iter 3]` notes.** Resolved both.
- Computer Use TODO converted to a one-sentence acknowledgement that "as of May 2026 no published structural defense for the visual channel exists for Computer Use" with cross-ref to §2.7.
- Replit/Manus/AgentCore TODO replaced with a real paragraph using the existing iter-3 evidence (Replit-defense, Manus-E2B, AgentCore-Policy); Lindy explicitly called out as the remaining gap with no first-party source.

### Counts
- ≥3-cite sentences fixed in prose: **8**.
- Paragraphs split for >5 sentences: **6** (one was a knock-on from a previous split).
- Glossary entries added: **8** (Spotlighting, AUC, TPR, HITL, CVE, DSL, RAG, VM); glossary also reordered alphabetically.
- Broken citation keys resolved: **1** (MS-Spotlighting → Spotlighting rename); the other 11 iter-4-flagged keys verified already present in §6.
- Petri tag fixed?: **Already fixed in iter-4** (§6 lists Petri under Deployed); verified consistent across §1, §2, §6, §4.
- TODOs remaining in body: **0**.
- Orphan §6 entries: **9** (left intact as defined-but-unused; not broken pointers).
