## Iteration 1
- Seeded skeleton outline with 5 sections matching /synthesize-readme spec; placeholders only, no content claims yet (no findings to ground them).

## Iteration 2
- Lifted 31 findings into §1 (5 patterns), §2 (5 subsections), §3 (15 comparison rows), §4 (6 research bets), §5 (full annotated bib). Flagged 4 `[GAP: ...]` markers (verified-WASI capability proof, Cedar-on-agents verification, deployed ZK-MCP evidence, FIDES latency datapoint).

## Iteration 3
- Closed 4 of 4 GAP markers (all reframed as honest `[OPEN: no public evidence as of 2026-05-11]` — iter 3 search surfaced no findings beyond #49, so flagging as open research was the responsible move rather than fabricating citations); added **Bet 7 — Verified attacker-model benchmark** to dodge the "Are Firewalls All You Need?" (Bhagwatkar et al., finding-49) scoop; added a "Stop and decide" paragraph at end of §4 (primary recommendation Bet 7, backup Bet 1, conditional flip to Bet 4 contingent on SHADE-Arena access); patched 6 §3 comparison-table cells with iter 2 latency/overhead numbers (Firecracker, gVisor/Kata, Wassette/Wasmtime, NeMo+LlamaFirewall, learned-guard family, Redwood+SHADE-Arena); ZK-MCP row clearly marked speculative `[Research]`; extended §5 annotated bibliography with iter 2 findings 32–49.

## Iteration 4
- Added/fixed rows for LlamaFirewall/OpenHands/Gemini; named CaMeL property; Cedar pattern decision; tightened Bet 7 + Stop-and-decide; tag honesty fixes.

## Iteration 5
- Integrated findings 59–63: CaMeL no-theorem wedge into §2.5 + Bet 1/3; Constitutional Classifiers citation tightened; ControlArena into Bet 7; OpenHands analyzer detail; Petri 2.0 into Bet 4. Cleared remaining [OPEN] markers backed by 50–58/59–63.
