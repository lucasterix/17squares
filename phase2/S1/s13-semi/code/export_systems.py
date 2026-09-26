"""p2-s13-semi: export the node-system definitions used by the producer (row order per position, member raw
branches with their aligned rows).  The checkers re-derive and validate this file; they never trust it blindly."""
import json, os, sys, hashlib
sys.dont_write_bytecode = True
import common as C
out = dict(var=C.VNAME, pose=C.POSE, tight3=C.TIGHT3, alt=C.ALT, branch_rows=C.BRANCH_ROWS,
           systems=[])
for si, s in enumerate(C.SYSTEMS):
    rep, al = C.SYSROWS[si]
    mem = C.CLASS_LIST[s[1] if s[0] == "cls" else s[2]]
    out["systems"].append(dict(si=si, kind=s[0], alt=None if s[0] == "cls" else s[1],
                               cls=s[1] if s[0] == "cls" else s[2], members=mem, rep=rep, aligned=al))
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "systems.json")
blob = json.dumps(out).encode()
open(fn, "wb").write(blob)
print("systems", len(out["systems"]), "sha256", hashlib.sha256(blob).hexdigest())
