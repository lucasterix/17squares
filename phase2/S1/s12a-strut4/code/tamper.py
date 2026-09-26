"""p2-s12a-strut4: build tampered certificates for the negative controls (both checkers must exit 1 on each).
 TA: leaf containing E1 (Q = square 4, core offsets 0) with code 3 -> code 12 (claims Q certainly overlaps square 5)
 TB: same leaf -> code 2 (claims h >= 3/2 on it)
 TC: that leaf deleted (gap in the tiling)
 TD: stored delta 0.02 -> 0.03 (certificate for the smaller domain presented for D03; checked as D03)
 TE: stored umin -0.16 -> -0.18 (presented for the weaker hypothesis; checked as D02u18)
 TF: enclosure-tampered Layer-1 search (rotation terms r_th*D and the sqrt2/2 Lipschitz terms dropped), delta 0.02
Status: controls only."""
import sys, json
import numpy as np
sys.dont_write_bytecode = True
import search as S

Z = dict(np.load("../cert/cert_D02.npz"))
rlo, rhi = S.root(0.02, 0.09, 1.665)
p = np.r_[np.zeros(6), S.E1[4]]
pi = (p - rlo) / (rhi - rlo) * (1 << S.KMAX)
A, B, C = Z["a"], Z["b"], Z["code"]
inside = np.all((A <= pi) & (pi <= B), axis=1)
cand = np.where(inside & (C == 3))[0]
print("leaves containing E1:", int(inside.sum()), "with code 3:", len(cand))
i = int(cand[0])
for tag, fn in (("TA", lambda z: z["code"].__setitem__(i, 12)), ("TB", lambda z: z["code"].__setitem__(i, 2))):
    z = {k: v.copy() for k, v in Z.items()}; fn(z)
    np.savez_compressed(f"../cert/tamper_{tag}.npz", **z)
z = {k: v.copy() for k, v in Z.items()}
keep = np.ones(len(C), bool); keep[i] = False
z["a"], z["b"], z["code"] = A[keep], B[keep], C[keep]
np.savez_compressed("../cert/tamper_TC.npz", **z)
z = {k: v.copy() for k, v in Z.items()}; z["delta"] = np.array(0.03); np.savez_compressed("../cert/tamper_TD.npz", **z)
z = {k: v.copy() for k, v in Z.items()}; z["umin"] = np.array(-0.18); np.savez_compressed("../cert/tamper_TE.npz", **z)


def G_bad(co, ro, cq, rq, m):
    th = co[:, 2]
    c, s = np.cos(th), np.sin(th)
    nx = c * S.N0[m, 0] - s * S.N0[m, 1]
    ny = s * S.N0[m, 0] + c * S.N0[m, 1]
    dx = cq[:, 0] - co[:, 0]; dy = cq[:, 1] - co[:, 1]
    rx = rq[:, 0] + ro[:, 0]; ry = rq[:, 1] + ro[:, 1]
    return nx * dx + ny * dy + np.abs(nx) * rx + np.abs(ny) * ry - 0.5 - S.w_of(cq[:, 2] - co[:, 2])


S.G_up = G_bad
res, nodes, nl, q = S.run(0.02, -0.16, 3000000, th=(0.09, 1.665))
a, b, c = res
np.savez_compressed("../cert/tamper_TF.npz", a=a, b=b, code=c, delta=0.02, umin=-0.16, kmax=S.KMAX, thlo=0.09, thhi=1.665)
u, cnt = np.unique(c, return_counts=True)
print(json.dumps({"tampered_leaf": i, "TF_leaves": int(len(c)), "TF_codes": {int(k): int(v) for k, v in zip(u, cnt)}}))
