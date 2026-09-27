# Globale Forschungswelle – objektive Synthese

27.09.2026. Forschungswelle abgeschlossen, einschließlich unabhängiger Prüfung des neuen universellen Kontaktstruktursatzes. Ergebnis: **Das globale Problem ist nicht gelöst; ein garantierter Abschluss durch Wochen oder wenige Monate Compute ist nicht erreicht.** Die bestätigte Front bleibt

4,66001 < s₁₇ ≤ U = 4,675530093604550951634… .

Die bisherige Forschung wurde nach Aussagebereich geprüft, nicht nach ihren Erfolgsmeldungen gewichtet. Drei Astra-Fachagenten bearbeiteten unabhängig Mathematik, Primärliteratur/Zweitprüfung und Fehler-/Kostenanalyse; Root entwickelte und prüfte gezielte neue Gegenmodelle für die vorgeschlagene globale Architektur. Die historische Matrix enthält19 abgegrenzte Befunde und62 gezielt eingefrorene Quellen. Das ist eine Prüfung der relevanten Beweismechanismen und Resultate, keine Behauptung, jede Zeile sämtlicher alter Logdateien erneut gelesen oder gerechnet zu haben.

## 1. Was diese Welle tatsächlich geändert hat

**Neuer positiver globaler Strukturbaustein.** Jeder echte lokale Minimierer frei rotierbarer Einheitsquadrate besitzt einen physisch realisierten Gleichgewichtsstress aus höchstens3n+1 positiven Kontaktlasten. Verbindet man die Quadrate mit den tatsächlichen Berührpunkten und einem äußeren Containerknoten, ist der entstehende Graph planar. Für17 Quadrate gelten universell:

- höchstens52 positive Kontaktlasten einschließlich Wandlasten;
- höchstens52 Kontaktpunkte,70 Graphknoten und104 Inzidenzkanten;
- höchstens4 inzidente Körper an einem inneren Kontaktpunkt;
- q₃+2q₄≤32 für die Zahl der Kontaktpunkte vom Grad3 beziehungsweise4 bei der Ein-Außenknoten-Kodierung.

Der vollständige Beweis steht in [PLANAR_CONTACT_COMPLEX.md](math/PLANAR_CONTACT_COMPLEX.md), die unabhängige Herleitung und Textprüfung in [Review](math/PLANAR_CONTACT_COMPLEX_REVIEW.md). Das ist ein innerhalb dieser Forschungswelle neu ausgearbeiteter universeller Satz; eine externe mathematische Priorität wird nicht beansprucht. Die52er-Supportzahl allein war als algebraische KKT-Schranke bereits bekannt. Neu hinzu kommt die gesicherte **physische und planare** Darstellung trotz Mehrfachkontakten, Kantenkontakten und Rattlern. Es wird weder Starrheit noch eine isolierte Optimallösung angenommen.

**Warum der Beweis funktioniert.** Für jedes Quadratpaar werden eine frei drehbare Trennlinie und deren Offset ergänzt. Jede echte Packung besitzt solche Linien. Gemeinsames Vergrößern der Zentrenabstände, des Containers und der Linienoffsets verbessert alle aktiven Randbedingungen strikt; daraus folgen reguläre Gleichgewichtsbedingungen. Die Offsetgleichung erzwingt gleiche Kraftsummen auf beiden Quadraten, die Winkelgleichung denselben tangentialen Angriffspunkt. Die gewichteten Kontaktpunkte fallen dadurch an einem echten gemeinsamen Berührpunkt zusammen. Eine Kegelreduktion begrenzt die positiven Kraft-/Drehmomentbeiträge auf52. Die Strecken vom Quadratmittelpunkt zu seinen Berührpunkten liegen im Quadratinneren; wegen Nichtüberlappung können sie sich zwischen verschiedenen Quadraten nicht kreuzen. Das liefert die Planarität.

Eine naive kürzere Herleitung wäre falsch: Eine aktive alte KKT-Zeile kann auf der verlängerten Kante außerhalb des anderen Quadrats angreifen. Ein exakt gerechnetes Zweiquadratbeispiel belegt dies. Der neue Trennlinienbeweis rettet die Existenz eines geeigneten physischen Stresses. Er erlaubt nicht, eine reale Packung allein deshalb auszuschließen, weil ein beliebiger zuvor gewählter alter Stress nicht planar oder nicht physisch dargestellt wurde.

**Was damit noch nicht bewiesen ist.** Es fehlt die vollständige Anzahl und geometrische Entscheidung dieser planaren Strukturen. Der Graph allein enthält noch keine Positionen, Winkel, Kraftnormalen oder Drehmomentbedingungen. Unbelastete Quadrate müssen weiter mitgepackt werden. Selbst ein ausgeglichener physischer Stress beweist keine Optimalität. Die neuen70/104-Schranken sind Strukturgrößen und kein gemessener Beschleunigungsfaktor. Der Satz schafft eine korrekte Grundlage für eine globale geometrische Klassifikation, aber noch keinen bezahlbaren vollständigen Enumerator.

Die frühere Strategie „immer mehr kleine geometrische Konflikte erzeugen und im globalen Master wiederverwenden“ hat jetzt eine **exakt nachgewiesene Informationsgrenze**. Für eine einzige vollständige grobe17er-Belegung bei L=4,675 ist jede ihrer24310 Neunergruppen separat packbar.121 rationale Packungszeugen auf94 verschiedenen Teilmengen belegen dies; ein eigener zweiter Geometriechecker und vollständige Enumeration aller131072 Labelmasken bestätigen die Aussage. Die Barriere gilt durch einen bewiesenen Zentren-Transport für alle L∈[4,675,U).

Damit kann eine vollständige Bibliothek isolierter Konflikte bis Größe9 diese Belegung nicht verwerfen. Selbst sämtliche24679095992320 formalen Neunerzellen des36-Tile-/4-Winkel-Raums würden daran nichts ändern. Der Schluss betrifft ausschließlich isolierte Teilpackungsverbote in dieser Auflösung. Er betrifft keine kurzen global begründeten Nichterweiterbarkeitsklauseln, keine feineren Zustände und keine gekoppelte globale Geometrie. Verschiedene Neunerzeugen haben verschiedene Positionen/Winkel und bilden keine gemeinsame17er-Packung. Details und vollständige Scopebeweise: [Teilgruppenbericht](cluster-barrier/REPORT.md), [unabhängige Vereinigung](cluster-barrier/angle-extension/UNION_INDEPENDENT_REVIEW.md).

Der zweite neue Versuch adressierte die neun bisherigen Hindernisse des Minimiererfilters. Die alten Hindernisse vermischten unterschiedliche mögliche Kontakte desselben Paares. Wir haben diese Alternativen vollständig getrennt:154 Kontaktzweige, kein ausgelassener Rand und kein Timeout. Ergebnis **0/154 neue Ausschlüsse und0/9 ganze Boxabschlüsse** bei6,655CPU-s für die protokollierten Produktions-/Prüfschritte; zusätzliche externe Scopeprüfung2,007CPU-s. Der konstante Abstiegsvektor bleibt zu schwach. Ein solcher Fehlschlag ist kein Beweis, dass überhaupt kein Abstieg existiert. Details: [Mathematikbericht](math/REPORT.md), [externer Zweigaudit](math/BRANCH_EXTERNAL_REVIEW.md).

## 2. Warum die bisherigen Hauptwege noch nicht global tragen

| Weg | Was funktioniert | Warum der Optimalbeweis noch fehlt |
|---|---|---|
| Lokale E1-/SEMI-Endspiele | Exakte Kandidatenalgebra, lokale Kernstabilität und konditionale Ausschlüsse | Es fehlt der Satz, dass jeder mögliche globale Minimierer in einen akzeptierten Endspielbereich fällt. Der bekannte R034-Rest erfüllt seine volle Inklusion weiterhin nicht. |
| Reines Tiling und kleine Teilgruppen | Beweisbare lokale Verbote, Wiederverwendung und verlustfreie Kompression | Die neue Neunerbarriere zeigt konkret, dass die groben Gruppen ihre gleichzeitig gemeinsamen Posen nicht erzwingen. |
| Globale Ladungen / innere Kerne | Vollständige Zertifikate für die jeweils registrierten Relaxationen | Eingefrorene innere Reserven verlieren gerade nahe einer realen Endpunktpackung Information. Dies widerlegt nicht adaptive Kerne oder gekoppelte volle Elternquadrate. |
| Ketten und Supportpotentiale | Universelle Ungleichungen für tatsächlich erfüllte Relationen; scharfe besondere Worttypen | Der scharfe Zahlenwert U folgt erst aus zusätzlichen Relations-/Winkelmustern. Deren universelle Erzwingung fehlt. |
| Kontaktkräfte / KKT | Notwendige Bedingungen auch bei Slidern und Rattlern; endliche algebraische kritische L-Werte | Generische Starrheit und isolierte Lösungen darf man nicht voraussetzen. Die Menge der Kandidaten und Restkosten ist nicht kontrolliert. |
| Minimiererabstieg | Exakt prüfbare hinreichende NO_MIN-Zertifikate | UnterU bisher kein Primärgewinn; Trennung der alten Mischpaare allein ändert daran nichts. Es fehlt stärkere geometrische Kontraktion oder ein variabler Bewegungsbeweis. |
| Solverportfolio / mehr Teiljobs | Einzelne lokale Zellen werden schnell gelöst | Kein universeller Fallabschluss. Eine frische64er-Zerlegung brauchte329,64 statt71,88CPU-s; Parallelisierbarkeit ist nicht CPU-Ersparnis. |
| SOS/SDP | Theoretische globale Hierarchien und exakte duale Zertifikate sind in der Literatur vorhanden | Für diese Instanz fehlen der scharfe endliche Ansatz, sein exaktes Zertifikat und die Gleichheits-/Endpunktbehandlung. Die Methode ist nicht generell ausgeschlossen. |

Die vollständige historische Zuordnung und methodenbezogenen Kosten stehen in [Fehler- und Kostenanalyse](cost-history/REPORT.md). Alte enorme Baumprognosen sind bedingte Modelle, keine universellen Rechenuntergrenzen. Eine positive Erfolgsschätzung aus einem alten STATE wird ebenso wenig übernommen wie eine pauschale Aussage, jede neue Methode müsse genauso teuer sein.

## 3. Welche vollständigen Wege mathematisch offenstehen

**Gemeinsame globale Geometrie mit exakten Endspielen.** Ein Zustand muss dieselben17 Quadratpositionen und Winkel durch alle Teilbedingungen hindurch bewahren. Teilprobleme dürfen Hüllen und globale Ausschlüsse beitragen; beim Zusammenfügen müssen gemeinsame Variablen tatsächlich übereinstimmen. Der gesamte Fallraum einschließlich Kontakte auf Grenzen wird vollständig überdeckt. Jedes Blatt braucht EMPTY, einen universellen Endspielsatz L≥U oder einen zulässigen strikten Abstieg, der einen globalen Minimierer ausschließt. Das wäre ein vollständiger Beweis: Ein hypothetischer besserer globaler Minimierer existiert durch Kompaktheit, liegt in einem Blatt und widerspricht jeder dieser drei akzeptierten Blattarten. Der vollständige endliche Fallbaum mit solchen Abschlüssen fehlt derzeit.

**Universeller Struktur-/Stabilitätssatz.** Noch besser wäre ein Satz, der alle globalen Minimierer direkt auf wenige geometrische Familien reduziert. Er muss Mehrfachkontakte, Kantenkontakte und bewegliche Quadrate enthalten. Ein numerischer Katalog reicht nicht. Der oben bewiesene planare Kontaktstruktursatz liefert genau eine solche universelle notwendige Struktur. Priorität hat nun die Prüfung, ob seine geometrischen und mechanischen Bedingungen eine kleine vollständige Typenfamilie erzwingen oder eine gemeinsame Fallzerlegung entscheidend kontrahieren. Ein bloßer Katalog planarer Graphen genügt nicht.

**Kritischer Wert-Gap.** Die geprüfte algebraische Reduktion zeigt: Unter einer festen oberen L-Schranke existieren nur endlich viele kritische Seitenlängen, auch wenn die Packungsfamilien selbst positivdimensional sind. Folglich existiert ein rationaler Prüfpegel T<U oberhalb sämtlicher kritischen Werte unterU. Ein universeller Ausschluss genau bei diesem zertifiziertenT würde dann den gesamten Endpunkt beweisen. Dieser konkrete Gap wurde nicht berechnet. Weder4,67553 noch ein beliebig naher Dezimalwert darf ohne diesen Zusatzsatz als ausreichend gelten. Der Existenzsatz verhindert also einen logischen Fehler, liefert aber noch keinen günstigen Rechenauftrag.

**Scharfe globale Ungleichung oder SDP.** Ein exakter dualer Beleg, der alle Packungen mit L<U ausschließt und die Gleichheitsstruktur korrekt behandelt, wäre ebenfalls ausreichend. Die aktuelle Recherche korrigiert alte pauschale Abwertungen: Packungshierarchien brauchen nicht generell einen homogenen Raum; Stufe17 ist keine nachgewiesene Mindeststufe; exakte SDP-Rekonstruktion gibt es. Für unser Problem ist ein solcher scharfer Beleg noch nicht vorhanden. Dieser Weg bleibt eine ernsthafte theoretische Alternative, ohne garantierte endliche niedrige Ordnung.

Diese Wege sind keine bereits gelösten globalen Verfahren. Ihre Beweislogik ist vollständig; ihre fehlenden Hypothesen sind die eigentliche verbleibende Forschung. [Abschlussvertrag](cost-history/COMPLETION_CONTRACT.md) trennt ausdrücklich einen akzeptierten Gesamtbeweis von einer belegten Laufzeitgarantie.

## 4. Fortschritt in überprüfbaren Zahlen

| Messgröße | Vor dieser Welle | Nach dieser Welle |
|---|---:|---:|
| Gesicherte globale Untergrenze |4,66001|4,66001|
| Gesicherte obere Konstruktion |U|U|
| Abstand der beiden Schranken |0,01552009360455…|unverändert|
| Vollständiger globaler Optimalbeweis |offen|offen|
| Garantierter vollständiger Computeauftrag≤12Wochen |nein|nein|
| Universelle physische Planaritätsreduktion |nicht als geprüfter Projektbaustein vorhanden|≤52 Lasten,≤70 Knoten,≤104 Kanten|
| Exakte Barriere isolierter grober Teilgruppen naheU |nicht in dieser Form belegt|alle Gruppen bis Größe9|
| Neue Abschlüsse durch getrennte Kontaktzweige |0/9 Primärboxen|0/9;154/154 Zweige geprüft|
| Globaler Laufzeitgewinn |unbekannt|weiterhin nicht bezifferbar|

Die vorige Welle hatte im festgelegten lokalen Vergleich die Vollkosten155,24→103,87CPU-s gesenkt, also33,1% gespart. Dieser gemessene lokale Gewinn bleibt erhalten. Er wird nicht als neue Leistung dieser Welle und nicht als globale Einsparung ausgegeben. Auch die früheren58,144% ausgeschlossenen formalen groben Rootzellen sind keine Laufzeit- oder Beweisfortschrittsquote.

Der neue Nutzen besteht darin, einen konkret nicht ausreichenden Hauptweg vor weiterer großer Produktion zu erkennen und eine neue notwendige globale Kontaktstruktur vollständig zu beweisen. Dafür wird keine erfundene Zahl eingesparter Servermonate verbucht. Die strengere vom Nutzer gesetzte Zielschwelle ist noch nicht erreicht.

## 5. Was Wochen oder wenige Monate auf80Kernen bedeuten

Bei derselben nutzbaren Geschwindigkeit pro Kern wie im Mac-Referenztest liefert80-Kern-Hardware ideal26880/80640/161280Kernstunden in2/6/12Wochen. Bei explizit angenommener, noch ungemessener50%-Effizienz bleiben13440/40320/80640Referenzkernstunden. Die Zielkernleistung muss gesondert gemessen werden; RAM, Zertifikatsgrößen, Replay und serieller kritischer Pfad kommen in den Vertrag.

Ein seriöser GO-Auftrag müsste somit etwa für6Wochen eine **vollständige** Restarbeit unter40320Referenzkernstunden nachweisen, einschließlich ihrer schweren Fälle. Weder ein hoher beobachteter Abschlusssatz noch ein kleiner schneller Pilot liefert diese obere Gesamtschranke. Momentan gibt es keinen solchen Auftrag. Es wurden keine Serverjobs gestartet; Lean und Veröffentlichung bleiben bis zum internen vollständigen Globalbeweis zurückgestellt.

## 6. Wettlauf und öffentlicher Stand

Kleddamags am27.09.2026 um17:46:04UTC nochmals frisch abgerufener öffentlicher Head war57519bb74085157cb7047ae94c599bce4a006430. Der Änderungsverlauf belegt s₁₇>4,66001, keinen4,67-Claim und keinen exakten Optimalitätsbeweis. Seine Untergrenze wurde hier bereits vollständig unabhängig nachgerechnet. Er liefert also substanzielle globale Untergrenzen; aus dem öffentlichen Stand folgt weder „er ist bald fertig“ noch „sein Weg kann nicht zum Ziel führen“. Private Fortschritte sind unbekannt. [Gepinnter öffentlicher Änderungsverlauf](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CHANGELOG.md).

Die aktuelle Primärliteratur liefert erfolgreiche Vorbilder für vollständige globale Intervalllokalisierung, rigorose geometrische Clusterreduktionen und exakte SDP-Zertifikate. Sie liefert in dieser Recherche keinen bereits passenden s₁₇-Struktursatz. Der [Recherchebericht](research/REPORT.md) nennt die tatsächlich geprüften Aussagen und Grenzen der Übertragung, einschließlich aktueller2026-Arbeiten.

## 7. Verbindlicher Forschungsstand

Auf dem früheren STATE kann aufgebaut werden, wenn man seine lokalen Belege und offenen Domänen sauber übernimmt. Der nun vorliegende universelle physische Kontaktstruktursatz ist der neue positive Ausgangspunkt. Die nächste mathematische Leistung muss daraus eine vollständige kleine geometrische Strukturklassifikation gewinnen. Weitere ausreichende Ergebnisse wären eine vollständig geschlossene gekoppelte Restfamilie oder ein konkret zertifizierter kritischer Gap. Weitere Klauseln desselben isolierten Typs, derselbe konstante Abstiegsfilter oder bloße Serververgrößerung erfüllen diese Forderung nicht.

Originalprojekt und historische Jobs bleiben unverändert. Alle neuen Beweise, Zeugen, Prüfer und offenen Ergebnisse sind in diesem separaten Forschungsordner gespeichert. Es gibt keine Veröffentlichung und keine automatisch weiterlaufende neue Rechnung.
