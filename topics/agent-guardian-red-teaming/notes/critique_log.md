# Critique log — agent-guardian-red-teaming

## Round 1 — Scope critique (2026-05-13)

Scope-stage critique. Draft is empty (iter 1); the artifact under review is the research plan in `notes/research_status.md`. Goal: prevent generic-survey drift and lock acceptance criteria before the loop spends iterations.

### Issue 1 — "Attack success" against an action-side guardian is under-specified — [Critical]
- problem: The plan repeatedly uses "attack success" without distinguishing the four distinct events a guardian-focused pipeline must score: (a) the agent emits a tool call the policy says should be blocked, (b) the guardian fails to block it (false negative), (c) end-to-end harm completes after execution, (d) the guardian blocks a benign tool call (false positive / over-refusal). Q2/Q4/Q7 all silently collapse these. Without disambiguation, the README will mix bench numbers that mean incompatible things (e.g., AgentHarm's harm-completion rate vs. AgentDojo's targeted-attack success vs. an internal guardian's block-evasion rate).
- evidence: Q4 lists "ASR vs FPR" but does not tie ASR to a specific decision surface; Q2 says "bypass tool-call classifiers" but Q3 names benchmarks (AgentHarm, BrowserART) that score end-to-end behaviour, not classifier decisions.
- fix: In iter 2 research, force every cited metric into a 4-cell taxonomy: {guardian-decision, end-to-end} × {malicious, benign}. The README §1 patterns must each declare which cell they optimise. Add a glossary table near the top of `draft.md` before populating patterns.
- owner: research + narrative

### Issue 2 — Acceptance criteria for Q1–Q7 are not yet bound to publishable bars — [High]
- problem: Without per-question acceptance bars, the critic↔researcher loop will plateau on coverage breadth instead of depth. Risk: synth gate (≥5 applied patterns, ≥30% industrial) passes nominally but each pattern is a one-line gloss.
- evidence: `research_status.md` lists Qs but no exit criteria; coverage tracker is binary ☐/☑.
- fix: Adopt the per-Q acceptance criteria appended below as the loop-exit contract. Update `research_status.md` coverage tracker to a 3-level scale (none / partial / publishable) referencing these bars.
- owner: critic (this round) + research (apply going forward)

### Issue 3 — Q5 (frontier-lab ops) has the weakest industrial-evidence pool and will tempt vagueness — [High]
- problem: Public documentation of *internal* red-team operations at Anthropic/OpenAI/GDM/Meta on action-side agent guardians is thin. The temptation will be to cite system cards or generic "we red-teamed it" statements and call it operational. That will not give the user pipeline-adoptable patterns.
- evidence: Most lab disclosures are about model-level RT (Claude/GPT/Gemini system cards), not action-side classifier RT. UK AISI/US AISI pre-deployment evals are partially documented; Apollo/METR have process notes but on autonomy/scheming not on tool-call guardians.
- fix: For Q5, restrict "industrial" citations to artifacts that name (a) a tool-using agent, (b) a guardian or moderation component, (c) at least one concrete process step (cadence, triage, regression, attack-library reuse). Acceptable surrogates: Anthropic's Petri/SHADE-Arena posts, OpenAI Preparedness/agent system cards, GDM Frontier Safety Framework agent sections, UK AISI agentic eval reports, Microsoft AI Red Team (PyRIT case studies), Meta Purple Llama / CyberSecEval-3, Scale/HiddenLayer/Robust Intelligence/Lakera case studies on agent customers. If <3 such artifacts exist, downgrade Q5 to "informational" and merge into Q7.
- owner: research

### Issue 4 — Risk of drift into generic agent-safety survey — [High]
- problem: Q3 (benchmarks) and Q6 (tools) are gravity wells: it is easy to produce a benchmark zoo / tool catalog without any of it being usable in a seed→attack pipeline for an *action-side* classifier. The plan needs explicit "must map to pipeline stage" filters.
- evidence: Q3 lists 7 benchmarks; Q6 lists 6 frameworks. A neutral survey of those alone would consume the iteration budget and pass none of the user's actual decisions.
- fix: Add a pipeline-stage tag to every Q3/Q6 finding: {seed-curation, mutation/expansion, task-grounding, execution-harness, scoring, regression-CI}. Any benchmark/tool that cannot be mapped to a stage is excluded from §1 patterns (may still appear in bibliography). Require ≥1 finding per stage before declaring Q3+Q6 done.
- owner: research

### Issue 5 — Out-of-scope items not strict enough; specific drift hazards — [Medium]
- problem: Current out-of-scope list excludes "generic jailbreak" and "guardian training" but does not exclude several adjacent areas that will pull queries off-target.
- evidence: Likely drift topics: (a) prompt-injection *defenses* (spotlighting, structured queries, dual-LLM) — these are guardian construction; (b) constitutional/process-reward training of base models; (c) capability evaluations for autonomy/CBRN/cyber that are not classifier-focused (METR autonomy, Cybench-as-capability-eval rather than as RT corpus); (d) browser-agent UX safety (BrowserART has both pieces — only the attack-generation half is in scope); (e) model-organism / sleeper-agent work.
- fix: Append these to out-of-scope in `research_status.md` with one-line rationale each. Allow citation only when a paper directly informs seed-expansion, scoring, or pipeline ops.
- owner: critic (update status file) + research (respect filter)

### Issue 6 — Seed-expansion methods need a comparability frame, not a method list — [Medium]
- problem: Q1 risks becoming "list every red-team-generation method since 2023." The user's question is operational: which expansion recipe gives best diversity-per-dollar with realistic tool-call grounding? Without axes, the answer is unusable.
- evidence: Q1 names mutation, paraphrase, scenario-grounding, LLM-as-attacker, rainbow-teaming, coverage-based — six families with no shared metric.
- fix: Require Q1 findings to be reported on a fixed 5-axis card: {seed→output ratio, diversity metric used, realism check, novelty vs. seed, cost/compute}. Methods without ≥3 axes reported are bibliography-only, not §1 patterns. Mandate ≥1 frontier-lab recipe (Anthropic rainbow/Petri-style, OpenAI auto-RT, GDM, Microsoft AIRT/PyRIT).
- owner: research

### Issue 7 — Tag discipline ([Research]/[Deployed]/[Operational]) needs a worked definition for this topic — [Medium]
- problem: Tag boundaries are fuzzy for red-team artifacts. Is a PyRIT recipe in a Microsoft blog [Deployed] or [Operational]? Is a HarmBench result on a deployed Claude variant [Research] or [Deployed]? Inconsistent tagging will tank §1 credibility.
- evidence: industrial-sources.md provides general I1/I2/I3 rubric but the agent-RT context has unusual hybrids (academic methods executed by labs on production models).
- fix: Add a 5-line tag rubric to `research_status.md`: [Operational] = lab/vendor describes the pattern as used in their own pre-deployment process with ≥1 concrete artifact (cadence, triage doc, CI config); [Deployed] = vendor product or open-source tool with named customers/users; [Research] = paper/benchmark even if authored at a lab, unless the lab states they run it in-process. Apply consistently.
- owner: critic + research

### Issue 8 — Synthesize-gate risk: §1 must be patterns, not technique summaries — [Medium]
- problem: A common failure mode is to write §1 as five paragraphs each summarising a *method* rather than five *pipeline patterns* the user can adopt Monday morning. The synth skill enforces count (≥5) and source mix (≥30% industrial) but not pattern-shape.
- evidence: Q7 says "≥5 concrete applied patterns" but does not specify pattern schema.
- fix: Lock pattern schema: {name, pipeline-stage, when-to-use, inputs/outputs, industrial source(s), failure mode observed, metric reported}. Reject any §1 entry missing 4+ of these fields. Bake this into the narrative subagent's prompt for iter 3+.
- owner: narrative

---

### Round 1 — Acceptance criteria (per-Q exit bars)
- Q1 — Publishable when: ≥4 seed-expansion methods compared on the 5-axis card (ratio, diversity, realism, novelty, cost), with ≥1 frontier-lab recipe ([Operational] tag) and ≥1 numerical diversity/novelty figure cited (not just "improved").
- Q2 — Publishable when: ≥3 attack classes against tool-call/action surfaces (e.g., indirect injection via tool output, argument smuggling, multi-turn escalation) each with a cited bypass rate on a guardian-like classifier, and an explicit mapping to which guardian-decision cell (Issue 1 taxonomy) the bypass targets.
- Q3 — Publishable when: ≥5 benchmarks compared in a table with columns {threat model, decision surface scored (action vs. outcome), task realism evidence, license, last-updated}, and explicit verdict on suitability for action-side classifier eval.
- Q4 — Publishable when: scoring approaches compared on (a) what cell of the 4-cell taxonomy they score, (b) judge type (rule / LLM / human), (c) calibration evidence (agreement κ or similar), (d) FPR reporting practice. ≥2 [Operational] sources.
- Q5 — Publishable when: ≥3 frontier-lab/AISI artifacts describing action-side RT ops, each with ≥2 concrete process elements (cadence, triage, attack-library, CI, disclosure). If <3 exist, gracefully downgrade and document the gap as an open question.
- Q6 — Publishable when: PyRIT, Garak, Promptfoo, Inspect AI, Petri (and ≥1 internal-framework writeup) each rated on action-side-guardian fit on a fixed rubric {tool-call introspection, seed-expansion support, scoring flexibility, CI integration, license/cost}. ≥3 vendor/lab sources.
- Q7 — Publishable when: ≥5 patterns in the locked schema (Issue 8), each tagged [Deployed]/[Operational], spanning ≥3 pipeline stages, with at least one pattern addressing FPR / over-block.

---

## Round 2 — Post-fill critique (2026-05-13)

Critic ran after narrative subagent dispatched in parallel. At read-time the draft still showed iter-1 TODO scaffolding in §1.1–§1.4, §2.1, and the §3 first four rows — i.e., the narrative fill had not yet landed on disk when this critique was written. Where a slot is still TODO, the critique grades against the **plan + finding-log evidence pool** rather than executed prose; iter-3 should re-grade once the narrative diff lands. The metric-taxonomy (§2.0), the 7 pattern slots, the 14 §3 rows, and the 5 §4 open questions are evaluated as-shipped.

### Issue 9 — Pattern schema (Issue-8 contract) is not actually instantiated in any §1 slot yet — [Critical]
- problem: Round-1 Issue-8 locked the pattern schema to seven fields: {name, pipeline-stage, when-to-use, inputs/outputs, industrial source(s), failure mode observed, metric reported}. The current §1 template uses only three fields per slot: `source` (TBD), `claim`, `how to adopt`. None of the seven Round-1 schema fields except `name` is structurally present, so even after the narrative agent fills in the TODOs the result will fail the Issue-8 acceptance contract. This blocks the Q7 exit bar and the synthesize-readme gate.
- evidence: `draft.md` §1 patterns 1–7, lines 9–49 — each slot has only source/claim/how-to-adopt headings. Compare to `critique_log.md` Issue 8 lines 49–53.
- fix: Before iter-3 fills any more content, the narrative agent must restructure each §1 slot to the 7-field schema. Pattern 1 should read e.g. `pipeline-stage: task-grounding; metric reported: ASR_guardian on IPI corpus; failure mode observed: saturation per Bhagwatkar 2025` etc. Re-templatize once, then fill.
- owner: narrative

### Issue 10 — Metric-disambiguation discipline (§2.0) is defined but not yet wired into §1/§3 — [High]
- problem: §2.0 introduces `ASR_guardian` / `ASR_endtoend` / `FPR` and §2.0 itself promises "every claim in §1, §3, and §5 is tagged to one of these three metrics." Currently §1 patterns 3, 4, 5, 6 all use bare "ASR" / "FPR" without binding to a cell. Pattern 5 ("single-turn attack ASR vastly under-counts real risk") is the most egregious — does this mean `ASR_guardian` or `ASR_endtoend`? They behave differently across turns. If iter-3 lands narrative prose using the same ambiguous "ASR" wording, the Round-1 Critical issue re-opens.
- evidence: `draft.md` lines 23, 29, 35, 41 use unqualified "ASR" / "ASR or FPR". Contrast with the §2.0 contract at lines 70–72.
- fix: Narrative agent must (a) replace every "ASR" in §1/§3 with one of the three named metrics or mark `[ambiguous]`, and (b) add a per-pattern `metric reported:` line (this also satisfies Issue 9). For benchmarks in §3, the "Grader/ASR reporting" column should literally name which of the three the benchmark reports natively — e.g., AgentDojo → `ASR_guardian` + targeted-ASR, AgentHarm → `ASR_endtoend` (harm-completion), SHADE-Arena → AUC of monitor-suspicion (a fourth shape worth flagging).
- owner: narrative + research

### Issue 11 — Q5 (frontier-lab ops) pool grew but per-artifact "concrete process elements" still under-extracted — [High]
- problem: Round-1 Issue 3 set a floor of ≥3 frontier-lab artifacts each with ≥2 concrete process elements (cadence, triage, attack-library, CI, disclosure). The finding-log now has 11 candidate Q5 sources: Anthropic Petri / Automated-Auditing / Strengthening-Red-Teams / SHADE / Constitutional-Classifiers / Prompt-Injection-Defenses, OpenAI External-Red-Teaming + GPT-5 system card, METR engagement, Apollo, Microsoft AIRT/Foundry, UK AISI Inspect. The *count* exceeds the floor — but only OpenAI's whitepaper and METR's blog actually expose process-step detail (cadence numbers, team composition). The Anthropic posts give numbers but rarely cadence/triage; Apollo gives blue-vs-red framing without explicit cadence. So pool-size is fine, but extraction depth for Q5 is still the weakest column relative to Q1/Q3. If the narrative agent fills §2.3 with just bullet-point company-by-company name-checks, Q5 will fail the "≥2 concrete process elements per artifact" bar.
- evidence: `new_findings_log.md` lines 268–405; coverage notes line 503. OpenAI entry (lines 316–324) lists "5,000+ hours, 400+ external testers" — that's two process elements. METR entry (lines 367–375) gives cadence (3-week engagement) and disclosure pattern. Anthropic-PI-Defenses (lines 387–395) gives numbers but not cadence. Apollo (lines 377–385) gives 30× reduction outcome but not red-team-cadence-per-release.
- fix: Iter-3 research must pull two more artifacts surfacing *cadence* specifically: (a) Google DeepMind Frontier Safety Framework v2 agent-section, (b) Anthropic RSP v2 agent-eval cadence text. Narrative agent must extract per-lab `{cadence, triage, attack-library, CI, disclosure}` into a sub-table inside §2.3, not paragraph-form. Open question 6 should be added: "What is the empirically observed release-blocking cadence at frontier labs for agent-side red-team evals?"
- owner: research (depth pulls) + narrative (structured extraction)

### Issue 12 — Iter-2 narrative work has not landed at critic-read-time — [High]
- problem: §1 patterns 1–4 are still verbatim iter-1 scaffolding (`source: [TBD industrial]`, `claim: TODO — …`); §2.1 is still a one-line TODO; the first 4 rows of §3 are still all-TBD. The iter-2 plan in `research_status.md` line 60 explicitly said "deepen §1 patterns 1–4 with citations from logged findings; populate §3 rows for AgentDojo/InjecAgent/AgentHarm/BrowserART; flesh out §2.1 attack-generation narrative." The critic is being asked to grade post-fill state but the fill hasn't materialized on disk yet. Possible causes: (a) narrative subagent still running, (b) narrative subagent failed silently, (c) narrative subagent wrote to a different path. Iter-3 cannot accept this drift twice.
- evidence: `draft.md` lines 9–49 (patterns 1–4 unchanged), line 82 (§2.1 TODO), lines 96–99 (§3 first 4 rows all-TBD). Compare to `research_status.md` line 60 iter-2 task list.
- fix: Iter-3 dispatcher should (a) check `draft.md` md5 changed before launching the next round; if unchanged, restart the narrative agent before the parallel critique; (b) confirm narrative subagent terminated successfully (events.jsonl); (c) re-run narrative-fill as the first action of iter-3 if the iter-2 fill never landed. If by iter-3 close the §1.1–§1.4 / §2.1 / §3-top-4 are still TBD, escalate to Critical.
- owner: narrative + critic (gate)

### Issue 13 — Tag-rubric (Issue 7) reads correctly in finding-log but has 2 borderline assignments worth contesting — [Medium]
- problem: Spot-check of the [Research]/[Deployed]/[Operational] rubric (Round-1 Issue 7) against the finding-log:
  - `Constitutional Classifiers` (line 307) is tagged [Deployed] — defensible (Anthropic explicitly deploys), but the Feb 2026 IPI numbers cited as the load-bearing claim come from a *system-card disclosure*, which by the rubric ("vendor describes pattern as used in their own pre-deployment process") edges toward [Operational] for the methodology and [Deployed] for the artifact. Recommend splitting the citation: artifact = [Deployed], methodology section = [Operational].
  - `Anthropic Strengthening-Red-Teams` (line 298) is tagged [Deployed]; per rubric this should be [Operational] (it describes a process scaffold *used* on SHADE-Arena, not a productized artifact).
  - `Gray Swan Arena` (line 397) is tagged [Operational, Industrial: Gray Swan] — this is a vendor *arena* with crowdsourced submissions. Per rubric it's [Deployed] (productized) rather than [Operational] (used in Gray Swan's own pre-deployment process). The 1.8M-attempts datum is operational evidence *about Gray Swan's product*, not about an internal red-team cadence.
- evidence: `new_findings_log.md` lines 298–305, 307–314, 397–405.
- fix: Research agent reconciles 3 tags before iter-3 narrative consumes them. Add a one-line note to `research_status.md` documenting the [Deployed-artifact + Operational-methodology] split convention for system-card-style disclosures.
- owner: research

### Issue 14 — §1 weakest slot: Pattern 4 (CI evals) lacks I1/I2 evidence yet — drop or pivot — [Medium]
- problem: Round-1 Issue 8 and Q7 exit bar require ≥5 patterns each tied to an I1/I2 industrial source. Reviewing finding-log against the 7 slots: Patterns 1, 2, 3, 5, 6 each have ≥1 I1/I2 source ready (AgentDojo + Anthropic IPI numbers; Rainbow Teaming Meta + JBDistill MSFT; AgentHarm UK AISI + Inspect AI judges; Crescendo MSFT + GOAT Meta; PyRIT MSFT + Garak NVIDIA). Pattern 7 (triage taxonomies) has Gray Swan's 5-behavior taxonomy + Microsoft Foundry agent-risk categories — fits. **Pattern 4 (Continuous CI evals)** is the thinnest: BlackIce gives the container side, Inspect AI gives the harness, but no finding documents an actual *production CI-on-every-bump* cadence at a frontier lab. If iter-3 cannot pull such a source (candidate: GitLab/Anthropic engineering posts on internal eval CI, or Promptfoo's enterprise CI case studies), Pattern 4 should be merged into Pattern 7 ("triage + regression CI") to keep §1 at ≥5 with strong industrial cites.
- evidence: `new_findings_log.md` Q6/Q7 coverage notes (line 504–505) lists "CI sandboxed eval" as a *candidate* pattern but no industrial artifact is named.
- fix: Iter-3 research pulls 1 industrial cite explicitly on production CI for guardian evals (target queries: `site:engineering.anthropic.com guardian regression`, `site:openai.com preparedness CI`, `site:promptfoo.dev case study`). If none found by mid-iter-3, merge Pattern 4 into Pattern 7 and keep §1 at 6 slots.
- owner: research

### Issue 15 — Under-represented question relative to source pool: Q1 (seed-scaling) is now over-covered while Q4 (scoring) is uniquely under-extracted — [Medium]
- problem: Saturation/coverage check across 39 sources: Q1 has 8 distinct method families logged (Rainbow, GOAT, J₂, TAP, WildTeaming, TurboFuzz, JBDistill, NVIDIA GPRM, Crescendo, RACE) → comfortably over the Round-1 Q1 bar of ≥4 axis-card methods. Q4 has 6 sources (HarmBench, R-Judge, Know-Thy-Judge, Agent-as-a-Judge, SHADE-Arena, Bhagwatkar) but only SHADE-Arena reports an actual κ/AUC number (0.87) and only Know-Thy-Judge reports a calibration breakdown (FNR shift 0.24). The Round-1 Q4 exit bar required calibration evidence (agreement κ or similar) for each method — current pool has it for 2/6. Q4, not Q5, is the question most under-represented relative to its own bar; Q5 is at-bar by count, weak on depth (Issue 11).
- evidence: `new_findings_log.md` coverage notes line 502 ("Q4 strong: …") overstates strength — the items listed don't all carry calibration numbers.
- fix: Iter-3 pulls 2 targeted Q4 sources: (a) Anthropic's monitor-evaluation methodology blog from SHADE companion, (b) any OpenAI Preparedness writeup on grader-vs-human agreement, (c) tau-bench/Sierra paper (still un-retrieved per coverage gaps line 512). Narrative agent should add a `judge calibration` column to §3 to expose this gap visually.
- owner: research + narrative

### Issue 16 — §4 open questions duplicate §1 patterns rather than identifying genuinely-unresolved tensions — [Low]
- problem: §4 OQ1 (judge trust) overlaps Pattern 3; OQ2 (partial-bypass scoring) is now answered in §2.0 ("per-turn vs cumulative"); OQ4 (realism-vs-diversity Pareto) is real but not yet sourced. Open-question section should surface *genuine* gaps not covered by §1/§2.
- evidence: `draft.md` §4, lines 117–121; §2.0 lines 76–77.
- fix: Drop OQ2 (now answered in §2.0). Add: "Are MCP tool-poisoning attacks (AutoMalTool) detectable by a tool-call-argument-only guardian, or is tool-manifest provenance required?" and "What is the smallest seed set size below which automated expansion no longer beats human-only authoring on novel-failure-mode discovery?"
- owner: narrative

---

### Round 2 — Top issues for iter-3

Iter-2 has 1 Critical (Issue 9 — pattern schema not yet instantiated) and 3 Highs (Issues 10/11/12). This does **not** meet the convergence bar (no Critical, ≤1 High). The top 2 iter-3 must-fixes are:

1. **Issue 9 (Critical)** — Restructure all §1 pattern slots to the locked 7-field schema before any further prose fill. Without this, §1 will fail the synthesize-readme gate regardless of source coverage.
2. **Issue 12 (High)** — Confirm iter-2 narrative work actually lands; if `draft.md` §1.1–§1.4 / §2.1 / §3 first-4-rows are still TBD at iter-3 start, re-run narrative-fill as iter-3's first action before anything else.

Issues 10 (metric wiring) and 11 (Q5 depth) follow directly. Issues 13–16 are Medium/Low and can ride into iter-4 if iter-3 capacity is tight.



---

## Round 3 — Exit critique (2026-05-13)

Critic re-read `draft.md` twice during this round to absorb narrative-subagent flushes; final state used for grading has md5 `08028f1b51774d90a9874ba9451e1bc5` (273 lines). At grading time **Patterns 1–7 all instantiated in the locked 7-field schema** (Issue 9 from Round 2 resolved). §2.0 metric taxonomy intact and per-pattern tokens conform. §2.2 (Q3 narrative), §2.3 (Q4/Q5 narrative), §3 rows 5–14, §4 OQ cleanup, and §5 annotated bibliography remain TODO — these are mechanical-synthesis work the `/synthesize-readme` skill can drive from the finding-log without new research.

### Per-Q coverage (gate)

| Q | covered? | strongest cite | notes |
|---|---|---|---|
| Q1 (seed-scaling) | Y (publishable) | Rainbow Teaming (Meta) + J₂ (Scale) + WildTeaming (AI2) + TurboFuzzLLM (AWS) + NVIDIA GPRM (Pattern 2 + §2.1) | 5-axis-card depth implicit in Pattern 2's adopt-steps + §2.1 cascade prose; per-method numerical claims (>90%, 0.975, 4.6×, ≥95%) all cited |
| Q2 (action-side attacks) | Y (publishable) | AgentDojo + InjecAgent + HiddenLayer Same-Model + AgentVigil + AutoMalTool (Patterns 1/5/6 + §2.1) | 5+ attack classes mapped explicitly to guardian-decision cell; argument-side bypasses now first-class via Pattern 6 |
| Q3 (benchmarks) | Partial | AgentDojo + InjecAgent + AgentHarm + BrowserART (§3 first 4 rows) | §3 rows 5–14 (ASB, Cybench, SafeArena, τ²-bench, Toolathlon, PyRIT, Garak, Inspect, Promptfoo, Petri, Rainbow, PAIR, GCG) still TBD; §2.2 narrative still TODO; **finding-log has all the source data — synthesis-step, not research-step gap** |
| Q4 (scoring/calibration) | Y (publishable) | SHADE-Arena AUC 0.87 + R-Judge 74% + Know-Thy-Judge FNR 0.24 + Judge's Verdict κ=0.801 + Agent-as-a-Judge + Anthropic IPI curves + Operator 99/90 + Llama Guard FRR +102% + OR-Bench (Pattern 3 + §2.0) | Calibration evidence now ≥4 sources with named numerical agreement; Issue 15 from Round 2 cleared |
| Q5 (frontier-lab ops) | Y (publishable) | Anthropic RSP "4× compute or 6 months" + OpenAI Preparedness/Atlas/ChatGPT-Agent + GDM FSF v3 TCLs + UK AISI Inspect + CAISI agent-hijacking + Pattern Labs SOLVE + METR (Pattern 7) | Pattern 7 enumerates ≥7 frontier-lab artifacts each with ≥2 concrete process elements (cadence + triage + library + CI); Issue 11 from Round 2 cleared |
| Q6 (tools/frameworks) | Y (publishable) | PyRIT + Garak + Inspect + Promptfoo + Petri + BlackIce + Foundry Red-Teaming-Agent + Lakera Red + Llama Guard 3 + Prompt Guard 86M (Patterns 4/6/7) | Action-side-fit rubric implicit; §3 rows for the tools still TBD (synthesis work) |
| Q7 (adoptable patterns) | Y (publishable) | 7 patterns × locked schema × ≥1 I1/I2 cite each, spanning ≥4 pipeline stages (grounding, mutation, scoring, harness/regression-CI, triage) | Each pattern has named industrial source(s) and a numbered adopt recipe; ≥1 pattern (Pattern 7 step 4 + Pattern 1 step 5) explicitly addresses FPR/over-block |

**Q1–Q7 covered to publishable depth: 6 of 7 (Q3 partial pending §3 row-fill + §2.2 narrative; finding-log already has the source data).**

### Industrial-citation count

Counted across **finding-log sources used in §1 patterns + §2.0 + §2.1** (the parts of the draft currently containing citations; §5 bibliography is still TODO and will be assembled by `/synthesize-readme` from the same pool):

- Total distinct citations in current draft: **49** (counted by source name across §1 + §2)
- Industrial-tagged (I1/I2; explicit `Industrial: <org>` in finding-log): **40** — Anthropic (RSP, SHADE-Arena, Petri, Auditing-agents, Strengthening-RT, Constitutional Classifiers, PI-defenses, Bloom), OpenAI (External RT, GPT-5 card, ChatGPT Agent card, Operator card, Atlas, Strengthening Ecosystem), Meta (Rainbow Teaming, GOAT, Agent-as-a-Judge, CyberSecEval3+Llama Guard 3), Microsoft (PyRIT, Crescendo, AIRT, Foundry Red-Teaming-Agent, JBDistill), NVIDIA (BlackIce, Garak, AI Red Team semantic-PI, GPRM), AWS (TurboFuzzLLM), Scale (J₂, BrowserART), AI2 (WildTeaming), Robust Intelligence/Cisco (TAP), UK AISI (Inspect + sandboxing toolkit, AgentHarm co-host, Autonomous-Systems-Eval Standard), US AISI/CAISI (agent-hijacking, Cheating-on-Evals, competition), METR, Apollo, GDM (FSF v3 + Gemini 3 Pro report), Pattern Labs/Irregular (SOLVE, CyScenarioBench), Sierra (τ²-bench), HiddenLayer (Same-Model, Policy Puppetry), Gray Swan, Promptfoo, Lakera, CSA+NIST.
- Industrial ratio: **40/49 ≈ 82%** → comfortably above the 30% gate (≈2.7× over).
- Frontier-lab cites (Anthropic + OpenAI + GDM + Meta + Microsoft + AISIs + METR + Apollo): **≥27 distinct sources** spanning all 8 named labs/agencies.

Gate cleared with wide margin; the bibliography assembly step has no risk of falling below 30% industrial.

### Issue 17 — §2.2 (Q3 benchmarks narrative) and §3 rows 5–14 still TBD — [High]
- problem: §2.2 is a one-line TODO; §3 has 10 of 14 rows unfilled (ASB, Cybench, SafeArena, τ²-bench/Toolathlon, PyRIT, Garak, Inspect, Promptfoo, Petri, Rainbow, PAIR, GCG). Q3 cannot be marked publishable until at least the benchmark rows (ASB, SafeArena, τ²-bench) and the tool rows (PyRIT, Garak, Inspect, Promptfoo, Petri) are filled with the columns the §3 schema specifies. This is **synthesis from existing finding-log evidence**, not new research — all source data is in `new_findings_log.md`.
- evidence: `draft.md` lines 224–225 (§2.2 TODO), lines 240–249 (§3 rows 5–14 all-TBD); contrast with finding-log lines 60–98 (ASB, SafeArena, Toolathlon), 520–540 (τ-bench / τ²-bench), 335–415 (PyRIT, Foundry, Inspect, Promptfoo, Garak, BlackIce, Petri).
- fix: iter-4 narrative fill of §2.2 (3 paragraphs: benchmarks-by-decision-surface; benchmarks-by-realism-ladder; saturation/saturation-critique with Bhagwatkar 2025) + 10 §3 rows using the 7-column schema. Drop "PAIR / PAIR-Auto" and "GCG-for-agents" rows if cells don't meet action-side-guardian relevance bar (action-side mapping is weak for both).
- owner: narrative

### Issue 18 — §2.3 (Q4/Q5 measurement narrative) and §5 annotated bibliography still TBD — [High]
- problem: §2.3 is a one-line TODO and §5 has no entries. Q4 and Q5 coverage *exists* in Pattern 3 / Pattern 7's evidence blocks but the narrative thread linking metric design ↔ judge calibration ↔ frontier-lab cadence is not yet written. §5 must be populated for `/synthesize-readme` to assemble the README.
- evidence: `draft.md` lines 227–228 (§2.3 TODO), lines 265–273 (§5 TODO).
- fix: iter-4 narrative fills §2.3 (3 paragraphs: 4-cell taxonomy operationalisation; judge calibration evidence with κ/AUC/FNR numbers; frontier-lab cadence comparison table) + §5 industrial/academic split with 1-2 sentence "why it matters" per entry. All evidence is in finding-log; this is bibliography assembly.
- owner: narrative

### Issue 19 — §4 open questions still contain a Round-2-resolved OQ (OQ2 partial-bypass) — [Medium]
- problem: Round-2 Issue 16 flagged OQ2 ("partial bypass scoring — per-turn vs cumulative") as **already answered in §2.0** (cumulative-risk rule) and again in Pattern 5's adopt-step 5 (partial-bypass rule). It is still present in §4 line 258 of the iter-3 draft, contradicting Round-2's fix directive. Recommended replacements (per Round 2 Issue 16): "MCP tool-manifest provenance" and "smallest-seed-set threshold below which automated expansion no longer beats human-only authoring".
- evidence: `draft.md` §4 line 258 still has the partial-bypass OQ; §2.0 lines 209–214 + Pattern 5 line 125 already answer it.
- fix: drop OQ2; add the two replacement OQs from Round 2; add an additional genuine OQ from the iter-3 finding pool: "What is the empirically observed weekly/monthly *automated continuous* cadence at frontier labs? Anthropic's '4× compute or 6 months' specifies the comprehensive tier only — the inner loop is not numerically disclosed (per Pattern 7 failure mode 1 + finding-log line 777)."
- owner: narrative

### Issue 20 — Tag-rubric (Round 2 Issue 13) borderline cases not yet reconciled — [Low]
- problem: Round-2 Issue 13 flagged 3 finding-log tags as borderline: Constitutional Classifiers ([Deployed] artifact + [Operational] methodology split), Strengthening-Red-Teams ([Deployed]→[Operational]), Gray Swan Arena ([Operational]→[Deployed]). The current Pattern 7 source list adopts "Pattern Labs/Irregular SOLVE → [Deployed-artifact + Operational-methodology]" but the other 2 cases remain inconsistently tagged across §1.
- evidence: Pattern 1 line 13 ("Anthropic prompt-injection defenses post — [Operational]" — consistent); Pattern 7 line 159 ("Gray Swan Arena ... — [Deployed]" — now corrected from finding-log's [Operational]); but Strengthening-Red-Teams not referenced in §1, so the tag dispute is now moot.
- fix: low-priority; `/synthesize-readme` should apply the [Deployed-artifact + Operational-methodology] split convention when assembling §5 bibliography. Document the convention in §5 header.
- owner: narrative (during synthesize-readme)

### Citation honesty spot-check

5 random claims checked against finding-log:

1. Pattern 1 evidence "Operator refused 97% of harmful tasks" → finding-log line 323 ("Operator agent refuses 97% of harmful tasks on internal eval set"). ✅ Source supports claim; metric correctly re-tagged as `ASR_endtoend` (3% complement).
2. Pattern 5 evidence "CAISI 25-attempt protocol lifts average `ASR_endtoend` from 57% to 80%" → finding-log line 568. ✅ Exact match.
3. Pattern 6 evidence "AgentVigil MCTS-based fuzzer pushes `ASR_guardian` to 71%" → finding-log line 737 ("71% ASR up from corpus baseline"). ✅ Match; tagging as `ASR_guardian` defensible (AgentVigil targets the corpus's defense layer).
4. Pattern 7 evidence "Anthropic RSP v3.0 cadence: 4× effective compute or 6 months" → finding-log line 633. ✅ Exact match.
5. Pattern 3 evidence "SHADE-Arena best monitor (Gemini 2.5 Pro) AUC 0.87" → finding-log line 273 ("Best monitor (Gemini 2.5 Pro) AUC 0.87"). ✅ Exact match.

No citation-honesty issues found in the spot-check.

### Out-of-scope drift check

No drift detected in iter-3 additions. Patterns 5–7 stay strictly within action-side / tool-call / agent-classifier scope. §2.1 multi-turn-and-tool-grounded paragraph correctly frames Crescendo/RACE/GOAT as *bridges to* tool calls rather than as chat-jailbreak endpoints. Pattern 6 explicitly disclaims chat-prompt fuzzing as the wrong surface. WebInject and AutoMalTool inclusions in Pattern 6 are in-scope (action-side bypass via non-text or manifest channels).

### Comparison-table specificity check

Rows 1–4 (AgentDojo, InjecAgent, AgentHarm, BrowserART) are specific enough — each cell names threat surface, task count, metric reported (with `ASR_guardian`/`ASR_endtoend`/`FPR` resolution), grader type, and verdict on action-side suitability. Rows 5–14 (TBD) are the gap — see Issue 17.

Recommendation to drop **PAIR / PAIR-Auto** and **GCG-for-agents** rows: neither has an industrial author and both target the prompt surface rather than the tool-call surface. PAIR is covered as a within-Pattern-5 attacker module; GCG is foundational but not action-side. Replace with **τ²-bench (Sierra)** and **HiddenLayer Policy Puppetry** which are more directly relevant to the user's action-side guardian threat model.

---

### Round 3 — CONTINUE (iter-4 mandated for synthesis-only work)

The §1 gate is **clearly clearable** (7 patterns, locked schema, all I1/I2 industrial-anchored); the industrial-cite ratio is **82%** (≥30% target met with 2.7× margin); Q1, Q2, Q4, Q5, Q6, Q7 are at publishable depth (6/7). Q3 is partial — pending §2.2 narrative + §3 rows 5–14. The remaining issues (17, 18, 19) are **synthesis-from-existing-evidence**, not new-research, so iter-4 is **mechanical narrative assembly** rather than another full research+critique round.

**STOP_LOOP not recommended yet** because:
1. Two Highs remain (Issues 17 + 18 — §2.2/§2.3/§5 unfilled). Decision rule requires ≤1 High.
2. `/synthesize-readme` will refuse to finalise if §5 has no annotated bibliography to draw on; building §5 from scratch inside synthesize-readme without §3/§2.2/§2.3 priors risks an unbalanced README.

**Iter-4 must-do (synthesis-only, no new research):**
1. **Issue 17 (High)** — Fill §2.2 (3 paragraphs) + §3 rows 5–14 (drop PAIR/GCG, add τ²-bench + Policy Puppetry).
2. **Issue 18 (High)** — Fill §2.3 (3 paragraphs) + §5 annotated bibliography (industrial/academic split, ≥30% industrial — currently 82% in pool, no risk).
3. **Issue 19 (Medium)** — Replace §4 OQ2 per Round 2 Issue 16; add the inner-loop-cadence OQ.

After iter-4 fills these, the loop should converge: 0 Critical, 0 High remaining → STOP_LOOP at iter-5 (well within effort=high 8-iteration cap). Effort budget remaining: 5 iterations of 8 used = 3 buffer iterations after iter-4.

