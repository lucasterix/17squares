# Brief — closeout replays (LAUNCH.md after-run checklist step 1)

Each replay worker gets a group of wave-1 directories, committed at `8a8f82d`.
For each directory in your group:
1. Identify every delivered checker and its replay command, from `RESULT.md`,
   `RESOLUTION.md`, `REPORT.md`, `AUDIT.md` and `claim.json` there, and list them.
2. Record the sha256 of every output file the checker writes, BEFORE the run.
3. Run it as `perl -e 'alarm shift; exec @ARGV' 1500 /opt/homebrew/bin/python3 -B <script> [args]`,
   from the directory the replay command expects. Record the exit code,
   the wall time and the last output lines.
4. Compare sha256 after the run: identical or not. If an output differs,
   copy the new version into your own directory under `diffs/`, restore the
   committed version with `/Library/Developer/CommandLineTools/usr/bin/git show 8a8f82d:<path> > <path>`
   (this is the only permitted write outside your directory), and describe
   the difference (for example a timestamp, or a real numerical change).
5. Any checker that fails, hangs past the alarm or needs missing inputs is a
   FINDING. Quote the error exactly.
Write `REPLAY.md` (or `REPLAY.txt` if a `.md` write is refused) in
`closeout/<your-name>/`, with a table: directory | script | command | exit |
seconds | outputs identical | note. Do not judge the mathematics; this is
reproducibility only.
