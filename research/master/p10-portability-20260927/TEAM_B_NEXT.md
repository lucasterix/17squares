# B017 revision1: native Windows P10 consumer check

At the next safe intake, after higher-priority B016 work, use an already
available Windows checkout at the published master commit. The spawner or an
already available reviewer runs once, without a new worker:

    python verification/test_si20_portable.py

Limit the entire process to180 elapsed seconds. Use Python without -O; the
test intentionally launches one -O negative control. Retain exact command,
master commit, platform/Python version, exit code, stdout and stderr. Success
requires native_windows_executed=true, all four rejection controls, all68
normalized keys and positive_result_equals_frozen=true. Never edit frozen
inputs or suppress hash mismatches. No full suite or geometric leaf replay.

If no Windows machine is available, record that fact and wait; no setup,
download, macOS repeat or budget reset. If it fails or times out, stop and
report the first exact failure. Do not interrupt running workers. Acknowledge
queueB43 and B017r1 only when actually read; current confirmed receipt isB35.
A030/A031/B016, existing tasks and all construction STOP rules are unchanged.
