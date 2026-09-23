"""run_controls.py -- runs this shard's byte-identical copy of c14x_controls.py with ROOT set to the
repository root (the copy sits one directory deeper than the producer's, so its relative ROOT
would point to teams/).  No other change."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_controls as C
C.ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", ".."))
assert os.path.exists(os.path.join(C.ROOT, "PROBLEM.tex")), C.ROOT
C.main()
