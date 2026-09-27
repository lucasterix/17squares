# Externes mathematisches Code- und Coverageaudit des SAT-Zweigpiloten

27.09.2026. **Kein mathematischer Fehler in der geprüften Zweigdeckung oder der bedingten Abstiegslogik gefunden. Alle 154 registrierten Zweige sind OPEN; null von neun primären Boxen geschlossen.** Das ist ein überprüftes negatives Pilotergebnis, kein Minimiererausschluss und kein neuer Packungsbound.

Geprüfte Quellen und SHA-256:

| Quelle | SHA-256 |
|---|---|
| branch_core.py | `55cd5518296f5271fc1b6b3319fa39b6303dba78fca53773038b009fe5747c9e` |
| branch_produce.py | `b6428d2e32dde806f9f54048fc8876516163d7e7c9ee0ff5d901626e45523fa5` |
| branch_check.py | `0651ff8ac00c10afa63095d1df0a5c318187a801bad8006ff57360f5ba618321` |
| branch_controls.py | `faf64c0e6cba5b8b2a1411174b611e4a07ae113c81962bc19248947e25eba18e` |
| BRANCH_FREEZE.json | `c65bba6c7b0ca14016bf4089ffe8b5168316ac19dfc0f56764ccd5680d04c50b` |
| branch_certificates.jsonl | `5ca3261829cac60ed297aa5009010fd7bfacfe2d5a24e0b44c8a632a5d133766` |

Die Freeze-Datei bindet den zuvor unabhängig geprüften Wave1-Checker `435b30e45b32a0c92026a9b7a5cb96778939a6471d0a80858e1ef36d08b56640`, FAMILY `25d6ae260e2bd8ec2b96eaeb50381c532b639172f0c91714a9c91182b886dea9` und Obstruktionen `ffa3cbfc3ef0b054040529bd33e07da96a32ada45aeb080c31761b8b0f7b2718`. Die Quelle der Winkel-/Gradientengeometrie wurde daher nicht stillschweigend gewechselt. Der Produzent bestätigte während der Prüfung, dass die drei primären Pythondateien stabil bleiben.

## Unabhängige Rekonstruktion

`external_branch_scope.py` benutzt eine eigene rationale Intervallimplementierung und importiert weder `branch_core` noch den alten Checker. Es rekonstruiert aus den gepinnten Boxen die vollständigen Vertexintervalle, die gemischten Paare, sämtliche intervallmöglichen Trennstücke, deren kartesische Produkte und sämtliche zu schützenden Wand-/Paarzeilen. Für jeden Zweig wird die Zahl der nach Konditionierung verbleibenden Schutzzeilen unabhängig mit der protokollierten Zahl verglichen. Die gesamten Zeugenstatuslisten sind vollständig, duplikatfrei und ausschließlich OPEN.

| Box | Wahlzahlen je verzweigtem Paar | Vollständige Zweige |
|---|---|---:|
| transit120_wide | 2,2,4,2 | 32 |
| transit420_wide | 2,4,2,2 | 32 |
| basin0_primary | 2 | 2 |
| basin1_primary | 2,4 | 8 |
| basin2_primary | 2,2 | 4 |
| basin3_primary | 2,2 | 4 |
| basin4_primary | 2,2,2,4 | 32 |
| basin5_primary | 2,2,2,4 | 32 |
| basin7_primary | 2,2,2 | 8 |
| Summe | | **154** |

Zusätzliche exakte Kontrollen bestätigen, dass ein tatsächlicher Kantenkontakt seine Trennstücke behält, während eine strikt überlappende achsenparallele Kontrollpose keine gültige Trennung bekommt. Der eigene Rekonstruktionslauf benötigt **2,007349 CPU-Sekunden**. Belege: `BRANCH_EXTERNAL_SCOPE.json` und `external_scope.log`. Dies ist keine neue Solverrechnung und keine unabhängige Wiederholung sämtlicher Gradienten: Die Gradienten wurden im früheren Wave1-Audit analytisch und mit rationaler AD geprüft; hier liegt der Schwerpunkt auf der neu eingeführten Konditionierung.

## Warum die Zweigdeckung vollständig ist

Für ein Paar konvexer Quadrate existieren acht gerichtete SAT-Stücke: vier Kantenrichtungen jedes Elternquadrats. Ein Stück `(a,b,e)` ist durch vier Vertexbedingungen g≥0 beschrieben. Die neue Funktion `make` entfernt es genau dann, wenn wenigstens eine rigorose obere Schranke g.hi<0 ist. Ein an irgendeinem Punkt der Box tatsächlich gültiges Stück kann so nicht entfernt werden. Insbesondere g.hi=0 bleibt enthalten; Kontakte und Gleichheitsfälle werden nicht verloren.

Die Auswahl der zu verzweigenden Paare stammt nur aus der Menge positiver Dualgewichte, die mehrere Stücke desselben Paares benutzen. Diese Auswahl ist eine Heuristik für den Aufwand, keine Vollständigkeitsannahme. Für jedes ausgewählte Paar werden **alle** aktuell intervallmöglichen Stücke aufgenommen, nicht nur die zuvor im Dual vorkommenden. Das Produkt dieser Alternativen deckt jede tatsächlich zulässige Pose: Man wählt für jedes der betroffenen Paare eines seiner gültigen Stücke. Mehrfachdeckungen bei Mehrfachkontakten sind zulässig.

Die nicht verzweigten Paare behalten den alten konservativen Schutz über sämtliche möglichen Stücke. Eine fehlende Dualbezeichnung kann deshalb keinen realen Kontakt aus dem Schutz entfernen. Die Intervalltrigonometrie erfasst die ganzen alten Winkelintervalle; es werden weder Mittelpunktwinkel noch feste Kontaktwörter substituiert.

## Warum die bedingte Zeilenauswahl sound ist

Ein Zweig bezeichnet nur die Menge jener zulässigen Posen, an denen die gewählten Stücke gültig sind. Für seine verzweigten Paare genügt es, die möglicherweise aktiven Vertexbedingungen dieses gültigen Stücks zu schützen. Die anderen Stücke desselben Paares dürfen dann entfallen: Nichtüberlappung ist eine Disjunktion, kein gleichzeitiges Erfordernis aller Trennungen. `active_rows` vergleicht sowohl das ungeordnete Paar als auch die geordnete Stückkennung und entfernt nur Zeilen ungewählter Stücke genau dieses Paars.

Die ursprüngliche Geometrie überspringt ein Paar vollständig, wenn ein Stück über der ganzen Box strikt trennt. Das bleibt sound, selbst wenn ein anderer Zweig gewählt wird: Die bereits strikt vorhandene Trennung bleibt bei hinreichend kleinen Bewegungen erhalten; eine Bewegung muss nicht künstlich in ihrer ursprünglichen SAT-Zweigbeschreibung bleiben.

Alle tatsächlichen Wandbedingungen bleiben geschützt. Künstliche Suchbox-, Gitter- oder Winkelchartwände werden nicht als physikalische Constraints eingeführt. Die Richtung ist weiterhin eine geometrische Winkelgeschwindigkeit ω=dθ/dε; sie darf die Suchbox verlassen. Ldot=−1 und strikt positive Ableitung aller möglicherweise aktiven notwendigen Zeilen geben für jeden zulässigen Punkt des Zweigs einen hinreichend kleinen realen Abstieg. Die Ableitungsschranke am Startpunkt reicht hierfür; eine vollständige Bahn innerhalb der Suchbox wird nicht behauptet.

Nur wenn **jeder** Zweig eines ganzen Elternkastens durch einen gültigen solchen Satz abgeschlossen ist, darf dieser Kasten als NO_MINIMIZER entfernt werden. `fully_closed` verlangt vollständige Deckung, erfolgreiche Prüfungen und `NO_MINIMIZER_BRANCH` für alle Zweige. Leere Ergebnislisten werden ausdrücklich nicht als abgeschlossene Box gezählt.

## Was 0/154 aussagt – und was nicht

Der Produzent fand in diesem Versuch keinen vom exakten Prüfer akzeptierten bedingten strikten Abstiegsvektor. Die Suche benutzt einen begrenzten Geschwindigkeitsbereich, numerische LP-Vorschläge, eine positive numerische Vorschlagschwelle und anschließende rationale Prüfung. OPEN beweist daher weder, dass kein geeigneter Vektor existiert, noch lokale Optimalität, Unbeweglichkeit oder tatsächliche Packbarkeit einer Box. Die ursprünglichen neun Dualobstruktionen betreffen einen anderen, unbedingten Vereinigungs-Zeilensatz und dürfen nicht automatisch auf diese Zweige übertragen werden.

`branch_check.py` prüft hier bei OPEN korrekt nur die registrierte Zweigidentität und Deckung. Deshalb ist „154/154 Prüfungen bestanden“ **keine Aussage über 154 mathematisch ausgeschlossene Bereiche**. Die positive synthetische Kontrolle aus `axis4_loose` zeigt lediglich, dass ein bekanntes Abstiegszertifikat angenommen und vier gezielte Manipulationen verworfen werden; sie gehört nicht zu den neun primären Fällen.

Die Architektur ist somit als vollständige **Verzweigung dieser ausgewählten Paare** überprüft. Sie liefert auf der vorliegenden Testfamilie keinen zusätzlichen globalen oder lokalen Ausschluss. Eine weitergehende Behauptung wäre durch diese Artefakte nicht gedeckt.

Reproduktion der eigenen Scopeprüfung:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 external_branch_scope.py
```

Der eigene Lauf besitzt ein CPU-Limit von 28/30 Sekunden. Herstellerdateien wurden nicht geändert.
