"""status.py -- shard moving-2 progress view from the PRODUCER-SIDE summaries (information
only; the verifier's closure in certs/verify.json is the evidence).
Prints per structure: open triples, and the pair multisets by state
closed / T (time limit) / F (LP-feasible centre found) / todo."""
import itertools
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import c14x_run as RUN      # noqa: E402
import c14x_tile as TT      # noqa: E402
from sched import MINE      # noqa: E402

CERT = os.path.join(HERE, "certs")


def load(n):
    p = os.path.join(CERT, n)
    return {r["job"]: r for r in json.load(open(p))} if os.path.exists(p) else {}


ss = load("msingles_summary.json")
jobs = {}
for n in ("mpairs_summary.json", "mcpairs_summary.json", "mtriples_summary.json", "mctriples_summary.json"):
    jobs.update(load(n))
pats = TT.load_patterns()


def sc(si, r, g):
    return not ss[RUN.job_name("msingles", si, (r,), (g,))]["open"]


def jstate(si, rs, sg):
    st = "todo"
    for lv in (("mpairs", "mcpairs") if len(rs) == 2 else ("mtriples", "mctriples")):
        r = jobs.get(RUN.job_name(lv, si, rs, sg))
        if r is None:
            continue
        if not r["open"]:
            return "ok"
        tags = set(b[-1] for b in r["open"] if len(b) > len(rs))
        st = "F" if ("F" in tags) else "T"
    return st


def fam(si, rs):
    seen = set()
    for sg in itertools.product((1, -1), repeat=len(rs)):
        if any(sc(si, rs[q], sg[q]) for q in range(len(rs))):
            continue
        seen.add(jstate(si, rs, sg))
    for s in ("F", "T", "todo"):
        if s in seen:
            return s
    return "closed"


tot = 0
detail = "-v" in sys.argv
for si in (MINE if len(sys.argv) < 2 or sys.argv[1] == "-v" else [int(x) for x in sys.argv[1].split(",")]):
    cells = RUN.elabeled_regions(pats[si])
    ot = []
    pst = {}
    for ms in itertools.combinations_with_replacement(cells, 3):
        if any(sc(si, r, 1) and sc(si, r, -1) for r in ms):
            continue
        prs = [(ms[a], ms[b]) for a, b in ((0, 1), (0, 2), (1, 2))]
        for p in prs:
            if p not in pst:
                pst[p] = fam(si, p)
        if any(pst[p] == "closed" for p in prs) or fam(si, ms) == "closed":
            continue
        ot.append(ms)
    tot += len(ot)
    cnt = {}
    for p, s in pst.items():
        cnt[s] = cnt.get(s, 0) + 1
    print(si, "open triples", len(ot), "pairs", dict(sorted(cnt.items())))
    if detail:
        for p, s in sorted(pst.items(), key=lambda t: t[1]):
            if s in ("T", "F"):
                print("   ", s, RUN.reg_code(p[0]), RUN.reg_code(p[1]))
print("total open triples (producer-side view)", tot)
