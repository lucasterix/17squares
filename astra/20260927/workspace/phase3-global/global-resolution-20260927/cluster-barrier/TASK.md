# Globale Architekturdiagnose: vollständige kleine Konfliktbibliothek

Vor erster Messung festgelegt. Ziel L=467/100. Aus der vorhandenen E1-Referenz wird eine einzige Belegung von17 verschiedenen Tiles im6×6-Grid und vier rationalen Winkelklassen abgeleitet. Dies ist ein diskreter Kandidat, keine behauptete17er-Packung. Seine Domäne wird vor den Solveraufrufen eingefroren.

Prüfe sämtliche C(17,4)=2380 Viererunterklassen. Suche für jede vier echte geschlossene Einheitsquadrate in ihren zugewiesenen Mittelpunkttiles und Winkelklassen im Container[0,4.67]². Ein LP bei festen rationalen Halbwinkelwerten erzeugt nur Vorschläge; danach werden alle Eck-/Supportbedingungen und SAT-Nichtüberlappung mit Fraction exakt geprüft. Ein ungefundener Zeuge bleibt offen und gilt nicht als unmöglich. Höchstens15CPU-Minuten, ein Worker, nurMac.

Falls alle2380 Zeugen existieren, sind auch sämtliche kleineren Projektionen realisierbar. Dann kann keine noch so vollständige Sammlung gültiger Verbote auf höchstens vier genau diesen Tile-/Winkelliteralen den gesamten17er-Kandidaten verwerfen. Beliebig langes SAT-Schlussfolgern allein ändert dies nicht: Die konkrete Gesamtzuweisung erfüllt jedes solche gültige Verbot. Dieser Schluss betrifft genau diese Auflösung und diesen Nogood-Typ, nicht feinere Klassen, zusätzliche stetige Konsistenzvariablen, größere Cluster oder globale Ungleichungen. Insbesondere beweisen individuell realisierbare Vierergruppen keine gemeinsame17er-Packung.

Bei Erfolg unabhängiger Replay aller Zeugen und gezielte Manipulationskontrollen vor Promotion. Keine Veröffentlichung, keine Lean-Arbeit, Originale unverändert.

## Präzisierung des logischen Gültigkeitsbereichs nach unabhängiger Prüfung

„Gültige Verbote“ im vorstehenden Absatz meint ausschließlich Verbote, deren Begründung die Unmöglichkeit der **isolierten Teilpackung** in den betreffenden Klassen ist. Eine kurze Klausel kann sehr wohl aus einer globalen Nichterweiterbarkeit auf17 Quadrate folgen, obwohl die isolierte Teilpackung existiert. Solche global begründeten kurzen Klauseln sind durch diesen Satz nicht ausgeschlossen. Diese Präzisierung ändert weder die eingefrorene Familie noch das Testverfahren oder die Geometriezeugen.
