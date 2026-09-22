#!/bin/sh
# Replays every load-bearing computation of this report. Pure exact arithmetic
# (fractions.Fraction / sympy); no floating point enters any decision.
PY=/private/tmp/claude-501/-Users-lucas-Documents-ChatGPT-maths/7baf73ae-8102-44e0-bdc9-082defbaaca5/scratchpad/venv/bin/python
cd "$(dirname "$0")"
echo "=== constants ==="       ; $PY mc.py
echo "=== witness 1 (vacuous) ===" ; $PY w1.py
echo "=== negative control ==="    ; $PY nc.py
echo "=== M+ refutes witness 1 ===" ; $PY mtest.py
echo "=== witness 2 (relaxation + M+) ===" ; $PY w3.py
echo "=== structural quadratics ===" ; $PY quad.py
echo "=== INDEPENDENT cross-check (polygon clipping) ===" ; $PY independent.py
