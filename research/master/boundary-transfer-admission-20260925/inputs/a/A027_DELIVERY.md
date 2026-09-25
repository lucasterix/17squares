# A-20260925-027 delivery: BOUNDARY-TRANSFER (non-author analytic audit)

- Object: the NEW sections of `research/master/delaunay-transfer-20260925/BOUNDARY_TRANSFER.tex` at 9f56007 (RR-099). It is master-authored. Registry: master-proof-audit-pending.
- TRIANGLE-AREA is cited as admitted and was not re-audited.
- The wall-frame theorem and the boundary penalty are out of scope (Team B, B-013).
- Accepted interval: 23099/5000 < s_17 <= U.
- No lens ran the author's check_transfer.py as evidence. xfer-delaunay ran no computation.

| Stage | Path | Verdict |
|---|---|---|
| Lens 1: lem:clip and prop:localq | `xfer-clip/` | 4/4 PROVED (SOUND) |
| Lens 2: lem:del, empty circle to cot sign, pairing | `xfer-delaunay/` | 3/3 PROVED (SOUND) |
| Lens 3: thm:transfer identity, E/I/B, four-square control, relevance | `xfer-pairing/` | 3/4 SOUND; item 4 (relevance) REPAIRABLE, finding R1 |
| Resolver on R1 | `resolve/xfer-pairing-f0/` | repair, severity **cosmetic**; new claims (a)-(d) proved |
| Non-author adversary on the R1 repair | `resolve/xfer-pairing-f0-adversary/` | the repair survives (proof-step-valid); one wording fix A2 |

## Validity
- **Lens 1: lem:clip and prop:localq.**
  - cot = (b+c-a)/(4 Delta), so the factor four is correct. q = N/(16 Delta).
  - The three cases are exhaustive and every decomposition was verified coefficientwise and exactly.
  - Equality only at (1,1,2). Near-degenerate triangles give q >= 1/(4 Delta).
  - The threshold, long edges and obtuse angles (cot < 0 only increases q) are handled correctly.
  - The control with squared sides (1, 65/64, 65/64) gives q = 7/16. So the sqrt2 hypothesis is necessary, and the all-short case really needs TRIANGLE-AREA; its hypotheses match exactly.
- **Lens 2: lem:del and the cotangent sign.**
  - Paraboloid lifting keeps every centre as a vertex, and collinear hull points are vertices (b counts them).
  - Cocircular cells may be refined arbitrarily.
  - cot alpha + cot beta = sin(alpha+beta)/(sin alpha sin beta) >= 0, with weak equality exactly on the circle.
  - Convexity of the two-triangle union is never used (exact reflex example). The pairing coefficient is edge-intrinsic.
  - Editorial notes C1-C3 are given.
- **Lens 3: the identity.**
  - Euler f = 2n - b - 2, and the regrouping into E + I + B is exact.
  - The identity holds for ANY triangulation; Delaunay is needed only for I >= 0. On a non-Delaunay diagonal, I = -7/300.
  - **B has no fixed sign.** Exact actual packing: squares at (0,0), (2,0), (1,1/2), with B = -3/8.
  - The four-square control was verified fresh and exactly, without the author checker:
    - non-overlap, and containment in [0, 23/10]^2;
    - both diagonals > sqrt2;
    - the Delaunay triangulation {OPR, PDR} is unique;
    - triangle areas 99/200 and 33/40, hull area 33/25;
    - E = 1271/4125, I = 49/4125, B = 0, and the identity is exact.

## Relevance: finding R1, resolved and adversarially checked
- The manuscript's statement that eq:hullonly excludes "at most four boundary centres" at L <= V is **true but vacuous**:
  - **(a)** With short boundary edges, b <= 5 is impossible for 17 squares at EVERY L (fan bounds). The adversary shows this also holds unconditionally, via the Steiner formula.
  - **(b)** eq:hullonly together with |K| <= (L-1)^2 excludes **nothing** at L >= 23099/5000 beyond (a). The threshold 32 - 2(L-1)^2 lies in (5,6) at the accepted bound.
  - **(c)** With short boundary edges, b >= 9 (isoperimetry).
  - **(d)** The named "boundary population condition" (b <= 4 with short boundary edges) is impossible for 17 squares, so it fails for E1.
- Replacement relevance text for TeX lines 744-752: see `resolve/xfer-pairing-f0/REPORT.txt`, with the adversary's wording fix A2. Any gain needs an ingredient beyond eq:hullonly and |K| <= (L-1)^2, for example:
  - a stronger container-aware estimate for |K| + b/2 (the wall-frame bound, Team B);
  - or positive lower bounds on E or I.
  - In addition, control of B when a boundary edge exceeds sqrt2.

## Resources
- Workers: 04:06:56 to 04:15:27. Adversary: 04:16:36 to 04:19:00. All times UTC.
- About 12.5 min elapsed in total, and under 1 CPU-s by the workers.
- Spawner replay: 0.55 CPU-s.
- Caps: 40 min, 3 CPU-min, 2 processes. The timer was stopped early.
- All four checkers replay: ALL PASS.

## Relevance section
- **Validity stage:** independently audited author proof. All three lenses are SOUND. The only finding (R1, relevance wording) was resolved by repair and survived a non-author adversary. Master admission is pending.
- **Exact gain against ACCEPTED scopes:** zero. 23099/5000 < s_17 <= U is unchanged. There is no k=7 or class claim, and E1 is untouched.
- **Which old premise is removed:** M1, the all-short triangulation. Interior edges may now be arbitrarily long. With short consecutive boundary edges, n <= |K| + b/2 + 1 holds unconditionally.
- **Which boundary problem survives:**
  - long boundary edges, with the signed B, which can be negative;
  - the boundary population, since b/2 against (L-1)^2 gives no exclusion at L >= 23099/5000;
  - the container-aware strengthening (the wall-frame bound and penalty, Team B's B-013).
- **Proposed decision:** admit BOUNDARY-TRANSFER as a partial geometric ingredient, with:
  - the replacement relevance text (R1 repair plus A2);
  - the editorial notes C1-C3 and the optional clip notes;
  - a zero-scalar-gain record.
  No automatic follow-up research assignment.
