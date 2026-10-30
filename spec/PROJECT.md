# PROJECT — support-system agent

Not a brief. This file names the direction. Each stage has its own brief.

## What we build
A support-system agent. It works over messy environments: long chat histories, noisy knowledge bases, changing facts, and tools with rules.

## Research method
1. Study one component at a time on public benchmarks:
   - context assembly,
   - memory write and read,
   - retrieval,
   - query translation and query diversity,
   - abstention and uncertainty re-check.
2. Combine the components that work. Ablate the combination.
3. Later: let a self-improving / auto-research loop propose and test changes.
4. Later: mutate and combine datasets to stress the agent.

Scope stays open. A block is added when the previous block gives a trusted result.

## Blocks
| Block | Content | State |
|---|---|---|
| LongMemEval (S) | 46 architectures A01–A46 over components above. Stages s01 (oracle debug), s02 (S debug gate), s03 (report infra), then val40, confirm150, full500 | current |
| LongMemEval (M) | Same IDs, ≈500 sessions. Memory must not fit in context | later |
| Self-improvement loop | Agent proposes method mutations; fixed metric; keep or revert | later |
| Other datasets | LoCoMo, MuSiQue, CLINC150 / BANKING77, noisy KB | later |
| Agentic memory | τ²-bench with memory injection; policy rules, identity/permissions, idempotency, durability | later |

## University deliverable
- SPbU «Учебная практика (ознакомительная) 2».
- Report ≤ 10 pages: literature review, preliminary experiments, ablation.
- Talk: 7 minutes.
- Due: mid-December 2026.
- The LongMemEval block supplies the experiments and the ablation (A44 = full system).

## Where things are
- Stage files: `spec/stages/sNN-<name>/`.
- Method theory: `context/v1/spec.html`, `context/v1/METHODS.md`.
- Settings decision: `context/v1/DECISION-001-dataset-settings.md`.
