#!/bin/zsh
# p2-s1-scout: all-class FLOAT checks for P13 (run sequentially; one heavy process)
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 LINBOX=1
PY=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/venv/bin/python
P="P13(t0,t3,t8,t7)"
echo "== fibre bootstrap p=0, all classes"; STOPFAIL=1 $PY fbootstrap.py "$P" 0.1 0 1 | tail -2
echo "== fibre bootstrap p=0, all classes, HINF 1.3"; STOPFAIL=1 $PY fbootstrap.py "$P" 0.1 0 1.3 | tail -2
echo "== central box D=0.05 h=0.01 all classes"; $PY central.py "$P" 0.05 0.01 all | tail -2
echo "== central box D=0.1 h=0.005 all classes"; $PY central.py "$P" 0.1 0.005 all | tail -2
echo "== node (0,0,0,0.01) D=0.05 h=0.005 all classes"; $PY hybrid2.py node "$P" 0,0,0,0.01 0.05 all 0.005 | tail -1
echo "== node (-0.01,0,0,0) D=0.05 h=0.005 all classes"; $PY hybrid2.py node "$P" -0.01,0,0,0 0.05 all 0.005 | tail -1
echo "== node (0,0,0,0.05) D=0.05 h=0.02 all classes"; $PY hybrid2.py node "$P" 0,0,0,0.05 0.05 all 0.02 | tail -1
echo "== node (-0.05,0,0,0) D=0.05 h=0.018 all classes"; $PY hybrid2.py node "$P" -0.05,0,0,0 0.05 all 0.018 | tail -1
