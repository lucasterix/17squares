"""xa_map.py -- auditor's own recomputation of the R-C consequences of the certified mu tables
(producer's c13_map.json claims), from the auditor's OWN certificates xa_area_uniform.json and
xa_area_edge.json (produced by xa_area_run.py; every interval certified at the producer's claimed
value).  Nothing imported from the producer; the producer's c13_map.json is read as DATA.

Mbar(b) := min{ mu_I : I = [lo, hi] certified, lo < b } for 1/64 rad < b <= 20; 0 for b > 20.
Soundness: t in (1/64 rad, b] lies in some certified closed interval I with lo(I) <= t; if lo(I) = t
then t = lo(I) is also the right end of the previous interval, whose lo is < t (contiguity), and
t = 1/64 rad itself is excluded; so t lies in an interval with lo < t <= b and mu(t) >= Mbar(b).
Checks: theta_star (uniform 9.80, edge 11.18), every one of the 460 AB rows, the AB implications,
the by-products outside R-C, and the pointwise form.
Replay: /opt/homebrew/bin/python3 xa_map.py  -> XA_MAP PASS
"""
import json
import os
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "thirteen-core")
STEP = F(1, 100)


def load_own(kind):
    d = json.load(open(os.path.join(HERE, "xa_area_%s.json" % kind)))
    assert d["all_ok"]
    iv = []
    for r in d["results"]:
        assert r["ok"]
        lo = F(0) if r["lo"] == "delta" else F(r["lo"])
        iv.append((lo, F(r["hi"]), F(r["target"])))
    iv.sort()
    assert d["results"][0]["lo"] == "delta"
    for a, b in zip(iv, iv[1:]):
        assert a[1] == b[0]
    return iv


def make_mbar(iv, top):
    def Mbar(b):
        b = F(b)
        if b > top:
            return F(0)
        vals = [m for lo, hi, m in iv if lo < b]
        assert vals
        return min(vals)
    return Mbar


def main():
    U = load_own("uniform")
    assert U[-1][1] == 20
    Mb = make_mbar(U, F(20))
    E = load_own("edge")
    assert E[-1][1] == F("11.18") and all(m == F(7501, 10000) for _, _, m in E)
    prod = json.load(open(os.path.join(PROD, "c13_map.json")))
    out = {}
    # theta_star
    th = F("9.80")
    assert 4 * Mb(th) > 3 and not 4 * Mb(th + STEP) > 3
    assert 4 * F(7501, 10000) > 3
    out["theta_star_uniform"] = str(th)
    out["theta_star_edge"] = "11.18"
    assert F(prod["theta_star"]) == F("11.18")
    # AB rows
    n = 0
    for r in prod["AB_rows"]:
        b1, b2, b3, b4 = (F(r[k]) for k in ("t1_excluded_up_to", "t2_max", "t3_max", "t4_max"))
        assert b1 >= b2 >= b3 >= b4
        assert Mb(b1) + Mb(b2) + Mb(b3) + Mb(b4) > 3, r
        assert not (Mb(b1 + STEP) + Mb(b2) + Mb(b3) + Mb(b4) > 3), r    # grid-maximality (not needed)
        n += 1
    out["AB_rows_verified"] = n
    # implications t1 <= T => t2 > y2, t3 > y3, t4 > y4
    m = 0
    for r in prod["AB_implies"]:
        T = F(r["t1_max"])
        if r["t2_gt"] == "EMPTY":
            assert T <= F("11.18")
            continue
        for key, coefT, coefy in (("t2_gt", 1, 3), ("t3_gt", 2, 2), ("t4_gt", 3, 1)):
            y = r[key]
            if y is None:
                continue
            y = F(y)
            assert coefT * Mb(T) + coefy * Mb(y) > 3, (r, key)
            m += 1
    out["AB_implications_verified"] = m
    # headline list of C13-AREA-RC (claim text)
    claims = [("11.5", "t2", "9.0"), ("11.5", "t3", "7.3"), ("12", "t2", "8.7"), ("12", "t3", "6.2"),
              ("13", "t2", "8.2"), ("14", "t2", "7.6"), ("18", "t2", "5.6")]
    for T, which, y in claims:
        T, y = F(T), F(y)
        cT, cy = {"t2": (1, 3), "t3": (2, 2)}[which]
        assert cT * Mb(T) + cy * Mb(y) > 3, (T, which, y)
    assert Mb(F("14.9")) + 3 * Mb(F(7)) > 3          # t2,t3,t4 <= 7 => t1 > 14.9
    assert Mb(F("18.6")) + 3 * Mb(F(5)) > 3          # t2 <= 5 => t1 > 18.6
    out["headline_list"] = "verified"
    # by-products outside R-C
    assert 2 * Mb(F("12.6")) > 1 and not 2 * Mb(F("12.61")) > 1
    assert 3 * Mb(F("10.8")) > 2
    assert 3 * F(7501, 10000) > 2
    for T, kmin in (("8.28", 7), ("8.17", 7), ("7.82", 8)):
        mt = Mb(F(T))
        for k in range(1, kmin):
            assert (17 - k) + k * mt > 16          # budget violated: k tilted squares impossible
        assert not ((17 - kmin) + kmin * mt > 16)
    out["byproducts"] = "verified: R-A t1>12.6, R-B t_max>11.18 (edge) / 10.8 (uniform), k>=7,7,8"
    # four tilts of 12 degrees: not excluded by the uniform budget (sanity of the remaining set)
    out["4*Mbar(12)"] = str(4 * Mb(F(12)))
    assert not 4 * Mb(F(12)) > 3
    json.dump(out, open(os.path.join(HERE, "xa_map.json"), "w"), indent=1)
    print(out)
    print("XA_MAP PASS")


if __name__ == "__main__":
    main()
