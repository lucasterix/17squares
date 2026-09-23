"""kA_run.py -- c14-merge: run the NON-AUTHOR kernel (xaudit-c14-struct-decide's
xa_replay.py, byte-identical copy in kernelA/) on a certificate directory of our choice.

Disclosure: the adversary's xa_replay.py hard-codes PROD = ../c14-struct-decide/certs and
OUT = <its dir>/xa_out.  Instead of editing it, this wrapper imports the unchanged copy and
rebinds the two module globals before calling its main(); run_job reads them at call
time and the fork-context pool inherits them.  Nothing else is changed.

Usage: /opt/homebrew/bin/python3 kA_run.py LEVEL PROCS [CERTDIR [OUTDIR]]
  LEVEL in singles | msingles | pairs | mpairs (the only levels the kernel supports; it
  rejects coupled rows, so cpairs are out of its scope).  Defaults: certs/, kernelA_out/.
Resumable: jobs already in OUTDIR/LEVEL.jsonl are skipped (the kernel's own behaviour).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_replay as R   # noqa: E402


def main():
    level, procs = sys.argv[1], sys.argv[2]
    cdir = os.path.abspath(sys.argv[3]) if len(sys.argv) > 3 else os.path.join(HERE, "certs")
    odir = os.path.abspath(sys.argv[4]) if len(sys.argv) > 4 else os.path.join(HERE, "kernelA_out")
    R.PROD = cdir
    R.OUT = odir
    print(f"kernel A (xa_replay.py, sha256 7471b1ba...) level={level} PROD={cdir} OUT={odir}", flush=True)
    sys.argv = ["xa_replay.py", level, procs]
    R.main()


if __name__ == "__main__":
    main()
