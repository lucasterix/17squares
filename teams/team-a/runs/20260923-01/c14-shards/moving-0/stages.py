"""stages.py (information only): writes --select files (lists of [si, regions]) for staged runs.
usage: stages.py same|cross OUT [maxsize] [si,...]"""
import itertools, json, sys
import plan as P, c14x_run as R
mode, out = sys.argv[1], sys.argv[2]
maxsize = int(sys.argv[3]) if len(sys.argv) > 3 else 10**9
only = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else P.S
sel = []
for si in only:
    cells, openc, tr = P.analyse(si)
    for a, b in itertools.combinations_with_replacement(openc, 2):
        if (mode == "same") != (a == b):
            continue
        if not any(a in t and b in t and (a != b or t.count(a) >= 2) for t in tr):
            continue
        if P.fam_closed(si, (a, b)):
            continue
        sz = 0
        for sg in itertools.product((1, -1), repeat=2):
            if P.scomplete(si, a, sg[0]) or P.scomplete(si, b, sg[1]):
                continue
            fa = len(P.ms[R.job_name("msingles", si, (a,), (sg[0],))]["open"])
            fb = len(P.ms[R.job_name("msingles", si, (b,), (sg[1],))]["open"])
            sz = max(sz, fa * fb)
        if sz <= maxsize:
            sel.append([si, [list(a), list(b)]])
json.dump(sel, open(out, "w"))
print(len(sel), "combos")
