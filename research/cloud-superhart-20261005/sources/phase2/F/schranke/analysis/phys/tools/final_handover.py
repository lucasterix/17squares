"""Abgeschlossene Befunde sammeln; keine neue Geometrieprüfung vortäuschen."""
import hashlib
import json
import os
import re
from pathlib import Path

S = Path(os.environ["S"]).resolve()


def read(p):
    return json.loads((S / p).read_text())


def sha(p):
    return hashlib.sha256((S / p).read_bytes()).hexdigest()


records = []
for path in sorted((S / "data").glob("partial_*_replay.json")):
    replay_path = str(path.relative_to(S))
    replay = read(replay_path)
    if replay.get("status") != "PASS_PARTIAL_REPLAY_AND_LEAF_BINDING":
        continue
    assert not replay["full_node_closed"]
    tree_path = replay_path.replace("_replay.json", ".json")
    assert sha(tree_path) == replay["tree_sha256"]
    tree = read(tree_path)
    assert tree["source_node"] == replay["source_node"]
    assert replay["closed_leaves"] == 1
    leaf = replay["verified"][0]
    cert_path = leaf["cert"]
    assert sha(cert_path) == leaf["sha256"]
    base = Path(cert_path).name.removesuffix("_cert.json")
    py_path = f"certs/{base}_verify.json"
    js_path = f"certs/{base}_js_out.json"
    js_input_path = f"certs/{base}_cert_js.json"
    py, js, cert, js_input = map(read, [py_path, js_path, cert_path, js_input_path])
    assert py["status"] == js["status"] == "PASS"
    assert py["certificate_sha256"] == sha(cert_path)
    assert js["certificate_sha256"] == sha(js_input_path)
    assert [c["gamma"] for c in py["classes"]] == [int(g) for g in js["class_minima"]]
    assert py["surplus"] == int(js["surplus"]) == leaf["surplus"] > 0
    assert js_input == dict(cert, normalized_target=cert["target"])
    record = dict(base=base, fam=tree["fam"], source_node=tree["source_node"],
                  certificate=cert_path, certificate_sha256=sha(cert_path),
                  python=py_path, js=js_path, js_input=js_input_path,
                  partial_tree=tree_path, replay=replay_path,
                  exact_seed_surplus_units=py["surplus"],
                  open_sibling_front=replay["open_front"], full_node_closed=False)
    record["state"] = tree["state"]
    record["state_sha256"] = sha(tree["state"])
    pool_path = f"data/{base}_multi_profile.json"
    pool_js_path = f"data/{base}_multi_profile_js_verify.json"
    if (S / pool_path).exists() and (S / pool_js_path).exists():
        pool, pool_js = read(pool_path), read(pool_js_path)
        assert pool["type"] == "partial_multi_profile_cover_v1"
        assert pool_js["status"] == "PASS_BIGINT_PARTIAL_MULTI_PROFILE_COVER"
        assert pool_js["package_sha256"] == sha(pool_path)
        assert pool["certificate_sha256"] == pool_js["certificate_sha256"] == sha(cert_path)
        assert not pool["full_node_closed"] and not pool_js["full_node_closed"]
        assert pool["V"] == pool_js["V"]
        assert pool["covered"] == pool_js["covered"] == len(pool["covered_indices"])
        assert pool["remaining"] == pool_js["remaining"] > 0
        assert pool["min_claimed_surplus"] == int(pool_js["min_surplus"]) > 0
        assert pool["source_snapshot_sha256"] == sha(pool["source_snapshot"])
        record["exact_partial_pool"] = dict(package=pool_path, js=pool_js_path,
            V=pool["V"], covered=pool["covered"], remaining=pool["remaining"],
            min_surplus_units=pool["min_claimed_surplus"])
    records.append(record)

monitor = read("data/own_monitor.json")
by_index = {str(i): 0.0 for i in range(5)}
unassigned = []
for record in monitor["ledger"]:
    match = re.search(r"(?:adaptive_|pool_|robust_|radius[23]_|angular_|persistent_|census_|A|AP)([0-4])", record["label"])
    index = record.get("pilot_index", match[1] if match else None)
    if index in by_index:
        by_index[index] += record["cpu"]
    else:
        unassigned.append(record)
cpu = dict(evidence="NUMERISCH, gemessene Prozess-CPU mit ausgewiesenen Erfassungslücken",
           observed_seconds=monitor["cpu_observed"], observed_by_index_seconds=by_index,
           observed_unassigned_seconds=sum(r["cpu"] for r in unassigned),
           unassigned_processes=unassigned,
           monitor_timestamp=monitor["timestamp"],
           caveat="5-s-Abtastung kann Prozessenden und sehr kurze Prozesse verfehlen. Frühpiloten und direkte Prüfungen sind zusätzlich in den Protokollen gemessen; keine Behauptung einer exakten Gesamt-CPU oder bewiesenen Obergrenze.")
(S / "data/final_cpu_accounting.json").write_text(json.dumps(cpu, indent=2))

pilots = []
for i in range(5):
    p = f"data/final_census_{i}_final.json"
    census = read(p)
    assert census["evidence"] == "NUMERISCH" and not census["full_node_closed"]
    assert census["parent_counts"] == [c["n"] for c in read("data/remote_preflight_snapshot.json")["pilots"][i]["classes"]]
    assert sum(census["worst_counts"]) == 17
    assert [sum(census["worst_counts"][j] for j in group) for group in census["groups"]] == census["parent_counts"]
    witness_margin = max(sum(n*g for n,g in zip(census["worst_counts"],weight["gamma"])) / weight["cost"] - 1 for weight in census["pool"])
    assert abs(witness_margin-census["worst_margin"]) < 1e-12
    assert witness_margin <= 1e-5
    adaptive = read(f"data/adaptive_{i}.json")
    relevant = [r for r in records if r["source_node"] == census["node"]
                and r["fam"] == read("data/remote_preflight_snapshot.json")["pilots"][i]["fam"]]
    pilots.append(dict(index=i, node=census["node"], fam=relevant[0]["fam"],
        numerical_census=p, V=census["V"], numerical_covered=census["covered"],
        numerical_remaining=census["remaining"], pool_size=census["pool_size"],
        worst_relative_pool_margin=census["worst_margin"],
        adaptive_evaluated_profiles=len(adaptive["events"]),
        observed_cpu_seconds=by_index[str(i)], exact_packages=[r["base"] for r in relevant],
        full_node_closed=False))

files = {"RESULT.md", "AUFTRAG.md", "env.sh", "data/final_cpu_accounting.json"}
for record in records:
    for key in ["certificate", "python", "js", "js_input", "partial_tree", "replay", "state"]:
        files.add(record[key])
    if "exact_partial_pool" in record:
        files.add(record["exact_partial_pool"]["package"])
        files.add(record["exact_partial_pool"]["js"])
for pilot in pilots:
    files.add(pilot["numerical_census"])
for pattern in ["tools/*.py", "tools/*.js", "tools/*.sh", "code/*.py", "code/*.js"]:
    files.update(str(p.relative_to(S)) for p in S.glob(pattern) if p.is_file())
for p in ["data/remote_preflight_snapshot.json", "data/SOURCE_STATES_SHA256.txt",
          "data/SOURCE_CODE_SHA256.txt", "data/chord_count_probe.json",
          "data/chord_count_verify_js.json", "data/wall_assignment_probe.json",
          "data/wall_assignment_verify_js.json", "data/pool_negative_controls.json",
          "data/C_localization_probe.json", "data/research_stop.json",
          "data/final_process_status.json", "data/local_delivery_checks.json",
          "data/thread_caps.json", "data/delivery_duplicate_cleanup.json"]:
    if (S / p).exists():
        files.add(p)
for p in (S / "data").glob("exact_union_*.json"):
    files.add(str(p.relative_to(S)))
if (S / "KURZBERICHT.md").exists():
    files.add("KURZBERICHT.md")
hashes = {p: sha(p) for p in sorted(files) if (S / p).is_file()}
unions = []
for path in sorted((S / "data").glob("exact_union_?.json")):
    name = str(path.relative_to(S))
    check_path = name.replace(".json", "_js_verify.json")
    union, checked = read(name), read(check_path)
    assert checked["status"] == "PASS_EXACT_PARTIAL_LIST_UNION"
    assert checked["union_sha256"] == sha(name)
    assert not union["full_node_closed"]
    unions.append(dict(package=name,js=check_path,pilot_index=union["pilot_index"],
        V=union["V"],covered=union["covered"],remaining=union["remaining"],full_node_closed=False))
report = dict(type="superhart_partial_handover_v1", evidence="VERIFIZIERT-EXAKT für Teilzertifikate; NUMERISCH für Poolzählung und CPU; OFFEN für vollständigen Abschluss",
    gates=dict(G1="NICHT_ERREICHT: 0/5 vollständige Testknoten", G2="NICHT_ERREICHT für vollständige Testknoten; Einzelprofile und Teillisten exakt geprüft", G3="NICHT_BELASTBAR nach verfehltem G1"),
    closed_test_nodes=[], full_node_closed=False, all_14_roots_closed=False,
    process_status=read("data/final_process_status.json"),
    pilots=pilots, exact_partial_certificates=records,
    exact_partial_pool_count=sum("exact_partial_pool" in r for r in records),
    exact_partial_list_unions=unions,
    overlap_warning="Überdeckungslisten verschiedener Gewichte überschneiden sich; ihre Größen dürfen nicht addiert werden. Numerische Sechsbandzählungen und exakte Vierbandpakete haben unterschiedliche Grundmengen.",
    cpu_accounting="data/final_cpu_accounting.json", artifact_sha256=hashes,
    recommendation="Keine Skalierung dieser Poolstrategie. Neuer bewiesener geometrischer Einschluss bzw. stärkere Paar-Konsistenz erforderlich; lokale Methode C und Level 2 bleiben offen.")
(S / "HANDOVER.json").write_text(json.dumps(report, indent=2))
(S / "SHA256SUMS.txt").write_text("".join(f"{h}  {p}\n" for p, h in hashes.items()) + f"{sha('HANDOVER.json')}  HANDOVER.json\n")
print(json.dumps(dict(exact_profile_certificates=len(records),
    exact_partial_pools=report["exact_partial_pool_count"],
    full_closed_test_nodes=0, hashed_files=len(hashes),
    observed_cpu_h=cpu["observed_seconds"] / 3600,
    observed_cpu_h_by_index={k:v/3600 for k,v in by_index.items()}), indent=2))
