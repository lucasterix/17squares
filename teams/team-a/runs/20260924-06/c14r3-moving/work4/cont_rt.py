"""cont_rt.py -- c14r3-moving (Team A run 20260924-06). NEW 12-line launcher; disclosed; no evidence by itself.

Runs the byte-identical mov-d continuation driver c14x_cont.py with the byte-identical mov-a
flt_lp guard rt_run.py applied (rt_run replaces c14x_tile.solve_box by a wrapper that reports a
float-LP RuntimeError box as uncertified, so the tiler bisects it).  Importing rt_run (not as
__main__) applies exactly that patch.  c14x_cont re-spawns os.path.abspath(__file__) for every
slice; rebinding its module global __file__ to THIS file makes the slice workers run the guard too.
All certificates are re-checked by both kernels (c14x_verify.py byte-identical; kc_replay non-author).
Usage: identical to c14x_cont.py, e.g.  python3 cont_rt.py run mtriples SEL.json --procs 3 --slice 1200 --depth 12 --symm
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rt_run            # noqa: E402,F401  (applies the solve_box guard to c14x_tile)
import c14x_cont as C    # noqa: E402

C.__file__ = os.path.abspath(__file__)

if __name__ == "__main__":
    import c14x_tile as TT
    assert TT.solve_box.__module__ == "rt_run", "guard not applied"
    C.main()
