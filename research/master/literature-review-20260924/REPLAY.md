# Limited premise replay

This package contains an original standard-library checker and its completed
output. It does not contain the downloaded external certificate or its source
checkers, and CI does not acquire anything from the network.

Obtain `global-certificate.json` explicitly from the K17 commit identified in
SOURCES.json. Its required SHA256 is
`0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec`.
Then, from the repository root, run:

```sh
python3 research/master/literature-review-20260924/triage_external.py /absolute/path/to/global-certificate.json --output /absolute/path/to/triage-replay.json
```

Compare the resulting JSON with EXTERNAL_TRIAGE.json. A different source hash
is rejected before interpreting the data. The recorded run completed successfully
on 24 September 2026. No external checker was executed in this master review.

The output intentionally retains three false flags: the advertised minimum
charge has not been reverified here, the universal centre sweep has not been
replayed here, and the full bound has not been accepted in this repository.
Do not change these flags on the strength of this limited checker. Team A's
new task covers the missing analytic and complete computational review.
