#!/bin/bash
# usage: run.sh SECONDS cmd args...   (nice 19, single-thread BLAS, hard alarm timeout)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
S=$1; shift
exec nice -n 19 perl -e 'alarm shift; exec @ARGV' "$S" "$@"
