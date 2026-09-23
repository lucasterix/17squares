"""closure_view.py -- producer-side view (information only, NOT evidence): the verifier's
closure rule (c14x_verify.closure_of) applied to the jobs this shard's summaries report
complete (merged summaries, pending per-job summaries and staged derived jobs).  Prints the
open multisets of si 3 and 20 and the cross pairs that would close them."""
import glob, itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_verify as V
C = os.path.join(HERE, "certs")
rep = {"jobs": {}}
files = [f for f in glob.glob(os.path.join(C, "*_summary.json"))]
for f in files:
    for r in json.load(open(f)):
        rep["jobs"][r["job"]] = {"si": r["si"], "regions": r["regions"], "signs": r["signs"], "complete": not r["open"]}
for f in glob.glob(os.path.join(C, "*.summary.json")) + glob.glob(os.path.join(HERE, "symm_staged", "*.summary.json")):
    r = json.load(open(f))
    rep["jobs"][r["job"]] = {"si": r["si"], "regions": r["regions"], "signs": r["signs"], "complete": not r["open"]}
structs = [V.structure([tuple(c) for c in r]) for r in V.orbit_reps()]
labs = lambda comp: [str(comp[2][0]), str(comp[2][1]), "B"] if len(comp[2]) == 2 else ["*"]
cl = V.closure_of(rep, "", structs, labs)
code = lambda r: f"{r[0]}{r[1]}{r[2]}{r[3]}"
for c in cl:
    if c["si"] not in (3, 20):
        continue
    oms = c["open_multisets"]
    print("si", c["si"], c["holes"], "open multisets", len(oms))
    for ms in oms[:int(sys.argv[1]) if len(sys.argv) > 1 else 12]:
        print("   ", " ".join(code(r) for r in ms))
