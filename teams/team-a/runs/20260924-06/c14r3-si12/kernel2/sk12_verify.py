"""sk12_verify.py -- c14r3-si12 (Team A run 20260924-06): WRAPPER that runs the non-author kernel of
si20-kernel-check (sk_verify.py / sk_strong.py on kernel/kc_coupled.py + kernel/xa_lib.py, all byte-identical copies,
sha256 in COPIED_SHA256.txt; commit 62e782b7) on the si-12 certificates of this worker.

Disclosed changes (made here, by monkeypatching, the copied files stay byte-identical):
  1. SV.PROD := the c14r3-si12 directory (the certificate root; paths in the pin file are relative to it).
  2. SV.pinned() reads kernel2/INPUTS12_SHA256.txt (sha256 of every header/certificate file used) instead of the
     si-20 pin file.
  3. SV.check_header(): the si-20 test (si == 20 and holes == the si-20 representative) is replaced by the same
     test for si 12 (si == 12 and holes == kernel A's si-12 representative ((0,1),(1,2)), X.hole_orbits()[12][0]).
     Every other header check of the original is kept verbatim (allowed keys, no rank_cut / s1_reduced devices,
     cells in the typed universe computed by the kernel from kernel A's live components, signs, sym01 rule).
Record checking itself is SK.check_record, unchanged (my certificates use only wl, aa, ta; any other device is
UNSUPPORTED there).
Usage (from kernel2/):  python3 sk12_verify.py SHARD NSHARD OUT.jsonl [JOBBASE ...]   (never python -O)"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sk_strong as SK      # noqa: E402
import sk_verify as SV      # noqa: E402

X, KC = SK.X, SK.KC
SV.PROD = os.path.normpath(os.path.join(HERE, ".."))
PINS = os.path.join(HERE, "INPUTS12_SHA256.txt")


def pinned12():
    out = {}
    for line in open(PINS):
        h, rel = line.split()
        out[rel] = h
    return out


def check_header12(hdr):
    for k in hdr:
        if k in ("rank_cut", "s1_reduced"):
            raise KC.Unsupported("header device " + k)
        SK.need(k in SV.HEADER_KEYS_OK, "unknown header key " + k)
    holes = SK.check_holes(hdr["holes"])
    SK.need(hdr.get("si") == 12, "not si 12")
    rep = sorted(X.hole_orbits()[12][0])
    SK.need(sorted(holes) == rep, "holes differ from the si-12 representative")
    cells, signs, strong = hdr["cells"], hdr["signs"], hdr["strong"]
    N = len(cells)
    SK.need(N in (1, 2) and len(signs) == N, "dimensions")
    uni, _ = SK.cell_universe([list(h) for h in holes])
    for c in cells:
        SK.need(c in uni, "cell not in the typed universe " + str(c))
    for g in signs:
        SK.need(g in (1, -1), "sign")
    SK.need(isinstance(hdr.get("sym01", False), bool), "sym01 flag")
    if hdr.get("sym01"):
        SK.need(N == 2 and cells[0] == cells[1] and signs[0] == signs[1], "sym01 needs equal cells and signs")
    return [list(h) for h in holes], cells, signs, strong, N


SV.pinned = pinned12
SV.check_header = check_header12

if __name__ == "__main__":
    SV.main()
