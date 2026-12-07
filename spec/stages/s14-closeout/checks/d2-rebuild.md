# V7 D2 offline rebuild and V8 relabel (s14 S1e)

0 LLM calls. Extract prompts rebuilt per packed session with `lme.s13_methods.extract_one_messages` from the saved A75 pack.

- D2 run: `results/lme/S13-D2__deep_gold_a75/20261127_020146`
- **Verdict: V7 PASS: no empty session text; every gold session is in the rebuilt prompts; D2 stays valid on this check (the all-NONE outputs were model replies to non-empty prompts)**
- Rule (methods V7): any empty session text means harness bug and D2 INVALID.

## Per qid

| qid | prompts (saved calls) | input chars (total) | session ids in prompt | gold session(s) in prompt | gold quote found | empty |
|---|---|---:|---|---|---|---|
| 720133ac | 10 (10) | 124550 | s351, s382, s205, s453, s058, s070, s249, s251, s403, s294 | yes: answer_c9dfeaea_2->s205, answer_c9dfeaea_1->s453 | 1/1, 1/1 | no |
| gpt4_98f46fc6 | 10 (10) | 149708 | s005, s366, s401, s215, s361, s386, s095, s448, s305, s359 | yes: answer_5850de18_2->s215, answer_5850de18_1->s366 | 1/1, 1/1 | no |
| 32260d93 | 10 (10) | 145639 | s298, s289, s408, s111, s416, s293, s176, s369, s363, s223 | yes: answer_0250ae1c->s369 | 1/1 | no |
| e4e14d04 | 10 (10) | 131680 | s215, s305, s023, s033, s325, s166, s354, s295, s370, s055 | yes: answer_cf425855_1->s033, answer_cf425855_2->s305 | 1/1, 1/1 | no |
| gpt4_21adecb5 | 10 (10) | 155421 | s244, s222, s081, s355, s343, s072, s429, s233, s430, s210 | yes: answer_1e2369c9_1->s233, answer_1e2369c9_2->s430 | 1/1, 1/1 | no |

Checks on the rebuild: prompt count equals saved `n_extract_calls`, instruction sha256 equals the saved `extract_prompt_sha256`, saved notes are `(no relevant notes were extracted)` with 3-token replies:

- 720133ac: count match True, instruction hash match True, saved all-NONE True, gold pack status ALL
- gpt4_98f46fc6: count match True, instruction hash match True, saved all-NONE True, gold pack status ALL
- 32260d93: count match True, instruction hash match True, saved all-NONE True, gold pack status ALL
- e4e14d04: count match True, instruction hash match True, saved all-NONE True, gold pack status ALL
- gpt4_21adecb5: count match True, instruction hash match True, saved all-NONE True, gold pack status ALL

## V8 relabel

- D2 ran on A75 retrieved packs (k=10, hybrid RRF; context_run = A75 union61), not on oracle packs. Ledger label: `S13-D2-on-A75-packs`; the run folder is not renamed.
- Verified from saved config: `ran_on_a75_retrieved_packs_not_oracle` = True ({'results/lme/A75__m_union61/20261121_224720': {'arch': 'A75', 'context': 'F-RETRIEVE', 'rank': 'E-RRF', 'k': 10}}).

## Caveat

The original extract prompts were not stored; this rebuilds them with the same code from the same saved pack. Matching call count and instruction hash, plus the saved 3-token replies, support the rebuild; they cannot prove byte equality of each prompt.
