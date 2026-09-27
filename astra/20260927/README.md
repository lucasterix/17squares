# Astra research checkpoint, 27 September 2026

Private backup on the user-requested separate branch. No global optimality proof is claimed.

- [Current quantitative synthesis](workspace/phase3-global/wave2-contact-20260927/SYNTHESE.md)
- [Machine-readable result](workspace/phase3-global/wave2-contact-20260927/WAVE_RESULT.json)
- [Necessary physical contact structure and exact chain catalogue](workspace/phase3-global/wave2-contact-20260927/topology/REPORT.md)
- [Independent complete refinement check](workspace/phase3-global/wave2-contact-20260927/refinement/INDEPENDENT_REVIEW.md)
- [Research state](workspace/phase3-global/STATE.md)

The snapshot retains all new Astra reports, code, certificates and reviewed evidence through wave 2, plus selectively referenced historical inputs. EXPORT_MANIFEST.json binds every copied byte and original location. The full 18 GB historical directory duplicates, Python environments, caches and raw session dumps are excluded. This is not a backup of those entire original directories. Their pre-existing Git histories and the local source snapshots remain separate. Active wave 3 outputs are not part of this frozen checkpoint.

The frozen source files contain historical absolute paths. They are deliberately byte-preserved because the certificates bind source hashes. The relocation runner resolves these paths to repository files without changing their contents and redirects newly generated output to a temporary directory:

```sh
python3 astra/20260927/replay.py phase3-global/wave2-contact-20260927/reconcile.py
python3 astra/20260927/replay.py phase3-global/wave2-contact-20260927/refinement/independent_check.py
```

These two checks require only Python's standard library. Do not use `-O` or `-OO`. The first reconciles source hashes and result sets; the second independently replays rational geometry and complete tree coverage. Merely passing the first is not a new proof replay. Solver-based discovery scripts have separate dependencies and are not silently executed by the runner.

Result: 29/32 selected primary boxes excluded, the additional coarse 17-square class open. The paired geometric pilot saves 15.27% instrumented CPU including an independent replay; this is not a global complexity estimate. Necessary contact kernels have at most 44 vertices/84 edges, with 46 nonempty oriented two-force-chain words. Global root coverage, the exact endpoint and a practical total compute bound remain open.

New user direction continues work on the global obstruction. Lean and scientific publication remain deferred. No main-branch merge is part of this backup.
