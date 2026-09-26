"""p2-s12c-slide4: tampered certificates for the negative controls (each must be REJECTED by both checkers).
TA: SA, one code-40 leaf relabelled code 1 (false 'u13 >= c13' claim)
TB: SA, one leaf deleted (tiling gap)
TC: SA, one code-33 leaf relabelled code 32 (false floor claim)
TD: SB, one code-31 leaf relabelled code 1 (false 'u4 >= umin and window' claim)
TE: SB, one leaf's X-box widened by one unit in x (overlap with its neighbour / leaves outside the tiling)
TF: SB, one root (and all its leaves) removed (a bin that is not certainly good is no longer covered)
TG: S0, one code-3 leaf relabelled 10 (false overlap-with-6 claim)
"""
import sys, numpy as np
sys.dont_write_bytecode = True


def save(path, Z, **ch):
    d = {k: Z[k] for k in Z.files}
    d.update(ch)
    np.savez_compressed(path, **d)


def pick(C, code, seed):
    idx = np.nonzero(C == code)[0]
    return int(np.random.default_rng(seed).choice(idx))


A = np.load("cert/SA_d03_c14.npz"); B = np.load("cert/SB_d03_u16_c14_w.npz"); S = np.load("cert/S0_d03.npz")
L, C = A["leaves"], A["codes"].copy()
i = pick(C, 40, 1); C2 = C.copy(); C2[i] = 1
save("cert/tamper_TA.npz", A, codes=C2); print("TA leaf", i)
i = pick(C, 33, 2); keep = np.ones(len(L), bool); keep[i] = False
save("cert/tamper_TB.npz", A, leaves=L[keep], codes=C[keep]); print("TB leaf", i)
i = pick(C, 33, 3); C2 = C.copy(); C2[i] = 32
save("cert/tamper_TC.npz", A, codes=C2); print("TC leaf", i)
L, C = B["leaves"], B["codes"]
i = pick(C, 31, 4); C2 = C.copy(); C2[i] = 1
save("cert/tamper_TD.npz", B, codes=C2); print("TD leaf", i)
i = pick(C, 40, 5); L2 = L.copy(); L2[i, 2] += 1
save("cert/tamper_TE.npz", B, leaves=L2); print("TE leaf", i)
R = B["roots"]; k = 7
keep = L[:, 0] != k
L3 = L[keep].copy(); L3[L3[:, 0] > k, 0] -= 1
R3 = np.delete(R, k, 0)
save("cert/tamper_TF.npz", B, leaves=L3, codes=C[keep], roots=R3); print("TF root", k)
L, C = S["leaves"], S["codes"]
i = pick(C, 3, 6); C2 = C.copy(); C2[i] = 10
save("cert/tamper_TG.npz", S, codes=C2); print("TG leaf", i)
