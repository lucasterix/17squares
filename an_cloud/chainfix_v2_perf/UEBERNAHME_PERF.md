# Übernahme-Anleitung fa-perf (B/C/D-exakt) für Cloud/Mac/Server — Entwurf, Zahlen in RESULT.md

**Art der Änderung:** reine Rechenbeschleunigung der Float-Suche in `tbnb.py`-Knoten. Gleiche Zeilen, gleiche LP-Folge,
gleiche Entscheidungen (bitgleich geprüft, siehe RESULT.md §5). Zertifizierung (`tbnb_certify.py` → `exact_class_verify`,
Kleddamag-Integer-Sweep, JS) ist nicht berührt.

## Dateien (Patches gegen `F/code/` = Branch `claude/epic-wozniak-59y8ab`, Stand 30.09. 00:35)
| Datei | Maßnahme | Inhalt |
|---|---|---|
| `kopt.py` | B | numba-Kern `_row_sparse_nb`, `OrbitSystem.row_sparse/rows_sparse` (gleiche Zeile wie `row`, dünn) |
| `capped_lp.py` | B, C, D | `CappedLP.add_rows` (ein `addRows` je Block); Separation intervallweise gruppiert; `true_check` gruppiert + stufenweise |
| `tied_lp.py` | B | `add_rows` in die Methodenliste |
| `tbnb.py` | B, C | Warm-/Startzeilen als ein Block; `lib_eval`-Stride-8 gruppiert (`class_mins_tied_grouped`) |
| `interval_class_lp.py` | C | `sweep_iv` nutzt `boxes_vc` + `sweep_multi_fast` + `legal_point_in_cell_fast` |
| `sweep.py` | C | `fast_boxes2` (numba), `boxes_vc` (Cache je (W, θ, b)), `sweep_multi_fast` (Blattsuche ohne Mehrfach-Push), `legal_point_in_cell_fast` |

## Schalter (Umgebung, Standard = neu; `=0` stellt den alten Weg her)
- `FAST_ROWS=0` – Zeilen einzeln wie bisher (`row` + `addRow`).
- `FAST_SWEEP=0` – alter Sweep (`fast_boxes`, `sweep_multi`, `legal_point_in_cell`, kein Cache). Wird beim Import von `sweep.py` gelesen.
- `FAST_SEP=0` – Separation/true_check/lib_eval wieder klassenweise. Import-Zeit (`capped_lp`) bzw. Aufrufzeit (`lib_eval`).
- `CHECK_HIER=0` – volle Kette in `true_check` wie bisher. Import-Zeit.
- `FAST_EVORD=0` – ohne geteilte Ereignissortierung (dann `sweep_multi_fast` je Klasse). Import-Zeit.
- `BOXC_MAX` (Standard 8) – Größe des (W, θ, b)-Kästen-Caches.

## Ablauf
1. Läufe stoppen (wie Nachtrag 3), die sechs Dateien übernehmen (bzw. `patch -p1` mit den Diffs; `tbnb.py`-Diff berührt nur
   `evaluate`/`lib_eval`, kollidiert textlich nicht mit dem Chain-Fix des Leads in `init_worker`/`fclass`/`_b_of`).
2. Neu starten (Fortsetzung aus `events.jsonl`). Der erste Knoten je Worker kompiliert die neuen numba-Kerne (einmalig ~10–30 s,
   danach Cache in `__pycache__`).
3. Keine neuen Abhängigkeiten.

## Hinweise
- Annahme des Caches: ein an `fs.boxes`/`sweep_iv` übergebenes Gewichts-`dict` wird danach nicht mehr verändert (im Code
  überall erfüllt: W wird je Iteration/Prüfung/Bibliothek neu per Comprehension gebaut). Cache-Schlüssel = Objektidentität
  von W (Referenz wird gehalten, daher keine id-Wiederverwendung).
- Speicher: `BOXC_MAX` Einträge je Prozess (LP-Gewichte < 1 MB je Eintrag; MT23/TT14 ~7 MB je Eintrag).
- Prüfung der Übernahme: `tools/test_identity.py <codedir>` (Bausteine bitgleich) und für einen Knoten
  `tools/bench_node.py base …` / `tools/bench_node.py <neu> …` + `tools/compare.py` (muss `"IDENTISCH": true` melden).
- Chainfix (Lead) und dieser Patch sind textlich unabhängig (geprüft: Patch auf `basefix/tbnb.py` ≡ `sbxfix/tbnb.py`).
