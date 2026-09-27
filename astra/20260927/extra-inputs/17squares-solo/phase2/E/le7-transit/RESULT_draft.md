# RESULT_draft le7-transit (draft, 27 Sep 2026 16:45; final RESULT.md follows)

label: le7-transit, dir /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit.
Start 15:44 CEST, wall budget 360 min (deliver by 21:44, no new heavy runs after 20:14). CPU used so far ~0.35 CPU-h of 4.
No packing with L < U found (no ALERT).

## gate_report (provisional)
transit: saddles found = (running: runs/passes/*.json), lowest saddle L-U = (running), transit configs below U+0.01 = 658/663
(FLOAT; all 51 sampled records are loose members of the Cantrell funnel (36) or arch/X000 funnels (15)),
candidate statement = exact fixed-angle LP of the full separation type on angle boxes (geometrically holds, FLOAT margin
>= 0.0049 at 1.146 deg and >= 0.0050 at 2 deg, 51/51), certified today by g10's local-table chain on joint boxes
(centres +-1/20, angles +-1/50 rad) for 20/51 (39%, VERIFIZIERT-EXAKT, independent checker 37/37 + controls),
B-g1 sample pass rate = 39% single-chain (benchmark 50%: NOT passed yet; trees running), status = OFFEN for B-g1,
VERIFIZIERT-EXAKT for the 37 box certificates, BEWIESEN for Lemma WB.

## Key results so far
1. [FLOAT] Structure: transit records (L-U 0.0054-0.0114) polish to Cantrell 4.680125 (36/51), arch levels 4.681980 (2),
   4.681990 (8), 4.682716 (3), X000 4.682461 (2). They are 2.5-5 deg (median 3.4) from their basin minimum, with ~9 contacts vs ~17.
   The Cantrell double-arch word (g4b, 8 separations) is present in 36/36 Cantrell-funnel records.
2. [VERIFIZIERT-EXAKT] g10 chain certificates (r = 1/20, w = 1/50 rad): 20/51; w = 1/100 for 17 of the 31 others; w = 1/30: 0/20.
   Independent checker 37/37 exit 0; negative controls 12/12 rejected (box x3, angles x3, target raised via argv).
3. [FLOAT] Type-fixed box minima with FREE centres (exact LP at fixed angles, adversarial angle search): >= U+0.0049 (1/50 rad),
   >= U+0.0050 (2 deg) on 51/51 records. The benchmark width is limited by certificates, not by geometry.
4. [BEWIESEN] Lemma WB (wall-balanced separation bound): any nonnegative multipliers on valid face-normal separations give
   L*S >= sum y (1/2 + h) + sum h_i |f_i|_1. Explains the lever-arm loss: fixed multipliers lose ~L per radian
   (measured median 6.4/rad) while the exact LP does not drop (median -0.85/rad along random directions).
5. [FLOAT] Words with all angles free fail on 1/50-rad boxes: record's stressed network 3/51, record's active rows 7/51,
   basin double arch 0/51, basin contacts 9/51; the full type 51/51.

## Running / next
- passes_batch.py (7 basin pairs, band K=32) -> runs/passes/, logs/passes_batch.log (pid runs/passes_batch.pid).
- then wordgamma.py, g10tree.py (failing records), g10bg1 extension perm:7 51..151 + check_bg1.py.
