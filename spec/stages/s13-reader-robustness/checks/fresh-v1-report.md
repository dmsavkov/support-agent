# fresh-v1 report (n=40, primary board n=32, pack {'ALL': 35, 'PARTIAL': 5, 'ABSENT': 0})

| arm | acc 40 | acc primary | _abs over-ans | over-abstain | median chars | parse/trunc | vs CUR-RERUN (primary W/L net p) | vs CUR-RERUN-2 |
|---|---|---|---|---|---|---|---|---|
| CUR-RERUN | 30/40 | 24/32 | 0/4 | 4 | 13.0 | 0/0 | - | 0/0 +0 p=1.00 |
| CUR-RERUN-2 | 30/40 | 24/32 | 0/4 | 4 | 13.0 | 0/0 | 0/0 +0 p=1.00 | - |
| TEMP | 31/40 | 26/32 | 1/4 | 3 | 68.0 | 0/0 | 3/1 +2 p=0.62 | 3/1 +2 p=0.62 |
| TEMP-2 | 29/40 | 25/32 | 2/4 | 1 | 57.5 | 0/0 | 3/2 +1 p=1.00 | 3/2 +1 p=1.00 |
| SCRATCH-ONLY | 32/40 | 27/32 | 1/4 | 3 | 56.0 | 0/0 | 3/0 +3 p=0.25 | 3/0 +3 p=0.25 |
| TEMP-WORDS-ONLY | 32/40 | 28/32 | 2/4 | 0 | 32.0 | 0/0 | 5/1 +4 p=0.22 | 5/1 +4 p=0.22 |

Rule 1 (keep TEMP): **NO** {"a_net_ge_1_both": true, "net_pair1": 2, "net_pair2": 1, "b_over_ans_ok_both": false, "c_over_abstention_ok_both": true, "d_no_label_changing_parse_or_trunc": true, "bad_rows": []}
Driver: **n/a (rule 1 = NO)**
Noise: {"flips": {"CUR_pair": {"primary": 0, "all40": 0}, "TEMP_pair": {"primary": 1, "all40": 2}}, "threshold_half_max_flips_primary": 0.5, "mean_temp_net": 1.5, "above_noise": true, "net_swing_between_pairings": 1, "acc_all40_cur_pair": [30, 30], "acc_all40_temp_pair": [31, 29]}

Per type on primary board (net vs CUR): {"multi-session": {"n": 5, "TEMP-CUR": -1, "TEMP2-CUR2": -1, "SCRATCH-CUR": 0, "WORDS-CUR": 0}, "knowledge-update": {"n": 6, "TEMP-CUR": 0, "TEMP2-CUR2": 0, "SCRATCH-CUR": 0, "WORDS-CUR": 1}, "single-session-user": {"n": 6, "TEMP-CUR": 2, "TEMP2-CUR2": 2, "SCRATCH-CUR": 2, "WORDS-CUR": 2}, "single-session-assistant": {"n": 5, "TEMP-CUR": 0, "TEMP2-CUR2": 0, "SCRATCH-CUR": 0, "WORDS-CUR": 0}, "single-session-preference": {"n": 3, "TEMP-CUR": 0, "TEMP2-CUR2": -1, "SCRATCH-CUR": 0, "WORDS-CUR": 1}, "temporal-reasoning": {"n": 7, "TEMP-CUR": 1, "TEMP2-CUR2": 1, "SCRATCH-CUR": 1, "WORDS-CUR": 0}}
Discordant qids: 10
