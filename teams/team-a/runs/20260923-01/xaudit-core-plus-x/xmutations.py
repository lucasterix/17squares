"""Mutation test: do the auditor's positive controls detect UNSOUND (too aggressive) kill tests?

Each mutation monkeypatches one ingredient of xk.py so that a kill test becomes unsound in a plausible way (the kind
of slip an engine could contain); the positive controls (boxes containing exact R_cert(noJB) witnesses, depths
0..22, JB off) must then report at least one kill.  The unmutated kernel must report none.
Known limitation: a small over-claim in the disjointness test (M4, +0.1) is not detected, because in all known
witnesses the two squares are about 2 apart in x; only the gross version (M4b, +0.6) is.
Usage: /opt/homebrew/bin/python3 xmutations.py   Expected last line: XMUTATIONS PASSED (M4 +0.1 undetectable ...)
"""
import json
import os
from fractions import Fraction as Fr

import xk
import xpoint as xp
import xcontrols as xc
from xk import V

HERE = os.path.dirname(os.path.abspath(__file__))
PROD = os.path.join(HERE, "..", "core-plus-x")


def witnesses():
    out = []
    pw = json.load(open(os.path.join(PROD, "run01_copy", "cands", "PAIRW_p.json")))
    P1, P2 = xp.sq(pw["Q1"]["z"], pw["Q1"]["u"]), xp.sq(pw["Q2"]["z"], pw["Q2"]["u"])
    out.append((3, P1, P2))
    out.append((0, xc.mirror_y(P1), xc.mirror_y(P2)))
    for fn in ("ctl_r0_01_plus.json", "ctl_r0_02_plus.json"):
        c = json.load(open(os.path.join(PROD, "controls", fn)))
        out.append((0, xp.sq(c["Q1"]["z"], c["Q1"]["u"]), xp.sq(c["Q2"]["z"], c["Q2"]["u"])))
    return out


def control_kills():
    xk._SC.clear()
    n = 0
    for r, A, B in witnesses():
        if A[0] > V / 2:
            A, B = B, A
        if A[0] > V / 2:
            A, B = xc.mirror_x(A), xc.mirror_x(B)
        for b1, b2 in zip(xc.boxes_containing(1, A, 22), xc.boxes_containing(2, B, 22)):
            if xk.kill(b1, b2, r, False):
                n += 1
    return n


def main():
    xk.roots()
    res = {"unmutated": control_kills()}
    orig = {k: getattr(xk, k) for k in ("hshadow", "capacity", "interiors_meet_rect", "translation_interval",
                                        "wmax_wmin", "cuts_for_box")}

    # M1: shadows reported 5% too long (over-estimated forbidden sets)
    def hs_big(K, band):
        z = orig["hshadow"](K, band)
        if z is None:
            return z
        e = (z[1] - z[0]) / 40
        return (z[0] - e, z[1] + e)
    xk.hshadow = hs_big
    res["M1 shadows +5%"] = control_kills()
    xk.hshadow = orig["hshadow"]

    # M2: capacity ignores that three cores need 3s (counts floor((len - s/10)/s))
    def cap_small(forb, cuts):
        return orig["capacity"](forb + [(Fr(0), xk.S / 3)], cuts)
    xk.capacity = cap_small
    res["M2 capacity with a spurious forbidden piece"] = control_kills()
    xk.capacity = orig["capacity"]

    # M3: rectangle-meeting test treats touching as meeting the complement (outer square shrunk)
    def meets_strict(K, xi, yi):
        cx, cy, c, g, h = K
        return orig["interiors_meet_rect"]((cx, cy, c, g, h * Fr(4, 5)), xi, yi)
    xk.interiors_meet_rect = meets_strict
    res["M3 outer square too small"] = control_kills()
    xk.interiors_meet_rect = orig["interiors_meet_rect"]

    # M4: translation interval widened (disjointness over-claimed)
    def ti_wide(K1, K2):
        z = orig["translation_interval"](K1, K2)
        if z is None or z[0] is None:
            return z
        return (z[0] - Fr(1, 10), z[1] + Fr(1, 10))
    xk.translation_interval = ti_wide
    res["M4 translation interval +0.1"] = control_kills()

    def ti_wide6(K1, K2):
        z = orig["translation_interval"](K1, K2)
        if z is None or z[0] is None:
            return z
        return (z[0] - Fr(3, 5), z[1] + Fr(3, 5))
    xk.translation_interval = ti_wide6
    res["M4b translation interval +0.6"] = control_kills()
    xk.translation_interval = orig["translation_interval"]

    # M5: w_max under-estimated (sqrt2-1 interior maximum ignored) -> f_min too large
    def wm_bad(t0, t1):
        wa, wb = xk.w_of(t0), xk.w_of(t1)
        return min(wa, wb), max(wa, wb) - Fr(1, 20)
    xk.wmax_wmin = wm_bad
    res["M5 w_max under-estimated"] = control_kills()
    xk.wmax_wmin = orig["wmax_wmin"]

    # M6: every column end X becomes a cut for every box (corner lemma applied without hypotheses)
    def cuts_all(t0, t1, x0, x1, y0, y1, r):
        return list(xk.XS)
    xk.cuts_for_box = cuts_all
    res["M6 cuts without hypotheses"] = control_kills()
    xk.cuts_for_box = orig["cuts_for_box"]

    # M4 (+0.1) is NOT detectable: in every known witness the two squares are ~2 apart in x, so a small error in the
    # disjointness test P2 cannot touch a control box.  P2 rests on its proof and on the point-level kill audit.
    ok = res["unmutated"] == 0 and all(v > 0 for k, v in res.items() if k not in ("unmutated", "M4 translation interval +0.1"))
    for k, v in res.items():
        print("%-45s control kills: %d" % (k, v))
    json.dump(res, open(os.path.join(HERE, "out", "xmutations.json"), "w"), indent=1)
    print("XMUTATIONS PASSED (M4 +0.1 undetectable by these witnesses, documented)" if ok else
          "XMUTATIONS: some mutation undetected (see counts)")


if __name__ == "__main__":
    main()
