# A-20260925-028 delivery: ALIGNMENT-RIGIDITY (non-author analytic audit), plus the optional explicit estimate

- Object: `research/master/boundary-transfer-admission-20260925/ALIGNMENT_SECTION.tex` (= ALIGNMENT_RIGIDITY.tex from line 862) at 2a892cb (RR-103). It is master-authored. Registry: master-proof-audit-pending.
- The base up to line ~861 is admitted and was not re-audited.
- Accepted interval: 23099/5000 < s_17 <= U.
- No lens opened check_alignment.py or ALIGNMENT_CHECKS.json before its own analysis.

| Stage | Path | Verdict |
|---|---|---|
| Lens 1a: equality geometry (first reader) | `rig-eq-geom/` | SOUND: Phase A derived independently; lem:unitdistance, lem:unittriangle and the thm:rigidity exhaustion and converse all PROVED; no continuity misuse |
| Lens 1b: lem:closedbranches (D <= 1) | `rig-eq-branches/` | 5/5 SOUND |
| Lens 2: thm:alignment, thm:uniform | `rig-compact/` | 4/4 SOUND; editorial O-1 and O-2 |
| Lens 3: cap lemma, n >= 5, b <= 14, six-square control, no double charging | `rig-cap/` | 5/5 SOUND |
| Adversary on the lens conclusions | `adversary-core/` | 5/5 survive; one numeric slip in the O-1 example |
| Optional: explicit estimate | `eta-estimate/` | ETA-A1/A2/A3/B PROVED on the clipped subdomain |
| Adversary on the estimate | `resolve/eta-estimate-adversary/` | proof-step-valid (cosmetic) |

## Validity: the required verdicts
1. **Equality classification** (q(T) = 1/2 iff common frame and (0,0), (1,0), (u,1) with 0 <= u <= 1).
   - The first reader, working from the admitted base BEFORE the new proof, closes these cases: c >= 2 gives (1,1,2) and u in {0,1}; b >= 5/4 gives (1, 5/4, 5/4) and u = 1/2; yz = 0 gives a unit edge and sliding u. The first reader could NOT close y, z > 0 at D = 1; lem:closedbranches does exactly that.
   - lem:unitdistance: SAT with distance 1 gives d = 0, so face-to-face contact.
   - lem:unittriangle: a tilted third square has a unique lowest vertex strictly inside the domino union K, including u = 0, u = 1 and theta = pi/4. A vertex exactly on x = 1/2 is harmless.
   - lem:closedbranches: all eight branches close STRICTLY with D <= 1 on 0 < y, z < 1/2, and no branch took its strictness from D < 1. At the endpoint y = 21/50, f = 0 the identity degenerates to 0; it is closed by c_q < 1 with exact slack 2a^2(x-z)/(1+a^2) > 0, since x - z > 1/2 and a = -q > 0.
   - The equality family (1, y, 0, 1, 0, 0) lies on the excluded face z = 0, where thm:rigidity handles it.
   - No equality is inferred by continuity (verified line by line).
   - Editorial N1: state the strict Heron monotonicity (derivatives >= 1/2 and >= 2b).
2. **E = 0 propagation and eta(D, epsilon) > 0.**
   - The propagation is PROVED for a triangulation of conv P.
   - **O-1 (editorial, necessary):** without that scope there is an exact counterexample: two separated equality triangles with frames at arctan(3/4) have E = 0 but spread > 0. The fix: write "of conv P" and define "full centre triangulation" as the l.558-561 object.
   - Compactness: the packing constraint set is closed (a finite disjunction of weak SAT inequalities) and the orientation quotient is compact. Delta >= 1/4 on {q <= 1} (TRIANGLE-AREA or N >= 4/7/12), and q is continuous there (the (.)_+ kink is continuous). Spread >= epsilon is closed, and the path argument gives delta/(n-1).
   - **O-2 (editorial):** state non-collinearity. eta stays non-effective, as the manuscript correctly says.
3. **Cap lemma.**
   - Every deficient cap is strictly obtuse at the apex, since H(a,b,2) >= 4.
   - For n >= 5 every interior centre survives: degree 3 plus three caps would force n = 4, and collinear boundary centres are excluded by the convention.
   - b <= 14 at n = 17 and L <= V (perimeter < 15). This is not a claim about different frames.
4. **Six-square control, verified exactly with our own code:**
   - disjoint, inside [0,8]^2;
   - boundary cycle (0,1,3,5,4,2) with collinear centres;
   - strict in-circle tests;
   - exactly (2,1,3) and (2,3,4) are deficient;
   - G_rem has components {0,1,2} and {3,4,5};
   - E > 0 on all four triangles despite aligned frames.
   It is side 8 and six squares, not 17 or near U.
5. **No double charging:** each spent E_T appears exactly once, rigidity acts only on E_rem, and G_rem is not assumed connected. Wording clarification: the charged triangle is an unconsumed triangle incident to the path edge.

## Optional step: an explicit estimate (worker-proved and adversary-checked; not master-admitted)
On the clipped subdomain (some side >= sqrt2), with no diameter bound:
- **ETA-A1** (1 <= a <= b <= 2 <= c): q - 1/2 >= (3 sigma + t^2)/(8(10+t)), where sigma = a+b-2 and t = c-2.
- **ETA-A2** (a <= 2 <= b): q >= sqrt7/4. This is sharp at the packed axis-parallel triple (0,0), (1,0), (1/2, sqrt7/2).
- **ETA-A3** (a >= 2): q >= sqrt3/2.
- **ETA-B** (packed, spread >= eps, some side >= sqrt2): q - 1/2 >= 3(sqrt2-1) eps/(64 pi) >= eps/164. So on this subdomain, eta(D, eps) = eps/164 for every D.
- **Not covered:** the all-short subdomain, where the equality family lives. The global E >= eta stays non-effective there. Nothing here bears on s_17 near U.

## Resources
- Lenses: 04:45:31 to 04:50:41. Stage 2: 04:52:17 to 04:59:00. All times UTC.
- About 14 min in total, and under 1 CPU-s by the workers.
- Spawner replays: about 0.8 CPU-s.
- Shared cap: 45 min, 3 CPU-min, 2 processes. The timer was stopped early.
- Checker replays: check_closed ALL PASS; six_square_control PASS; check_eta PASS.

## Relevance
- **Validity stage:** independently audited author proof. Four lenses are SOUND, and a non-author adversary confirmed every load-bearing conclusion. Only editorial repairs remain: O-1 (necessary scope wording), O-2, N1, and the charged-triangle wording. Master admission is pending.
- **Exact gain against ACCEPTED scopes:** zero. 23099/5000 < s_17 <= U is unchanged. There is no k=7 or class claim, and E1 is untouched: it has E > 0 and nothing is excluded.
- **Remaining gap:**
  - an effective eta on the all-short subdomain (it needs a quantified eight-branch / closedbranches argument);
  - a proved lower bound on the orientation spread for L < U;
  - the signed B;
  - the connectivity of G_rem (Team B, B-014).
- **Proposed decision:** admit ALIGNMENT-RIGIDITY with the O-1 scope wording and the editorial notes. Record ETA-A1/A2/A3/B as a Team A worker-proved, adversary-checked candidate estimate for the clipped subdomain; the master decides. No automatic follow-up.
