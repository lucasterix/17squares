"""e1-slot-theorem: apply the E1 slot theorem to a 2c-tree node (bnb2 untied or tbnb tied class format).

Applicability (exact, python-flint arb, 128 bits):
  (H1) for every core label i in CORE the node has exactly one class named q<i>[.suffix] with n = 1 whose centre box lies
       in [x_i - rp, x_i + rp] x [y_i - rp, y_i + rp] and whose orientation set (tan(|theta|/2) in [k0/6000, k1/6000],
       sign in signs, theta mod 90 deg) lies within ra (rad) of theta_i modulo pi/2; (x_i, y_i, theta_i) = E1 pose at
       side U from the exact data (the stretched frame at side T differs by < 5e-16, inside the margins rp - 1/20, ra - pi/60);
  (H2) the remaining classes (total multiplicity 4) are: one class inside CBL=[0,4/5]^2 (n=1), one inside
       SB=[6/5,T-6/5]x[0,4/5] (n=1), and INT-classes (inside [4/5,T-4/5]^2) of total multiplicity 2.
Untied nodes name the free classes q2, q9, q4, q13 (d2 B0 convention); tied nodes may carry one INT class with n=2.
Output (children covering the node, by the theorem):
  * the CBL class intersected with S_2, the SB class with S_9;
  * INT pair: if one class with n=2: two singleton classes (class ∩ S_4, class ∩ S_13);
    if two singleton classes a, b: children (a ∩ S_4, b ∩ S_13) and (a ∩ S_13, b ∩ S_4); the second is omitted when
    a and b are identical (label symmetry of the node claim);
  * S_j = merged hull box of label j from the verified slotboxes JSON ('--boxes hull' = per-sign hull boxes -> one child
    per sign combination; 'auto' = per-sign only for labels whose hull boxes have k0 > 0; default 'merged').
An empty intersection deletes that child (the node part is empty).
Usage: apply_slots.py <node.json> <slotboxes.json> <rp> <ra> <outprefix> [--boxes merged|hull|auto] [--small i,j,..:r]
Exit 0: applied (children written to <outprefix>_c<k>.json); exit 3: hypotheses not satisfied (node unchanged)."""
import sys, json, itertools
from fractions import Fraction as F
from flint import arb, fmpq, ctx

ctx.prec = 128
E1J = "/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/shared/e1_exact.json"
TQ = F(4675530093604551, 10 ** 15)
THI = F(20711, 50000)
NFULL = 2486
CORE = (0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 14, 15, 16)
PI = arb.pi()


def q(v):
    f = F(v)
    return fmpq(f.numerator, f.denominator)


def e1_poses():
    d = json.load(open(E1J))
    ia, ib = (q(v) for v in d["t0_isolating_interval"])
    T0 = arb((ia + ib) / 2, (ib - ia) / 2)

    def kv(co):
        r = arb(0)
        for c in reversed(co):
            r = r * T0 + q(c)
        return r
    return {rec["i"]: (kv(rec["x"]), kv(rec["y"]), arb.atan2(kv(rec["sin"]), kv(rec["cos"]))) for rec in d["squares"]}


def tval(k):
    return THI if k >= NFULL else F(k, 6000)


def theta_range(c):
    """list of (lo, hi) arb angle intervals (rad, folded (-pi/4, pi/4]) of the class"""
    a0 = 2 * arb(q(tval(c["k0"]))).atan(); a1 = 2 * arb(q(tval(c["k1"]))).atan()
    out = []
    for s in c["signs"]:
        out.append((a0, a1) if s > 0 else (-a1, -a0))
    return out


def angle_ok(c, th, ra):
    """every orientation of the class is within ra of th modulo pi/2 (rigorous)"""
    for lo, hi in theta_range(c):
        # distance mod pi/2: find m with lo - th - m pi/2 in [-pi/4, pi/4] (float guess), then check both ends
        mid = float(((lo + hi) / 2 - th).mid())
        m = round(mid / (float(PI.mid()) / 2))
        dlo = lo - th - m * PI / 2; dhi = hi - th - m * PI / 2
        if not (dlo >= -arb(q(ra)) and dhi <= arb(q(ra))):
            return False
    return True


def box_in(c, lo_x, hi_x, lo_y, hi_y):
    b = [q(v) for v in c["box"]]
    return bool(b[0] >= lo_x and b[1] <= hi_x and b[2] >= lo_y and b[3] <= hi_y)


def inside(c, box):
    b = [F(v) for v in c["box"]]
    return b[0] >= box[0] and b[1] <= box[1] and b[2] >= box[2] and b[3] <= box[3]


def inter(c, m):
    b = [F(v) for v in c["box"]]; mb = [F(v) for v in m["box"]]
    nb = [max(b[0], mb[0]), min(b[1], mb[1]), max(b[2], mb[2]), min(b[3], mb[3])]
    k0, k1 = max(c["k0"], m["k0"]), min(c["k1"], m["k1"])
    sg = sorted(set(c["signs"]) & set(m["signs"]))
    if nb[0] > nb[1] or nb[2] > nb[3] or k0 >= k1 or not sg:
        return None
    return dict(c, box=[str(v) for v in nb], k0=k0, k1=k1, signs=sg)


def main():
    node = json.load(open(sys.argv[1])); SB = json.load(open(sys.argv[2]))
    rp, ra, outp = F(sys.argv[3]), F(sys.argv[4]), sys.argv[5]
    mode = sys.argv[sys.argv.index("--boxes") + 1] if "--boxes" in sys.argv else "merged"
    cls = node["classes"] if isinstance(node, dict) else node
    E = e1_poses()
    small = {}
    if "--small" in sys.argv:        # per-square position radius of the certificate (e.g. 0,5,8,12,16:51/1000)
        sq_, v_ = sys.argv[sys.argv.index("--small") + 1].split(":"); small = {int(t): F(v_) for t in sq_.split(",")}
    used = set(); why = []
    for i in CORE:
        x, y, th = E[i]; rpi = small.get(i, rp)
        fit = lambda c: int(c["n"]) == 1 and box_in(c, x - q(rpi), x + q(rpi), y - q(rpi), y + q(rpi)) and angle_ok(c, th, ra)
        cand = [k for k, c in enumerate(cls) if c["name"].split(".")[0] == "q%d" % i]
        if not cand:
            # tied / unnamed format: geometric matching (the B_core boxes of distinct core labels are disjoint, since the
            # E1 centres are >= 0.7 apart in sup-norm > 2 rp; so a fitting class determines its label)
            cand = [k for k, c in enumerate(cls) if k not in used and fit(c)]
        ok = len(cand) == 1 and fit(cls[cand[0]])
        if not ok:
            why.append("core %d" % i)
        else:
            used.add(cand[0])
    rest = [k for k in range(len(cls)) if k not in used]
    CBL = (F(0), F(4, 5), F(0), F(4, 5)); SBx = (F(6, 5), TQ - F(6, 5), F(0), F(4, 5)); INT = (F(4, 5), TQ - F(4, 5), F(4, 5), TQ - F(4, 5))
    assert float(rp) < 0.35, "label matching needs 2 rp < min sup-norm distance of E1 centres"
    kc = [k for k in rest if inside(cls[k], CBL) and int(cls[k]["n"]) == 1]
    ks = [k for k in rest if inside(cls[k], SBx) and int(cls[k]["n"]) == 1]
    ki = [k for k in rest if inside(cls[k], INT)]
    if len(kc) != 1 or len(ks) != 1 or sum(int(cls[k]["n"]) for k in ki) != 2 or len(kc) + len(ks) + len(ki) != len(rest):
        why.append("free classes (H2)")
    if why:
        print("NOT APPLICABLE:", ", ".join(why)); sys.exit(3)

    def boxes(lab):
        H = SB["labels"][lab]["hull_boxes"]
        if mode == "hull" or (mode == "auto" and any(h["k0"] > 0 for h in H)):
            return H
        return [dict(box=[str(min(F(h["box"][0]) for h in H)), str(max(F(h["box"][1]) for h in H)), str(min(F(h["box"][2]) for h in H)),
                          str(max(F(h["box"][3]) for h in H))], k0=min(h["k0"] for h in H), k1=max(h["k1"] for h in H),
                     signs=sorted({s for h in H for s in h["signs"]}))]
    assign = []
    if len(ki) == 1:
        c = cls[ki[0]]
        assign.append({"split": ki[0]})
    else:
        a, b = ki
        assign.append({a: "4", b: "13"})
        same = all(cls[a][f] == cls[b][f] for f in ("box", "k0", "k1", "signs"))
        if not same:
            assign.append({a: "13", b: "4"})
    nchild = 0
    for asg in assign:
        opts = [boxes("2"), boxes("9"), boxes("4"), boxes("13")]
        for B2, B9, B4, B13 in itertools.product(*opts):
            new = []; dead = False
            for k, c in enumerate(cls):
                if k == kc[0]:
                    c2 = inter(c, B2)
                elif k == ks[0]:
                    c2 = inter(c, B9)
                elif "split" in asg and k == asg["split"]:
                    c4 = inter(dict(c, n=1), B4); c13 = inter(dict(c, n=1), B13)
                    if c4 is None or c13 is None:
                        dead = True; break
                    new.append(dict(c4, name=c["name"] + ".s4")); new.append(dict(c13, name=c["name"] + ".s13"))
                    continue
                elif k in asg:
                    c2 = inter(c, B4 if asg[k] == "4" else B13)
                else:
                    c2 = c
                if c2 is None:
                    dead = True; break
                new.append(c2)
            if dead:
                continue
            out = dict(node) if isinstance(node, dict) else {}
            out["classes"] = new
            out["slot_theorem"] = dict(rp=str(rp), ra=str(ra), slots=sys.argv[2], mode=mode)
            json.dump(out, open("%s_c%d.json" % (outp, nchild), "w"))
            nchild += 1
    print("APPLIED: %d children" % nchild)
    sys.exit(0)


main()
