#!/usr/bin/env bash
# fresh-v1 scored arms (SC8). Interleaved so time-of-day drift is not aligned with one arm. Stops on first failure.
set -e
cd "$(dirname "$0")/../../../.."
export LME_ALLOW_PAID=0
for arm in CUR-RERUN TEMP SCRATCH-ONLY TEMP-WORDS-ONLY CUR-RERUN-2 TEMP-2; do
  echo "=== $arm $(date -u +%H:%M:%S)"
  python3 scripts/s13_replay.py --arm "$arm" --set fresh_v1 2>&1 | grep -E "n_correct|real_calls|parse_fail\"|truncated_length|missing_context|leak guard" | tr -d '\n'
  echo
  cat results/lme/_budget/budget_day.json | tr -d '\n '; echo
done
echo ALLDONE
