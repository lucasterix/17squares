"""witness_control_r3.py -- c14r3-moving: the c14r2-merge witness control (witness_control.py, imported UNCHANGED,
no bytecode written) re-run on the round-2 merged jobs PLUS this worker's round-3 jobs (closure_r3.load_r3).
It rebinds only witness_control's three imported names merged_jobs / verdicts_A / verdicts_B to functions that
return the union job set and the union verdicts; the check itself is the merge's code.
The 23 exact relaxation witnesses concern si 12, 20, 111, 120, 155; round-3 jobs are si 4 and si 138, so the new
jobs cannot contain a witness restriction; the control shows the union stays consistent.
Usage: /opt/homebrew/bin/python3 witness_control_r3.py [--sources r3_sources.json]
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import closure_r3 as C3          # noqa: E402  (also puts the merge directory on sys.path)
import r2_closure as RC          # noqa: E402
import witness_control as WC     # noqa: E402

a = sys.argv[1:]
SRC = os.path.join(HERE, a[a.index("--sources") + 1]) if "--sources" in a else os.path.join(HERE, "r3_sources.json")
_jobs3, _A3, _B3, _ = C3.load_r3(SRC)


def merged_jobs():
    j = RC.merged_jobs()
    j.update(_jobs3)
    return j


def verdicts_A(jobs):
    A, m, f = RC.verdicts_A({k: v for k, v in jobs.items() if k not in _jobs3})
    A.update(_A3)
    return A, m, f


def verdicts_B(jobs):
    B, m, f = RC.verdicts_B({k: v for k, v in jobs.items() if k not in _jobs3})
    B.update(_B3)
    return B, m, f


WC.merged_jobs, WC.verdicts_A, WC.verdicts_B = merged_jobs, verdicts_A, verdicts_B
print("round-3 jobs added:", len(_jobs3))
WC.main()
