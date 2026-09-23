"""m1_select.py -- shard moving-1 helper (NEW file, not producer code; information only).

Builds a --select file for c14x_run.py (mpairs / mcpairs / mtriples) restricted to this
shard's moving patterns.  The work list is the verifier's closure_moving (open three-cell
multisets).  Its output only decides which jobs are RUN; the verifier recomputes the closure
from the certificates it verifies, so a wrong selection can only leave more multisets open.

Usage:
  python3 m1_select.py VERIFY_JSON MODE OUT [SUMMARY_JSON ...]
MODE:
  same     -- two T squares in one cell: pairs (c,c) with c in an open multiset
  pairs    -- every sub-pair of an open multiset that has no job in the given summaries
  triples  -- the open multisets themselves (three-cell jobs)
  cover    -- a greedy hitting set of not-yet-attempted sub-pairs (one per open multiset)
  ccover   -- as cover, for coupled pairs (mcpairs): candidates not yet attempted in mcpairs
  ctriples -- open multisets not yet attempted as coupled triples
The summaries (producer-side, information only) are used to skip pairs already attempted
and to recompute, producer-side, which multisets are still open.
"""
import itertools
import json
import os
import sys

MINE = [3, 8, 16, 26, 31, 32, 33, 42, 50, 66, 75, 77, 111, 112, 120, 123, 133, 140, 142, 144,
        148, 154, 155, 157, 159, 167, 169, 172, 175, 178, 186]


def rc(r):
    return f"{r[0]}{r[1]}{r[2]}{r[3]}"


def main():
    vpath, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
    summ = {}
    for p in sys.argv[4:]:
        if os.path.exists(p):
            for r in json.load(open(p)):
                summ[r["job"]] = r
    v = json.load(open(vpath))
    cm = {c["si"]: c for c in v["closure_moving"]}
    here = os.path.dirname(os.path.abspath(__file__))
    ss = {r["job"]: r for r in json.load(open(os.path.join(here, "certs", "msingles_summary.json")))}

    def single_closed(si, r, g):
        nm = f"msingles_{si:02d}_{rc(r)}_{'p' if g > 0 else 'm'}"
        return nm in ss and not ss[nm]["open"]

    def job_complete(lvl, si, rs, sg):
        nm = f"{lvl}_{si:02d}_" + "-".join(rc(r) for r in rs) + "_" + "".join("p" if g > 0 else "m" for g in sg)
        return nm in summ and not summ[nm]["open"]

    def attempted(si, rs):
        lvls = ("mcpairs", "mctriples") if mode in ("ccover", "ctriples") else ("mpairs", "mcpairs", "mtriples", "mctriples")
        for lvl in lvls:
            for sg in itertools.product((1, -1), repeat=len(rs)):
                nm = f"{lvl}_{si:02d}_" + "-".join(rc(r) for r in rs) + "_" + "".join("p" if g > 0 else "m" for g in sg)
                if nm in summ:
                    return True
        return False

    def closed(si, rs):
        N = len(rs)
        lv = {2: ("mpairs", "mcpairs"), 3: ("mtriples", "mctriples")}[N]
        for sg in itertools.product((1, -1), repeat=N):
            if any(job_complete(l, si, rs, sg) for l in lv):
                continue
            if any(single_closed(si, rs[q], sg[q]) for q in range(N)):
                continue
            return False
        return True

    sel = []
    stats = {}
    for si in MINE:
        opn = []
        for t in cm[si]["open_multisets"]:
            t = tuple(tuple(x) for x in t)
            if any(closed(si, (t[a], t[b])) for a, b in ((0, 1), (0, 2), (1, 2))) or closed(si, t):
                continue
            opn.append(t)
        stats[si] = len(opn)
        want = []
        if mode in ("cover", "ccover"):
            # greedy hitting set: each open triple needs one closed sub-pair; candidates are
            # sub-pairs not attempted yet; same-cell pairs first, then by frequency
            todo = list(opn)
            while todo:
                cnt = {}
                for t in todo:
                    for a, b in ((0, 1), (0, 2), (1, 2)):
                        p = (t[a], t[b])
                        if not attempted(si, p):
                            cnt[p] = cnt.get(p, 0) + 1
                if not cnt:
                    break
                best = max(cnt, key=lambda p: (p[0] == p[1], cnt[p]))
                want.append(best)
                todo = [t for t in todo if best not in ((t[0], t[1]), (t[0], t[2]), (t[1], t[2]))]
            opn = []
        for t in opn:
            if mode in ("triples", "ctriples"):
                if not attempted(si, t):
                    want.append(t)
                continue
            for a, b in ((0, 1), (0, 2), (1, 2)):
                p = (t[a], t[b])
                if mode == "same" and p[0] != p[1]:
                    continue
                if attempted(si, p):
                    continue
                want.append(p)
        seen = set()
        for p in want:
            if p not in seen:
                seen.add(p)
                sel.append([si, [list(r) for r in p]])
    with open(out, "w") as fh:
        json.dump(sel, fh)
    sys.stderr.write(f"mode {mode}: {len(sel)} multisets selected; producer-side open triples per si: "
                     + " ".join(f"{k}:{n}" for k, n in stats.items() if n) + "\n")
    sys.stderr.write(f"open triples total (producer-side view): {sum(stats.values())}\n")


if __name__ == "__main__":
    main()
