# A-20260925-025 delivery: WALL-SHADOW and WALL-SHADOW-462-CEILING (non-author audit)

- Object: `research/master/collective-charge-20260925/` at 0f87e23 (RR-092). It is master-authored. Registry status: both claims are master-proof-audit-pending.
- Accepted interval: 23099/5000 < s_17 <= U (EXT46198).

| Lens | Path | Verdict |
|---|---|---|
| 1: continuum low-chord lemma and its use | `shadow-chord/` | 3/3 PROVED (SOUND) |
| 2: disjointness, ties, D4 and counting, rectangle formulation, controls, shadow-in-E | `shadow-disjoint/` | 6/6 PROVED (SOUND) |

**Lens 1 (Lemma lem:chord and its use):**
- lem:chord holds for EVERY orientation, including t = As, s = c, s = 0, the reflected frame (the conclusion is reflection-invariant), vertices and b = 0 / y = b / y = h.
- An exact spot check found 0 violations in 32796 checks.
- The lemma is used in the correct direction (two-sided window).
- The augmentation step is proved: the other square need not touch the wall, and eta > 0 is not needed for disjointness.

**Lens 2 (rest of the scheme):**
- Shadow against parent and against other cores: proved, conditional on lem:chord, which lens 1 proved.
- Shadow against shadow: disjoint. Nearest-wall ties are exactly the diagonals and are omitted. D4 equivariance and counting are unchanged.
- Capture region: an intersection of two rectangles, i.e. a closed rectangle, for a FIXED orientation.
- Positive control recomputed fresh: C(S) = 1, while every contained core has charge 0.
- 462-CEILING: shadow-in-E is proved ANALYTICALLY for all h <= A/2, eta > 0 and cores K in int P.
  - The left and top test lines miss P.
  - The bottom and right shadows lie in E = [l, L] x [0, t].
  - E is exactly the extended rectangle from the earlier Team A resolver (`runs/20260925-08/resolve/scope-audit-item2`, charge 589901223, reused).
  - M - 17*C(E) = 6970106565 > 0.

**No objection, so no resolver was needed.** Cross-coverage: lens 1 asked for an attack on prop:stop, D4 with ties and semicontinuity; lens 2 proved these. Lens 2 asked for an attack on lem:chord; lens 1 proved it.

**Cosmetic notes for the TeX:**
- (i) State "fixed orientation" in the rectangle formulation.
- (ii) S_i need not be closed in site space; the counting does not need this.
- (iii) Justify the reflection step by the invariance of the conclusion.
- (iv) eta > 0 is not needed for disjointness, but strictness is harmless.

**Resources:**
- Workers: 02:34:38 to 02:37:42 UTC, about 0.73 CPU-s.
- Spawner replay of both checkers: about 0.75 CPU-s.
- Total: under 5 minutes elapsed and under 2 CPU-s, against caps of 20 min and 2 CPU-min.
- No sweep and no 4.62 work.

## Relevance
- **Validity stage:** independently audited candidate. Both lenses are SOUND. Master admission is pending.
- **Exact gain against ACCEPTED scopes:** zero. 23099/5000 < s_17 <= U is unchanged. WALL-SHADOW is a charging tool; it excludes no packing, and E1 is untouched.
- **Remaining gap:**
  - An application requires changed weights or relative sites, or genuine additional collective geometry, plus a certified sweep. For the frozen 4.62 witness this is blocked by the proven shadow-in-E inclusion.
  - The rectangle formulation covers only fixed orientations.
- **Proposed decision:**
  - Admit WALL-SHADOW and WALL-SHADOW-462-CEILING in the stated scope, with the cosmetic TeX notes.
  - Keep STOP on shadow sweeps and 4.62 campaigns until a named reopening input exists.
