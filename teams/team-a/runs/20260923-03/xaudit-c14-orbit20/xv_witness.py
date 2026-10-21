"""xv_witness.py -- auditor's own exact replay of the const-0 orbit-20 witnesses (positive control of
xv_verify.py's rows, and the direct 'kill (a)' of ORBIT20.md 3.1).  Imports only xv_geom/xv_verify.

For every COUPLED witness (T centres, point tilts, 14 core centres):
  (1) it lies in the variable box of the ORIGINAL coupled relaxation (strong = []), satisfies every
      applicable unconditional W2 row ch:*, and every disjunction (pk at every non-wall end, tc for
      every T square and core, tt) has an option all of whose rows hold -- exact; min best slack;
  (2) whether it lies in the Lemma W+ boxes; the best option slack of aa:12:21 (Lemma S1);
  (3) the list of all A pairs violating Lemma S1 (count).
For DECOUPLED witnesses: prints cells/signs/tilts (they are compared with the certificate tilts).
(4) with CERT_DIR: every witness (coupled or decoupled) is matched to the aa point certificate with
    the same cells, signs and tilts (the certificates are verified by xv_verify.py point).
Usage: python3 xv_witness.py WITNESS_DIR [CERT_DIR]"""
import glob
import json
import os
import sys
from fractions import Fraction as F

import xv_geom as G
import xv_verify as XV


def row_slack(pr, nd, name, Z):
    C, _b, cr = pr.row(name, nd)
    assert cr[0] == cr[1], name                 # point tilts: exact
    tot = F(0)
    for j, c in C.items():
        assert c[0] == c[1]
        tot += c[0] * (Z[j] - nd.zeta[j])
    return cr[0] - tot


def main(wdir, cdir=None):
    certs_tilts = {}
    for wf in sorted(glob.glob(os.path.join(wdir, "w20_*.json"))):
        w = json.load(open(wf))
        name = os.path.basename(wf)
        box = [(F(m), F(m)) for m in w["m"]]
        certs_tilts[name] = (tuple(w["cells"]), tuple(w["signs"]), tuple(w["m"]), w["coupled"])
        if not w["coupled"]:
            print("%-34s DECOUPLED cells %s signs %s m %s" % (name, w["cells"], w["signs"], w["m"]))
            continue
        Z = [F(v) for v in w["centres_abs"]]
        pr = XV.Problem(XV.HOLES20, w["cells"], w["signs"], box, [])
        nd = pr.root()
        inbox = all(nd.lo[j] <= Z[j] <= nd.hi[j] for j in range(pr.nvar))
        chmin = None
        for a in pr.keys:
            for b in pr.keys:
                for ax in "xy":
                    try:
                        v = row_slack(pr, nd, "ch:%s:%s:%s" % (ax, a, b), Z)
                    except AssertionError:
                        continue
                    chmin = v if chmin is None else min(chmin, v)
        dis = []
        for i in range(pr.N):
            (xL, xR), (yL, yR) = pr.comp[i]
            for side, E in (("L", xL), ("R", xR), ("B", yL), ("T", yR)):
                if 0 < E < G.V:
                    dis.append("pk:%d:%s" % (i, side))
            for k in pr.keys:
                dis.append("tc:%d:%s" % (i, k))
        dis.append("tt:0:1")
        worst, wn = None, None
        for dn in dis:
            best = max(min(row_slack(pr, nd, r, Z) for r in rows) for rows in pr.options(dn).values())
            if worst is None or best < worst:
                worst, wn = best, dn
        # W+ boxes
        prw = XV.Problem(XV.HOLES20, w["cells"], w["signs"], box, ["wl", "aa"])
        ndw = prw.root()
        out_w = [pr.keys[(j - 2 * pr.N) // 2] + "xy"[(j - 2 * pr.N) % 2]
                 for j in range(2 * pr.N, pr.nvar) if not (ndw.lo[j] <= Z[j] <= ndw.hi[j])]
        # aa:12:21 best option slack (box of the aa-only problem, same core boxes as the original)
        pra = XV.Problem(XV.HOLES20, w["cells"], w["signs"], box, ["aa"])
        nda = pra.root()
        aa1221 = max(min(row_slack(pra, nda, r, Z) for r in rows) for rows in pra.options("aa:12:21").values())
        bad = []
        for ia, a in enumerate(pr.keys):
            for b in pr.keys[ia + 1:]:
                v = max(min(row_slack(pra, nda, r, Z) for r in rows) for rows in pra.options("aa:%s:%s" % (a, b)).values())
                if v < 0:
                    bad.append((a, b, float(v)))
        print("%-34s in-box %s ch-min %.4e disj %d min-best-slack %.4e (%s) | outside W+ boxes: %d coords | "
              "aa:12:21 best %.5f | S1-violating pairs %d" % (
                  name, inbox, float(chmin), len(dis), float(worst), wn, len(out_w), float(aa1221), len(bad)))
        assert inbox and chmin >= 0 and worst >= 0
    if cdir:
        certs = {}
        for cf in glob.glob(os.path.join(cdir, "pt_*_aa.json")):
            c = json.load(open(cf))
            certs[(tuple(c["cells"]), tuple(c["signs"]), tuple(tuple(F(v) for v in b) for b in c["box"]))] = os.path.basename(cf)
        for name, (cells, signs, ms, coup) in sorted(certs_tilts.items()):
            key = (cells, signs, tuple((F(m), F(m)) for m in ms))
            print("%-34s -> %s" % (name, certs.get(key, "NO MATCHING aa CERTIFICATE")))
            assert key in certs
    print("XV WITNESS REPLAY DONE")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
