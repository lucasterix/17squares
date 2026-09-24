# GM-v1 errata (spawner, after global-map-check; queue revision 14)

GLOBAL_MAP.md (sha256 0ab902db...) is kept unchanged as delivered. Read it with these corrections:
1. Section 1: "None of them is vacuous in any class k >= 3" means **none is vacuous as a profile constraint**.
2. The generator notation "19/2^3" and similar means **(19/2)^3**, i.e. the entry 19/2 repeated three times. The same applies to 21/2^3, 23/2^3, 41/4^3, 99/10^3 and 10^3 written that way.
3. Row k = 3: "19/21 other constant orbits" should read **"19 of the 21 constant orbits (si 20 and si 12 stay open at L2; si 20 is closed separately by the accepted C14-SI20-FULL)"**.
4. Status update: c14-cut3 has been **delivered**, as an exact no-gain at class level on the cff8876f keyed collection (runs/20260924-07/c14-cut3, audited; master review RR-20260924-008). The K_3 remainder in section 4 is therefore unchanged by the cut. The 1,017 points there are uncovered angle-box points, not relaxation witnesses.
5. The MOM line ("inside si20 neighbourhood") has only been verified to lie in K_3. It is not load-bearing, since the map subtracts nothing for MOM.
