"""report_closure.py -- from certs/verify.json (written by this shard's byte-identical copy of
c14x_verify.py), recompute the moving-hole closure for this shard's patterns twice with the
verifier's own closure_of: (a) all verified jobs (decoupled + coupled), (b) decoupled jobs only
(mcpairs/mctriples records dropped).  Writes closure_report.json; prints per-structure counts."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as VV
SIS = [8, 111, 112, 120, 123, 155, 186]
vj = json.load(open(os.path.join(HERE, "certs", "verify.json")))
assert not vj["fail"], "verifier failures present"
mstructs = [VV.pattern_structure(k) for k in VV.moving_patterns()]
def labs_m(comp):
    b = comp[2]
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
full = {c["si"]: c["open_multisets"] for c in vj["closure_moving"]}
dec_rep = {"jobs": {n: j for n, j in vj["jobs"].items() if not n.split("_")[0] in ("mcpairs", "mctriples")}}
dec = {c["si"]: c["open_multisets"] for c in VV.closure_of(dec_rep, "m", mstructs, labs_m)}
om = json.load(open(os.path.join(HERE, "../../../20260923-01/c14-merge/OPEN_SET.json")))
merge = {e["si"]: e["open_multisets"] for e in om["moving"]}
out = {}
for si in SIS:
    # monotonicity: nothing open now that was closed at the merge
    mset = set(json.dumps(m) for m in merge[si])
    assert all(json.dumps(m) in mset for m in full[si]), si
    out[si] = {"open_at_merge": len(merge[si]), "open_decoupled_only": len(dec[si]),
               "open_with_coupled": len(full[si]), "open_decoupled_list": dec[si], "open_with_coupled_list": full[si]}
    print(f"si {si}: open at merge {len(merge[si])}, open (decoupled only) {len(dec[si])}, open (with coupled) {len(full[si])}")
ncomp = {}
for n, j in vj["jobs"].items():
    lv = n.split("_")[0]
    ncomp.setdefault(lv, [0, 0, 0])
    ncomp[lv][0] += 1
    ncomp[lv][1] += 1 if j["complete"] else 0
    ncomp[lv][2] += j["leaves"]
print("jobs per level [verified, complete, exact leaves]:", ncomp)
json.dump({"per_structure": out, "levels": ncomp}, open(os.path.join(HERE, "closure_report.json"), "w"), indent=0)

# load-bearing coupled jobs: for each multiset closed only with coupled jobs, the coupled
# sub-pairs (all four sign jobs complete, or sign closed by a complete single) that close it
import itertools
def jc(level, si, regs, sg):
    from c14x_run import job_name
    j = vj["jobs"].get(job_name(level, si, regs, sg))
    return bool(j and j["complete"])
need = set()
for si in SIS:
    fullset = set(json.dumps(m) for m in full[si])
    for m in dec[si]:
        if json.dumps(m) in fullset:
            continue
        m = [tuple(r) for r in m]
        for a, b in ((0, 1), (0, 2), (1, 2)):
            rs = (m[a], m[b])
            ok = all(jc("mcpairs", si, rs, sg) or jc("mpairs", si, rs, sg) or
                     any(jc("msingles", si, (r,), (g,)) for r, g in zip(rs, sg))
                     for sg in itertools.product((1, -1), repeat=2))
            if ok:
                for sg in itertools.product((1, -1), repeat=2):
                    if jc("mcpairs", si, rs, sg):
                        from c14x_run import job_name
                        need.add(job_name("mcpairs", si, rs, sg))
need = sorted(need)
print("coupled jobs usable by the multisets that need coupling:", len(need))
json.dump(need, open(os.path.join(HERE, "coupled_loadbearing.json"), "w"), indent=0)
