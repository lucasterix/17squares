"""rt_run.py -- [mov-a, run 20260923-04] NEW wrapper; the producer files are NOT modified.

Why: the float discovery LP (flt_lp.solve, labelled discovery only) raised
RuntimeError("unbounded dual") three times on the same box of
mctriples_138_1e110e11-1e110e22-1e220e22_pmm (logs/run_mctriples_ABE.log), which kills
the whole job.  This wrapper catches a RuntimeError raised inside
c14x_tile.solve_box (used by the tiler for the box LP tree and for the centre test)
and reports the box as "open" (no certificate), so the tiler bisects the box and
retries on the halves, exactly as for any box it cannot certify.  A box that is still
uncertified at the depth limit stays an OPEN leaf (the job is then incomplete).

Nothing else changes: same job tuples, same certificate files and summary format,
same entry point c14x_run.main (batch mode re-spawns THIS file, so the patch also
applies in the worker processes).  Certificates are evidence only after the
byte-identical verifier c14x_verify.py (which imports no producer tiler code)
re-checks every Farkas leaf in exact rational arithmetic and the covering.

Usage: identical to c14x_run.py, e.g.
  python3 rt_run.py mctriples --fdomain --select sel.json --only 138 --procs 1 --depth 15
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_tile as TT                      # noqa: E402

_solve_box = TT.solve_box


def solve_box(*a, **k):
    try:
        return _solve_box(*a, **k)
    except RuntimeError as e:               # float LP trouble: treat the box as uncertified
        sys.stderr.write(f"[rt_run] RuntimeError caught in solve_box: {e}; box left uncertified\n")
        return "open", None, 0


TT.solve_box = solve_box
import c14x_run as RUN                      # noqa: E402

RUN.__file__ = os.path.abspath(__file__)    # batch sub-processes run this wrapper

if __name__ == "__main__":
    RUN.main()
