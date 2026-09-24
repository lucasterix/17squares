"""kA_run.py -- c14r2-merge: run the NON-AUTHOR kernel A (xaudit-c14-struct-decide's xa_replay.py,
byte-identical copy in kernelA/, sha256 7471b1ba...) on a certificate directory of our choice.

Disclosure: xa_replay.py hard-codes PROD (certificate dir) and OUT (result dir) as module globals.
This wrapper imports the unchanged module and rebinds those two globals before calling its main()
(the same device as teams/team-a/runs/20260923-01/c14-merge/kA_run.py).  Nothing else changes.
Usage: /opt/homebrew/bin/python3 kA_run.py LEVEL PROCS [CERTDIR [OUTDIR]]
  LEVEL in singles | msingles | pairs | mpairs.  Defaults certs/ and kA_out/.
Resumable: jobs already present in OUTDIR/LEVEL.jsonl are skipped (the kernel's own behaviour).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_replay as R   # noqa: E402


def main():
    level, procs = sys.argv[1], sys.argv[2]
    assert int(procs) <= 2, "at most two processes"
    cdir = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(HERE, "certs")
    odir = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else os.path.join(HERE, "kA_out")
    R.PROD = cdir
    R.OUT = odir
    print(f"kernel A (xa_replay.py) level={level} PROD={cdir} OUT={odir}", flush=True)
    sys.argv = ["xa_replay.py", level, procs]
    R.main()


if __name__ == "__main__":
    main()
