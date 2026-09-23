"""closure_refined.py (shard c14r2 const12, NEW; reads ONLY certs/verify.json written by the
byte-identical producer verifier).  Reports, for si 12:
  (V)  the verifier's own closure (c14x_verify.closure_of), copied from verify.json;
  (R)  the sign-wise refined closure, decoupled jobs only;
  (RC) the sign-wise refined closure, decoupled and coupled jobs.
Refined closure: a multiset M = (c1,c2,c3) of cells is excluded if for EVERY sign vector
(s1,s2,s3) there are an index set S (|S| = 1, 2 or 3) and a VERIFIED COMPLETE job whose cells
and signs are (c_q, s_q), q in S, in some order.
Proof (C14X.md s4 applied per sign vector): take a packing with T squares in cells c1,c2,c3,
signs s1,s2,s3, tilts t1,t2,t3, and a complete job J for the sub-tuple S.  If some t_q (q in S)
lies in a certified leaf of the single job (c_q, s_q), that leaf excludes the packing.  Otherwise
every t_q lies in the F-domain F(c_q, s_q), so (t_q)_{q in S} lies in an initial box of J (the
verifier checks init_boxes = product of the verified single open leaves) and hence in a
certified leaf of J (J complete = the certified leaves cover every initial box, checked by
covers()).  The job's relaxation rows involve only the squares of S, the cores and the walls,
so the packing restricted to S satisfies them: contradiction.  Permuting the squares of S
permutes the variables only, so either order of equal cells is admissible.
Usage: python3 closure_refined.py [certs/verify.json]"""
import itertools, json, sys
vj = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "certs/verify.json"))
assert not vj["fail"], "verifier reported failures"
norm = lambda r: (r[0], "*", r[1], "*") if len(r) == 2 else tuple(r)
done = {False: set(), True: set()}
for name, j in vj["jobs"].items():
    lvl = name.split("_")[0]
    if lvl.startswith("m") or j["si"] != 12 or not j["complete"] or not j.get("checked", True):
        continue
    key = (tuple(norm(r) for r in j["regions"]), tuple(j["signs"]))
    done[True].add(key)
    if not lvl.startswith("c"):
        done[False].add(key)

def comp(cells, signs, coupled):
    for perm in set(itertools.permutations(range(len(cells)))):
        if (tuple(cells[p] for p in perm), tuple(signs[p] for p in perm)) in done[coupled]:
            return True
    return False

cl = [c for c in vj["closure"] if c["si"] == 12][0]
cells = [tuple(c) for c in cl["cells"]]
res = {}
for coupled in (False, True):
    op = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        bad = []
        for sg in itertools.product((1, -1), repeat=3):
            if not any(comp([ms[q] for q in sub], [sg[q] for q in sub], coupled)
                       for k in (1, 2, 3) for sub in itertools.combinations(range(3), k)):
                bad.append("".join("p" if g > 0 else "m" for g in sg))
        if bad:
            op.append(["-".join(f"{c[0]}{c[1]}{c[2]}{c[3]}" for c in ms), bad])
    res["coupled" if coupled else "decoupled"] = op
print("si 12: verifier closure open", len(cl["open_multisets"]),
      "| refined decoupled open", len(res["decoupled"]), "| refined with coupled open", len(res["coupled"]))
json.dump({"verifier_open": len(cl["open_multisets"]), "refined": res}, open("closure_refined.json", "w"), indent=0)
