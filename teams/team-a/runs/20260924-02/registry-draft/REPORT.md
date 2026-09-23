# Registry draft (Team A run 20260924-02, worker registry-draft)

- Claim ID / approach family: none. This is bookkeeping only; no mathematical claim, no claim.json.
- Producer and immutable base commit: worker registry-draft. Team head `origin/codex/team-a` = `ae0e233` (equal to local HEAD). Master canonical registry `14a1856:control/claims.json` (queue revision 6).
- Status: complete (draft, for the spawner to install).
- Domain: Team A's family registry. No packing statement is made. E1 stays an actual packing at U < V and is never excluded. OPT and G are unresolved; the interval is 147/32 <= s_17 <= U.
- Dependencies: none mathematical. States and verdicts come from these sources:
  - the RESULT.md/REPORT files of runs 20260922-01 .. 20260924-01;
  - `20260923-01/ledger-draft/` (FAMILIES_DRAFT, CLAIMS_TABLE_DRAFT);
  - the INTAKE.json of runs 20260923-02/-03/-04 and 20260924-01/-02;
  - `teams/team-a/HANDOFF.md`;
  - `14a1856:control/claims.json`, `control/APPROACHES.md` and `control/dispatch/team-a.json`;
  - `1184c11:research/master/new-routes-20260924/TEAM_A_NEXT.md`.

## Deliverables

- `registry.json`: schema_version 2, a superset of the v1 keys. It has 14 families, each with id, name, state_class, state, objects with commits, adversary verdicts, next falsifiable test and gap. It also has blocked_routes, recorded_obstructions and 12 pending_audits.
- `FAMILIES.md`: the same content as a human-readable table, plus the blocked-routes list.
- `check_registry.py`: a bookkeeping checker (read-only git: log, ls-tree, show). It checks:
  - JSON validity and the required keys;
  - that the families the brief requires are present with their required states;
  - that every cited commit resolves;
  - that 43 object paths exist at `ae0e233`;
  - that the master statuses are transcribed correctly from `14a1856`.

## Brief requirements, and where each is met

- F15 / A-JX: ACCEPTED by master (Route I-X; W1-W5 discharged; STRUCT disputes and SC1 not used). The other routes are in A-FIFTEEN-ALT as candidates.
- A-14 C14: foundations ACCEPTED (C14-FOUND, C14-O20-POINT); coverage LIVE and running.
  - The merged 19/21 constant and 175/190 moving closure is a conditional candidate (`cbdaffe`).
  - Round-2 closures are producer-only, pending the non-author kernel.
  - The si-20 tiling and rank-cut integration are running.
- A-13: candidates; c13-residual-2 interrupted and resumed.
- Area/zone (A-RD): RD-EXT is a candidate (adversary SOUND) and a second proof of the CM9 conclusion. rd-zone-2 is running and must add domains outside the CM9 cube.
- A-SANITY and admission (A-ADMIT): delivered, and running respectively.
- MOM: the core-only continuation is BLOCKED; the full-square continuation is CONTINGENT on a concrete useful certificate; mom-audit is running.
- Cross-audits of Team B (A-XB): delivered, except WP-2, which waits on B's pinned repair.

## Reproduction

```
/opt/homebrew/bin/python3 teams/team-a/runs/20260924-02/registry-draft/check_registry.py
```
Run it from the repository root. Expected output:
```
commits cited: 39, unresolved in this checkout: none
paths checked at head: 43
REGISTRY CHECK: PASS
```
It exits 0.

## Adversarial checks and caveats

- Uncommitted working-tree output of running workers is recorded as running, never as evidence. It includes run 20260923-04 (c14-dep-audit, c14-orbit20-2, coverage-map-v3, admission-release and its check, the LOST resolver), plus c14r2-kernelA-coupled, the c14r2 shards, rd-zone-2 and c13-residual-2. It is not pinned by a commit; the spawner should pin it when committing.
- These objects have no dedicated adversary on file: SC1UB, FC1TWO, AREA-EXT-XA, VBC14, MPREPLAY, and the coverage maps v2/v3.
- The HP-CLASS and PAT gaps were closed by resolver repairs (fw5f1/fw5f2). I found no separate non-author check of those repairs, and I record that as stated.
- The master's "disputed STRUCT claims" are transcribed as worded. I made no judgement on them.

## Coverage gained and exact remaining gap

None: this is bookkeeping. The remaining gaps are listed per family. The main ones:
- C14 si 12, si 20 and the moving residual;
- C13 profiles with t1 > 11.18;
- no area/zone certificate beyond 9 deg;
- configurations with four or more large tilts, including E1's regime;
- OPT and G.
