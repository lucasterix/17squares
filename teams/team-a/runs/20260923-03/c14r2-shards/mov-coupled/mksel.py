"""mksel.py -- INFORMATION ONLY work-list builder (selection files for c14x_run.py --select).
usage: mksel.py MODE OUT.json [verify.json]
MODE untried : sub-pairs of open multisets with no decoupled mpairs job for some sign
     rerun   : sub-pairs whose decoupled jobs are incomplete with T/O/A flags only (no F)
     coupled : sub-pairs whose decoupled jobs are LP-feasible (F) for some sign and that have
               no coupled mcpairs job yet
     triples : open multisets (whole triple)
Selections list [si, [region, region(, region)]] in the driver's canonical order."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from openstat import S, code, SIS
def opens(vpath):
    if vpath:
        vj = json.load(open(vpath))
        return {c["si"]: c["open_multisets"] for c in vj["closure_moving"] if c["si"] in SIS}
    om = json.load(open(os.path.join(HERE, "../../../20260923-01/c14-merge/OPEN_SET.json")))
    return {e["si"]: e["open_multisets"] for e in om["moving"] if e["si"] in SIS}
mode, out = sys.argv[1], sys.argv[2]
cl = opens(sys.argv[3] if len(sys.argv) > 3 else None)
sel = []
seen = set()
def closed_info(si, m):
    """information only: some sub-pair or the triple closed per summaries (decoupled or coupled)"""
    subs = [(m[a], m[b]) for a, b in ((0, 1), (0, 2), (1, 2))] + [tuple(m)]
    for rs in subs:
        lv = ("mpairs", "mcpairs") if len(rs) == 2 else ("mtriples", "mctriples")
        if all(any(code(l, si, rs, sg) in "Cs" for l in lv) for sg in itertools.product((1, -1), repeat=len(rs))):
            return True
    return False
for si in SIS:
    for m in cl.get(si, []):
        m = [tuple(r) for r in m]
        if closed_info(si, m):
            continue
        if mode == "triples":
            key = (si, tuple(m))
            if key not in seen:
                seen.add(key); sel.append([si, [list(r) for r in m]])
            continue
        for a, b in ((0, 1), (0, 2), (1, 2)):
            rs = (m[a], m[b])
            key = (si, rs)
            if key in seen:
                continue
            d = [code("mpairs", si, rs, sg) for sg in itertools.product((1, -1), repeat=2)]
            c = [code("mcpairs", si, rs, sg) for sg in itertools.product((1, -1), repeat=2)]
            ok = False
            if mode == "untried":
                ok = "-" in d
            elif mode == "rerun":
                ok = ("F" not in d) and any(x in "TOA" for x in d)
            elif mode == "coupled":
                ok = ("F" in d) and "-" in c
            if ok:
                seen.add(key); sel.append([si, [list(r) for r in rs]])
json.dump(sel, open(out, "w"))
print(mode, len(sel), "selections")
for s in sel: print("  ", s[0], "+".join("".join(map(str, r)) for r in s[1]))
