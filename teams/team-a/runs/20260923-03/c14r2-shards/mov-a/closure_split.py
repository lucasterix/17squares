"""closure_split.py -- reads certs/verify.json written by the byte-identical c14x_verify.py and
recomputes the moving-hole closure for si 30 and 138 twice with the verifier's own closure_of:
(1) all verified jobs; (2) decoupled jobs only (mcpairs/mctriples removed), which is what the
non-author kernel A can re-check. Writes closure_split.json. Replay: python3 closure_split.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import c14x_verify as KV
rep = json.load(open(os.path.join(HERE, "certs", "verify.json")))
assert not rep["fail"], "verifier failures present"
mstructs = [KV.pattern_structure(k) for k in KV.moving_patterns()]
def labs_m(comp):
    b = comp[2]
    return [f"e{j}{j}" for j in b] + [f"e{j}{j + 1}" for j in b if j + 1 in b]
out = {}
for tag, keepc in (("all_verified", True), ("decoupled_only", False)):
    r = {"jobs": {k: v for k, v in rep["jobs"].items() if keepc or not k.split("_")[0] in ("mcpairs", "mctriples")}}
    cl = KV.closure_of(r, "m", mstructs, labs_m)
    out[tag] = {c["si"]: c["open_multisets"] for c in cl if c["si"] in (30, 138)}
    print(tag, {si: len(v) for si, v in out[tag].items()})
cnt = {}
for k, v in rep["jobs"].items():
    lv = k.split("_")[0]
    if lv.startswith("m") and v["si"] in (30, 138):
        key = (lv, v["si"])
        c = cnt.setdefault(f"{lv}_{v['si']}", {"jobs": 0, "complete": 0, "leaves": 0})
        c["jobs"] += 1; c["complete"] += int(v["complete"]); c["leaves"] += v["leaves"]
out["counts"] = cnt
for k in sorted(cnt): print(k, cnt[k])
json.dump(out, open(os.path.join(HERE, "closure_split.json"), "w"), indent=1)
