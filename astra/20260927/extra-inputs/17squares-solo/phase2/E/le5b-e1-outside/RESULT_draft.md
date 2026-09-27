# RESULT (DRAFT, 16:50) le5b-e1-outside
Status: running. Production queue (primary, arb) since 16:37; independent C++ checker written and tested on the
first 13 chain cells (10,844 certificates, all verified; 5 negative controls fail as required).
Regions and governing words (FLOAT pattern-level margins over U):
- (iii) theta outside [10,80]: chain word (6 squares), bound f(theta) = (3+2cos+3sin)/(cos+sin) >= 4.7404 on [0,10],
  >= 5.44 on [80,90]; near theta = 0 the chain contacts become face to face (pair cells X36/X014, certified on [0,7]);
  near 90 pair cells Y36/Y014. Certification running (chain domain).
- (ii) phi7 < 5: pocket square face to face with the frame (pair cells P71/P710/P715): margin >= 0.138 (FLOAT) on
  phi7 in [theta-89.5, 6]; core [-6,6] certification queued.
- (i) theta - phi7 < 5: 8|7 face-to-face word (pair cell P87): margin >= 0.0050 (at theta 50.23, phi7 = theta-6),
  0.0133 at phi7 = theta (theta0); core [theta-6, theta+6] certification queued.
- theta in [3215/64, 80]: S1.6's chain certificates are phi7-free, so (i),(ii) there are already covered.
## Update 17:10
- (iii) DONE: chain domain 34/34 cells, checker ALL VERIFIED, windows CH0 [0,7] 1-2 deg, E1 [5,10] 1/2-1 deg,
  CH90 [80,90] 3 deg.
- (ii) core DONE: |phi7| <= 6, theta in [10, 3215/64]: 126/126 cells, checker ALL VERIFIED, windows 1/10-1 deg.
- Closed forms VERIFIZIERT-EXAKT: h87 (sandwich on phi7=theta) >= U+0.013; k0 >= 3+5sqrt2/4 (BEWIESEN), m0 >= U+0.14.
- (i) core running.
