"""kA_controls.py -- c14-merge: the adversary's positive controls (xaudit-c14-struct-decide
xa_controls.py, byte-identical copy in kernelA/) run against the MERGED certificate set.

Six exact ACTUAL configurations (14 axis-parallel squares + tilted squares, disjointness by
exact polygon clipping) are checked: the relaxation accepts them, and NO certified leaf of any
constant-level job (singles/pairs, complete or not) in the merged certs/ contains them.  A hit
would refute a certificate.  Disclosure: this wrapper only rebinds the module global PROD
(hard-coded to ../c14-struct-decide/certs in the copy) to c14-merge/certs; the result file is
written by the unchanged main() as kernelA/xa_controls.json.
Usage: /opt/homebrew/bin/python3 kA_controls.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "kernelA"))
import xa_controls as K   # noqa: E402

K.PROD = os.path.join(HERE, "certs")
print("xa_controls.py (sha256 43871f49...) PROD =", K.PROD, flush=True)
K.main()
