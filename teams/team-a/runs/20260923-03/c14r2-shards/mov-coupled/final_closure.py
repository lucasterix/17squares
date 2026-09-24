"""final_closure.py VERIFY.json [VERIFY.json ...] -- run-04 closure for this shard.
Each argument is a verify.json written by this shard's BYTE-IDENTICAL c14x_verify.py on some
certificate directory (a snapshot certs_v2/ and, possibly, a directory holding only a job that
was still running when the snapshot was taken).  The job records are merged (a job present in
two reports must have identical records; a report with failures is rejected), and the moving-hole
closure is recomputed with the verifier's OWN closure_of, twice: (a) all verified jobs
(decoupled + coupled), (b) decoupled only (mcpairs/mctriples dropped).  Merging is sound
because the verifier checks each job independently (verify_job) given the F-domains of the
verified singles, and every report re-verifies all msingles (checked equal here).
Writes closure_final.json and coupled_needed.json (greedy small set of coupled families for
the non-author coupled kernel).  Prints per-structure counts."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as VV
from c14x_run import job_name
SIS = [8, 111, 112, 120, 123, 155, 186]
jobs = {}
for p in sys.argv[1:]:
    vj = json.load(open(p))
    assert not vj["fail"], ("verifier failures present", p)
    for n, j in vj["jobs"].items():
        if n in jobs:
            assert jobs[n] == j, ("conflicting records", n)
        jobs[n] = j
mkeys = VV.moving_patterns()
assert len(mkeys) == 190
mstructs = [VV.pattern_structure(k) for k in mkeys]
def labs_m(comp):
    b = comp[2]
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
full = {c["si"]: c["open_multisets"] for c in VV.closure_of({"jobs": jobs}, "m", mstructs, labs_m)}
dec_jobs = {n: j for n, j in jobs.items() if n.split("_")[0] not in ("mcpairs", "mctriples")}
dec = {c["si"]: c["open_multisets"] for c in VV.closure_of({"jobs": dec_jobs}, "m", mstructs, labs_m)}
om = json.load(open(os.path.join(HERE, "../../../20260923-01/c14-merge/OPEN_SET.json")))
merge = {e["si"]: e["open_multisets"] for e in om["moving"]}
out = {}
for si in SIS:
    mset = set(json.dumps(m) for m in merge[si])
    assert all(json.dumps(m) in mset for m in dec[si]), ("not monotone", si)
    assert all(json.dumps(m) in mset for m in full[si]), ("not monotone", si)
    out[si] = {"open_at_merge": len(merge[si]), "open_decoupled_only": len(dec[si]),
               "open_with_coupled": len(full[si]), "open_decoupled_list": dec[si], "open_with_coupled_list": full[si]}
    print(f"si {si}: open at merge {len(merge[si])}, open (decoupled only) {len(dec[si])}, open (with coupled) {len(full[si])}")
lv = {}
for n, j in jobs.items():
    k = n.split("_")[0]
    lv.setdefault(k, [0, 0, 0])
    lv[k][0] += 1; lv[k][1] += 1 if j["complete"] else 0; lv[k][2] += j["leaves"]
print("jobs per level [verified, complete, exact leaves]:", lv)
json.dump({"inputs": sys.argv[1:], "per_structure": out, "levels": lv}, open(os.path.join(HERE, "closure_final.json"), "w"), indent=0)
def jc(level, si, regs, sg):
    j = jobs.get(job_name(level, si, regs, sg))
    return bool(j and j["complete"])
def fam(si, rs):
    need = []
    for sg in itertools.product((1, -1), repeat=2):
        if jc("mpairs", si, rs, sg) or any(jc("msingles", si, (r,), (g,)) for r, g in zip(rs, sg)):
            continue
        if jc("mcpairs", si, rs, sg):
            need.append(job_name("mcpairs", si, rs, sg))
        else:
            return None
    return need
chosen = []
for si in SIS:
    todo = [[tuple(r) for r in m] for m in dec[si] if json.dumps(m) not in set(json.dumps(x) for x in full[si])]
    while todo:
        cand = {}
        for m in todo:
            for a, b in ((0, 1), (0, 2), (1, 2)):
                f = fam(si, (m[a], m[b]))
                if f is not None:
                    cand.setdefault((m[a], m[b]), [f, 0])[1] += 1
        rs, (f, _) = max(cand.items(), key=lambda kv: (kv[1][1], -len(kv[1][0])))
        chosen.append({"si": si, "pair": [list(r) for r in rs], "jobs": f})
        todo = [m for m in todo if not any((m[a], m[b]) == rs for a, b in ((0, 1), (0, 2), (1, 2)))]
for c in chosen:
    print("coupled family", c["si"], "+".join(R_ for R_ in (job_name("x", 0, [tuple(r) for r in c["pair"]], (1, 1)).split("_")[2],)), len(c["jobs"]), "jobs")
print("coupled jobs needed:", sum(len(c["jobs"]) for c in chosen))
json.dump(chosen, open(os.path.join(HERE, "coupled_needed.json"), "w"), indent=0)
