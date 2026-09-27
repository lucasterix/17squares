# W1 ENDGAME – vorab fixierter Pilotauftrag

27.09.2026. Ziel: ausführbare, exakte Übergabe vollständiger geschlossener Masterboxen an den vorhandenen SEMI-E1-Satz, plus adversarial Scopekontrollen. Kein globaler Deckungsclaim, keine neue Schranke, keine schwere Nachrechnung geerbter Endspiele.

Vorab festgelegte Testfamilien:

1. E1-Kernpositionsboxen um die exakte E1-Referenz mit Radien 1/100, 29/1000, 3/100, 31/1000, 1/20; Half-angle-Fenster eng sowie völlig frei [0,1]. Nichtkernquadrate bleiben frei.
2. Getrennte Tests jeweils freier Kernposition, freier Kernorientierung, sowie freier Nichtkernquadrate.
3. Geschlossene Intervallgrenzen und gemeinschaftliche Splitränder: beide Kinder erhalten die gemeinsame Grenze. Inklusion muss für vollständige geschlossene Box gelten.
4. Frame-Winkel nahe beiden äquivalenten Orientierungsendpunkten t=0 und t=1; ein unsplittertes [0,1] darf nicht durch Endpunktprüfung angenommen werden.
5. LP-Referenzoffset-Falle: Positionsabstand wird stets gegen exakte E1-Position geprüft, nicht gegen verschobenen LP-Referenzvektor oder manipulierte Metadaten.
6. Exakter Test der strikten forcing-cell-Bedingungen an rationalen synthetischen Transversalgleichheitsfällen. Ein offener Wortscope darf dessen Abschluss nicht stillschweigend annehmen. Der direkte SEMI-Scope braucht diese zusätzliche Wortvoraussetzung nicht.
7. Negative Guards für fehlende/duplizierte Labels, invertierte Intervalle, freigegebenen Radius0.034 ohne passenden Theoremvertrag, falschen Referenzhash, falschen Containerbereich und behauptetes Winkel-Endpunktfalten.

Metriken: ACCEPTED/REJECTED/UNRESOLVED bezüglich der festen Endspiel-Inklusion (REJECTED niemals UNSAT), Guard-Ablehnungen, Prozess-CPU, Wallzeit, Artefaktbytes und reproduzierbare Hashes. EigeneWrites ausschließlich in diesem Verzeichnis. Erst TASK, danach Implementation, Messung, RESULT. Mastercode anschließend separat auf Anforderung/Verfügbarkeit auditieren.
