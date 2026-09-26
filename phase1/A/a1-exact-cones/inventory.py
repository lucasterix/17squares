"""(2) Exact contact inventory of E1 in K.
For every wall constraint and every (pair, separating line, vertex) value: exact zero test in K,
certified sign / bounds (arb on rational isolating interval) for the nonzero ones.
Writes inventory.json; reconciles with the float inventory work/probe-local-e1/contacts.json.
Exit 0 iff everything is consistent."""
import json, sys, time
from fractions import Fraction
from flint import arb, ctx
from kfield import *

t0_ = time.time()


def arb_to_frac(a):
    m, e = a.mid().man_exp()
    return Fraction(int(m)) * Fraction(2) ** int(e)


def bounds(x):
    """certified (lo, hi) as Fractions with lo <= x(t0) <= hi"""
    e = enclose(x)
    return arb_to_frac(e.lower()), arb_to_frac(e.upper())


def dstr(fr, down=True, digits=15):
    sc = 10 ** digits
    v = (fr * sc).__floor__() if down else (fr * sc).__ceil__()
    return str(Fraction(v, sc))


def fdec(fr):
    return float(fr)


# ---------- walls ----------
wall_zeros = []
wall_min_pos = None
wall_bad = []
for i in range(N):
    for k in range(4):
        for w in WALLS:
            g = wall_val(i, k, w)
            if g.is_zero():
                wall_zeros.append([i, k, w])
            else:
                lo, hi = bounds(g)
                if not lo > 0:
                    wall_bad.append([i, k, w, float(lo)])
                if wall_min_pos is None or lo < wall_min_pos[0]:
                    wall_min_pos = (lo, [i, k, w])

# ---------- pairs ----------
pairs = []
noncontact = []
bad = []
for i in range(N):
    for j in range(i + 1, N):
        lines = []
        for (o, q) in ((i, j), (j, i)):
            for m in range(4):
                gs = [line_val(o, m, q, k) for k in range(4)]
                zs = [k for k in range(4) if gs[k].is_zero()]
                bd = [None if gs[k].is_zero() else bounds(gs[k]) for k in range(4)]
                negs = [k for k in range(4) if bd[k] is not None and bd[k][1] < 0]
                poss = [k for k in range(4) if bd[k] is not None and bd[k][0] > 0]
                assert len(zs) + len(negs) + len(poss) == 4, ("undecided sign", i, j, o, m)
                lines.append(dict(owner=o, edge=m, other=q, zverts=zs, negverts=negs, posverts=poss, bounds=bd, g=gs))
        sep_pos = [ln for ln in lines if len(ln["poss"] if False else ln["posverts"]) == 4]
        tight = [ln for ln in lines if not ln["negverts"] and ln["zverts"]]
        if sep_pos:
            # inactive pair: certified gap lower bound = max over strictly separating lines of min_k lower
            best = max(min(ln["bounds"][k][0] for k in range(4)) for ln in sep_pos)
            ub = max(max(min(ln["bounds"][k][1] for k in range(4)) if not ln["zverts"] else Fraction(0)
                         for ln in lines), best)
            noncontact.append(dict(pair=[i, j], gap_lower=best, gap_upper_hint=ub))
            if tight:
                # a line through a vertex of the other square far away (e.g. collinear faces of distant axis squares):
                # irrelevant because the pair is strictly separated by another line (gap > 0)
                noncontact[-1]["touching_extended_lines"] = len(tight)
        else:
            if not tight:
                bad.append(("pair overlapping (no separating line)!", i, j))
                continue
            desc = []
            for ln in tight:
                o, m, q = ln["owner"], ln["edge"], ln["other"]
                n = nrm(o, m); tg = Jr(n)
                offs = [dot(tg, sub(vert(q, k), center(o))) for k in ln["zverts"]]
                kind = "E-E" if len(ln["zverts"]) >= 2 else "V-E"
                if len(ln["zverts"]) == 1 and (offs[0] * offs[0] - fmpq(1, 4)).is_zero():
                    kind = "V-V"
                posmin = min((ln["bounds"][k][0] for k in ln["posverts"]), default=None)
                desc.append(dict(owner=o, edge=m, other=q, zverts=ln["zverts"], kind=kind,
                                 tang_float=[fl(x) for x in offs], tang_K=[x.to_json() for x in offs],
                                 posvert_min_lower=dstr(posmin) if posmin is not None else None))
            nontight = []
            for ln in lines:
                if ln in tight:
                    continue
                # most negative vertex: certified upper bound < 0
                ubneg = min(ln["bounds"][k][1] for k in ln["negverts"])
                nontight.append(dict(owner=ln["owner"], edge=ln["edge"], min_g_upper=dstr(ubneg, down=False),
                                     min_g_float=float(ubneg)))
            nontight.sort(key=lambda d: -d["min_g_float"])
            pairs.append(dict(pair=[i, j], tight_lines=desc, n_branches=len(desc),
                              nontight_closest=nontight[:3]))

noncontact.sort(key=lambda d: d["gap_lower"])
print("wall zeros:", len(wall_zeros), " walls violated:", wall_bad)
print("min positive wall margin (lower bound):", float(wall_min_pos[0]), wall_min_pos[1])
print("contact pairs:", len(pairs), " noncontact:", len(noncontact), " problems:", bad)
print("smallest inactive gaps (certified lower bounds):")
for d in noncontact[:10]:
    print("   ", d["pair"], float(d["gap_lower"]))
nbr = 1
for p in pairs:
    nbr *= p["n_branches"]
print("selections (product of tight-line counts):", nbr)

# ---------- reconcile with float inventory ----------
fl_inv = json.load(open("/Users/lucas/Documents/ChatGPT/maths/17squares-solo/work/probe-local-e1/contacts.json"))
fw = sorted(tuple(w) for w in fl_inv["walls"])
ew = sorted(tuple(w) for w in wall_zeros)
walls_match = fw == ew
fp = {tuple(c["pair"]): sorted((b["owner"], b["edge"], b["other"], tuple(b["zverts"])) for b in c["branches"]) for c in fl_inv["contacts"]}
ep = {tuple(p["pair"]): sorted((b["owner"], b["edge"], b["other"], tuple(b["zverts"])) for b in p["tight_lines"]) for p in pairs}
pairs_match = fp == ep
print("reconcile with probe-local-e1 contacts.json: walls", walls_match, " pairs+tight lines+zero vertices", pairs_match)
gap_cmp = []
for d in noncontact[:12]:
    key = "%d,%d" % tuple(d["pair"])
    gap_cmp.append((d["pair"], float(d["gap_lower"]), fl_inv["gaps"].get(key)))
print("gap comparison (exact lower vs float):", gap_cmp[:8])

# ---------- cross-check coordinates against the legacy exact code (read-only import) ----------
legacy_ok = None
try:
    sys.dont_write_bytecode = True
    sys.path.insert(0, "/Users/lucas/Documents/ChatGPT/maths/17squares/archive/packing17_proof_7pc6f5x7/responses/exactlocal")
    import kexact as LK
    legacy_ok = True
    for idx in range(N):
        for comp in range(4):
            mine = SQ[idx][comp].coeffs()
            theirs = LK.SQ[idx][comp].p
            th = [fmpq(theirs[z]) for z in range(DEG)]
            if mine != th:
                legacy_ok = False
    print("coordinates identical to legacy kexact.py (independent transcription):", legacy_ok)
except Exception as ex:
    print("legacy import failed:", ex)

ok = walls_match and pairs_match and not bad and not wall_bad and len(wall_zeros) == 29 and len(pairs) == 22 and legacy_ok is not False
out = dict(
    description="Exact contact inventory of E1 (K = Q[t]/(P_t)). Zero = exactly zero in K; bounds certified by arb on rational isolating intervals of t0.",
    wall_zeros=wall_zeros, n_wall_zeros=len(wall_zeros),
    min_positive_wall_margin_lower=dstr(wall_min_pos[0]), min_positive_wall_margin_at=wall_min_pos[1],
    contact_pairs=pairs, n_contact_pairs=len(pairs), n_selections=nbr,
    inactive_pairs=[dict(pair=d["pair"], gap_lower=dstr(d["gap_lower"]), gap_float=float(d["gap_lower"])) for d in noncontact],
    reconcile=dict(walls_match_float=walls_match, pairs_match_float=pairs_match, legacy_coordinates_identical=legacy_ok,
                   gap_comparison=gap_cmp),
    all_ok=ok)
json.dump(out, open("inventory.json", "w"), indent=1, default=str)
print("inventory.json written; ok =", ok, " time %.1fs" % (time.time() - t0_))
sys.exit(0 if ok else 1)
