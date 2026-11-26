#!/usr/bin/env bash
# s13 Day-B resume script (run only after the UTC reset; see status-note.md). Never re-run finished scored arms.
set -uo pipefail
cd /agent/repos/support-agent
export LME_ALLOW_PAID=0 PYTHONPATH=.
unset LME_REPLAY
set -a; [ -f .env ] && . ./.env; set +a
C=spec/stages/s13-reader-robustness/checks
LOG=$C/dayB-log.txt
today=$(date -u +%F)
day=$(python3 -c "import json;print(json.load(open('results/lme/_budget/budget_day.json'))['day'])")
cnt=$(python3 -c "import json;print(json.load(open('results/lme/_budget/budget_day.json'))['count'])")
echo "== DAY-B START $(date -u +%FT%TZ) ledger day=$day count=$cnt" | tee -a "$LOG"
if [ "$day" = "$today" ] && [ "$cnt" -gt 100 ]; then echo "ABORT: ledger not reset (count $cnt on $today)" | tee -a "$LOG"; exit 2; fi

step() { # arm set [extra args...]
  arm=$1; set_=$2; shift 2
  echo "== $arm $set_ $(date -u +%T)" | tee -a "$LOG"
  python3 scripts/s13_replay.py --arm "$arm" --set "$set_" "$@" 2>&1 | grep -v '^  ' | tee -a "$LOG"
  rc=${PIPESTATUS[0]}
  echo "rc=$rc $(tr -d '\n ' < results/lme/_budget/budget_day.json)" | tee -a "$LOG"
  git add -A results/lme "$C" >/dev/null 2>&1; git commit -qm "s13 dayB $arm $set_ rc=$rc" >/dev/null 2>&1
  return $rc
}

# debug8 gate for the new code paths (5-session S packs); a failure stops that arm only.
step E2 debug8 || echo "E2 debug8 FAILED"
step D2 debug8 --limit 4 || echo "D2 debug8 FAILED"

# B2: TEMP vs fresh CUR-RERUN on the deeper (A75) and temporal-ordered (A82) M packs.
for s in m_union61_a75 m_union61_a82; do
  step CUR-RERUN $s; step TEMP $s
  python3 scripts/s13_summarize.py --set $s --arms CUR-RERUN TEMP --tag s5-b2-${s#m_union61_} 2>&1 | tee -a "$LOG"
  git add -A "$C" >/dev/null 2>&1; git commit -qm "s13 B2 summary $s" >/dev/null 2>&1
done
echo READY > $C/s5-b2-READY.txt

# B3: E2 on A75-M (compare with TEMP and CUR-RERUN from B2).
step E2 m_union61_a75 || echo "E2 B3 FAILED"
python3 scripts/s13_summarize.py --set m_union61_a75 --arms CUR-RERUN TEMP E2 --tag s5-b3 2>&1 | tee -a "$LOG"
echo READY > $C/s5-b3-READY.txt

# B4: D2 on the 12 deep-gold A75 qids (descriptive; TEMP/E2/CUR rows come from the A75-M runs).
step D2 deep_gold_a75 || echo "D2 B4 FAILED"
python3 scripts/s13_summarize.py --set deep_gold_a75 --arms CUR-RERUN TEMP E2 D2 --tag s5-b4 2>&1 | tee -a "$LOG"
git add -A "$C" >/dev/null 2>&1; git commit -qm "s13 B3/B4 summaries" >/dev/null 2>&1
echo READY > $C/s5-b4-READY.txt
echo "== DAY-B DONE $(date -u +%FT%TZ)" | tee -a "$LOG"
