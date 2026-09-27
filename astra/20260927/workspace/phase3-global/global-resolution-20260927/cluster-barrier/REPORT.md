# Exakt geprüfte Grenze isolierter Teilgruppen bis Größe neun

Stand 27.09.2026. Dies ist ein Satz über eine bestimmte globale Sucharchitektur, keine neue Schranke für s₁₇ und kein Gegenbeispiel gegen die Bidwell-Packung.

## Ergebnis

Eine explizite Zuweisung von17 Quadraten zu17 unterschiedlichen Zellen eines6×6-Mittelpunktrasters und vier Halbwinkelklassen hat folgende Eigenschaft:

- Bei L=467/100=4,67 ist jede ihrer2380 Viererprojektionen als echte Teilpackung realisierbar.
- Bei L=187/40=4,675 ist **jede ihrer24310 Neunerprojektionen** als echte Teilpackung realisierbar. Damit sind auch alle kleineren Projektionen realisierbar.
- Dieselben Aussagen gelten durch den unten bewiesenen Transport jeweils für alle größeren Seitenlängen, insbesondere von4,675 bis zum Kandidaten U≈4,675530093604551.

Die unabhängige Neunerprüfung benutzt121 exakt rationale Zeugen auf94 unterschiedlichen Teilmengen. Die Teilgruppen dürfen verschiedene Zentren und Winkel besitzen. Sie ergeben ausdrücklich **keine gemeinsame17er-Packung**.

Folgerung: Eine noch so vollständige Sammlung von Konfliktklauseln, die allein die geometrische Unmöglichkeit **isolierter Teilpackungen mit höchstens neun dieser groben Klassenliterale** bescheinigt, kann diese Gesamtzuweisung bei L∈[4,675,U) nicht ausschließen. Auch beliebig lange logische Folgerungen ausschließlich aus solchen Klauseln ändern das nicht: Die Zuweisung erfüllt schon jede Ausgangsklausel.

Das ist kein Satz gegen beliebige kurze globale Klauseln. Ein globaler Beweis der Nichterweiterbarkeit auf17 Quadrate könnte auch eine kurze Klausel rechtfertigen, obwohl die isolierte Teilpackung existiert. Ebenso wenig ausgeschlossen sind feinere Zellen, gekoppelte stetige Positionen, größere Gruppen, globale Ladungs-/Kapazitätsbedingungen, konsistente Momentenbedingungen oder universelle Minimierersätze. Insbesondere folgt keine Untergrenze für den notwendigen Grad einer SOS-Hierarchie.

## Wie die Aussage geprüft wurde

`FAMILY.json` beziehungsweise `arity15/FAMILY.json` fixieren die Zellen und Winkelklassen. Die ersten Winkel stammen aus einer E1-Referenz und wurden rationalisiert. Ein LP schlägt lediglich Zentren vor. Akzeptanz verlangt danach rationale Prüfung aller Containerwände, Zentrenintervalle und SAT-Nichtüberlappungen der vollständigen Einheitsquadrate. Ein gescheiterter LP oder ein fehlender Zeuge heißt OPEN.

Die zweite Implementierung importiert keinen Hersteller. Sie baut die vier rationalen Eckpunkte jedes Quadrats selbst auf und prüft Wandbedingungen, Klassenmitgliedschaft und Trennung an sämtlichen relevanten Polygonachsen. Die Coverage wird über alle2^17=131072 Labelmasken vollständig geprüft, zusätzlich mit einem unabhängigen Hypergraph-/Vertexcover-Rechenweg. Mutations- und Randkontrollen sind in den unabhängigen Prüfdateien enthalten.

| Registrierter Versuch | Versuche | Exakte Teilpackungszeugen | Gemessene Hersteller-CPU |
|---|---:|---:|---:|
| Alle Vierer bei4,67 |2380|2380|17,396s|
| Alle Fünfzehner bei4,675, erstes Winkelprofil |136|51|10,638s|
| Absteigende Ergänzung bisher ungedeckter Gruppen, gleiches Profil |2184|12 Vierzehner|89,741s|
| Fehlender Sechser, neues Winkelprofil |1|1|siehe angle-extension/PRODUCTION.json|
| Alle Fünfzehner, neues Winkelprofil |136|57|10,012s|

Das erste Winkelprofil allein deckt alle Gruppen bis Größe5. Die absteigende Ergänzung verbessert diese vollständige Arity nicht. Der danach registrierte Winkeltest liefert sofort bei t=-41/100 in der unveränderten negativen Winkelklasse den fehlenden Sechser. Das gleiche neue Profil liefert57 weitere Fünfzehnerzeugen. Erst die **Vereinigung** der exakt geprüften Zeugen beweist die vollständige Neunerdeckung. Aus den85 offenen Fünfzehnern des ersten Laufs wird zu keinem Zeitpunkt Unmöglichkeit gefolgert.

Unabhängige Replays: Viererfamilie1,146612CPU-s; erste Fünfzehnerfamilie0,577607CPU-s; alle121 Vereinigungszeugen mit vollständiger Maskendeckung1,137638CPU-s. Die Timer messen die jeweilige Prüf-/Produktionsarbeit; Interpreterstart und Quellenlektüre sind darin nicht enthalten. Dies sind keine Laufzeitmessungen eines Globalbeweises.

## Vollständige Abdeckungszahlen der vereinigten Zeugen

| Gruppengröße | Alle möglichen Gruppen | Durch exakten Zeugen als Teilmenge abgedeckt | Ohne Zeugen in dieser Bibliothek |
|---|---:|---:|---:|
|5|6188|6188|0|
|6|12376|12376|0|
|7|19448|19448|0|
|8|24310|24310|0|
|9|24310|24310|0|
|10|19448|19446|2|
|11|12376|12362|14|
|12|6188|6142|46|
|13|2380|2293|87|
|14|680|585|95|
|15|136|81|55|
|16|17|0|17|
|17|1|0|1|

Die beiden noch nicht belegten Zehnergruppen sind {1,3,4,7,8,11,12,13,15,16} und {0,3,5,7,10,11,12,13,15,16}. Sie sind damit weder bewiesen unmöglich noch als nächste notwendige Konflikte identifiziert. Ein weiterer Suchlauf wäre ein neues Experiment. Die hier bewiesene vollständige Grenze ist9.

## Warum die Barriere zum größeren Container transportiert

Sei eine Teilpackung im Container [0,L₀]² mit L₀>1 gegeben. Für L≥L₀ setze α=(L−1)/(L₀−1)≥1 und verschiebe ausschließlich die Zentren durch

c′=(1/2,1/2)+α(c−(1/2,1/2)).

Orientierung und Seitenlänge jedes Einheitsquadrats bleiben unverändert. Sei h seine Halbausdehnung in x- oder y-Richtung. Es gilt h≥1/2. Ein unterer Wandabstand d≥h wird zu d′=1/2+α(d−1/2)≥h. Der obere Wandabstand L₀−c transformiert nach exakt derselben Formel, weil L=1+α(L₀−1). Daher bleiben alle vier Containerwände erfüllt.

Ein relativer Zentrenvektor wird mitα skaliert. War n eine trennende Achse mit n·(cⱼ−cᵢ)≥hᵢ(n)+hⱼ(n)>0, bleibt diese Ungleichung nach Multiplikation der linken Seite mitα≥1 erfüllt. Somit bleiben sämtliche Quadratpaare ohne innere Überlappung.

Schließlich bleibt (c−1/2)/(L₀−1)=(c′−1/2)/(L−1). Die normierten6×6-Zellen ändern ihren Index deshalb nicht; die Orientierungsintervalle ändern sich überhaupt nicht. Der Transport beweist die behauptete Gültigkeit für alle größeren L, ohne die Einheitsquadrate zu skalieren.

Die Transportrichtung gilt für **Machbarkeitszeugen**. Unmöglichkeitsklauseln bei4,67 werden dadurch nicht nach4,675 oderU transportiert.

## Konsequenz für die nächste globale Strategie

Die frühere Idee, eine überschaubare vollständige Dreier-/Viererbibliothek aufzubauen und dadurch automatisch den Globalmaster zu schließen, hat jetzt ein konkretes exakt bestätigtes Gegenmodell. Auch eine bloße Vergrößerung auf isolierte Gruppen bis9 behebt dieses Gegenmodell bei4,675 nicht. Eine vollständige9er-Bibliothek des ganzen36-Zellen-/4-Winkelraums hätte schon C(36,9)·4^9=24679095992320 formale Einträge und würde trotzdem diesen Kandidaten erhalten.

Der zielführende Unterschied muss deshalb mathematisch sein: Ein gemeinsamer Zustand muss beim Zusammenfügen dieselben Quadrate an denselben Positionen und mit denselben Winkeln verwenden, oder eine zusätzliche globale notwendige Bedingung muss ihre Nichterweiterbarkeit zeigen. Erfolgreiche getrennte Teilpackungen dürfen dabei nicht als gleichzeitig realisierbar behandelt werden. Der Satz sagt präzise, welche verlorene Information die bisherige grobe Konfliktarchitektur nicht zurückgewinnt. Er behauptet nicht, dass die korrigierte Architektur bereits einen kleinen Suchbaum besitzt.

## Belege

- `INDEPENDENT_CHECK.json`, `INDEPENDENT_REVIEW.md`, `independent_check.py`: vollständige Viererprüfung.
- `arity15/INDEPENDENT_CHECK.json`, `arity15/INDEPENDENT_REVIEW.md`, `arity15/checker.py`: erste Fünfzehner und vollständige Downward-Coverage.
- `coverage-extension/TASK.md`, `coverage-extension/PRODUCTION.json`: vorab begrenzte Ergänzung mit ehrlichen OPEN-Ergebnissen.
- `angle-extension/TASK.md`, `angle-extension/PRODUCTION.json`, `angle-extension/FIFTEEN_PRODUCTION.json`: registrierte Winkelversuche.
- `angle-extension/UNION_INDEPENDENT_CHECK.json` und `angle-extension/UNION_INDEPENDENT_REVIEW.md`: unabhängiger Abschluss der Neunerbarriere.
