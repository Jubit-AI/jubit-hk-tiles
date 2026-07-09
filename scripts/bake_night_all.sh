#!/usr/bin/env bash
# Bake a night-graded DZI for each HD district: (stitch day tiles | use _graded.png)
# -> weather_grade night -> make_dzi -> viewer/<district>-night.{dzi,_files}. Idempotent.
set -uo pipefail
cd "$(dirname "$0")/.."
WORK=/tmp/night-bake; mkdir -p "$WORK"; LOG="$WORK/bake.log"; : > "$LOG"
ok=0; fail=0
for d in "$@"; do
  echo "=== $d ===" | tee -a "$LOG"
  DAY="scripts/out/$d/_graded.png"
  if [ ! -f "$DAY" ]; then
    DAY="$WORK/$d-day.png"
    uv run python scripts/dzi_stitch.py "viewer/$d.dzi" "$DAY" >>"$LOG" 2>&1 || { echo "  STITCH FAIL $d" | tee -a "$LOG"; fail=$((fail+1)); continue; }
  fi
  uv run python scripts/weather_grade.py --scenario night --in "$DAY" --out "$WORK/$d-night.png" >>"$LOG" 2>&1 || { echo "  GRADE FAIL $d" | tee -a "$LOG"; fail=$((fail+1)); continue; }
  uv run python scripts/make_dzi.py --in "$WORK/$d-night.png" --out "viewer/$d-night" >>"$LOG" 2>&1 || { echo "  DZI FAIL $d" | tee -a "$LOG"; fail=$((fail+1)); continue; }
  echo "  OK $d" | tee -a "$LOG"; ok=$((ok+1))
  rm -f "$WORK/$d-day.png" "$WORK/$d-night.png"
done
echo "=== DONE: $ok ok, $fail fail ===" | tee -a "$LOG"
