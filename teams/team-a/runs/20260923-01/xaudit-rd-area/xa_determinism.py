"""xa_determinism.py -- compare the adversary's certificate runs out/ and out_replay/ (same jobs, fresh
processes): identical PASS status, leaf counts and accepted-leaf hashes.
Replay: PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3 xa_determinism.py"""
import json, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
ok = True; n = 0
for f in sorted(glob.glob(os.path.join(HERE, "out", "A*.json"))):
    g = os.path.join(HERE, "out_replay", os.path.basename(f))
    if not os.path.exists(g):
        print("missing replay", os.path.basename(f)); ok = False; continue
    A, B = json.load(open(f)), json.load(open(g))
    same = all(A[k] == B[k] for k in ("status", "leaves", "leaf_hash", "M1", "M2", "theta", "weight_sha256"))
    ok &= same; n += 1
print(f"XA_DETERMINISM: {n} jobs compared, identical status/leaves/leaf hashes: {ok}")
