# Vertrag für einen globalen Abschluss s₁₇≥U

**Eine logisch vollständige Annahmespezifikation ist möglich. Ein unter diesem Vertrag akzeptierter globaler Beweis oder ein garantierter Wochen-Rechenauftrag liegt noch nicht vor.** Die folgende Spezifikation beschreibt prüfbare Zertifikate, keinen bewiesenen Abschluss des Produzenten. Belegstand:27.09.2026; SOURCES.json, COMPLETION_SOURCES.json sowie die dort gebundenen Checkerresultate.

## 1. Problem und vollständige Wurzel

U wird als genau bezeichnete algebraische Zahl mit Polynom, isolierendem rationalem Intervall und überprüfter E1-Packung gebunden; keine gerundete Dezimalzahl ersetztU. L₀=466001/100000 ist durch das vorhandene globale Ausschlusszertifikat ausgeschlossen. Zu betrachten sind alle17 beschrifteten geschlossenen Einheitsquadrate mit disjunkten Inneren in[0,L]² und L∈[L₀,U]. Berührung ist erlaubt.

Eine endliche äußere Wurzelüberdeckung umfasst alle Mittelpunkte in[1/2,U−1/2]² sowie alle Orientierungen modulo90°. Beispielsweise tᵢ=tan(θᵢ/2)∈[−4143/10000,4143/10000]; die rationale Parametrisierung der Eckpunkte benutzt den stets positiven Nenner1+tᵢ². Vollständige SAT-Separation wird als endliche Disjunktion aller benötigten Quadratseiten-Normalen abgebildet. Ein relaxationstechnisches FEAS ist kein Packungszeuge.

Gittergrenzen sind an den gewählten festen Zielparameter gebunden, nicht nachträglich stillschweigend geändert. Jeder Mittelpunkt wird deterministisch genau einem Tile zugeordnet; danach sind geschlossene Tileboxen eine sichere Oberdeckung. Alle Vorzeichen-/Winkelgrenzen und Gleichheitskontakte gehören mindestens einem Kind. Überlappung ist zulässig, Auslassen nicht. Alternativ darf ganz ohne Tiles gearbeitet werden.

Eine D4-/Permutationsreduktion benötigt einen geprüften Abbildungsbeweis: Jede echte Packung hat einen repräsentierten Vertreter, sämtliche Voraussetzungen werden gemeinsam transportiert, und Stabilisatoren/Gleichstände verlieren keine Fälle. Sorting-Gauges und Labelkanonisierung sind Hilfsmittel, keine unbewiesenen geometrischen Einschränkungen. „Generisch“, „keine Mehrfachkontakte“ oder „im bekannten Atlas“ sind keine zulässigen Wurzelannahmen.

Eine abstrakt vollständige exakte Entscheidungsvariante existiert ebenfalls: Man schreibt Vertexcontainment und alle SAT-Alternativen mit der rationalen t-Parametrisierung als semialgebraische Formel, multipliziert nur nachweislich positive Nenner weg und bindetU durch sein isoliertes algebraisches Polynom. Eine vollständige Quantorenelimination über reell abgeschlossenen Körpern entscheidet dann, ob eine Packung mitL<U existiert. Ein akzeptierter Unmöglichkeitsbeleg müsste ihre vollständige exakte Zell-/Vorzeichenzerlegung prüfen; bei Existenz wäre ein exakter Gegenzeuge auszugeben. Dies liefert prinzipielle Terminierung, **keine** brauchbare Laufzeitgrenze oder bereits implementierte skalierbare Lösung. Die nachfolgenden Spezialblätter dienen einer möglichen Beschleunigung; ohne solche vollständige Fallback-Prozedur ist ein adaptiver Produzent mit UNKNOWN-Ausgang nur ein sounder Teilbeweiser, kein nachgewiesen terminierender Globalalgorithmus.

## 2. Warum Minimiererblätter reichen

Die Existenz eines globalen Minimierers folgt aus Kompaktheit des beschrifteten, orientierungsperiodischen Konfigurationsraums bei L≤U und Geschlossenheit der echten Containment-/Nichtüberlappungsbedingungen; die E1-Konstruktion macht die Menge nichtleer. Man kann dies zunächst mit Winkeln auf dem Kreis formulieren und anschließend die endliche Kartenüberdeckung benutzen.

Angenommen,s₁₇<U. Dann besitzt eine Packung mit minimaler SeiteL*=s₁₇∈(L₀,U) einen Wurzelvertreter. Der Beweis muss **mindestens einen solchen globalen Minimierer bewahren**; am einfachsten überdeckt er alle Packungen. Eine zusätzliche Minimiererreduktion ist nur zulässig, wenn ihr Satz ohne Genericityannahmen zeigt, dass aus jeder möglichen Gegenbeispielmenge mindestens ein Minimierer im verbleibenden Bereich existiert. Besondere Kontaktgraphen, Starrheit, Planarität oder Wandbelegungen müssen hergeleitet werden.

## 3. Akzeptierte endliche Proof-DAG und Blattarten

Der unabhängige Checker regeneriert die Wurzel, prüft jede Kindüberdeckung und verfolgt jede referenzierte Theorieannahme. Eine endliche DAG darf Teilbeweise und geometrisch korrekt transportierte Klauseln wiederverwenden. Kreisabhängigkeiten, fehlende Kinder und unbekannte Restzustände werden abgewiesen.

Ein Blatt wird nur in einer dieser Formen akzeptiert:

| Typ | Genau erforderliche Aussage |
|---|---|
| **EMPTY** | In der bezeichneten Zelle und ihrem vollständigen Relationszweig existiert keine echte Packung. Eine streng widersprüchliche rationale äußere Relaxation genügt. |
| **BOUND/ENDGAME** | Jede echte Packung im gesamten Blatt erfülltL≥U. Der referenzierte Satz, Zielparameter, Referenzrahmen, Labels, D4-Transport, Forcingbedingungen, geschlossene Inklusion und Gleichheitsfälle werden geprüft. Eine Typ-/Chart-Inklusion nur des Mittelpunkts genügt nicht. |
| **NO_MIN** | Jede echte Packung im Blatt mitL<U besitzt eine echte zulässige Variation mit kleinerer Seite, oder fällt unter einen gleichwertigen bewiesenen Minimiererausschlusssatz. Somit kann das Blatt keinen angenommenen globalen Minimierer enthalten. |

Ein hinreichender NO_MIN-Beleg kann pro vollständigem glatten Separationszweig einen rationalen Bewegungsvektor mitdL<0 und streng positiver Ableitung aller möglicherweise aktiven physischen Ungleichungen liefern. Diese Ableitungsbedingungen müssen für sämtliche betroffenen Punkte gelten, einschließlich entarteter Kontakte. Nicht aktive Bedingungen bleiben lokal durch Stetigkeit erfüllt. Nullableitungen, nichtglatte Grenzen und nicht ausgewählte SAT-Alternativen brauchen ihren eigenen gültigen Satz oder weitere vollständige Zweige. Bloße LP-Infeasibility des Geschwindigkeitsproblems ist **kein** KKT- oder Minimalitätsbeweis.

NO_MIN muss nur einen zulässigen Abstieg im ursprünglichen Packingraum erzeugen. Die Variation darf die aktuelle Zelle, ihre Tilezuordnung oder eine Sortier-/Symmetriegauge verlassen; sonst würde man künstliche Zellränder mit physikalischen Zwängen verwechseln. Alle tatsächlich physischen Constraints müssen dagegen erhalten bleiben. Bei branchweiser Beurteilung darf ein überlappender offener Zweig nicht stillschweigend fallengelassen werden: Entweder wird jeder Zweig geschlossen oder eine separate vollständige Überdeckung durch akzeptierte Zweige bewiesen.

**Annahmesatz.** Wenn die geprüfte endliche DAG die Wurzel beziehungsweise eine bewiesen minimiererbewahrende Reduktion vollständig durch solche Blätter schließt, kann der angenommene MinimiererL*<U in keinem Blatt liegen. Also s₁₇≥U; zusammen mit der gebundenen E1-Packung folgt Gleichheit. Keiner der drei Blatttypen allein muss alle Konfigurationen behandeln.

## 4. Was momentan fehlt und was bereits widerlegt ist

- Vollständige Wurzelrepräsentation und lokale exakte Checker sind prinzipiell vorhanden. Es fehlt eine vollständige akzeptierte DAG oder ein universeller Reduktionssatz, der den globalen Rest auf vorhandene Endspiele bringt.
- Die exakt nachgeprüfte Viererbarriere bei4,67 zeigt: Isolierte Teilpackungs-Nogoods bisSupport4 können die gepinnte17er-Belegung selbst in vollständiger Bibliothek nicht ausschließen. Sie widerlegt keine kurzen, zusätzlich global begründeten Nicht-Erweiterbarkeitsklauseln.
- **Aktualisierter unabhängiger Abschluss:** UNION_INDEPENDENT_CHECK.json meldet121 exakt geprüfte Zeugen auf94 verschiedenen Teilmengen bei187/40=4,675. Ihre Vereinigung deckt sämtliche24.310 Neunergruppen und damit alle kleineren Gruppen vollständig. Der früher fehlende Sechser ist durch einen echten Packungszeugen mit t=−41/100 positiv geklärt und keine offene Folgeaufgabe mehr. Zwei Zehnergruppen bleiben unbelegt, also geometrisch unentschieden. Die reine isolierte Nogood-Barriere reicht jetzt bisSupport9. Sie ist weder ein gemeinsamer17er-Zeuge noch eine Computequote. Der in cluster-barrier/REPORT.md bewiesene zellindexerhaltende Zentrumstransport erweitert die Machbarkeitsbarriere auf größereContainer bisU; Unmöglichkeitsklauseln werden dadurch nicht nach oben transportiert.
- Der aktuelle Negativ-Branchpilot schließt **0/154 Zweige in0/9 Boxen**. Sein unabhängiger Prüfer bestätigt die Vollständigkeit der Liste und die offen gelassenen Claims, keinen Minimiererausschluss. Die neun älteren Dualobstruktionen enthalten inkompatible mögliche Kontakte und keine echten KKT-Packungszeugen. Eine Umbenennung von OPEN in NO_MIN wäre falsch.
- Die SEMI-/Typendspiele benötigen ihre echten metrischen und strukturellen Voraussetzungen. Das aktuelle R034-Restblatt erfüllt die volle0,034-Inklusion nicht. Existierende4,67-Klauseln und die rationale4,675-Kalibrierung beweisen weder gültigen Transport bisU noch den Endpunkt.

## 5. Separater Kostenvertrag für6–12Wochen auf80Kernen

**PROOF_ACCEPTED** und **BUDGET_CERTIFIED** sind verschiedene Status. Ein begrenzter Lauf, der UNKNOWN ausgibt, hält ein Budget ein, beweist aber keine Erreichbarkeit des Abschlusses innerhalb dieses Budgets.

Ein belastbarer vollständiger Rechenauftrag muss enthalten: eingefrorene endliche Restfamilie samt logischer Überdeckung; terminierende Discharge-Methode für jede Restklasse; obere Grenzen für sämtliche nötigen Schritte und Zahlen-/Proofgrößen; Generierungs-, Import-, Solve-, Speicher-, Replay- und Wiederanlaufkosten; kritischen seriellen Pfad; unabhängig prüfbare Journale und Restlisten. Ein endlicher Tiefencap allein genügt nicht: Es muss gezeigt sein, dass spätestens dort tatsächlich akzeptierte Blätter entstehen. Stichprobenmittel, minimale Tauchtiefe oder ein einzelner schneller Block ersetzen diese Voraussetzung nicht.

Bei gleicher Referenzkernleistung stehen ideal80.640 beziehungsweise161.280CPU-h für6 beziehungsweise12Wochen bereit. Für die explizite Sensitivitätη=0,5 sind es40.320 beziehungsweise80.640Referenzkern-h; Zielkernrateρ multipliziert diese Zahlen. Zusätzlich müssen der kritische Pfad sowie RAM, Platte und Datenübertragung innerhalb desselben Zeitfensters passen.η undρ werden am vorgesehenen System gemessen; bisher gibt es dafür keine Servermessung. Eine mathematische Operationsobergrenze plus konservativ benannte Hardwareannahmen ist von einer bloß empirischen Laufzeitprognose zu unterscheiden.

Messbare Stage-Gates:

1. **Logikgate:** Checker verwirft fehlende Rand-/SAT-Kinder, falsche Targets und ungültige NO_MIN-/Endgameübergaben. Alle Wurzel-/Reduktionsannahmen sind bewiesen und gehasht; UNKNOWN bleibt sichtbar.
2. **Stärkegate:** Ein vorab benannter schwieriger vollständiger Fallblock außerhalb bereits akzeptierter Endspiele wird bisU oder mit bewiesenem Endpoint-Transfer vollständig geschlossen. Kein bloßer Prozentgewinn, kein Austausch durch leichtere Fälle. Der unten genannte Gegenzeugenblock ist ein notwendiger Stresstest, kein Ersatz der gesamten Wurzel.
3. **Globales Restgate:** Jede verbleibende Klasse besitzt einen vollständigen Discharge-Beweis oder eine bewiesene endliche quantitative Discharge-Schranke. Erst jetzt kann die Summe aller Arbeitspakete mit40.320/80.640h beiη=0,5 verglichen werden. Vorher lautet die globale Laufzeit **unbekannt**.
4. **Betriebsgate:** End-to-end-Proofreplay, Resume, Ressourcenschranken und Parallelisierung werden an den tatsächlichen schwersten vorgesehenen Klassen getestet. Eine Schranke, die das6-Wochen-Budget verfehlt, darf nur mit einem benannten≤12-Wochen-Gesamtauftrag bestehen; kein automatisches weiteres Hochskalieren.

## 6. Zwei entscheidende, falsifizierbare nächste Prüfungen

**A. Globale Kopplung oder eine vollständig geprüfte Verfeinerung am belegten Gegenmodell erzwingen.** Ziel ist die ganze gepinnte17er-Belegung bei187/40, einschließlich aller kontinuierlichen Variablen ihrer groben Klassen. Jede Teilansicht muss beim Zusammenfügen dieselben17 Positionen und Winkel verwenden; unabhängig realisierbare Teilpackungen dürfen nicht gleichgesetzt werden. Kandidat ist eine explizit global gültige gekoppelte Relaxation oder eine vorab fixierte, lückenlose feinere Tile-/Winkelzerlegung. Akzeptanz: unabhängig geprüftes EMPTY oder vollständige ENDGAME/NO_MIN-Überdeckung der ganzen Ausgangsbelegung, einschließlich aller verfeinerten Kinder. Eine exakt feasible Lösung der vorgeschlagenen äußeren Relaxation widerlegt nur deren behauptete Ausschlussstärke; ein numerischer Survivor bleibt UNKNOWN. Ein echter gemeinsam geprüfter17er-Packungszeuge wäre dagegen ein Gegenbeispiel zur Kandidatenschranke und getrennt zu behandeln. Keine weitere isolierte≤9-Bibliothek ersetzt diesen Stresstest. Auch sein Bestehen liefert erst einen Fallabschluss, noch keine globale Kostenobergrenze.

**B. Den tatsächlichen NO_MIN-Engpass entscheiden.** Die eingefrorenen9 Boxen/154 Zweige behalten ihre vollständige Domäne. Eine vorab festgelegte stärkere Variante koppelt Zellgeometrie mit den gewählten physischen Kontaktzweigen, statt nur einen konstanten Vektor für die alte Boxunion zu suchen; zulässig wären zertifizierte ortsabhängige Bewegungen oder ein exakter kontaktbedingter Reduktionssatz. Erfolg heißt vollständiger Abschluss mindestens einer benannten ganzen Originalbox mit EMPTY/NO_MIN/ENDGAME, einschließlich aller ihrer Rand-/Alternativzweige. Wieder0 vollständige Boxen oder ein exakter Relaxationsgegenzeuge verwirft diese Variante als aktuellen Reduktionsweg. OberhalbU-Transitkontrollen zählen nur als Kalibrierung.

A–B allein beweisen noch keine globale Bezahlbarkeit. Sie prüfen aber genau die gegenwärtigen logischen Hindernisse. Ohne bestandene Global- und Endpoint-Gates wird kein≤6–12-Wochen-Vollbeweisweg behauptet.

**Offener Theorie-Nachtrag:** Eine physische Planarkontakt-Reduktion wird separat geprüft. Bis ein vollständiger Satz samt Behandlung von Mehrfachkontakten, degenerierten Berührungen, Labels und allen notwendigen Minimierern vorliegt, ist sie keine zugelassene Wurzelreduktion. Selbst ein korrekter Planaritätssatz liefert ohne vollständige Kontaktfallzählung, Discharge und Kostenobergrenze kein Kosten-GO. **BUDGET_CERTIFIED bleibt false.**


## Nachtrag zum finalen Struktursatz dieser Welle

Die zuvor ausstehende Planarkontaktprüfung ist abgeschlossen: [Satz](../math/PLANAR_CONTACT_COMPLEX.md) und [unabhängiges Review](../math/PLANAR_CONTACT_COMPLEX_REVIEW.md). Jeder echte lokale Minimierer besitzt einen physischen planaren Stresssupport mit≤52positivenWrenches,≤70Knoten/≤104Kanten bei einem getaggten Außenknoten; es giltq₃+2q₄≤32. Die Aussage liefert eine universelle notwendige Struktur trotz Degenerationen und Rattlern. Eine feste alte G5-Zeilenwahl darf nicht als der benötigte physische Stress vorausgesetzt werden.

Ein vollständiger geometrischer Enumerator dieser Strukturen oder eine garantiert kontrahierende Umsetzung fehlt weiterhin. Die vorstehenden Global-, Endpunkt- und Budgetgates bleiben deshalb unverändert. Dieser Satz trägt keine Behauptung eines gemessenen CPU-Faktors; BUDGET_CERTIFIED bleibtfalse.
