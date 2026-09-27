# Ergebnis: Topologiereduktion Welle 2

Neu bewiesen und im Bericht vollständig begründet:

- Der ausgewählte physische Laststützgraph lässt sich zweifach zusammenhängend wählen: Auch Kontaktpunkte dürfen keinen belasteten Teil vom Container abtrennen.
- Unverzweigte Zweikraftketten bestehen aus A-Körpern (Länge1, Seitennormale, ein Transversaloffset) und D-Körpern (Länge√2, Diagonale). Ihre k einzelnen Winkel werden durch **eine gemeinsame Kettenrichtung** bestimmt. Die A-Offsets, absolute Lage und sämtliche externen Kollisionsbedingungen bleiben erhalten.
- Im gesamten Zielintervall enthält jede Kette höchstens **fünf** Körper. Die vollständige lokale Bibliothek hat **47 gerichtete Wörter einschließlich leer**, bzw. **32 bis auf Leserichtungsumkehr**; 19 verschiedene Längen einschließlich null.
- Reine Wandketten und Kerne ohne Verzweigungskörper mit nur einem hochgradigen Kontaktpunkt sind im ganzen Intervall ausgeschlossen, einschließlich Containerecken.
- Für den verbleibenden Kern gelten höchstens **44 Knoten und 84 Kanten**. Diese verstärkten Zahlen verwenden q₂+2q₃+2q₄≤m zusätzlich zur planaren Eulergrenze.

Exakte eigene Wort-/Spektrumrechnung: 0,025263 CPU-s. 340 Wand-Spektralfälle, null Treffer im Zielintervall. Eine unabhängig geschriebene Rechnung bestätigt die Wortzahlen sogar für [4,66;4,68]. Komponentenwahl, Wandpaarung, Körper-Anheftung und die ursprüngliche Sparse-Stress-Schranke stammen aus G5 und werden als übernommen gekennzeichnet.

**Keine globale Typzählung oder Laufzeitzusage:** Die 47 Wörter zählen Kettenformen, nicht gesamte Packungen. Die geometrischen Restvariablen, alle 17 Körper und vollständige Kernrealisierung bleiben offen. Ein exaktes Sliderbeispiel zeigt, weshalb eine bloße Längenkante diese Bedingungen nicht ersetzen darf. Kein neuer numerischer s₁₇-Wert und kein Server-GO.

Ausführlicher Beweis: `REPORT.md`. Maschinenlesbar: `RESULT.json` und `CHAIN_CATALOG.json`. Unabhängige Nachrechnung: `independent_count.py`, `INDEPENDENT_COUNT.json`; gesonderte Textreview neben diesen Dateien.
