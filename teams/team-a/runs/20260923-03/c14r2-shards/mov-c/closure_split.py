"""closure_split.py -- recompute the moving closure for si 182, 185 from the VERIFIED job
records in certs/verify.json with the byte-identical verifier's own closure_of(), twice:
(a) all verified jobs (as the verifier does), (b) decoupled only (mcpairs records removed).
Writes closure_split.json.  Reads only verify.json; checks no certificate itself."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_verify as CV
v = json.load(open(os.path.join(HERE, "certs", "verify.json")))
mstructs = [CV.pattern_structure(k) for k in CV.moving_patterns()]
def labs_m(comp):
    b = comp[2]
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
out = {}
for tag, jobs in (("all", v["jobs"]), ("decoupled", {n: j for n, j in v["jobs"].items() if not n.startswith("mcpairs")})):
    cl = CV.closure_of({"jobs": jobs}, "m", mstructs, labs_m)
    out[tag] = {c["si"]: c["open_multisets"] for c in cl if c["si"] in (182, 185)}
    print(tag, {si: len(m) for si, m in out[tag].items()})
json.dump(out, open(os.path.join(HERE, "closure_split.json"), "w"))
