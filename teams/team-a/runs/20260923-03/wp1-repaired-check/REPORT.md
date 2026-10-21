# wp1-repaired-check: WP-1 against Team B repaired producer 65d74da

- Claim ID / approach family: WP147 (Team B weighted unavoidable points); queue A-20260923-005 deliverable 3.
- Producer and immutable base commit: Team B 65d74da (teams/team-b/runs/20260922-01/wpoint/).
- Status: IN PROGRESS (skeleton; updated after each result).

## Interim results (checkpoint 1)

- Item 1 (pins): `pin_check.py` (own code, git blobs only): 87 checks, 0 failures. Every
  MANIFEST_WP147.json entry (18 files) matches the 65d74da blob in sha256 and bytes, is LF-only,
  and every `committed_at` blob (58f2fd1, d1b700c) has the same hash; the three external
  master entries match at 04b96a7 and 00050cf. wp_verify_v2.py = 67d20201...f068, certificate
  = b91dc884...588f. Manifest itself: sha256 7c4269b4...94fe9 (not self-pinned; pinned by the commit).
- Item 3 (diff): `diff_v1_v2.py` (own code, text/AST only): 18 checks, 0 failures. rlow,
  process_box, init_globals are source- and AST-identical; constants identical; the solve_task
  loop differs only by the node-budget guard (default None, inert), a comment, and a split
  counter; top-level box lists identical for g,tg in 1..20; default minw thresholds identical
  (28147497 at S=48, 7036874 at T=46).

## Interim results (checkpoint 2)

- Item 2 (CLI): `v2_cli_attack.py` (own harness; v2 executed only as the object under attack on a
  sha-checked copy): 105 rows, 0 nonconforming. All nine Team A WP-1 cases, plus resolver f1's
  tenth variant, are rejected with `invalid-option`, exit 2. My own option and certificate fuzzing
  gave no acceptance. Positive controls accept. Information rows: `-h`/`--help`/`--he` exit 0 with
  no VERIFIED line. `--nsq 18` accepts and prints a TRUE claim about s_18. Log files are never
  left in the VERIFIED state on a rejection, a timeout or a crash.
- Item 5 (tex): `tex_check.py`: 40 checks, 0 failures. R1-R5 are present. R6 is handled
  differently, and acceptably. Information items: the orbit structure and the v2 hash are not
  stated in the article itself. There are also two literal wording inaccuracies (W1, W2), analysed below.
