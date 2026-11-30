# s14 planted-bug results (S1k)

Control (unmutated scratch copy, all plant test files): PASS

| # | severity | bug | caught by | result |
|---|---|---|---|---|
| 1 | BLOCKING | real_calls=0 / non-real run included in an accuracy table | `tests/test_s14_ledger.py` | CAUGHT |
| 2 | BLOCKING | query row that fell back to the raw question counted as the method | `tests/test_s14_query.py` | CAUGHT |
| 3 | BLOCKING | query planner takes the dataset type label | `tests/test_s14_query.py` | CAUGHT |
| 4 | BLOCKING | ERN-labelled row served by another model id is accepted | `tests/test_s14_ernie.py` | CAUGHT |
| 5 | MAJOR | reasoning_tokens reported as 0 when the provider omits it | `tests/test_s14_logging.py` | CAUGHT |
| 6 | BLOCKING | _abs twin of a banned id not recognised by the leak guard | `tests/test_s14_fresh_v2.py, tests/test_s13_leak_guard.py` | CAUGHT |
| 7 | MAJOR | extraction quote not present in the session counted as valid | `tests/test_s14_extract.py` | CAUGHT |
| 8 | MAJOR | agent controller lets `answer` through on an update question without later_mentions | `tests/test_s14_agent.py` | CAUGHT |
| 9 | MAJOR | embedding unit above 512 tokens silently not flagged | `tests/test_s14_truncation.py` | CAUGHT |
| 10 | MAJOR | PARTIAL/ABSENT-gold row counted as a reader gain | `tests/test_s14_stats.py` | CAUGHT |
