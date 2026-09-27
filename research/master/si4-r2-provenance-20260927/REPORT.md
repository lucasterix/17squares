# RR-20260927-124: named SI4 round-2 execution provenance

27 September 2026. Baseline 4c16086002692bafa7a443a0eee039c30c6ba195.
Producer pin cff8876fbd67862d0ec15985aa9881faf0eb2a80. No new released
Team A/B delivery. This completes the bounded source-chain inspection from
RR-123. **Absicherung / technical provenance only; no new geometric
admission, no contradiction of a certificate, no global bound change.**
O4; P0/P2/P8. The accepted interval remains 23099/5000 < s17 <= U.

## What is now established

Target: `mtriples_04_0e001e11-0e111e22-0e111e22_pmp`.
The present certificate in the existing historical B view has 25,150,523
bytes and SHA256
`e4e56648678f443efb3e8105308c3f94da5933a0fb90998fcf16582f21529bc3`.
This equals both the pinned initial mov-d integrity record and final merged
certificate manifest. The named certificate-byte binding is newly supplied:
33 of the ledger's 222 certificate artifacts now have such bindings.
This count measures evidence availability, not mathematical completion.

The original A record at line 1614 of `kc/kc_out/merged/coupled.jsonl`
(previous extraction index 179) contains that exact certificate digest and
the exact sorted-key summary digest
`ae0b31394d2e03663bd0419d9205b76b87e3c2dc3745afcc2b27cd446f8667f1`.
It reports PASS, 1036 roots, 1,297,044 leaves and 275 spatial splits.
The source reads the certificate once, hashes those bytes and verifies that
same in-memory data. It also checks the declared F-product and root tiling.
This is a content-bound historical A report, not a new master execution.
The record has no `seed_from` field; that distinguishes it from records
written by the inspected seed copier, but is not an independent run log.
The summary marks the construction as derived by swapping the two repeated
unsigned-type slots; the A verifier does not skip its trees on that basis.

The original B output was found in `kB_out/m4_136_0.json`.
Its complete 6,668,164-byte hash is
`1a6110024cf77521188cd14e567211231e49361d7683425bf313a132565f9e22`,
matching the pinned release file manifest. The selected record reports
`checked=true`, `complete=true`, `fdomain=true`, identical counts and no
failure. This establishes the presence and content of the reported B verdict.
Its decimal diagnostic margin is not used as an exact proof inequality.

All ten triple and 24 single summary entries in the present historical view
equal the corresponding entries of the already acquired, release-hash-bound
merged summaries. The selected three single certificate files also match
the immutable manifest. Their original A records have matching F intervals.
Exact rational comparison establishes that the selected triple's 128 distinct
initial boxes are precisely the **2 x 8 x 8 closed F-product**. The two
signed `0e111e22` singles have zero roots/leaves and eight consecutive
intervals covering [1/128, 20711/50000]. The other single has 35 reported
roots and 882 leaves outside its two residual intervals. Those nontrivial
single trees have not been freshly checked in this step.

## What the source chain does and does not prove

The master read `r2_integrity.py`, `merge_build.py`, `kB_views.py`,
`r2_closure.py`, `seed_kc.py` and the replay/resume parts of
`kc/kc_replay.py`. Merge/view creation hard-links certificate files and writes
filtered summaries, rejecting an already existing view. It includes every
single for each selected structure. The pinned view plan contains the named
target's group. Both underlying arithmetic kernels are byte-identical to
the previously reviewed SI4 source copies.

The current artifacts are mutually compatible with that construction and
the reported successful executions. However, the B result records no input
digests, and the inspected A single-result cache is keyed by job name without
per-input hashes. The single F-values match the pinned summaries now; this
does not by itself document which single certificate bytes the old cache
used when it was produced.

`kB_run.sh` is absent from the pinned tree, the release file manifest and
the named local location. The four small local logs copied into the JSON
evidence are absent from both the pinned tree and that manifest. They report
a successful pipeline and aggregate stability (2510 shard and 6490 base
files unchanged), but contain no per-job input digest. Their contents are
**present observations of unversioned local files**, not pinned historical
execution attestations. The local pipeline log reports completion of this
view between 13:59:10 and 14:18:04 CEST on 24 September; this is not a current
runtime forecast.

Thus the inspected sources do not supply a complete pinned historical
B-execution-to-input chain. This is a specific reproducibility gap, not
evidence that B read wrong inputs or that the geometric certificate is false.
No new tree or root-tiling execution was performed; full SI4 and the
conditional 189/190 statement are not admitted here.

## Decision and reopening condition

The named provenance inspection is complete. Stop repeated searches of these
unchanged sources, and do not replace the missing link with aggregate verdict
agreement. The remaining SI4 work is retained behind an explicit P8 gate.
It may resume on newly supplied archival input/run binding, a materially new
analytic replacement, or a separate bounded replay plan that states the exact
input set, the missing dependencies it resolves, CPU/elapsed caps and its
stop rule. None of those is supplied by this review, so there is no automatic
large replay, serial small-job campaign or extra worker.

The exact continuation inputs are pinned in PROVENANCE_CHECK.json, together
with the selected certificate, summary and single identifiers. A new run would
need to bind the inputs actually read (including the nontrivial single
dependency) and check the required arithmetic/coverage; merely hashing the
current files again cannot supply a past execution record. The rest of the
222-job ledger remains separately pending, not implicitly accepted.

A007 stays closed, with this source-chain conclusion as its next-run citation.
A030, A031 and B016 keep their existing inputs, audit caps and priorities.
New team results affecting the many-tilt complement take precedence. Full
C14, k7, OPT and all earlier backlogs remain open and preserved.

## Reproduction and checks

`check_provenance.py --team-a <existing Team A checkout>` reads only the named
historical files there; immutable sources are obtained by `git show` at the
pin. It performs hashes, metadata comparisons and exact rational product
equality, and executes no geometric verifier. The saved output is
PROVENANCE_CHECK.json. Acquisition notes and the package manifest distinguish
snapshots, observed bytes and unversioned logs. During harness development,
two path-layout assumptions and the explicit single-summary F-tag encoding
were corrected before its successful run; they were checker-input mistakes,
not findings against the certificates.

**Einordnung:** Die Belege fuer ein grosses altes SI4-Zertifikat sind jetzt
genauer zugeordnet. Eine konkrete historische Eingabebindung fehlt weiterhin.
Das verbessert die Nachvollziehbarkeit, schliesst aber keinen neuen
Packungsbereich aus. Wir starten deshalb keine automatische Rechenserie;
die offenen globalen Beweisfragen und die laufenden Teampruefungen behalten
Vorrang.
