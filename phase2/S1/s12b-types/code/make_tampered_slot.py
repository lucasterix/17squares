"""p2-s12b-types negative control for stage 4 (adapted from a4b make_tampered_slot.py): build a TAMPERED
arc-consistency certificate in which the bin of square 4 that contains its E1 pose (a genuine feasible pose) is
additionally 'removed' in the first step 4 <- 13, with the witness node set copied from another bin removed in that
step (a valid-looking cover of the current 13-bins).  The copied witness entries are placed FIRST so that the
checkers reach them immediately.  Both checkers must reject the certificate.
Writes data/cert_slot_<tag>_TAMPERSLOT.npz and data/cert_bb_<tag>_TAMPERSLOT.npz (identical stage-1 data)."""
import numpy as np, sys, shutil, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "inputs"))
from e1arb import SQ, fl
DATA = os.path.join(HERE, "..", "data")
tag = sys.argv[1]
c = dict(np.load(os.path.join(DATA, "cert_slot_%s.npz" % tag)))
S = 65536; b = 512
x, y, th = fl(SQ[4]["x"]), fl(SQ[4]["y"]), fl(SQ[4]["th"]) - np.pi / 2
key = np.array([int(x * S // b), int(y * S // b), int((th * S + S) // b)], np.int64)
k = 0
assert str(c["a0"]) == "4" and str(c["b0"]) == "13"
rem, wa, wl, wk = c["rem0"], c["wa0"], c["wl0"], c["wk0"]
assert not (rem == key).all(1).any(), "E1 bin already removed?"
assert (c["final_4"] == key).all(1).any(), "E1 bin of 4 not in the final set?"
m = wa == 0
new_rem = np.concatenate([rem, key[None]])
c["rem0"] = new_rem
c["wa0"] = np.concatenate([np.full(m.sum(), len(rem)), wa])
c["wl0"] = np.concatenate([wl[m], wl]); c["wk0"] = np.concatenate([wk[m], wk])
c["final_4"] = c["final_4"][~(c["final_4"] == key).all(1)]
np.savez_compressed(os.path.join(DATA, "cert_slot_%s_TAMPERSLOT.npz" % tag), **c)
shutil.copyfile(os.path.join(DATA, "cert_bb_%s.npz" % tag), os.path.join(DATA, "cert_bb_%s_TAMPERSLOT.npz" % tag))
print("tampered step 0 (4<-13): added E1 bin of 4", key.tolist(), "with", int(m.sum()), "copied witness nodes (placed first)")
