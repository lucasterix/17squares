"""si20_triples_needed.py -- HEURISTIC work list (floats, not evidence): assuming every si 20
cell pair for which the float discovery found NO feasible point closes (decoupled for pairs
with 0B0B, coupled otherwise; all same-cell pairs), list the multisets of three cells that
no pair closes, i.e. the triples a future ctriples run would have to certify."""
import itertools, json
cells = ["11", "12", "1B", "21", "22", "2B", "B1", "B2", "BB"]
def img(c, D, H):
    x, y = c[0], c[1]
    f = lambda l: {"1": "2", "2": "1", "B": "B"}[l] if H else l
    x, y = f(x), f(y)
    return y + x if D else x + y
feas = set()
for l in open("disc_coupled_20.jsonl"):
    r = json.loads(l)
    a = r["pair"][0][1] + r["pair"][0][3]; b = r["pair"][1][1] + r["pair"][1][3]
    if any(len(p) == 2 for p in r["coupled_feasible"]):
        for D in (0, 1):
            for H in (0, 1):
                feas.add(frozenset((img(a, D, H), img(b, D, H))))
print("cross pairs with a coupled-feasible point (orbits expanded):", len(feas))
print(sorted("-".join(sorted(p)) for p in feas))
open_t = []
for t in itertools.combinations(cells, 3):
    if all(frozenset(p) in feas for p in itertools.combinations(t, 2)):
        open_t.append("-".join(t))
print("distinct-cell triples with all three pairs feasible:", len(open_t))
print(open_t)
