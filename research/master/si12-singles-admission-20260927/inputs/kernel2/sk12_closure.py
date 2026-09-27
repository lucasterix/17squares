"""sk12_closure.py -- c14r3-si12: WRAPPER running the non-author closure computation sk_closure.py (byte-identical copy
from si20-kernel-check, commit 62e782b7) for si 12.  Disclosed changes, by monkeypatching only:
  1. sk12_verify is imported first, so SV.PROD / SV.pinned / SV.check_header are the si-12 versions (see there);
  2. the literal si-20 hole set [[1,1],[2,2]] passed by sk_closure.main to SK.cell_universe is replaced by the
     si-12 hole set [[0,1],[1,2]] (the universe of 9 cells x 2 signs = 18 types is then computed by the kernel).
The coverage rule (exact strip sweep, clipped boxes, label exchange only for equal types) and the closure rule
(excluded iff some type is a closed single or some sub-pair is a closed pair; all 1140 multisets) are unchanged.
Usage (from kernel2/): python3 sk12_closure.py VERDICTS.json CLOSURE.json SHARDFILE [...]"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk12_verify          # noqa: E402,F401  (patches sk_verify for si 12)
import sk_strong as SK      # noqa: E402
import sk_closure as SC     # noqa: E402

_orig = SK.cell_universe


def _cu(holes):
    if [list(h) for h in holes] == [[1, 1], [2, 2]]:
        return _orig([[0, 1], [1, 2]])
    return _orig(holes)


SK.cell_universe = _cu
if __name__ == "__main__":
    SC.main()
