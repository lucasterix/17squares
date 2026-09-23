"""closure_explain.py -- reads certs/verify.json (verified jobs only) and lists, for si 10 and 15,
which cells are closed by singles, which pair multisets are closed (all four sign cases complete,
or a member single complete for that sign), and checks by its own loop (not closure_of) that
every 3-multiset of cells contains a closed sub-multiset."""
import itertools, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
v = json.load(open(os.path.join(HERE, "certs", "verify.json")))
comp = {}
for name, j in v["jobs"].items():
    lvl = name.split("_")[0]
    if lvl in ("singles", "pairs") and j["complete"]:
        comp[(lvl, j["si"], tuple(tuple(r) for r in j["regions"]), tuple(j["signs"]))] = True
code = lambda r: "".join(str(x) for x in r)
for si in (10, 15):
    cl = [c for c in v["closure"] if c["si"] == si][0]
    cells = [tuple(c) for c in cl["cells"]]
    def s_ok(c, g):
        return comp.get(("singles", si, (c if c[1] != "*" or c[3] != "*" else (c[0], c[2]),), (g,)), False)
    single_closed = [c for c in cells if s_ok(c, 1) and s_ok(c, -1)]
    def pair_closed(a, b):
        for ga, gb in itertools.product((1, -1), repeat=2):
            if comp.get(("pairs", si, (a, b), (ga, gb)), False) or s_ok(a, ga) or s_ok(b, gb):
                continue
            return False
        return True
    pc = [(a, b) for a, b in itertools.combinations_with_replacement(cells, 2) if pair_closed(a, b)]
    bad = [ms for ms in itertools.combinations_with_replacement(cells, 3)
           if not (any(c in single_closed for c in ms) or any((ms[x], ms[y]) in pc for x, y in ((0, 1), (0, 2), (1, 2))))]
    print(f"si {si} holes {cl['holes']}: {len(cells)} cells; closed by singles: {[code(c) for c in single_closed]}")
    npc = [(code(a), code(b)) for a, b in itertools.combinations_with_replacement(cells, 2) if (a, b) not in pc
           and a not in single_closed and b not in single_closed]
    print(f"   pair multisets NOT closed (both cells open as singles): {npc}")
    print(f"   3-multisets without a closed sub-multiset (own loop): {len(bad)}; verifier closure_of: {len(cl['open_multisets'])}")
