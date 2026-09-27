# Chefmathematiker-Bericht: Stand und gangbarer Weg zur Optimalität

Stand: **2026-09-27T18:19:54+02:00**, Europe/Berlin. Auftrag: Claude-Opus-5.5-Arbeitsstand mit Astra-Agenten getrennt fortsetzen, unabhängig bewerten und aktuell recherchieren. Der Bericht integriert drei Astra-Unteraufträge, eigene Rechnungen und die Primärquellenrecherche. Ein Urteil mehrerer Agenten ersetzt keinen Beweis; entscheidend sind die bezeichneten Argumente, Zertifikate und Prüfumfänge.

## Urteil

**Wir haben eine exakt geprüfte bekannte Konstruktion und inzwischen ernsthafte lokale Optimalitätsresultate. Einen vollständigen Optimalitätsbeweis haben wir nicht. Ein mathematisch sauberer Weg ist erkennbar; seine praktische Durchführbarkeit ist bislang nicht gezeigt.** Die Hauptlücke ist die universelle Zuordnung aller möglichen besseren Packungen – oder aller möglichen globalen Minimierer – zu vollständig behandelten Fällen. Mehr lokale Zertifikate allein schließen diese Lücke nicht.

Die aktuelle, in dieser Fortsetzung vollständig in zwei vorhandenen Implementierungen nachgerechnete öffentliche Untergrenze lautet

**4,66001 < s₁₇ ≤ U = 4,675530093604550951634… .**

U ist die exakt algebraisch definierte Seitenlänge der Bidwell/E1-Konstruktion, vom Grad 18. Die rechte Dezimalfolge ist nur eine Näherung. Die neue linke Grenze stammt von **Kleddamag**, nicht von uns; sie wurde heute öffentlich bereitgestellt. Unser Beitrag hier ist ihre frische vollständige Replikation, zusätzliche analytische Kontrolle und Einordnung. [Gepinnte Originalquelle](https://github.com/Kleddamag/17-squares-certified-bound/blob/57519bb74085157cb7047ae94c599bce4a006430/bounds/4.66001/PROOF.md)

Die numerische Lücke beträgt ungefähr **0,01552009**, also **0,332% von U**. Das ist ausdrücklich kein Fertigstellungsgrad eines Beweises. Gegenüber dem in der abgebrochenen Solo-Arbeit geprüften Wert 4,640020 ist das Seitenintervall um ungefähr 56,3% kleiner; die neue Verbesserung ist extern. Die unbekannte Geometrie in den 51 Posevariablen verschwindet dadurch nicht.

Die ältere pauschale Diagnose „Counting sei bei 4,62 gesättigt“ ist überholt. Ebenso übernehme ich weder die damalige Erfolgswahrscheinlichkeit≤2% noch eine optimistische Ersatzwahrscheinlichkeit. Dafür fehlen belastbare Daten.

## 1. Welcher Arbeitsstand übernommen wurde

Die Claude-Sitzung lief tatsächlich aus dem QPR-Projektkontext und schrieb die Mathematik nach `Documents/ChatGPT/maths/17squares-solo`. Die relevante Sitzung ist `468dd23d-ec70-4db2-8bf1-157de6ecaa5e`; ihr aufgezeichneter Modellname ist `claude-opus-5-5`. Sie endet am 27.09. um 17:27:52 Berlin mit einem Wochenlimit-Hinweis. Die ältere Session `2738d2bd…` enthält den Stand vom 25.09. und ist nicht der letzte Abbruch.

Die jüngsten Wellen waren E, N4 und N5. Mehrere durch Claude gestartete Rechenprogramme liefen nach dem Agentenabbruch weiter. Deshalb wurden Wrapperstatus, Agentenantworten, STATE-Dateien und tatsächliche Rechenlogs getrennt ausgewertet. Insbesondere gilt: `completed` eines Workflows kann eine leere Ergebnisliste enthalten; `LIMIT` eines Solvers ist kein UNSAT; `ALL CLAIMED VERIFIED` ist keine Deckung unbeanspruchter Fälle.

Der neue Ordner enthält die komplette Solo-Kopie, zusätzliche historische Projektbestände, die relevante Sitzungsevidenz und Ergänzungen der danach fertig gewordenen Outputs. Das ursprüngliche Inventar umfasst 141172 reguläre Dateien mit 18,86GB logischer Datenmenge. Die APFS-Klonkopien sind beim Schreiben getrennt; sie beanspruchen anfangs nicht zwingend dieselbe physische Datenmenge. Es war eine Kopie je Datei bei weiterlaufenden Produzenten, kein atomarer Gesamtzustand. Unfertige Rechenausgaben bleiben als solche gekennzeichnet.

Originaldateien und Originalprozesse wurden nicht verändert. Die Prüfungen beschränkten sich bewusst auf den tragenden mathematischen Pfad und gezielte frische Replays. **Es wird nicht behauptet, jede der 141172 Dateien vollständig gelesen oder jeden historischen Millionenblatt-Baum neu gerechnet zu haben.** Die Bestände wurden inventarisiert; der Umfang jeder tatsächlichen Prüfung ist dokumentiert.

Details: [Workflowrekonstruktion](WORKFLOW_REKONSTRUKTION.md), [Zustandsdaten](WORKFLOW_ZUSTAND.json), [Provenienz](../provenance/SNAPSHOT.json).

## 2. Was mathematisch belastbar vorhanden ist

| Baustein | Stand | Genaue Grenze der Aussage |
|---|---|---|
| E1/Bidwell bei U | Frisch exakt bestätigt: 558 Checks; alle 136 Paare; Polynome und reelle Zielwurzel geprüft | Obere Schranke; keine Optimalität |
| LOCAL-E1 | Zentrale Bootstrap-Zertifikate frisch 32/32 bestätigt, Seitenwachstum und Negativkontrolle geprüft | Lokaler Satz um 13 Kernquadrate; vier übrige Quadrate haben Bewegungsfreiheiten |
| SEMI-E1 | Geerbter Satz erweitert den gemischten Kernradius bis 0,034; analytische Zusammensetzung und früherer unabhängiger Review geprüft | In Positionen und Winkeln lokal; die großen Zertifikatsbäume hier nicht vollständig neu abgespielt |
| E1/Burns/M2/Cantrell/L3-Wortsätze | Mehrere exakte oder unabhängig geprüfte bedingte Ausschlüsse | Nur innerhalb der ausdrücklich definierten Kontakt-/Trennzellen und Winkelfenster |
| Globale Untergrenze 4,66001 | Neues vollständiges Zwei-Sprachen-Replay plus analytischer Check in dieser Fortsetzung | Universell, freie Einzelrotationen und Randkontakte; externe Urheberschaft; keine Lean-Formalisierung |
| FOUR-TILT | Vorhandene vollständige Ledger abgeglichen; mindestens vier Neigungen über ungefähr 5° im angegebenen Scope | Hilfssatz; keine universelle Sechs-Neigungen-Struktur |
| Packungssuche und Atlas | Viele echte Kandidaten, Becken und lokale Mechanismen | Keine bewiesene Vollständigkeit; fehlender besserer Fund ist kein Ausschluss |
| Lean | Quellstand zeigt 4,46≤s₁₇≤4,67554 im korrekten Geometriemodell, ohne gefundene `sorry`/Problem-Axiome | Nicht das exakte U, nicht LOCAL-/SEMI-E1, nicht der aktuelle Globalbound; heute kein frischer Kernelbuild |

Die Bezeichnung „lokal isoliert“ betrifft den 13-Quadrate-Kern. Sie bedeutet nicht, dass alle 17 Quadrate starr festliegen. Die Gleichheitsmenge enthält Slider- und Rattlerfreiheiten. Winkel und Positionen gehen in den lokalen Abstand gemeinsam ein;0,034 ist kein reines Winkelmaß oder Abdeckungsanteil.

Der alte Dateiname `SOLUTION.tex` kann irreführen: Der Inhalt erklärt selbst, dass die Optimalität offen bleibt; die dortige globale Untergrenze ist veraltet. Maßgeblich ist die Beweiskette, nicht der Dateiname.

Details und frische Einzelnachweise: [Mathematisches Audit](UNABHAENGIGES_MATHE_AUDIT.md).

## 3. Tatsächlich fortgesetzte Arbeit

### Vollständige Prüfung des abgebrochenen le5a-Strangs

Bei Abbruch war die Produktion von 117 Winkelkacheln gestartet; sie wurde im Hintergrund fertig. Bis dahin waren nur vier Testkacheln unabhängig geprüft. Diese Prüflücke ist jetzt geschlossen:

- **117 Kacheln vollständig nachgerechnet.**
- **30** lokalisieren die 13 Kernquadrate innerhalb des benötigten Radius 0,03.
- **44** sind unter dem verwendeten Seitenlimit leer.
- **74 beanspruchte Aussagen bestanden; keine beanspruchte Aussage scheiterte.**
- **43 Kacheln bleiben offen.**

Der Seitenschwellwert ist U_loc=4,675530093604551+1/1600. Ein zusätzlicher unabhängiger Guard prüft Header, exakte Boxgrenzen, Datenbindung, 19 Linkdefinitionen, vollständiges Grid und fünf Manipulationskontrollen. Geschlossene Kachelränder sind dabei berücksichtigt.

Daraus wurde eine verständliche Folgerung herausgearbeitet: **Wenn die 16 gelabelten Wortquadrate die 19 ausdrücklich vorgeschriebenen strikten räumlichen Zellen erfüllen und ihre Winkel höchstens 1/8° von E1 abweichen, greift das lokale Endspiel und schließt L<U aus.** Die Zentren müssen dazu nicht bereits als nahe E1 vorausgesetzt werden; ihre Nähe wird hergeleitet. Die räumlichen Zellen bleiben aber Voraussetzungen. „Ähnliche Winkel allein“ ist nicht bewiesen.

Dies ist ein echter bedingter Teilfortschritt. Die 74/117 sind weder ein Volumenanteil des globalen Konfigurationsraums noch ein Beweisfortschritt in Prozent.

Ein anschließender begrenzter Pocket-Versuch an einer offenen Kachel lieferte kein neues Leerheitszertifikat. Auch der überprüfte Übergang an den größeren SEMI-E1-Radius 0,034 scheiterte: Die vom Produzenten angezeigte Hülle 0,030750 bezog sich auf einen verschobenen LP-Referenzpunkt. Der unabhängige Checker addiert dessen Abstand zu E1 und erhält 0,055452. Diese Größen dürfen nicht verwechselt werden. Der Versuch ist damit offen, kein Gegenbeispiel und keine bewiesene Methodengrenze; die 74/117-Zählung bleibt unverändert. Der Befund betrifft den neuen Pilotversuch und nicht die bestätigte Erstproduktion mit E1-nahem Referenzpunkt. Siehe [R034-Prüfung](E1_RESTKACHEL_R034.md).

Details: [Replay](E1_WINKELFORTSETZUNG_REPLAY.md), [mathematische Schnittstelle](E1_WINKELFORTSETZUNG_SCOPE.md), [Restkachel-Pilot](E1_RESTKACHEL_PILOT.md).

### Neue öffentliche Front vollständig geprüft

Die Recherche fand einen heute veröffentlichten Originalcommit, den ältere Übersichtsseiten und Suchindizes noch nicht erfasst hatten. Das vollständige Zertifikat wurde unverändert gepinnt und beide bereitgestellten geometrischen Implementierungen frisch ausgeführt. Ergebnis:

- 2168/2168 Winkelintervalle in Python und JavaScript;
- identische Minima und Zellzahlen in jedem Intervall;
- exaktes Budget M=17000402008 und Minimum Γ=1000026844;
- **17Γ−M=54340>0**;
- 86 Regeltypen und acht beschädigte Zertifikatvarianten kontrolliert.

Ein zusätzliches, anders aufgebautes rationales Skript prüfte Budget, Kernreserven, Intervallkette und sichere Summengrößen. Der analytische Review behandelt Randkontakt, geschlossene Ereignisgrenzen und den Übergang von Ausschluss am rationalen Ziel zu einer strikten Schranke für s₁₇.

Das sind frische Rechenläufe vorhandener Autorenprüfer und ein zusätzliches Analytikaudit, kein neuer fremder menschlicher Peer Review und keine vollständige unabhängige Neukonstruktion beider Engines. Die lokale NumPy-Version weicht vom Autoren-Pin ab; die getrennte BigInt-Implementierung stimmt vollständig überein. Ein zunächst einprozessiger Python-Lauf wurde aus Laufzeitgründen durch den vollständig abgeschlossenen Dreiprozesslauf ersetzt. Der abgebrochene Teil zählt nicht als Beleg; alle 2168 Vergleiche verwenden ausschließlich die fertigen Receipts.

Details: [neues Prüfergebnis](../experiments/kleddamag-466001-full/theorem.json), [analytischer Review](../research/466001_ANALYTISCHES_REVIEW.md), [aktuelle Primärquellen](../research/AKTUELLER_FORSCHUNGSSTAND.md).

## 4. Wie ein Optimalitätsbeweis aussehen könnte

Eine saubere Architektur hat drei mathematische Stufen:

1. **Exakte Konstruktion:** Die 17 Quadrate bei U existieren. Diese Stufe ist im normalen mathematischen/exakten Rechenmodell vorhanden.
2. **Universelle Reduktion:** Jede mögliche bessere Packung fällt in einen vollständig aufgeführten und korrekt abgegrenzten Fall, oder zumindest jeder mögliche globale Minimierer unter U fällt in einen solchen Fall. Diese Stufe fehlt.
3. **Scharfe Endspiele:** In jedem dieser Fälle gilt L≥U. Für E1-nahe Fälle gibt es starke Bausteine; für einige andere Typen strenge Ausschlüsse. Die globale Liste und die Ränder sind nicht geschlossen.

Man kann die zweite Stufe geometrisch beweisen, durch vollständige zertifizierte Unterteilung erledigen oder beides kombinieren. Für die algorithmische Variante braucht jeder verbleibende Bereich entweder einen nachprüfbaren Ausschluss oder eine korrekte Übergabe an einen Endspielsatz. Alle zulässigen Orientierungen, gemeinsame Variablen je Quadrat und die Randlagen der offenen Zellen müssen erfasst sein.

Eine Klassifikation *aller globalen Minimierer* würde reichen, weil das Minimum aufgrund der Kompaktheit angenommen wird. Das kann schwächer sein als eine Klassifikation jeder Packung. Numerische KKT-Listen reichen dafür jedoch nicht: degenerierte Fälle, nichtisolierte Familien und fehlende Regularität müssten ebenfalls behandelt werden.

Eine zusätzliche Eindeutigkeitsbehauptung „jede Packung bei U ist E1“ ist für die gestellte Optimalität nicht nötig. Andere gleich gute globale Optima dürften existieren. Wir sollten diese stärkere Behauptung nicht aus Versehen zur Pflicht machen.

### Was derzeit praktisch gangbar erscheint

Die lokale/semilokale Theorie ist ein gangbarer Arbeitsstrang mit schon vorhandenem Ertrag. Ein globaler Hybrid aus sicheren geometrischen Schnitten, SAT/PB- oder Intervallüberdeckung und lokalen Endspielen ist prinzipiell plausibel. Die derzeit getesteten Varianten zeigen aber noch keine bezahlbare vollständige Überdeckung nahe U. Solvergeschwindigkeit auf ausgewählten Zellen ist dafür ein Baustein, kein Nachweis.

Die neuen Ladungsregeln sind klar gangbar für weitere Untergrenzen. Wir sollten ihren möglichen Ertrag nicht mit einer veralteten pauschalen Sättigungsaussage beschneiden. Umgekehrt ist ein endliches, mit fester positiver Reserve geschrumpftes Kernmodell für das exakte Endspiel begrenzt: Ein kleines, separat gegengeprüftes Stabilitätslemma konstruiert links von einer echten Packung weiterhin zulässige disjunkte Kerne, obwohl die vollen Eltern überlappen dürfen. Keine bloß gültige Counting-Folgerung derselben festen Relaxation kann diesen Zeugen ausschließen. **Das ist kein allgemeines Counting-NO-GO.** Adaptive Reserven gegen null und zusätzliche volle Quadratbedingungen liegen außerhalb des Lemmas. [Präziser Scope](../research/STRICT_CORE_SCOPE_LEMMA.md)

**Meine Einschätzung:** Die Verbindung zwischen bekannten Endspielen und vollständiger Restraumbehandlung ist ein sinnvoller Forschungsweg. Der vorhandene Stand rechtfertigt weder „kurz vor dem Vollbeweis“ noch „aussichtslos“. Ein kurzfristiger Gesamtabschluss lässt sich nicht seriös versprechen. Ein weiterer Satz, der tatsächlich eine bisher unbeherrschte ganze Restklasse erfasst, wäre aussagekräftiger als viele neue Katalogchecks.

## 5. Konsequenzen für den Wettlauf

Die stärkste unmittelbar belegte eigene Leistung ist die lokale E1-Theorie samt ihrer erweiterten Typanbindung. Die heute stärkere skalare Untergrenze stammt aus einem anderen öffentlichen Repository. Mehrere öffentliche Autoren-/Accountlinien sind belegt; ihre organisatorische Unabhängigkeit und etwaige Verbindung zum Nutzer wurden nicht festgestellt. Ebenso wurde keine kleinere öffentlich belegte Packung oder vollständige Optimalitätslösung gefunden. Such-Nichtfund ist keine Garantie.

Daraus folgt folgende Priorität:

1. **Aktuelle Front übernehmen.** Neue universelle Bound-Arbeit unter 4,66001 ist kein Rekordfortschritt. Läufe bei 4,62/4,642/4,645 können noch notwendige Methoden-Kalibrierungen sein; ihr Nutzen muss genau so benannt werden. Ausschlussklauseln von kleinerem L dürfen nicht ungeprüft für größeres L wiederverwendet werden.
2. **Eigene lokale Resultate sauber abschließen.** Manuskript, Referenzen, exakte Satzhypothesen, Daten und portable Prüfanleitung zu einem klar abgegrenzten Paket verbinden. Bestehende Prioritätsbehauptungen prüfen. Lokale Zeitstempel/Hashes allein sind keine unabhängige öffentliche Prioritätsbezeugung. In dieser Sitzung wurde nichts veröffentlicht.
3. **Die globale Lücke konkret angreifen.** Erst einen vollständig spezifizierten Restbereich mit freien Orientierungen oder eine vollständige geometrische Klasse schließen. Vorher die Eingabemenge, alle Grenzfälle und das messbare Erfolgskriterium festhalten.
4. **Offene Zellränder priorisieren.** Der Atlas zeigt tatsächliche Randentartungen. Ein neuer Satz sollte sie behandeln oder eine lückenlose alternative Zuordnung geben. Das ergänzt die Endspiele unmittelbar.
5. **Bessere Konstruktionen weiter ergebnisoffen suchen.** E1-Optimalität bleibt eine Vermutung. Ein numerischer Fund unter U wäre erst nach exakter Geometrieprüfung ein Gegenbeispiel.
6. **Lean auf die richtige Stufe bringen.** Zuerst exakte algebraische Konstruktion und klar begrenzte Checker-Soundness. Der fehlende universelle Satz wird durch Formalisierung nicht erzeugt.

Bestehende Hintergrundjobs wurden nicht pauschal neu gestartet oder gestoppt. Fertige Atlas-, Transit- und Bisektorprüfungen wurden anhand ihrer tatsächlichen Logs eingesammelt; eine zweite identische Rechnung hätte hier keine neue Mathematik geliefert. Die deduplizierte Fortsetzungsqueue steht im Handoff.

## 6. Was noch ausdrücklich nicht erreicht ist

Kein exakter Wert von s₁₇; keine Entscheidung, ob eine bessere Packung als Bidwell existiert; keine universelle Wort-/Kontakttypklassifikation; kein vollständiger U-naher Ausschlussbaum; keine heutige Vollwiederholung sämtlicher geerbter Zertifikate; kein frischer Lean-Kernelbuild und keine Lean-Optimalität.

Das schmälert die vorhandenen lokalen Sätze nicht. Es bezeichnet die Arbeit, die zwischen dem aktuellen Stand und dem ursprünglich geforderten Optimalbeweis tatsächlich liegt.
