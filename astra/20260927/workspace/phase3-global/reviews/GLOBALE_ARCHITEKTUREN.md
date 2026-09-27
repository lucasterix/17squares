# Globale Architekturen: Entscheidungsvorlage für die nächste Beweisphase

27. September 2026. Unabhängiger Astra-Mathematikreview. Originale und Snapshot unverändert gelesen; keine teuren Replays. Lean und Publikation sind gemäß dem neuen Auftrag zurückgestellt. Dieser Bericht bewertet den Weg zu einem vollständigen **internen mathematischen Beweis** samt überprüfbarer Rechenzertifikate. Die Zertifikatsprüfung ist Teil dieses internen Beweises, keine vorgezogene Publikationsarbeit.

## Urteil und Reihenfolge

**Es gibt derzeit keinen nachgewiesen praktisch kalkulierbaren globalen Optimalbeweis.** Am stärksten begründet ist ein gemeinsamer hierarchischer SAT/PB-Master, der Konflikte über räumliche und winkelbezogene Teilmengen wiederverwendet und sicher in lokale Endspiele übergibt. Ein zusätzlicher Minimiererfilter mittels Kontaktkräften beziehungsweise zertifizierter Abstiegsrichtungen hat eine solide mathematische Grundlage und sollte als konkurrierender globaler Modus erprobt werden. Eine dritte, wesentlich weniger entwickelte Möglichkeit ist die exakte räumliche Variablenelimination mit Trennstreifen. Sie erhält nur einen kleinen Machbarkeitsauftrag.

Die nächste Phase sollte **einen vollständigen Rootraum und eine prüfbare Restmenge herstellen**, statt weitere benannte Becken zu zertifizieren. Ein besserer Solver auf ausgewählten Unterproblemen ist dafür ein nützlicher Baustein, aber kein Nachweis des Gesamtwegs.

| Rang | Architektur | Vorhandene positive Evidenz | Entscheidende fehlende Evidenz |
|---|---|---|---|
| 1 | Gemeinsamer Klassen-/Boxmaster mit exakten Theorie-Klauseln und Endspielen | N2 kleine vollständige freie-Winkel-Beweise; N5 schnelle gemeinsame Instanz und viele kleine Konflikte; N4 bessere innere Solver; vorhandene Endspiele | Vollständige Proof-Logging-Kette des Masters; verbleibende globale Zustandszahl; Verhalten am aktuellen Ziel nahe U; garantierter Endspielübergang |
| 2 | Globaler Minimierer-Master mit Stress-/Abstiegsfiltern, unter Beibehaltung aller 17 Quadrate | Kompaktheit; tatsächlich bewiesene Dilation-Regularität in G5; begrenzte positive Spannungen; lokale Ausschlussverfahren | Quantifizierbarer Gewinn gegenüber Rang 1 auf einer vollständigen Teilmenge; degenerierte und nichtisolierte Fälle; kontrollierte Restdomäne |
| 3 | Räumliche Elimination / Trennstreifen-DP über gemeinsame Posevariablen | Exakte endliche Reichweite der Wechselwirkung; G8-Belegungsgerüst; Möglichkeit, viele linke Konfigurationen in einer Grenzrelation zusammenzufassen | Kleine Grenzrelation statt großer 36-dimensionaler Kontinuumsrelation; robuste Projektion; Erhaltung der Endspielinformation |

Das Ranking ist **bedingt**, ohne Erfolgsprozente. Rang 2 kann Rang 1 schlagen, wenn ein vollständiger Vergleich tatsächlich große Rootbereiche über notwendige Minimiererbedingungen schließt. Rang 3 wird nicht durch Stichproben niedriger Graphbreite hochgestuft. Reine KKT-Katalogenumeration und unabhängiges Abarbeiten sehr vieler Belegungswürfel erhalten kein neues Produktionsbudget.

## 1. Der gemeinsame mathematische Vertrag

### 1.1 Ziel und vollständige Ausgangsmenge

Die aktuell hier geprüfte Front lautet

\[
466001/100000 < s_{17}\le U=4.675530093604550951634\ldots.
\]

Die linke Schranke ist Kleddamags externes Resultat, in dieser Fortsetzung vollständig nachgerechnet. U ist das exakt algebraisch definierte E1/Bidwell-Niveau. Ältere Ziele 4,62, 4,642 und 4,645 sind künftig ausschließlich Kalibrierungen. Ihre Ausschlüsse dürfen wegen der umgekehrten Monotonie nicht ungeprüft auf größere Behälter übertragen werden.

Eine komplette Entscheidung betrifft

\[
\mathcal Q=\{(L,c_1,\theta_1,\ldots,c_{17},\theta_{17}):
466001/100000\le L<U,\ Q_i\subset[0,L]^2,
\operatorname{int}Q_i\cap\operatorname{int}Q_j=\varnothing\}.
\]

Es sind **52 reelle Variablen einschließlich L**, beziehungsweise 51 Posevariablen bei festem L. Quadratrandkontakte bleiben zulässig. Die geschlossene untere Seitengrenze vergrößert nur die zu behandelnde Menge. Eine einzelne Winkelvariable je Quadrat muss in allen Wänden, Paarbedingungen und Theorie-Klauseln identisch verwendet werden.

Für rationale Containerboxen kann man alle Zentren zunächst in
`[1/2, U_hi−1/2]^2` mit `U_hi=4675530093604551/10^15` einschließen. Das ist eine **Oberapproximation**, keine Behauptung, dass die Packungen diesen größeren Container ausschöpfen. Sämtliche 17 Orientierungen laufen unabhängig durch ein vollständiges Intervall modulo π/2, beispielsweise `[-π/4,π/4]` mit zulässiger Doppelrepräsentation am Rand. Rationales `t=tan(θ/2)` in einem nach außen gerundeten Intervall funktioniert; positive Nenner sind ausdrücklich festzuhalten. Eine Orientierung auf `[0,π/4]` für jedes Quadrat wäre ohne zusätzliche Spiegelungsbits falsch.

Alternativ ist die gesamte Aufgabe semialgebraisch formulierbar: `a_i²+b_i²=1`, `a_i≥|b_i|`, Vertexkoordinaten und für jedes Paar die Disjunktion der acht möglichen trennenden orientierten Kanten. Jede gewählte Kante verlangt alle vier entsprechenden Vertex-Ungleichungen. Dies gibt einen prinzipiell entscheidbaren exakten Rückfallweg, **keine praktisch brauchbare Kostenobergrenze** für allgemeine Quantorenelimination.

### 1.2 Sichere diskrete Rootdarstellung

Das G8-Gitter aus 6×6 geschlossenen Kacheln von `[1/2,U_hi−1/2]^2` hat Durchmesser kleiner 1 je Kachel. Da zwei Quadratmittelpunkte mindestens Abstand 1 haben, enthält jede Kachel höchstens einen Mittelpunkt. Grenzpunkte können mehreren Kacheln zugeordnet werden; es genügt, dass jede echte Packung wenigstens eine injektive Zuordnung erhält. Halb offene Konventionen sind ebenfalls möglich, benötigen aber eine tatsächliche lückenlose Kodierung ihrer Randfälle.

So kann die Kachel das Quadrat labeln; dies vermeidet eine zusätzliche willkürliche 17!-Enumeration. Vollständig zu berücksichtigen sind alle zulässigen 17-Teilmengen der 36 Kacheln und alle zugehörigen Orientierungsklassen. D4 darf gleichzeitig auf Raum und Orientierungen wirken. Ein isoliertes Spiegeln einzelner Quadrate ist keine Konfigurationssymmetrie. Für den ersten universellen Prototyp ist doppelte Behandlung einer Symmetrie günstiger als ein unbelegter Symmetrieverlust.

Existierende geometrische G8-Nogoods und N3-Hilfssätze dürfen nur mit ihrem nachgewiesenen Seitenbereich importiert werden. Ein Datensatz bei einem größeren rationalen Ziel kann monotone Ausschlüsse für kleinere L liefern, sofern die Kachelabbildung beziehungsweise geometrische Monotonie tatsächlich mittransportiert wird. Ein Zertifikat bei kleinerem L allein kann das nicht.

### 1.3 Endspielvertrag statt Beckenname

Jede Endspielübergabe enthält mindestens: Satz-ID und Datenhash, zulässigen L-Bereich, die tatsächliche injektive Labelabbildung, eine gemeinsame D4-Abbildung, geschlossene Poseintervalle, die verlangten räumlichen Ungleichungen einschließlich ihrer Striktheit und die genaue Abstandsdefinition.

Für SEMI-E1 ist der bewiesene Kernradius `17/500=0,034` verfügbar. Der Kern hat die Labels
`0,1,3,5,6,7,8,10,11,12,14,15,16`. Der Abstand ist ein Maximum über die verankerten **Positions- und Winkeldifferenzen**; vier bewegliche übrige Quadrate werden dadurch nicht starr fixiert. Alle 17 müssen weiterhin eine echte Packung bilden.

Die le5a-Winkelübergabe ist eine andere Schnittstelle: Sie lokalisiert aus Winkelboxen und **19 vorgeschriebenen strikten räumlichen Zellen für 16 verschiedene Wortquadrate**. Die 19 Zellen folgen weder aus Winkelähnlichkeit noch aus Belegungsähnlichkeit. Ihre Komplementfälle und Nullränder müssen im globalen Master bleiben. Ein globaler Beweis darf die Bedingungen herleiten oder verzweigen; er darf sie nicht beim Übergang vergessen.

Der R034-Versuch zeigt einen relevanten Regressionstest: `0,0307496` um eine verschobene LP-Referenz ist keine E1-Nähe. Der unabhängige Checker addiert den Referenzversatz und erhält `0,0554525`. Diese Instanz muss weiterhin eine Übergabe verweigern. Die bestätigten 74/117 le5a-Kacheln sind keine globale Deckungsquote.

**Am exakten Endpunkt** reicht es nicht, nacheinander `L≤U−ε` für einige ε auszuschließen. Benötigt wird eine vollständige Entscheidung von `L<U`, bei der ein Endspielsatz `L≥U` unmittelbar widerspricht. Bei einem rationalen Masterziel `U_hi>U` darf ein solches Blatt deshalb als „keine Verbesserung unter U“ schließen, nicht als „keine Packung bis U_hi“. Für echte Packungen bei U muss das Endspiel erfolgreich sein; ihre Existenz darf kein Negativkontrollfehler sein.

## 2. Architektur A: ein gemeinsamer Master mit wiederverwendbaren geometrischen Konflikten

### 2.1 Was genau sich gegenüber dem verworfenen Weg ändert

Alle Rootmuster leben in **einer gemeinsamen endlichen Abstraktion** mit hierarchischen Literalen für Kachel, Ortsunterbox und Orientierungsintervall. Geometrische Ausschlüsse werden als exakte Klauseln über nur die tatsächlich benötigten Teilquadrate importiert und auf andere Rootmuster übertragen. Der innere Solver prüft Container- und Paartrennung für diese gemeinsame Posebelegung. Ein ungelöster innerer Fall wird verfeinert oder bleibt als offene Frontier erhalten.

Die entscheidende Wiederverwendung findet zwischen Musterfamilien und bei Teilkonfigurationen statt. Sie darf nicht nur denselben kontinuierlichen Würfelbaum billiger nachspielen. N2 maß beim äußeren freien-Winkel-Baum praktisch keinen Gewinn durch sein damaliges Nogood-Learning; N5 setzt gerade an der gemeinsamen diskreten Klasse an. N4 ersetzt einen teuren Teil der inneren Disjunktionssuche, nicht automatisch den äußeren Suchraum.

### 2.2 Vollständige Zertifikatskette

Eine erfolgreiche Schlusskette hat fünf getrennte Prüfschichten:

1. **Rootdeckung:** Kacheln, Winkelseams, L-Intervall, Symmetrieabbildungen und Zuordnung erfassen jede echte Verbesserung.
2. **Abstraktionssoundness:** Jede echte Packung erfüllt mindestens ein abstraktes Modell; sämtliche Rundungen gehen in die relaxierende Richtung.
3. **Theoriebelege:** Jede gelernte Klausel hat ein exaktes Farkas-/Intervall-/Unterbaum-/Endspielzertifikat. Eine erfolgreiche LP-Suche allein genügt nicht.
4. **Boolean/PB-Schluss:** Ein unabhängig geprüfter Beweis zeigt, dass nach diesen gültigen Klauseln keine abstrakte Verbesserung übrig bleibt. `LIMIT` mit leerer Survivor-Liste genügt nicht.
5. **Zusammensetzung:** Ziele, Variablen, Vorbedingungen und Versionen der Theoriebelege stimmen mit der Schlussinstanz überein. Keine Klausel verschwindet aus ihrem ursprünglichen L-, Winkel- oder Ortsbereich.

UNKNOWN-Modelle dürfen zur Diversifizierung zeitweise blockiert werden, müssen dann aber ausdrücklich als offene Unteraufgaben erhalten bleiben und vor dem globalen Schluss vollständig erledigt werden. Dasselbe gilt für Explorationsblocker und Zeitlimits. Scope eines Generalisierungsbelegs ist die **wirklich neu überprüfte** vergrößerte Box, nicht die vom Produzenten gewünschte.

### 2.3 Evidenz und Gegenbefunde

N5 `cal462_D3.json` ist final mit `LIMIT`, 3362 Iterationen, 94302 Orakelaufrufen, 3362 Basisklauseln und 268 geschlossenen lokalen Refinementbäumen. Es gibt null finale Survivors, aber auch **kein globales UNSAT**. Dies zeigt konkrete Konfliktproduktion, nicht Endlichkeit einer erfolgreichen Restbearbeitung. Die meisten Basisklauseln sind klein, während die Vereinigung vieler Refinementbaum-Supports bis zu 17 Quadrate braucht; das kann die erwartete Wiederverwendung erheblich begrenzen.

N4s neuere Datei `results/big_cells.jsonl` enthält inzwischen fertige Solverantworten auch für E1_s12_d11: cvc5_ms rund 252 CPU-s und yices rund 311 CPU-s. E1_s12_d12 benötigt dort rund 137 beziehungsweise 220 CPU-s. Diese Werte ersetzen die frühere „noch laufend“-Beschreibung. Sie betreffen fest definierte Unterinstanzen; hier wurde ihre Proof-Kette nicht erneut geprüft. N4s SAFE-Encoding-Prüfung und der erfolgreiche kleine CPC/Ethos-Referenztest sind gute Grundlagen. Die dokumentierte unzuverlässige Ethos-CLI-Referenzbindung darf nicht verwendet werden; die geprüfte Referenz gehört in die Beweisdatei.

Die N2-Kostenbilder — E1-Dives im Bereich 10^14–10^15 geschätzter Zellen, viele Rootmuster, sehr schwere Tails — widerlegen keine mathematische Methode. Sie sind aber starke praktische Kontra-Evidenz gegen einen erneuten großen Lauf **derselben** per-cube Architektur. Knuth-Mittelwerte sind weder bewiesene Unter- noch Obergrenzen. Die dortige Schätzung `≥3·10^10 CPU-h` wird hier ausdrücklich nicht als mathematischer Kostenbeweis übernommen.

Le6 verschob in gepaarten Proben die beobachtete Minimalverschachtelung nur von 29 auf 27 und erhöhte zum Teil die Orakelkosten. Das ist kein nachgewiesener globaler Durchbruch. Die feste Teilungsreihenfolge erklärt einen Teil dieses Bodens; daraus folgt weder ein universeller 2^29-Unterbound noch die Behauptung, eine andere Reihenfolge löse das Problem.

### 2.4 Gates für die nächste Phase

**A0 — Integrationsgate, vor großen Läufen:** Ein einziger überprüfbarer Proof-DAG deckt einen vollständigen kleinen freien-Winkel-Rootfall ab, mit gemeinsamem Master, Klauselgeneralisation, Symmetrie und echter Endspielübergabe. Zwei Pflichtkontrollen: ein echtes zulässiges Modell oberhalb des Optimums bleibt erhalten; Löschen eines Root- oder Winkelseam-Falls wird erkannt. Keine Wiederholung der alten Millionenblatt-Replays erforderlich: ein kleiner neuer Integrationstest reicht für die neue Komposition.

**A1 — Globaler Frontier-Checkpoint am aktuellen Ziel:** Vorab festgelegte grobe Hierarchie und vollständige Rootkodierung, Ziel `U_hi` plus Semantik `L<U`. Nach begrenztem Lauf exportiert der Master sämtliche übernommenen Klauseln, offene Subprobleme und einen prüfbaren Abschluss der bereits behandelten Teile. Eine exakte oder zertifizierte obere Schranke auf die Zahl verbleibender abstrakter Zustände ist erforderlich. Bei zu großem Modelcount genügt eine unabhängig prüfbare gröbere obere Schranke; „viel Prozent im Sample ausgeschlossen“ genügt nicht.

**A2 — Mehrwert des gemeinsamen Lernens:** Auf derselben vollständig definierten endlichen Familie Vergleich mit separaten Würfeln: exakte Anzahl erledigter Fälle, korrekte unveränderte Restmenge, CPU und Beweisbytes einschließlich Checker. Nachbarähnliche Zufallsmodelle allein dürfen den Vergleich nicht dominieren. Positive Evidenz wäre eine tatsächlich abgeschlossene Familie mit starkem Konfliktreuse, nicht bloß mehr Klauseln pro Sekunde.

**A3 — Endspielgate:** Für alle offenen Blattarten ist geklärt, wie sie entweder geometrisch leer werden, an ein vorhandenes Endspiel übergeben werden oder als echte noch offene Fallklasse erhalten bleiben. Eine einzelne „E1-artige“ Restliste ohne die 19 Zellen, richtige Labels und Zentrenhüllen besteht das Gate nicht.

**Produktionsfreigabe:** Erst wenn der endliche Frontier samt garantierter Abarbeitungsstrategie in das vereinbarte Ressourcenbudget passt. Andernfalls neue strukturelle Idee oder klar dokumentierter Restbedarf, keine automatische Laufzeitverlängerung.

## 3. Architektur B: nur globale Minimierer untersuchen, aber alle 17 Quadrate behalten

### 3.1 Die zulässige Reduktion

Falls eine Packung unter U existiert, existiert wegen Kompaktheit ein globaler Minimierer unter U. Es genügt deshalb, alle solchen Minimierer auszuschließen. Das ist schwächer als die Klassifikation jeder lockeren Packung und kann einen großen Teil des geometrischen Raums entfernen.

Wichtig ist die Form der Reduktion: Der globale Rootraum bleibt bestehen. Zusätzliche notwendige Spannungsbedingungen beziehungsweise geprüfte Abstiegsrichtungen schließen Zellen aus. **Nicht** sämtliche denkbaren Kontaktgraphen vorab erzeugen und anschließend hoffen, die geometrisch relevanten zu finden. Ebenso bleiben alle 17 Quadrate erhalten; ein abgelöster kleiner Stresskern mit anschließendem freiem Wiedereinfügen würde das schwierigere Mehrquadrate-No-fit-Problem erneut erzeugen.

### 3.2 Eigene Nachprüfung der Regularität: ein kurzes exaktes Lemma

Die G5-Regularitätsbehauptung wurde am tatsächlichen Beweis geprüft, nicht nur aus dem RESULT übernommen. Sie trägt. Hier ist eine eigenständige Ableitung ohne Genericityannahme.

**Lemma (Stress existiert für jeden gültigen glatten Separationszweig).** Sei z eine lokal L-minimale echte Packung. Wähle für jedes Paar eine seiner tatsächlich gültigen acht trennenden orientierten Kanten. Beschreibe diesen Zweig durch alle vier Vertex-Ungleichungen pro gewählter Kante und alle Vertex-Wand-Ungleichungen. Schreibe sie als glatte Funktionen `g_r(z)≥0`. Dann gibt es auf den aktiven Rows nichtnegative Koeffizienten λ mit

\[
\sum_r\lambda_r\nabla g_r=e_L,
\qquad \lambda_r\le2L.
\]

**Beweis.** Der Zweig ist eine Teilmenge der echten Packungen und enthält z; z minimiert L auch auf diesem Zweig. Vergrößere alle Zentren und L infinitesimal proportional, halte aber Quadratseiten und Winkel fest: `v=(c_1,…,c_17,0,…,0,L)`. Für eine aktive Wandrow ist `∇g_r·v` die entsprechende halbe Projektionsbreite, also mindestens 1/2. Für eine aktive Paarrow ist es `1/2+h_i(n)≥1`. Der Schritt ist wegen der vier Vertexbedingungen wirklich eine Bewegung weg von der ausgewählten trennenden Kante, auch bei parallelen Kanten oder Mehrfachkontakt.

Angenommen `e_L` liegt nicht im von den aktiven Gradienten erzeugten Kegel. Endliche Kegeltrennung liefert einen Vektor w mit `∇g_r·w≥0` für alle aktiven Rows und `e_L·w<0`. Addiere ein hinreichend kleines positives Vielfaches von v. Dann sind alle aktiven Richtungsableitungen strikt positiv, die L-Ableitung bleibt negativ. Wegen Glattheit und der strikt positiven inaktiven Rows gibt ein hinreichend kleiner tatsächlicher Schritt eine zulässige Packung mit kleinerem L: Widerspruch. Also existiert λ. Skalarprodukt mit v ergibt `Σλ_r d_r=L` mit `d_r≥1/2`, und damit die Schranke. □

**Scope:** Lokale Minimierung der ursprünglichen unnormalisierten Geometrie, nicht einer durch künstliche lexikographische oder Kachelwände eingeschränkten Hilfsmenge. Winkelchart-Seams können durch einen lokalen unbeschränkten Winkellift behandelt werden. Kachelränder sind keine physikalischen Wände und bekommen keine KKT-Kräfte. Die vier Vertexrows pro ausgewählter Kante dürfen bei EE- oder VV-Kontakt nicht ungerechtfertigt zu einer glatten einzelnen Minimumrow zusammengefasst werden.

Fritz–John wäre ein sicherer allgemeiner Rückfall, lässt aber auch abnormale Multiplikatoren mit verschwindendem Zielfunktionsanteil zu und wäre hier unnötig schwach: Das Lemma schließt diese Schwierigkeit für die richtige Rowdarstellung bereits aus. Wer stattdessen ein anderes nonsmooth Modell verwendet, muss seine eigene Brücke zu diesem glatten Zweigmodell beweisen.

### 3.3 Verwendung als Ausschlussorakel

In einer Posebox haben sicher strikt positive Rows Spannungskoeffizient null. Alle übrigen können aktiv sein. Mit `0≤λ≤2U_hi`, Intervallschranken für die Gradienten und korrekter Paarzweigabdeckung entsteht eine äußere Relaxation der Kraft- und Momentengleichungen. Ist diese Relaxation exakt unmöglich, enthält die Box keinen globalen Minimierer. Alternativ liefert ein geprüftes einheitliches Abstiegszertifikat denselben Schluss.

Eine Verzweigung darf nur gültige Separationszweige abdecken. Eine beliebige vom Solver ausgewählte Kante ohne Nachweis, dass sie für den fraglichen Punkt gültig ist, genügt nicht. Da der Satz für **jeden** gültigen Zweig gilt, reicht auch ein nachweislich gültiger Zweig pro Punkt für einen Widerspruch; seine Gültigkeit muss auf der gesamten beanspruchten Menge abgesichert sein.

Der unabhängige Checker behandelt solche Blätter als `NO_MINIMIZER`, nicht als `EMPTY_PACKING`. Beim globalen Schluss wird einmal die Existenz eines Minimierers benutzt. Eine zulässige lockere Packung, die in einem NO_MINIMIZER-Blatt liegt, ist daher kein Gegenbeispiel gegen dieses Blatt. Umgekehrt dürfen EMPTY- und NO_MINIMIZER-Klauseln nicht ungekennzeichnet in einen Modus gemischt werden, der alle zulässigen Packungen erhalten soll.

### 3.4 Weshalb dies keine neue KKT-Enumeration ist

G5 fand als Sampling 262 Frameworks auf 166 Niveaus; schon bei kleinen n blieb die kombinatorische Kandidatenmenge viel größer als die realisierbare. Positive dimensionale Familien, Slider und Rattler sind der Normalfall. Die berichteten sehr großen Framework-Obermengen sind nicht die Kosten eines erfolgreichen zielgerichteten Filters, aber sie sind eine deutliche Warnung vor einer Vollenumeration.

Nach Entfernen eines Quadrats wurden bereits zahlreiche kleinere KKT-Packungen im alten offenen Seitenfenster gefunden, einige nur etwa `2,9·10^-4` unter U. Ein besonders naher Typ hat nur 14 gespannte Quadrate und verlangt einen Ausschluss von drei beweglichen übrigen Quadraten. Dies ist keine Vereinfachung zu „ein Loch ist zu klein“.

Nicht zulässig sind: allgemeine Planarität des rohen Kontaktgraphen bei Mehrfachkontakten; Maxwell-Gleichheit; mindestens drei unabhängige Kontakte pro Quadrat; Stresspfade in beiden Behälterrichtungen; generische Nichtentartung; Starrheit aller 17 Quadrate. G5 enthält selbst Gegenbefunde zu diesen Abkürzungen. Der analytische Satz liefert positive Kräfte und gewisse Fluss-/Anschlussregeln, keine E1-Klassifikation.

### 3.5 Gates

**B0:** Obiges Row-/Gradientenlemma einschließlich EE/VV, Wandkontakte und Chart-Seams wird von einem anderen Agenten angegriffen. Ergebnis ist ein kleiner mathematischer Vertrag und ein unabhängiger exakt prüfender Stress-/Abstiegsleaf.

**B1:** Auf derselben endlichen vollständigen Familie wie A2 Vergleich mit und ohne NO_MINIMIZER-Filter. Pflichtfälle: E1 samt Sliderfamilie; bekannte andere stationäre Becken; kleinere Stresskerne nahe U mit beweglichen Ergänzungen; degenerierte Mehrfachkontakte. Kein Schluss nur aus „KKT-LP numerisch infeasible“.

**B2:** Der Filter muss eine exakt bezeichnete zusammenhängende Rootfamilie oder eine große endliche Fallmenge vollständig beseitigen, während die passenden Kontrollminima erhalten bleiben. Ein Gewinn nur weit weg vom Optimum kann dennoch als billiger Filter nützen, rechtfertigt aber keine neue Hauptarchitektur.

**B3:** Jede verbleibende stationäre Familie erhält entweder ein vorhandenes Endspiel oder eine vollständige parametrische Behandlung. Isolierte Krawczyk-Nullstellen reichen nicht für nichtisolierte Komponenten. Bis dies gelingt bleibt B eine Verstärkung von A, kein eigenständiger nachgewiesen kalkulierbarer Beweisweg.

## 4. Architektur C: räumliche Relationen über einen Trennstreifen zusammensetzen

Diese Architektur verdient einen kleinen unabhängigen Pilot, keinen großen Solverlauf. Ihr Ziel ist, die exponentielle Wiederholung linker Teilpackungen durch eine gemeinsame Relation über wenige Randquadrate zu ersetzen.

### 4.1 Ein einfacher exakter Ausgangspunkt

Für jedes Einheitsquadrat ist die halbe x-Projektionsbreite höchstens `√2/2`. Daher können zwei Quadrate mit `|x_i−x_j|≥√2` im Inneren nicht überlappen, unabhängig von ihren Winkeln. Die rationale hinreichende Bedingung `|x_i−x_j|≥10/7` ist ebenfalls sicher, denn `(10/7)^2>2`.

Im 6×6-Rootgitter ist die Kachelbreite `h=(U_hi−1)/6`. Zwischen Kacheln mit Spaltenindexdifferenz mindestens 4 liegt die minimale x-Distanz `3h>10/7`. Solche Paare benötigen keine direkte Paarbedingung. Bei einem Sweep von links nach rechts kann man bereits bearbeitete Quadrate weiter als drei Spalten hinter dem Schnitt vergessen, **sofern** ihre Existenz zuvor korrekt in eine Relation über die verbleibenden Grenzvariablen projiziert wurde.

Dies beweist endliche Wechselwirkungsreichweite. Es beweist keine kleine Zustandszahl. Der bestehende G8-Cap erlaubt in drei Spalten noch bis zu zwölf Mittelpunkte. Eine Randrelation mit bis zu zwölf Posen kann somit 36 reelle Variablen tragen. Das kann praktisch genauso unbeherrschbar werden wie der ursprüngliche Master.

### 4.2 Was ein korrekter Transferzustand enthalten muss

Die gemeinsam benutzten Randquadrate behalten ihre vollständigen Orts-/Winkelvariablen, nicht unabhängige Kopien für linken und rechten Teil. Existenzprojektion liefert eine Relation, keine einzelne „zulässige Mittelpunktbox“. Eine äußere Boxapproximation ist sound für Ausschlüsse, kann aber alle wichtigen Korrelationen verlieren. Das Zusammensetzen zweier separat realisierbarer Randboxen ist kein Nachweis einer gemeinsamen realisierbaren Packung.

Zusätzlich braucht man Quadratanzahl, belegte Kacheln, Zielscope und die für spätere Endspiele nötigen korrelierten Informationen. Werden frühere Kernquadrate vergessen, muss ein gültiges Endspielzertifikat ihre Bedingungen in der projizierten Relation erhalten. Ein boolesches Merkmal „E1-artig“ genügt nicht.

Topologische Kontaktseparatoren sind eine andere Möglichkeit, benötigen aber ein bewiesenes planarisierbares Modell einschließlich Mehrfachkontakt und anschließend eine wirksame Separatorgröße. Die bekannte Nichtplanarität bestimmter roher Kontaktgraphen verhindert die einfache Berufung auf einen planaren Separator. Ein Inzidenzgraph mit zusätzlichen Kontaktpunkten kann eine sinnvolle neue Darstellung sein; seine Geometrie, Kapazität und die Kosten der Grenzrelation wären erst zu beweisen.

### 4.3 Enges Gate und Stopregel

Der konkrete Pilot verwendet einen vollständigen kleinen Streifenfall mit rationalen Poseintervallen und produziert die exakte oder sicher äußere Grenzrelation samt Proof-DAG. Er misst die Zahl unterschiedlicher Grenzrelationen, deren Größe und die Differenz zu einer getrennten Teilpackungsenumeration. Ein kleiner n-Fall und ein bewusst ungünstiger großer Kachelschnitt werden beide benötigt.

**GO nur dann**, wenn ein rigoroser Grenzbreiten-/Relationsgrößenbound oder eine vollständig gemessene, repräsentative ganze Fallfamilie einen wirklichen Kompressionsmechanismus zeigt. Andernfalls bleibt die Reichweitenregel ein billiger Sparschnitt in A. Ein beobachteter schmaler Separator einiger Becken ist kein globaler Satz.

## 5. Counting, Sättigung und rein geometrische Typ-Erzwingung

Die neue Front 4,66001 ist starke positive Evidenz für verbesserte globale Ladungen. Alte pauschale Aussagen, Counting sei schon bei 4,62 gesättigt, sind unhaltbar. Gleichzeitig zeigt N5 G-P bisher nur eine Leiter unterhalb der neuen Front: Der E1-Knoten bei 4,642 hat eine als `LB_exact_all` bezeichnete Einpfadschranke über 1; bei 4,645 bleibt die bekannte zertifikatsnahe Unterhülle unter 1 und die numerische Designobergrenze knapp darüber. `converged=false` ist kein Unmöglichkeitsbeweis für diese Designfamilie.

Ladungen sind deshalb gute universelle Schnitte in A und B. **Ein festes System positiver innerer Kernreserven** kann aber nicht ungeprüft als scharfes Endspiel bis U dienen. Das separat geprüfte `STRICT_CORE_SCOPE_LEMMA.md` zeigt: Bei einer Packung am Niveau U bleiben ihre streng inneren festen Kerne nach hinreichend kleiner symmetrischer Behälterverkleinerung zulässig. Das ist ein Scope-Hindernis dieser festen Relaxation. Es ist kein allgemeines Counting-NO-GO, kein Verbot adaptiver Kerne oder korrelierter Kontaktbedingungen und keine neue Seitenuntergrenze.

Eine analytische „Sättigung erzwingt E1“-Route wäre attraktiv, braucht aber eine echte Stabilitätsaussage: **jede** hypothetische Verbesserung erfüllt eine endliche disjunktive Liste quantifizierter räumlicher/winkelbezogener Bedingungen, und jede Listenposition hat ein Endspiel. Die 19 le5a-Zellen wären ein konkretes Ziel einer solchen Herleitung, keine zulässige Startannahme. Eine Ladung, deren Slack nur numerisch klein erscheint, liefert die Liste nicht automatisch.

Sättigung im Sinne einer extremalen Wahl innerhalb der Minimierermenge rechtfertigt ebenfalls nicht, alle Quadrate zu fixieren. Man darf etwa zusätzlich eine stetige sekundäre Zielfunktion maximieren, weil die Minimierermenge kompakt ist. Daraus folgt nur deren tatsächliche Variationsbedingung. Zahl und Art der Kontakte, das Verschwinden von Rattlern oder die globale Erreichbarkeit eines bestimmten Kontaktmusters müssten separat folgen. Diese Route erhält einen analytischen Lemmaauftrag, aber ohne universellen Satz noch keine umfangreiche Beweisproduktion.

## 6. Wann „kalkulierbar“ wirklich gilt

Es sind drei verschiedene Aussagen auseinanderzuhalten:

- **K0 — klar beauftragbar:** Ziel, Eingaben, Scope, Abbruchgrenze und prüfbare Ausgabe einer Teilaufgabe sind festgelegt. Das können wir jetzt leisten.
- **K1 — empirisch planbar:** Vollständige feste Benchfamilien, Tails, Beweisgrößen und Prüfkosten liefern belastbare Ressourcenprognosen unter ausdrücklichen Annahmen. Konfidenzintervalle über Zufallsproben beschreiben diese Stichprobenverteilung, nicht den letzten unbekannten schweren Fall.
- **K2 — global kalkulierbar:** Es gibt eine vollständig deckende endliche Root-/Restliste und für **jeden** Restfall einen mathematisch begründeten endlichen Bearbeitungsweg mit explizitem Ressourcenbound, dessen Summe inklusive Checkern, Speicher und Beweisbytes in das vereinbarte Budget passt. Alternativ liegt der vollständige überprüfbare Beweis-DAG schon vor und seine verbleibende Prüfung hat einen kontrollierten Bound.

Ein künstlich endlicher Suchbaum mit vorgegebenener Maximalhöhe besteht K2 nicht, wenn seine letzten Blätter UNKNOWN sein dürfen. Ein theoretischer CAD-Worst-case-Bound kann Endlichkeit beweisen, ist aber nicht praktisch kalkulierbar, wenn er das Ressourcenbudget astronomisch übersteigt. Ein Algorithmus mit Timeout pro Knoten kann die **Ausführung** begrenzen; er begrenzt damit noch nicht die Zeit bis zu einem erfolgreichen Beweis.

Ein möglicher echter K2-Baustein wäre: eine zertifizierte positive Ausschlussmarge m außerhalb einer endlichen Vereinigung vollständig bewiesener Endspiele, dazu ein rationaler Lipschitz-/Intervallfehlerbound K. Eine Gitterweite kleiner als m/K liefert dann eine explizite Endtiefe. **Gerade die universelle Marge und Endspieldeckung sind aktuell nicht bewiesen.** Kompaktheit allein schenkt weder diese Marge noch eine nutzbare Größe. Die offene Bedingung L<U und eventuell weitere Gleichheitsfamilien bei U müssen dabei ausdrücklich behandelt werden.

Die Kostenrechnung muss mindestens enthalten: Suchaufwand, Anzahl und Größe der Theoriebelege, Boolean-/PB-Beweis, unabhängige Verifikation, Peak-RAM, Platte, maximale rationale Bitlänge und Merge-/Deduplizierungsaufwand. Theoretische Parallelität hebt die Summe der Arbeit nicht auf. Viele Agenten sollten verschiedene Engpässe prüfen; viele identische schwere Suchprozesse auf derselben überlasteten Maschine produzieren keine verlässliche Beschleunigung.

## 7. Konkrete nächste Agentenaufträge

Die folgenden Aufträge sind unabhängig genug für eine viele-Agentenphase. Sie sollen jeweils genau einen Artefaktvertrag erfüllen. Die Zeitangaben sind **vorgeschlagene harte Untersuchungsbudgets**, keine behaupteten Beweiszeiten. Der Koordinator muss vor Start die tatsächlich verfügbare CPU-Gesamtmenge festlegen; insbesondere die Rechenaufträge nicht ungeplant gleichzeitig voll auslasten.

| Auftrag | Ergebnis innerhalb der ersten Phase | Vorgeschlagenes Untersuchungsbudget | Adversarialer Prüfer / Gate |
|---|---|---|---|
| G1 Rootvertrag | `ROOT_SPEC` mit vollständigem L-/Winkel-/Kachelraum, zulässigen Symmetrien, Rand- und Monotoniebeweisen; minimaler Rootchecker | 60–90 min Denkarbeit, kein großer Lauf | G2 versucht eine echte Grenzpackung aus der Kodierung zu verlieren |
| G2 Globaler Beweisprüfer | Proof-DAG-Schema für Split, Farkas, PB, Symmetrie, Endspiel, UNKNOWN-Frontier; kleine Mutationstests | 90 min, wenige Minuten CPU | unabhängig von G1/G3; erkennt entfernte Rootfälle, scopefalsche Klauseln und Probe-Blocker |
| G3 N5 gemeinsamer Master | Portabler Lauf am aktuellen Rootziel mit Prooflogging; begrenzter Frontierexport und Residualcount-Bound, niemals `LIMIT→UNSAT` | zunächst 1–2 CPU-h sequenziell | G2 prüft die gesamte Zusammensetzung; G4 kontrolliert jeden Theorieimport |
| G4 Theorieoracle / N4 | SAFE-Envelopes auf **freien Winkelboxen**, exakte Farkas-/Solverbelege, Messung einschließlich Verifikation | 1 CPU-h auf fester kleiner Gesamtsuite | anderer Codepfad; gleiche Quadratwinkel überall, falsche Referenz und engere Rundung müssen scheitern |
| G5 Endspieladapter | Maschinenlesbare LOCAL/SEMI/le5a-Verträge und vollständige Übergabeprüfungen; alle Komplementfälle werden exportiert | 60–90 min, kleiner Replay | R034-Fehlerfall; Weglassen einer der 19 Zellen; doppeltes Label; falsches D4; Zellnullrand |
| G6 Minimiererfilter | Obiges Stresslemma auditieren; exakt prüfbarer NO_MINIMIZER-Leaf; Vergleich auf einer vollständigen festen Familie | 90 min Mathematik + höchstens 1 CPU-h | G7 versucht Kachelwände, Winkelseams, EE/VV, Slider, abnormale FJ-Fälle als falsche Ausschlüsse |
| G7 Strukturadversar | Eigenständiger Angriff auf Stress-/Separator-/Sättigungshypothesen mit kleinen exakten Gegenbeispielen; nur bewiesene notwendige Regeln importieren | 90 min, leichte Rechnungen | prüft G6 und G8, darf kein Beckenwissen als global voraussetzen |
| G8 Trennstreifenpilot | Reichweitenbeweis, exakte Grenzrelation für vollständigen kleinen Fall, Kosten einer ungünstigen Grenzmenge | höchstens 1 CPU-h | G7 konstruiert inkompatible linke/rechte Realisierungen derselben groben Box |
| G9 Sättigungslemma | Entweder universelle disjunktive Konsequenz aus Ladungen nahe U mit explizitem Slack, oder genau benannte fehlende Ungleichung / Relaxationszeuge | 90 min analytisch; kein ungezieltes Bundle-Mining | fester-Kern-Scope und erlaubte adaptive Erweiterungen strikt trennen |
| G10 unabhängiger Integrator | Vollständige Gates-Matrix, Ressourcenrechnung mit Status K0/K1/K2, rootgebundene Claims und Restfälle | nach G1–G9 | liest Beweise/Receipts, keine Abstimmung nach Zahl positiver Agentenurteile |

**Erste Entscheidung nach dieser Phase:** Gibt es einen sounden gemeinsamen Rootlauf mit überprüfbarem Frontier und wirklichem gemessenem Kompressionsmechanismus? Wenn ja, die stärkste Architektur auf genau diesen Frontier konzentrieren. Wenn nein, ist das Ergebnis nicht „mehr lokale Arbeit“, sondern eine präzise benannte globale Strukturpflicht mit Gegenbelegen gegen die getesteten Abkürzungen.

Ein Parallelauftrag zur Suche nach einem echten Kandidaten unter U kann billig mitlaufen; jede solche Behauptung braucht einen exakten Packungscheck. Das schützt vor einer unbegründeten Fixierung auf Bidwells Optimalität, ersetzt aber keine Ausschlussarchitektur.

## 8. Verbindliche Ressourcenentscheidung: erst Mac, Server nur nach bestandenem Gate

Der Nutzer hat die Ressourcengrenze konkretisiert: **Die nächste Phase arbeitet ausschließlich auf dem vorhandenen Mac.** Ein 80-Kern-Server kommt erst nach einem belegten gangbaren Weg oder einem großen, messbaren Fortschritt durch den Pilot infrage. Die vorgeschlagenen Teilbudgets oben müssen deshalb durch eine gemeinsame CPU-Queue begrenzt werden; zunächst höchstens ein schwerer Produzentenlauf gleichzeitig. Mathematische Agentenreviews können parallel laufen. Lean und Publikation bleiben zurückgestellt, bis der vollständige globale Beweis intern vorliegt.

**Wissenschaftliches GO für einen Serverpilot:** Alle folgenden Nachweise liegen vor:

1. Der globale Rootvertrag und alle im Pilot verwendeten Theorie-/Endspielübergaben bestehen die unabhängige Prüfung. Der zentrale Suchmechanismus enthält keine stillschweigenden Ausschlüsse oder ungebuchten UNKNOWN-Modelle.
2. Der Mac-Pilot erledigt eine **vorab vollständig definierte** freie-Winkel-Fallfamilie am aktuellen Ziel nahe U einschließlich einer absichtlich schwierigen Rand-/Nichtbeckenklasse. Zertifikate und Abschluss der Familie sind unabhängig geprüft. Nur die schnellsten erfolgreichen Blätter zählen nicht als Familie.
3. Der neue Mechanismus zeigt einen direkt gemessenen strukturellen Gewinn: etwa dieselbe vollständige Familie mit wesentlich kleinerem Proof-DAG durch gemeinsame Teilkonflikte, eine bewiesen ausgeschlossene Rootklasse durch NO_MINIMIZER oder eine nachgewiesen kompakte Trennrelation. Die Größe und Restklasse werden exakt angegeben. Ein weiterer Zehnerfaktor beim unveränderten inneren Solver allein schließt die bekannte globale Kostenlücke noch nicht.
4. Für den beantragten nächsten Serverblock gibt es eine endliche, vollständig gebuchte Fallliste, gemessene Such- **und** Prüfkosten, Beweis-/Speicherbedarf, Wiederanlaufverfahren und eine begründete Parallelisierung. Unbekannte schwere Restfälle sind sichtbar. Die Serverfrage lautet dann konkret, welche zertifizierten Fälle beziehungsweise welches Gate mit dem Block erreicht werden soll.

Dieses Gate erlaubt einen **weiteren begrenzten Forschungspilot** auf einem Server. Es behauptet noch keinen endlichen praktischen Kostenbound des gesamten Optimalbeweises. Für einen großen abschließenden Produktionslauf gilt zusätzlich K2 aus Abschnitt 6: vollständige Restdeckung und garantierte erfolgreiche Bearbeitung innerhalb des Gesamtbudgets. Beide Entscheidungen dürfen nicht vermischt werden.

**NO-GO beziehungsweise Umplanung:** Der Pilot endet nur mit LIMIT, ungebuchten Modellen, wenigen günstigen Becken oder extrapolierten Knuth-Mitteln; die Endspiele benötigen weiter unbewiesene Typannahmen; oder die exakten Belege wachsen ähnlich wie im verworfenen per-cube Verfahren. Dann bleiben wir auf dem Mac und richten den nächsten Auftrag auf die konkret nachgewiesene Struktur-/Kodierungslücke. Dies ist ein überprüfbares Entscheidungskriterium, keine erfundene Erfolgswahrscheinlichkeit.

## 9. Quellen und Grenzen dieses Reviews

Die Quellen wurden gelesen, keine der genannten großen Rechnungen in diesem Auftrag wiederholt. Historische Statuslabels wurden nicht durch bloße Übernahme zu neuen eigenen Verifikationen erhoben.

- [Aktueller Prüfstand und Kleddamag-Replay](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/reports/CHEFMATHEMATIKER_BERICHT.md), [Handoff](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/HANDOFF.md).
- [N2 Design, insbesondere Rootdarstellung, kleine Komplettbeweise, negative Skalierung und neues G-S/G-P-Gate](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/N/n2-cegar-arch/DESIGN.md).
- [G8 Gitter, exakte Zählungen, Randzuordnung und Obstruktionen](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/G/g8-occupancy-tiling/RESULT.md).
- [G5 mathematischer Beweis, Rows ab Zeile 47, Dilation/KKT ab Zeile 69](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/G/g5-kkt-enum/tex/kkt_frameworks.tex:47), [G5 Resultate und Gegenbefunde](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/baseline-solo/phase2/G/g5-kkt-enum/RESULT.md).
- [N4 aktueller STATE](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n4-portfolio/STATE.md), [neuere fertige Unterinstanzen](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n4-portfolio/results/big_cells.jsonl).
- [N5 G-S aktueller STATE](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n5-gs-classmaster/STATE.md), [finaler LIMIT-Checkpoint bei 4,62](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n5-gs-classmaster/out/cal462_D3.json).
- [N5 G-P aktueller STATE](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n5-gp-pbladder/STATE.md), [neuere E1-Kalibrierung 4,642](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n5-gp-pbladder/out/ceil_T4642_E1.json).
- [N3 zentrale Ausschlüsse und begrenzte Obstruktionsscopes](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/N/n3-ringcore/STATE.md), [le6 aktuelle Schnittmessungen](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le6-cluster-cuts/STATE.md), [le7 Transit: Typbedingungen und Wortversagen](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le7-transit/STATE.md).
- [Geprüfter le5a-Scope](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/reports/E1_WINKELFORTSETZUNG_SCOPE.md), [R034-Referenzpunktkontrolle](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/reports/E1_RESTKACHEL_R034.md), [feste innere Kerne](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/research/STRICT_CORE_SCOPE_LEMMA.md).

Die live gelesenen N-/E-Dateien sind keine atomare neue Gesamtsicherung. Ihr Inhalt kann durch alte laufende Jobs weiter wachsen. Die beigefügte `GLOBALE_ARCHITEKTUREN_EVIDENZ.json` bindet die maßgeblichen gelesenen Dateien an Hashes zum Zeitpunkt des Abschlusses dieses Reviews.
