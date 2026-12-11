# Paper core claims (C1–C9)

Working claim ledger for post-s15 stages. **Reconstituted at s16 start** because `docs/audit/paper-core.md` was referenced by the s16 brief but absent from the repo; content is the s15 audit thesis plus open rivals the brief names. s16 may **propose** label changes only; it does not silently rewrite this file after seeing results (rule changes go in `plan.md` change-log).

| ID | Claim | Prior status (entering s16) | Primary tests |
|----|-------|-------------------------------|---------------|
| **C1** | Retrieval *recall* is not the main lever; **reading the evidence and how it is presented** are. | Supported directionally (s15 B1 contamination ruled out; B2 gold_fill ≈ method; P1 flat despite more gold) | Phases 1–2, 6 |
| **C2** | The gold-only accuracy gain is largely a **structure leak** (few sessions, all relevant), not usable packing headroom. | Supported on NEM union61 (s15 B2); ceiling ≈ method / gold_fill | Phase 2 dose curve |
| **C3** | **Order / position** of evidence in the pack changes accuracy beyond noise (gold-first / chrono / last / shuffle; chrono reorder of method packs). | Open rival (gold_fill shuffle −3.5/61 vs A72 despite all gold) | Phase 1 |
| **C4** | Adding distractors causes a **gradual** accuracy fade (distraction), not an immediate cliff to method level (pure structure leak). | Open (s15 only compared 0 vs full pack fillers) | Phase 2 |
| **C5** | TEMP’s working ingredient is the **scratchpad / listing** step, not temporal+abstention wording alone. | Supported on union61 (s15 B3); TEMP−CUR itself noise on that set | Phase 3 (reuse + confirm) |
| **C6** | TEMP-like gains are explained by **generating more text first** (length/CoT), not by listing records. | Open rival to C5 | Phase 3 FREE-COT |
| **C7** | Turning **reasoning** on (low/high) is a real accuracy lever beyond noise when replicated and confirmed. | Open (union61 A75: low +5 inside noise; high +8, 1 rep) | Phase 4 |
| **C8** | Agent failures are mainly **navigation** (finding/opening gold), not reading once gold is open. | Open (G0/G3 low vs pack reader) | Phase 5 G0-seeded |
| **C9** | Remaining failures with all gold in pack have a **typed anatomy** that suggests concrete next hypotheses. | Open | Phase 6 |

## Cross-links

- s14 finding labels F1–F4 remain in `spec/stages/s14-closeout/closeout-report.md` (do not edit from s16).
- s15 proposals in `spec/stages/s15-confirmation/s15-report.md` (do not edit from s16).
- C1 relates to F1; C2 revises F1’s ceiling; C5/C6 refine F2’s mechanism; C7 is the R4 thread; C8 is the agent thread.
