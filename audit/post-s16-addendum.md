# Post-S16 addendum — new insights and strategy change

Scope: audit update after pulling `master` to `7fc9a362`. New evidence comes from S15 already in the original audit plus S16 checks (`spec/stages/s16-presentation/checks/*`), the F2/F4 wording change (`72f4afcb`), and recomputation of S16 packs. No LLM calls were made for this addendum. Held-out 110 was not read.

Claim-ID warning: S16 `docs/audit/paper-core.md` renumbers claims. Below, **audit C1-C9** means the original user paper-core numbering used in `audit/claims/*`; S16 numbering is named explicitly when used.

## Critical finding: the gold_fill/position/dose pack builder drops gold bodies

`scripts/s15_build_dev_packs.py` and `scripts/s16_build_presentation_packs.py` map history index `i` to `f"s{i}"`, but A72 store keys are zero-padded (`s000`, `s001`, ...; verified in `results/lme/A72__m_union61/20261121_204850/items/0100672e.store.jsonl`). `_render` then does `store.get(sid, '')` and `dates.get(sid, 'unknown date')`. For gold history indices `<100`, the unpadded id misses the store and renders an empty header.

Recomputed with `audit/recompute/check_s16_packbug.py`:

| Pack | Sessions parsed | Empty bodies (<20 chars) |
|---|---:|---:|
| S14 gold-only | 191 | 0 |
| S14 A72 method | 305 | 0 |
| S15 gold_fill | 305 | 30 |
| S16 dose0 random | 146 | 31 |
| S16 pres_* packs sampled | 306 each | 31 each |
| S16 A72 chrono reorder | 305 | 0 |

28/61 union61 questions have at least one gold evidence history index `<100` in both gold_fill and dose0 pack predictions. Example: `0100672e` dose0 prompts begin `[id=s0 | unknown date]` with empty body, then `[id=s158 | 2023-05-23]`; the missing `s000` session is the “purchased 5 coffee mugs” gold session. Dose0 mean tokens_in is 5,826 vs gold-only 9,301, and dose0 CUR scores 31.0 vs gold-only 45/61.

Consequence: S15 B2 gold_fill and S16 Phase 1/2 factorial/dose absolute scores are **not valid perfect-retrieval controls** until packs are rebuilt with padded ids and asserted non-empty. Position contrasts within the buggy factorial packs still compare packs with the same missing bodies, so a null position result is weaker evidence than claimed; the separate token-matched chrono-reorder arm has 0 empty bodies and is null (CUR -3.0, TEMP +1.0).

## Claim updates

### Audit C1 (reading vs finding) and C2 (gold-only leak)

- Original audit: C1 holds-with-caveat/weakened for M; C2 supported narrow.
- **Updated: C1 weakened further; C2 downgraded to holds-with-caveat pending rerun.**
- Type concentration of gold-only gain remains recomputed evidence (77% NEM, 82% ERN in MS+TR). P1 flatness remains evidence against naive ranked expansion.
- But the filler controls that supposedly remove the gain (S15 gold_fill, S16 dose) are compromised by dropped gold bodies. S16 dose0 should approximate gold-only and does not (31.0 vs 45), which is now explained by the builder bug rather than by filler distraction.
- S16 P1 position factorial: all primary contrasts inside noise, CIs include 0. This weakens the “position explains oracle/P1 discrepancy” rival for method packs, but factorial gold packs are buggy; chrono-reorder of the real A72 pack is the cleaner null.
- S16 P2 dose curve: flat 31.0 → 31.5 → 30.0 → 30.0 → 29.5 from 0 to 20 random fillers. Because dose0 is already depressed by missing gold bodies, this cannot be read as “distraction is flat” or as clean reinforcement of C2.

Strategy change: **freeze C1/C2 ceiling wording until packs are rebuilt and B2/P1/P2 key cells are rerun.** Do not cite gold_fill/dose absolute scores as perfect-retrieval ceilings.

### Audit C3 (TEMP/scratchpad)

Official closeout F2 is now **mixed**, side-by-side fresh_v1 +1 [-3,+5] vs fresh_v2 +23 [+13,+33], pooled secondary (`72f4afcb`). That aligns with this audit’s caveat and supersedes the older “refuted on fresh_v2” headline if only one label is used.

S16 Phase 3:

- FREE-COT (brief CoT, no listing/TEMP rules) union61: mean 32.5 vs CUR 35.0, TEMP 36.5, SCRATCH 37.0, WORDS 33.5. FREE-COT−CUR = -2.5, CI [-5.0,-0.5], but |Δ|≤5/61 gate not met; S16 C6 (length/CoT rival) not supported.
- **Length rival not falsified:** FREE-COT mean tokens_out 45.9 vs TEMP 159.9. The arm tested brief CoT, not length-matched CoT.
- Fresh confirm: S SCRATCH 25.5 vs CUR 21.5, TEMP 24.5, FREE 20.5 (SCRATCH−FREE +5.0 CI [1.0,9.0]); M SCRATCH 18.0 vs CUR 14.5, TEMP 18.5, FREE 15.0 (SCRATCH−FREE +3.0 CI [-1.0,7.0]). Listing beats brief CoT directionally; pre-registered thresholds are met only on S.
- Abs probe (11 safe `_abs`, pooled reuse): over-answer mean CUR 3.0, TEMP 5.0 (Δ+2.0 CI [0.0,4.0], ok by rule), SCRATCH 5.0 (Δ+2.0 CI [0.5,4.0], unsafe by rule), FREE 3.0. Full 23-qid abs pool deferred.

Updated audit position: TEMP/scratchpad gain remains pooled/directional; mechanism is **listing > brief CoT**, but length-matched CoT and abstention safety at proper n remain open. SCRATCH carries an abstention warning that TEMP-full does not trigger under the pooled-11 rule.

### Audit C4 (reasoning)

S16 Phase 4 has runs in results (e.g. R4-low rep2, FREECOT confirm) but no `p4-*` scored check in `spec/stages/s16-presentation/checks/`. Do not upgrade C4 from S16 until rep2/fresh reasoning scoring is written and verified. Original audit label stands: **holds-with-caveat, NEM-only, diagnostic**.

### Audit C7 (agents)

S16 P0 relabel confirms this audit exactly: G0 never-opened-gold 10, opened-not-cited 3, opened-cited-still-wrong 10; G3 8/4/9. No Phase 5 forced-open-gold check was found. C7 remains **unsupported as stated**; mixed navigation + post-open reading failure is the supported wording.

### Audit C6 (extraction/write-time)

Closeout F4 is now labelled **supported** with the narrow wording: X1/X2 lose to method TEMP at ~540 extract calls; write-time accuracy unproven. That matches the corrected audit scope. No S16 extraction evidence changes it.

### Methodological claims

- **Fresh exposure is larger than “clean confirmation” implies.** S16 P0 lists 66 run sessions touching `fresh_*` sets, including many fresh_v2 R1/S2/S3/HL1/P3-confirm runs. Fresh_v2 is leak-guard clean, but it is multiply exposed and should not be described as untouched or single-use. Future confirmation needs a new frozen set or the held-out final run, decided before peeking.
- **Position audit is observational.** P0: on M, ALL-gold wrongs have deeper min-rank (1.91 vs 1.52) and later answer offsets (16,056 vs 8,521 chars) than rights; on S the pattern reverses/vanishes. This is consistent with difficulty confounding (harder questions have deeper/later gold) and does not override the null chrono-reorder experiment.
- **Cost-scope table confirms scope ambiguity.** Many historical families have token totals 0/not found in old logs; calls/q and tokens/q must state scope.

## Revised picture

Before S16, the audit picture was: “reader/presentation bottleneck; gold-only inflated; TEMP/reasoning small pooled/diagnostic gains; expensive methods do not pay.”

After S16:

1. **Presentation factorial (gold position) is probably not a large lever for method packs.** The clean chrono-reorder arm is null; buggy factorial packs cannot carry the claim either way.
2. **Distraction dose is unresolved.** The dose curve starts from a broken dose0, so neither “gradual fade” nor “structure leak dominates” is established by P2.
3. **Gold-only inflation remains plausible** from type concentration and P1, but the filler-control evidence must be regenerated after the builder fix.
4. **TEMP mechanism narrows:** listing beats brief CoT directionally, especially on temporal rows and fresh S; pure length/brief-CoT does not explain TEMP. Length-matched CoT is still untested.
5. **Abstention becomes a live risk for SCRATCH**, not just a theoretical TEMP caveat.
6. **Fresh_v2 should be retired as a pristine confirmation set for new claims.** It is clean but heavily exposed.

## Required next steps (priority order)

1. **Fix pack builders.** Use zero-padded remapped ids (`s{i:03d}`) or normalize store/dates keys; assert every chosen sid exists in store, has a date, and renders non-empty unless the source session is truly empty. Add a pack-build test that fails on any empty gold body.
2. **Rebuild and rerun the minimal controls.** S15 gold_fill CUR/TEMP (2 reps) and S16 dose0/dose2/dose10 gold-first CUR (2 reps) after the fix. Estimated reader calls: gold_fill ~400; dose subset ~330. Only then restate C1/C2 ceilings.
3. **Freeze F2 wording as mixed/side-by-side.** Do not headline pooled alone.
4. **Finish abs pool (23 qids) for TEMP/SCRATCH/FREE-COT** before recommending listing prompts broadly.
5. **Length-matched FREE-COT** if mechanism claim matters: target TEMP-like output tokens without listing.
6. **Score S16 Phase 4 reasoning rep2/confirmatory cells** or explicitly mark Phase 4 not checked.
7. **Use a new confirmation set for any new headline.** Fresh_v2 exposure count (66 sessions) is too high for pristine claims.

## Bottom line changed?

Yes, in one important place: **C2’s filler-control evidence is invalid until rerun.** The broader thesis survives only in weakened form: S reading failures dominate; M evidence presentation still matters; TEMP likely helps pooled; reasoning is diagnostic; expensive variants tested so far do not pay. The next paper-critical action is not another arm — it is fixing the pack builder and regenerating the perfect-retrieval controls.

## Master update (`c3f84a05`, merged into this branch)

Master has now fixed the builder: `_hist_sid(i)=s{i:03d}`, `_render` refuses missing store keys and empty gold bodies, `tests/test_pack_sid_padding.py` added, and gold_fill/dose/factorial packs were rebuilt (`20261217_1008...`, latest packs pass the empty-body gate in `audit/recompute/minimal_gates.py`). Prior absolute scores remain invalid; **reader reruns on rebuilt packs are still pending** (~730 calls estimated in `packbug-sid-padding.md`). P4 high rep2 and P5/P6/report remain pending per `p4-remainder.md`. Registry rows B1/B2/S16-C1/C2/C4 updated to `fixed_builder_rerun_pending` / `packs_rebuilt_rerun_pending`.
