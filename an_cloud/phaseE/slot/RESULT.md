# RESULT e1-slot-theorem (final, 30.09.2026 13:45)

label: e1-slot-theorem
dir: /Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E2/e1-slot-theorem
No ALERT: no packing below U was found or computed.

## gate_report
G1: theorem statement = class-conditioned E1 slot theorem: (H1) the 13 core squares lie within rp(i) / ra of their E1
poses (anchored, D4 image id, container L <= U + 1/1000, no L_min) and (H2) the four other squares sit in their frame
classes (one centre in [0,4/5]^2, one in [6/5,T-6/5]x[0,4/5], two in [4/5,T-4/5]^2 = d2's B0 classes q2, q9, q4/q13)
=> 2, 9, 4, 13 lie in certified slots; BEWIESEN modulo VERIFIZIERT-EXAKT. B_core size = r051: +-0.051 position,
+-0.0529 rad (3.031 deg) for all 13 core squares; rsq4: +-0.051 for squares 0,5,8,16 and +-0.1005 for the other nine,
+-3.031 deg (both: checkers A and B exit 0); r070 +-0.07 checker A only; uniform +-0.1 (all of B0) NOT reached (pairwise
capacity fails on 779/174235 bins, FLOAT). Slot boxes = exact tree-format hull boxes (one per sign) and band boxes per
label (tf/data/slotboxes_*.json, deliver/E1_SLOTS.json), applied by code/apply_slots.py to untied and tied nodes;
independent coverage check (mpmath) PASS for all. Exact certs/checker/NCs = r051: A 257307 exclusions + 83415896 witness
pairs (1005 CPU-s), B all re-verified (2501 CPU-s), exact hull diameters 0.973840/0.580706; rsq4: A+B, 21732852 pairs,
hull 0.993263/0.804346; 14/14 negative-control checker runs rejected (stage-1 tamper, false removal, deleted pruning,
CAP witness swap); box-check NCs fail; genuine random walk stays inside. Cost reduction on d2 subtree = direct g10
closes 9/55 open E1-path siblings with the proven slots (d2 drop 6/55, d2's unproven +-0.05/3deg slots 14/55); these 9
are closed modulo the theorem (36/36 leaves exact, applicability exact); s63: drop 60 nodes/53 open -> closed at the root
by 4 exact g10 leaves; 40-node DFS s86 14/13 and s90 17/7 leaves/open (drop 6/29, 8/25; d2-slot 15/11, 18/5); s53 5/31
(drop 4/33). Reordered ladder (0,5,8,16 first) + rsq4: strut slab '6 -y' (unclosable without free squares per d2) closes
directly with 1 exact leaf; 12 -x 8/25 vs drop 3/35; 1 -y 6/29 vs 2/37. Estimated slot part ~300-1500 CPU-h per E1 image
vs >= 5e3 without a slot theorem (VERMUTUNG).

## Claims (with labels)
1. BEWIESEN mod VERIFIZIERT-EXAKT: E1 slot theorem at r051 (statement in E1_SLOTSATZ_FUER_CLOUD.md, section 1).
2. VERIFIZIERT-EXAKT: certificate r051 (tf/data/cert_bb_r051_a529.npz, cert_cls_r051_a529.npz) passes checker A
   (tf/code/check_clsA.py, arb support form) and checker B (tf/code/check_clsB.py, arb vertex form, own E1 loader and
   combinatorics), exit 0 both; NCS1/NCAC/NCCAP rejected by both.
3. BEWIESEN mod VERIFIZIERT-EXAKT / VERIFIZIERT-EXAKT: same for rsq4 (per-square radii; certificate *_rsq4_a529_A1024).
4. OFFEN (single exact checker): r070 (+-0.07): checker A exit 0 incl. CAP (5369297 pairs); checker B not run (CPU).
5. FLOAT: uniform B_core 0.1005 fails in layer 1 (CAP survivors 779); {8,16} small fails (183); {0,5,8,16} small works.
6. FLOAT: without (H2) (pure TF pocket argument) the proof fails at 0.05 (inner edge in the 9 component).
7. VERIFIZIERT-EXAKT: tree-format slot boxes cover every certified bin (converter arb + independent mpmath checker,
   NCs fail).
8. BEWIESEN mod VERIFIZIERT-EXAKT: d2 siblings s55 s57 s59 s63 s67 s72 s73 s95 s97 are closed (r051 slots, 4 children
   each, 36 exact g10 leaves; g10 leaves carry the Kleddamag L_min 4.66001 dependency); reordered siblings 6 -y, 15 +y
   closed with rsq4.
9. FLOAT: census and DFS cost numbers above; node-level refinement does not recover d2-slot closures (s70..s94, s40).
10. VERMUTUNG: slot-part cost ~300-1500 CPU-h per E1 image; d2's +-0.05/3deg slots false for some packings (SEMI chain
    model: square 4 slides 0.136 along 8).

## Files
E1_SLOTSATZ_FUER_CLOUD.md (German note), deliver/E1_SLOTS.json, deliver/SHA256SUMS.txt, tf/code (layer 1, checkers,
slot boxes, NCs), tf/data (certificates, slot boxes, checker reports), tf/logs, code/apply_slots.py and measurement
drivers, d2copy/runs (census, subtrees, reorder), STATE.md.

## Open
uniform +-0.1 B_core (the ~13 +-0.05-stage slabs of squares 0,5,8,16 stay without a slot theorem); checker B for r070;
weak angle confinement of 4 and 13; positional-target slabs of type s53; exact node-level refinement; small sample.

CPU: ~2.76 CPU-h (~9.9e3 s; 6690 s logged by /usr/bin/time, rest estimated from measurement logs).
