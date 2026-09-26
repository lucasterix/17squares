"""p2-s12b-types: machine-readable description of the completed branch set (item (b)) for S1.3.
Row values at E1 are certified with mpmath.iv (satB loader).  Output: data/branch_completion.json."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import satB as B
from mpmath import iv
Z = [iv.mpf(0)] * 3
ALTS = [((3, 6), "pair:3:2:6:0", (6, 0, 3)), ((3, 15), "pair:3:1:15:3", (15, 0, 3)), ((7, 8), "pair:8:1:7:3", (7, 3, 8))]
NORM = {0: "u_o", 1: "v_o", 2: "-u_o", 3: "-v_o"}
out = dict(
    statement=("Theorem (branch completion; BEWIESEN given the core SAT validity at r=3/100, VERIFIZIERT-EXAKT): every packing "
               "whose 13 core squares are within chart distance 3/100 of E1 (identity labelling after normalisation) satisfies the "
               "pair rows of some branch (b, A): b one of the 128 raw branches of chart B', A a subset of {(3,6),(3,15),(7,8)}; "
               "for p in A the tight row of p is replaced by the four vertex rows of its alternative line."),
    row_convention="pair:o:m:q:k = n_{o,m} . (P_{q,k} - a_o) - 1/2 >= 0, n_{o,0}=u_o, n_{o,1}=v_o, n_{o,2}=-u_o, n_{o,3}=-v_o; "
                   "P_{q,k} = a_q + (eps1 u_q + eps2 v_q)/2, (eps1,eps2) = (+,+),(-,+),(-,-),(+,-) for k=0..3 (local_e1_v2.tex Sec. 2)",
    hessian_bound=("nonzero second derivatives of pair:o:m:q:k: d2/dth_o^2 = -n.(P_{q,k}-a_o) (|.| <= |P_{q,k}-a_o|), "
                   "d2/dth_q^2 = -n.(P_{q,k}-a_q) (|.| <= sqrt2/2), d2/dth_o dth_q = n.(P_{q,k}-a_q) (|.| <= sqrt2/2), "
                   "d2/dth_o dx_q = (Jn)_x, d2/dth_o dy_q = (Jn)_y, d2/dth_o dx_o = -(Jn)_x, d2/dth_o dy_o = -(Jn)_y (|.| <= 1); "
                   "all others 0 (local_e1_v2.tex Lemma 9.1 proof)"),
    n_raw_branches=1024, pairs=[])
for (pair, tight, (o, m, q)) in ALTS:
    g = B.gvals(o, m, q, Z, Z)
    gt = B.gvals(*[int(v) for v in tight.split(":")[1:4]], Z, Z)
    kt = int(tight.split(":")[4])
    out["pairs"].append(dict(pair=list(pair), tight_row_removed=tight,
                             tight_row_value_E1=[float(gt[kt].a), float(gt[kt].b)],
                             alternative_line="%d:%d|%d" % (o, m, q), normal=NORM[m].replace("o", str(o)),
                             rows_added=["pair:%d:%d:%d:%d" % (o, m, q, k) for k in range(4)],
                             rows_added_value_E1=[[float(v.a), float(v.b)] for v in g]))
json.dump(out, open(os.path.join(HERE, "..", "data", "branch_completion.json"), "w"), indent=1)
print(json.dumps(out["pairs"], indent=0)[:1500])
