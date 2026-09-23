# EXT461 acquisition record (separate from execution; SOURCE_POLICY.md)

Performed by the Team A spawner on 2026-09-24, with the user's explicit
permission for a full replay. No external code had been executed when this
record was written. External bytes are kept OUTSIDE this repository, in the
spawner scratchpad `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461`.

| Item | Source | Pin | Verified |
|---|---|---|---|
| repository | https://github.com/Kleddamag/17-squares-certified-bound | commit `a499e2c739ce7853fa04c8bcdc85caf1c2b01b37` (tag v1.0.0), MIT | `git rev-parse HEAD` equals the pin |
| certificate | `global-certificate.json` | sha256 `0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec` | 0288aaac680131aa675adb63ea6a67e3d363fcca6061d4c788301da7c5d69cec |
| secondary JS source | https://raw.githubusercontent.com/Guzhou0806/n17-square-packing/32edfd3da78bf80a309398f552b3b602b9c45d6c/certificates/R038/src/exact_parent_side_scan.js | SOURCE_SHA in `prepare_secondary.py` | 63e858e28c4dee40f5763a832e1cfdf1f1fce3a1e5c632d087525bf1ee20ed14 (5594 bytes), fetched manually so that `prepare_secondary.py --source` runs offline |
| Python venv | `/private/tmp/claude-501/-Users-lucas-Documents-famora-QPR/28ca2c11-db8f-41e0-b991-e817e3eb68f8/scratchpad/ext461/.venv` | Python 3.12.13; numpy 2.3.5, numba 0.67.0, llvmlite 0.49.0 (`requirements.txt`), binary wheels only (`--only-binary :all:`) | import check OK |
| Node.js | /opt/homebrew/bin/node | v26.0.0 (the release recorded 25.6.1; a version difference to note) | present |

Commands used:

    git clone https://github.com/Kleddamag/17-squares-certified-bound.git repo && git -C repo checkout a499e2c739ce7853fa04c8bcdc85caf1c2b01b37
    curl -sSfL <URL above> -o exact_parent_side_scan.js
    ~/.local/bin/python3.12 -m venv .venv && .venv/bin/python -m pip install --only-binary :all: -r repo/requirements.txt

Execution happens only after the non-author code inspection
(`../ext461-code/`) approves an offline command plan.
