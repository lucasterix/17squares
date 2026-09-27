# Welle 2: messbarer Fortschritt, globaler Abschluss weiterhin offen

27.09.2026. Fortsetzung mit drei Astra-Fachagenten und Root, ausschließlich auf dem vorhandenen Mac. Diese Welle baut auf STATE.md und den geprüften Resultaten der vorherigen Wellen auf. Alle neuen Artefakte liegen in diesem separaten Forschungsordner; ursprüngliche Forschungsdateien wurden nicht geändert.

**Das verlangte Endziel ist noch nicht erreicht:** Weder liegt ein globaler Optimalitätsbeweis vor, noch ist nachgewiesen, dass nur noch Wochen oder wenige Monate Rechenzeit fehlen. Die universelle Schranke bleibt **4,66001 < s₁₇ ≤ U ≈ 4,675530093604550951634**. Gleichzeitig haben wir einen unabhängig geprüften mathematischen Strukturgewinn und einen gemessenen algorithmischen Gewinn erzielt.

## Was tatsächlich näher ans Ziel führt

Der bisherige allgemeine physische Kontaktsatz ließ einen planaren Stützkomplex mit höchstens70 Knoten und104 Inzidenzkanten zu. Er garantierte noch keinen handhabbaren Katalog. Jetzt sind zusätzliche universelle Einschränkungen bewiesen und unabhängig gegengelesen:

- Nach der zulässigen Wahl einer positiven Kraftkomponente ist der ausgewählte Inzidenzgraph zweifach zusammenhängend. Weder ein einzelner Körper noch ein einzelner tatsächlicher Kontaktpunkt darf den übrigen belasteten Teil vom Container trennen.
- Ein Quadrat mit genau zwei belasteten Kontaktpunkten hat nur zwei mechanische Grundtypen: Kraftübertragung über gegenüberliegende Seiten mit Länge1 (A), oder über gegenüberliegende Ecken mit Länge√2 (D). A behält einen seitlichen Verschiebungsparameter.
- Eine unverzweigte Kette solcher Körper verläuft gerade. UnterhalbU enthält sie **höchstens fünf Quadrate**. Die vollständige lokale Bibliothek umfasst **46 nichtleere geordnete A/D-Wörter**, bzw. 47 einschließlich leerem Wort; nach Umkehr 31 bzw. 32. Das sind Kettentypen, keine globale Packungstypenzahl.
- Reine Wandketten sind im ganzen Zielintervall ausgeschlossen. Auch ein Kern ohne Verzweigungskörper und mit genau einem hochgradigen Kontaktpunkt ist ausgeschlossen. Es muss mindestens ein Verzweigungskörper oder mindestens zwei hochgradige Kontaktpunkte verbleiben.
- Nach Kettenkontraktion reichen als sichere Obergrenzen **44 Kernknoten und84 Kernkanten**. Die erste Zwischenrechnung 50/100 wurde durch die gemeinsam geprüfte Zählung q₂+2q₃+2q₄≤3s+1 weiter verbessert.

Warum diese Reduktion trägt: Sie folgt aus Gleichgewicht echter Druckkräfte an tatsächlichen Kontaktpunkten, der Quadrat­geometrie und vollständiger Container­einschließung. Sie setzt weder generische Starrheit noch eine katalogisierte E1-Form voraus. Die Wort- und Wandspektrenzählung erfolgt exakt in Q(√2), mit separater Implementierung. Die 340 geprüften Wandspektralfälle liefern keinen Wert im Zielintervall. [Beweis und Katalog](topology/REPORT.md), [unabhängiges Review](topology/INDEPENDENT_REVIEW.md).

Der quantitative Variablengewinn ist begrenzt, aber präzise: Eine Kette mit k Körpern benötigt nur eine gemeinsame Richtung statt k unabhängiger Körperwinkel. Die seitlichen A-Verschiebungen und sämtliche Kollisionen mit anderen Körpern bleiben. Ein exaktes Gegenbeispiel im Bericht zeigt, dass selbst bei festen Kettenendpunkten ein echter kontinuierlicher Verschiebungsrest bestehen kann. Eine reine Längenliste löst deshalb das globale Realisierungsproblem noch nicht.

## Gemessener Rechengewinn auf identischer Familie

Die Familie besteht aus32 bereits vor dieser Welle eingefrorenen primären Testboxen sowie einer gesonderten groben 17er-Klasse. Die 32 Boxen verwenden L=4,67553 als obere Containergrenze. Die grobe Klasse verwendet L=4,675. Die ursprünglichen Zentren- und Winkelintervalle bleiben vollständig erhalten; Zeugenwinkel werden nicht als feste Winkel ausgegeben.

| Verfahren | Ganze primäre Boxen exakt leer | Grobe17er-Klasse | CPU-s einschließlich unabhängiger Zweitprüfung |
|---|---:|---|---:|
| Vorhandener gekoppelter Prüfer, innere Grenze512 | 4/32 | offen | 4,026251 |
| Zusammengeführte Normalwinkelintervalle, ebenfalls512 | 22/32 | offen | 3,411451 |
| Danach adaptive Verfeinerung, kumulierter neuer Pfad | 29/32 | offen | 215,243344 |

Im direkten gepaarten Vergleich werden **18 zusätzliche Originalboxen** geschlossen; kein vorheriger Abschluss geht verloren. Einschließlich beider exakter Prüfungen sinkt die instrumentierte CPU-Zeit um **15,27%**. Ohne die unabhängige zweite Prüfung waren es 3,091035→2,117638 CPU-s, also31,49%. Die Zahl besuchter innerer Suchknoten fällt von 12748 auf 4163, um67,34%. Alle Vergleiche sind auf dieser Familie gemessen; sie liefern keine globale Laufzeitprognose.

Die Verbesserung vereinigt zunächst überlappende oder berührende Intervalle zulässiger Trennnormalen. Diese Vereinigung lässt die kontinuierliche Menge zulässiger Normalen unverändert und vermeidet doppelte Winkelzweige. Die anschließenden linearen Hüllen werden neu aufgebaut; sie sind nicht allgemein als stärker als jede alte Hülle bewiesen. Dass die beobachteten 22 Ausschlüsse gültig sind, folgt aus ihren unabhängig nachgerechneten rationalen Beweisen und vollständigen Disjunktionsdeckungen. [Gepaarter Versuch](arc-merge/PRODUCTION.json), [Review](arc-merge/INDEPENDENT_REVIEW.md), [getrennte Zweitprüfzeiten](arc-merge/REPLAY_TIMING.json).

Die adaptive Fortsetzung der elf offenen Wurzeln brachte **sieben weitere ganze Abschlüsse**. Sie benötigte 144,776242 CPU-s für Produktion einschließlich erster Prüfung und 67,055651 CPU-s für die unabhängige Prüfung. Alle 1305 Baumknoten, 158 Leereblätter und lückenlosen rationalen Halbierungen wurden geprüft. Es bleiben 500 offene Teilblätter in vier offenen Wurzeln. Die sieben zusätzlichen Abschlüsse dürfen nicht allein dem Winkelintervallzusammenführen zugeschrieben werden: Die innere Grenze stieg auf 2048, und es wurden zusätzliche vollständige äußere Winkelzerlegungen verwendet. [Endprüfung](refinement/INDEPENDENT_REVIEW.md).

Die Zeiten sind instrumentierte Prozess-CPU-Zeiten; Imports und teilweise gemeinsame Datei­verarbeitung sind nicht in jedem Arm enthalten. Die kumulierten 215,24 CPU-s zählen den erfolgreichen neuen Ausführungspfad, nicht alle Entwicklungskosten, übrigen Piloten oder die gesamte bisherige Forschung. Es wurde kein 80-Kern-Server verwendet.

## Was nicht funktioniert hat und was daraus folgt

Der neue physische Kontaktfilter entfernt **656 von 3449 möglichen Kraftzeilen**, also19,02%. Er verwirft Kontaktbehauptungen, bei denen der Angriffspunkt nur auf einer verlängerten Kante liegen könnte, tatsächlich aber außerhalb des zweiten Quadrats läge. Trotzdem schließt er **0/32** primäre Boxen. Auch ein ergänzender Ansatz mit lageabhängigen starren Geschwindigkeitsfeldern und gemeinsam behandelten Drehmomenten schließt 0/32. Beide wurden unabhängig geprüft; stationäre Kontrollen blieben offen und eine kontrollierte komprimierbare Packung wurde erkannt. Weniger Kraftzeilen allein ist somit kein gemessener Fortschritt bei den Ausschlüssen. [Filterergebnis](physical-filter/RESULT.md), [unabhängiger Geometrieaudit](review/REVIEW.md).

Ein letzter kleiner Pilot verwendet gemeinsame x,y,t-Variablen für alle eindeutig erzwungenen Trennzweige. Er schließt **0/4** der verbliebenen Originalfälle. Die grobe 17er-Klasse besitzt dabei 82 mehrdeutige Paare und keinen einzigen eindeutig erzwungenen Zweig; das einfache gemeinsame LP enthält dort nur die Wandbedingungen. Dieser Versuch widerlegt keine stärkeren gemeinsamen Modelle, zeigt aber konkret, weshalb die getestete einfache Variante zu schwach ist. [Herleitung und Grenzen](shared-angle/MATH.md).

Die vorige Welle hatte bereits eine strengere Warnung geliefert: Für dieselbe grobe 17er-Zuweisung existieren echte Packungszeugen für jede einzelne Teilgruppe bis zu neun Quadraten.121 exakte Teilpackungszeugen decken alle 24310 Neunergruppen. Verschiedene Teilgruppen verwenden verschiedene Posen. Isolierte Kleincluster-Ausschlüsse können diese Grobklasse daher nicht schließen. Gemeinsame Posen, geometrische Erweiterbarkeit oder eine echte universelle Minimiererreduktion sind erforderlich. Die hier gemessenen gekoppelten lokalen Abschlüsse bestätigen den Nutzen gemeinsamer Geometrie; die unverändert offene große Klasse zeigt, dass der globale Anschluss noch fehlt.

## Exakt offener Rest und nächste Forschungsentscheidung

Die drei primären Restboxen heißen transit360_wide, basin0_primary und basin1_primary. Zusätzlich bleibt coarse17_full_classes offen. Selbst ein Abschluss aller 32 primären Boxen wäre keine globale Raumdeckung. Ferner liegt die hier getestete Obergrenze 4,67553 noch ungefähr 9,36·10⁻⁸unter U; ein Endpunktargument würde dadurch nicht ersetzt.

Der neue Katalog macht den globalen Strukturansatz konkreter. Für eine tatsächlich kalkulierbare globale Route fehlen aber weiterhin:

1. Eine vollständige Aufzählung der zulässigen planaren Kerne samt Kontakt-, Wand- und Kettenzuordnungen. Die Gesamtzahl der Kettenkörper darf 17 nicht überschreiten; eine unabhängige Wahl von 47 Wörtern auf jeder Kante wäre eine viel zu große Überzählung.
2. Eine gemeinsame geometrische Realisierung oder ein Ausschluss aller 17 Quadrate pro Restklasse, einschließlich unbelasteter Quadrate, Kontaktpunkt­verschmelzungen und A-Verschiebungen. Endliche Wortanzahl bedeutet keine endliche Liste fester Posen.
3. Vollständige Übergabe des überlebenden Restes an ein gültiges Endspiel bis zum exaktenU, mit oberer Gesamtkostenschranke. Ein ausgewählter günstiger Pilot genügt dafür nicht.

Der nächste sinnvolle Schwerpunkt ist damit die **vollständige Kernzählung unter gemeinsamem Körper-/Kraftbudget und ihre Kopplung an gemeinsame Geometrie**. Ein entsprechender Enumeratorvertrag und die Grenzen einer Budgetprognose stehen im [unabhängigen Aufzählungsaudit](topology/ENUMERATION_BUDGET_AUDIT.md). Weitere identische Kraftfilterläufe oder bloße Vervielfachung der Rechenkerne sind durch diese Ergebnisse nicht begründet. Server, Lean und Veröffentlichung bleiben zurückgestellt.

## Wettlauf und ehrliche Fortschrittsmessung

Der zuletzt vollständig überprüfte öffentliche Kleddamag-Stand wurde in der vorherigen Welle am 27.09.2026 um 17:46 UTC abgerufen: Head 57519bb…, globale Untergrenze 4,66001, kein veröffentlichter exakter Optimalitätsbeweis. Diese Welle hat keine neue öffentliche Version abgerufen. Daraus lässt sich weder ein bevorstehender Abschluss seiner Arbeit noch das Scheitern seines Ansatzes vorhersagen. Sein nachgewiesener globaler Schrankenfortschritt bleibt substantiell. [Gepinnter Änderungsverlauf](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/CHANGELOG.md).

Für unsere Welle sind die belastbaren Zahlen: **25 zusätzliche geschlossene primäre Testboxen gegenüber der geometrischen Baseline,15,27%weniger CPU im direkten gepaarten Pilot, 46 exakte nichtleere Kettentypen, 44/84 als verbesserte Kernobergrenzen.** Die Verbesserung der universellen Untergrenze beträgt 0. Der verbleibende globale Computeaufwand ist unbekannt; weder 29/32 noch die Strukturgrößen dürfen als Prozentsatz eines fertigen Optimalitätsbeweises ausgegeben werden.
