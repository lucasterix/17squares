# Portability rename by the Team B spawner (2026-09-24)

The checker wrote `inputs/aux/e1v.json`. On Windows, `aux` is a reserved device
name, so Git could not index the path. The spawner renamed only the directory:
`inputs/aux/` became `inputs/aux_e1v/`. It then updated the two references to
match: `INPUTS.json` line 6 and `r1_check.py` line 37.

- File bytes are unchanged. `e1v.json` still has sha256 `80517f41…0c70`, identical
  to `research/master/spatial-structure-20260924/inputs/e1v.json`.
- The checker's original `r1_check.py` had sha256 `796a85dc…399c` and the original
  `INPUTS.json` had `ef46f8ff…2b15`. Each differs from the committed version only in
  that one path segment.
- Replay after the rename: `python r1_check.py` gives `R1 CHECK DONE`, and
  `R1_CHECK.json` is byte-identical to the checker's output.
