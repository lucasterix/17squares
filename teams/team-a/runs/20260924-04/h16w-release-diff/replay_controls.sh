#!/bin/bash
S=/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/h16w_release_cfe8ee4
H=teams/team-b/runs/20260923-01/h16w; PY=/opt/homebrew/bin/python3
cd $S || exit 2
run() { echo "### python $*"; local s=$(date +%s); perl -e 'alarm shift; exec @ARGV' 1500 $PY "$@" > /tmp/_o_$$ 2>&1; local rc=$?; tail -6 /tmp/_o_$$; echo "EXIT $rc ($(( $(date +%s)-s )) s)"; rm -f /tmp/_o_$$; }
run $H/h16w_lemmas_check.py
run $H/h16w_residual.py $H/cert/partial_w1050.json.gz
run $H/controls/e1_control.py
run $H/controls/random_control.py 21 20
run $H/controls/mutation_test.py $H/cert/cert_w1050.json.gz
run $H/controls/zdisk_control.py 21/20
run $H/controls/soundness_targets.py 21/20
echo ALLDONE
