#!/opt/homebrew/bin/python3
"""sn-audit: exact-rational RANDOM FALSIFICATION SAMPLE (label: HEURISTIC).

This is NOT a proof and NOT a census or an optimisation.  It samples
deterministic random rational poses (exact Pythagorean orientations) and
checks, with exact Fraction arithmetic, that no sampled legal pair violates
Lemma 1/Lemma 3 and that no sampled legal triple has three short edges.
A zero count proves nothing; a nonzero count would be an exact counterexample.

Replay (worktree root):
  /opt/homebrew/bin/python3 teams/team-a/runs/20260924-19/sn-audit/sn_stress_sample.py
Expected last line:  STRESS SAMPLE: no counterexample (sampling only)
"""
import json
import random
from fractions import Fraction as Fr
from pathlib import Path

assert __debug__
HERE = Path(__file__).resolve().parent
R2 = Fr(5, 4)
rng = random.Random(20260924019)


def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def J(a): return (-a[1], a[0])
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def n2(a): return dot(a, a)
def hw(n, w): return (abs(dot(n, w)) + abs(dot(n, J(w)))) / 2


def gap(p, u, q, v):
    d = sub(q, p)
    return max(abs(dot(n, d)) - hw(n, u) - hw(n, v) for n in (u, J(u), v, J(v)))


def unit(t):          # exact unit vector from t = tan(theta/2)
    return ((1 - t * t) / (1 + t * t), 2 * t / (1 + t * t))


def rand_unit(scale=1):
    M = 997
    return unit(Fr(rng.randint(-M, M), M) * scale)


def rand_pt(lo, hi, den=4096):
    return Fr(rng.randint(int(lo * den), int(hi * den)), den)


stats = {"pairs_sampled": 0, "pairs_legal_short": 0, "lemma1_violations": 0,
         "lemma3_violations": 0, "max_tan_delta_legal_short_pair": "0",
         "triples_sampled_all_short_disk_ok": 0, "triples_all_legal": 0,
         "near_axis_triples_sampled": 0, "near_axis_triples_legal": 0}
maxtan = Fr(0)

# ---- pairs: annulus 1 <= r < sqrt(5)/2, random orientations
while stats["pairs_sampled"] < 20000:
    d = (rand_pt(-1.12, 1.12), rand_pt(-1.12, 1.12))
    r2 = n2(d)
    if not (1 <= r2 < R2):
        continue
    stats["pairs_sampled"] += 1
    u, v = rand_unit(), rand_unit()
    if gap((Fr(0), Fr(0)), u, d, v) < 0:
        continue
    stats["pairs_legal_short"] += 1
    for (a, fa, q) in (((Fr(0), Fr(0)), u, d), (d, v, (Fr(0), Fr(0)))):
        e = sub(q, a)
        x, y = dot(fa, e), dot(J(fa), e)
        hits = [(s, t) for s, t in ((x, y), (-x, y), (y, x), (-y, x)) if s >= 1]
        if len(hits) != 1 or not (hits[0][1] ** 2 < Fr(1, 4)):
            stats["lemma1_violations"] += 1
    c, s = dot(u, v), dot(J(u), v)
    t = min(abs(c), abs(s)) / max(abs(c), abs(s))       # tan(delta)
    maxtan = max(maxtan, t)
    if not (t <= Fr(3, 10)):
        stats["lemma3_violations"] += 1
stats["max_tan_delta_legal_short_pair"] = str(maxtan)
stats["max_tan_delta_float_display"] = float(maxtan)

# ---- triples: A at origin, B legal and short, C in the lens, all orientations
A = (Fr(0), Fr(0))
while stats["triples_sampled_all_short_disk_ok"] < 10000:
    ua, ub, uc = rand_unit(), rand_unit(), rand_unit()
    B = (rand_pt(-1.12, 1.12), rand_pt(-1.12, 1.12))
    if not (1 <= n2(B) < R2) or gap(A, ua, B, ub) < 0:
        continue
    sgn = rng.choice((-1, 1))
    S3 = Fr(1732, 1000) * sgn          # rational stand-in for +-sqrt(3); only a sampling centre
    C0 = (B[0] / 2 - S3 * B[1] / 2, B[1] / 2 + S3 * B[0] / 2)   # near an apex of AB
    for _ in range(40):
        C = (C0[0] + rand_pt(-0.1, 0.1), C0[1] + rand_pt(-0.1, 0.1))
        if 1 <= n2(sub(C, A)) < R2 and 1 <= n2(sub(C, B)) < R2:
            break
    else:
        continue
    stats["triples_sampled_all_short_disk_ok"] += 1
    if gap(A, ua, C, uc) >= 0 and gap(B, ub, C, uc) >= 0:
        stats["triples_all_legal"] += 1

# ---- near-axis triples around the sharp contact (0,0),(1,0),(1/2,1)
while stats["near_axis_triples_sampled"] < 10000:
    ua, ub, uc = rand_unit(Fr(1, 20)), rand_unit(Fr(1, 20)), rand_unit(Fr(1, 20))
    B = (1 + rand_pt(-0.02, 0.12), rand_pt(-0.05, 0.05))
    C = (Fr(1, 2) + rand_pt(-0.06, 0.06), 1 + rand_pt(-0.06, 0.06))
    if not all(1 <= n2(z) < R2 for z in (B, C, sub(C, B))):
        continue
    stats["near_axis_triples_sampled"] += 1
    if gap(A, ua, B, ub) >= 0 and gap(A, ua, C, uc) >= 0 and gap(B, ub, C, uc) >= 0:
        stats["near_axis_triples_legal"] += 1

(HERE / "SN_STRESS_SAMPLE.json").write_text(json.dumps(stats, indent=1) + "\n")
print(json.dumps(stats))
assert stats["lemma1_violations"] == 0 and stats["lemma3_violations"] == 0
assert stats["triples_all_legal"] == 0 and stats["near_axis_triples_legal"] == 0
print("STRESS SAMPLE: no counterexample (sampling only)")
