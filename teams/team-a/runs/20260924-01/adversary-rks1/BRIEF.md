# Brief — adversary-rks1 (non-author adversary of TEAM-A-R02-C14RKS1)

Object (immutable, the commit that adds this brief): `teams/team-a/runs/20260924-01/c14-rev5-lemmas/`
(REPORT.txt, RESULT.md, INTEGRATION.txt, claim.json, `c14_rankcut_s1red.py`, the
checkers, `reduced_point/`, `demo_tiles/`, `obstruction/`). Master's lemmas:
`git show f2ed548:research/master/h16-c14-review-20260923/MASTER_LEMMAS.tex`.
You authored none of this. The worker's items 1-2 (master's rank cut, reduced
12:21 S1) are an audit of master; attack the worker's OWN new statements and code:
1. **Generalised reduced S1** (PROVED, per the worker): every sign-determined
   core pair reduces to the two options x{sx}{sy}, y{sy}{sx}; 72 cell pairs on
   the Fix boxes. Re-derive it. Are the signs truly determined on each box
   (strictness, boundary A = 0 or B = 0)? Is the adapter's per-node sign check
   sufficient?
2. **Rule 2 / triple cut** (PROVED): a triple is excluded if all three
   sub-pairs are excluded on [r, M]^2, and E'_3 = {at least two m_i <= r} is
   covered by the pair cut. Re-derive both, with exact cover checks.
3. **Obstruction** (COMPUTED_RIGOROUS, a relaxation statement): the exact
   R14X+ points for the cross pair (0101,0202). Replay them with your OWN
   evaluation of the rows (not the worker's checker). They are relaxation
   points, not packings. Can you realise one as an actual packing (a quick
   float attempt, as in c14-orbit20)?
4. **Integration module:** read the adapters line by line (sha256-pinned kernel
   loading, rk/rkclip leaf records, the 'ad' disjunction, the covers()
   extension, the refusal under -O). Try mutations that should be rejected:
   a leaf inside [r, M]^2 falsely marked rk, a wrong sign, a missing piece of a
   clipped root, and header fields that do not name H16-R3 or C14.
Verdict per statement: SOUND / GAP (exact repair) / REFUTED (exact counterexample) / UNVERIFIED.
