"""shard_pview.py (shard const-1, NEW; PRODUCER VIEW, information only): closure computed
with the verifier's closure_of from the producer summaries (not from verified jobs)."""
import json
import os
import c14x_verify as V
rep = {"jobs": {}}
for lvl in ("singles", "pairs", "cpairs", "triples", "ctriples"):
    p = os.path.join("certs", lvl + "_summary.json")
    if os.path.exists(p):
        for r in json.load(open(p)):
            rep["jobs"][r["job"]] = {"si": r["si"], "regions": r["regions"], "signs": r["signs"], "complete": not r["open"]}
structs = [V.structure([tuple(c) for c in r]) for r in V.orbit_reps()]
labs = lambda comp: [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]
cl = V.closure_of(rep, "", structs, labs)
for c in cl[12:20]:
    om = c["open_multisets"]
    print(c["si"], c["holes"], "open", len(om), ["-".join("".join(map(str, r)) for r in ms) for ms in om][:8])
