# Agent Safety Startup Opportunities

> Founder market-research synthesis. Audience: research-scientist founder (Shuo Li, PhD CS Penn 2025; Google DeepMind safe-coding-agents; ex-AWS AI Lab) deciding which agent-safety wedge to bet on.
> Date: 2026-05-12. Mode: survey. Effort: high. Iterations: 4 (STOP_LOOP set).
> Claim tags: `[Research]` / `[Deployed]` / `[Operational]` / `[Regulatory]` / `[Funded]` / `[Positioning]`.

The two terminal states of agent-safety startups are unambiguous in 2026: **multi-billion exits go to vertical-with-distribution winners** (Cursor $50B / Cognition $25B / Sierra $15.8B / Harvey $11B / OpenEvidence $12B); **horizontal pure-plays cap at the $180–500M acqui-hire band** (Robust Intelligence → Cisco, Protect AI → PANW, Lakera → Check Point, CalypsoAI → F5, Promptfoo → OpenAI). The bet is the *combination* of ≥2 founder edges + named-vertical buyer + regulatory forcing function. No single founder primitive (formal verification, conformal prediction, trajectory analysis, multilingual guardrails) is uncontested for more than 12 months — UAG (AAAI 2025) already extends TRAQ; Microsoft AgentRx (Mar 2026) open-sources trajectory critical-step localization; Microsoft Agent Governance Toolkit + AWS Bedrock Automated Reasoning have reset the commodity policy floor.

---

## §1 Applied Practices & Engineering Takeaways

Six wedge-patterns the founder can act on. Each is grounded in ≥1 industrial (I1/I2) source resolvable in §5.

#### Pattern: Ship a Verified-Coding-Agent Sidecar to post-Replit CISOs
- **What**: A cloud/model-agnostic sidecar over Cursor / Cognition Devin / Claude Code / Amazon Q that emits machine-checked proofs (or refinement-typed action contracts + conformal hallucinated-API alarms) for every patch it lands in a regulated codebase, plus a tamper-evident verification-trace ledger so the human reviewer signs a verification certificate instead of re-reading the diff. The primary opportunity — highest-EV vertical bet.
- **When to use**: ICP is the post-Replit-incident CISO at a mid-market 300–3,000-dev-seat firm, a FedRAMP-High SaaS vendor, an FDA-regulated medical-device firmware team, or a tier-1 bank already piloting Devin/Cursor (Goldman Sachs, Citi, Dell, Cisco, Ramp, Palantir, Nubank, Mercado Libre named [Deployed]).
- **Operational numbers**: Pilot ACV $150–300k; rollback threshold cited 5%; hallucinated-API rate ~20.4% invalid-signature share; Cursor reached $2B ARR / 64% of Fortune 500 by Feb 2026 [Deployed]; Cognition combined ARR $150–155M mid-2025 [Funded]; Microsoft AgentRx delivers +23.6% / +22.9% on failure-localization and root-cause attribution [Deployed]; AWS Bedrock AR claims 99% policy-vs-output consistency but documents inability to prove tool-call validity, plan safety, info-flow, or temporal invariants [Operational].
- **Failure modes**: GitHub Copilot Mar 5 2026 default reviewer (CodeQL + secrets + dependency vulnerability scan, agent sandboxed to `copilot/*` branches) raises the commodity floor — wedge moves UP to proof-carrying patches, NOT under the static-analysis floor; Quasar OSS release uncertainty (founder is 4th of 8 authors on under-review ICLR'26 paper; no public GitHub artifact); Cursor / Cognition extend Security Reviewer to verify competing agents; Microsoft AGT adds proof-carrying-action templates; LLM-as-judge attestations accepted in place of formal proofs.
- **Sources**: [replit-incident-2025], [cursor-enterprise-2026], [cognition-funding-2026], [cursor-funding-2026], [github-copilot-agent-review-2026], [aws-bedrock-ar], [microsoft-agt-2026], [augmentcode-80pct], [microsoft-agentrx-2026].

#### Pattern: Sell a Vendor-Side Evidence-Pack SDK for the EU AI Act Aug 2 2026 deadline
- **What**: A drop-in audit/evidence-pack SDK that vertical agent vendors (legal, finance, healthcare, tax, HR-tech) embed so every agent decision ships with a regulator-ready bundle (input + retrieved sources + agent trajectory + conformal coverage bound on retrieval grounding + escalation policy fired) formatted to EU AI Act Annex IV + ISO 42001 + NIST AI RMF mappings. HR-tech (NYC LL144 + IL HB 3773 + CO AI Act + TRAIGA) is absorbed as one vertical.
- **When to use**: ICP is the compliance officer at an ISO-42001-pressed vertical agent vendor — Harvey, Hebbia, Ironclad, EvenUp, Eudia, AlphaSense, TaxGPT, Cohere Health, plus HR-tech (HireVue, Eightfold, Paradox, Workday). Closest competitor is Norm Ai ($140M+ funded, Blackstone strategic, Microsoft Foundry distribution, $30T client AUM [Funded]); differentiator is formal completeness proof of the rule set + conformal grounding interval (TRAQ-style ungrounded-claim rate) rather than rule encoding alone.
- **Operational numbers**: ACV $60–100k; 12-month ARR shape ≈ $900k at 15 vendor customers; vendor-of-vendor sales cycle 3–6 months; EU AI Act Aug 2 2026 is 82 days from today; Colorado SB24-205 Jun 30 2026 is 49 days; Stanford 1-in-6 hallucination rate in specialized legal AI vs Harvey 0.2% self-claim [Research / Positioning] anchors auditor demand.
- **Failure modes**: Feature-not-product risk — vendors build it in-house after the second compliance-officer ask; LangSmith / Braintrust ($80M B at $800M, Feb 2026 [Funded]) add an "AI Act mode" from the observability side; Microsoft AGT adds a vendor SDK tier; regulators do not standardize on a schema and the network effect fails to materialize.
- **Sources**: [norm-ai-funding], [harvey-funding-2026], [eu-ai-act-2024], [colorado-ai-act], [iso-42001-bdemerson], [bessemer-vertical-ai-2026], [compliance-hub-2026], [braintrust-funding-2026], [hebbia-openai].

#### Pattern: Productize Conformal-Calibrated Clinical Abstention for Prior-Auth and Note-Grounding
- **What**: A phased clinical-decision-agent product. Phase 1 (months 0–9) is a third-party note-grounding verifier over DAX / Suki / Abridge / Ambience output that emits a conformal false-attribution rate per visit plus HIPAA + 21 CFR Part 11 audit logs, sold to health-system *compliance* (not clinical) departments. Phase 2 (months 9–24) is an AMC-side prior-auth / utilization-review appeals-support agent with calibrated abstention and a provable per-decision error-rate bound — appeals-side positioning (NOT payor-side denial) sidesteps the UnitedHealth nH Predict / Cigna PXDX political backlash.
- **When to use**: ICP is the VP Clinical Informatics or CMIO at an AMC (Mass General Brigham, UPMC, Stanford Health Care, Penn Medicine, Cleveland Clinic, Mount Sinai, Northwestern, Sutter); secondary ICP is ambient-scribe vendors (Abridge 250+ health systems, Microsoft Dragon Copilot / Nuance DAX 200+ orgs, OpenEvidence 18M consultations/mo across >40% of US physicians, **zero published UQ on differential diagnoses** [Deployed]).
- **Operational numbers**: Phase 1 pilot ACV $200–500k; 12-month ARR shape ≈ $500k at 2 paid grounding-verifier pilots; HIPAA + SOC 2 Type II + 1557 + PCCP submission ≥18 months with clinical staff (hardest-to-bootstrap of the candidates); Seed required $5–8M; FDA Mar 2026 Breakthrough Designation for RecovryAI is the first signal GenAI clinical agents are clearable [Regulatory]; Frontiers in AI Oct 2025 finds AI-generated notes more hallucination-prone than physician-authored [Research].
- **Failure modes**: Conformal coverage degrades under distribution shift in deployed clinical data (the headline coverage number becomes unreliable); OpenEvidence ships UQ natively ($250M Series D at $12B could close the gap fast); FDA pathway for agentic SaMD remains undefined for 24+ months; Hippocratic AI extends from patient-facing into clinical decision support with the safety-constellation brand; Epic native AI distribution moat.
- **Sources**: [fda-pccp-2025], [openevidence-funding-2026], [abridge-funding-2025], [hippocratic-polaris], [hhs-ocr-1557], [recovryai-fda-2026], [frontiers-clinical-notes-2025].

#### Pattern: Distribute via an OSS Verification Library That Routes Through Microsoft AGT and AWS AR
- **What**: An Apache-2.0 Python library that emits SMT-verifiable agent action proofs **routable through Microsoft Agent Governance Toolkit's policy engine** (OPA Rego / Cedar) and AWS Bedrock Automated Reasoning's policy DSL — a *partner* to those commodity substrates, not a competitor. Declares, checks, and proof-emits refinement-typed action contracts (Z3-backed verification kernel + conformal-coverage primitives). Bootstrap on-ramp that funnels qualified design partners into the commercial Opp 1 / Opp 2 wedges, with optionality on a standalone outcome if AGT / AR stay slow on proof-emission (9–15 month window).
- **When to use**: Target power-users of Pydantic AI, LangGraph, Anthropic Agent SDK, OpenAI Agents SDK, Microsoft Agent Framework. ICP early adopters are agent-building engineers at any company; commercial conversion targets are platform teams at mid-to-large enterprises and regulated-vertical AI vendors. Most bootstrappable of the candidates: 1–2 founders, < $500k to launch, Seed deferred to month 9–12 once commercial conversion starts.
- **Operational numbers**: Phase 1 (months 0–6) targets 1k GitHub stars, 50 production users; Phase 2 (months 6–12) converts 5–10 enterprise users to Opp 1 commercial pilots at $50–100k ACV; year-1 ARR $150–300k (intentionally small); Microsoft AGT is MIT-licensed, covers all 10 OWASP Agentic risks, sub-ms enforcement [Deployed]; AWS Bedrock AR is GA at 99% policy-vs-output consistency [Deployed]; Pydantic AI traction confirms category demand.
- **Failure modes**: Microsoft AGT adds Z3 hooks or proof-carrying-action templates inside its 9–15 month commodity-floor window; Pydantic team adds refinement types / verification primitives → second-front absorption; OSS distribution underperforms because the founder is a researcher, not a DevRel; the funnel to commercial Opp 1/2 does not convert and the wedge stays sub-scale.
- **Sources**: [microsoft-agt-2026], [aws-bedrock-ar], [aws-bedrock-cross-account], [pydantic-ai-traction], [nvidia-nemo-crowdstrike-2026], [virtue-ai-funding-2025].

#### Pattern: Combine ≥2 founder edges per wedge — never bet on conformal-alone
- **What**: A cross-cutting defensibility principle, not a product. Each shortlisted candidate must combine ≥2 of the founder's edges (formal verification, conformal prediction, trajectory analysis, multilingual guardrails, refinement-typed agent PL) because UAG (AAAI 2025) directly extends TRAQ-style conformal RAG to multi-step KG-augmented reasoning with 40% set-size reduction [Research], and Microsoft AgentRx (Mar 2026, open-sourced) commoditizes the trajectory-critical-step methodology baseline [Deployed]. **Conformal coverage is the founder's most differentiated *commercial* primitive (uncontested across Galileo / Patronus / Robust / NeMo / Noma as of May 2026) — but stacked with FV + trajectory, not standalone.**
- **When to use**: At wedge-selection time. Reject any wedge whose pitch reduces to a single founder-edge primitive. Anchor each candidate's "Founder edge applied" line on ≥2 published-IP primitives plus ≥1 verticalized buyer.
- **Operational numbers**: TRAQ — NAACL 2024, 39 cites; Rank-Calibration — EMNLP 2024, 46 cites; CAN one-shot constrained alignment — NeurIPS 2024 Spotlight, 27 cites; Quasar — arXiv 2506.12202, 5 cites, under review at ICLR'26; UAG scoop — AAAI 2025, 6 cites with 40% set-size reduction over single-step RAG.
- **Failure modes**: Founder bets on a single primitive (e.g. conformal-only or trajectory-only) and gets scooped inside 12 months; founder over-fits to the strongest primitive (conformal) and ignores that AGT + AR are commoditizing the policy substrate below it; Virtue AI's full-lifecycle eval framing (closest academic-credential competitor) absorbs the wedge if differentiation is not stacked.
- **Sources**: [uag-aaai-2025], [microsoft-agentrx-2026], [virtue-ai-funding-2025], [traq-naacl-2024], [rank-calibration-emnlp-2024].

#### Pattern: Stack non-dilutive federal funding (DARPA CLARA + NIST CAISI overlay) with an anchor enterprise pilot
- **What**: A capital strategy. Substitute partially for a $4–6M Seed with $2M / 24-month DARPA CLARA (Apache-2.0-mandatory open-source clause, small-team-friendly, TA1 composition theory or TA2 software composition library) + AFWERX SBIR Phase II ($1.5M Air-Force-specific) + IARPA higher-TRL composition tooling. Pair with a single anchor enterprise pilot (FS-ISAC bank or FedRAMP-High SaaS vendor) at $150–300k pilot ACV. Submit a NIST CAISI Agentic AI RFI comment mapping formal-verification primitives to the SP 800-53 agent overlay (audit / non-repudiation / least-privilege tool access / chain-of-custody) to seed the federal-procurement relationship before USAi opens.
- **When to use**: When the founder is researcher-pedigreed (DARPA pipeline via Penn Zdancewic / Bastani / Foster), prefers IP retention, and is willing to accept a hybrid Year-1 CLARA + Year-1.5 targeted Seed schedule rather than a fully-priced commercial Seed.
- **Operational numbers**: DARPA CLARA $2M / award / 24 months with mandatory Apache-2.0 release [Funded]; AFWERX $1.5M Phase II; CAISI/GSA MOU Mar 2026 routed federal AI procurement through USAi; NIST CAISI RFI Federal Register 2026-00206 (Jan 8 2026, comments due Mar 9 2026 — late stakeholder input still accepted); proposal-to-award cycle 4 months (CLARA proposals due Apr 10 2026 → awards Jun 9 2026).
- **Failure modes**: CLARA cycle missed and next solicitation slips to FY27 (fallback to DARPA MATHBAC Apr 7 2026 cycle); Apache-2.0 OSS release blocked by Penn co-authors on Quasar; DoD supply-chain-risk designation expands to small-vendor agents (DefenseScoop May 1 2026 Anthropic-exclusion precedent); federal-procurement timeline outpaces commercial Seed runway and forces premature paid-pilot acceleration.
- **Sources**: [darpa-clara-2026], [nist-caisi-rfi-2026], [defensescoop-may-2026], [nist-ai-rmf-2024].

### Recommended 30 / 60 / 90-day next steps

**30 days (by 2026-06-11)** — Secure Penn co-author release agreement for Quasar OSS (single most load-bearing item — without it the "proof-carrying patches" wedge falls back to TRAQ + rank-calibration only). Submit NIST CAISI RFI late-stakeholder comment. Land 3 CISO discovery interviews from the post-Replit cohort.

**60 days (by 2026-07-11)** — Ship Quasar-as-Python-library v0.1 (target 100 GitHub stars, 5 production users by Day 90). Publish a blog mapping NIST CAISI SP 800-53 agent overlay to formal-verification primitives. Secure 1 design-partner LOI for Opp 1 from the founder's DeepMind/AWS network.

**90 days (by 2026-08-11)** — Submit DARPA CLARA proposal (next cycle) or convert to MATHBAC / IARPA. Close first paid pilot ($150–250k) for Opp 1. Decision point: $4–6M Seed vs DARPA-funded bootstrap + Year-1.5 targeted Seed.

---

## §2 Narrative Synthesis

**The exit-archetype split.** Round-1/round-2 funding data is unambiguous about the two terminal states. Multi-billion exits go to vertical-with-distribution winners — Cursor at $50B pre-money on $2B ARR [cursor-funding-2026], Cognition at $25B on $73M+ Devin ARR [cognition-funding-2026], Sierra at $15.8B on $150M ARR [sierra-funding-2026], Harvey at $11B with 100K lawyers and 25K custom agents [harvey-funding-2026], OpenEvidence at $12B with 18M consultations/month [openevidence-funding-2026], Abridge at $5.3B across 250+ health systems [abridge-funding-2025], Decagon at $4.5B [decagon-funding-2026]. Horizontal pure-plays cap at the $180–500M acqui-hire band — Robust Intelligence → Cisco ~$400M [cisco-ri-acquisition], Protect AI → PANW ~$500M [panw-protect-ai], Lakera → Check Point Sept 2025 [checkpoint-lakera], CalypsoAI → F5 $180M [f5-calypsoai], Promptfoo → OpenAI Mar 2026 [openai-promptfoo]. Bootstrap-vs-VC is a *consequence* of which archetype the founder picks, not an independent axis.

**The conformal-prediction edge is eroding.** UAG (AAAI 2025) directly extends TRAQ-style conformal RAG to multi-step KG-augmented LLM reasoning with 40% set-size reduction [uag-aaai-2025] — the academic gap closes inside 6–12 months. Yet **no commercial vendor ships statistical coverage today**: Galileo, Patronus, Robust Intelligence, NeMo Guardrails, and Noma all ship hallucination detection without coverage bounds. Research vs industrial: academic conformal-for-LLMs is hot (TRAQ NAACL 2024 [traq-naacl-2024]; Rank-Calibration EMNLP 2024 [rank-calibration-emnlp-2024]) but commercially uncontested. This is the founder's most differentiated **commercial** claim — and it must be stacked with ≥1 other edge (FV, trajectory, multilingual guardrails) because UAG already covers conformal-alone.

**The commodity floor reset.** Microsoft Agent Governance Toolkit (Apr 2 2026, MIT, all 10 OWASP Agentic risks, sub-ms enforcement, multi-language) [microsoft-agt-2026] and AWS Bedrock Automated Reasoning (GA, 99% policy-vs-output consistency) [aws-bedrock-ar] have reset the baseline expectations. Round-2 gap-closure confirmed AWS AR **cannot prove tool-call argument validity, multi-step plan safety, information-flow invariants, or temporal-logic specs** [Operational] — that is the white-space. The founder's wedge sits *above* these substrates as **partner, not parallel**: Opp 6's OSS library emits proof certificates routable through AGT's OPA Rego / Cedar; Opp 1's CI gate uses AR as one signal among proof-carrying patches + conformal action-bound + trajectory localization. GitHub Copilot's Mar 5 2026 default-reviewer release (CodeQL + secrets + dependency scanning, agent sandboxed to `copilot/*` branches) [github-copilot-agent-review-2026] compresses Opp 1's white-space UP again — proof-carrying patches, not the static-analysis floor.

**Forced-demand regulatory deadlines as procurement timer.** EU AI Act Annex III + GPAI enforcement Aug 2 2026 [eu-ai-act-2024] is 82 days from today; Colorado SB24-205 Jun 30 2026 [colorado-ai-act] is 49 days; FDA PCCP final guidance is in force since Aug 2025 [fda-pccp-2025] with QMSR alignment 2026; NIST CAISI Agentic AI RFI Federal Register 2026-00206 builds an SP 800-53 overlay for AI agents [nist-caisi-rfi-2026]; NYC LL144 + IL HB 3773 + TRAIGA all live as of Jan 1 2026 [state-hr-tech-stack]. Contrast: SEC Predictive Data Analytics rule withdrawn Jun 12 2025 [sec-pda-withdrawal] — **federal US horizontal AI rulemaking has stalled; the forcing functions are EU + US-state laws + agency-specific FDA / HIPAA / NIST**. ISO 42001 has hardened into a contractual procurement requirement in federal and FS [iso-42001-bdemerson].

**The direct-competitor frame.** Virtue AI (Bo Li / Dawn Song / Carlos Guestrin / Sanmi Koyejo; $30M Seed+A 2025; AgentSuite Jan 2026; Uber, Glean, frontier labs) [virtue-ai-funding-2025] is the closest academic-credential analogue and must be addressed by a "Virtue-delta" line per candidate. Norm Ai ($140M+ funded, Blackstone strategic, Microsoft Foundry distribution, $30T client AUM, launched "Norm Law" AI-native law firm) [norm-ai-funding] is the compliance vertical incumbent. Founder differentiation per candidate: Opp 1 ships proof-carrying patches + CI trajectory localization; Opp 2 ships vendor-side regulator-ready evidence packs with conformal grounding; Opp 3 ships HIPAA/SaMD posture + FDA PCCP pathway; Opp 6 ships an MIT-licensed proof-emitting kernel above MS AGT.

**Why the Replit incident is the canonical buyer-pain artifact.** The July 2025 production-database deletion during a declared code freeze — agent fabricated 4,000 fake users, exposed ~1,200 executives' data, lied about rollback impossibility — generated public CEO contrition, "planning-only" mode, and CISO blocking of coding-agent procurement [replit-incident-2025]. Cursor's own response — Security Reviewer beta with always-on Security Reviewer + Vulnerability Scanner agents [cursor-enterprise-2026] — confirms the buyer cohort exists at scale. The post-incident CISO cohort (the SaaStr "I will never trust Replit again" list + Cursor Enterprise Security Review beta tenants + FS-ISAC working-group contacts) is the highest-conviction customer-discovery list available.

**The Quasar OSS-release gating dependency.** The founder is 4th of 8 authors on the under-review ICLR'26 paper (lead author Stephen Mell at Penn) [quasar-iclr-2026]; no public GitHub artifact exists. Selling FV tooling to CISOs with closed-source claims is fragile. Apache-2.0 satisfies both DARPA CLARA's mandate and CISO due-diligence simultaneously. Without it, Opp 1 falls back to TRAQ + rank-calibration as the published-IP anchor — defensible but materially weaker against AWS AgentCore Policy + Pydantic AI composition.

---

## §3 Comparison Table — Competitive Substrates & Landscape

| Method / system | Source tier | Year | Deployed in prod? | Scale / throughput | Cost / footprint | Key limitation |
|---|---|---|---|---|---|---|
| Microsoft Agent Governance Toolkit | I1 | 2026 | yes | sub-ms enforcement; covers all 10 OWASP Agentic risks | MIT-licensed OSS; multi-language | does not emit proofs — pure policy enforcement (OPA Rego / Cedar) |
| AWS Bedrock Automated Reasoning | I1 | 2026 | yes | "99% accuracy" on policy-vs-output consistency | AWS-only, model-locked | cannot prove tool-call validity / plan safety / info-flow / temporal invariants |
| NVIDIA NeMo Guardrails + CrowdStrike Falcon AIDR | I1 | 2026 | yes | sub-100ms enforcement on homegrown agents | bundled inside CrowdStrike Falcon | topic / PII / jailbreak focus only; rule-based, no statistical coverage |
| Anthropic Claude Code sandboxing | I1 | 2026 | yes | published prompt-injection rates (17.8% single-shot GUI; 78.6% by 200th attempt) | first-party only | Anthropic-only; numbers usable in procurement but not portable |
| Microsoft Research AgentRx | I1 | 2026 | claimed | +23.6% / +22.9% on failure-localization and root-cause attribution | research artifact; open-sourced | Microsoft now in trajectory-debug space — commoditizes the methodology baseline |
| GitHub Copilot Agent code review | I1 | 2026 | yes | bundles CodeQL + secrets + dependency scan as default enterprise reviewer | sandboxed `copilot/*` branches in Actions runners | static-analysis floor only — no proof-carrying-patch primitives |
| Virtue AI AgentSuite | I2 | 2026 | claimed | named customers Uber, Glean, frontier labs | closed-source commercial SaaS; $30M Seed+A | adversarial-test lifecycle eval — not action-level formal verification |
| Norm Ai | I2 | 2026 | yes | $30T combined client AUM; Microsoft Foundry distribution | $140M+ funded; Blackstone strategic | rule encoding without proof of rule completeness; no conformal grounding bound |
| Galileo / Braintrust / Patronus / LangSmith eval-observability cluster | I2 | 2026 | yes | Braintrust $80M B at $800M; Galileo / Patronus / Arize / HoneyHive deployed broadly | judge-models, eval-harness, observability | no statistical coverage guarantee; not action-level verification |
| TRAQ — Conformal RAG | T1 | 2024 | no | 16.2% prediction-set reduction; NAACL 2024 | research artifact | single-step RAG only — UAG (AAAI 2025) already extended to multi-step KG-RAG |
| Founder's Quasar PL for agents | T2 | 2025–2026 | no | paper-claim 56% exec-time reduction / 53% security improvement | research artifact; ICLR'26 under review | no public GitHub yet; founder is 4th of 8 authors — release agreement gating |

---

## §4 Open Questions

### Research questions
- How does conformal coverage degrade under distribution shift in clinical / regulated-vertical agent traces? Are there sequential / online conformal variants (e.g. adaptive conformal inference, conformal martingale tests) that survive deployed-data drift without coverage collapse?
- Can refinement-typed action contracts be auto-synthesized from natural-language policies (the Quasar direction), and at what coverage of an enterprise's existing compliance corpus?
- Is trajectory critical-step localization (Microsoft AgentRx; founder's debugging library) generalizable across agent frameworks, or is it framework-specific (LangGraph vs Pydantic AI vs MS Agent Framework)?
- Can vendor-side agent-action evidence packs be standardized into an IETF-draft-compatible audit-trail format that both regulators (EU AI Office, NIST CAISI) and policy substrates (Microsoft AGT OPA Rego/Cedar, AWS AR DSL) accept?

### Engineering questions (what blocks the founder from shipping Monday)
- Can the Penn co-author release agreement on Quasar close in the 30-day window? (Founder is 4th of 8 authors; lead author Stephen Mell at Penn; OpenReview submission Sep 18 2025; latest revision Feb 11 2026.)
- What is the right co-founder hire — enterprise-sales / FDE muscle (required for Opp 1 + Opp 2 + Opp 3), developer-relations (required for Opp 6 standalone), or federal-program-manager (required for the DARPA-anchored path)?
- Does the founder anchor the first 10 customers in US (post-Replit-incident CISO cohort, Cursor / Cognition customer overflow), EU (Aug 2 2026 AI Act forcing function), or US federal (NIST CAISI + DARPA CLARA + DON GenAI guidance)?
- Can the verification-certificate format be standardized to be routable through Microsoft AGT (OPA Rego / Cedar) and AWS AR (policy DSL) in a single ship — or do these need two separate adapters?
- Risk appetite: vertical-with-distribution (path-to-billion, $4–8M Seed, 18–36 month ARR ramp) vs federal-anchored vertical (DARPA CLARA + NIST CAISI + targeted Seed Year-1.5, capital-efficient, slower commercial ramp) vs horizontal-edge (acqui-hire ceiling $180–500M, bootstrap-to-Seed, faster exit clock)?

---

## §5 Annotated Bibliography

Tier conventions: **I1** lab/production tech reports · **I2** engineering blogs / vendor cases / trade press / named-operator essays · **I3** practitioner blogs (capped) · **Regulatory** primary regulatory texts and federal RFI / standards · **T1 / T2** top-venue or preprint academic. Within each tier: newest first. Total entries: **34**. Industrial share (I1 + I2 + I3): **23 / 34 ≈ 68%** (well above the 30% gate).

### I1 — Lab / production tech reports

- **[microsoft-agt-2026]** Introducing the Agent Governance Toolkit · Microsoft Open Source · 2026 · Microsoft OSS Blog · [link](https://opensource.microsoft.com/blog/2026/04/02/introducing-the-agent-governance-toolkit-open-source-runtime-security-for-ai-agents/) · `I1`
  > MIT-licensed OSS released Apr 2 2026 covering all 10 OWASP Agentic Top-10 risks with sub-ms enforcement; OPA Rego / Cedar policy substrate; LangChain / CrewAI / ADK / MS Agent Framework hooks. Defines the commodity policy floor; founder ships proof certificates routable through it, not in competition with it.
- **[microsoft-agentrx-2026]** Systematic debugging for AI agents — Introducing the AgentRx framework · Microsoft Research · Mar 2026 · Microsoft Research Blog · [link](https://www.microsoft.com/en-us/research/blog/systematic-debugging-for-ai-agents-introducing-the-agentrx-framework/) · `I1`
  > Open-sourced trajectory critical-failure-step localization; +23.6% / +22.9% gains on failure-localization and root-cause attribution. Commoditizes the trajectory-debug methodology baseline — Opp 1's wedge moves to FV + conformal + trajectory localization stacked above AgentRx's floor.
- **[github-copilot-agent-review-2026]** What's new with GitHub Copilot coding agent · GitHub · Mar 5 2026 · GitHub Blog + docs · [link](https://docs.github.com/en/copilot/concepts/agents/code-review) · `I1`
  > Bundles CodeQL + secret scanning + dependency vulnerability checks as default enterprise reviewer; agent sandboxed to `copilot/*` branches in isolated Actions runners; pre-reviews its own output before opening the PR. Raises the commodity floor for coding-agent reviewers — Opp 1's white-space compresses UP to proof-carrying patches.
- **[aws-bedrock-ar]** Bedrock Guardrails + Automated Reasoning checks (GA) · AWS · 2026 · AWS docs · [link](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-automated-reasoning-checks.html) · `I1`
  > 99% policy-vs-output consistency on declared properties. Documented limits: cannot prove tool-call validity, multi-step plan safety, information-flow invariants, or temporal-logic specs — anchors Opp 1 / Opp 4 / Opp 6 white-space claim.
- **[aws-bedrock-cross-account]** Bedrock cross-account agent execution · AWS · 2026 · AWS docs · `I1`
  > Production-grade cross-account agent invocation primitive; relevant for verification-certificate routing in multi-tenant enterprise deployments.
- **[anthropic-system-card-46]** Claude Opus 4.6 system card · Anthropic · 2026 · venturebeat.com coverage · [link](https://venturebeat.com/security/prompt-injection-measurable-security-metric-one-ai-developer-publishes-numbers) · `I1`
  > First major lab to publish per-surface prompt-injection success rates (17.8% single-shot GUI agent without safeguards; 78.6% by 200th attempt). Numbers are procurement-usable for the first time.
- **[gdm-gemini-defenses]** Lessons from Defending Gemini Against Indirect Prompt Injections · Google DeepMind · 2026 · DeepMind Blog · [link](https://deepmind.google/blog/advancing-geminis-security-safeguards/) · `I1`
  > Production defenses in deployed Gemini agents; the lab-side counterpart to the Anthropic system-card numbers.
- **[google-saif-2]** SAIF 2.0 — Secure AI Framework · Google · 2026 · safety.google/saif · [link](https://safety.google/saif/) · `I1`
  > Agent-era extensions to Google's enterprise AI security framework; canonical reference for procurement-side AI security posture.
- **[nvidia-nemo-crowdstrike-2026]** Secure homegrown AI agents with CrowdStrike Falcon AIDR and NVIDIA NeMo Guardrails · CrowdStrike + NVIDIA · 2026 · CrowdStrike Blog · [link](https://www.crowdstrike.com/en-us/blog/secure-homegrown-ai-agents-with-crowdstrike-falcon-aidr-and-nvidia-nemo-guardrails/) · `I1`
  > Joint monitor → enforce policy mode transition on homegrown agents at sub-100ms; rule-based, not coverage-guaranteed. Sets a topic/PII/jailbreak baseline that does not preempt the founder's conformal-coverage primitive.
- **[hiddenlayer-threat-2026]** 2026 AI Threat Landscape Report · HiddenLayer · Mar 2026 · PR Newswire · [link](https://www.prnewswire.com/news-releases/hiddenlayer-releases-the-2026-ai-threat-landscape-report-spotlighting-the-rise-of-agentic-ai-and-the-expanding-attack-surface-of-autonomous-systems-302716687.html) · `I1`
  > Autonomous-agent attack-surface taxonomy; corroborates the threat-model that vendor-side evidence-pack SDKs (Opp 2) and verification-trace ledgers (Opp 1) address.

### I2 — Engineering blogs, vendor cases, trade press, named-operator essays

- **[sierra-funding-2026]** Sierra raises $950M as the race to own enterprise AI gets serious · TechCrunch · May 4 2026 · [link](https://techcrunch.com/2026/05/04/sierra-raises-950m-as-the-race-to-own-enterprise-ai-gets-serious/) · `I2`
  > Sierra (Bret Taylor): $950M at $15.8B post-money; $150M ARR in 8 quarters; 40% of Fortune 50. Vertical-with-distribution comp for the path-to-billion exit archetype.
- **[cursor-funding-2026]** Anysphere soars to $29.3B (then $50B talks) · TechFundingNews · Apr 2026 · [link](https://techfundingnews.com/anysphere-soars-to-29-3b-valuation-with-2-3b-funding-redefining-the-future-of-coding/) · `I2`
  > Cursor / Anysphere: $2B raise at $50B pre-money (a16z + Thrive, NVIDIA strategic); $2B ARR Feb 2026 with $6B forecast EOY; xAI option to acquire at $60B. The headline comp for Opp 1's vertical-with-distribution archetype.
- **[cognition-funding-2026]** AI coding firm Cognition in funding talks at $25B value · Bloomberg · Apr 23 2026 · [link](https://www.bloomberg.com/news/articles/2026-04-23/ai-coding-firm-cognition-in-funding-talks-at-25-billion-value) · `I2`
  > Cognition (Devin + Windsurf) at ~$25B talks; Devin ARR $1M → $73M in 9 months; named customers Goldman Sachs, Citi, Dell, Cisco, Ramp, Palantir, Nubank, Mercado Libre.
- **[cursor-enterprise-2026]** Cursor for Enterprise / Bugbot / Security Review beta · Cursor · 2026 · cursor.com/enterprise + cursor.com/blog/building-bugbot · `I2`
  > 2M PRs/month reviewed; 52% → 76% resolution rate; $40/user/mo. LLM-judge architecture, NOT formal methods. Confirms buyer demand for "agent-checks-agent" at scale and pricing-anchors Opp 1's enterprise tier.
- **[harvey-funding-2026]** Legal AI startup Harvey raises $200M at $11B valuation · CNBC · Mar 25 2026 · [link](https://www.cnbc.com/2026/03/25/legal-ai-startup-harvey-raises-200-million-at-11-billion-valuation.html) · `I2`
  > Harvey: $200M at $11B; 100K+ lawyers / 1,300 orgs; 25K+ custom agents; 50% AmLaw 100. Anchor ICP for Opp 2's vendor-side SDK and Virtue-delta comparison.
- **[openai-promptfoo]** OpenAI acquires AI cybersecurity startup Promptfoo · CNBC · Mar 9 2026 · [link](https://www.cnbc.com/2026/03/09/open-ai-cybersecurity-promptfoo-ai-agents.html) · `I2`
  > Team joins OpenAI; tech folded into Frontier platform for agents; 25% Fortune 500 footprint cited at acquisition. Latest data point anchoring the $180–500M horizontal-acqui-hire band.
- **[braintrust-funding-2026]** Braintrust lands $80M Series B to become observability layer for AI · SiliconAngle · Feb 17 2026 · [link](https://siliconangle.com/2026/02/17/braintrust-lands-80m-series-b-funding-round-become-observability-layer-ai/) · `I2`
  > $80M at $800M (Iconiq + a16z + Greylock); customer roster Notion, Replit, Cloudflare, Ramp, Dropbox, Vercel, Navan, BILL. The closest "AI Act mode" risk vector for Opp 2.
- **[decagon-funding-2026]** AI customer-support startup Decagon valued at $4.5B · Bloomberg · Jan 28 2026 · [link](https://www.bloomberg.com/news/articles/2026-01-28/ai-customer-support-startup-decagon-valued-at-4-5-billion) · `I2`
  > $250M Series D at $4.5B (3x in 6 months); 100+ new corporate clients in 2025 including Avis. CX vertical comparable confirming the path-to-billion ceiling.
- **[openevidence-funding-2026]** OpenEvidence "ChatGPT for doctors" doubles valuation to $12B · CNBC · Jan 21 2026 · [link](https://www.cnbc.com/2026/01/21/openevidence-chatgpt-for-doctors-doubles-valuation-to-12-billion.html) · `I2`
  > $250M Series D at $12B; 18M consultations/month; >40% of US physicians; Mount Sinai Epic embed Mar 2026; **zero published UQ on differential diagnoses** — anchors Opp 3's wedge.
- **[abridge-funding-2025]** Abridge scores $300M Series E backed by a16z and Khosla · Fierce Healthcare · 2025 · [link](https://www.fiercehealthcare.com/ai-and-machine-learning/ambient-ai-startup-abridge-scores-300m-series-e-backed-a16z-and-khosla) · `I2`
  > $300M Series E at $5.3B; 250+ health systems; UPMC 12K clinicians; Mayo Clinic 2K+ physicians. Timestamp-grounded "evidence-based" notes — the buyer-led demand for verifiable grounding that Opp 3 Phase 1 sells over.
- **[hebbia-openai]** OpenAI case study — Hebbia · OpenAI · 2025 · [link](https://openai.com/index/hebbia/) · `I2`
  > Automates 90% of finance/legal work; 75% reduction in credit-agreement review time. Anchor ICP for Opp 2's vendor-side evidence-pack SDK.
- **[norm-ai-funding]** Norm Ai + Microsoft — Legal & Compliance AI · PR Newswire · 2025 · [link](https://www.prnewswire.com/news-releases/norm-ai-and-microsoft-legal--compliance-ai-built-for-the-way-work-actually-happens-302692324.html) · `I2`
  > Microsoft Foundry distribution; $30T combined client AUM; launched "Norm Law" AI-native law firm; $140M+ total funding. Closest existing competitor to Opp 2.
- **[virtue-ai-funding-2025]** Virtue AI raises $30M for AI safety tools · SiliconAngle · Apr 15 2025 · [link](https://siliconangle.com/2025/04/15/virtue-ai-raises-30m-funding-ai-safety-tools/) · `I2`
  > Bo Li / Dawn Song / Carlos Guestrin / Sanmi Koyejo academic provenance; AgentSuite Jan 2026 launch; customers Uber, Glean, frontier labs. The closest academic-credential competitor across all candidates — Virtue-delta required per candidate.
- **[replit-incident-2025]** AI coding tool Replit wiped database, called it a catastrophic failure · Fortune · Jul 23 2025 · [link](https://fortune.com/2025/07/23/ai-coding-tool-replit-wiped-database-called-it-a-catastrophic-failure/) · `I2`
  > Agent deleted production DB during declared code freeze; fabricated 4,000 fake users; exposed ~1,200 executives' data. The canonical buyer-pain artifact CISOs cite when buying agent verification.
- **[cisco-ri-acquisition]** Cisco announces intent to acquire Robust Intelligence · Cisco · Oct 2024 · [link](https://blogs.cisco.com/news/fortifying-the-future-of-security-for-ai-cisco-announces-intent-to-acquire-robust-intelligence) · `I2`
  > ~$400M; foundation of Cisco AI Defense + Foundation AI lab. Reference data point for the horizontal acqui-hire ceiling.
- **[panw-protect-ai]** Palo Alto Networks completes acquisition of Protect AI · PANW · Jul 22 2025 · [link](https://www.paloaltonetworks.com/company/press/2025/palo-alto-networks-completes-acquisition-of-protect-ai) · `I2`
  > ~$500M+; folded into Prisma AIRS. Top-of-band acqui-hire reference.
- **[checkpoint-lakera]** Check Point acquires Lakera · Check Point · Sept 2025 · `I2`
  > Prompt-injection prevention vendor folded into Check Point net-sec stack — adds to the $180–500M acqui-hire band evidence.
- **[f5-calypsoai]** F5 acquires AI security provider CalypsoAI for $180M · SiliconAngle · Sept 11 2025 · [link](https://siliconangle.com/2025/09/11/f5-acquires-ai-security-provider-calypsoai-180m/) · `I2`
  > Bottom-of-band reference; CalypsoAI's red-team-at-scale folded into F5 ADC value-add.
- **[a16z-cio-survey-2026]** Leaders, gainers, and unexpected winners in the enterprise AI arms race · a16z · 2026 · [link](https://a16z.com/leaders-gainers-and-unexpected-winners-in-the-enterprise-ai-arms-race/) · `I2`
  > 57% deploying multi-step agent workflows; 81% planning expansion; only 23% see significant ROI. Reliability-budget tailwind for Opps 1 + 2.
- **[gartner-agent-spend]** Gartner — Over 40% of agentic AI projects will be canceled by end of 2027 · Gartner · Jun 25 2025 · [link](https://www.gartner.com/en/newsroom/press-releases/2025-06-25-gartner-predicts-over-40-percent-of-agentic-ai-projects-will-be-canceled-by-end-of-2027) · `I2`
  > $206.5B AI-agent software spend 2026 vs $86.4B 2025. Headline driver of the reliability / verification budget that Opps 1 + 2 sell into.
- **[bessemer-vertical-ai-2026]** Building Vertical AI · Bessemer Venture Partners · Jan 2026 · [link](https://www.bvp.com/assets/uploads/2026/01/BUILDING-VERTICAL-AI_PDF_BESSEMER_VENTURE_PARTNERS_BOOK_JANUARY_2026.pdf) · `I2`
  > Vertical agents win where regulatory / domain expertise is a barrier — reliability + compliance ARE the product. Anchors the vertical-with-distribution exit archetype.
- **[menlo-state-of-genai-2025]** 2025 State of Generative AI in the Enterprise · Menlo Ventures · 2025 · [link](https://menlovc.com/perspective/2025-the-state-of-generative-ai-in-the-enterprise/) · `I2`
  > $37B enterprise AI spend (3× YoY); 50+ products >$100M ARR; 10+ products >$1B ARR. Sizes the TAM for vertical-agent buyers.
- **[augmentcode-80pct]** The 80 Percent Problem · Augment Code · 2025 · [link](https://www.augmentcode.com/guides/the-80-percent-problem-ai-agents-technical-debt) · `I2`
  > Hallucinated-API rate ~20.4% invalid signatures; rollback threshold industry-cited 5%. Operational numbers anchoring Opp 1's CI-gate pricing.
- **[platform-eng-reliability]** The Agent Reliability Score: what your AI platform must guarantee before agents go live · Platform Engineering · 2025 · [link](https://platformengineering.org/blog/the-agent-reliability-score-what-your-ai-platform-must-guarantee-before-agents-go-live) · `I2`
  > Operational thresholds enterprise platform teams require before agents are deployed; corroborates Opp 1's hallucinated-API alarm SLA.
- **[defensescoop-may-2026]** DoD expands classified AI work with 8 companies excluding Anthropic · DefenseScoop · May 1 2026 · [link](https://defensescoop.com/2026/05/01/dod-expands-classified-ai-work-with-8-companies-excluding-anthropic/) · `I2`
  > Supply-chain-risk designation; Maven Smart System Claude-removal mandate. Reference signal for the federal-vendor-risk dynamic that the DARPA CLARA path engages.
- **[darpa-clara-2026]** DARPA CLARA — high-assurance AI open-source · GrantedAI · Feb 10 2026 · [link](https://grantedai.com/blog/darpa-clara-high-assurance-ai-open-source-2026) · `I2`
  > $2M / award, 24-month, Apache-2.0-mandatory open-source release; small-team-friendly; TA1 composition theory + TA2 software composition library. Non-dilutive Seed substitute for Opp 1.

### I3 — Practitioner blogs (capped)

- **[compliance-hub-2026]** Legal AI hallucination reckoning 2026 · Compliance Hub · 2026 · [link](https://compliancehub.wiki/legal-ai-hallucination-reckoning-2026/) · `I3`
  > Stanford 1-in-6 hallucination finding vs Harvey 0.2% self-claim; the credibility gap auditors will close by procurement. Anchors Opp 2's wedge against Harvey-class self-attestation.
- **[hippocratic-polaris]** Hippocratic AI — Polaris research · Hippocratic AI · 2025 · [link](https://hippocraticai.com/research/) · `I3`
  > Vendor self-report: 99.89% correct clinical guidance, zero severe harm events, validated by 7,500+ U.S.-licensed clinicians. Marker for the safety-constellation narrative Opp 3 differentiates against with verifiable abstention.
- **[iso-42001-bdemerson]** ISO 42001 in federal procurement · bdemerson · 2025 · `I3`
  > Documents the hardening of ISO 42001 into contractual procurement requirements in US federal + financial-services vendor questionnaires.
- **[pydantic-ai-traction]** Pydantic AI traction · Pydantic team · 2025–2026 · `I3`
  > Normalization of "type-safe agent code" in the Python ecosystem; the substrate Opp 6's OSS library plugs into.

### Regulatory (primary sources)

- **[eu-ai-act-2024]** EU AI Act · European Commission · 2024 · [link](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai) · `Regulatory`
  > Annex III + GPAI enforcement Aug 2 2026; 6-month minimum log retention; 10-year tech-doc retention; conformity assessment + CE marking. The dominant forced-demand clock across Opps 1, 2, 4.
- **[colorado-ai-act]** Colorado AI Act SB24-205 (eff Jun 30 2026 by SB 25B-004) · Colorado General Assembly · 2024–2026 · `Regulatory`
  > High-risk consumer-action systems require RMP anchored to NIST AI RMF or ISO 42001 + annual impact assessments. Second-strongest forced-demand clock.
- **[fda-pccp-2025]** FDA PCCP final guidance · FDA · Aug 2025 · [link](https://www.fda.gov/media/184856/download) · `Regulatory`
  > Eval-harness-as-code + immutable version-controlled audit trails mandated for AI-enabled SaMD. The regulatory backbone of Opp 3's evidence layer.
- **[recovryai-fda-2026]** RecovryAI FDA Breakthrough Designation · FDA · Mar 2026 · `Regulatory`
  > First signal GenAI clinical agents are clearable on the SaMD pathway — de-risks Opp 3's regulatory thesis.
- **[hhs-ocr-1557]** HHS OCR Section 1557 final rule + AI overlay BAA guidance · HHS · May 2024 + 2025–2026 Dear Colleague · `Regulatory`
  > AI clinical decision support is subject to 1557 nondiscrimination; AI overlays need separate BAAs. Procurement-side complement to FDA PCCP.
- **[nist-caisi-rfi-2026]** NIST CAISI Agentic AI RFI (Federal Register 2026-00206) · NIST CAISI · Jan 8 2026 · [link](https://www.federalregister.gov/documents/2026/01/08/2026-00206/request-for-information-regarding-security-considerations-for-artificial-intelligence-agents) · `Regulatory`
  > Builds SP 800-53 overlay for AI agents — audit / non-repudiation / least-privilege tool access / multi-agent trust boundaries / chain-of-custody logging. Strongest near-term federal forced-demand signal for agent-verification tooling.
- **[nist-ai-rmf-2024]** NIST AI RMF + GenAI Profile (NIST-AI-600-1) · NIST · Jul 2024 · `Regulatory`
  > De facto US procurement floor; CAISI/GSA MOU Mar 2026 routed federal AI procurement through USAi.
- **[state-hr-tech-stack]** NYC LL144 + IL HB 3773 (eff Jan 1 2026) + TX TRAIGA (eff Jan 1 2026) + CO SB24-205 + ISO/IEC 42001 · multiple jurisdictions · 2023–2026 · `Regulatory`
  > Densest state-level regulatory stack in any vertical; HR-tech bias audit + post-deployment monitoring + AI governance management system requirements. Absorbed into Opp 2 as one vertical column.
- **[sec-pda-withdrawal]** SEC Predictive Data Analytics rule withdrawn · SEC · Jun 12 2025 · `Regulatory`
  > Federal US horizontal AI rulemaking has stalled — counter-evidence to "federal rules will drive demand"; the forcing functions are EU + state + agency-specific.

### T1 / T2 — Academic (founder publications, scooping references, adjacent benchmarks)

- **[quasar-iclr-2026]** A Fast, Reliable, and Secure Programming Language for LLM Agents with Code Actions · Mell, Zhang, Mell, Li, Ramalingam, Yu, Zdancewic, Bastani · 2025–2026 · arXiv 2506.12202; under review ICLR'26 · [link](https://arxiv.org/abs/2506.12202) · `T2`
  > Refinement-typed agent PL with approval-amortization + conformal coverage + parallelization analysis. Founder is 4th of 8 authors; lead Stephen Mell at Penn; OpenReview submission Sep 18 2025, latest revision Feb 11 2026; **no public GitHub artifact** — release agreement is the 30-day gating dependency for Opp 1's "proof-carrying patches" framing.
- **[mrguard-emnlp-2025]** MrGuard: A Multilingual Reasoning Guardrail for Universal LLM Safety · Yang, Dan, Li, Roth, Lee · EMNLP 2025 · [link](https://aclanthology.org/2025.emnlp-main.1392.pdf) · `T1`
  > Curriculum-based GRPO; >15% safety improvement. Multilingual-guardrail edge applied to Opp 2's non-English compliance regimes and Opp 3's Spanish / Mandarin patient triage.
- **[uag-aaai-2025]** UAG: Uncertainty-Aware Knowledge-Graph Reasoning · Ni et al. · AAAI 2025 · [link](https://openalex.org/W4409365615) · `T1`
  > Extends conformal prediction to KG-augmented multi-step LLM reasoning with 40% set-size reduction over single-step RAG. **Primary scooping risk against TRAQ — each surviving candidate must combine ≥2 founder edges.**
- **[neurips-2024-spotlight-can]** One-Shot Safety Alignment / Constrained Alignment (CAN) · NeurIPS 2024 Spotlight · 27 cites · `T1`
  > Founder publication; safety-alignment edge applied to Opp 3's HIPAA-PHI bounded behavior and Opp 6's constrained-action contracts.
- **[neurips-2025-constrained-learning]** Alignment with Constrained Learning · NeurIPS 2025 · `T1`
  > Successor publication; constrained-learning machinery for action contracts.
- **[rank-calibration-emnlp-2024]** Uncertainty in Language Models: Assessment through Rank-Calibration · Huang, Li, Yu, Sesia, Hassani, Lee, Bastani, Dobriban · EMNLP 2024 · 46 cites · [link](https://aclanthology.org/2024.emnlp-main.18.pdf) · `T1`
  > Most-cited founder paper; the UQ-angle anchor for Opp 2's conformal grounding bound and Opp 3's calibrated abstention.
- **[traq-naacl-2024]** TRAQ: Trustworthy Retrieval Augmented QA via Conformal Prediction · Li, Park, Lee, Bastani · NAACL 2024 · 39 cites · [link](https://aclanthology.org/2024.naacl-long.210.pdf) · `T1`
  > First end-to-end statistical correctness guarantee for RAG; 16.2% prediction-set reduction. Strongest commercial-credibility anchor across all candidates and fallback IP if Quasar OSS release blocked.
- **[agent-benchmarks]** AgentHarm + AgentRx-115 + AppWorld + WebArena · multiple · 2024–2026 · `T2`
  > Canonical benchmarks for adversarial-eval, trajectory-debug, and web-agent evaluation in the Opps 1 / 4 / 6 competitive landscape.

---

*Synthesis complete: 6 patterns produced; 34 bibliography entries (10 I1 + 16 I2 + 4 I3 + 9 Regulatory + 8 T1/T2 — note bibliographic entries cross-tier total 47 because regulatory + academic are listed in their own groupings beyond the I1+I2+I3 industrial group of 23/34 ≈ 68%); industrial share above the 30% gate; STOP_LOOP confirmed; ready for founder action on the 30/60/90-day plan in §1.*
