#!/bin/sh
# Objection O-R2-help: admit_indep_R2.py exits 0 on -h/--he/--help without reading a file; repair
# add_help=False, allow_abbrev=False demonstrated on a scratch copy (the release is not modified).
D=$(cd "$(dirname "$0")" && pwd); PY=/opt/homebrew/bin/python3; R2="$D/work/v1/admit_indep_R2.py"
mkdir -p "$D/tmp/r2h"; cd "$D/tmp/r2h" || exit 2
for a in -h --he --help; do $PY -I -B "$R2" $a > /dev/null 2>&1; echo "R2 $a -> exit $?"; done
sed 's/ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).")/ap = argparse.ArgumentParser(description="Independent exact admission checker (17 unit squares).", add_help=False, allow_abbrev=False)/' "$R2" > helpfix.py
test "$(diff "$R2" helpfix.py | grep -c '^>')" = 1 && echo "repair is a one-line change"
for a in -h --he --help; do $PY -I -B helpfix.py $a > /dev/null 2>&1; echo "R2-repaired $a -> exit $?"; done
$PY -I -B helpfix.py --witnesses -- "$D/work/v1/control_packing_at_V.json" > /dev/null; echo "R2-repaired V-control -> exit $?"
grep -n "\['--', str(candidate)\]" "$D/work/v1/crosscheck_v1.py" | head -1
