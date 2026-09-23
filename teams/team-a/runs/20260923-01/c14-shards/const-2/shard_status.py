"""shard_status.py -- INFORMATION ONLY (producer summaries, not verified): closure of si 10, 15
computed with the verifier's closure_of from this shard's certs/*_summary.json."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as V
rep = {"jobs": {}}
for lvl in ("singles", "pairs", "cpairs", "triples", "ctriples"):
    p = os.path.join(HERE, "certs", lvl + "_summary.json")
    if os.path.exists(p):
        for r in json.load(open(p)):
            rep["jobs"][r["job"]] = {"si": r["si"], "regions": r["regions"], "signs": r["signs"], "complete": not r["open"]}
structs = [V.structure([tuple(c) for c in r]) for r in V.orbit_reps()]
labs = lambda comp: [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]
for c in V.closure_of(rep, "", structs, labs):
    if c["si"] in (10, 15):
        print("si", c["si"], c["holes"], "open multisets (producer view):", len(c["open_multisets"]))
        for ms in c["open_multisets"][:12]:
            print("   ", ["".join(str(x) for x in r) for r in ms])
