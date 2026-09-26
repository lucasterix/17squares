#!/usr/bin/env python3
"""Hash table of key certificates/checkers for the preprint (p2-s35-preprint).

Reads each listed file under the workspace (read-only), computes SHA-256 and size, looks the path up in the dated
hash record provenance/PROVENANCE_20260926T115006Z.tsv (and, for files created after it, in the MANIFEST.json of the
producing work package), and writes
  src/hash_rows.tex        LaTeX longtable rows (generated; do not edit)
  build/hash_table.json    machine-readable record (path, bytes, sha256, in_record, record_match, manifest_match)
Exit code 0 iff every file exists and every recorded hash (record or manifest) matches.
The independent re-check is tools/verify_hash_table.mjs (Node.js crypto, parses the LaTeX rows).
"""
import hashlib
import json
import pathlib
import sys

WS = pathlib.Path("/Users/lucas/Documents/ChatGPT/maths/17squares-solo")
ROOT = pathlib.Path(__file__).resolve().parent.parent
TSV = WS / "provenance" / "PROVENANCE_20260926T115006Z.tsv"
TSV_SHA = "532877b8312bcac2e2315a6e6eb8e3fad111e2c711ab4b6081a234e7a702444c"

GROUPS = [
    ("Exact data of $E_1$ and the assembled statement", [
        "phase1/shared/e1_exact.json",
        "phase1/A/LOCAL_E1_ASSEMBLED.md",
    ]),
    ("Part I: chart $B'$, cones, moduli (a1b)", [
        "phase1/A/a1b-chartBprime/certs_Bprime.json",
        "phase1/A/a1b-chartBprime/moduli_Bprime.json",
        "phase1/A/a1b-chartBprime/cones_extra_Bprime.json",
        "phase1/A/a1b-chartBprime/rows_exact_Bprime.json",
        "phase1/A/a1b-chartBprime/check_certs_Bprime.py",
    ]),
    ("Part I: Hessian bounds and bootstrap certificates (a2)", [
        "phase1/A/a2-radius/hess_bounds_1_100.json",
        "phase1/A/a2-radius/hess_bounds_1_125.json",
        "phase1/A/a2-radius/hess_signed_1_100.json",
        "phase1/A/a2-radius/hess_signed_1_125.json",
        "phase1/A/a2-radius/bootstrap_eps0_1_d1_100.json",
        "phase1/A/a2-radius/bootstrap_eps0_1_d1_125.json",
        "phase1/A/a2-radius/bootstrap_eps6741_1000000_d1_200.json",
        "phase1/A/a2-radius/bootstrap_eps6741_1000000_d7_1000.json",
        "phase1/A/a2-radius/bootstrap_eps6_1000_d1_125.json",
        "phase1/A/a2-radius/bootstrap_eps337_100000_d1_100.json",
        "phase1/A/a2-radius/bootstrap_eps55_10000_d1_125_hinf101_100.json",
        "phase1/A/a2-radius/bootstrap_eps3_1000_d1_100_hinf101_100.json",
        "phase1/A/a2-radius/bootstrap_2s_eps6741_1000000_d1_125.json",
        "phase1/A/a2-radius/bootstrap_2s_eps6_1000_d1_100.json",
        "phase1/A/a2-radius/check_a2.py",
    ]),
    ("Part I: SAT validity and SLOT confinement (a4, a4b)", [
        "phase1/A/a4-lemmas/sat_validity_mv.py",
        "phase1/A/a4-lemmas/sat_validity_lip.py",
        "phase1/A/a4b-slot-exact/cert_bb_rho0.01_L5.npz",
        "phase1/A/a4b-slot-exact/cert_slot_rho0.01_L5.npz",
        "phase1/A/a4b-slot-exact/check_exact.py",
        "phase1/A/a4b-slot-exact/check2_vertex.py",
    ]),
    ("Part I: independent Node.js checker (A3)", [
        "phase1/A/a3-checker/klib.mjs",
        "phase1/A/a3-checker/e1check.mjs",
        "phase1/A/a3-checker/coresat.mjs",
        "phase1/A/a3-checker/slotcheck.mjs",
        "phase1/A/a3-checker/certcheck.mjs",
        "phase1/A/a3-checker/hessbound.mjs",
        "phase1/A/a3-checker/bootreplay.mjs",
    ]),
    ("Part II: pocket trees, producer and checkers (b3, s3-repairs)", [
        "phase1/B/b3-max-tilt/runs/tree_A.json",
        "phase1/B/b3-max-tilt/runs/tree_B3.json",
        "phase1/B/b3-max-tilt/runs/tree_C.json",
        "phase1/B/b3-max-tilt/runs/tree_D.json",
        "phase1/B/b3-max-tilt/runs/treeNT_A.json",
        "phase1/B/b3-max-tilt/runs/treeNT_B.json",
        "phase1/B/b3-max-tilt/runs/treeNT_C.json",
        "phase1/B/b3-max-tilt/code/pocket_bnb.py",
        "phase1/B/b3-max-tilt/code/exact_identities.py",
        "phase1/B/b3-max-tilt/code/local_lemma.py",
        "phase1/B/b3-max-tilt/code/validity_lemma.py",
        "phase1/B/b3-max-tilt/code/burns_pocket.py",
        "phase1/B/b3-max-tilt/code/burns_general.py",
        "phase2/S3/s3-repairs/b3/check_tree_v2.py",
    ]),
    ("Part II: chain lemma, forcing, Burns remark (b1, b4, s4)", [
        "phase1/B/b1-chain-lemma/check_e1.py",
        "phase1/B/b1-chain-lemma/local_forcing.py",
        "phase1/B/b4-forcing/code/e1word_margins.py",
        "phase2/S4/s4-burns-scout/code/hmin_exact.py",
        "phase2/S4/s4-burns-scout/runs/hmin_exact.log",
    ]),
    ("Source manuscripts of this paper", [
        "phase2/S3/s3-tex/local_e1_v2.tex",
        "phase2/S3/s3-repairs/tex/pocket_theorem_v2.tex",
        "phase2/S3/s3-repairs/tex/chain_lemma_v2.tex",
        "phase2/S3/s3-repairs/tex/forcing_v2.tex",
    ]),
    ("Lower bound 4.640020: external certificate and our re-check (s8)", [
        "phase2/S8/s8-kleddamag/data/certificate.json",
        "phase2/S8/s8-kleddamag/src/engine_a.py",
        "phase2/S8/s8-kleddamag/src/pathb.py",
        "phase2/S8/s8-kleddamag/out/pathA_full_T464002.jsonl",
        "phase2/S8/s8-kleddamag/out/pathB_64.jsonl",
    ]),
]

KNOWN = {  # hashes published by third parties (checked against the file on disk)
    "phase2/S8/s8-kleddamag/data/certificate.json": "5f4f0988acc23b738bdf29ee855b9827cda10fce0e12a7b3a78e6923cc5f8dda",
}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest_lookup(rel):
    """look the file up in the MANIFEST.json of its work-package directory (any ancestor)."""
    p = WS / rel
    for anc in p.parents:
        m = anc / "MANIFEST.json"
        if m.exists() and anc != WS:
            try:
                data = json.loads(m.read_text())
            except Exception:
                continue
            relp = str(p.relative_to(anc))
            found = []

            def walk(x):
                if isinstance(x, dict):
                    pth = x.get("path") or x.get("file") or x.get("name")
                    hv = x.get("sha256")
                    if isinstance(pth, str) and isinstance(hv, str) and (pth == relp or pth == rel or pth.endswith("/" + relp)):
                        found.append(hv)
                    for k, v in x.items():
                        if isinstance(v, str) and len(v) == 64 and (k == relp or k == rel):
                            found.append(v)
                        walk(v)
                elif isinstance(x, list):
                    for v in x:
                        walk(v)
            walk(data)
            if found:
                return found[0], str(m.relative_to(WS))
    return None, None


def tex_path(rel):
    return rel.replace("_", "\\_")


def main():
    tsv_raw = TSV.read_bytes()
    if hashlib.sha256(tsv_raw).hexdigest() != TSV_SHA:
        print("provenance TSV hash mismatch")
        return 2
    record = {}
    for line in tsv_raw.decode().splitlines():
        s, b, p = line.split("\t")
        record[p] = (s, int(b))
    rows, out, bad = [], [], 0
    for title, files in GROUPS:
        rows.append("\\multicolumn{3}{@{}l}{\\textbf{%s}}\\\\" % title)
        for rel in files:
            p = WS / rel
            if not p.exists():
                print("MISSING", rel)
                bad += 1
                continue
            h = sha(p)
            size = p.stat().st_size
            rec = record.get(rel)
            man, manfile = manifest_lookup(rel)
            status = []
            ok = True
            if rec:
                status.append("R")
                ok &= (rec[0] == h and rec[1] == size)
            if man:
                status.append("M")
                ok &= (man == h)
            if rel in KNOWN:
                status.append("P")
                ok &= (KNOWN[rel] == h)
            if not status:
                status.append("-")
            if not ok:
                bad += 1
                print("HASH MISMATCH", rel)
            out.append({"path": rel, "bytes": size, "sha256": h, "in_record": bool(rec),
                        "record_match": (rec[0] == h) if rec else None, "manifest": manfile,
                        "manifest_match": (man == h) if man else None,
                        "published_match": (KNOWN[rel] == h) if rel in KNOWN else None})
            rows.append("{\\scriptsize\\path{%s}} & {\\scriptsize\\texttt{%s}\\newline\\texttt{%s}} & {\\scriptsize %s}\\\\"
                        % (rel, h[:32], h[32:], ",".join(status)))
    (ROOT / "src" / "hash_rows.tex").write_text("% generated by tools/hash_table.py -- do not edit\n" + "\n".join(rows) + "\n", encoding="ascii")
    (ROOT / "build").mkdir(exist_ok=True)
    (ROOT / "build" / "hash_table.json").write_text(json.dumps({"tsv_sha256": TSV_SHA, "files": out}, indent=1))
    n_rec = sum(1 for o in out if o["in_record"])
    print(f"files {len(out)}, in dated record {n_rec}, mismatches/missing {bad}")
    return 0 if bad == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
