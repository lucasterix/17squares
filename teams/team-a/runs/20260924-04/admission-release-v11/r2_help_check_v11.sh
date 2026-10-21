#!/bin/sh
# O-R2-help repair check for release v1.1 (run 20260924-04, admission-release-v11).
# Old R2 = v1 copy (6549fc62...), new R2 = v11 copy. For each help/abbreviation argv the cwd
# contains a file of exactly that name holding an admissible grid, so "exit 0" would mean either
# the help action or verification of that file; the new R2 must exit 2 and print no verdict.
# Usage: sh teams/team-a/runs/20260924-04/admission-release-v11/r2_help_check_v11.sh
D=$(cd "$(dirname "$0")" && pwd); PY=/opt/homebrew/bin/python3
OLD="$D/../../20260923-04/admission-release/v1/admit_indep_R2.py"; NEW="$D/v11/admit_indep_R2.py"
W="$D/work/r2h"; rm -rf "$W"; mkdir -p "$W"; cd "$W" || exit 2
# the checker's scratch repair (admission-release-check/r2_help_check.sh sed) must equal the release file
sed 's/ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).")/ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).", add_help=False, allow_abbrev=False)/' "$OLD" > helpfix.py
cmp helpfix.py "$NEW" && echo "v11 R2 == check's scratch repair (byte-identical)"
test "$(diff "$OLD" "$NEW" | grep -c '^>')" = 1 && test "$(diff "$OLD" "$NEW" | grep -c '^<')" = 1 && echo "one-line change"
$PY -c 'import json;print(json.dumps({"L":"5","squares":[{"x":"%d/2"%(2*(i%5)+1),"y":"%d/2"%(2*(i//5)+1),"cos":"1","sin":"0"} for i in range(17)]}))' > grid.json
for a in -h --help --he --h --hel; do cp -- grid.json "./$a"; done
fail=0
for a in -h --help --he --h --hel; do
  $PY -I -B "$OLD" $a > o.out 2> o.err; co=$?
  $PY -I -B "$NEW" $a > n.out 2> n.err; cn=$?
  v=$(grep -c '"status"' n.out)
  echo "argv [$a]: old exit $co, new exit $cn, new verdict lines $v"
  [ "$cn" = 2 ] && [ "$v" = 0 ] || fail=1
done
for a in "--require grid.json" "--require-imp grid.json" "--witn grid.json" "--allow grid.json" "--qu grid.json" "--witnesses=1 grid.json"; do
  $PY -I -B "$OLD" $a > o.out 2> o.err; co=$?
  $PY -I -B "$NEW" $a > n.out 2> n.err; cn=$?
  v=$(grep -c '"status"\|exit=' n.out)
  echo "argv [$a]: old exit $co, new exit $cn, new verdict lines $v"
  [ "$cn" = 2 ] && [ "$v" = 0 ] || fail=1
done
# full option names are unchanged; a file named -h is still verified after --
for a in "grid.json" "--require-improvement grid.json" "--witnesses grid.json" "--allow-extra-keys grid.json" "--quiet grid.json" "-- -h" "--witnesses -- --help"; do
  $PY -I -B "$OLD" $a > o.out 2>&1; co=$?
  $PY -I -B "$NEW" $a > n.out 2>&1; cn=$?
  same=$($PY -c 'import json,sys
def f(p):
  t=open(p).read()
  try: d=json.loads(t)
  except Exception: return t
  d.pop("checker_sha256",None); return d
print(f("o.out")==f("n.out"))')
  echo "argv [$a]: old exit $co, new exit $cn, output equal up to checker_sha256: $same"
  [ "$co" = "$cn" ] && [ "$same" = True ] || fail=1
done
[ $fail = 0 ] && echo "R2 HELP CHECK OK" || { echo "R2 HELP CHECK FAILED"; exit 1; }
