"""Lokale Beleg-/Hashübergabe; ersetzt ausdrücklich keinen Geometriereplay."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

S = Path(__file__).resolve().parent.parent
MANIFEST = S / "data/focus_handover_manifest.json"
BATCHES = [
    "data/focus_f11c3_generic33_batch.json",
    "data/focus_f11c3_generic41_batch.json",
    "data/focus_f10c4_generic0b_compressed_batch.json",
    "data/focus_f11c3_general50_complete_batch.json",
]
AUX = "data/focus_f11c3_contained_ancestors_batch.json"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(rel):
    return json.loads((S / rel).read_text())


def checked_batches():
    records, packages = [], []
    for batch in BATCHES + [AUX]:
        d = read(batch)
        digest = sha(S / batch)
        reports = []
        for language in ("python", "js"):
            report_path = batch.removesuffix(".json") + "_" + language + "_verify.json"
            r = read(report_path)
            assert r["status"] == "PASS_EXACT_CLOSED_PROFILE_SUBTREE_BATCH"
            assert r["batch_sha256"] == digest
            assert r["closed_original_nodes"] == len(d["records"])
            assert r["trees"] == d["trees"]
            assert not r["whole_root_closed"]
            for entry, report in zip(d["records"], r["reports"]):
                assert sha(S / entry["tree"]) == entry["tree_sha256"]
                assert sha(S / entry["certificate"]) == entry["certificate_sha256"]
                assert report["certificate_sha256"] == entry["tree_sha256"]
                assert report["original_node_id"] == entry["original_node_id"]
                assert report["whole_original_node_closed"] and not report["open_nodes"]
                leaf = report["leaf_reports"]["r"]
                assert leaf["certificate_sha256"] == entry["certificate_sha256"]
                assert leaf["whole_node_closed"] and not leaf["whole_root_closed"]
                assert sha(S / leaf["outer_cover"]) == leaf["outer_cover_sha256"]
                assert leaf["outer_report"]["certificate_sha256"] == leaf["outer_cover_sha256"]
                assert leaf["outer_report"]["whole_node_closed"]
            reports.append(report_path)
        packages.append(dict(batch=batch, sha256=digest, reports=reports,
                             original_nodes=len(d["records"]),
                             counted_as_new_front_nodes=batch != AUX))
        if batch != AUX:
            records.extend(d["records"])
    assert len(records) == 20
    assert len({(r["family"], r["original_node_id"]) for r in records}) == 20
    return records, packages


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def produce():
    records, packages = checked_batches()
    files = {"RESULT.md", "HANDOVER_FOKUS.md", "CURRENT_STATUS.json", "env.sh", "env_analytic.sh"}
    for pattern in ("*_BEWEIS.md", "tools/*.py", "tools/*.js", "tools/*.sh", "code/*.py", "code/*.js"):
        files.update(str(p.relative_to(S)) for p in S.glob(pattern) if p.is_file())
    for package in packages:
        files.add(package["batch"])
        files.update(package["reports"])
    for optional in (
        "data/actual_mixed_vertical_controls.json",
        "data/general_frame_controls.json",
        "data/quadrant_normalform_controls.json",
        "data/wall_mixed_tilt_negative_controls.json",
        "data/own_redundant_verification_cancellations.json",
        "data/own_redundant_search_cancellations.json",
        "data/focus_manifest_scan_restart.json",
    ):
        if (S / optional).is_file():
            files.add(optional)
    queue = list(files)
    seen_values = set()
    while queue:
        rel = queue.pop()
        path = S / rel
        if path.suffix != ".json":
            continue
        # Vollständige Originalbäume sind unveränderte Provenienzbelege.
        # Ihre fremden Geschwister-Zertifikate werden hier nicht benötigt.
        if rel == "CURRENT_STATUS.json" or rel.startswith("data/focus_sources/"):
            continue
        for value in strings(json.loads(path.read_text())):
            if value in seen_values:
                continue
            seen_values.add(value)
            if len(value) > 4096 or "\n" in value:
                continue
            if not (value.startswith(("data/", "state/", "tools/", "code/", "certs/", str(S) + "/")) or value.endswith((".md", ".sh"))):
                continue
            candidate = Path(value)
            if not candidate.is_absolute():
                candidate = S / candidate
            try:
                own_rel = str(candidate.resolve().relative_to(S))
            except ValueError:
                continue
            if candidate.is_file() and candidate != MANIFEST and own_rel not in files:
                files.add(own_rel)
                queue.append(own_rel)
    entries = [dict(file=p, bytes=(S / p).stat().st_size, sha256=sha(S / p)) for p in sorted(files)]
    timestamp = subprocess.check_output(["date"], text=True).strip()
    out = dict(type="focus_exact_whole_node_handover_manifest_v2", evidence="VERIFIZIERT-EXAKT",
               date_command=timestamp, whole_original_front_nodes_closed=20,
               families={f: sum(r["family"] == f for r in records) for f in ("f11_c3", "f10_c4")},
               additional_overlapping_or_already_closed_nodes=3,
               whole_roots_closed=False, original_g1_closed_test_nodes=0,
               batches=packages, files=entries, file_count=len(entries),
               total_bytes=sum(r["bytes"] for r in entries),
               mathematical_scope="20 lokale ganze Original-Frontknoten; kein Wurzelabschluss",
               hash_check_scope="Integrität und gebundene vorhandene Prüfprotokolle; kein erneuter Geometriereplay",
               runtime_requirements=["vorhandene PY-Umgebung mit NumPy, Numba, SciPy und HiGHS-Imports; rationale Abschlussprüfung", "/opt/homebrew/bin/node; keine JS-Pakete für Abschlussreplay"],
               lp_solver_calls_required_for_final_replay=False,
               search_solver_required_for_replay=False, server_required_for_replay=False)
    MANIFEST.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    return verify()


def verify():
    d = json.loads(MANIFEST.read_text())
    assert d["type"] == "focus_exact_whole_node_handover_manifest_v2"
    assert d["whole_original_front_nodes_closed"] == 20 and not d["whole_roots_closed"]
    for entry in d["files"]:
        path = (S / entry["file"]).resolve()
        assert path.is_relative_to(S) and path.is_file()
        assert path.stat().st_size == entry["bytes"] and sha(path) == entry["sha256"], entry["file"]
    records, packages = checked_batches()
    assert d["batches"] == packages and d["file_count"] == len(d["files"])
    out = dict(status="PASS_FOCUS_LOCAL_FILE_HASHES_AND_BOUND_REPORTS",
               manifest_sha256=sha(MANIFEST), files=d["file_count"], bytes=d["total_bytes"],
               original_front_nodes=len(records), whole_roots_closed=False,
               fresh_geometry_replay_performed=False)
    (S / "data/focus_handover_manifest_verify.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()
    print(json.dumps(verify() if args.verify else produce(), ensure_ascii=False))
