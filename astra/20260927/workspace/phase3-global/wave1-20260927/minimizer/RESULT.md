# Ergebnis: Minimiererfilter, erste echte Pilotwelle

**Kein Fortschritt auf der primären Unter-U-Familie: 0 von 32 Boxen zusätzlich geschlossen, alle 32 bleiben offen.** Der implementierte Filter erzeugt korrekt überprüfbare Abstiegsbelege in engen historischen Transitboxen, ist in der getesteten Form jedoch zu konservativ für die breiteren Zielboxen. Ein Serverlauf oder ein globaler Optimalitätsclaim wird dadurch nicht gerechtfertigt.

## Vorab eingefrorene Familie und Baseline

`TASK.md` wurde vor der Messung geschrieben. `FAMILY.json` enthält 51 vollständig rational bezeichnete Poseboxen; SHA-256:

`25d6ae260e2bd8ec2b96eaeb50381c532b639172f0c91714a9c91182b886dea9`.

Die primären 32 Boxen haben **L∈[4,669;4,67553]**, also L>4,66001 und strikt unter dem exakt bekannten U. 24 stammen aus zwölf vorab festgelegten historischen Transitdatensätzen mit jeweils zwei nichttrivialen Orts-/Winkelbreiten; acht aus den ersten vorhandenen KKT-Becken. Alle Winkel sind unabhängig frei in ihren rationalen Half-angle-Intervallen. Die Familie ist eine kleine, bewusst schwierige Teilmenge und keine globale Rootdeckung.

Die Baseline prüft ausschließlich sichere geometrische Intervallleerheit: eine stets verletzte Wandrow oder ein Paar, bei dem alle acht Trennkantenstücke unmöglich sind. Sie ist kein leistungsfähiger vollständiger Geometriesolver. Der Vergleich darf daher nicht als Vergleich gegen den besten vorhandenen N4/N5-Solver gelesen werden.

| Eingefrorene Gruppe | Boxen | Baseline leer | zusätzliche NO_MINIMIZER | offen |
|---|---:|---:|---:|---:|
| Primäre Transitboxen unter U | 24 | 0 | 0 | 24 |
| Primäre Beckenboxen unter U | 8 | 0 | 0 | 8 |
| Enge historische Transitkalibrierungen bei eigener Seitenlänge | 12 | 0 | 11 | 1 |
| Enge historische stationäre Becken, einschließlich E1 | 4 | 0 | 0 | 4 |
| Exakte kleine Kontrollen: 2×2, 2×3, lockeres 2×2 | 3 | 0 | 1 | 2 |
| **Gesamt** | **51** | **0** | **12** | **39** |

Die zwölf Transitkalibrierungen liegen in Seitenintervallen insgesamt ungefähr von **4,68123586 bis 4,68361411**, sämtlich oberhalb U. Ihre elf erfolgreichen Blätter sind deshalb kein neuer Ausschluss einer Verbesserung unter U. Die positive lockere 2×2-Kontrolle zählt ebenfalls nur als Funktionskontrolle.

## Was tatsächlich implementiert und exakt geprüft wurde

`checker.py` rekonstruiert mit Python Fraction die Vertex-/Wandgeometrie und alle acht Separationsstücke pro Paar. Ein Stück wird nur verworfen, wenn eine seiner vier Vertexrows auf der gesamten Posebox eine strikt negative obere Schranke besitzt. Alle potentiell aktiven Rows sämtlicher verbleibender Stücke werden geschützt. Uniform strikt getrennte Paare können wegen ihrer positiven Reserve ausgelassen werden.

Der Produzent sucht eine Richtung mit **Ldot=-1**, einschließlich unabhängiger Mittelpunkt- und Winkelgeschwindigkeiten. Jede geschützte Row muss für die ganze Box eine strikt positive rationale Untergrenze ihrer Richtungsableitung besitzen. Dann besitzt jede echte Packung in der Box einen kleinen zulässigen Schritt mit kleinerem L. Die Suchbox darf verlassen werden: künstliche Box-/Kachelwände sind keine geometrischen Nebenbedingungen.

Die Winkelkomponente des Vektors ist **dθ/dε in Radiant**, nicht dt/dε. Der Half-angle-Parameter t dient der exakten rationalen Eingabe und Sinus-/Kosinusintervallrechnung. Der Beweis und diese wichtige Semantik stehen vollständig in `MATH.md`.

HiGHS ist nur Kandidatengenerator. Die exportierten Vektoren sind dyadisch rationalisiert und werden ohne Solver erneut exakt geprüft. Ein unabhängiger Standalone-Lauf `python3 checker.py` akzeptierte alle 51 richtig bezeichneten Records; dabei sind 39 Records ausdrücklich OPEN, keine behaupteten Ausschlüsse. Der Produzent und dieser Checker teilen die Geometriefunktion; sie sind keine unabhängig entwickelten Implementierungen. Ein anderer Agent prüft Code, Mathematik und Replay separat.

Die elf nichttrivialen Transit-Abstiegsbelege haben exakt positive Margen mit Dezimalwerten zwischen ungefähr **0,00889385 und 0,07270873**. Alle vier historischen stationären Kontrollboxen bleiben offen. Die exakt bekannten degenerierten 2×2- und 2×3-Optima bleiben ebenfalls offen; insbesondere wird keine zweite benötigte Stressrichtung unterschoben.

## Die erfolgreichen Transitblätter sind nicht bloß vakuöse Aussagen

Nach dem Hauptlauf wurde ein separat vorab beschriebener, kleiner Zeugencheck ausgeführt (`WITNESS_TASK.md`). Er suchte nur bei zwölf festen rationalen Mittelpunktkonfigurationen und einer festgelegten Liste winziger Dilatationen, ohne die ursprünglichen Boxen zu verändern.

**Für alle zwölf Transitkalibrierungsboxen liegt jetzt eine echte rationale 17-Quadrate-Packung innerhalb der eingefrorenen Box vor.** Zentren, rationaler Half-angle-Parameter und Containerseite wurden exakt gegen alle Wand-/Paarbedingungen geprüft. Sieben Zeugen benötigten keine Dilatation, fünf nur den Faktor 1+10^-9. Somit liegen in den elf erfolgreichen Blättern tatsächlich echte Packungen, die nach dem Satz keine lokalen Minimierer sind. Die zugehörigen Packungszeugen liegen sämtlich oberhalb U; es handelt sich nicht um neue bessere Konstruktionen.

Dateien: `packing_witnesses.json`, `WITNESS_METRICS.json`, `witness.py`.

## Konkrete exakte Negativdiagnose auf den Zielboxen

Nach dem ersten Ergebnis wurde die Folgefrage in `DIAGNOSTIC_TASK.md` registriert: Kann das konservative Vereinen sämtlicher potentiell aktiver Rows selbst schon einen uniformen Abstiegsvektor unmöglich machen?

Für jede der 32 primären Boxen wurde versucht, am rationalen Boxmittelpunkt eine exakt nichtnegative Kombination ihrer geschützten Gradienten zu finden, die e_L ergibt. **In 9 von 32 Fällen gelang ein exakt geprüfter Beleg**, darunter zwei breite Transitboxen und sieben Beckenboxen. Bei den anderen 23 wird kein Obstruktionsclaim erhoben; numerische Solverfehler und fehlgeschlagene rationale Rekonstruktionen bleiben ausdrücklich erfolglos.

Ist `Σ λ_r∇g_r=e_L` mit λ≥0 exakt erfüllt, kann kein Vektor mit Ldot=-1 alle diese Rows strikt verbessern: Sein Skalarprodukt mit der linken Seite wäre positiv, mit der rechten Seite -1. Diese Aussage gilt **ohne jede Geschwindigkeitsbeschränkung**, also nicht nur wegen des beim Produzenten verwendeten Suchcaps |v_k|≤20.

Der Scope ist entscheidend: Der Boxmittelpunkt muss keine echte Packung sein, und die Vereinigung geschützter Rows muss dort kein gemeinsam gültiges aktives Kontaktmodell sein. Dies beweist ein Hindernis des **hier implementierten hinreichenden uniformen Rowtests**, keine Existenz eines Minimierers, keine geometrische Gegenpackung und kein No-go für verzweigte oder punktabhängige Abstiegsrichtungen.

Die neun Belege stehen in `obstructions.jsonl`. `obstruction_check.py` prüft sie erneut mit rein rationaler Standardbibliotheksarithmetik. Alle neun bestehen; nullgesetzte, negierte und gelöschte Multiplikatoren wurden in neun gezielten Negativkontrollen verworfen. Ein späterer Prüfer kann den Code und die konkrete lineare Identität direkt prüfen.

## Manipulationskontrollen und Kosten

Der Hauptchecker bestand **15 Kontrollen**: drei unveränderte erfolgreiche Transitbelege wurden akzeptiert; zwölf manipulierte Varianten wurden verworfen. Manipulationen: umgekehrte Posegeschwindigkeit, fehlender L-Abstieg, nullgesetzte Posegeschwindigkeit und Übertragung desselben Belegs auf die breitere eingefrorene primäre Box. Die letzte Kontrolle prüft direkt den unerlaubten Scopewechsel von enger Kalibrierung zu Unter-U-Zielbox.

| Teil | CPU-s | Wall-s |
|---|---:|---:|
| Produktion aller 51 Records | 19,79 | 19,88 |
| Vollständiger eigener exakter Replay | 15,29 | 15,40 |
| Haupt-Manipulationskontrollen | 4,72 | 5,05 |
| Obstruktionssuche und exakte Rekonstruktion | 26,67 | 27,19 |
| Obstruktions-Replay und Kontrollen | 5,67 | 5,75 |
| Rationale Packungszeugen mit exaktem Check | 3,57 | 3,62 |
| **Gemessene Rechenarbeit gesamt** | **75,72** | **76,89** |

Gemessen sind die ausgeführten Rechenprogramme, nicht die Entwicklungs-/Lesezeit dieses Agenten und nicht der zusätzliche unabhängige Review. Ein schwerer Worker zur Zeit; keine Originaldatei geändert. Produzenten-Peak-RSS etwa **81,6 MB**. Die drei Belegdateien umfassen zusammen **335.081 Bytes**: 8.596 Bytes Hauptrecords, 253.181 Bytes lineare Obstruktionen, 73.304 Bytes Packungszeugen. Alle 39 offenen Zustände einschließlich der 32 primären sind vollständig als `OPEN_STATES.json` exportiert.

Die Baseline-Geometrie benötigte insgesamt 15,72 CPU-s, die numerischen Richtungs-LPs zusammen nur 0,25 CPU-s. Die mangelnde Schließung ist in diesem Pilot daher kein beobachtetes LP-Laufzeitproblem. Auf den 32 primären Fällen verbrauchte der Filter einschließlich Baseline ungefähr 10,65 CPU-s gegenüber 10,43 CPU-s für die Baseline und brachte **null zusätzliche Abschlüsse**.

## Entscheidung

**NO-GO für Produktion mit diesem uniformen Filter als entscheidendem globalen Fortschritt.** Er ist als kleiner korrekt belegbarer NO_MINIMIZER-Leaf implementiert und an echten lockeren Packungen getestet. Seine Breitenrobustheit genügt bisher nicht für die primäre Zielmenge. Es gibt keinen Anlass, einfach mehr Kerne einzusetzen oder weitere ähnliche Transitbeispiele zu sammeln.

Ein nächster eng begrenzter Versuch wäre erst durch einen Mechanismus gegen die konkret belegte Rowcover-Obstruktion begründet: konsequente Falltrennung der tatsächlich gültigen Kontaktstücke, stärkere geometrische Vorverengung oder punkt-/fallabhängige Abstiegsrichtungen. Er müsste auf genau denselben eingefrorenen 32 primären Fällen zusätzliche exakt überprüfbare Abschlüsse liefern, bevor eine größere Familie begonnen wird. Die neun dualen Belege sind direkte adversariale Regressionstests für solche Änderungen.

Maschinenlesbare Zusammenfassung: `metrics.json`. Mathematischer Vertrag: `MATH.md`. Ausgangsauftrag und Scope: `TASK.md`, `FREEZE.json`. Separate unabhängige Prüfergebnisse werden vom Koordinator hinzugenommen; eine Selbstprüfung wird hier nicht als unabhängige Freigabe ausgegeben.

Nachtrag zur nichtmathematischen Checkerhärtung: Der unabhängige Reviewer bemerkte, dass Python -O Assertions deaktivieren könnte. checker.py verweigert deshalb jetzt -O und -OO bereits beim Start; beide Aufrufe wurden mit Exit1 geprüft (`OPTIMIZATION_GUARD.json`). Die Rechenlogik bei normalem Python, Eingaben und Zertifikate sind unverändert.
