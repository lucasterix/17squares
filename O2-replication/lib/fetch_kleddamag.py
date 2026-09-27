#!/usr/bin/env python3
"""Fetch the Kleddamag v1.1.0 files needed by items 09 (FOUR-TILT dual checks) and 10 (Kleddamag replay).

The package does NOT redistribute Kleddamag's certificate or receipts. They are downloaded from the original
repository at the pinned commit and verified by SHA-256 (values recorded in phase2/external/kleddamag-v1.1.0/
PROVENANCE.md on the original Mac):

  repository  https://github.com/Kleddamag/17-squares-certified-bound   (MIT, Copyright (c) 2026 Kleddamag and contributors)
  release     v1.1.0, commit 13821ddfa24133a8d796648383464574404d5fa0

Usage: fetch_kleddamag.py WS CACHE_DIR [--local DIR]
  --local DIR   use an existing local copy of the repository tree (same relative paths) instead of downloading
Exit 0 iff every file is present with the recorded SHA-256. Only the Python standard library is used.
"""
import hashlib, os, shutil, sys, urllib.request

COMMIT = "13821ddfa24133a8d796648383464574404d5fa0"
BASE = "https://raw.githubusercontent.com/Kleddamag/17-squares-certified-bound/%s/" % COMMIT
FILES = {  # repository path: sha256
    "LICENSE": "3658a57c304f53d0c2be0009232e3622fab7013a13bebea180cfbe8c7608f31c",
    "README.md": "b3a133e6377934132adb5c58adad34cb2a272adf606f3e60b6f011ea3ad7936f",
    "bounds/4.640020/certificate.json": "5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda",
    "bounds/4.640020/evidence/r464002-global-python.json": "dd2d745afc95f2e0c9264e5aff0d03d3f981901440c434da561e2ecc4c09d083",
    "bounds/4.640020/evidence/r464002-global-js-0.json": "1be1c8d4e1ccb3e2cb61428c50d5c56c0ad975b3823da077f13409d7f39d5a41",
    "bounds/4.640020/evidence/r464002-global-js-1.json": "d8c66192b454b97a64bf11afb3030e5193af858934995964e4c842e7e4d8534f",
    "bounds/4.640020/evidence/r464002-global-js-2.json": "0d2e77f8e75bc89bbaaa82c66bbaaa2e313730014e9c7757e1bf742abb562f93",
    "bounds/4.640020/evidence/publication/python.json": "367083dd65e4eafe5dc9720b1a2cfac0a118e1b69d13ded5dd164e697a5cf0a3",
}
# where the workspace expects them (paths relative to WS), exactly as on the original Mac
PLACE = {
    "bounds/4.640020/certificate.json": ["phase2/S8/s8-kleddamag/data/certificate.json",
                                         "phase2/G/g2-sixtilt-charge/data/kleddamag/certificate.json"],
    "bounds/4.640020/evidence/r464002-global-python.json": ["phase2/S8/s8-kleddamag/data/receipt_r464002-global-python.json"],
    "bounds/4.640020/evidence/r464002-global-js-0.json": ["phase2/S8/s8-kleddamag/data/receipt_r464002-global-js-0.json"],
    "bounds/4.640020/evidence/r464002-global-js-1.json": ["phase2/S8/s8-kleddamag/data/receipt_r464002-global-js-1.json"],
    "bounds/4.640020/evidence/r464002-global-js-2.json": ["phase2/S8/s8-kleddamag/data/receipt_r464002-global-js-2.json"],
    "bounds/4.640020/evidence/publication/python.json": ["phase2/S8/s8-kleddamag/data/receipt_publication_python.json"],
    "LICENSE": ["phase2/S8/s8-kleddamag/data/KLEDDAMAG_LICENSE"],
}


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    ws, cache = sys.argv[1], sys.argv[2]
    local = sys.argv[sys.argv.index("--local") + 1] if "--local" in sys.argv else None
    os.makedirs(cache, exist_ok=True)
    bad = 0
    for rel, want in FILES.items():
        dst = os.path.join(cache, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not (os.path.exists(dst) and sha(dst) == want):
            if local:
                shutil.copyfile(os.path.join(local, rel), dst)
            else:
                url = BASE + rel
                print("download", url, flush=True)
                with urllib.request.urlopen(url, timeout=120) as r, open(dst + ".part", "wb") as f:
                    shutil.copyfileobj(r, f)
                os.replace(dst + ".part", dst)
        h = sha(dst)
        ok = h == want
        bad += not ok
        print("%-58s %s %s" % (rel, h[:16], "OK" if ok else "SHA-256 MISMATCH (expected %s)" % want), flush=True)
        if ok:
            for p in PLACE.get(rel, []):
                d = os.path.join(ws, p)
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copyfile(dst, d)
    print("kleddamag files: %d ok, %d bad (commit %s)" % (len(FILES) - bad, bad, COMMIT))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
