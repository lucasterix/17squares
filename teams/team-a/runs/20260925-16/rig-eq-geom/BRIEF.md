# Brief: rig-eq-geom (A-20260925-028 revision 1, lens 1a: the geometric parts of the equality classification, item 1)

You are a NON-AUTHOR and the FIRST READER.
- Source: `git show 2a892cb:research/master/boundary-transfer-admission-20260925/ALIGNMENT_RIGIDITY.tex`. Lines 1-861 are the admitted base; ALIGNMENT_SECTION.tex (= lines 862 onward) is new.
- Also read TEAM_A_NEXT.md and REPORT.md (RR-103).
- **Budget:** finish within 20 elapsed minutes. NO computation.

**PHASE A (write it into REPORT.txt BEFORE opening the new proofs).**
- Read ONLY the admitted base and the STATEMENT of thm:rigidity: q(T) = 1/2 iff common frame and centres (0,0), (1,0), (u,1) with 0 <= u <= 1.
- Derive YOURSELF which triangles can attain q(T) = 1/2:
  - (i) long-side case: some side >= sqrt2. From the equality analysis of lem:clip, equality only at squared sides (1,1,2).
  - (ii) all-short case: q = area = 1/2. Use the admitted structure: lem:two/Heron, and the reduction with D = xt - yz <= 1.
- Record which sub-cases your own derivation closes and which it cannot.

**PHASE B.** Then read lem:unitdistance, lem:unittriangle and the proof of thm:rigidity in ALIGNMENT_SECTION.tex. Give PROVED / REPAIRABLE / FAILED, each with your own derivation:
1. **lem:unitdistance.** Does centre distance 1 force the same frame and face-to-face contact? Attack the unit-distance support argument, tilted squares at distance exactly 1, and vertex-to-face contact.
2. **lem:unittriangle.** Does a unit pair plus triangle area 1/2 trap any rotated third square in the rectangle filled by the pair? Attack the tilted-third-square case and contact at the rectangle boundary.
3. **thm:rigidity exhaustion.**
   - The long-side equality is (1,1,2).
   - If the second squared side is >= 5/4, equality in Heron's monotonicity chain forces (1, 5/4, 5/4). Check the b = 5/4 boundary and whether the chain is strict elsewhere.
   - Remaining short triangles are delegated to lem:closedbranches (lens 1b audits it; you may take it as given, but name the exact interface).
   - Do the cases exhaust everything, including the endpoints u = 0 and u = 1?
   - Converse: do all configurations (0,0), (1,0), (u,1) with 0 <= u <= 1 really give q = 1/2 and a valid packing?
4. **Continuity.** Does the proof ever infer the equality statement by continuity of a strict contradiction? That is not allowed. Cite the lines.

Give exact counterexamples where you can. End with a relevance section: validity stage, exact gain against ACCEPTED scopes (23099/5000 < s_17 <= U), remaining gap, and proposed decision.
