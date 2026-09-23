"""disc_pairs.py -- DISCOVERY ONLY (floats; nothing here is evidence).
For each pair of cells with nonempty F-domains of a structure and each sign pair, test the
linearised relaxation at the centre tilt of each F-domain initial box (c14x_tile.center_feasible,
decoupled or coupled). Output one JSON line per (si, pair, signs): fraction of centres feasible."""
import itertools, json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from fractions import Fraction as F
import c14x_run as RUN
import c14x_tile as TT
si = int(sys.argv[1]); coupled = len(sys.argv) > 2 and sys.argv[2] == "coupled"
out = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, f"disc_{si}{'_c' if coupled else ''}.jsonl")
TT.COUPLED = coupled
st = TT.load_patterns()[si]
S = {r["job"]: r for r in json.load(open(os.path.join(HERE, "certs/msingles_summary.json")))}
cells = RUN.elabeled_regions(st)
def fl(c, g):
    return [b[0] for b in S[RUN.job_name("msingles", si, (c,), (g,))]["open"]]
openc = [c for c in cells if fl(c, 1) or fl(c, -1)]
want = None
if os.environ.get("DISC_ONLY_FROM"):          # restrict to (pair, signs) feasible in an earlier discovery
    want = set()
    for l in open(os.environ["DISC_ONLY_FROM"]):
        d = json.loads(l)
        if d["feasible"] > 0:
            want.add((tuple(map(tuple, d["pair"])), tuple(d["signs"])))
done = set()
if os.path.exists(out):
    for l in open(out):
        d = json.loads(l); done.add((tuple(map(tuple, d["pair"])), tuple(d["signs"])))
for a, b in itertools.combinations_with_replacement(openc, 2):
    for sg in itertools.product((1, -1), repeat=2):
        if ((a, b), sg) in done or (want is not None and ((a, b), sg) not in want):
            continue
        fa, fb = fl(a, sg[0]), fl(b, sg[1])
        if not fa or not fb:
            continue
        t0 = time.time(); nf = 0; tot = 0
        for ba, bb in itertools.product(fa, fb):
            box = [(F(ba[0]), F(ba[1])), (F(bb[0]), F(bb[1]))]
            tot += 1
            if TT.center_feasible(st, [a, b], list(sg), box, 3000):
                nf += 1
        rec = {"si": si, "pair": [list(a), list(b)], "signs": list(sg), "feasible": nf, "boxes": tot,
               "secs": round(time.time() - t0, 1)}
        with open(out, "a") as fh:
            fh.write(json.dumps(rec) + "\n")
        print(RUN.job_name("mpairs", si, (a, b), sg), nf, "/", tot, rec["secs"], "s", flush=True)
