#!/bin/sh
# Interface probes (informative; single rows; one process). Replay: sh probe.sh > probe.out.txt 2>&1
N=/opt/homebrew/bin/node; C=inputs/candidate_46198.json; S=55bd4599a2b343456f375b977f82bac71fa1800d5803b4139f33e7036b610056
q(){ /opt/homebrew/bin/python3 -c "import json,sys;d=json.load(sys.stdin);print(d['status'],d['parent_side'],d['minimum_units'],d['complete'])"; }
echo "frozen, no --A, row 2474:";      $N inputs/scan_bounded_L.js --certificate $C --expected-sha $S --start 2474 --stop 2475 2>/dev/null | q
echo "frozen, --A 99853/100000, row 2474:"; $N inputs/scan_bounded_L.js --certificate $C --expected-sha $S --A 99853/100000 --start 2474 --stop 2475 2>/dev/null | q
echo "repaired, no --A, row 2474:";    $N scan_bounded_L.repaired.js --certificate $C --expected-sha $S --start 2474 --stop 2475 2>/dev/null | q
echo "repaired, no --A, row 6237:";    $N scan_bounded_L.repaired.js --certificate $C --expected-sha $S --start 6237 --stop 6238 2>/dev/null | q
echo "repaired, --A 199706/200000 (equal value), row 6237:"; $N scan_bounded_L.repaired.js --certificate $C --expected-sha $S --A 199706/200000 --start 6237 --stop 6238 2>/dev/null | q
echo "repaired, --A default value (must refuse):"; $N scan_bounded_L.repaired.js --certificate $C --expected-sha $S --A 99974999999/100000000000 --start 2474 --stop 2475 2>&1 | grep -o 'Error: [^/]*' | head -1
for bad in '2306504447/500000000/7' '-2306504447/500000000' '2306504447/-500000000' '2306504447'; do
  T=$(mktemp ./mut.XXXXXX); /opt/homebrew/bin/python3 - "$bad" "$T" <<'PY'
import sys
raw=open('inputs/candidate_46198.json').read()
old='"L":"2306504447/500000000"'
assert raw.count(old)==1, 'L key format'
open(sys.argv[2],'w').write(raw.replace(old,'"L":"%s"'%sys.argv[1]))
PY
  TS=$(shasum -a 256 $T | cut -d' ' -f1)
  echo "repaired, L='$bad' (must refuse):"; $N scan_bounded_L.repaired.js --certificate $T --expected-sha $TS --start 0 --stop 1 2>&1 | grep -o 'Error: [^/]*' | head -1
  echo "frozen,   L='$bad':"; $N inputs/scan_bounded_L.js --certificate $T --expected-sha $TS --A 99853/100000 --start 0 --stop 1 2>&1 | grep -o 'Error: [^\n]*\|"status": "[A-Z_]*"' | head -1
  rm -f $T
done
