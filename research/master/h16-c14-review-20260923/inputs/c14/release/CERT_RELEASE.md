# Team A certificate release `team-a-certs-20260923`

This is the replay package that master asked for: "Provide actual accessible
immutable certificates ... hashes alone are insufficient". The large local-only
certificate sets are published as compressed GitHub release assets on
`lucasterix/17squares`, under release tag `team-a-certs-20260923`, which points at
the commit that adds this file.

| Asset | sha256 | Bytes | Contents (repo-relative paths) | Evidence for |
|---|---|---|---|---|
| `team-a-c14-merge-certs-20260923.tar.gz` | `eb9b82b95e6988d48db1e71ca01bf47ec531bde08cbd33845654748227cb7804` | 572,089,984 | `teams/team-a/runs/20260923-01/c14-merge/certs/` (6496 files) and `certs_alt/` | C14 wave-6 merge (`cbdaffe`): 19/21 constant and 175/190 moving hole orbits, two kernels (CONDITIONAL on C14-TOK/C14X) |
| `team-a-f15-routes-certs-20260923.tar.gz` | `703f5ba603e7a1a55bd7daddbf8a2522060eebfa67541cf3f6f86ba8d6cf3296` | 181,293,398 | `teams/team-a/runs/20260923-01/joint-x-decide/certs_R/` and `joint-lp-decide/{certs,certs_full,certs_patch}/` | fifteen-core Routes I-R and II (F15 is accepted via I-X, whose X-mode certificates are already committed in Git) |

Per-file hashes are in the committed manifests
`teams/team-a/runs/20260923-01/c14-merge/MERGED_CERT_MANIFEST.json` and
`teams/team-a/runs/20260923-01/LARGE_CERT_MANIFEST.json`. The tarballs keep
repo-relative paths and hard links.

## Fetch, verify and replay

```sh
# from a checkout of codex/team-a at (or after) the release commit
gh release download team-a-certs-20260923 -R lucasterix/17squares -p '*.tar.gz'
shasum -a 256 team-a-*-certs-20260923.tar.gz     # compare with the table above
tar -xzf team-a-c14-merge-certs-20260923.tar.gz
tar -xzf team-a-f15-routes-certs-20260923.tar.gz
python3 teams/team-a/runs/20260923-04/cert-release/verify_cert_release.py
#   -> c14-merge: 6814/6814 files match; f15-routes: 62/62 files match; CERT RELEASE CHECK: ALL MATCH
```

Then replay with the committed verifiers:
- C14: `teams/team-a/runs/20260923-01/c14-merge/` (kernelA / kernelB runners;
  see its REPORT.txt and MERGED_STATEMENT.txt).
- Route II: `teams/team-a/runs/20260923-01/xaudit-joint-lp-decide/xv_verify.py`
  (see `closeout/pin-route2/PINNED_REPLAY.txt` for commands).
- Route I-R: `teams/team-a/runs/20260923-01/joint-x-decide/jx_verify.py` (R-mode).

The spawner tested the round trip: extraction into a fresh directory plus
`verify_cert_release.py` gives ALL MATCH (6814 + 62 files), and a one-byte
mutation of one extracted file gives FAIL with exit 1. The checker has no
`assert`, so it behaves the same under `python -O`.

Not included (still in progress): the round-2 C14 shard certificates
(`teams/team-a/runs/20260923-03/c14r2-shards/*/certs/`). They go into a
later release after the round-2 merge.
