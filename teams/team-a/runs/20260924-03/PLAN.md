# Team A run 20260924-03: queue revision 7 receipt; EXT461 audit (A-20260924-010, priority 6)

- Receipt: `INTAKE.json` (`c5e9ba0`, revision 7). Public primary research is
  authorized (SOURCE_POLICY.md). EXT461 (s_17 > 461300/99853, Kleddamag n17 v1.0.0)
  is pending our complete audit.
- The user authorized the full replay (the download plus execution of the pinned
  third-party code). Acquisition was done separately by the spawner:
  `ext461-acquisition/ACQUISITION.md`.
- `launch_ext461.js`:
  - ext461-code inspects the code first, and only its approved offline plan
    runs in ext461-replay (a fresh complete replay);
  - in parallel, ext461-analytic (independent proof-chain derivation, plus
    resolvers) and ext461-indep (own-algorithm bounded check and degeneracies,
    plus an adversary);
  - then ext461-ledger (the recommendation to master: ACCEPT / REPAIR / STILL_PENDING).
- Unchanged and running: 007 (C14 continuum), 006 (admission), 009 (MOM:
  delivered, see run 20260924-02), 008 (waiting).
