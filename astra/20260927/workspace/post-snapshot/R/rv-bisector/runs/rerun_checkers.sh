#!/bin/bash
# rv-bisector: full re-run of g4b's three bisector checkers on the stored certificates (sequential, nice 10, 1 thread)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
G=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g4b-l3-cantrell
R=/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-bisector/runs
cd $R
/usr/bin/time -p nice -n 10 $G/checker/check_l3_bf $G/cert/l3bf_49_50_355_365.jsonl > rerun_l3bf.out 2> rerun_l3bf.err; echo "exit $?" >> rerun_l3bf.out
/usr/bin/time -p nice -n 10 $G/checker/check_l3_bf_far --partial $G/cert/l3bf_far_family_ok.jsonl > rerun_l3bf_far.out 2> rerun_l3bf_far.err; echo "exit $?" >> rerun_l3bf_far.out
/usr/bin/time -p nice -n 10 $G/checker/check_arch_bf_far --partial $G/cert/archbf_far_family_ok.jsonl > rerun_archbf_far.out 2> rerun_archbf_far.err; echo "exit $?" >> rerun_archbf_far.out
touch rerun.done
