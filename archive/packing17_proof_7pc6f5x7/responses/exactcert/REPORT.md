# EXACT CERTIFICATION OVER K = Q[t]/(P_t)
### of the contact structure, the equilibrium stress, and all 8192 branch cells of X_B

WORKDIR: `/Users/lucas/Documents/ChatGPT/maths/packing17_proof_7pc6f5x7/responses/exactcert`
Artefacts: `job1_contacts.json`, `job2_stress.json`, `job3_branch_classes.json`,
`job3_allbranches.json`, `job3_full8192.json`.
Code (scratchpad): `kcore.py`, `cfg.py`, `rowsK.py`, `klin.py`, `job1.py`, `job2.py`,
`job3.py`, `job3_full.py`, `verify2.py`, `test_kcore.py`, `checkgrads.py`, `branchcmp.py`.

---

## 0. The field and the sign oracle

P_t = t^18 + 8t^17 + 26t^16 + 44t^15 + 92t^14 + 236t^13 + 268t^12 + 60t^11 + 190t^10
      − 116t^9 − 360t^8 − 380t^7 − 20t^6 + 132t^5 + 68t^4 + 20t^3 − 7t^2 − 4t − 2 ,
t0 = 0.4683814595235319420370513482829751360657... the unique root in [3/8, 1/2].

**PROVED.** P_t is irreducible over Q (flint `fmpz_poly.factor`: one factor, multiplicity 1).
Hence K = Q(t0) has degree 18 and, for N ∈ Q[t] with deg N < 18, **N(t0) = 0 ⟺ N = 0**.
This is what makes every "is this quantity exactly zero?" question decidable by inspecting
canonical representatives, and it guarantees the sign oracle terminates.

**Sign oracle (SOUND).** Two rigorous, independent implementations, cross-checked:
1. exact rational interval Horner on an exactly-bisected isolating interval (the method of
   `exactsign.py`), and
2. flint `arb` ball arithmetic on a ball enclosing that same rational interval.
Crucially the search loop **refines the isolating interval**, not only the precision —
raising precision alone cannot resolve a sign on a wide interval, which is exactly the trap
N(t) = (t − 2/5)(t − 49/100) (positive at 3/8 and at 1/2, negative at t0).

Adversarial tests (`test_kcore.py`, all PASS):
the documented counterexample resolves to −1 by both routes; the naive endpoint test is
confirmed to give the wrong answer on it; sign(t)=+1, sign(t−1)=−1, sign(0)=0;
arb and pure-exact agree on 200 random elements of K; **sign is multiplicative** on 80
random pairs (a structural property the implementation must satisfy);
`kmul(a, kinv(a)) = 1` on 50 randoms; P·q reduces to 0 with sign 0.

## 0b. The configuration is certified, not assumed

- Two **independent exact builds** of X_B — the team's pure-Python Fraction construction in
  `root_stress_exact.py`, and a fresh flint `fmpq_poly` construction — agree on all 17
  centres, all 17 (cos, sin) pairs and on L, as elements of K.
- cos²+sin² = 1 **exactly in K** for all 17 squares.
- Both reproduce every 60-digit decimal in `candidate_data.json`: max deviation 4.9e−60
  (t0 itself to 1.4e−61), checked by rigorous ball enclosure.
- L = 4.67553009360455095163411127048314664876714386... = −(t+1)(t+5)/(t²−2t−1) in K.

## 0c. The gradients are certified

`rowsK.py` re-derives every constraint gradient independently. Checks (`checkgrads.py`, PASS):
- identical to `root_stress_exact.py`'s Fraction construction on **all 276** vanishing atoms
  (same set of atoms, same gradient entries in K);
- matching **120-digit central finite differences** of the atoms to 7.2e−81 on a random
  sample of 40 rows — this is what validates the dθ entries, the only nonlinear dependence;
- every vanishing atom has a nonzero gradient.

---

## JOB 1 — CONTACT STRUCTURE: **CERTIFIED EXACTLY. EVERY CLAIMED NUMBER CONFIRMED.**

γ(i,j) := max over the 8 edge-lines (o ∈ {i,j}, m ∈ {0,1,2,3}) of min over the 4 vertices of
the other square of  n_{o,m}·(P − a_o) − 1/2 .  All 32 quantities per pair are elements of K;
max and min are taken with the sound sign oracle, ties detected exactly.

| claim | status |
|---|---|
| all 272 wall atoms ≥ 0, exactly **29** vanish | **PROVED** |
| exactly **22** pairs have γ = 0 | **PROVED** |
| the other **114** have γ > 0 | **PROVED** |
| **no** pair has γ < 0 (the packing is genuinely admissible) | **PROVED** |
| minimum positive γ = **0.0231613031297126823735875343857** | **PROVED**, attained **uniquely** at pair (4,5) |
| tight separating-branch counts: **11 pairs with 1, 9 with 2, 2 with 4** | **PROVED** |
| the two 4-branch pairs are **(6,9) and (12,16)** | **PROVED** |

The 22 contacts are
(0,5) (0,8) (0,10) (0,14) (1,7) (2,6) (2,9) (3,6) (3,8) (3,13) (3,15) (4,8) (4,16) (5,16)
(6,9) (7,8) (7,10) (7,15) (11,12) (11,16) (12,13) (12,16).

Tight separating edge-lines and the vertex atoms that vanish on them (all exact):

```
(0,5)  2: (o=0,m=3) sq5 k=[0,1] ; (o=5,m=1) sq0 k=[2,3]
(0,8)  2: (o=0,m=2) sq8 k=[0,3] ; (o=8,m=0) sq0 k=[1,2]
(0,10) 1: (o=0,m=1) sq10 k=[3]
(0,14) 1: (o=0,m=0) sq14 k=[2]
(1,7)  1: (o=7,m=1) sq1 k=[3]
(2,6)  2: (o=2,m=1) sq6 k=[2,3] ; (o=6,m=3) sq2 k=[0,1]
(2,9)  2: (o=2,m=0) sq9 k=[1,2] ; (o=9,m=2) sq2 k=[0,3]
(3,6)  1: (o=3,m=2) sq6 k=[0]
(3,8)  2: (o=3,m=0) sq8 k=[1,2] ; (o=8,m=2) sq3 k=[0,3]
(3,13) 2: (o=3,m=3) sq13 k=[0,1] ; (o=13,m=1) sq3 k=[2,3]
(3,15) 1: (o=3,m=1) sq15 k=[3]
(4,8)  2: (o=4,m=1) sq8 k=[2,3] ; (o=8,m=3) sq4 k=[0,1]
(4,16) 1: (o=4,m=3) sq16 k=[1]
(5,16) 1: (o=16,m=1) sq5 k=[2]
(6,9)  4: (o=6,m=0) sq9 k=[1,2] ; (o=6,m=3) sq9 k=[0,1] ;
          (o=9,m=1) sq6 k=[2,3] ; (o=9,m=2) sq6 k=[0,3]
(7,8)  1: (o=8,m=1) sq7 k=[3]
(7,10) 1: (o=7,m=0) sq10 k=[2]
(7,15) 1: (o=7,m=2) sq15 k=[0]
(11,12) 2: (o=11,m=2) sq12 k=[0,3] ; (o=12,m=0) sq11 k=[1,2]
(11,16) 2: (o=11,m=1) sq16 k=[2,3] ; (o=16,m=3) sq11 k=[0,1]
(12,13) 1: (o=13,m=3) sq12 k=[1]
(12,16) 4: (o=12,m=0) sq16 k=[1,2] ; (o=12,m=1) sq16 k=[2,3] ;
           (o=16,m=2) sq12 k=[0,3] ; (o=16,m=3) sq12 k=[0,1]
```

Also certified exactly:
- 247 of the 276 "active" rows are pair atoms; **155** of them lie on **non-separating**
  edge-lines and are therefore not packing constraints at all. This reproduces
  `gaps.json`'s floating-point classification **exactly** (155 = 155, same rows).
- the remaining 92 vanish on tight separating lines; 63 of those belong to genuine contacts,
  the other 29 belong to pairs that have a tight branch but **positive** true gap and so
  impose nothing locally.
- default selection = 29 walls + 33 vertex rows = **62** genuine packing constraints.
- **Local covering lemma (now exact):** for every contact pair the non-tight branches have
  min < 0 *strictly*, and every positive-gap pair has a branch with min = γ > 0 *strictly*.
  Hence in a neighbourhood of X_B every admissible configuration satisfies, for each of the
  22 contacts, at least one of its tight separating edge-lines, and positive-gap pairs stay
  separated automatically. This is the statement that makes the branch-cell decomposition
  below a genuine cover of the local feasible set, and it rests on nothing floating-point.

## JOB 2 — EQUILIBRIUM STRESS: **CERTIFIED EXACTLY. EVERY CLAIMED NUMBER CONFIRMED.**

On the default selection of 62 genuine packing constraints (29 walls + one tight separating
edge-line per contact):

- the exact solve over K on the 43-element support is **unique** (43 pivots, 0 free columns);
- **∑_k λ_k ∇g_k = e_L holds EXACTLY in K^52** — all 52 coordinates are the zero element of K;
- **43 multipliers strictly positive, 19 exactly zero, none negative** (sound sign test);
- **∑ λ_k = 5.23636550762205150560780430147...**
- **least positive λ = 0.00498447765528865412387159701726...**

Both quantities are recorded as exact elements of K (18 rational coordinates each) in
`job2_stress.json`, together with all 62 multipliers.

**Independently re-verified** (`verify2.py`) on a completely disjoint arithmetic stack —
pure-Python `Fraction` K-arithmetic from `root_stress_exact.py`, its own gradient rows, and
`exactsign.RootSigner` directly, with **no flint anywhere** — reproducing 43 positive /
19 zero / 0 negative, the exact identity, and both decimals to all printed digits.

## JOB 3 — ALL BRANCH SELECTIONS

The 22 contacts give 2^9 · 4^2 = **8192** branch selections. Comparing the vanishing-row sets
exactly in K shows that the two tight edge-lines of (2,6), (2,9), (11,12) and (11,16) produce
**literally identical** gradient rows, so the 8192 raw cells collapse to **512 distinct
constraint sets**; all 512 were certified. To remove any reliance on that collapse argument,
**all 8192 raw selections were then enumerated and certified directly.**

For each selection the floating-point LP only *proposes* a support; the verdict is the exact
one: solve over K on that support, then check ∑ λ_k ∇g_k = e_L exactly in K^52 and every
sign with the sound oracle. A proposal that fails any exact check is discarded and another
is tried; nothing floating-point enters the conclusion.

Hostile tests of the certifier (all PASS, `job3_full.py`):
perturbing one multiplier by 1e−30 breaks the exact identity; removing the 29 wall rows makes
certification fail; e_x is *not* a nonnegative combination of the 43 columns; a random
rational target is not; the identity checker rejects a target perturbed by 1e−40; a
3-column support is rejected.

