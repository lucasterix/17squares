# Brief: consumer-design-v2 (A-20260924-014 rev 7 / A-015 rev 5: the queue-22 addendum to the run-16 design; DESIGN ONLY)

Base (read first): `teams/team-a/runs/20260924-16/consumer-design/`, the si12 (0102,0102;-,-) consumer at box I_7 x I_8.
It proved Lemmas XR and TE, INNER-SOUND and the INNERWIT78 obstruction, with decision DEFER. Also read its non-author
check `teams/team-a/runs/20260924-16/consumer-design-check/`: repairs V5 and V10, hypothesis V8, and V4 UNVERIFIED.

Add, as required by queue revision 22 (`research/master/joint-model-20260924/TEAM_A_NEXT.md`, main 7acccd2):
1. **The master's conditional filter sequence.**
   wall/distance angle bounds -> adaptive cores -> full pair/shared-angle geometry -> complete one-square pose
   elimination when its fixed-obstacle hypotheses hold.
   For each stage, applied to the SAME consumer (si12 box I_7 x I_8, T0/T1 plus the Fix tokens), state:
   - the actual input domain (centre ranges, tilt boxes, which bodies are fixed or moving);
   - what the stage needs;
   - which hypotheses hold and which are missing (token-centre bounds, forced branches, fixed obstacles);
   - what it could plausibly remove. Where possible, back this with an exact small check at INNERWIT78 or at a named point.
   Every stage input has a status:
   - ORIENTATION-PATH (`research/master/orientation-path-20260924/`): audit pending (Team B);
   - ADAPTIVE_CORE (`research/master/joint-model-20260924/`): our joint-audit is running;
   - FREE-SQUARE-Q4 prototype (`research/master/free-square-q4-20260924/`): author validation only;
   - ROTATION-ARC: Team B audit delivered at ca2dd00 (read its verdict, and do not duplicate it);
   - SHARED-ANGLE and ATC: accepted.
   A fixed-centre example cannot stand in for si12.
2. **Does INNERWIT78 survive each stage?** Decide this exactly: it is an exact pose pair of T0/T1 that avoids all token
   inner boxes. If a stage (for example the adaptive cores or the orientation-path bounds) rejects it using only valid
   si12 premises, say exactly why. That would be new information. If not, the obstruction extends to that stage.
3. **Repair the gate fields** of the proposed follow-up XR1B-78 per check V10:
   - (a) add Lemma TY and the anchored induction SL to the dependencies;
   - (b) state that no same-model si12 feasible control exists;
   - (c) name the success outcomes: a conditional exclusion of I_7 x I_8, or an XR+PR-feasible pair reported as an
     obstruction.
   Also fix V5 (reach 63/1000 = 4 - 4s) and V8 (int(O_j) nonempty).
4. **Decision:** keep DEFER, or propose ONE gated pilot with complete gate fields. Launching anything needs a master
   amendment of the stopped pilot's reopening condition, so only propose. Run no campaign.
Include a relevance section. At most 2 processes. Bounds: 461300/99853 < s_17 <= U.
