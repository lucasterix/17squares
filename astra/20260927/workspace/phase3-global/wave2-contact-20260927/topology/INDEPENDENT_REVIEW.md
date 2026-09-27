# Unabhängiger Review der physischen Stressketten

Stand27.09.2026. Die im Auftrag angegebenen topologischen und geometrischen Aussagen wurden unabhängig nachgerechnet. Die entscheidende verstärkte Kettenlängenschranke ist korrekt, auch bei Kontakten im Kanteninneren und frei wählbaren Transversaloffsets. Die genaue Definition der Graphen ist wesentlich: Es geht um einen ausgewählten positiven physischen Stress, mit geometrisch identischen Kontaktpunkten zusammengefasst und einem festen äußeren ContainerknotenW. Es geht weder um jeden möglichen Kontaktgraphen einer Packung noch um die Anzahl unbelasteter Quadrate.

## Auswahl und Zweizusammenhang

EntferneW aus dem physischen Stress-Inzidenzgraphen. Kraft-/Momentgleichgewichte der Körper zerfallen auf die verbleibenden Zusammenhangskomponenten. Die L-Komponente der Kräfte rechter/oberer Wände ist nichtnegativ. Weil ihre Gesamtsumme1 ist, trägt mindestens eine Komponente eine positive Summe. Beschränkung auf diese Komponente, WiederanfügenW und positive Renormierung liefert wieder einen zulässigen Stress. W ist in diesem gewählten Graphen kein Artikulationsknoten.

Eine vonW durch einen Körper abgeschnittene positive Stressseite ist unmöglich: Setze den Schnittkörper fest und verschiebe alle anderen Körperzentren radial von dessen Zentrum weg, ohne Rotation. Für innere Druckkontakte ist die Summe der virtuellen Arbeiten positiv. Formal kann an jedem inneren Kontaktpunktq mit Kraftgleichgewicht Σf_i=0 der Beitrag als Σ f_i·(c_i−q) geschrieben werden. Jede nichtverschwindende Druckresultante zeigt vom Stützpunkt in das Innere ihres Quadrats, also f_i·(c_i−q)>0. Dies bleibt für Kontakte mit dem festen Schnittkörper wahr, dessen eigene Geschwindigkeit0 ist. Andererseits müssten die Gleichgewichte der bewegten Körper die Gesamtarbeit0 ergeben: Widerspruch.

Analog für einen trennenden Kontaktpunktq0: Verschiebe alle Zentren der abgeschnittenen Seite radial vonq0 weg. Innere Kontakte liefern dieselbe strikt positive Arbeit; Kontakte am Schnittpunkt liefern einzeln f_i·(c_i−q0)>0. Es gibt keine weiteren Wandkontakte dieser Seite; mögliche Wandlasten genau am Schnittpunkt sind in den genannten positiven Randbeiträgen enthalten. Wieder Widerspruch. Dieser Beweis benutzt volle physische Resultanten, keine vermeintlichen Balkenkräfte entlang der gezeichneten Inzidenzkanten.

Folglich kann der ausgewählte positive Stressgraph ohne Körper-/Kontakt-Artikulation und ohneW-Artikulation gewählt werden. Die übliche Zweizusammenhangsaussage ist daher korrekt für diesen normalisierten, ausgewählten Graphen. Kontaktpunkte mit mehreren Körpern bleiben eigenständige Verzweigungsknoten; unbelastete Körper verschwinden nur aus dem Stress, nicht aus dem Packungsproblem.

## Zweikraftkörper und die A/D-Dichotomie

Ein Körper mit genau zwei unterschiedlichen belasteten Kontaktpunkten hat nichtverschwindende Resultanten. Kraftgleichgewicht macht sie entgegengesetzt, Momentgleichgewicht macht ihre Wirkungslinien identisch. Die Verbindungsrichtungf der beiden Angriffspunkte ist daher dieselbe gerade Druckachse. Beide Punkte liegen auf entgegengesetzten Stützseiten des Quadrats.

Istf eine Kantennormale, sind die Punkte auf gegenüberliegenden Kanten mit gleichem transversalen Parameter: Abstand1 (TypA). Das Zentrum ist der Punktmittelwert plusτJf mit |τ|≤1/2. Der transversale Parameter darf ausdrücklich verschieden von0 sein.

Istf keine Kantennormale, sind die Stützpunkte die gegenüberliegenden eindeutigen Vertices. Ihr Verbindungsvektor ist eine Körperdiagonale; Kollinearität erzwingt dann, dassf genau diese Diagonalrichtung hat: Abstand√2 (TypD), Zentrum gleich Punktmittelwert. Es gibt keine weiteren Möglichkeiten. Diese Argumentation erfasst die Randfälle über die geschlossenen Kanten beziehungsweise Normalenkegel.

Entlang einer maximalen Kette mit inneren Kontaktknoten vom Grad2 wird die Achse über alle Kontakte weitergereicht. Die Druckrichtung und Disjunktheit sorgen für die monotone Reihenfolge der Kontaktpunkte; ein Rücklauf auf derselben Achse wäre eine Überlagerung der von zwei Quadraten beanspruchten inneren Segmente. Ihre Gesamtlänge ist deshalb ℓ=a+b√2. Ein Kontakt-Verzweigungsknoten beendet die Kette, selbst wenn die beiden benachbarten Körper sonst Grad2 haben.

## Unabhängiger Beweis der verstärkten Endschranke

Setze die beiden äußersten Kontaktpunkte auf0 undℓf. Nach Container-D4 sei f=(c,s), c≥s≥0 und c²+s²=1. Sei e die Anzahl der A-Endquadrate (0,1,2). Alle Kontakte und die vollständigen Endquadrate liegen im Container. Schreibe W_x,W_y für ihre notwendigen Koordinatenspannen; beide sind≤L.

Ein A-Anfang hat Querkoordinatenintervall [r,r+1] mit r∈[-1,0], ein A-Ende [t,t+1] mit t∈[-1,0]. Bei zwei A-Enden liefern die tatsächlichen äußeren Ecken

W_x≥ℓc+s(1+r−t),
W_y≥ℓs+c(1+t−r).

Gewichtetes Addieren mitc beziehungsweises eliminiert beide unbekannten Querparameter exakt:

cW_x+sW_y≥ℓ+2cs.

Bei genau einem A-Ende genügt am D-Ende allein der Endkontaktpunkt. Dieselbe Rechnung liefert ≥ℓ+cs; ein zusätzliches D-Vertexmaß wird nicht benötigt. Bei zwei D-Enden liefern die Endkontaktpunkte ≥ℓ. Somit gilt einheitlich

L(c+s)≥ℓ+e cs.

Setze u=c+s∈[1,√2], sodass cs=(u²−1)/2. Dann

L≥(ℓ−e/2)/u+(e/2)u.

Für ℓ≥3 und e≤2 ist die rechte Seite auf diesem Intervall monoton nichtwachsend: Ihre Ableitung ist e/2−(ℓ−e/2)/u²≤0. Daher

**L≥(ℓ+e/2)/√2 für Ketten aus mindestens drei Körpern.**

Die transversalen Offsets sind in diesem Beweis vollständig frei. Insbesondere wird weder Kontakt am Kantenmittelpunkt noch Ausrichtung der Quadratmittelpunkte auf einer gemeinsamen Linie vorausgesetzt. Die Schranke wird für Ein-/Zweikörperketten nicht pauschal verwendet; diese werden in der Wortzählung alle zugelassen.

## Exakte unabhängige Wortzählung

independent_count.py rechnet ausschließlich mit rationalen Zahlen und dem exakten Vorzeichen vonx+y√2. Verwendet wird die größere geschlossene Seitenlängenumgebung[4.66,4.68], die das Zielintervall enthält. Es werden sämtliche orientierten Wörter ausA,D durchlaufen; nur die bewiesene notwendige Endschranke wird angewandt.

| Körperzahl | verbleibende orientierte Wörter |
|---|---:|
|1|2|
|2|4|
|3|8|
|4|16|
|5|16|
|6|0|

Alle längeren Ketten sind ebenfalls ausgeschlossen: Bei n≥3 minimiert das Wort D A^(n−2) D den korrigierten Ausdruck ℓ+e/2. Ein inneresD stattA kostet√2−1>0; ein A-Ende stattD kostet3/2−√2>0. Das Minimum ist n−2+2√2. Schon fürn6 ist dies größer als4.68√2. Somit höchstens fünf Körper, **46 nichtleere orientierte Wörter beziehungsweise47 mit dem leeren Wort**.

Dies ist eine vollständige äußere Kandidatenliste, kein Nachweis, dass alle46 Wörter in der Gesamtpackung vorkommen können. Umkehrung/D4 wurden in dieser Zahl nicht herausgeteilt. Leere Ketten dürfen nur gemäß der später genau definierten Skelettschnittstelle verwendet werden, nicht als geometrisches Nullabstandsaxiom für beliebige Endknoten.

## Reine W–W-Ketten und Ecken

Wenn der gesamte belastete Teil nur eine gerade Kette zwischenW-Kontakten ist, müssen die äußeren Resultanten entlang derselben Achse liegen. Bei einem Punkt im Inneren einer Containerseite ist die zulässige Kraft normal zu dieser Seite, daher ist die Achse horizontal oder vertikal. Dann liegen ihre Endpunkte auf gegenüberliegenden Seiten und L=ℓ=a+b√2.

Liegt keiner der Endpunkte in einem Seiteninneren, sind beide Containerecken. Benachbarte Ecken ergeben wieder eine Seitenrichtung; gegenüberliegende Ecken erlauben diagonale Resultanten im Wandnormalenkegel. Dann ℓ=√2L und **L=b+a/√2**. Diesen zweiten Zweig darf man nicht weglassen. Andere Winkel sind für eine reine gerade W–W-Kette unmöglich; gemischter Seiteninneres-/Eckkontakt fällt in den Achsenfall.

Die unabhängige Rechnung prüft beide Spektren für sämtliche nichtnegativena,b mit1≤a+b≤17, also340 Ausdrücke, ohne die zuvor bewiesene Fünfergrenze vorauszusetzen. Kein Ausdruck liegt im ganzen Intervall[4.66,4.68]. Diese Aussage wird als exakter Intervallausschluss gespeichert; numerische Näherungen spielen keine Rolle.

## Reichweite und offene Voraussetzungen

Die Reduktion liefert endliche Kettenmarkierungen, nicht bereits eine endliche hinreichend kleine Zahl vollständig lösbarer Packungsfälle. Skelettknoten benötigen weiter genaue Kontaktgeometrie, Normalenkegel, Lasten, Querparameter und sämtliche17 Quadrate einschließlich unbelasteter Körper. Die planare Zeichnung liefert keine zusätzlichen Stablängenbedingungen. Vollständige Typ-/Label-/D4-/Randbehandlung und ein unabhängig prüfbarer Geometrie-Endalgorithmus bleiben separat erforderlich.

Aus46/47 folgt keine Laufzeitreduktion um einen bestimmten Faktor und keine Ganzbaumkostenobergrenze. BUDGET_CERTIFIED bleibt false. Die neue Kettenbeschränkung ist eine bewiesene strukturelle Reduktion, kein Globaloptimalitätsbeweis.

## Abschließende Gegenlese des Autorentexts

Der danach fertiggestellte REPORT.md wurde vollständig gegengelesen. Kein tragender Fehler gefunden. Der zusätzliche AD-Term s(c−s)/√2 im dortigen gewichteten Beweis ist nichtnegativ und korrekt; der vereinfachte unabhängige Beweis oben benötigt ihn nicht. Die isolierte Erreichbarkeit bei45° und sämtlichen τ0 stimmt: Ein A-Anfang benötigt die diagonale Reservef/2, ein A-Ende analog; innere Quadrate haben bei mindestens drei Körpern genügend Reserve. Daraus wird korrekt keine Einbettbarkeit zwischen unbekannten Nachbarkörpern behauptet. Die gesonderten Ein-/Zweikörperfälle, insbesondere Minimum2 fürAA, wurden ebenfalls geprüft.

Die im Autorentext zusätzlich angegebenen Kernzählgrenzen sind algebraisch richtig. Mit s belasteten Körpern, q Kontaktpunkten und e Inzidenzen gilt

e=2q+q_3+2q_4,

g=e−s−q=(e+q_3+2q_4)/2−s.

Die Planaritätsgrenze q_3+2q_4≤2s−2 und e≤2m ergeben g≤m−1≤3s. Dabei muss m ein nach conic-Carathéodory ausgewählter physischer Support mitm≤3s+1 sein; eine beliebige ungekürzte Stressdarstellung hätte diese m-Grenze nicht automatisch.

Nach Unterdrücken der zulässigen Grad-zwei-Knoten bleiben b Körper-Verzweigungen, q_3+q_4 Kontakt-Verzweigungen undW. Also V_core≤s+(2s−2)+1=3s−1≤50. Unterdrückung erhält die Zyklomatik, sodass E_core=V_core−1+g≤100. Parallele Kanten dürfen nicht weggequotientiert werden. Diese Größen sind ausschließlich obere Strukturgrenzen; keine Aufzählungszahl und keine Laufzeitgarantie.

## Nachtrag: finale Autorversion und zwei weitere globale Schnitte

Die finale Autorversion REPORT.md mit SHA256 `db288707d8c389fc4896132367862282520b4992d2b33e7e782d4aada5cecd1c` wurde erneut gegengelesen, einschließlich der neuen Anschlusszählung, des expliziten Vierquadrat-τ-Kontinuums, der44/84-Verschärfung und Abschnitt10. Die Quellenbindung unten wurde entsprechend aktualisiert; der Review verweist nicht mehr nur auf die frühere50/100-Version.

Die stärkere Wrenchzählung q₂+2q₃+2q₄≤m≤3s+1 stammt aus diesem unabhängigen Audit und ist sound: Jeder positive Wrench kann höchstens zwei der unterschiedlichen Inzidenzen am jeweiligen Kontaktpunkt abdecken. Sie ergibt V_core≤44 und E_core≤84. Details und eine vollständige äußere Kombinatorikgrenze stehen in ENUMERATION_BUDGET_AUDIT.md.

Auch der neue Ausschluss b0,h1 ist bestätigt. Bei genau einem Kontakt-Verzweigungsknoten p und keinen Körper-Verzweigungen bleiben nur gerade W–p-Arme. Endkörper an einer Containerecke sind notwendigerweise achsenparallel; die A/D-Klassifikation beschränkt ihre Kraftachse auf kardinale oder diagonale Richtungen. Im Inneren kann p einen diagonalen Arm nur auf einer Containerdiagonalen tragen. Ohne antipodale Richtungen ist auf einer einzelnen Diagonalen nur die Dreierkombination aus einer Diagonale und den beiden entgegengesetzten kardinalen Richtungen positiv kraftbalancierbar. Ihre genaue Längengleichung lautet L=ℓ_axis+ℓ_diagonal/√2. In den übrigen Fällen ergeben ein antipodales Armpaar, ein Mittelpunkt-Diagonalarm oder der zur gegenüberliegenden Wand laufende Seitenarm ebenfalls L=A+K/√2 mitA,K≥0 ganzzahlig. Seiten-Verzweigungskontakte besitzen dabei zwingend eineW-Inzidenz, da höchstens zwei Quadratkörper auf einer offenen Containerseite zusammentreffen.

FürL<4.68 gilt A+K≤√2L<7, also A+K≤6. Deshalb umfasst die bereits exakt geprüfte Spektralmenge auch umgeformte Armlängen, deren ursprüngliche Koeffizientensummen anders gezählt wurden. Sie enthält im Zielintervall keinen Wert. Der neue Ausschluss ist somit ein echter globaler notwendiger Strukturtest, ohne Aussage über Realisierbarkeit oder Rechenzeit der übrigen Kerne.
