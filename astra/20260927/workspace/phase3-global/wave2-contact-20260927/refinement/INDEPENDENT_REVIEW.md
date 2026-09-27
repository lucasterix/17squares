# Unabhängige Endprüfung der adaptiven Verfeinerung

27.09.2026. **PASS: sieben der elf fortgesetzten Originalboxen sind vollständig leer bewiesen.** Alle 158 EMPTY-Blätter wurden unabhängig rational nachgerechnet, einschließlich sechs leerer Teilblätter unter noch offenen Wurzeln. Die vollständige Baumdeckung umfasst 1.305 Knoten. Acht gezielte Manipulationskontrollen bestehen. Es gibt keinen neuen globalen Packungsbound.

Zusammen mit den vorher unabhängig bestätigten 22 Arc-Merge-Abschlüssen sind damit 29 von 32 ausgewählten primären Boxen leer. Offen bleiben transit360_wide, basin0_primary und basin1_primary sowie die zusätzliche vollständige grobe 17er-Klasse bei 187/40. Die 500 offenen Teilblätter verteilen sich auf diese vier offenen Wurzeln; sie wurden nicht als fehlende oder bereits geschlossene Gebiete behandelt.

| Originalfall | Ganze Wurzel | EMPTY-Blätter | Offene Blätter | Produktion CPU-s | Unabhängiger Replay CPU-s |
|---|---|---:|---:|---:|---:|
| transit180_wide | geschlossen | 12 | 0 | 19.046589 | 12.907859 |
| transit300_wide | geschlossen | 1 | 0 | 1.260101 | 1.111871 |
| transit360_wide | offen | 4 | 120 | 55.419472 | 7.295972 |
| transit480_wide | geschlossen | 1 | 0 | 0.912319 | 0.910029 |
| transit540_wide | geschlossen | 24 | 0 | 30.537574 | 16.383530 |
| transit600_wide | geschlossen | 56 | 0 | 27.600503 | 22.385625 |
| basin0_primary | offen | 2 | 124 | 0.751024 | 0.330493 |
| basin1_primary | offen | 0 | 128 | 0.625966 | 0.189096 |
| basin2_primary | geschlossen | 29 | 0 | 1.714521 | 1.299582 |
| basin3_primary | geschlossen | 29 | 0 | 3.460022 | 2.746669 |
| coarse17_full_classes | offen | 0 | 128 | 2.939604 | 0.166303 |

Der unabhängige Lauf benötigt insgesamt **67,055651 CPU-Sekunden**. Davon entfallen 64,764708 auf die exakte Blattprüfung und 0,962233 auf die vollständige Baum-/Domänenprüfung; der Rest enthält Quellenprüfung, JSON-Verarbeitung und Manipulationskontrollen. Die Produktionszeit betrug 144,776242 CPU-Sekunden. Die elf Baumdateien umfassen 17.040.796 Bytes. Instrumentierte Zeiten beginnen nach Imports; sie sind keine vollständige Projektkostenrechnung.

## Domänenbindung und Baumdeckung

Die elf Wurzeln werden nicht lediglich aus der Produktionsbehauptung übernommen. Der Prüfer bestimmt sie als genau das Komplement der 22 unabhängig bestätigten geschlossenen Arc-Merge-Domänen innerhalb der unveränderten ursprünglichen 33er-Familie. Die ursprüngliche Familienhashbindung und der vorherige unabhängige Receipt werden kontrolliert. Die Liste stimmt exakt mit dem Refinement-Freeze überein; sämtliche dort gepinnten Quelldateien werden zusätzlich gehasht.

Für jeden Baum prüft independent_check.py eine eindeutige Wurzel mit exakt den ursprünglichen Mitgliedern und L, eindeutige Knotenkennungen, sämtliche Elternzeiger, genau zwei unterschiedliche Kinder je Split und vollständige Erreichbarkeit ohne Zyklen oder gemeinsam verwendete Kinder. Jede Teilung liegt exakt bei (a+b)/2 mit a < (a+b)/2 < b. Nur das angegebene Winkelintervall des angegebenen Quadrats darf sich ändern; alle Zentrenintervalle, anderen Winkelintervalle und Labels müssen identisch bleiben. Beide geschlossenen Halbintervalle enthalten den gemeinsamen Rand. Damit entsteht eine lückenlose Überdeckung der gesamten ursprünglichen Domäne, unabhängig von der heuristischen Splitwahl.

Jedes EMPTY-Blatt wird danach mit dem bereits separat geprüften eigenen Fraction-Kernel aus arc-merge/independent_check.py rekonstruiert; dessen Hash wird vor dem Laden geprüft. Kein Produzenten- oder Vendor-Modul wird importiert. Insgesamt werden 54.109 innere Disjunktionsknoten, 44.291 strikte Farkasblätter und 267.602 lokal unmögliche ausgelassene Disjunkte bestätigt. Alle gemeinsamen räumlichen Variablen bleiben über sämtliche Paarbedingungen gekoppelt. Exakte Rationalwerte und strikte Widersprüche behandeln Kontaktgleichheiten korrekt.

Eine Wurzel wird genau dann als geschlossen akzeptiert, wenn sämtliche erreichbaren Blätter EMPTY sind und alle zugehörigen Beweise bestehen. Andere erlaubte Zustände bleiben OPEN, einschließlich FLOAT_PACKING_CANDIDATE. Der aktuelle Datensatz enthält keinen solchen Floatkandidaten; eine eigens manipulierte Variante bestätigt, dass dessen Einschleusen in eine ansonsten geschlossene Wurzel die Abschlussbehauptung verwirft. Ein Floatresultat wird weder zum Packungszeugen noch zum Ausschluss umgedeutet.

Die übrigen Negativkontrollen verändern eine Originaldomäne, verschieben einen Mittelpunkt um 10^−20, entfernen eine Hälfte, duplizieren eine Hälfte, erzeugen eine zweite Wurzel, ändern eine nicht zu teilende Kindkoordinate oder fügen ein unerreichbares Blatt ein. Alle werden verworfen. Explizite Exceptions bleiben auch bei Python-Optimierung aktiv.

## Kosten mit zweiter Prüfung

Ein zusätzlicher kurzer, vollständig exakter Arc-Merge-Replay trennt die Kosten der beiden Arme: Baseline 0,935216 CPU-Sekunden, Merged 1,293813; gesamter frischer Replay einschließlich gemeinsamer Verarbeitung 2,238069. Beide revidierten Fallmengen und alle Beweise werden erneut bestätigt. Beleg und ausführbares Skript liegen in ../arc-merge/REPLAY_TIMING.json beziehungsweise REPLAY_TIMING.py.

Addiert man diese zweite unabhängige Prüfung zur gepaarten Produzentenzeit aus Solver und dessen eigener Fractionprüfung, ergeben sich Baseline 4,026251 und Merged 3,411451 CPU-Sekunden. Die gemessene Einsparung beträgt damit **15,27 %**, während die Abschlusszahl 4 → 22 steigt. Die frühere Zahl 31,49 % bezog sich ausschließlich auf Solver plus Produzentenprüfung. Beide Zahlen sind korrekt für ihren benannten Kostenumfang; die zweite ist nicht mehr die passende Gesamtquote, sobald der unabhängige Replay mitzählt. Gemeinsame Imports/Dateiverarbeitung sind diesen Armzeiten nicht zugerechnet.

Merged-Lauf plus dessen unabhängiger Replay plus vollständige Refinement-Produktion plus deren unabhängiger Replay ergeben 215,243344 instrumentierte CPU-Sekunden. Rechnet man stattdessen beide gepaarten Produktionsarme sowie die gemeinsame frische Replayzeit und Refinement zusammen, ergibt sich 219,310923. Frühere Entwicklungsversuche, erste Reviews, der physische Filter und Autorenarbeit sind darin nicht enthalten; diese Werte sind ausdrücklich keine nachträglich behaupteten Gesamtkosten des gesamten Forschungsprojekts.

Die Verfeinerung verändert zugleich die äußere Baumtiefe und die innere Nodegrenze von 512 auf 2048. Die zusätzlichen sieben Abschlüsse dürfen deshalb nicht allein dem Arc-Merge zugeschrieben werden. Zwei davon schließen bereits an der Wurzel mit der höheren Nodegrenze; fünf benötigen die vollständige äußere Zerlegung. Der Pilot zeigt erfolgreiche gekoppelte lokale Ausschlüsse und eine messbare Verbesserung auf dieser Familie, aber keine bekannte Laufzeit für eine vollständige globale Rootdeckung.

## Reproduktion und Quellen

`python3 independent_check.py` aus diesem Ordner prüft die komplette eingefrorene Fortsetzung. INDEPENDENT_CHECK.json enthält alle Quellhashes, die pro Originalwurzel getrennten Deckungs-/Proofzeiten, exakte minimale Farkasmargen und die Kontrollresultate. Für den kurzen Armkostenlauf: `python3 ../arc-merge/REPLAY_TIMING.py`. Originale Produzentenartefakte wurden nicht verändert.
