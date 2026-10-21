# Brief — registry-draft (a refreshed Team A family registry for the spawner to install)

`teams/team-a/registry.json` is stale; it describes round 01. Write a new
draft `registry.json` (the same schema: families, pending_audits, and so on)
plus `FAMILIES.md` in THIS directory, reflecting the actual state at
`origin/codex/team-a` HEAD and master's canonical registry at `14a1856`.
Sources: the runs' RESULT.md files, `teams/team-a/runs/20260923-01/ledger-draft/`
(FAMILIES_DRAFT, CLAIMS_TABLE_DRAFT), the INTAKE.json of runs 20260923-02/-03/-04
and 20260924-01/-02, `teams/team-a/HANDOFF.md`, and `git show 14a1856:control/claims.json`.
Every family gets: id; name; state (accepted by master / candidate /
blocked / running / interrupted); current objects with commits; adversary
verdicts; the next falsifiable test; and the gap. It must include:
- F15 / A-JX: accepted by master;
- A-14 C14: foundations accepted; coverage live;
- A-13; area/zone (RD-EXT; rd-zone-2);
- A-SANITY; admission;
- **MOM core-only continuation: BLOCKED** (master's revision 6);
  full-square MOM contingent on a useful certificate;
- the cross-audits of Team B.
Bookkeeping only; no mathematical judgement beyond the recorded verdicts.
