# Audit xaudit-c14-orbit20 (non-author adversary of worker c14-orbit20) -- INTERIM

Results so far (own code, Fractions, imports nothing from the producer):
- xv_verify.py point: all 12 point certificates (8 aa, 4 wl) verified, XV POINT PASS; only aa:12:21 used.
- xv_verify.py tile: H1H1_pp 163 boxes / 162,312 leaves, H1H1_pm 83 boxes / 60,640 leaves verified.
- xv_cover.py: certified fractions 0.406250 (pp with swaps) and 0.208008 (pm), exact.
- xv_witness.py: the 8 coupled witnesses are points of my own original coupled relaxation
  (min slack 1.575e-4 / 6.347e-4), violate aa:12:21 and lie outside the W+ boxes; all 10 witnesses
  match a verified aa certificate (cells, signs, tilts).
- xv_lost.py: L1, L3, L4, L5 reproduced exactly; L2 count is 11-14 pairs, not 14 at every witness.
- xv_e1.py: E1 has 7 tilts > 1/64 (not in C14); S1, S2 and the line lemma hold on Team B's exact E1 at V.
Verdicts pending the final write-up.
