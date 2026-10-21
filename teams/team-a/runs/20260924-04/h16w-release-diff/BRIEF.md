# Brief — h16w-release-diff (A-20260924-011: transfer our H16W audit to Team B's formal release)

We audited H16W(21/20) at the WIP preview `b80738a` (`teams/team-a/runs/20260924-04/xaudit-b-h16w/`:
SOUND, own full 113,923-leaf replay; GAP: "tau_3 > 2.9416 deg" is unsafe and
must be "tau_3 > 2.9415 deg" or "> t(21/20)"). Team B has now offered the formal
producer commit `cfe8ee49b15e93d5b482805b389dea335dea3c2f` (Team B HANDOFF at d7cda02).
Its certificate `cert/cert_w1050.json.gz` is byte-identical (sha256 f8f5c465...).
1. `git diff b80738a cfe8ee4 -- teams/team-b/runs/20260923-01/h16w/`: classify EVERY
   changed file (theorem or lemma text, checker code, certificate, sub-certificate,
   campaign, report or claim). Any change to the theorem statement, the lemmas or
   the checker logic must be audited (derive it yourself); removed sub-certificate
   files must be shown to be unused by the final certificate or the proof.
2. Confirm that our verdicts transfer: run our own verifier
   (`teams/team-a/runs/20260924-04/xaudit-b-h16w/own_h16w_verify.py`) on the
   release bytes (it is the same certificate, so a hash check plus one quick
   run is enough) and run Team B's replay command from the release.
3. Rounding: is "tau_3 > 2.9416 deg" still stated at cfe8ee4 (H16W_results.tex,
   claim.json, REPORT.md)? If so, the GAP stays open for Team B, with the exact
   replacement.
Verdict: TRANSFERS (with any open items) / DOES NOT TRANSFER (with the exact
changed bytes that need a new audit).
