# Übergabe f11_c3 / f10_c4

**VERIFIZIERT-EXAKT:** 31 zusätzliche ganze ursprüngliche Profilknoten:
27 geometrische Ausschlüsse und vier Ladungsabschlüsse. Jeder besitzt
gebundene Klassen, einen Quellsnapshot, Zertifikat-SHA-256 und Python-/JS-
Prüfprotokolle; gewöhnliche Baumsemantik ist ebenfalls geprüft.
**OFFEN:** alle drei vollständigen Wurzeln. Der verlangte vollständige
geometrische Ausschluss ist nicht erreicht.

## Vollständige, aber partielle Wurzelpartitionen

| Wurzel | Teilungen | leere Blätter | geometrische Blätter | Ladungsblätter | offene Verpflichtungen | Python / JS |
|---|---:|---:|---:|---:|---:|---|
| f10_c4 r.0 | 424 | 108 | 10 | 125 | **445** | PASS / PASS, partiell |
| f11_c3 r.1 | 195 | 76 | 6 | 12 | **210** | PASS / PASS, partiell |
| f11_c3 r.2 | 136 | 58 | 10 | 2 | **167** | PASS / PASS, partiell |

Die drei Bäume heißen `state/tree_focus_root_<Familie>_<Wurzel>_final_partial.json`.
`data/focus_root_partial_partitions.json` bindet ihre Hashes und Zählungen.
Die jeweils frischen `<Baumname>_python_verify.json` und `_js_verify.json`
enthalten dieselben geschlossenen und offenen Blätter. Python führt zusätzlich
`tbnb_certify.replay` aus; JS prüft die Teilungssemantik unabhängig.

Die **822 Verpflichtungen** umfassen auch noch nicht übernommene frühere
Float-/SEMI-/g10-Belege. Sie sind keine Behauptung über 822 unterschiedliche
geometrisch harte Konfigurationen. Die vollständige Partition stellt sicher,
dass fehlende Kinder und bislang ungeprüfte Abschlüsse ausdrücklich offen
bleiben. Der Zensus von 801 ursprünglichen offenen Profilen allein war keine
vollständige Wurzelpartition.

136 historische Ladungsbelege sind separat importiert und an ihre Quittungen,
Quellklassen und Einblattbäume gebunden. Ihre nativen Minima wurden hier nicht
frisch nachgerechnet. 242 Frontprofile bestehen den rationalen Wand-Leertest.
Diese Buchführung wird nicht zu den 31 neuen schwierigen Profilabschlüssen
addiert. Profilzahlen und Blattzahlen unterscheiden sich, weil überlappende
Elternabschlüsse beim Wurzelaufbau Nachkommen ersetzen können.

## Neue ganze Profilabschlüsse

Indizes beziehen sich auf `data/focus_open_nodes_census.json`; die langen
Original-IDs stehen vollständig in den Datensätzen.

| Wurzel | Indizes | Zertifikatspaket | Python / JS / Replay |
|---|---|---|---|
| f11_c3 r.1 | 33–36 | `data/focus_f11c3_generic33_batch.json` | PASS / PASS / PASS |
| f11_c3 r.2 | 37–45 | `data/focus_f11c3_generic41_batch.json` | PASS / PASS / PASS |
| f10_c4 r.0 | 0–5 | `data/focus_f10c4_generic0b_compressed_batch.json` | PASS / PASS / PASS |
| f11_c3 r.1 | 50 | `data/focus_f11c3_general50_complete_batch.json` | PASS / PASS / PASS |
| f11_c3 r.1 | 51 | `data/renewed_f11c3_51_batch.json` | PASS / PASS / PASS |
| f11_c3 r.2 | 52, 53 | `data/renewed_f11c3_<Index>_batch.json` | PASS / PASS / PASS |
| f10_c4 r.0 | 97, 109, 110, 176 | `data/renewed_geometry_<Index>_batch.json` | PASS / PASS / PASS |
| f11_c3 r.1 | 160 | `certs/reuse_weight_160_cert.json` | PASS / PASS / PASS |
| f10_c4 r.0 | 310 | `certs/reuse_weight_310_cert.json` | PASS / PASS / PASS |
| f11_c3 r.2 | 527, 528 | `certs/reuse_weight_<Index>_cert.json` | PASS / PASS / PASS |

Geometrische Übertragung benutzt die **BEWIESENE** Klassenenthaltenheit aus
`KLASSENPROFIL_ENTHALTENHEIT_BEWEIS.md` und die vollständige endliche D4-
Auswahlüberdeckung. Geometriekörper werden in jedem frischen Replay vollständig
geprüft; die SAT-Suche ist nicht vertrauenswürdig vorausgesetzt.

Die vier neuen Ladungen bestehen die beiden **nativen** exakten Minimaprüfer.
`data/own_charge_subtrees_bound.json` bindet zusätzlich SHA-256 der nativen
Python-/JS-Berichte und des JS-Eingangs. Der Quittungsadapter prüft Klassen,
strenge Ladungssumme und gewöhnlichen Einblatt-Replay, berechnet aber selbst
keine neuen Klassenminima. Diese Unterscheidung gilt auch für die historischen
Importe.

`data/focus_f11c3_contained_ancestors_batch.json` enthält zwei überlappende
Elternknoten und einen bereits zuvor ausgeschlossenen Knoten. Keiner wird als
zusätzlicher neuer Frontabschluss gezählt. Zensusindex 32 gehört zu f10_c4;
einige ältere Suchdateinamen enthalten irrtümlich f11c3. Maßgeblich bleiben die
gebundenen Klassen und Original-IDs.

## Analytische Sätze und ihre gemessene Wirkung

**BEWIESEN / VERIFIZIERT-EXAKT:** Eckersetzung und lokale Paarnormalformen,
auch gemischte Aufwärtsachsen, schließen die zertifizierten Profilfamilien.
`GEMISCHTE_AUFWAERTSACHSE_BEWEIS.md` enthält sechs rationale Polynome und
142 nichtnegative Bernstein-Koeffizienten für die ausdrücklich angegebenen
Voraussetzungen. Eine universelle Aufrichtbarkeit aller Rahmenquadrate wird
nicht behauptet.

`ECK_WAND_HOHE_NEIGUNG_BEWEIS.md`: Bei einer normalisierten besetzten Ecke
kann ein mid-Wandquadrat mit |tan(θ/2)|≥7/25 nicht im angegebenen Endbereich
liegen. Beide Vorzeichen sind separat exakt ausgeschlossen.

`ZWEI_HOCHGENEIGTE_WANDQUADRATE_BEWEIS.md`: Bei zwei besetzten normalisierten
Wandecken passen höchstens ein mid-Wandquadrat mit |tan(θ/2)|≥2/5 an diese
Wand. In f10_c4 folgt die globale Grenze vier. Für f11_c3 wird nur die
bedingte Ein-Wand-Aussage verwendet. Beide notwendigen Vorzeichenkörper
bestehen Python und JS. Der bestehende Restzensus liefert **0 unmittelbare
Profilabschlüsse** aus dieser neuen Regel.

**NUMERISCH:** Zwei vorhandene feste Gewichte gewinnen durch den gültigen
Eck-Wand-Filter nichts; beide bleiben an der f10_c4-Wurzel negativ in der
Konvention Ladungssumme minus Budget. Eine zusätzliche Optimierung unter der
neuen Vereinigungsdomäne ist damit nicht geprüft.

`HOHLRAUM_KONTRAKTIONSKETTE_BEWEIS.md` definiert exakt die Komposition
notwendiger Winkel-/Lagekontraktionen mit einem vollständigen Ausschluss des
Restprodukts. Der echte Kontrollkörper und sechs Manipulationskontrollen
bestehen beide Sprachen. Der harte freie 17-Quadrat-Körper zu Profil 6 bleibt
nach der zweiten Verfeinerung bei **4 385 geschlossenen / 25 offenen Blättern**;
beide exakten Prüfer bestätigen diesen partiellen Stand. Deshalb darf diese
Kette nicht als vollständiger Profilabschluss verwendet werden.

Read-only untersucht: der fremde Abschluss f10_c2 r.5 PR10L mit regelmäßiger
Auffrischung fehlender Spalten anhand reduzierter Kosten. Seine global gültigen
Gewichte bzw. die verwandter abgeschlossener Wurzeln lieferten vier neue
nativ geprüfte Profilabschlüsse. Die eigenen Versuche verändern keine fremden
Treiber oder Zustände.

## Reproduktion ausschließlich im eigenen Ordner

```sh
source env.sh
"$PY" tools/profile_monotone_batch.py --verify data/focus_f11c3_generic33_batch.json
/opt/homebrew/bin/node tools/verify_profile_monotone_batch.js data/focus_f11c3_generic33_batch.json
"$PY" tools/verify_classprofile_rules.py certs/reuse_weight_160_cert.json "$KLEDDAMAG_SRC/../certificate.json" > logs/redo_reuse160_python.json
/opt/homebrew/bin/node code/verify_box.js certs/reuse_weight_160_cert_js.json certs/reuse_weight_160_js_out.json > logs/redo_reuse160_js.log
"$PY" tools/verify_geometric_subtree.py state/tree_focus_root_f10_c4_r.0_final_partial.json > logs/redo_root_f10c4_python.log
/opt/homebrew/bin/node tools/verify_geometric_subtree.js state/tree_focus_root_f10_c4_r.0_final_partial.json > logs/redo_root_f10c4_js.log
"$PY" tools/focus_partial_handover.py --verify
```

Die übrigen Pakete werden analog mit ihrem ausdrücklich gebundenen Dateinamen
geprüft. Prüfer schreiben ihre JSON-Protokolle selbst; stdout ausschließlich
in getrennte Logs umleiten. Kein Server oder Suchsolver wird für den Replay
benötigt. Nach neu geschriebenen Berichten das v3-Manifest mit
`tools/focus_partial_handover.py` neu erzeugen; CPU-Messwerte verändern Hashes.
Das ältere v2-Manifest ist ein historischer Schnappschuss, kein aktueller Beleg.

`data/focus_partial_handover_manifest.json` bindet die lokalen Abhängigkeiten,
Prüfer, Dokumentation und Berichte per SHA-256. Seine Hash-/Quittungsprüfung
ersetzt ausdrücklich keinen frischen Geometriereplay.

## Fehlender Beweisschritt und Gates

**OFFEN:** Für jeden Restzweig muss eine vollständige Rahmen-, Wandordnungs-
oder Nachbarschaftsüberdeckung bewiesen werden, deren Fälle die Voraussetzungen
der geprüften Normalformen bzw. SEMI-Burns-Fenster erfüllen oder einen anderen
vollständig geprüften Ausschluss besitzen. Ähnlichkeit zu einer Beinahe-Packung
beweist diese universelle Brücke nicht. Die stärkeren lokalen Sätze allein
liefern sie nicht.

Konkret bleiben nach den Ladungsabschlüssen 527 und 528 zwei von drei Kindern
einer mid-Neigungsteilung geschlossen; das dritte, Index 529, liegt vollständig
im niedrigen Band. Der Elternabschluss verlangt zusätzlich seinen Ausschluss.
`state/tree_wallcap_profile529.json` überdeckt dieses dritte Kind mit vier
gewöhnlichen Neigungsteilungen: sechs exakt leere Kinder und ein offenes
Restkind. Beide Prüfer bestehen. Auch die erneute Optimierung vorhandener
globaler Ladungsspalten schließt dieses engere Restprofil nicht; der
vollständige Float-Test liefert UB=2,051442199883 gegen need=2.
`data/reopt_global_529_pilots.json` protokolliert beide gemessenen LP-Piloten.

**G1: nicht erreicht, ursprünglich 0/5 vollständige Testknoten.**
Die neue Nutzerpriorität f11_c3/f10_c4 ändert diese Messlatte nicht rückwirkend.
**G2:** Die gelieferten lokalen ganzen Profile bestehen die exakten Prüfungen;
G2 für die verlangten G1-Teilbäume ist nicht erfüllt.
**G3: OFFEN.** Keine belastbare Hochrechnung auf vollständige Wurzeln; lokale
Such- oder Prüfungskosten sind dafür keine ausreichende Grundlage.

Für Lean sind die rationalen Geometriesätze, die vollständige endliche
D4-Auswahlüberdeckung, die Kompositionsdefinitionen und die Klassen-/Baumbindung
anzubinden. Kein Lean-Prototyp dieser neuen Blattarten wurde hier erstellt.
Die native Ladungsblattart und die gewöhnlichen Teilungen bleiben verwendbar;
für die neuen geometrischen Blattarten sind Definitionen und Gültigkeitsbeweise
im eigenen Ordner abgelegt. Eine belastbare Lean-Aufwandsschätzung bleibt offen.
