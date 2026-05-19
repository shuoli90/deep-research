# Iter 2 Critique

Reviewer note: as of read time, `draft.md` is still nearly all `[TODO iter N]` stubs (TL;DR, Patterns at-a-glance table, all 5 patterns, all 7 narrative subsections, comparison table, when-to-use rubric, open questions, bibliography). Per the critique-loop SKILL, stubs awaiting fill are not by themselves issues. This critique therefore concentrates on (a) flaws already locked in by `new_findings_log.md` that will propagate into the fill, and (b) structural/scoping/coverage problems that the narrative-fill agent will reproduce unless flagged now.

## Severity summary
- Critical: 2
- High: 6
- Medium: 7
- Low: 4

## Issues

### [Critical] No applied pattern content exists yet — §1 gate at acute risk (axis: 9 Applicability / 10 Readability)
**Where**: `draft.md` §1 "Applied Practices (≥5 patterns)" — every row of the at-a-glance table and all 5 pattern subsections are `[TODO iter N]`.
**Problem**: `synthesize-readme` will refuse to finalize unless §1 has ≥5 prose-led patterns tied to I1/I2 sources. With one iteration nominally remaining at the medium-effort cap (3) — and 5 at the high-effort cap (8) declared in `research_status.md` — iter 2's narrative-fill agent must produce all five patterns to a publishable quality bar, not just sketch them. The findings log has enough material but it is unstructured.
**Why it matters**: This is the headline applied output of the whole topic. If iter 2 fills patterns to "good enough to discuss" rather than "good enough to ship," iter 3 will be spent on rewrites rather than gap-closing on Q3/Q5/Q7.
**Suggested fix**: Iter 3 critic should treat any pattern that (i) lacks an operational number in prose, (ii) lacks ≥1 I1/I2 source, or (iii) cites only [Research] tags as a Critical issue and demand rewrite. For iter 2 fill: propose the five patterns below as the locked-in skeleton so iter 3 only has to refine, not redesign:
  1. "Put the OS boundary outside the agent before relaxing approval prompts" (Claude Code bubblewrap/Seatbelt 84% prompt reduction; Cursor 2.0 Seatbelt/Landlock; Cognition microVM-per-session; e2b Firecracker 150 ms).
  2. "Separate trusted-instruction and untrusted-data channels by construction" (CaMeL dual-LLM + capability interpreter; Spotlighting ASR >50% → <2%; Willison dual-LLM essay).
  3. "Layer a monitor-LLM behind the guardian-classifier rather than instead of it" (ChatGPT Agent 62%→47%→23% with monitor; Anthropic Constitutional Classifiers 40× cost cut + 0.05% refusal; weak-to-strong monitor +15% TPR@FPR 0.01).
  4. "Treat MCP servers and third-party tool returns as the dominant trust boundary" (MCP OAuth 2.1 spec; XTHP 75% vulnerability rate; MSB; Claude for Chrome attack-rate before/after).
  5. "Budget for adaptive-attack failure: assume guardian+structural defenses fail correlated, not independently" (Zhan et al. 2503.00061; Embrace The Red chains; SHADE-Arena monitor AUC ceilings).

### [Critical] Threat-coverage matrix (Q1) and when-to-use rubric (Q7) not yet structured — risk of producing a list, not a matrix/decision tree (axis: 2 Coverage / 8 Synthesis)
**Where**: `draft.md` §2.2 and §4 are both single `[TODO iter N]` lines; `new_findings_log.md` covers Q1/Q7 unevenly (Q7 is flagged "emergent" with no published rubric, only framings).
**Problem**: Both deliverables require structured output (a literal matrix; a literal decision tree or checklist). If iter 2's narrative-fill produces only prose, iter 3 will have to redo them.
**Why it matters**: Q1 (matrix) and Q7 (rubric) are the two questions a designer most needs to lift directly. They are the deliverables that distinguish this topic from a generic literature review.
**Suggested fix**: Have the narrative-fill agent commit to a concrete shape before writing — Q1 as a 7-attack-class × 5-mechanism-family Markdown table with cell values `S/P/N` (stops/partial/none) and a footnote-citation per cell; Q7 as a 6-step ordered checklist gated on trust-boundary, autonomy level, action reversibility, blast-radius cost, available eval budget, and incident-response posture.

### [High] [Operational] vs [Deployed] tags applied inconsistently (axis: 1 Evidence quality)
**Where**: `new_findings_log.md` lines 19 (Petri), 118 (Constitutional Classifiers), 128 (Claude for Chrome), 138 (Claude Code sandboxing).
**Problem**: Petri is tagged `[Operational]` in the header but the body parenthetical says "[Deployed] (Anthropic internal auditing tool)" — internally inconsistent. Constitutional Classifiers is tagged `[Operational]` but the published artifact is a research paper + blog with no public production telemetry beyond the cited 0.05% refusal rate; CC fits `[Operational]` only if "shipped in claude.ai" is the bar, which the source language does not actually confirm at iter 1 evidence level. Llama Guard is tagged `[Deployed]` but Meta does describe production system-prompt usage in Llama Stack — that may justify `[Operational]`.
**Why it matters**: The whole `[Research]/[Deployed]/[Operational]` taxonomy is the readability gate that lets a research scientist tell "this has been load-bearing in prod" from "this is a paper claim." Inconsistent tagging silently launders research claims as operational ones.
**Suggested fix**: Re-tag with a written rubric: `[Research]` = paper/benchmark; `[Deployed]` = shipped in a named product, no public telemetry; `[Operational]` = shipped in a named product *with publicly reported production numbers (latency / refusal / incident counts)*. Apply rubric to all 30 entries; expect Constitutional Classifiers to stay `[Operational]` (production refusal-rate number); Petri to flip to `[Deployed]` (no production telemetry — it's an auditing tool, not a runtime guard); Llama Guard to stay `[Deployed]` unless a Meta runtime metric is added.

### [High] NVIDIA "Architecting Secure AI Agents" citation has a fabricated-looking arXiv ID (axis: 1 Evidence quality / 7 Source quality)
**Where**: `new_findings_log.md` line 70 — `arXiv 2603.30016 (cached)` with date "2026".
**Problem**: arXiv IDs are date-prefixed `YYMM.NNNNN`. `2603` would imply March 2026, which is plausible given the May 2026 environment date, but the file should be verified to exist in `papers/` and the abstract checked. Several other "cached" IDs (e.g., `2601.04603` for next-gen Constitutional Classifiers, `2603.30016`) should be verified — three-digit suffixes vs five-digit suffixes vary across years and a hallucination here would poison the bibliography.
**Why it matters**: An invented arXiv ID in the bibliography is a Critical-severity defect at synthesis time. Better to catch it now.
**Suggested fix**: Run `ls topics/agent-sandboxing/papers/ | sort` and cross-check every "cached" ID; for any that fail, either fetch via `tools/fetch_pdf.py` or downgrade the citation to URL-only / remove. Specifically verify: 2603.30016, 2601.04603, 2503.18813, 2506.15740, 2508.19461, 2403.04960, 2504.20984, 2503.18666, 2406.13352, 2503.00061.

### [High] Adaptive-attacks counter-argument under-amplified (axis: 5 Counter-arguments)
**Where**: `new_findings_log.md` entry for Zhan et al. 2503.00061 is a single bullet with ASR >50% across 8 defenses, but no entry pushes back on the guardian-cascade and structural-training results in the same log (SecAlign, Spotlighting, Constitutional Classifiers).
**Problem**: The "adaptive attacks break everything" line is the strongest defeater for §2.5 / Q4 (correlated failures) and §4 (Q7 rubric must internalize it). Today it is one of 30 entries and could be lost in synthesis.
**Why it matters**: The whole reason the topic compares static sandboxing vs. dynamic mechanisms is that dynamic mechanisms have a structural weakness adaptive attacks exploit; without amplification the doc will read as mechanism-positive and miss the headline tradeoff.
**Suggested fix**: Promote Zhan et al. + Embrace The Red + Bhagwatkar et al. ("simple firewall hits 100% on AgentDojo, but…") to a dedicated "Counter-evidence" subsection inside §2.5; require every pattern in §1 to name at least one bypass result that applies to it.

### [High] OPA / Cedar / policy-engine evidence gap acknowledged in iter-1 log but not addressed in plan (axis: 2 Coverage / 7 Source quality)
**Where**: `new_findings_log.md` lines 360, 372 (gap explicitly flagged), `research_status.md` mechanism family list.
**Problem**: Iter 1 already flagged that policy-engine evidence is thin (only AgentSpec, NeMo Guardrails, ProbGuard with applied numbers; no academic eval of OPA/Cedar in the agent context). Iter 2's `new_findings_log.md` has not been updated, so this gap will carry into iter 3 unless flagged. Without an OPA/Cedar applied case study, the comparison table in §3 will have an empty cell that the rubric depends on.
**Why it matters**: Policy engines are one of the four sub-axes of dynamic mechanisms in the topic's own scope (research_status.md line 41); shipping a survey that under-treats them is a coverage failure.
**Suggested fix**: Iter-2 research-iterate agent must specifically chase: (a) Cedar usage in Bedrock AgentCore / IAM-for-agents docs (AWS blogs), (b) OPA-based MCP gateways (Snyk's MCP-Guardian, any Apigee/Kong AI-gateway docs), (c) academic evals e.g. "policy-as-code for LLM-tool-use." Target at least 2 I1/I2 sources with reported overhead or coverage numbers.

### [High] Monitor-LLM latency / FPR numbers gap is the single biggest empirical hole (axis: 2 Coverage / 5 Counter-arguments)
**Where**: `new_findings_log.md` line 368: "Latency for monitor-LLM trajectories (Petri, OpenAI monitor) still missing."
**Problem**: §2.6 (overhead economics, Q5) cannot ship without numbers for the OpenAI ChatGPT Agent monitor and the Anthropic Petri auditor. The ChatGPT Agent system card gives an attack-success delta (47%→23%) but is silent on monitor latency / FPR; SHADE-Arena reports monitor AUC but not per-step throughput.
**Why it matters**: If §2.6 silently omits monitor latency, the comparison table in §3 ("Overhead range" column for `llm-monitor`) is unfillable, and the rubric's "available eval budget" axis collapses.
**Suggested fix**: Iter-2 research should specifically search for (a) Inspect-AI scheduler docs (UK AISI) for per-trace cost, (b) OpenAI monitor model token-cost disclosures (any post-launch retro post), (c) Anthropic Petri "cost per audit" mention in alignment blog or arXiv preprint, (d) third-party benchmarks (Patronus/Snowglobe/Robust Intelligence) reporting monitor latency. If still nothing public, mark the cell `Not publicly reported` and surface as an open question in §5 — but only after the explicit search.

### [Medium] Out-of-scope leak risk vs `agent-guardian-red-teaming` (axis: 6 Novelty)
**Where**: `research_status.md` line 28 says guardian construction is out of scope ("here the question is when to deploy them at all"); `new_findings_log.md` entries for Llama Guard, Prompt Guard, Constitutional Classifiers, Lakera describe guardian internals.
**Problem**: The guardian topic's README already has detailed pattern-language for guardian evaluation, judges, multi-turn red-team, calibration. If iter-2 narrative-fill describes "how guardians work" rather than "when to deploy a guardian at all and against what," the doc duplicates the prior topic.
**Why it matters**: Novelty/non-duplication is a workspace-level invariant — INDEX.md should list distinct contributions.
**Suggested fix**: Every guardian reference in §1/§2 should be framed as a *deployment decision* (where in the stack to put it, what it does/doesn't cover, when to omit it), with internal-eval-of-the-guardian explicitly punted to the prior topic via a one-sentence cross-reference. Patterns 2-3 from the §1 skeleton above already do this.

### [Medium] Industrial-fraction count is a per-source count, not per-citation count (axis: 3 Industrial emphasis)
**Where**: `new_findings_log.md` line 354 claims 53% industrial.
**Problem**: 16/30 entries = 53% by source-entry. But several "entries" are clusters (e.g., SecAlign/StruQ/Spotlighting/FATH/IPIGuard is one entry containing 5 papers; MCP Safety Audit cluster contains 5). When counted per-citation, the academic side has ~10 extra papers, dropping industrial fraction below 40%.
**Why it matters**: The 40% gate is a workspace invariant. If `synthesize-readme` recomputes the fraction per-citation, the doc fails the gate.
**Suggested fix**: Recompute as: (count of citations in §6 bibliography that are I1/I2 industrial) / (total citations). Target ≥ 40%. If short, add: AWS Bedrock AgentCore Runtime blog, Replit Agent (need real source), Manus tech write-up, Snowglobe/Patronus, NIST CAISI agent protocol, Cedar/OPA-for-agents blogs.

### [Medium] Replit/Manus/Lindy/AgentCore gap not closed (axis: 2 Coverage)
**Where**: `new_findings_log.md` lines 375-377 — Iter-1 explicitly flagged this gap; not closed in iter 2 (notes/new_findings_log not appended).
**Problem**: §2.4 (composition patterns Q3) is supposed to reconstruct stacks for Replit Agent, Manus, Lindy, Bedrock AgentCore. With zero sources for these, §2.4 will be Anthropic+OpenAI+Cognition+Cursor only.
**Why it matters**: A composition-patterns section that omits half its named exemplars looks selective.
**Suggested fix**: Iter-2 research targets — Replit Agent docs/blog, Manus's published architecture notes, AWS Bedrock AgentCore Runtime + IAM docs, Lindy's security/permissions blog if any. If a target has no published material, explicitly say so in §2.4.

### [Medium] Sandbox-escape incidents under-evidenced (axis: 4 Logic / 5 Counter-arguments)
**Where**: Iter-1 gap list line 378.
**Problem**: Static sandboxing's only counter-argument in the current evidence base is the abstract "Linux kernel surface is large." No concrete CVE write-up, no AWS Lambda extraction work, no Firecracker advisory referenced.
**Why it matters**: Without real escape data, the doc cannot honestly assess static-sandbox guarantee strength (Q2) and will under-state the residual risk that motivates dynamic mechanisms.
**Suggested fix**: Pull at least one Firecracker security advisory, one gVisor CVE postmortem (e.g., recent runsc issues), and the Wiz/Trail of Bits AWS Lambda research; integrate into §2.3 guarantee taxonomy.

### [Medium] Multi-modal / vision-channel injection (WebInject) is in the log but not in the threat list (axis: 1 Evidence / 4 Logic)
**Where**: `research_status.md` line 44 attack classes — text-based; `new_findings_log.md` line 318 (WebInject pixel-level).
**Problem**: The Q1 attack-class list in research_status.md does not include vision-channel injection, but the evidence base does. Either expand the attack-class list to include screenshot/multimodal injection (Claude for Chrome's 35.7%→0% DOM-attack delta also fits), or drop WebInject from scope. The matrix will be inconsistent if Q1 cells are filled but the class is unlisted.
**Why it matters**: A research scientist using the matrix for design decisions will assume the listed classes are exhaustive.
**Suggested fix**: Add a "multimodal injection (screenshot, hidden DOM, base64 image text)" row to the Q1 matrix; cite WebInject + Claude-for-Chrome browser-attack numbers; note that Llama Guard 3 Vision exists as the guardian-side counterpart.

### [Medium] Self-exfil / model-self-sabotage attack class is in Q1 but only SHADE-Arena addresses it (axis: 2 Coverage)
**Where**: `research_status.md` line 44 lists "model self-exfil/sabotage"; only SHADE-Arena evidences it.
**Problem**: One source per attack class is the floor for a defensible matrix. The Apollo/METR scheming evals would round this out.
**Why it matters**: For a frontier-lab research scientist, this is the most distinctive threat — it's the reason dynamic mechanisms exist at all.
**Suggested fix**: Add Apollo "Scheming reasoning evaluations" and METR / UK AISI scheming reports; OpenAI o1 / Claude 3.5 deceptive-behavior write-ups.

### [Medium] No incident-response / detection-and-response axis (axis: 9 Applicability)
**Where**: `research_status.md` priority dimensions 1-5; `draft.md` §4 rubric.
**Problem**: The five priority dimensions cover *prevention* but not *detection/response* — yet `agent-sandboxing` should arguably consider what happens after a mechanism fails (audit logs, rollback, identity-chaining as Cognition discusses). The rubric will under-serve a designer if it stops at prevention.
**Why it matters**: Applicability — designers want to ship, and shipping means a runbook for incidents, not just a guardrail list.
**Suggested fix**: Either explicitly scope-out detection/response with one sentence in §0/§1.1, or add a 6th rubric step: "audit, rollback, and credential-rotation posture once a mechanism has been bypassed."

### [Low] Llama Guard 3 Vision and Llama Guard 4 not separately treated (axis: 1 Evidence quality)
**Where**: `new_findings_log.md` line 98.
**Problem**: Three Llama Guard variants are bundled in one entry; the Vision variant is the only one that addresses screenshot-channel attacks.
**Suggested fix**: When filling §1 Pattern 2 (channel separation), call out Llama Guard 3 Vision specifically as the vision-channel guardian.

### [Low] Vendor-reported numbers not marked as such (axis: 1 Evidence quality)
**Where**: `new_findings_log.md` lines 174 (Cursor "40% less stop"), 195 (NeMo "1.4x detection / 0.5 s"), 204 (Lakera "98% / 50 ms").
**Problem**: Vendor self-reports should be inline-tagged `(vendor-reported)` so the narrative-fill doesn't elevate them to peer-reviewed.
**Suggested fix**: When writing into draft.md, append `(vendor-reported)` parenthetical to each such number; consider a footnote convention.

### [Low] No "how to read" preamble customization for sandboxing vs guardian (axis: 10 Readability)
**Where**: `draft.md` line 12.
**Problem**: The "How to read this doc" is generic and does not warn the reader off the overlapping `agent-guardian-red-teaming` topic. A research scientist landing here from INDEX.md will not know which doc to read first.
**Suggested fix**: Add one sentence: "If you are designing the guardian itself rather than choosing where in the stack to deploy one, read agent-guardian-red-teaming first; that doc covers internal red-team and calibration, while this one covers the mechanism-selection layer above."

### [Low] events.jsonl size & log discipline (axis: process, not numbered)
**Where**: `notes/events.jsonl` ~1.2 KB after iter 1 + partial iter 2.
**Problem**: Compared to other topics' iter-2 logs, this is light. Either the loop is logging less per round or events are dropped. Worth a sanity check before iter 3.
**Suggested fix**: Verify `tools/log_event.py` is being invoked by the research-iterate sub-agents at the per-source level.

## Top 3 priorities for iter 3

1. **Lock in five publishable §1 patterns**, one per skeleton above, each with: prose-led one-screen body, an operational number in prose, ≥1 I1/I2 source, ≥1 explicit failure-mode/bypass citation. This is the single thing that gates `synthesize-readme`.
2. **Produce the literal Q1 threat-coverage matrix and Q7 when-to-use rubric** as structured artifacts (7-class × 5-family Markdown table; 6-step gated checklist). Without these, §1 is decorative.
3. **Close the three biggest evidence gaps simultaneously**: (a) OPA/Cedar/policy-engine applied case (Bedrock AgentCore IAM, MCP-Guardian, AI-gateway blogs), (b) monitor-LLM latency / FPR (Inspect docs, OpenAI/Anthropic retros, third-party benches), (c) sandbox-escape incident postmortems (Firecracker / gVisor / Lambda extraction CVEs). All three are blocking for §2.3 guarantee taxonomy, §2.6 overhead economics, and §3 comparison table respectively.

## Convergence assessment
- New gaps found this round: 4 (NVIDIA arXiv-ID verification; multimodal class missing from Q1 list; detection/response axis missing from rubric; per-citation vs per-entry industrial-fraction accounting).
- Confirming prior fixes: no — iter 2 has not yet produced filled patterns, so there is nothing to confirm. The iter-1 gap list is still mostly open.
- Recommendation: **continue**. We are at iteration 2 of an 8-cap high-effort run. With two Critical issues both tied to §1 still being fully stubbed, this is structurally pre-convergence. Earliest plausible STOP_LOOP is iter 4 if iter 3 closes the three priority gaps and §1 ships five publishable patterns.

# Iter 4 Critique

Reviewer note: read `draft.md` after the iter-4 narrative-fill agent updated §2.3 (filled), §2.5 (filled), §2.6 (still TODO at read time), §2.7 (still TODO at read time), §3 (skeleton table with placeholders, "TODO iter 3" line still present), §5 (still TODO), §6 (skeleton list, no annotations). §1 (6 patterns), §2.1, §2.2, §2.4 (mostly stable, one TODO line), §4 (6-step rubric) are stable.

## Severity summary
- Critical: 4
- High: 3
- Medium: 5
- Low: 3

## Iter-2 issue resolution walkthrough

- **Iter-2 Critical #1 — §1 patterns missing**: **RESOLVED.** All 6 patterns (P1–P6) are now prose-led, one screen each, each with operational number(s) in prose, ≥1 I1/I2 source, and ≥1 explicit bypass citation. Exceeds the 5-pattern floor.
- **Iter-2 Critical #2 — Q1 matrix and Q7 rubric unstructured**: **RESOLVED.** §2.2 is a literal 9-class × 5-family matrix with 20 footnote citations; §4 is a literal 6-step ordered checklist with cited evidence per step.
- **Iter-2 High #3 — [Operational] vs [Deployed] tagging consistency**: **Partially resolved.** Per-pattern Tag annotations are present, but Petri is still listed under "Operational" in §6 while only an internal auditing tool with no production telemetry. Spotlighting paper is cited inside [Deployed] (Azure Prompt Shields cluster) which is fine, but the rubric from iter-2 was never explicitly written into the doc. Re-tag at synthesis time.
- **Iter-2 High #4 — NVIDIA arXiv ID 2603.30016 verification**: **RESOLVED.** Confirmed cached in `papers/index.json` and `papers/2603.30016.pdf` (current date is May 2026, so a March-2026 arXiv ID is valid). Same for 2601.21112, 2602.05066.
- **Iter-2 High #5 — Adaptive-attacks counter-argument under-amplified**: **RESOLVED.** §2.5 leads with Adaptive Attacks + Bypassing Control Protocols (arXiv 2602.05066) as the canonical correlated-failure evidence; every §1 pattern now explicitly names a bypass result.
- **Iter-2 High #6 — OPA / Cedar / policy-engine evidence gap**: **RESOLVED.** Iter-3 added 7 sources (AWS Bedrock AgentCore Cedar, Microsoft AGT, InfoQ ref-impl with <100 ms / ≤2% denial-rate / <30 s teardown SLOs, Permit.io MCP Gateway, Sondera Cedar, Cedar formal-foundations paper, Intent-Aware ZT-CI/CD).
- **Iter-2 High #7 — Monitor latency / FPR gap**: **Mostly resolved.** SHADE-Arena AUC 0.87 at FPR=1%, Weak-to-Strong +15 pp at FPR=0.01, EaE +16.8 pp, NeMo Guardrails 15–40 ms input-rail / 2.1% throughput, Lakera p99 <50 ms / FPR <0.5% are now in the findings log. Petri and OpenAI ChatGPT-Agent monitor unit cost still unreported — but flagged in matrix footnotes and the open-questions § (which is still TODO).

## Issues

### [Critical] §6 annotated bibliography is still a one-line skeleton with 11 broken citation keys (axis: 1 Evidence quality)
**Where**: §6 has the literal "[TODO iter 3: Full annotations]" tag, and 11 citation keys used in body text — `[CVE-2025-2713]`, `[CVE-2026-1386]`, `[CVE-2026-26030]`, `[Cedar-formal]`, `[AgentCore-Policy]`, `[MS-AGT]`, `[Patronus-Lynx]`, `[Bypassing-Control]`, `[Permit-MCP]`, `[Sondera-Cedar]`, `[Replit-defense]` — have NO entry in the bibliography. Two existing entries (`[AgentDojo]`, `[MELON]`) are orphans never cited in body.
**Why it matters**: synthesize-readme will fail validation. A bibliography that does not resolve every body citation is a hard publish blocker, and 11 unresolved references is well past the threshold a reader would tolerate.
**Suggested fix**: For iter 5, expand §6 to full annotations for all 32 listed entries AND add 11 missing entries from `new_findings_log.md` iter-3 block (sources are already there — just need to be promoted into §6). Re-run the orphan check before STOP_LOOP.

### [Critical] §2.6 (Overhead and FPR economics), §2.7 (Trust-domain reasoning), §5 (Open questions) still TODO (axis: 2 Coverage / 8 Synthesis)
**Where**: §2.6, §2.7, §5 in `draft.md` are single `[TODO iter 3:…]` lines.
**Why it matters**: §2.6 holds the Q5 answer; §2.7 holds the Q6 answer; §5 is one of the five mandatory README sections. Three narrative sections empty cannot ship through synthesize-readme. The evidence to fill them already exists in `new_findings_log.md` (Firecracker 125 ms, e2b 150 ms, gVisor low-double-digit %, NeMo 15–40 ms input rail / 2.1% throughput / 3× serial worst case, Lakera p99 <50 ms, Constitutional Classifiers 40× / 0.05% / 87%, SHADE-Arena AUC 0.87 @ FPR=1%, Claude Code 84%, Cursor 40%; CaMeL capability-tag formalization, Spotlighting transforms, MCP per-tool OAuth, ACE static IFC, WebInject vision-channel counterexample) — it just needs to be written into the narrative.
**Suggested fix**: Iter 5 must fill all three. Each should follow the §2.5 pattern of 2–3 prose paragraphs (≤5 sentences each) anchored to specific numbers and concluding with the open-question handoff.

### [Critical] §3 comparison table is still the skeleton labeled "TODO iter 3" and is missing the new policy-engine numbers (axis: 8 Synthesis)
**Where**: §3 still has the "TODO iter 3: Side-by-side per mechanism family with concrete numbers in each cell. Skeleton with placeholders kept for now." line, and the table itself has placeholders like "Publicly absent" and stale numbers (no AgentCore Cedar latency, no AGT sub-ms claim, no SHADE-Arena AUC 0.87, no Bypassing Control Protocols entry in evasion column).
**Why it matters**: §3 is the headline comparison artifact for a frontier-lab designer; shipping it as a skeleton would fail readability and applicability simultaneously.
**Suggested fix**: Replace placeholders with the iter-3 numbers. Add a sixth row for "Trust-domain tagging / Spotlighting" so it does not have to live inside the capability/info-flow row. Add a "Public production telemetry?" column so monitor-LLM "Publicly absent" is visibly distinguished from "Measured but vendor-only."

### [Critical] Eleven body citations resolve to nothing in §6 (axis: 1 Evidence quality)
**Where**: see audit above — 11 distinct `[Foo]` keys appear in §2.3, §2.4, §2.5 prose but are absent from §6.
**Why it matters**: Each one is a footnote-to-nowhere in the rendered README. This is a hard publish blocker even if §6 were otherwise complete.
**Suggested fix**: Add 11 entries to §6, plus inline (the new §2.3/§2.5 prose was the source of all 11 — they were added together, but the corresponding bibliography lines were not). Cross-reference with `new_findings_log.md` iter-3 block.

### [High] Patterns at-a-glance table cell concatenates 3 citations (P1, P5) and other prose has 5-citation runs (axis: 10 Readability)
**Where**: §1 table P1 cell ends with `[Claude-Code-sandbox][Firecracker][Cursor-sandbox]`; P5 ends with `[Claude-Code-sandbox][NeMo-Guardrails][XTHP]`; §2.3 probabilistic-class paragraph has `[Llama-Guard][Constitutional-Classifiers][Spotlighting][Lakera-Guard][Patronus-Lynx]` (5 citations on a single clause).
**Why it matters**: Iter-2 readability gate requires ≤2 inline citations per sentence. The table cells could be excused as "headline number in prose" attribution, but the §2.3 probabilistic-class sentence is a clear violation that synthesize-readme will catch.
**Suggested fix**: Split the §2.3 sentence into two — e.g., "Llama Guard, Prompt Guard, and Anthropic's Constitutional Classifiers publish classifier-level metrics [Llama-Guard][Constitutional-Classifiers]. Microsoft's Spotlighting, Lakera Guard, and Patronus Lynx publish corresponding numbers on document, latency, and faithfulness axes [Spotlighting][Lakera-Guard]." Apply to the matrix footnotes paragraph too (footnote ¹ has 20+ inline citations in one paragraph — see next issue).

### [High] §2.2 matrix footnotes paragraph is a 20-sentence run-on (axis: 10 Readability)
**Where**: The matrix footnote block (footnotes 1–20) is rendered as a single paragraph because each footnote is delimited only by a number marker.
**Why it matters**: Readability gate requires paragraphs ≤5 sentences. Synthesize-readme may not strictly count this since it is structured as footnotes, but a reader will experience it as a wall of text.
**Suggested fix**: Render each footnote on its own line (Markdown-style `[¹] …` block) so the 5-sentence rule does not even apply, or split into 3–4 grouped paragraphs.

### [High] Three "vendor-reported" numbers cited in §1/§4 prose are not consistently flagged (axis: 1 Evidence quality)
**Where**: §1 P3 cites Constitutional Classifiers' "~1,700 hr red-team" and "production refusals at 0.05%" as if they were peer-reviewed; §1 P4 cites NeMo Guardrails "1.4× detection at +0.5 s" without the `(vendor-reported)` tag (only P1 and the comparison-table cell have it); §4 step 5 says "approximately 15 percentage points" without distinguishing the Scale paper context from vendor self-report.
**Why it matters**: Iter-2 issue #14 (Low) flagged this; the fix was applied unevenly. Vendor-reported numbers should be tagged inline so the reader can tell paper claims from blog claims.
**Suggested fix**: Sweep all §1 and §4 numbers, append `(vendor-reported)` to every NeMo, Lakera, Cursor, e2b, AgentCore-policy, AGT number, and `(lab-reported)` to every Anthropic/OpenAI in-house red-team number.

### [Medium] §2.4 still contains a Computer Use TODO and a Replit/Manus/AgentCore TODO (axis: 2 Coverage)
**Where**: lines 144 and 152 of `draft.md`.
**Why it matters**: Iter-3 evidence already contains Replit (`https://blog.replit.com/defense-in-depth…`), Manus/E2B (`https://e2b.dev/blog/how-manus-uses-e2b-…`), and AWS Bedrock AgentCore (Cedar policy doc) — these gaps were closed in `new_findings_log.md` but the narrative-fill did not write them into §2.4. The Computer Use TODO is still open (Anthropic did not appear to publish a structural-defense write-up between iter-3 search and now).
**Suggested fix**: Iter 5 should write Replit, Manus, and AgentCore subsections into §2.4 using the existing evidence; convert the Computer Use line to a one-sentence "as of May 2026 no published structural defense for the visual channel" note rather than a TODO.

### [Medium] Petri tag still marked [Operational] in §6 despite iter-2 reclassification recommendation (axis: 1 Evidence quality)
**Where**: §6 lists `[Petri]` under `### [Operational]`; iter-2 high-severity issue #3 explicitly recommended reclassifying to `[Deployed]` because Petri has no production telemetry beyond "111 seeds × 36 dimensions" — it is an open-source auditing tool, not a runtime guard.
**Why it matters**: The whole `[Research]/[Deployed]/[Operational]` taxonomy is a readability gate; mistagging silently launders a research tool as production.
**Suggested fix**: Move `[Petri]` to `### [Deployed]` in §6, update §4 step 5 and §1 P4 tag labels accordingly.

### [Medium] §1 P3 ends with a sentence that cross-references agent-guardian-red-teaming, but the rest of §1 does not punt internal-construction questions cleanly (axis: 6 Novelty)
**Where**: §1 P3 ends "the internal construction of guardians is covered separately in agent-guardian-red-teaming." This is exactly the desired framing — but the "How to read this doc" preamble does not warn the reader off the overlapping topic (iter-2 Low #16 was never resolved).
**Suggested fix**: Add one sentence to "How to read this doc": "If you are designing the guardian itself rather than choosing where in the stack to deploy one, read agent-guardian-red-teaming first; that doc covers the internal evaluation and calibration of guardian models, while this doc covers the mechanism-selection layer above."

### [Medium] §1 P5 conflates two patterns into one (sandbox + permission registry) and double-cites the 84% figure (axis: 8 Synthesis)
**Where**: P1 already gives Claude Code's 84% number as the headline figure for OS-level isolation; P5 cites the same number for "sandbox-plus-permission-registry combination." The 84% is the same data point and should not anchor two patterns.
**Why it matters**: Reusing the headline number on two different patterns weakens each. The synthesis reader will reasonably wonder which pattern the 84% actually evidences.
**Suggested fix**: For P5, lead with the AWS Bedrock AgentCore Cedar "sub-millisecond policy evaluation" or InfoQ "<100 ms policy decision / ≤2% denial-rate / <30 s teardown" SLO numbers as the headline figure, and cite the 84% only as a secondary "tool registry contributes to approval-prompt reduction" comment.

### [Medium] No "patterns at a glance" entry for the WebInject / vision-channel injection threat — P6 covers it but the threat-class row in §2.2 is now distinct from text IPI (axis: 2 Coverage)
**Where**: §2.2 row 3 already separates "IPI via screenshots / web pages (Computer Use)" — good — but §1's at-a-glance table does not have a pattern dedicated to vision-channel quarantine. P6 mentions WebInject in the prose but the pattern is "structural-tagging" generally.
**Suggested fix**: Either rename P6 to make vision-channel scope explicit ("Tag every untrusted span; treat the vision channel as currently unsolved") or add a single bullet at the end of the at-a-glance table noting "vision channel is partially-addressed and an open structural problem (see §2.7)."

### [Low] §2.5 last sentence references §5 which is still TODO
**Where**: §2.5 ends "Measuring layer decorrelation empirically is an open methodology question (see §5)."
**Why it matters**: Trivial forward reference, but §5 is empty.
**Suggested fix**: Fill §5 with at least the open-question stub mentioning "monitor-classifier decorrelation eval" as a research question.

### [Low] TL;DR uses both percentage (23.6%) and absolute fraction (35.7% → 0% on four browser types) for the same source without explanation
**Where**: TL;DR bullet 4.
**Suggested fix**: Pick one anchor pair — leave 62%→23% (OpenAI) and 23.6%→11.2% (Anthropic) as the two headline numbers; drop "above 50%" from the second clause since it duplicates the same defeater point made in §2.5.

### [Low] Glossary entry for "Spotlighting" missing
**Where**: §2 Glossary.
**Why it matters**: Spotlighting is used 4× in body and is a Microsoft-specific term; readers landing on §1 will want a one-line definition.
**Suggested fix**: Add "**Spotlighting** — Microsoft's input-transform technique that marks untrusted document text (delimiters, base64, custom encoding) so the LLM can distinguish trusted instructions from quoted data."

## Top 3 priorities for iter 5

1. **Fill §6 annotated bibliography and resolve the 11 broken citation keys.** Without this, synthesize-readme cannot run. Add full annotations for all 32 existing entries (currently one-liners) plus 11 missing entries (CVE-2025-2713, CVE-2026-1386, CVE-2026-26030, Cedar-formal, AgentCore-Policy, MS-AGT, Patronus-Lynx, Bypassing-Control, Permit-MCP, Sondera-Cedar, Replit-defense). All source material is already in `new_findings_log.md` iter-3 block — this is mechanical promotion.
2. **Fill §2.6, §2.7, and §5.** §2.6 has the full numbers list in iter-3 findings; §2.7 has CaMeL/Spotlighting/MCP-OAuth/ACE/WebInject ready to anchor the trust-boundary taxonomy; §5 needs 4–6 open questions split between research (capability-system policy authoring, vision-channel structural defense, monitor-classifier decorrelation methodology) and engineering (monitor unit-cost telemetry, sandbox-escape postmortems on Cognition/Cursor microVMs).
3. **Replace §3 skeleton with the iter-3 numbers and split P5/P1 headline-citation overlap.** The comparison table should pick up AgentCore Cedar (sub-ms), AGT (sub-ms multi-language), InfoQ OPA gateway (<100 ms), NeMo (15–40 ms input rail + 2.1% throughput overhead + 3× worst case), SHADE-Arena AUC 0.87, EaE +16.8 pp.

If iter 5 closes the four Critical issues *and* the three High issues, iter 6 can stop. With four Criticals open at iter 4, **STOP_LOOP is not yet justified**.

## Convergence assessment

- **Iter-2 status**: 2 Critical / 6 High at iter 2 → iter 3 closed all 2 Critical and 4 of 6 High; iter 4 inherits 2 High (tag rubric inconsistency partial; monitor latency mostly closed) but adds 4 new Criticals from §2.6/§2.7/§3/§5 being still-empty TODO.
- **New gaps found this iter**: 11 unresolved body citations; §2.3 probabilistic-class sentence has 5-citation cluster; §2.5 forward-references an empty §5; §1 P1/P5 double-anchor the same 84% figure; Petri tag-rubric mismatch persists in §6.
- **Recommendation**: **continue.** We have 4 Criticals and 3 Highs open against the synthesize-readme gates. Earliest plausible STOP_LOOP is end of iter 5 if the three priorities above are executed; otherwise iter 6 with the 8-cap remaining. Iteration cap is 8 (high effort), currently at 4 — three iterations remain.

# Iter 5 Critique

Reviewer note: read `draft.md` fresh after sibling readability pass. §6 bibliography now fully populated (57 entries grouped Research/Deployed/Operational), §2.6/§2.7/§5 are filled prose, §3 comparison table is filled with iter-3 numbers and a 5th row for trust-domain tagging is still missing (but P6 covers it). The remaining open items are tactical (citation density, paragraph length, one orphaned key, the 84% double-anchor) rather than structural.

## Synthesis-skill gate audit

| # | Gate | Pass / Fail | Evidence |
|---|---|---|---|
| 1 | TL;DR is 3-5 plain bullets, NO citations | PASS | Lines 3-9: 5 bullets, zero `[Key]` citation tokens |
| 2 | "How to read this doc" preamble present | PASS | Line 11 header + paragraph; still no agent-guardian-red-teaming cross-reference but the framing is clear |
| 3 | "Patterns at a glance" table opens §1 | PASS | Line 17 header + 6-row table |
| 4 | ≥5 patterns in §1, each prose-led, ≥1 industrial source | PASS | 6 patterns (P1–P6), each with Anthropic/OpenAI/Microsoft/AWS/Cognition/Cursor sources |
| 5 | Glossary opens §2 | PASS | Line 66, ~24 entries — but no "Spotlighting" entry (iter-4 Low #18 unresolved) |
| 6 | Q1 threat matrix in §2.2 | PASS | Line 105: 9-row × 5-column matrix with 20 footnotes |
| 7 | Q7 when-to-use rubric in §4 | PASS | Lines 195-213: 6-step ordered checklist + composition heuristic |
| 8 | §3 comparison table present | PASS | Line 181: 5-row table with latency, FPR, ops complexity, headline bypass |
| 9 | §5 open questions present | PASS | Lines 217-231: 8 numbered questions |
| 10 | §6 annotated bibliography grouped [Research]/[Deployed]/[Operational] | PASS | Lines 235/260/289 |
| 11 | All 7 specific questions from research_status.md addressed | PASS | Q1 §2.2 / Q2 §2.3 / Q3 §2.4 / Q4 §2.5 / Q5 §2.6 / Q6 §2.7 / Q7 §4 |
| 12 | Industrial-citation ratio ≥30% | PASS | 35/57 = 61.4% (Deployed 26 + Operational 9 / 57) |
| 13 | ≤2 inline citations per sentence | **FAIL** | 8 sentences violate: lines 42, 56, 60, 119, 133, 205, 213, 227 (worst: line 42 has 6, line 133 has 5) |
| 14 | No level-3+ bullet nesting | PASS | Zero `^    -` or `^  -` lines |
| 15 | Paragraphs ≤5 sentences | **FAIL** | 8 prose paragraphs exceed: lines 44 (6), 56 (6), 62 (6), 157 (6), 159 (6), 167 (7); glossary (line 68, 24 sents) is structurally a definition list, excusable |
| 16 | Acronyms defined on first use | PASS | IPI, ASR, FPR, MCP, OPA, Cedar, gVisor, Firecracker, microVM, CaMeL, taint, capability all in glossary; defined inline where first used in body |
| 17 | Petri tag consistent | PASS | §6 line 264 places Petri under `### [Deployed]`; §1 P4 still tagged `[Tag: Operational]` — INCONSISTENCY (see Issue M3) |
| 18 | All body citation keys resolve to §6 | **FAIL** | `[Spotlighting]` (10 uses) has no §6 entry — only `[MS-Spotlighting]` (2 uses) exists. Other orphans in bib (10 entries never cited in body: AgentDojo, AgentSpec-applied, Extract-and-Evaluate, HiddenLayer-PolicyPuppetry, Intent-Aware-ZT, Llama-Guard-deploy, MCP-Universe, MCPGuard, Manus-E2B, OpenAI-Atlas) are *bibliography-only* — synthesize-readme may or may not flag |
| 19 | Every applied-practice claim tagged [Research]/[Deployed]/[Operational] | PASS | Each P1–P6 ends with `[Tag: …]` and rubric steps end with `[Operational]`/`[Deployed]`/`[Research]` |

**Result: 16 of 19 gates PASS, 3 FAIL.**

## Issues

### [High] `[Spotlighting]` is an unresolved citation key — 10 body uses, no §6 entry (axis: 1 Evidence quality)
**Where**: Lines 23, 26, 42, 44, 60, 62, 117 (footnote ³), 165 (no wait — line 165 uses `[Spotlighting]` indirectly via §2.6), and the §2.7 first paragraph references `[MS-Spotlighting]`. Body uses `[Spotlighting]`; §6 has `[MS-Spotlighting]` at line 268.
**Why it matters**: This is the single hard publish blocker remaining. synthesize-readme treats unresolved citations as fatal. Iter-4's "11 broken keys" was reduced to 1, but this 1 is the most-cited unresolved key in the whole doc.
**Suggested fix**: Either rename §6 entry `[MS-Spotlighting]` → `[Spotlighting]` and update the 2 uses of `[MS-Spotlighting]` to `[Spotlighting]`, OR replace all 10 `[Spotlighting]` uses in body with `[MS-Spotlighting]`. The former is one line of bib edit + 2 sed substitutions; the latter is 10 sed substitutions. Prefer renaming the bib key.

### [High] Citation-density rule violated in 8 sentences, worst at line 42 (6 inline cites) and line 133 (5 inline cites) (axis: 10 Readability)
**Where**: Lines 42 (P3 deployed-instances sentence with 6 citation keys in one clause), 56 (3), 60 (3), 119 (4), 133 (5 — same probabilistic-class sentence iter-4 flagged), 205 (3), 213 (3), 227 (3).
**Why it matters**: The ≤2 inline citations per sentence rule is a workspace-wide readability invariant; synthesize-readme is documented as enforcing it. Iter-4 flagged this and proposed an exact split for line 133 — the fix was not applied.
**Suggested fix**: Split each violating sentence as iter-4 proposed. Quickest patch is line 42 and line 133, which together account for 11 of the excess citations. Table cells are excluded from the rule, so the 3-citation table-cell concatenations in §1 are fine.

### [Medium] 8 prose paragraphs exceed the 5-sentence cap (axis: 10 Readability)
**Where**: Lines 44, 56, 62 (§1 patterns P3, P5, P6); 157, 159 (§2.5); 167 (§2.6).
**Why it matters**: Soft readability gate; each is one sentence over (6) except line 167 (7). The glossary (line 68) is technically 24 "sentences" but structurally a definition list, so excusable.
**Suggested fix**: Split each into two paragraphs at a natural pivot. The 6-sentence paragraphs only need one paragraph break; estimated ≤15 minutes total work. None are blocking.

### [Medium] §1 P4 tag mismatch with §6 Petri reclassification (axis: 1 Evidence quality)
**Where**: §1 P4 (line 50) ends ``[Tag: Operational]``; §6 line 264 places Petri under `### [Deployed]`. P4's tag derives from Operator-card (Operational) plus Petri (now Deployed), so labeling the *pattern* `[Tag: Operational]` is defensible because the dominant production exemplar is ChatGPT Agent's monitor. But the tag rubric used elsewhere is per-pattern-dominant-source; reader may infer Petri is Operational from this tag.
**Why it matters**: Trivial reader-confusion; not a publish blocker.
**Suggested fix**: Either leave as-is (the pattern is Operational because OpenAI's monitor is shipped) and add one sentence noting "Petri itself is `[Deployed]` not `[Operational]` — no production telemetry," or change P4 tag to `[Operational][Deployed]`.

### [Medium] 84% Claude-Code prompt-reduction figure is anchor in three places (P1, P5, §2.4 Claude Code, §2.6, §4 step 1) (axis: 8 Synthesis)
**Where**: Lines 21 (P1 table), 25 (P5 table), 32 (P1 body), 56 (P5 body, calls it "the most-cited operational figure"), 143 (§2.4), 165 (§2.6), 196 (§4 step 1).
**Why it matters**: Iter-4 Medium #M5 flagged P1/P5 double-anchor; suggested giving P5 a different headline (AgentCore Cedar sub-ms or InfoQ <100 ms). Iter-5 readability pass did NOT split — P5 still uses 84% as the lead number in both table and body. The figure is sound but reusing the same data point as the lead for two distinct patterns weakens each.
**Suggested fix**: For P5, lead with InfoQ OPA gateway `<100 ms decision / ≤2% denial budget` or AGT `sub-ms per call` as the headline; demote 84% to a secondary "tool registry contributes to approval-prompt reduction" mention.

### [Medium] Glossary missing "Spotlighting" entry (axis: 10 Readability)
**Where**: §2 glossary lines 68-91; "Spotlighting" is used 10× in body and not defined.
**Why it matters**: Iter-4 Low #18 flagged this; not addressed. Spotlighting is a Microsoft-specific technique a reader will not know without context.
**Suggested fix**: Add one entry: **Spotlighting** — Microsoft's input-transform technique that marks untrusted document text (delimiter, base64, custom encoding) so the LLM can distinguish trusted instructions from quoted data.

### [Low] "How to read this doc" still lacks cross-reference to agent-guardian-red-teaming (axis: 6 Novelty)
**Where**: Line 13. Iter-2 Low #15 and iter-4 Medium #M4 both flagged this; still unresolved.
**Suggested fix**: Append one sentence to the "How to read this doc" preamble: "If you are designing the guardian itself rather than choosing where in the stack to deploy one, read agent-guardian-red-teaming first."

### [Low] 10 bibliography entries are orphan (never cited in body) (axis: 1 Evidence quality)
**Where**: `[AgentDojo]`, `[AgentSpec-applied]`, `[Extract-and-Evaluate]`, `[HiddenLayer-PolicyPuppetry]`, `[Intent-Aware-ZT]`, `[Llama-Guard-deploy]`, `[MCP-Universe]`, `[MCPGuard]`, `[Manus-E2B]`, `[OpenAI-Atlas]`.
**Why it matters**: These are "extra reading" rather than broken refs; some (Extract-and-Evaluate, HiddenLayer) are even referenced in §2.5 / §6 text but only as prose mentions, not as `[Key]` citations. synthesize-readme is unlikely to reject for this; the bibliography reads as deliberately curated rather than orphaned.
**Suggested fix**: Either add inline body cites (`[OpenAI-Atlas]` belongs in §2.4 ChatGPT Agent paragraph; `[Extract-and-Evaluate]` belongs in §2.5; `[HiddenLayer-PolicyPuppetry]` belongs in §2.7 incident timeline) or remove from bib. The first option is preferable — these are good citations being underused.

## Severity summary
- Critical: 0
- High: 2 (broken `[Spotlighting]` key + citation-density rule violated 8×)
- Medium: 4
- Low: 2

## Convergence assessment

Iter-4 status: 4 Critical / 3 High → iter 5 closed all 4 Critical and 2 of 3 High; the remaining issues are 0 Critical and 2 High. Per the critique-loop diminishing-returns rule (2+ rounds without Critical/High issues triggers STOP_LOOP), we are at 1 round of Critical-zero (this iter) but 2 Highs remain. Both Highs are tactical and *mechanical to fix* — a single sed-style edit closes the `[Spotlighting]` key, and the citation-density split is the exact fix iter-4 already specified for line 133. The 4 Mediums are similarly tactical.

The substantive research and synthesis is converged: all 7 specific questions are addressed, all 5 mandatory README sections are filled, industrial-citation ratio is 61.4% (more than 2× the floor), and the §1 patterns + §2.2 matrix + §4 rubric are publishable artifacts. The remaining defects are *not* evidence gaps or coverage gaps; they are residual readability cleanup that synthesize-readme should handle, or that one short iter-6 cleanup pass would close in <30 minutes.

## Recommendation

**Continue with iter 6 (one cleanup pass)**. Rationale: two High issues remain, one of which (`[Spotlighting]` unresolved key) is a hard publish blocker for synthesize-readme even though it is a one-line fix. The diminishing-returns rule requires 2+ rounds with no Critical/High before STOP_LOOP; this is round 1 of that streak. Iter 6 should be a focused 30-minute cleanup — rename `[MS-Spotlighting]`→`[Spotlighting]` in §6, split lines 42 and 133, add the Spotlighting glossary entry, add one cross-reference to agent-guardian-red-teaming, fix the 84% P5 anchor. If iter-6 closes those, **STOP_LOOP at end of iter 6** is justified and synthesize-readme can run. We are at iteration 5 of an 8-cap high-effort run; ample budget remains.
