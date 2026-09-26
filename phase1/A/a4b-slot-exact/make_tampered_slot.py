"""a4b-slot-exact negative control for stage 4: build a TAMPERED arc-consistency certificate in which the bin of
square 13 that contains its E1 pose (a genuine feasible pose, E1 itself) is additionally 'removed' in step 2
(13 <- 9), with the witness node set copied from another bin removed in that step (a valid-looking cover of the
current 9-bins).  Both checkers must reject it.  Writes cert_slot_<tag>_TAMPERSLOT.npz and the matching
cert_bb symlink-free copy cert_bb_<tag>_TAMPERSLOT.npz (identical stage-1 data)."""
import numpy as np, sys, shutil
from e1arb import SQ, fl
tag = sys.argv[1]
c = dict(np.load("cert_slot_%s.npz" % tag))
S = 65536; b13 = 512
x, y, th = fl(SQ[13]["x"]), fl(SQ[13]["y"]), fl(SQ[13]["th"]) - np.pi / 2
key = np.array([int(x * S // b13), int(y * S // b13), int((th * S + S) // b13)], np.int64)
k = [i for i in range(int(c["nsteps"])) if str(c["a%d" % i]) == "13" and str(c["b%d" % i]) == "9"][0]
rem, wa, wl, wk = c["rem%d" % k], c["wa%d" % k], c["wl%d" % k], c["wk%d" % k]
assert not (rem == key).all(1).any(), "E1 bin already removed?"
fin = c["final_13"]
assert (fin == key).all(1).any(), "E1 bin of 13 not in the final set?"
src = 0                                  # copy the witness set of removed bin 0
m = wa == src
new_rem = np.concatenate([rem, key[None]])
new_wa = np.concatenate([wa, np.full(m.sum(), len(rem))])
c["rem%d" % k] = new_rem; c["wa%d" % k] = new_wa
c["wl%d" % k] = np.concatenate([wl, wl[m]]); c["wk%d" % k] = np.concatenate([wk, wk[m]])
c["final_13"] = fin[~(fin == key).all(1)]
np.savez_compressed("cert_slot_%s_TAMPERSLOT.npz" % tag, **c)
shutil.copyfile("cert_bb_%s.npz" % tag, "cert_bb_%s_TAMPERSLOT.npz" % tag)
print("tampered step", k, "added bin", key.tolist(), "with", int(m.sum()), "copied witness nodes")
