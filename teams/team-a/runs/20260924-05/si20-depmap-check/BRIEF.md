# Brief: si20-depmap-check (non-author check of si20-depmap)

You did not write DEPMAP.md. Check `teams/team-a/runs/20260924-05/si20-depmap/DEPMAP.md` and `depmap.json`:
recompute every sha256 it lists; confirm every lemma label exists verbatim in MASTER_LEMMAS.tex at f2ed548 and says
what the map claims it is used for; confirm the rank-cut adapter is not imported by any SI20 file; confirm the tar
member list against the release asset listing if available locally (else say UNVERIFIED); check the S2 wording
proposals are mathematically correct (do not edit frozen files). Verdict per section: SOUND / REPAIRABLE / FAILED / UNVERIFIED.
