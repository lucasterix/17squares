"""open_now.py -- INFORMATION ONLY: open multisets of si 138 (producer-side view, status.py rule)
annotated with float-discovery status of their sub-pairs (d = decoupled, c = coupled feasible
centre counts summed over signs; '?' = not yet tested)."""
import itertools, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import importlib.util
import io, contextlib
import status as ST  # prints summary on import
def disc(fn):
    d = {}
    if os.path.exists(fn):
        for l in open(fn):
            r = json.loads(l); k = tuple(tuple(c) for c in r["pair"])
            d.setdefault(k, {})[tuple(r["signs"])] = r["feasible"]
    return d
D = disc(os.path.join(HERE, "disc_138.jsonl")); C = disc(os.path.join(HERE, "disc_138_c.jsonl"))
si = 138
cells = ST.RUN.elabeled_regions(ST.pats[si])
nm = lambda c: f"{c[0]}{c[1]}{c[2]}{c[3]}"
for ms in itertools.combinations_with_replacement(cells, 3):
    if any(ST.closed(si, (r,)) for r in ms): continue
    if any(ST.closed(si, (ms[a], ms[b])) for a, b in ((0, 1), (0, 2), (1, 2))): continue
    if ST.closed(si, ms): continue
    parts = []
    for a, b in ((0, 1), (0, 2), (1, 2)):
        k = (ms[a], ms[b])
        cc = "".join(ST.code(si, k, sg) for sg in itertools.product((1, -1), repeat=2))
        dc = sum(D.get(k, {}).values()) if k in D else "?"
        c2 = sum(C.get(k, {}).values()) if k in C and len(C[k]) == 4 else ("?" if k not in C else f"{sum(C[k].values())}+")
        parts.append(f"{nm(ms[a])}-{nm(ms[b])}[{cc} d{dc} c{c2}]")
    print(" ".join(nm(c) for c in ms), "|", "  ".join(parts))
