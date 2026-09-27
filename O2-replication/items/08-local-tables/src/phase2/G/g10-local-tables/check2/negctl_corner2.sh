#!/bin/sh
# negative controls for check_corner2.py (each must exit 1), positive control is the main run (exit 0)
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
B=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g10-local-tables
T=$B/certs/corner2_R08729.tree
mkdir -p $B/certs/negctl
export STOPFIRST=1
echo "N1 tree(0.8729) verified at R=0.873:"; $PY $B/check2/check_corner2.py 873/1000 $T; echo "exit=$?"
# N2 root split replaced by C
( printf 'C'; tail -c +2 $T ) > $B/certs/negctl/corner_n2.tree
echo "N2 root record -> C:"; $PY $B/check2/check_corner2.py 8729/10000 $B/certs/negctl/corner_n2.tree; echo "exit=$?"
# N3 delete record 1000
( head -c 999 $T; tail -c +1001 $T ) > $B/certs/negctl/corner_n3.tree
echo "N3 one record deleted:"; $PY $B/check2/check_corner2.py 8729/10000 $B/certs/negctl/corner_n3.tree; echo "exit=$?"
# N4 first 'C' after position 100 replaced by 'Y'
$PY -c "
s=open('$T').read(); k=s.index('C',100); open('$B/certs/negctl/corner_n4.tree','w').write(s[:k]+'Y'+s[k+1:])"
echo "N4 a C leaf relabelled Y:"; $PY $B/check2/check_corner2.py 8729/10000 $B/certs/negctl/corner_n4.tree; echo "exit=$?"
