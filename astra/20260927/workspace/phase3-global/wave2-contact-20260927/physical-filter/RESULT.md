# Physischer Kontaktfilter: vollständiger 32-Boxen-Pilot

27.09.2026. Beide Vergleichsarme schließen **0 von 32 primären Boxen**. Der neue Filter reduziert die benötigte äußere Generatormenge von 3.449 auf 2.793 Zeilen, also um 656 (19,02 %), liefert mit dem getesteten konstanten Geschwindigkeitsvektor aber kein neues NO_MINIMIZER_CONE-Zertifikat. Es gibt keinen neuen globalen Abschluss und keine neue Schranke.

Alle 32 vorregistrierten primären Boxen wurden getestet. Hinzu kommen sechs Erhaltungskontrollen, die in beiden Armen OPEN bleiben, und die positive Kontrolle axis4_loose, deren Kegelausschluss in beiden Armen exakt bestätigt wurde. Die vier historischen stationären Becken werden dabei nicht zu bereits bewiesenen Optima erklärt. Insgesamt wurden 78 Datensätze für 39 Boxen erzeugt. Die vollständige Liste und die Quellenbindung stehen in TASK.md und FREEZE.json.

| Vergleich | Primäre Boxen | NO_MINIMIZER_CONE | EMPTY | OPEN | Primäre Zeilen |
|---|---:|---:|---:|---:|---:|
| Alter Zeilenverband, schwacher Kegeltest | 32 | 0 | 0 | 32 | 3.449 |
| Physisch gefiltert, gleicher Kegeltest | 32 | 0 | 0 | 32 | 2.793 |

Die Produzentenrechnung benötigte 11,635 CPU-Sekunden bei einem Worker und 81.379.328 Bytes maximalem RSS. Davon entfielen 10,427 CPU-Sekunden auf die gemeinsame Geometrie und 0,802 auf den zusätzlichen Filter. Die numerischen LPs kosteten 0,163 beziehungsweise 0,151 CPU-Sekunden. Daraus folgt kein nachgewiesener Geschwindigkeitsvorteil: Der Zusatzfilter ist in diesem kleinen Pilot teurer als die gesparte LP-Zeit. Seine Wirkung ist eine sicher kleinere Generatorüberdeckung.

Der Filter verwirft eine möglicherweise aktive Vertex-an-Kante-Zeile nur, wenn eine der vier gerichteten Flächenprojektionen des Vertex auf das andere volle Quadrat eine rationale Intervalluntergrenze strikt größer als 1/2 hat. Wände bleiben erhalten. Mischungen verschiedener gültiger SAT-Stücke desselben Paars sind erlaubt und für die physische Kontaktzerlegung erforderlich. Der genaue notwendige Kegelsatz und die Gleichheitsbehandlung stehen in MATH.md; der verwendete physische Kontaktkomplexsatz ist durch FREEZE.json gepinnt.

Ein Zertifikat wäre ein rationaler Vektor mit v_L = −1 und nichtnegativen unteren Dotproduktgrenzen für alle verbliebenen Generatorintervalle. Das widerspricht der notwendigen Darstellung e_L als nichtnegative Linearkombination physischer Kontaktgradienten. Es ist kein behaupteter direkter Bewegungspfad. OPEN bedeutet nur, dass der begrenzte numerische Vorschlagssucher mit exakter Nachprüfung keinen solchen Vektor geliefert hat. Weder seine Nichtexistenz noch die Existenz eines Minimierers ist bewiesen. Insbesondere bleibt eine korrelationsbewusste oder ortsabhängige Vektorfamilie als anderer Test offen.

Die Produzenten-unabhängige Nachrechnung mit gemeinsamer Geometrieroutine bestätigt 78/78 Datensätze in 10,942 CPU-Sekunden. Der externe Prüfer rekonstruiert rationale Intervalle, Trigonometrie, Paargeometrie und Wände ohne Import von core.py oder vendor: ebenfalls PASS für 39 Boxen und 78 Datensätze in 9,014 CPU-Sekunden. Beleg: ../review/INDEPENDENT_PHYSICAL.json. Das bestätigt die Implementierung im mathematisch beschriebenen Scope; es ersetzt keine formale Prüfung des Kontaktkomplexsatzes.

Die 13 eigenen Kontrollen bestehen. Sie prüfen insbesondere einen tatsächlich entfernten Phantomvertex, echte Kontaktsegmentendpunkte beider Vertex-Eigentümer, Wandterme, akzeptierte exakte Null, verworfene negative Abweichung −10^−20, falsches v_L, falsche Dimension, falsche Bindung und ungültige rationale Eingaben. Ein tatsächliches einquadratisches Minimum lässt den reinen Schrumpfvektor nicht zu.

Der optionale Export physical_features.json enthält sämtliche 3.175 physischen Zeilen aller 39 Boxen mit Normalen-, absolutem Kontaktpunkt- und Momentintervall. Er wurde separat für einen korrelationsbewussten Folgetest erzeugt, kostet 11,638 CPU-Sekunden und 6.851.754 Bytes. Die Zertifikatsdatei hat 32.403 Bytes. Die bisher instrumentierte Summe aus Produktion, eigenen Kontrollen, beiden Replays und Export beträgt 43,234 CPU-Sekunden. Die Timer beginnen nach Imports und enden vor finaler Serialisierung; Autorenarbeit und zusätzliche externe Kontrollen sind darin nicht enthalten. metrics.json trennt verschachtelte Produktionszeiten von addierbaren Phasen.

Reproduktion aus diesem Ordner:

```sh
python3 checker.py
python3 controls.py
python3 ../review/independent_physical.py
```

Nur die erneute numerische Produktion braucht NumPy/SciPy, den vorhandenen SciPy-Interpreter aus baseline-solo/phase1/venv; die Checker verwenden die Standardbibliothek. Vor einer Neuproduktion sollten die eingefrorenen Receipts kopiert werden, da produce.py seine lokalen Resultate überschreibt. MANIFEST.json bindet den finalen eigenen Artefaktstand; originale Wave1-Dateien wurden nicht verändert.
