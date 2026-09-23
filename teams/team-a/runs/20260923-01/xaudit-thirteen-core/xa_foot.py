"""xa_foot.py -- auditor's exact checks of the numerical facts used in C13-FOOT (Section 4) and
Lemma 3.1 / Lemma 1.2 constants (own kernel).  Replay: /opt/homebrew/bin/python3 xa_foot.py
-> XA_FOOT PASS
"""
import itertools
import random
from collections import Counter
from fractions import Fraction as F

from xa_kernel import V, GAMMA, S, D, H, IOTA, W_DELTA_HI, w_hi_deg, ellH
from xa_area import square_area, make_weight

SQ2_LO, SQ2_HI = F(14142135623, 10 ** 10), F(14142135624, 10 ** 10)
assert SQ2_LO ** 2 < 2 < SQ2_HI ** 2


def main():
    out = {}
    # Lemma 4.1 capacities
    assert 3 * GAMMA > 1 + GAMMA and 4 * GAMMA > 2 + GAMMA
    # Lemma 4.2: sqrt2 - gamma > d (footprint longer than a gap), <= 1 < h + 2d
    assert SQ2_LO - GAMMA > D and 1 < H + 2 * D
    out["sqrt2-gamma-d >="] = float(SQ2_LO - GAMMA - D)
    # wall lemma: (w-1)(2 - gamma - gamma w) >= 0 on [1, sqrt2]: 2 - gamma - gamma*sqrt2 > 0
    assert 2 - GAMMA - GAMMA * SQ2_HI > 0
    # Prop 4.3: capacity >= 4 for every missing multiset of size 3
    cap = {3: 2, 2: 3, 1: 4}
    for K in itertools.combinations_with_replacement(range(4), 3):
        c = Counter(K)
        tot = sum(cap[4 - c[k]] for k in c)
        assert tot >= 4
    # Lemma 4.4 margins
    sigma_lo = 1 / W_DELTA_HI
    m1 = 2 + 2 * sigma_lo + 1 / SQ2_HI - V
    m2 = 2 + sigma_lo + 2 / w_hi_deg(F("11.7")) - V
    assert m1 > F(968, 10 ** 6) and m2 > F(116, 10 ** 5)
    out["chain margins"] = (float(m1), float(m2))
    # Lemma 1.2 constants: sigma_0 = 1 - d/64, delta_0 = sigma_0 - s
    assert 1 - D / 64 - S == F(1347, 320000) and IOTA == F(63, 8000)
    # Lemma 3.1 sanity (not a proof; the proof is the core argument): at tilts <= 1/64 rad the
    # exact band area of the full unit square is >= h^2 at random rational centres.
    w = make_weight("uniform")
    rnd = random.Random(7)
    worst = None
    for _ in range(300):
        tau = F(rnd.randint(1, 7800), 10 ** 6)       # 2 atan(tau) <= 2 tau <= 0.0156 < 1/64
        C = (1 - tau * tau) / (1 + tau * tau)
        Sn = 2 * tau / (1 + tau * tau)
        cx, cy = F(rnd.randint(0, 10 ** 6), 10 ** 6) * S, F(rnd.randint(0, 10 ** 6), 10 ** 6) * S
        a = square_area(cx, cy, F(1, 2), C, Sn, w)
        assert a >= H * H
        worst = a / (H * H) if worst is None else min(worst, a / (H * H))
    out["min_sampled_mu_at_tilt<=1/64"] = float(worst)
    print(out)
    print("XA_FOOT PASS")


if __name__ == "__main__":
    main()
