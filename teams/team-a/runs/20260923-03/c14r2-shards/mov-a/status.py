"""status.py -- INFORMATION ONLY (producer-side view from summaries; the verifier recomputes).
Open 3-multisets per structure by the closure rule of c14x_verify.closure_of, plus per-pair status
codes (pp/pm/mp/mm): C complete (mpairs), c complete (mcpairs only), S excluded by a complete single,
F/T/O/A incomplete with that open-leaf flag, '-' no job."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as RUN, c14x_tile as TT
def load(n):
    p = os.path.join(HERE, "certs", n)
    return {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}
S = load("msingles_summary.json"); P = load("mpairs_summary.json"); CP = load("mcpairs_summary.json")
T = load("mtriples_summary.json"); CT = load("mctriples_summary.json")
pats = TT.load_patterns()
def sc(si, r, g):
    return not S[RUN.job_name("msingles", si, (r,), (g,))]["open"]
def comp(D, lv, si, rs, sg):
    r = D.get(RUN.job_name(lv, si, rs, sg)); return r is not None and not r["open"]
def code(si, rs, sg):
    if any(sc(si, rs[q], sg[q]) for q in range(len(rs))): return "S"
    lv = {2: ("mpairs", P, "mcpairs", CP), 3: ("mtriples", T, "mctriples", CT)}[len(rs)]
    if comp(lv[1], lv[0], si, rs, sg): return "C"
    if comp(lv[3], lv[2], si, rs, sg): return "c"
    for D, l in ((lv[1], lv[0]), (lv[3], lv[2])):
        r = D.get(RUN.job_name(l, si, rs, sg))
        if r is not None:
            fl = sorted(set(b[-1] for b in r["open"] if isinstance(b[-1], str)))
            return "".join(fl) or "O"
    return "-"
def closed(si, rs):
    if len(rs) == 1: return sc(si, rs[0], 1) and sc(si, rs[0], -1)
    return all(code(si, rs, sg) in "SCc" for sg in itertools.product((1, -1), repeat=len(rs)))
only = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [30, 138]
verbose = "-v" in sys.argv
for si in only:
    cells = RUN.elabeled_regions(pats[si])
    om = []
    for ms in itertools.combinations_with_replacement(cells, 3):
        if any(closed(si, (r,)) for r in ms): continue
        if any(closed(si, (ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2))): continue
        if closed(si, ms): continue
        om.append(ms)
    print(f"si {si}: open multisets {len(om)}")
    if verbose:
        oc = sorted(set(c for ms in om for c in ms))
        for a, b in itertools.combinations_with_replacement(oc, 2):
            if any(set((a, b)) <= set(ms) and (a != b or list(ms).count(a) >= 2) for ms in om):
                cs = "".join(code(si, (a, b), sg).ljust(2) for sg in itertools.product((1, -1), repeat=2))
                print("  ", RUN.job_name("", si, (a, b), (1, 1))[4:-3], cs)
