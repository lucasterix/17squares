#!/bin/bash
# bench_mem.sh OUTDIR: max RSS and wall time of one node evaluation per memory/speed switch variant (fresh copy each run)
L=/home/lucas/s17/17squares/research/claude-global-20260928/steps/local
H=$1; rm -rf $H; mkdir -p $H; cd $L; . .venv/bin/activate
export KLEDDAMAG_SRC=$HOME/s17/kleddamag/bounds/4.66001/global_src LP_SOLVER=simplex CHECK_SAFETY=1e-5
export CG_ROUNDS=1 CG_GAP=0.12 CG_GAP_MIN=-0.01
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1
NODES="tbnb_f8_c4:r.0.7.2.7.0.3.1.2.1 tbnb_f8_c3:r.1.7.2.7.1.3.1.2.0.0.1.2.2.3.0.1.0"
VARS="base:X=1 nosep:FAST_SEP=0 noevord:FAST_EVORD=0 boxc2:BOXC_MAX=2 combo:FAST_EVORD=0,BOXC_MAX=2"
for x in $NODES; do d=${x%%:*}; for v in $VARS; do vn=${v%%:*}; mkdir -p $H/$vn/$d/rows; cp $d/root.json $d/events.jsonl $H/$vn/$d/; cp -r $d/lib $H/$vn/$d/; done; done
for x in $NODES; do for v in $VARS; do
  while [ $(jobs -rp | wc -l) -ge ${PAR:-2} ]; do sleep 5; done
  d=${x%%:*}; n=${x#*:}; vn=${v%%:*}; envs=${v#*:}
  ( echo 900 > /proc/self/oom_score_adj; export ${envs//,/ }
    /usr/bin/time -f "TIME maxrss_kb=%M wall_s=%e" python3 -u head_eval.py $H/$vn/$d $n > $H/${vn}_$d.log 2>&1 ) &
done; done
wait
for f in $H/*.log; do echo "$(basename $f .log) $(grep -o 'maxrss_kb=[0-9]*\|wall_s=[0-9.]*' $f | tr '\n' ' ') $(grep HEAD_RESULT $f | tail -1 | grep -o '"status": "[a-z_]*"\|"M": [0-9.]*' | tr '\n' ' ')"; done > $H/SUMMARY
echo ALLDONE > $H/DONE
