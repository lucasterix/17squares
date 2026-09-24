"""make_cert.py -- deterministic regeneration of the pilot certificate after the STOP (the killed pilot process
held its trees in memory only).  Replays exactly the pilot's first box (7,7) with the pilot configuration
(same code path as atcbox_pilot.py: Tree(TI(I_7), START_DEPTH) and refine_pair(..., MAX_DEPTH)) and writes
cert/atcbox_cert.json.gz with status 'stopped', listing (7,8) as NOT REFUTED (per-box CPU cap exceeded).
Usage: /opt/homebrew/bin/python3 make_cert.py
"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import atcbox as ab
import atcbox_pilot as pl
t0 = time.process_time()
ivs = pl.intervals()
assert pl.order()[:3] == [(7, 7), (7, 8), (8, 8)]
T7 = ab.Tree(ab.TI(ivs[7][0], ivs[7][1], pl.SIGN), pl.START_DEPTH)
res = ab.refine_pair(T7, T7, pl.MAX_DEPTH)
assert res[0] == 'REFUTED', res
results = [{"i": 7, "j": 7, "verdict": "REFUTED", "rounds": res[1]},
           {"i": 7, "j": 8, "verdict": "NOT REFUTED", "reason": "per-box CPU cap 1200 s exceeded (killed at 1412 s)"}]
pl.write_cert({7: T7}, results, ivs, "stopped")
print("box (7,7): %s in %d rounds; kept %d, refuted leaves %d; cpu %.1f s" % (
    res[0], res[1], len(T7.kept), len(T7.ref), time.process_time() - t0))
print("wrote cert/atcbox_cert.json.gz (status stopped)")
import gzip, hashlib, json
c = json.load(gzip.open(os.path.join(HERE, "cert", "atcbox_cert.json.gz"), "rt"))
print("certificate content sha256 (canonical JSON):",
      hashlib.sha256(json.dumps(c, sort_keys=True, separators=(",", ":")).encode()).hexdigest())
