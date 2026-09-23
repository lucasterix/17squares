"""openstat.py -- INFORMATION ONLY (reads summaries, not certificates): for every open
multiset of this shard's structures (c14-merge OPEN_SET.json, or a verify.json given as
argv[1]), print the status of each sub-pair per sign (pp,pm,mp,mm) in decoupled mpairs
and coupled mcpairs: C complete, s closed by a complete single, F LP-feasible centre,
T time limit, O open at depth, A aborted, - no job."""
import json, os, sys, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from c14x_run import job_name
C = os.path.join(HERE, "certs")
SIS = [8, 111, 112, 120, 123, 155, 186]
def load(lev):
    p = os.path.join(C, lev + "_summary.json")
    return {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}
S = {l: load(l) for l in ("msingles", "mpairs", "mcpairs", "mtriples", "mctriples")}
def reg(r):
    return tuple(r)
def single_closed(si, r, g):
    j = S["msingles"].get(job_name("msingles", si, (r,), (g,)))
    return j is not None and not j["open"]
def code(lev, si, rs, sg):
    if any(single_closed(si, r, g) for r, g in zip(rs, sg)):
        return "s"
    j = S[lev].get(job_name(lev, si, rs, sg))
    if j is None:
        return "-"
    if not j["open"]:
        return "C"
    fl = set(b[-1] for b in j["open"] if isinstance(b[-1], str))
    for f in "FTA":
        if f in fl:
            return f
    return "O"
def main():
    if len(sys.argv) > 1:
        vj = json.load(open(sys.argv[1]))
        cl = {c["si"]: c["open_multisets"] for c in vj["closure_moving"]}
    else:
        om = json.load(open(os.path.join(HERE, "../../../20260923-01/c14-merge/OPEN_SET.json")))
        cl = {e["si"]: e["open_multisets"] for e in om["moving"]}
    for si in SIS:
        ms = cl.get(si, [])
        print(f"si {si}: {len(ms)} open")
        for m in ms:
            m = [reg(r) for r in m]
            parts = []
            for a, b in ((0, 1), (0, 2), (1, 2)):
                rs = (m[a], m[b])
                d = "".join(code("mpairs", si, rs, sg) for sg in itertools.product((1, -1), repeat=2))
                c = "".join(code("mcpairs", si, rs, sg) for sg in itertools.product((1, -1), repeat=2))
                parts.append(f"{a}{b}:{d}/{c}")
            nm = "+".join(f"{r[0]}{r[1]}{r[2]}{r[3]}" for r in m)
            print("  ", nm, " ".join(parts))
if __name__ == "__main__":
    main()
