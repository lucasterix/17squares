# P10: versioned Windows pin-key repair; native consumer pending

RR-20260927-136, 27 September 2026. Baseline
9bb9d3957628e2ade1181b86e15830e1c3a177b1. No new Team A/B release.
Original Team B report: b11d08c9459bd23dac81f1cb670b40ecacc98058,
teams/team-b/runs/20260922-01/PROPOSED_SHARED_EDITS.md, P10.

Category: technical progress, not a new mathematical result.
Validity: master implementation and bounded regression passed on macOS;
native Windows consumer validation remains pending. P0/P5 operational P10.
The accepted SI20 theorem, all claims and both scalar bounds are unchanged.

## Defect and exact change

The frozen sk_closure.py uses os.path.relpath for keys into a manifest whose
keys contain POSIX slashes. On Windows the relative names use backslashes,
so unchanged certificate bytes are rejected before the normal hash comparison
can succeed. The original Team B report identified this precise point and
reported success after a temporary path shim. We did not rerun their old job.

verification/si20_admission_portable.py is a new versioned entry point.
It pins the bytes of six frozen executable files and INPUTS_SHA256.txt before
loading the original admission program. The original admission program still
checks its full provenance, record hashes, headers, counts and expected output.
Only its exact closure subprocess is routed through the new adapter. The
closure module receives a local os/path facade whose relpath normalizes the
separator to '/'. No process-wide os.path monkeypatch is used. Case and parent
components are not erased. All original geometry and union code is executed
unchanged, as is its SHA-256 equality test. Unknown subprocess targets fail.

The suite copies the adapter into its existing temporary repository layout
and chooses it for SI20 only. No frozen evidence file was edited. All143
members of the original SI20 manifest were checked after the regression.
The wrapper is an operational successor, not a new arithmetic kernel or audit.

## Bounded validation actually performed

One run of verification/test_si20_portable.py completed in11.093 elapsed
seconds on macOS. TEST_RESULTS.json preserves its output. It:

- reproduces all68 original Windows-style lookup misses using ntpath;
- matches all68 normalized keys to their unchanged manifest digests and
  retains case and parent-path distinctions;
- runs one complete recorded-admission and closed-angle-union check in a
  disposable copy, obtaining JSON exactly equal to the frozen CHECKS.json:
  4854 recorded verdicts and20 complete angle unions;
- rejects a changed header through the actual closure pin-lookup path;
- rejects a changed pin manifest or frozen closure program before execution;
- rejects python -O;
- confirms all143 original SI20 manifest members remain byte-identical.

The positive subprocess cap was90 seconds; each of the four negative checks
was capped at20 seconds. No geometric leaf was traversed, no old geometric
certificate was rerun, and the broad run_checks.py suite was not executed.
The historical7732624-leaf total in the inherited admission JSON refers to
the original recorded proof, not to fresh geometry in this repair test.

Native Windows execution was NOT performed by master. ntpath regression is
not a substitute for that consumer check. No claim is made about a different
checkout whose frozen bytes were altered, for example by newline conversion;
those bytes must still fail their original hashes rather than be normalized.

## Decision and remaining work

Publish the portable adapter and wire it into the suite. Queue B017 revision1
for the next safe Windows intake: one targeted regression, no extra worker,
VM setup, dependency install, full suite or geometric replay. Cap the whole
consumer process at180 elapsed seconds. B016 remains higher priority; do not
interrupt it. Preserve raw exit/stdout/stderr and platform/Python/commit data.
If Windows is unavailable, report that status instead of repeating the macOS
run. Any different failure is a separate technical finding; do not modify
frozen evidence or weaken hash checks to obtain PASS.

P10 stays open as awaiting native consumer validation. A59 and all existing
team tasks remain unchanged; B queue advances to43 with B017. Receipts remain
A44/B35. No new worker start or receipt is inferred. No mathematics is admitted
or withdrawn: 23099/5000 < s17 <= U; full C14, whole k7 and OPT remain open.

## Deutsche Einordnung

Technischer Fortschritt: Der Windows-Pfadfehler erhält einen versionierten
Wrapper; veränderte Eingaben werden weiterhin zuverlässig abgewiesen. Die
gezielte Prüfung auf macOS einschließlich Windows-Pfadsimulation besteht.
Die Prüfung auf einem echten Windows-System bleibt B017 vorbehalten. Kein
neuer mathematischer Ausschluss und keine Schrankenänderung.
