# Unabhängige Prüfung der vereinigten Teilpackungszeugen

27.09.2026. **PASS: alle 70 neuen und alle 51 alten rationalen Packungszeugen sind exakt gültig. Ihre Vereinigung deckt jede Teilmenge der festen 17er-Klassenbelegung mit höchstens neun Labels ab.** Die erste nicht vollständig abgedeckte Arity ist zehn, mit genau zwei fehlenden Teilmengen. Daraus folgt eine Barriere für reine isolierte geometrische Nogoods bis Arity neun bei L=187/40=4,675; keine gemeinsame 17er-Packung und kein neuer s₁₇-Bound.

## Unabhängige Ausführung und Bindung

`union_checker.py` ist ein eigenständiger Prüfer mit Python-Standardbibliothek. Er importiert weder Herstellergeometrie noch Optimierungscode. Seine Vertex-/SAT-Routinen stammen aus dem eigenen zuvor unabhängig eingesetzten Checker. Der neue Lauf prüft alle 121 positiven Zeugen nochmals, ohne frühere positive Statuswerte als Ersatz für Geometrieprüfung zu verwenden. Jeder Quadratvertex muss im Container liegen, jedes Zentrum in seinem geschlossenen Tile. Die vollständigen vier SAT-Achsen werden exakt auf nichtstrikte Trennung geprüft; Berührung ist zulässig. Die rationale Rotation hat exakt Norm eins.

Die Familien stimmen in Labels, räumlichen Tileindizes, Gitterboxen, Winkelklassen und Literalencoding überein. In `family_41.json` wird genau für Klasse 0 der rationale Halbwinkel auf −41/100 geändert; die übrigen t-Werte stimmen mit der ursprünglichen Familie überein. Der neue Wert liegt weiterhin in Klasse 0:

−4143/10000 ≤ −41/100 ≤ −4143/20000.

Damit dürfen Zeugen beider Orientierungswahlen gemeinsam für **dieselbe grobe Winkelklassenzuweisung** verwendet werden. Dass unterschiedliche Unterpackungen unterschiedliche feste Winkel wählen, ist erlaubt: Ein positiver Existenzzeuge braucht nur in seiner vorgeschriebenen Winkelklasse zu liegen. Eine gemeinsame Orientierung oder gemeinsame Zentren aller Zeugen werden nicht behauptet.

| Datei | SHA-256 |
|---|---|
| arity15/FAMILY.json | `dd5a2e6c496cc4c892cef04a50d16dd9ddc51e53dbb389ea62eafa2c24f46a18` |
| arity15/witnesses.jsonl | `4260e45f3df702d699090342e4631c8c6f67ab63e864e169702d04a31e332304` |
| coverage-extension/witnesses.jsonl | `2588f7571fcc849e9544278b02405f1bff30ac8d7a3595be428f0bb601bcbd6a` |
| angle-extension/family_41.json | `849bc576ea3ba1b87f266befaa4742d7bb04f5e0af262ac02ff0a7b5c4dc0e23` |
| angle-extension/witnesses.jsonl | `f921938676ed006cca097145fe565d406b708ed6662a55ee5d004a2140555f95` |
| angle-extension/fifteen_witnesses.jsonl | `7719f7f861358706fc2be57ea6fa08d8f981471ba269ff5900cbc7acdfafaa34` |

Die alte Familie ist zusätzlich fest im Checker gepinnt. Alle Quellen werden am Laufende nochmals auf unveränderte Hashes geprüft. Für die beiden Winkel-Erweiterungsdateien muss jede positive Zeile ausdrücklich `family_file=family_41.json` nennen; bei alten Zeugen wird ausschließlich ihre ursprüngliche Familie verwendet.

## Was geprüft wurde

| Quelle | Alle Zeilen | Exakt geprüfte positive Zeugen | Ohne Geometrieaussage offene Zeilen |
|---|---:|---:|---:|
| Alter Arity15-Lauf | 136 | 51 | 85 |
| Coverage-Erweiterung | 2184 | 12 | 2172 |
| Neuer Sechserzeuge | 1 | 1 | 0 |
| Arity15 mit geändertem Klasse-0-Winkel | 136 | 57 | 79 |
| Summe | 2457 | **121** | 2336 |

Unter den 121 positiven Zeugen gibt es 94 unterschiedliche Labelteilmengen. Mehrere Zeugen derselben Teilmenge sind keine zusätzliche Abdeckungsmasse. Die beiden vollständigen Arity15-Läufe enthalten jeweils alle C(17,15)=136 Gruppen genau einmal. OPEN bleibt offen; es wird insbesondere keine Unmöglichkeit aus einem LP-Fehlschlag abgeleitet.

Vier neue Manipulationskontrollen wurden abgewiesen: Vertex außerhalb des Containers, kollabierte Zentren, t=0 außerhalb der vorgeschriebenen Klasse 0 sowie eine zum Literal widersprüchliche Winkelklasse. Exakte Rand-/Überlappungskontrollen derselben Vertex-/SAT-Routinen liegen zusätzlich im vorangegangenen Arity15-Receipt. Gesamter Aufwand dieses neuen Replays und der vollständigen Coverageberechnung: **1,137638 CPU-Sekunden**. Receipt: `UNION_INDEPENDENT_CHECK.json`.

## Vollständige diskrete Abdeckung

Der Checker markiert direkt alle Teilmengen jeder positiv geprüften Labelmenge. Unabhängig davon bildet er die Hyperkanten als Komplementmengen dieser Labels und prüft für alle **131072** Bitmasken: Eine Maske ist genau dann ungedeckt, wenn sie jede Komplementmenge trifft. Beide Berechnungen stimmen auf jeder Maske überein. Für Arity 0 bis 9 sind sämtliche Teilmengen gedeckt, insbesondere alle C(17,9)=24310 Neunergruppen.

| Arity | Abgedeckt | Noch nicht abgedeckt |
|---:|---:|---:|
| 10 | 19446 | 2 |
| 11 | 12362 | 14 |
| 12 | 6142 | 46 |
| 13 | 2293 | 87 |
| 14 | 585 | 95 |
| 15 | 81 | 55 |
| 16 | 0 | 17 |
| 17 | 0 | 1 |

Die zwei ungedeckten Zehnergruppen sind:

- {1,3,4,7,8,11,12,13,15,16}
- {0,3,5,7,10,11,12,13,15,16}

„Ungedeckt“ bedeutet ausschließlich, dass keine der hier geprüften positiven Obermengen einen Existenzzeugen liefert. Es bedeutet keine geometrische Unzulässigkeit. Ebenso folgt aus zwei zusätzlich gefundenen Zehnerzeugen zwar vollständige Zehnerabdeckung, jedoch nicht automatisch vollständige Elferabdeckung.

## Präziser methodischer Schluss und Aufwärtstransport

Jede positive Literalteilmenge der festen Gesamtbelegung mit höchstens neun Labels besitzt eine reale isolierte Teilpackung. Daher kann kein geometrisches Nogood dieser Arity gültig sein, das diese Teilmenge allein wegen ihrer isolierten Packungsunmöglichkeit verbietet. Die Gesamtbelegung erfüllt jede solche Regel – auch eine hypothetisch vollständige Bibliothek aller dieser Regeln. Korrekte SAT-Ableitung aus dieser Bibliothek und den gewöhnlichen diskreten Zuordnungsbedingungen kann die Belegung deshalb nicht ausschließen.

Ausgeschlossen wird dadurch **nicht** ein kurzes Nogood, das auf einem zusätzlich bewiesenen globalen Nicht-Erweiterbarkeitssatz für 17 beruht. Ebenfalls offen bleiben feinere Positions-/Winkelklassen, höhere Arity, gemeinsame stetige Konsistenzvariablen, globale Kapazitäten, Ladungen und Minimierertheoreme. Diese Unterschiede sind relevant: Die Literalzahl einer beliebigen globalen Klausel allein fällt nicht unter den bewiesenen Satz.

Der in `../arity15/INDEPENDENT_REVIEW.md` exakt bewiesene Zentren-Transport zu L′≥L gilt einzeln für jeden der nun geprüften Zeugen: p′=(1/2,1/2)+((L′−1)/(L−1))(p−(1/2,1/2)). Die Körper selbst bleiben Einheitsquadrate; Klassen und Tileindizes bleiben gleich, Containment und SAT bleiben gültig. Daher besteht die isolierte Neunerbarriere für diese gitterindexierte Familie auch am algebraischen U des Projekts. Dies ist Transport von Existenzzeugen zu größeren Containern, kein unzulässiges Hochheben alter UNSAT-Klauseln.

Reproduktion vom Cluster-Barriere-Ordner aus:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 angle-extension/union_checker.py
```

Der Lauf besitzt ein CPU-Limit von 28/30 Sekunden und verändert keine Herstellerdateien.
