# Research Status: Static sandboxing vs dynamic runtime mechanisms for agent safety

- topic: Static sandboxing vs dynamic runtime mechanisms for agent safety — design tradeoffs and layered-architecture patterns for tool-using LLM agents
- slug: agent-sandboxing
- mode: survey
- effort: high
- max_iterations: 8
- iteration: 5
- STOP_LOOP: true (reason: 6 §1 patterns hardened, Q1 matrix + Q7 rubric shipped, all 7 questions addressed, citation keys resolve, ~63% industrial citations, readability cleanup done; remaining critique items are nits within /synthesize-readme's polish scope)
- started: 2026-05-18
- last_iter_summary: "Iter 1 — broad scan, ~30 sources, ≈53% industrial. Cached pivotal PDFs (CaMeL, SHADE-Arena, IsolateGPT, AgentSpec, ACE, AgentDojo, Constitutional Classifiers, Llama Guard, Adaptive-attacks). Skeleton draft built. Gaps: Replit/Manus/Lindy/AgentCore stacks, OPA/Cedar applied evals, monitor latency/FPR numbers, sandbox-escape postmortems, security-lab agent reports."
- audience_directive: "Audience is a research scientist who wants applied/industrial practices that translate to their own work. ≥40% of search queries each round must target industrial sources per ~/.claude/skills/deep-research/industrial-sources.md. Tag every claim as [Research] / [Deployed] / [Operational]."
- sources_enabled: arxiv, openalex, scholar, blogs:all, websearch
- status: starting

## Scope (from craft-research-prompt)
- use_case: A frontier-lab research scientist designing agent safety architectures. Wants a conceptual map of *when each mechanism is the right tool*, what it guarantees, where it leaks, and how mechanisms compose into defense-in-depth. The deliverable is a designer's playbook, not a vendor shootout.
- priority_dimensions:
  1. Threat-model coverage (which attack classes each mechanism robustly stops vs. lets through)
  2. Guarantee strength (formal/structural vs. probabilistic/heuristic)
  3. Composition & defense-in-depth (layering; correlated vs. de-correlated failure)
  4. Overhead & operational fit (latency, throughput, FPR, ops burden)
  5. Failure modes (known evasions, blind spots, real incidents)
- time_horizon: Last 24 months emphasized for dynamic mechanisms (guardians, monitors, CaMeL-era info-flow). Foundational sandboxing work (seccomp / gVisor / capability systems / classic info-flow theory) only when directly cited by recent agent-safety work.
- out_of_scope:
  - Pure chat-safety / refusal-training literature without an agent/tool-use surface.
  - General-purpose container/VM security not tied to LLM-agent threat models.
  - Detailed how-to configuration guides for any single sandbox technology.
  - Building guardians/classifiers (covered in agent-guardian-red-teaming topic); here the question is when to deploy them at all and against what.

## Mechanism families in scope
**Static sandboxing**:
- OS-level isolation (seccomp, gVisor, Firecracker, microVMs)
- Capability-based sandboxes (capsicum, browser content sandboxes)
- Tool-registry / permission systems specified ahead of execution
- MCP-style server-level isolation and network segmentation

**Dynamic runtime mechanisms** (one design family, four sub-axes):
1. Action-side guardians / policy classifiers (Llama Guard, Constitutional Classifiers, PI monitors)
2. LLM monitors / agentic supervisors (Petri, SHADE-Arena monitors)
3. Runtime policy engines (OPA, Cedar, custom DSLs)
4. Runtime taint / capability tracking (CaMeL, IsolateGPT, taint-propagating permissions)

## Specific questions to answer
1. **Threat-coverage matrix**: produce a matrix `attack-class × mechanism → {stops, partially-stops, doesn't-stop}` with citations. Attack classes: indirect prompt injection (tool returns, retrieved docs, screenshots), direct user jailbreaks, tool-argument abuse, exfiltration via crafted outputs, multi-turn escalation, model self-exfil/sabotage, sandbox escape.
2. **Guarantee taxonomy**: classify each mechanism as `structural` / `formal` / `probabilistic-with-reported-numbers` / `heuristic`. Where does burden of proof land, and what published evaluations support the classification?
3. **Composition patterns**: what do publicly-documented production agents (ChatGPT Agent, Claude Code, Claude for Chrome, Computer Use, Devin, Manus, Cursor, MCP-server-based products) actually layer? Reconstruct each stack from system cards, blog posts, and tech reports.
4. **Failure-mode (de)correlation**: when two mechanisms fail together vs. independently. Evidence from published bypass papers and red-team reports.
5. **Overhead & FPR economics**: what overhead (latency, throughput, FPR/over-refusal) do industrial deployments report? Where are the publicly-known numbers, and what's missing?
6. **Trust-domain reasoning**: how should designers reason about untrusted inputs (retrieved web pages, third-party tool returns, attacker-controlled MCP servers) — which mechanisms are appropriate at which trust boundary?
7. **When-to-use rubric**: a decision rubric (decision tree or checklist) a designer can use to pick which mechanisms to deploy. Headline applied output.

## Readability standards
- TL;DR (3-5 plain bullets, no cites)
- "How to read this doc" preamble
- "Patterns at a glance" table opening §1
- Glossary opening §2
- Prose-led patterns
- ≤2 inline citations per sentence
- No level-3+ bullet nesting
- Paragraphs ≤5 sentences
- Each pattern fits one screen
- Define acronyms on first use
- Operational numbers in prose form
