#!/bin/zsh
# sb3 bundle self-test: (1) untied: produce + verify a SEMI-Burns leaf (paths A and B) and refuse a bad binding;
# (2) tied: check_tsb.py on a stored certificate (exit 0 expected).  PY = python with python-flint >= 0.9, mpmath, numpy.
PY=${PY:-python3}; H=$(cd $(dirname $0) && pwd)
export SB3_CHECK_PY=$PY SB3_HOME=$H/code
rm -rf $H/test/untied_run; $PY $H/code/sbh_ext.py $H/test/untied_node.json $H/test/untied_run; e1=$?
$PY $H/code/check_tsb.py $H/test/tsb_cert.json $H/test/tsb_node.json | tail -1; e2=$?
echo "selftest untied=$e1 tied=$e2"; [ $e1 -eq 0 ] && [ $e2 -eq 0 ]
