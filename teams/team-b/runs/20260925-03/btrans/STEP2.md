# btrans step 2: long boundary edge bridged by an interior apex (author: btrans, unaudited)

Status: candidate proof ingredient, author proof only, NO independent audit yet.
Dependencies (not re-audited here, Team A scope): thm:transfer identity, prop:localq
(q(T) >= 1/2 for every packed centre triangle), lem:del (I >= 0). Uses the wall-frame
facts A1-A4 of DERIVATION.md.

## Setting and notation

n interior-disjoint closed unit squares Q_p (arbitrary orientations, contacts allowed)
in [0,L]^2, centres P non-collinear, K = conv P, C, F, f_p, b, E, I, B and the
triangulation T as in BOUNDARY_TRANSFER.tex (frozen 663c7194). For a boundary edge e,
T_e is its unique incident triangle and B_e = ((l_e^2-2)_+/4) cot alpha_e = p(T_e,e).

S := { boundary edges e : l_e > sqrt2 and both other edges of T_e have length <= sqrt2 }.
(Then sqrt2 < l_e <= 2 sqrt2; NO cap l_e < 2.)
S' subset S: edges whose apex q_e (vertex of T_e opposite e) is NOT in dK, with the
apexes q_e (e in S') pairwise distinct. For e in S': h_e = dist(q_e, line(e)) > 0;
phi_e = angle between the direction t_e of e and a frame vector u of Q_{q_e};
m_e := 1/max(|cos phi_e|, |sin phi_e|) in [1, sqrt2]  (actual apex orientation).

## Proposition S2-i (exact identity; all lengths)

For every e in S: E_{T_e} + B_e = Delta(T_e) - 1/2. Distinct e in S have distinct T_e.
Consequently 1/2 - Delta(T_e) <= -B_e, and (if l_e < 2) <= pen(c_e) of the penalty
proposition; and
  -E - B <= sum_{e in S} (1/2 - Delta(T_e)) - sum_{e not in S} B_e.

Proof. For the two other edges e' of T_e, (l_{e'}^2-2)_+ = 0, so p(T_e,e') = 0 and
q(T_e) = Delta(T_e) - p(T_e,e). Hence E_{T_e} + B_e = q(T_e) - 1/2 + p(T_e,e) =
Delta(T_e) - 1/2. If e != e' in S had T_e = T_{e'}, then e' is an "other edge" of T_e,
so l_{e'} <= sqrt2, contradicting e' in S. prop:localq gives q(T) - 1/2 >= 0 for every
T, so E >= sum_{e in S} E_{T_e}, and -E - B <= -sum_S (E_{T_e}+B_e) - sum_{not S} B_e.
Finally E_{T_e} >= 0 gives 1/2 - Delta(T_e) = -B_e - E_{T_e} <= -B_e <= pen(c_e). QED.
Meaning: the adverse term of such an edge is < 1/2 ("at most half a centre"), for every
edge length, including 2 <= l_e <= 2 sqrt2 where the penalty corollary is silent and B_e
alone is unbounded below (control C4: B_e = (d^2-1)/(4d) -> -infinity at c = 4).

## Proposition S2-ii (gap / apex orientation / wall loss)

With S' as above,
  n <= (L-1)^2 + 1 + sum_{p in P cap dK} min{1/2, f_p} - I - sum_{e not in S} B_e
       + sum_{e in S} (1/2 - Delta(T_e)) - sum_{e in S'} (1/2 - m_e h_e - f_{q_e})_+ .
Per edge e in S' the net adverse contribution is
  net_e = min{ 1/2 - Delta(T_e), f_{q_e} + h_e (m_e - l_e/2) }   (Delta(T_e) = l_e h_e/2).
In particular, if the consecutive hull-centre gap satisfies l_e >= 2 m_e, then
net_e <= f_{q_e}: the bridged gap costs at most the apex square's own wall loss.

Proof. (1) Half-square beyond the edge line. H_e := closed half-plane of line(e)
containing K; q = q_e lies in int K, at distance h_e from line(e). The line through q
parallel to e bisects Q_q (central symmetry, as in A2). The outer half equals
(Q_q \ H_e) union (Q_q cap strip), strip = region between the two parallel lines, width
h_e. A line z0 + s t_e meets Q_q = {z : |(z-q).u| <= 1/2, |(z-q).Ju| <= 1/2} in an
s-interval of length <= 1/|t_e.u| and <= 1/|t_e.Ju| (when nonzero), i.e. <= m_e, since
|t_e.u| = |cos phi_e|, |t_e.Ju| = |sin phi_e|. By Fubini, |Q_q cap strip| <= m_e h_e, so
|Q_q \ K| >= |Q_q \ H_e| >= 1/2 - m_e h_e and, as in A3,
|(Q_q \ K) cap C| >= (1/2 - m_e h_e - f_q)_+.
(2) Disjointness. The squares Q_{q_e} (e in S') and Q_p (p in dK) are pairwise distinct
squares (apexes interior, pairwise distinct), hence pairwise interior-disjoint; all the
sets (Q \ K) cap C lie in C \ K with null pairwise intersections. So
|C \ K| >= sum_{dK} (1/2 - f_p)_+ + sum_{S'} (1/2 - m_e h_e - f_{q_e})_+.
(3) Insert into |K| = (L-1)^2 - |C\K| (A1), the transfer identity, S2-i and
1/2 - (1/2 - f)_+ = min{1/2,f}. For net_e: x - (y)_+ = min{x, x - y}. QED.

## Exact controls (btrans_controls.py -> BTRANS_CONTROLS.json; axis squares, Fractions)

- C1 (L=5/2): centres (1/2,1/2),(2,3/2),(1,3/2). Boundary edge c=13/4 with obtuse
  opposite angle, cot=-1/2: B = -5/32 < 0 (the adverse term really occurs), E = 5/32,
  penalty inequality holds exactly, S2-i identity holds (Delta = 1/2, net 0).
- C2 (L=3): flush wall row (1/2,1/2),(5/2,1/2), top (3/2,5/2), interior apex
  (3/2,3/4). Delaunay-checked. Boundary edge c = 4 (outside the penalty corollary),
  B_e = -15/16, E_T = 11/16, S2-i identity exact; f_q = 1/4 = 1/2 - Delta: S2-ii is an
  equality for this edge (net 1/4, m=1, l=2=2m). Wall-frame RHS 103/14, S2-ii RHS 747/112.
  (Nonvacuous identity checks; n=4 is far below both, no exclusion claimed.)
- C3 (L=5): C2 translated by (1,1). Exact counterexample to the proposed inequality
  P*: "1/2 - Delta(T_e) <= min{1/2, f_{q_e}}" (apex wall loss alone pays the S-edge):
  here 1/2 - Delta = 1/4 > 0 = f_q. S2-ii still gives net 0 (the half-square beyond the
  edge lies in C \ K). So the correction is paid by wall loss OR by C\K area, jointly.
- C4: A=(0,0), M=(1,d), B=(2,0) are legal axis squares; B_e = (d^2-1)/(4d) exactly for
  d = 1/2, 1/10, 1/100, 1/1000: no finite penalty exists at c = 4.

## What is NOT covered (remaining boundary gap)

Boundary edges > sqrt2 whose incident triangle has a second edge > sqrt2 (S2-i/ii do not
apply; the signed B_e, and the long-edge terms inside I and E, remain); S-edges whose
apex is a boundary centre or is shared (only S2-i applies); and, above all, the term
sum_{p in dK} min{1/2, f_p}: for boundary squares flush against a wall it equals 1/2
each, so the wall-frame form, with or without S2, gives no loss for wall rows. No
uniform boundary sum is proposed or claimed; no n-bound, no scalar bound, no k=7 claim.
