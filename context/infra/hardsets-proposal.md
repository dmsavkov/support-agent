# Hard sets: proposal (s08, built 2026-11-05)

Repo state: master `b92807b` (PR #22). Built only from saved results. 0 LLM calls. Ids: `hardsets-ids.json`.

## Conclusion

| Track | Set | Size | Baseline | Use |
|---|---|---|---|---|
| Main (LME) | `lme-hard30` | 30 = 9 movers + 17 pool errors + 4 guards | A72 = **10/30 (33%)** | Fast screen for reader/assembly changes. Confirm a winner once on the held-out 110. |
| Legal | `legal-hard40` | 40 = 36 hard + 4 guards | D6-short-twinB R@4 **15.5**, R@16 **41.5** | Screen for paid in-document methods (HyDE, rewrite, iterate). |
| Legal (0 calls) | `legal-route-miss9` | 9 | all 0 at R@4 | Only for routing work. Do not spend calls here on in-document methods. |

- Main: 30 is the right size. More hard questions do not exist in clean form: 49 pool errors minus 6 doubtful leave 43, and the pool already is the hard source. If you want more power, use the 11-question reserve (36 total).
- Legal: 40 is right for a different reason. It is not a "30 like main" choice. On val80, 45 of 80 queries have headroom. The other 35 are at ceiling, mid, or lost by routing. The 36 hard queries hold **85% of the saved HyDE R@4 gain** (E4-hyde vs D6-short) for 45% of the calls. I checked this after the selection; HyDE results were not used to pick.

---

## 1. Main track: `lme-hard30`

### 1.1 Movers on val40 (task a)
- Saved val40 runs: 9 runs on 7 arms (A30 x2, A47, A62, A63, A64, A72 x3). No A41 or A38 runs exist on val40.
- **Valid arms only (A62, A63 out): 9 movers.** With A62 and A63 in: 11 (adds `06878be2`, `4b24c848`, both moved only by A63). The list of 9 does not change; inactive arms only add 2.
- All 9 runs: 22 always right, 7 always wrong.
- A72 on the movers (noise run 1, `20261105_133045`): 6/9 right.
- 6 of 9 movers are TR. A30 flips between its own 2 runs (other commits) on several movers, so part of "moving" is commit noise, not method effect.

### 1.2 Pool errors (task b)
Source: pool120 (`20261105_131455`), 71/120 right, 49 wrong. 0 overlap with val40 or confirm150, so the held-out 110 stays clean.

Pool errors by class and type:
- assembly_drop 16: MS 12, TR 3, SSP 1
- abstention_error 17: TR 7, MS 4, SSP 3, SSU 2, KU 1 (only 1 is a missed abstention)
- evidence_present_wrong 16: TR 7, MS 6, KU 3
- SSA: 14/14 right. No SSA error exists, so SSA has no hard item.

Picked 17: EPW 6, ABS 6, ASM 5. It has 1 missed `_abs` abstention (`gpt4_fe651585_abs`; the only one). It has 5 false abstentions. It has 4 items with all gold missing at k=5 but present at k=10 (`a3838d2b`, `5025383b`, `gpt4_a56e767c`, `5d3d2817`). It has 2 assembly drops that k=10 does not fix (`c18a7dc8`, `d6233ab6`), so a bigger k cannot solve the whole class.

### 1.3 Excluded: doubtful gold
| id | reason |
|---|---|
| `3fdac837` | Gold has two values (11 or 12 days); depends on counting rule. |
| `gpt4_f420262d` | Gold (AA flight on 14 Feb) is only implied; no turn gives the flight date. |
| `af8d2e46` | Question says "5-day trip"; evidence never says 5 days, so abstaining is defensible. |
| `bf659f65` | Gold 3 counts a signed vinyl as a purchase; implied, not stated. |
| `00ca467f` | Gold 2 needs the PCP visit merged with the 3 March visit; count is ambiguous. |
| `gpt4_2312f94c` | "Got first": laptop pre-ordered 28 Jan, arrived 25 Feb; phone bought 20 Feb. Ambiguous. (Not picked anyway.) |

### 1.4 Guards (task c)
One per major type, A72 right, all gold at k=3, no abstention: `0100672e` (MS), `gpt4_2d58bcd6` (TR), `18bc8abd` (KU), `29f2956b` (SSU). Some movers are also A72-right, so the set has 10 right items that can break.

### 1.5 Per-question table (task d)
Hit = all gold in ranked sessions at k=3/5/10 (Y/n). A72 result: movers from noise run 1, others from pool120.

| id | origin | type | class | A72 | hit 3/5/10 | gist | why picked |
|---|---|---|---|---|---|---|---|
| `67e0d0f2` | mover | MS | ok | right | YYY | Total online courses completed, summed across sessions (20) | mover: only A30 run 1 wrong; counting across sessions |
| `ba61f0b9` | mover | KU | EPW | wrong | YYY | Number of women on former manager Rachel's team (6) | mover: only A30 run 1 right; KU count of team members |
| `eace081b` | mover | KU | ok | right | YYY | Where I stay on the Hawaii birthday trip; latest plan (Oahu) | mover: A30 run 1 and A63 wrong; KU latest plan |
| `gpt4_7de946e7` | mover | TR | ok | right | YYY | Which came first: persistent cough or skin-tag removal | mover: A30 run 1 and A62/A63 wrong; event order |
| `gpt4_65aabe59` | mover | TR | ok | right | YYY | Which came first: smart thermostat or mesh network | mover: A30 run 1 and A62/A63 wrong; event order |
| `gpt4_1e4a8aeb` | mover | TR | EPW | wrong | nYY | Days from gardening workshop to planting tomatoes (6) | mover: right on old A72/A30/A62/A63, wrong on new A72/A47/A64; day gap |
| `71017276` | mover | TR | ok | right | YYY | Weeks since aunt visit with crystal chandelier (4) | mover: A30 run 2 and A63 wrong; weeks-ago arithmetic |
| `gpt4_468eb063` | mover | TR | ok | right | nYY | Days since I met Emma (9) | mover: A47 and A63 wrong; days-ago arithmetic |
| `gpt4_9a159967` | mover | TR | ASM | wrong | nnY | Airline flown most in March and April (United) | mover: right on A30/A47/A63, wrong on A72/A64/A62; count across many sessions, gold ranked 6-10 |
| `3a704032` | pool-error | MS | EPW | wrong | YYY | Plants acquired last month (3; A72 says 2) | MS count over 3 sessions; reader undercounts (2 vs 3) |
| `ef9cf60a` | pool-error | MS | EPW | wrong | YYY | Money spent on gifts for sister ($300; A72 $200) | MS sum over 2 sessions; reader takes one ($200 vs $300) |
| `982b5123` | pool-error | TR | EPW | wrong | YYY | Months since booking the SF Airbnb (5; A72 3) | TR two-hop date (2 months ago + booked 3 months ahead) |
| `gpt4_88806d6e` | pool-error | TR | EPW | wrong | YYY | Met first: Mark and Sarah, or Tom (Tom) | TR order of two events; reader picks wrong one |
| `e4e14d04` | pool-error | TR | EPW | wrong | YYY | Book club membership length at the meetup (2 weeks; A72 3) | TR duration between two events (3 weeks - 1 week) |
| `59524333` | pool-error | KU | EPW | wrong | YYY | Usual gym time after a change (6 pm; A72 7 pm) | KU: reader uses old value (7 pm) not new (6 pm) |
| `gpt4_fe651585_abs` | pool-error | TR | ABS-missed | wrong | nYY | Who became a parent first, Tom or Alex (must abstain) | _abs question: reader answers instead of abstaining |
| `10e09553` | pool-error | KU | ABS-false | wrong | YYY | Bass caught on the earlier Lake Michigan trip (7) | KU: evidence in context, reader abstains |
| `87f22b4a` | pool-error | MS | ABS-false | wrong | YYY | Egg-sale income this month (40 dozen x $3 = $120) | MS: needs 40 dozen x $3; reader abstains |
| `gpt4_21adecb5` | pool-error | TR | ABS-false | wrong | YYY | Months from degree to thesis submission (6) | TR: months between two dated events; reader abstains |
| `32260d93` | pool-error | SSP | ABS-false | wrong | YYY | Recommend a show tonight (stand-up comedy taste) | SSP: preference question; reader abstains instead of using taste |
| `5d3d2817` | pool-error | SSU | ABS-false (k10) | wrong | nnY | My previous job (marketing specialist at a startup) | SSU: gold session at rank 6-10; abstains; k=10 would include it |
| `a3838d2b` | pool-error | TR | ASM (k10) | wrong | nnY | Charity events before Run for the Cure (4) | TR count over 6 sessions; some ranked 6-10 |
| `5025383b` | pool-error | MS | ASM (k10) | wrong | nnY | Two hobbies that made me join online groups | MS 2 hobbies over 2 sessions; one ranked 6-10 |
| `gpt4_a56e767c` | pool-error | MS | ASM (k10) | wrong | nnY | Number of film festivals attended (4) | MS count of 4 festivals; part ranked 6-10 |
| `c18a7dc8` | pool-error | MS | ASM | wrong | nnn | Years since my college graduation (7) | MS age arithmetic; gold session below rank 10 |
| `d6233ab6` | pool-error | SSP | ASM | wrong | nnn | Should I go to my high-school reunion (use past) | SSP preference; gold session below rank 10 |
| `0100672e` | guard | MS | ok | right | YYY | Price of each coffee mug for coworkers ($12) | guard MS: A72 right, all gold at k=3 |
| `gpt4_2d58bcd6` | guard | TR | ok | right | YYY | Which book I finished first (The Hate U Give) | guard TR: A72 right, all gold at k=3 |
| `18bc8abd` | guard | KU | ok | right | YYY | BBQ sauce I like now (Kansas City Masterpiece) | guard KU: A72 right, all gold at k=3 |
| `29f2956b` | guard | SSU | ok | right | YYY | Daily guitar practice time (30 minutes) | guard SSU: A72 right, all gold at k=3 |

Composition: TR 13, MS 8, KU 5, SSU 2, SSP 2. Classes (A72): 10 right, EPW 8, ASM 6, ABS 6. All-gold hit: 20 at k=3, 23 at k=5, 28 at k=10.

### 1.6 Size and baseline
- Baseline A72 = 10/30 = 0.333. 20 items can gain; 10 can break.
- Power: an exact McNemar test needs about 6 wins and 0 losses for p < 0.05 (7 wins and 1 loss gives p = 0.07). A method that targets one class (6 items) can not reach significance on that class alone. So read the result **per stratum** (movers, EPW, ABS, ASM, guards), as a screen, not as proof.
- Why not 40: the extra 10 must come from the 43 usable pool errors that remain. That gives more of the same classes and adds about 10 calls per arm. The gain in power is small. The 11-item reserve is in the JSON if you want 36.
- Why not 20: with 20 the ABS and ASM strata would have 3 to 4 items. One flip would be the whole signal.

### 1.7 Weak points
- **Selection bias.** The 17 pool errors were chosen because A72 failed. Any method that differs from A72 will look better there (regression to the mean). Never report "hard30 gain" as a full500 gain. Confirm on the held-out 110.
- **TR is heavy** (13/30), because 6 movers are TR. TR results have more weight than in full500.
- **Dirty trees and sha.** All val40 runs and the new A72 runs have `git_dirty=true`. The cause: `runner.py:817` checks `git status` when it writes the manifest, after the results files exist. The refusal at `runner.py:201` checks at start. Fix: record the dirty state at start. The two noise runs are on different shas (`370ad14`, `220058c`), so "same commit" is not exact. They still have 0 flips.

---

## 2. Legal track: `legal-hard40`

### 2.1 Which arms are honest
Checked in `legal/arms.py` and `legal/chunk.py`:
- Honest: reference (fixed-500, prefix none), B1-1000, B1-2000, B3-2000, B2-500 (chunking only), C1-path-twinB (prefix "path", headings only), D6-route-twinB and D6-short-twinB (route on body only).
- Leaky: C1-path (prefix "both", title in index), D6-route and D6-short (route on title + body).
- Note: all arms keep the benchmark ";" hint in the query. This is part of the benchmark, not a leak. twinA arms strip it.

R@64 on val80 / freshmini (my rerun, 0 LLM calls):

| arm | val80 | freshmini |
|---|---|---|
| reference | 35.5 | 34.7 |
| B1-1000 | 52.9 | 50.9 |
| B1-2000 | 69.7 | 66.3 |
| B3-2000 | 62.9 | 63.6 |
| B2-500 | 30.8 | 31.5 |
| C1-path-twinB | 37.6 | 36.3 |
| D6-route-twinB | 72.8 | 68.9 |
| D6-short-twinB | 76.5 | 72.5 |
| C1-path (leaky) | 63.5 | 64.5 |
| D6-route (leaky) | 82.8 | 80.2 |
| D6-short (leaky) | 86.5 | 83.9 |

The twins match the saved check exactly. The reference and B-arms differ by about 2 points from the saved table (for example B1-2000 67.6 saved, 69.7 now). The likely cause is an older commit or corpus. This does not change the buckets.

### 2.2 Why legal is different from main
- The metric is continuous (character recall), not right/wrong. One query gives a fraction, so variance per query is high (sd about 0.36) but there are no hard flips.
- **With honest routing, PrivacyQA and ContractNLI are no longer at ceiling.** D6-short-twinB on val80: PQA R@4 0.19 / R@16 0.49; CNLI 0.43 / 0.57 (8/20 route misses); MAUD 0.06 / 0.37; CUAD 0.61 / 0.84.
- Hardness has 2 different causes: (1) routing loses the document; (2) the right document is found but the right span is not ranked high. In-document methods (HyDE, rewrite, iterate) can only help cause 2. So routing misses form their own list.

### 2.3 Buckets on val80 (base = D6-short-twinB)
Rules, in order: route-miss (routing lost the gold document); hopeless (all honest arms and base R@64 < 0.1); ceiling (base R@4 ≥ 0.9); headroom (base R@4 < 0.5); mid (rest).

| source | headroom | mid | ceiling | route-miss | hopeless |
|---|---|---|---|---|---|
| PQA | 16 | 2 | 1 | 1 | 0 |
| CNLI | 3 | 4 | 5 | 8 | 0 |
| MAUD | 15 | 0 | 1 | 0 | 4 |
| CUAD | 7 | 4 | 9 | 0 | 0 |

### 2.4 Selection rule
- Take headroom + hopeless (45). Remove headroom items with base R@16 ≥ 0.58 in PQA and MAUD (they are hard only at k=4): 9 go to reserve. That leaves 36: PQA 12, MAUD 14 (10 headroom + 4 hopeless), CUAD 7, CNLI 3.
- CUAD and CNLI keep all headroom. There are few, and CUAD items at R@16 = 1 still have R@4 = 0.
- Guards: one "fragile ceiling" per source. Base R@4 ≥ 0.9, but other honest arms disagree (spread at R@16 = 1). These are the easy wins that a method can break.
- Why I keep the 4 hopeless MAUD items: they are a real stratum (BM25 never finds them). The saved E4-hyde run gets +55 at R@4 on them. I saw this before the final pick, so their inclusion is not blind. Report them as a separate stratum.

### 2.5 Numbers on the set (recall %, honest arms)
| set | D6-short-twinB R@4 / R@16 / R@64 | D6-route-twinB R@4 / R@16 | B1-2000 R@4 / R@16 |
|---|---|---|---|
| val80 | 32.1 / 56.9 / 76.5 | 15.4 / 43.1 | 24.7 / 50.5 |
| hard36 | 6.2 / 35.0 / 73.7 | 4.9 / 24.4 | 12.8 / 44.9 |
| hard40 (with guards) | 15.5 / 41.5 / 76.3 | 5.6 / 28.7 | 15.3 / 45.4 |

Check with saved v1b runs (leaky stack, after selection):
- E4-hyde vs D6-short on hard36: R@4 +39.8 (sd 36.7); on the other 44: +5.9. hard36 holds 85% of the R@4 gain.
- F2-iter: hard36 R@4 +14.9; ceiling bucket R@4 -14.9 on val80. So guards are needed. 2 of the 4 picked guards (`privacy_qa:0131` -1.0, CNLI `80f5b94c4b02` -0.51) drop under F2.
- Smallest gain you can see on hard36: about 2.8 x 0.36 / sqrt(36) ≈ 17 points at R@4. HyDE (+40) is far above it; small tweaks (< 10 points) are not visible. For those, use val80 or freshmini at 0 calls.

### 2.6 Per-query table
R columns are D6-short-twinB / D6-route-twinB / B1-2000 / C1-path-twinB. "max R@64" = best honest arm.

| id | role | source | bucket | gist | R@4 | R@16 | max R@64 |
|---|---|---|---|---|---|---|---|
| `privacy_qa:0003` | hard | privacy_qa | headroom | how is my info protected from hackers? | 0.00/0.00/0.00/0.00 | 0.50/0.11/0.11/0.00 | 1.00 |
| `privacy_qa:0044` | hard | privacy_qa | headroom | will my location be monitored and shared? | 0.00/0.00/0.00/0.00 | 0.32/0.32/1.00/0.00 | 1.00 |
| `privacy_qa:0069` | hard | privacy_qa | headroom | does groupon sell my personal information? | 0.00/0.00/0.00/0.00 | 0.18/0.19/1.00/0.01 | 1.00 |
| `privacy_qa:0079` | hard | privacy_qa | headroom | does it share my personal information with others? | 0.07/0.07/0.12/0.00 | 0.19/0.32/0.97/0.13 | 1.00 |
| `privacy_qa:0078` | hard | privacy_qa | headroom | does it keep track of where i am? | 0.04/0.04/0.25/0.00 | 0.29/0.36/0.73/0.00 | 1.00 |
| `privacy_qa:0064` | hard | privacy_qa | headroom | what does groupon do with collected data? (eg, does it sell it to thir | 0.03/0.03/0.03/0.00 | 0.18/0.10/0.67/0.05 | 1.00 |
| `privacy_qa:0013` | hard | privacy_qa | headroom | can other parties see my information | 0.19/0.00/0.03/0.00 | 0.50/0.19/0.03/0.00 | 1.00 |
| `privacy_qa:0015` | hard | privacy_qa | headroom | what information do you collect? | 0.23/0.00/0.26/0.00 | 0.43/0.06/0.38/0.06 | 1.00 |
| `privacy_qa:0005` | hard | privacy_qa | headroom | what information does the company store about me? | 0.00/0.00/0.29/0.00 | 0.11/0.00/0.29/0.00 | 1.00 |
| `privacy_qa:0169` | hard | privacy_qa | headroom | do you sell any of our data? | 0.07/0.00/0.45/0.07 | 0.52/0.10/1.00/0.48 | 1.00 |
| `privacy_qa:0162` | hard | privacy_qa | headroom | does viber sell my information to advertisers and marketers? | 0.48/0.41/0.45/0.00 | 0.48/0.52/1.00/0.07 | 1.00 |
| `privacy_qa:0156` | hard | privacy_qa | headroom | how is my data used? | 0.00/0.00/0.00/0.00 | 0.19/0.27/0.24/0.00 | 1.00 |
| `maud:0307` | hard | maud | headroom | Information about the Fiduciary Termination Right Triggers for termina | 0.00/0.00/0.00/0.00 | 0.46/0.00/0.00/0.00 | 0.78 |
| `maud:0675` | hard | maud | headroom | Information about the Closing Condition: Compliance with Covenants | 0.00/0.00/0.00/0.00 | 0.43/0.00/0.00/0.00 | 0.43 |
| `maud:1113` | hard | maud | headroom | What are the Ordinary course of business covenants | 0.00/0.00/0.00/0.00 | 0.43/0.43/0.00/0.00 | 0.99 |
| `maud:1208` | hard | maud | headroom | What is the Definition of "Superior Proposal" | 0.18/0.00/0.00/0.00 | 0.21/0.18/0.00/0.00 | 0.61 |
| `maud:0026` | hard | maud | headroom | What are the Ordinary course of business covenants | 0.00/0.00/0.00/0.00 | 0.34/0.00/0.00/0.00 | 1.00 |
| `maud:0300` | hard | maud | headroom | Information about the Closing Condition: Compliance with Covenants | 0.00/0.00/0.00/0.00 | 0.31/0.00/0.00/0.00 | 0.38 |
| `maud:1035` | hard | maud | headroom | Information about the Closing Condition: Compliance with Covenants | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 1.00 |
| `maud:0118` | hard | maud | headroom | What is the Type of Consideration | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.42 |
| `maud:1164` | hard | maud | headroom | What are the Ordinary course of business covenants | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.42 |
| `maud:0445` | hard | maud | headroom | What is the Definition of "Knowledge" | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.88 |
| `maud:1114` | hard | maud | hopeless | Where is the Closing Conditions: Regulatory Approvals clause | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.00 |
| `maud:1446` | hard | maud | hopeless | What is the Definition of "Knowledge" | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.00 |
| `maud:0967` | hard | maud | hopeless | What is the Target's Representation & Warranty of No Material Adverse  | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.07 |
| `maud:1160` | hard | maud | hopeless | Where is the No-Shop Clause | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.00 |
| `legalbench-rag-493ff049-c8bb-4d10-87e4-052da7da4aac` | hard | cuad | headroom | Is there a covenant not to sue included in this contract? | 0.00/0.00/0.00/0.00 | 0.00/0.00/1.00/0.18 | 1.00 |
| `legalbench-rag-95917689-0110-4bb7-9ee6-e2acca84a080` | hard | cuad | headroom | What is the expiration date of this contract? | 0.00/0.08/1.00/0.00 | 0.92/1.00/1.00/0.08 | 1.00 |
| `legalbench-rag-f2307526-652f-4c5d-8c96-03105692c573` | hard | cuad | headroom | What is the expiration date of this contract? | 0.00/0.00/0.00/0.00 | 1.00/1.00/1.00/0.00 | 1.00 |
| `legalbench-rag-bb8b71a2-d1e0-48b6-b8d4-870724523184` | hard | cuad | headroom | Is there a most favored nation clause in this contract? | 0.00/0.00/0.00/0.00 | 1.00/1.00/1.00/0.00 | 1.00 |
| `legalbench-rag-1b425056-b30d-4c3e-bbd4-9ec89895e161` | hard | cuad | headroom | What happens in the event of a change of control of one of the parties | 0.27/0.00/0.70/0.00 | 1.00/0.00/0.97/0.00 | 1.00 |
| `legalbench-rag-5d916ebb-3e71-455b-9428-a0c53daea6fa` | hard | cuad | headroom | Are there any exceptions to competitive restrictions in this contract? | 0.00/0.00/0.00/0.00 | 0.17/0.21/0.76/0.00 | 1.00 |
| `legalbench-rag-b2ee4484-53f6-4994-95b3-1fc9c237a14c` | hard | cuad | headroom | What is the expiration date of this contract? | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 1.00 |
| `legalbench-rag-960c31e1-5345-45f1-a8ea-6b281451afec` | hard | contractnli | headroom | Does the document restrict the use of Confidential Information to the  | 0.43/0.00/0.00/0.00 | 0.43/0.43/1.00/0.00 | 1.00 |
| `legalbench-rag-b5bb83c7-b922-4d00-b9ed-bb452046aff5` | hard | contractnli | headroom | Does the document allow verbally conveyed information to be considered | 0.26/0.26/0.00/0.26 | 1.00/1.00/1.00/0.26 | 1.00 |
| `legalbench-rag-130b8a71-4d80-4f78-a803-8f5fb1cf3571` | hard | contractnli | headroom | Does the document require that all Confidential Information be express | 0.00/0.87/1.00/0.87 | 1.00/1.00/1.00/1.00 | 1.00 |
| `privacy_qa:0131` | guard | privacy_qa | ceiling@4 | do third parties have access to my data? | 1.00/0.00/1.00/0.00 | 1.00/1.00/1.00/0.00 | 1.00 |
| `maud:1166` | guard | maud | ceiling@4 | Where is the Specific Performance clause | 1.00/0.00/0.00/0.00 | 1.00/0.00/0.00/1.00 | 1.00 |
| `legalbench-rag-89fc1347-673a-4b7e-b935-c262b40bcde7` | guard | cuad | ceiling@4 | What are the audit rights under this contract? | 0.95/0.00/0.00/0.00 | 1.00/0.68/0.00/0.00 | 1.00 |
| `legalbench-rag-7806ec9e-fe01-4969-bd14-80f5b94c4b02` | guard | contractnli | ceiling@4 | Does the document require that all Confidential Information be express | 1.00/0.49/0.51/0.00 | 1.00/1.00/1.00/0.00 | 1.00 |
| `privacy_qa:0101` | route-miss | privacy_qa | route-miss | is my privacy secured? | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.35 |
| `legalbench-rag-3b66cee2-8e96-4c8e-9e7f-2a71d3b8d017` | route-miss | contractnli | route-miss | Does the document state that Confidential Information shall only inclu | 0.00/0.00/0.28/0.00 | 0.00/0.00/0.28/0.00 | 1.00 |
| `legalbench-rag-7713efa3-5f29-42a9-adc5-b1ce56052c3f` | route-miss | contractnli | route-miss | Does the document require that all Confidential Information be express | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 1.00 |
| `legalbench-rag-7945de68-2a08-43b5-b98b-e862e26a77bf` | route-miss | contractnli | route-miss | Does the document allow verbally conveyed information to be considered | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 1.00 |
| `legalbench-rag-7a3ed5d1-d20c-4d7c-8539-dd95f31d44cb` | route-miss | contractnli | route-miss | Does the document indicate that the Agreement does not grant the Recei | 0.00/0.00/0.00/0.00 | 0.00/0.00/1.00/1.00 | 1.00 |
| `legalbench-rag-8f1e5d32-201e-4d19-bf91-2cb40efc8d49` | route-miss | contractnli | route-miss | Does the document allow the Receiving Party to share some Confidential | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.17/0.00 | 0.17 |
| `legalbench-rag-1889de1b-1b93-42ea-9e3d-74cae4351ca5` | route-miss | contractnli | route-miss | Does the document indicate that the Agreement does not grant the Recei | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.00/0.00 | 0.00 |
| `legalbench-rag-df70c001-3e5f-4e39-b297-49d33816f483` | route-miss | contractnli | route-miss | Does the document mention that some obligations of the Agreement may s | 0.00/0.00/0.00/0.00 | 0.00/0.00/0.25/0.25 | 0.25 |
| `legalbench-rag-35e261d7-334e-44ba-bf3e-ef59fb6c1e6a` | route-miss | contractnli | route-miss | Does the document require the Receiving Party to notify the Disclosing | 0.00/0.00/0.00/0.00 | 0.00/0.00/1.00/0.52 | 1.00 |

### 2.7 Queries outside val80 and confirm200
- The mini benchmark has 194 queries per source. smoke4/debug16/val80/confirm200 use 75 per source. **119 per source (476) are unused** ("freshmini"). The full benchmark has more.
- freshmini headroom (same rules): PQA 68, CNLI 28, MAUD 95, CUAD 66. Route misses: PQA 28, CNLI 41.
- **confirm200 is already used.** s07 ran E4-hyde and F2-iter on confirm200 (`results/legal/v1b/*/en/confirm200`; E4 R@64 89.5 vs 85.0, 200 calls). It is not a clean confirmation set for HyDE-like methods any more. Proposal: use a freshmini-hard set (same rules, about 40) as the new confirmation set. Build it only when a method wins on hard40.

### 2.8 Unrouted fallback (code check)
- `legal/pipeline.py` `_routed`: yes, a fallback exists. If the BM25 top-1 document score is below `route_fallback_threshold`, it searches the whole unrouted index.
- D6-route and D6-short set the threshold to 0, so they have no fallback. The twins set 0.5.
- **In practice the fallback never fires.** Top-1 scores are 1.7 to 8.6 (median 6.6). `fallback_rate` = 0.0 on all twins, even twinA with 7.5% routing hits.
- On twinB val80, all 9 misses have top-1 ≤ 3.8; hits have median 7.5. A threshold of 4 catches 9/9 misses and sends 18/71 hits to fallback. On freshmini: 69/69 misses, 19/407 hits. So a calibrated threshold (about 4), or "route to top-3 documents when unsure", is a cheap 0-call fix for the route-miss9 list. Test it on freshmini, not val80.

### 2.9 Weak points
- The scoring corpus is only the documents of the scored queries (47 on val80, 71 on freshmini). Recall depends on it. Fix the corpus explicitly in the hard40 runner, or results will not compare with val80.
- H1-read is scored by answers, not character recall. A retrieval hard set may not fit it.
- Per-source counts are small (CNLI 3 hard). Report per source with counts, not only the mean.
- The guards were chosen by rule. I checked F2 deltas after picking; 2 of 4 drop under F2. That is a good sign for the guards, but it is post-hoc.
