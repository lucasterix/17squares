#!/bin/bash
# cons-check-cons-class replays (sequential; one node process at a time). Writes only under ./replay/.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
OBJ="$(cd "$HERE/../../20260923-01/cons-class" && pwd)"
R="$HERE/replay"; mkdir -p "$R"
cd "$HERE"
sha256sum "$OBJ/campaigns/C04-calib-replay/runner_snapshot.js" "$OBJ/runner/class_search_v2.js" "$OBJ/campaigns/M03-caphom/runner_snapshot.js" "$OBJ/seeds/E1V_float.json" > "$R/hashes.txt"
# 1. calibration gate with the C04 snapshot (the runner that produced the gate records)
node "$OBJ/campaigns/C04-calib-replay/runner_snapshot.js" search --n 11 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 83 --first 5 --starts 1 --minutes 10 --out "$R/c04snap_n11W_s83_k5" --quiet > "$R/c04snap_n11W.log" 2>&1
node "$OBJ/campaigns/C04-calib-replay/runner_snapshot.js" search --n 10 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 3001 --first 28 --starts 1 --minutes 10 --out "$R/c04snap_n10W_s3001_k28" --quiet > "$R/c04snap_n10W.log" 2>&1
# 2. same with runner v2 (retention into ./replay/retain_v2)
node "$OBJ/runner/class_search_v2.js" search --n 11 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 83 --first 5 --starts 1 --minutes 10 --out "$R/v2_n11W_s83_k5" --batch CHK_v2_n11W --retainRoot "$R/retain_v2" --commit checker-replay --quiet > "$R/v2_n11W.log" 2>&1
node "$OBJ/runner/class_search_v2.js" search --n 10 --tau W --family freeprefix:uniform --Lswitch 4.80 --seed 3001 --first 28 --starts 1 --minutes 10 --out "$R/v2_n10W_s3001_k28" --batch CHK_v2_n10W --retainRoot "$R/retain_v2" --commit checker-replay --quiet > "$R/v2_n10W.log" 2>&1
# 3. negative controls of runner v2
node "$OBJ/runner/class_search_v2.js" negcontrol --cfg "$OBJ/campaigns/C03-calib/n10W_fp_uniform/best.json" --retainRoot "$R/negcontrol_v2" --out "$R/negcontrol_v2.json" > "$R/negcontrol_v2.log" 2>&1 || true
# 4. M03 E1V_j1 start 6 (demoted set {5}, unjittered) with the M03 snapshot
node "$OBJ/campaigns/M03-caphom/runner_snapshot.js" search --family caphom --tau M --seedcfg "$OBJ/seeds/E1V_float.json" --seed 6101 --perSet 2 --demoteSets "0;3;4;5;7;8;13" --chK 12 --chMaxMin 150 --first 6 --starts 1 --minutes 29 --out "$R/m03_E1V_j1_k6" --batch CHK_M03_k6 --retainRoot "$R/retain_m03" --commit checker-replay --quiet > "$R/m03_k6.log" 2>&1
echo REPLAYS_DONE
