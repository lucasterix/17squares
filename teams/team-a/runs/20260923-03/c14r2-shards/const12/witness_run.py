"""witness_run.py (NEW, shard c14r2 const12): runs the byte-identical shard_witness.main with the
float discovery's node cap raised (env WITNESS_NODES, default 60000) -- discovery only; the
exact check (shard_witness.exact_check, verifier rows) is unchanged.
Usage: as shard_witness.py."""
import os
import shard_witness as W
import c14x_tile as TT
_orig = TT.center_feasible
N = int(os.environ.get("WITNESS_NODES", "60000"))
TT.center_feasible = lambda st, regs, sg, box, nodes: _orig(st, regs, sg, box, max(nodes, N))
W.main()
