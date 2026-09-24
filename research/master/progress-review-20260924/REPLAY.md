# What can be reproduced from this frozen package

Run from the repository root, without `python -O`:

```
python3 research/master/progress-review-20260924/check_records.py
```

This reconciles the complete recorded rows, hashes, histograms and exact counting
surplus, checks three fresh master rows, exercises corrupt-record controls and
recomputes the conditional SI20 multiset implication. It does not recompute all
geometric minima or validate SI20 leaf inequalities.

For a fresh full external geometric replay, explicitly acquire the source
certificate from the pinned public release identified in REPORT.md, verify its
full SHA-256, and use the frozen `inputs/a/ext461-indep/indep_sweep.py`. Use a
new, absent output file. Run all rows with `--range 0 7853 --spot 4 --out PATH`.
The standard-library checker has no network operation. It automatically skips
rows already present in PATH, so existing/untrusted logs must not be used for
an unconditional fresh replay. The report explains the original complete runs.

The raw compressed records are bit-preserving: PROVENANCE.json records both
compressed and uncompressed hashes and their original paths. The external
certificate itself is not duplicated in this package. Attribution and the
upstream licence scope remain as stated by the original source.

SI20 and H16W full replay instructions are preserved in the pinned team reports.
H16W_TRANSFER.json is a byte comparison, not a proof audit. B WIP inputs remain
labelled WIP even though this package makes their bytes immutable.
