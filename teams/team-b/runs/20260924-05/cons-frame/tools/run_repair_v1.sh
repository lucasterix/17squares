#!/bin/sh
# cons-frame reuse repairs (queue B-20260923-004 rev 8): regenerates every output under repair_v1/ (about 1.5 min,
# one process at a time). repair_v1/ must not exist (retain_v2 never overwrites a retained record; a rerun into an
# existing directory would add numeric suffixes). Needs the local census/census_v1.json for the scope scan (the file
# is git-excluded, see EXCLUDED_FILES_MANIFEST.json); everything else reads committed inputs.
# usage: sh tools/run_repair_v1.sh
set -e
cd "$(dirname "$0")/.."
test ! -e repair_v1 || { echo "repair_v1 exists; move it away first" >&2; exit 1; }
mkdir -p repair_v1/retention_control_v4/fixedtest
# 1. capacity-cache repair: permutation control, exact L3-L5 realisations, dry scope scan, census_v2 driver smoke test
python tools/perm_control_v1.py repair_v1/perm_control_v1.json
python tools/exact_levels_v3.py repair_v1/exact_levels_v3
python tools/capcache_scope_scan_v1.py repair_v1/capcache_scope_scan_v1.json > /dev/null
python census/census_v2.py repair_v1/census_v2_smoke.json --sources 20260923-01/cons-lpx --max-files 80 > /dev/null
# 2. raw retention: negative controls through each runner's finishStart(), lineage checks, fixedTest path, replays
R=repair_v1/retention_control_v4
python tools/retention_inject_v1.py $R/injections_v1.json
node fe_search_v4.js --retentionControl $R/injections_v1.json --out $R/fe_search_v4
node comparator/cons_free_search_ret_v1.js --retentionControl $R/injections_v1.json --out $R/cons_free_search_ret_v1
python tools/retention_control_v4_check.py $R/retention_control_v4_check.json $R/injections_v1.json $R/fe_search_v4 $R/cons_free_search_ret_v1
node fe_search_v4.js --fixedTest $R/E1V_float.json --stratum 2,1,1,2/1111 --order '[0,3,4,5,7,8,13,2,11,14,1,9,12,16,10,6,15]' --L 4.675530092604551 --retainBase $R/fixedtest/retained --tag FT_E1V > $R/fixedtest/fixedtest_U_minus_1e-9.json
node fe_search_v4.js --fixedTest $R/E1V_float.json --stratum 2,1,1,2/1111 --order '[0,3,4,5,7,8,13,2,11,14,1,9,12,16,10,6,15]' --L 4.70 --retainBase $R/fixedtest/retained --tag FT_E1V > $R/fixedtest/fixedtest_4p70.json
node tools/lineage_check_v1.js $R/lineage_check_controls.json $R/fe_search_v4/retained/*/*.json $R/cons_free_search_ret_v1/retained/*/*.json $R/fixedtest/retained/*/*.json
python tools/replay_regress_v1.py repair_v1/replay_v4
node tools/lineage_check_v1.js repair_v1/replay_v4/lineage_check_replays.json repair_v1/replay_v4/*/retained/*/*.json
echo done
