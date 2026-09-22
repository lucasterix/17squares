"""Atom bookkeeping: walls, genuine pair rows, contact branches, square-9 deletion."""
import json, sys, numpy as np
sys.path.insert(0, '/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactlocal')
import kexact as K

ROWS = K.build_rows()
NV, IL, N = K.NV, K.IL, K.N
G = json.load(open('/Users/lucas/Documents/ChatGPT/maths/gaps.json'))
CONTACTS = {(i, j): [tuple(t) for t in ts] for (i, j, ts) in G["contacts"]}
BAD = {k for (k, _, _) in G["nonseparating_rows"]}

def rowinfo(k):
    nm = ROWS[k][0]
    o = int(nm.split("o")[1].split()[0]); q = int(nm.split("sq")[1].split()[0])
    m = int(nm.split(" m")[1].split()[0])
    return (min(o, q), max(o, q)), (o, m)

WALL_ROWS = [k for k, r in enumerate(ROWS) if r[0].startswith("wall")]
BRANCH_ROWS = {}
DROPPED_POSGAP = []
for k, r in enumerate(ROWS):
    if r[0].startswith("wall") or k in BAD: continue
    p, om = rowinfo(k)
    if p not in CONTACTS:
        DROPPED_POSGAP.append(k); continue
    BRANCH_ROWS.setdefault((p, om), []).append(k)

DEL = 9   # square whose atoms are deleted
def touches_del(k):
    tag = ROWS[k][2]
    if tag[0] == "wall": return tag[1] == DEL
    return tag[1] == DEL or tag[3] == DEL

WALL_KEEP = [k for k in WALL_ROWS if not touches_del(k)]
CONTACTS_KEEP = {p: ts for p, ts in CONTACTS.items() if DEL not in p}
SINGLE = {p: ts[0] for p, ts in CONTACTS_KEEP.items() if len(ts) == 1}
MULTI  = {p: ts     for p, ts in CONTACTS_KEEP.items() if len(ts) > 1}
FIXED_ROWS = sorted(set(WALL_KEEP + [k for p, om in SINGLE.items() for k in BRANCH_ROWS[(p, om)]]))
FREE_PAIRS = sorted(MULTI.keys())
NASSIGN = 1
for p in FREE_PAIRS: NASSIGN *= len(MULTI[p])

# float matrix of gradients
A = np.zeros((NV, len(ROWS)))
for j, (_, gr, _) in enumerate(ROWS):
    for i, v in gr.items(): A[i, j] = K.kf(v)

def angles_of(rowset, tol=1e-12):
    return sorted({j for j in range(N) for k in rowset if abs(A[3*j+2, k]) > tol})

if __name__ == "__main__":
    print("rows", len(ROWS), "walls", len(WALL_ROWS), "nonseparating", len(BAD),
          "pos-gap dropped", len(DROPPED_POSGAP))
    print("genuine pair rows (all 17 squares):", sum(len(v) for v in BRANCH_ROWS.values()))
    print("contacts", len(CONTACTS), "-> after deleting sq%d:" % DEL, len(CONTACTS_KEEP))
    print("single-branch pairs", len(SINGLE), " multi-branch pairs", len(MULTI))
    print("free pairs and their branch counts:", [(p, len(MULTI[p])) for p in FREE_PAIRS])
    print("TOTAL ASSIGNMENTS =", NASSIGN)
    print("walls kept", len(WALL_KEEP), " fixed rows (walls+single)", len(FIXED_ROWS))
    allrows = sorted(set(FIXED_ROWS + [k for p in FREE_PAIRS for om in MULTI[p] for k in BRANCH_ROWS[(p,om)]]))
    print("union of all usable rows", len(allrows))
    for p in FREE_PAIRS:
        print("   pair", p, [(om, BRANCH_ROWS[(p,om)]) for om in MULTI[p]])
    print("J(all usable) =", angles_of(allrows))
    print("J(fixed only) =", angles_of(FIXED_ROWS))
