# cost-pcap: materialized result (spawner)

The harness refused the worker's REPORT.md write. The worker's REPORT.txt is primary. This file is the spawner's verbatim materialization of the structured output (workflow wf_7c3b042b-06c).

## Summary

Lens 2 non-author audit of PARALLEL-CAP (thm:parallelcap) and its consumer proposition, pinned at commit 8e161af. I derived the argument independently first and ran no computation. Start 05:33:18 UTC, end 05:37:09 UTC. I did not open REPLAY.json or the master's checker.

Dependencies and their registry status at 8e161af:
- BOUNDARY-APEX: accepted-master-audited.
- BOUNDARY-TRANSFER: accepted-master-audited.
- ALIGNMENT-RIGIDITY: accepted-master-audited. It carries lem:capangle; only that lemma's metric first sentence is used, and I re-derived it.

The derivation, all exact:
- **(A) Obtuse apex.** Take squared sides a, b in [1,2] and c > 2. If the apex were nonobtuse, H(a,b,c) >= H(a,b,2) >= 4, so the area would be at least 1/2. So the apex is obtuse and the foot of the perpendicular lies in the open segment pr.
- **(B) Bracketing.** 2Q = Q - Q is the exact non-overlap body. The foot has |F| = h < 1, so it lies inside the open unit disk, which lies inside int(2Q). Hence the chord of 2Q is contained in [p,r], giving l >= 2w(h/2) and Delta >= h w(h/2).
- **(C) Chord length.** On [0,a], w = min{1/c, (a-t)/(cs)}. It is continuous and concave at the kink.
- **(D) h < a.** Both branches of the argument hold: h/c >= 1/2 in one, and (h-s)(c-h) >= 0 in the other.
- **(E) Cap area.** Midpoint concavity gives int_0^h w <= h w(h/2) <= Delta, and A_o = 1/2 - int_0^h w.

Exact checks:
- **Sharpness.** The family (1,-v), (-v,1) gives Delta + A_o = 1/2 exactly, with l < 2m.
- **Four-square control.** Delta = 3/8, A_o = 1/8, f_O = 0. The old per-edge value 1/8 drops to at most 0. This control is itself the equality case v = 1/2. It is a local control only: edge PD also qualifies for the same apex O, and only one edge may use O's credit.

No objection is raised. There is one editorial note: the proof cites lem:capangle, which is stated for boundary caps, but uses only its metric part. The citation should say so.

## Verdicts

### 1. Bracketing (p,r bracket the entire section of 2Q; open-unit-disk claim; 2Q the right object): **SOUND**

PROVED. 2Q = Q - Q = [-1,1]^2 is the exact non-overlap body for parallel translates, with contacts allowed. 2Q contains the open unit disk; Q itself does not, but the text refers to 2Q. The foot F has |F| = h < 1, so F lies in int(2Q). The open chord of the line with 2Q is an interval that contains F and excludes p and r, and F lies strictly between p and r. So the chord is contained in [p,r], and l >= 2w(h/2). This step needs only h < 1.

Repair or gap: None.

### 2. Obtuse apex / perpendicular foot and the h >= support contradiction: **SOUND**

PROVED. I re-derived the metric part of lem:capangle: with a, b in [1,2] and c > 2, a nonobtuse apex gives 16 Delta^2 >= H(a,b,2) = 4(a+b) - 4 - (a-b)^2 >= 4. So the apex is strictly obtuse and the foot lies in the open segment. The case h >= a is contradicted in both branches: if h <= c-s then Delta >= h/c >= 1/2; otherwise s > 0 and h(c+s-h) - cs = (h-s)(c-h) >= 0, using h >= a >= s and c >= 1/sqrt2 > h.

Repair or gap: Editorial only: cite the metric part of lem:capangle (ALIGNMENT-RIGIDITY, accepted-master-audited), since the lemma is stated for boundary caps.

### 3. Section function w(t), concavity on [0,a] including the kink, deficit-to-area conversion, sharpness: **SOUND**

PROVED. On [0,a], w = min{1/c, (a-t)/(cs)}. It is continuous at t = (c-s)/2 and, as a minimum of affine functions, concave. The case s = 0 is covered. Midpoint pairing integrated over [0,h] gives int_0^h w <= h w(h/2) <= Delta, and central symmetry gives A_o = 1/2 - int_0^h w. Sharpness family p = (1,-v), r = (-v,1): the squares pack, Delta = (1-v^2)/2, A_o = v^2/2, the sum is exactly 1/2, and l = sqrt2(1+v) < 2m = 2sqrt2.

Repair or gap: None.

### 4. Actual cap area A_o versus the former strip bound 1/2 - mh (never worse; replacement, not addition): **SOUND**

PROVED. max w = 1/c = m, so A_o >= (1/2 - mh)_+ and hence (A_o - f_o)_+ >= (1/2 - mh - f_o)_+. The charged set is the same: Q_o beyond the supporting line pr, which lies in Q_o minus K. So the new estimate replaces the old lower bound for the same apex and is not a second charge.

Repair or gap: None.

### 5. Consumer proposition (disjoint charges, wall subtraction, no overlap with boundary squares, no repeated E_T, contribution <= f_o without long-edge condition, parallel hypothesis placement): **SOUND**

PROVED. Charges from distinct interior apices lie in distinct packed squares. They are disjoint from the charges of boundary-centred squares up to measure zero, and all lie in C minus K. Wall subtraction: |R cap C| >= A_o - f_o and >= 0. The admitted regrouping E_{T_e} + B_e = Delta - 1/2 is untouched, so only E_rem remains available. The contribution is 1/2 - Delta - (A_o - f_o)_+ <= 1/2 - Delta - A_o + f_o <= f_o. The only edge conditions used are those already in S: l > sqrt2, both other edges <= sqrt2, and Delta < 1/2 (the case Delta >= 1/2 is trivial). Neither l >= 2m nor l < 2sqrt2 is used. Parallelism is used exactly once, to identify the (o,p) and (o,r) non-overlap bodies with int(2Q); the pair (p,r) is never used. The four-square control, 1/8 down to 0, checks exactly.

Repair or gap: Outside the stated scope: mixed frames (Step B fails because the difference bodies are octagons; see lens 3), boundary apices, several caps sharing one interior apex, a lower bound for E_rem, and global allocation.

## Overall

SOUND. Both PARALLEL-CAP and its consumer proposition are PROVED as stated, with one editorial citation note (use the metric part of lem:capangle). No counterexample exists within the stated hypotheses, and none was found. Validity stage: independently audited candidate (Team A lens 2); master acceptance is pending.

Exact gain against the ACCEPTED scope of BOUNDARY-APEX (accepted-master-audited):
- A parallel deficient cap with a distinct interior apex now contributes at most f_o for every long edge l in (sqrt2, 2sqrt2). Previously this needed l >= 2m.
- The local gain is up to 1/2 - Delta per cap; it is exactly 1/8 in the four-square control.
- There is no scalar gain. The accepted interval stays 23099/5000 < s_17 <= U. E1 is untouched, since this is a local inequality and excludes nothing.
- Named consumer: thm:apex, with E_rem retained.

Remaining gap: mixed frames, boundary apices, shared apices, a lower bound for E_rem, and global allocation.

Proposed decision: ADMIT in the stated scope as a proof_ingredient. Do not extend it to mixed frames.

Full report text (REPORT.txt; the .md write was refused):
[1] Bracketing: 2Q = Q - Q is the exact non-overlap body. The foot has |F| = h < 1, so F lies in int(2Q), and the chord of 2Q is contained in [p,r]. This gives l >= 2w(h/2) and Delta >= h w(h/2).
[2] Obtuse apex: if the apex were nonobtuse, H(a,b,c) >= H(a,b,2) = 4(a+b) - 4 - (a-b)^2 >= 4, so Delta >= 1/2, a contradiction. Hence the foot lies in the open segment. The case h >= a is contradicted in both branches, using (h-s)(c-h) >= 0.
[3] Chord length: w = min{1/c, (a-t)/(cs)} is concave on [0,a]. Midpoint pairing gives int_0^h w <= h w(h/2) <= Delta, and A_o = 1/2 - int_0^h w. The family (1,-v), (-v,1) attains equality.
[4] Comparison with the old bound: A_o >= (1/2 - mh)_+, because max w = m. The new estimate replaces the old lower bound on the same set.
[5] Consumer: the charges are disjoint, wall subtraction gives (A_o - f_o)_+, E_{T_e} is not reused, and the contribution is at most f_o. Parallelism is used only in the bracketing step.
Four-square control: Delta = 3/8, A_o = 1/8, f_O = 0. The old value 1/8 drops to at most 0. This is also the equality case v = 1/2.

## Files written

- cost-pcap/REPORT.txt
