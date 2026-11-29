#!/usr/bin/env bash
# s13 Phase C (C1) resume script: CUR-RERUN and TEMP on the frozen fresh40 screen set.
# Run only after the UTC reset (2026-11-28 00:00 UTC). Never re-run finished scored arms.
# Gate: smoke3 then debug8 for both arms (a mechanics failure stops that arm only), then fresh40.
# H1, S4, R5, R6 are NOT in this script: not implemented yet (see method-cards.md).
set -uo pipefail
cd /agent/repos/support-agent
export LME_ALLOW_PAID=0 PYTHONPATH=.
unset LME_REPLAY
set -a; [ -f .env ] && . ./.env; set +a
C=spec/stages/s13-reader-robustness/checks
LOG=$C/dayC-log.txt
today=$(date -u +%F)
day=$(python3 -c "import json;print(json.load(open('results/lme/_budget/budget_day.json'))['day'])")
cnt=$(python3 -c "import json;print(json.load(open('results/lme/_budget/budget_day.json'))['count'])")
echo "== DAY-C START $(date -u +%FT%TZ) ledger day=$day count=$cnt" | tee -a "$LOG"
if [ "$day" = "$today" ] && [ "$cnt" -gt 100 ]; then echo "ABORT: ledger not reset (count $cnt on $today)" | tee -a "$LOG"; exit 2; fi

step() { # arm set [extra args...]
  arm=$1; set_=$2; shift 2
  echo "== $arm $set_ $(date -u +%T)" | tee -a "$LOG"
  python3 scripts/s13_replay.py --arm "$arm" --set "$set_" "$@" 2>&1 | grep -v '^  ' | tee -a "$LOG"
  rc=${PIPESTATUS[0]}
  echo "rc=$rc $(tr -d '\n ' < results/lme/_budget/budget_day.json)" | tee -a "$LOG"
  git add -A results/lme "$C" >/dev/null 2>&1; git commit -qm "s13 dayC $arm $set_ rc=$rc" >/dev/null 2>&1
  return $rc
}

for s in smoke3 debug8; do
  for a in CUR-RERUN TEMP; do step $a $s || echo "$a $s FAILED: stop this arm"; done
done

# C1 scored screen: frozen fresh40 (first selection-clean board). Arms run independently.
step CUR-RERUN fresh40 --allow-fresh40 || echo "CUR-RERUN fresh40 FAILED"
step TEMP fresh40 --allow-fresh40 || echo "TEMP fresh40 FAILED"
python3 scripts/s13_summarize.py --set fresh40 --arms CUR-RERUN TEMP --tag s6-c1 2>&1 | tee -a "$LOG"
git add -A "$C" >/dev/null 2>&1; git commit -qm "s13 C1 summary fresh40" >/dev/null 2>&1
echo READY > $C/s6-c1-READY.txt
echo "== DAY-C DONE $(date -u +%FT%TZ)" | tee -a "$LOG"
