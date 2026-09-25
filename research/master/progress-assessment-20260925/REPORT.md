# Fortschritt, globale Lücke und Entscheidungen — 25. September 2026

Dies ist eine strategische Fortschrittsbewertung mit Eingangstriage, keine neue
Theorem-Zulassung. Main vor der Prüfung: 6943f6e7f78beb3605895f4732462cd02a3b83cb.
Geprüfte Lieferstände: A da99f4fa256101f55eb6d0561d4f8b8f12dee9e5 und
B bffeecc93db148d74bb5e5e5e8903d12869c69af. Die eingefrorenen Ergebnisberichte,
Gegenprüfungen und das B28-Intake stehen in INPUTS.json. Berichtete Rechenprüfungen
werden hier nicht als neue Master-Replays ausgegeben. Worker-Starts beweisen weder
einen neuen Satz noch, dass der Prozess zum Zeitpunkt des Lesens noch läuft.

## 1. Was tatsächlich feststeht

Der akzeptierte Stand bleibt

    461300/99853 < s17 <= U,
    461300/99853 = 4.61979109290657266...,
    U = 4.67553009360455095... .

Die numerische Lücke beträgt ungefähr 0.055739000698. U ist eine exakt belegte
obere Konstruktion; ihre Optimalität ist weiterhin eine zu prüfende Vermutung.
EXT461 wurde aus externer Forschung nach vollständiger Prüfung übernommen; es
ist keine neue Untergrenzen-Entdeckung dieses Teams. Die jüngsten eigenen
Teilbeweise haben die akzeptierte globale Untergrenze nicht weiter erhöht.
Quelle der Zulassung und Attribution: ../progress-review-20260924/REPORT.md.

Sei k die Anzahl der Quadrate mit unsigned tilt > 1/64 rad, also ungefähr
0.89525 Grad, gemessen zur nächsten achsenparallelen Orientierung. Gleichheit
gehört zur Gruppe der nahezu achsenparallelen Quadrate. Für L <= V = 4.6756:

| Bereich | Akzeptierte Aussage | Noch offen |
|---|---|---|
| k <= 2 | Vollständig ausgeschlossen; H16W105 erzwingt sogar mindestens drei Breiten > 21/20 | Kein erneuter Suchlauf nötig |
| k = 3 | C14-Grundlagen und bestimmte vollständige Teilklassen, insbesondere SI20, ausgeschlossen | Andere Restklassen; weitere gelieferte Zertifikate sind teils noch nicht master-integriert |
| k = 4 | C13-T135 schließt alle Packungen aus, in denen auch die vier größeren Winkel höchstens 13.5 Grad betragen | Mindestens einer dieser vier Winkel > 13.5 Grad |
| k >= 5 | Mehrere notwendige geometrische Bedingungen und örtliche Ausschlüsse | Keine vollständige globale Reduktion oder Klassenabdeckung; insbesondere k = 7 |

C13-T135 quantifiziert über sämtliche Zentren, Vorzeichen und Kontakte in
seinem Winkelbereich. Der vollständige geprüfte Intervallbaum ist ein
Kontinuumsbeweis, keine Stichprobe. Dieser echte Teilbeweis beseitigt aber
keinen Teil des k >= 5-Komplements allein aufgrund seiner Fallzahl.
Die bekannte Konstruktion hat k = 7; es ist nicht bewiesen, dass jede optimale
oder bessere Packung diese Klasse oder ihr Kontaktmuster haben muss.

## 2. Warum die globale Untergrenze stehen bleibt

Ein universeller Ausschluss muss jede mögliche Klasse erfassen. Ein stärkerer
Beweis in einer bereits gut kontrollierten Klasse hebt die gemeinsame
Untergrenze nicht, solange eine andere Klasse unterhalb der angestrebten
Schwelle unbehandelt bleibt. Viele lokale Verbesserungen addieren sich nicht
automatisch zu einer globalen Schranke.

Hinzu kommt ein konkret nachgewiesener Informationsverlust. Die akzeptierten
COREBAR/ATC-CROSS-Modellzeugen erfüllen bestimmte Kern-, Balken- und
Trennbedingungen, obwohl ihre vollständigen Quadrate überlappen. Sie sind
keine Packungen und keine Gegenbeispiele gegen U. Sie zeigen, dass gerade die
definierten vereinfachten Bedingungen für einen Optimalbeweis nicht ausreichen.
Die neue Budgetprüfung erweitert diesen Befund als unabhängig geprüfter
Kandidat auf genau bezeichnete Hybridbudgets. Sie behauptet keine Grenze für
alle Schnittlängenmethoden oder für die Vereinigung aller akzeptierten Tests.

Der fehlende Informationsschritt ist beispielsweise die gemeinsame Lage und
derselbe Winkel eines vollständigen Quadrats über mehrere Schnittlinien
hinweg. Getrennt optimierte günstige Schnittlängen müssen nicht durch ein
einziges Quadrat realisierbar sein. Eine Formel, die diese Kopplung besser
erfasst, ist erst dann ein globaler Fortschritt, wenn ihre benötigte Geometrie
in einem bislang offenen Bereich nachgewiesen wird.

## 3. Jüngste Lieferungen: Gültigkeit und Relevanz getrennt

### RR-077 — A-020: CORE-BUDGET-SCOPE

**Stand:** unabhängig geprüfter Kandidat; vollständige Master-Zulassung bleibt
offen. Der nicht verfassende Prüfer liefert eigene analytische Herleitungen und
eine exakte Ereignisrechnung über alle Linien. Kein neuer Master-Replay hier.

**Neues Wissen:** Die angegebenen Phasen- und Hybridbudgets lassen denselben
Nicht-Packungszeugen bei L0 = 2337/500 = 4.674 zu; die vollständigen
Siebzehn-Quadrat-Schnittsummen verwerfen ihn. Reparaturen: ATC als Abhängigkeit,
korrekte Herkunft von L0 < U und ein z > 0-Guard vor allgemeiner Checker-Wiederverwendung.

**Einordnung:** Kandidat für eine nachgewiesene Grenze eines genau benannten
Ansatzes und zusätzliche Absicherung. Keine neue ausgeschlossene Packungsklasse,
keine Schrankenänderung. A-020-Lieferung schließen; unabhängige Arbeit nicht
wiederholen. Master-Integration bleibt separat. Keine Budgetverdichtung auf
diesem Modell ohne zusätzliche geometrische Information.

### RR-078 — A-021: gemeinsame Winkel bei Schnittprofilen

**Stand:** unabhängig geprüfte Kandidaten mit notwendigen Korrekturen. Die
Prüfung bestätigt die Einlinien- und gemeinsamen Mehrlinienformeln im genannten
Bereich. Das behauptete Dreilinien-Beispiel ist falsch und wird verworfen.
Die Wandschranke ist nicht im ursprünglich behaupteten ganzen Bereich scharf;
die korrigierte stückweise Schärfeaussage des Auditors ist maßgeblich.

**Neues Wissen:** Bestimmte gekoppelte Profile sind stärker als getrennte
Minima. Die Verstärkung verschwindet aber an exakter Tangentiallage; es fehlt
ein Satz, der geeignete nichttangentiale Lagen im offenen Packungsbereich
erzwingt. Der getestete alte Modellzeuge war bereits ausgeschlossen.
Der Vergleich mit allen akzeptierten wandadaptiven Tests bleibt offen.

**Einordnung:** Kandidaten für Beweisbausteine und eine präzise Anwendungsgrenze.
Kein belegter neuer globaler Ausschluss. A-021-Runde schließen, Anwendungen
pausieren. Wiederaufnahme nur mit benanntem offenem Eingabebereich, bewiesenen
Lagevoraussetzungen und einem belegten Informationsgewinn gegenüber dem dort
bereits verwendeten Modell. Keine neue Suche allein aufgrund der Formel.

### RR-079 — A-022: Ordnungen von konvexen Schnitten

**Stand:** unabhängig geprüfter Satzkandidat mit den im Audit angegebenen
Präzisierungen. Für jede Achse separat existiert eine mit den Schnitten
verträgliche globale Reihenfolge. Eine einzige gemeinsame Reihenfolge für beide
Achsen ist falsch. Die offene Projektionskonvention ist wesentlich.

**Präzisierungen:** ORDER-TRANSFER braucht die Nichtleerheit in Alternative ii;
die umgekehrte Ordnung bedeutet einen Widerspruch, keine realisierbare leere
Überlappung. C2 vergleicht mit bloßen Längendaten, nicht mit vollständig
lageverträglichen Schnitten. Bei SEP-CONE betrifft die offene Halbebene nur
von null verschiedene Normalen: der Kegel selbst enthält immer null.

**Relevanz:** Die Ordnungsbedingungen gelten bereits für die disjunkten Teile
der genannten Modellzeugen; der exakte LP-Ansatz bei festen Winkeln impliziert
sie ebenfalls. Kein zusätzlicher Ausschluss ist geliefert. Als strukturelles
Resultat bewahren, als aktuelle Ausschlusskampagne stoppen. Wiederaufnahme
braucht eine konkrete Winkelintervall-Anwendung, die eine bislang nicht
erkannte Ordnungskollision oder einen gekoppelten Stapelwiderspruch nutzt.

### RR-080 — B-011: Vierlinien-Kapazitäten und abgeschlossene Reparaturen

**Stand:** unabhängig geprüfter Kandidat; D1-Erratum geliefert. Nicht an allen
84 Kontrollphasen ist der Überschuss genau eins: neun Spaltenphasen haben zwei.
Die Aussage über das Minimum eins bleibt laut beiden Rechnungen richtig.
Neue vollständige Master-Zulassung von ISC, Kontrollcode und Konsolidierung
ist mit dieser Berichtstriage nicht erfolgt.

**Neues Wissen:** Die Kapazitätsprojektion gilt nach dem gelieferten Beweis
auch für zehn nahezu achsenparallele Quadrate, also k = 7. Sie ist stärker als
ein einzelner schwächerer Zentrumstest. Der vollständige Linienbudgetansatz
impliziert sie aber bereits. Es gibt weder neue offene Eingabeboxen für eine
nutzbringende Anwendung noch einen vollständigen k = 7-Ausschluss.

**Entscheidung:** B-011-Lieferung schließen, keine neue Anwendungsrechnung.
Eine vierte Eigentümerfigur ist eine hinreichende Quelle der benötigten
Schnittlänge, nicht deren bewiesene notwendige Charakterisierung. Unbewiesene
globale Verfügbarkeitsannahmen bleiben blockiert. B-004 rev11 läuft als separate
begrenzte Konstruktionsaufgabe weiter; B28 ist bestätigt. Der Push meldet Start
und Intake, noch kein neues Konstruktionsergebnis. Keine Freigabe von Stage W.

## 4. Was für einen Optimalbeweis fehlt

1. Entweder eine universelle scharfe Ungleichung für beliebige Lagen und Winkel,
   oder eine bewiesene vollständige Einschränkung auf kontrollierbare Familien.
2. Für jede verbleibende Familie eine untere Schranke, die die exakte beste
   Konstruktion erreicht. Eine lokale Aussage um E1 deckt das Komplement nicht.
3. Exakte Behandlung des Grenzwerts, aller Kontakte und Entartungen. Endlich
   viele Tests bei U minus einer positiven Zahl ergeben keinen Beweis bei U.
4. Erst darauf aufbauend die vollständige englische LaTeX-Fassung und die
   geforderte Lean-Formalisierung.

Wir haben damit echte Teilbeweise und bessere Kenntnisse über unzureichende
Modelle. Wir haben noch keinen nachgewiesenen vollständigen Weg, der durch
bloßes Fortsetzen der Rechnungen sicher beim Optimum endet. Weder die Zahl der
Sätze noch die Zahl geschlossener Knoten ist ein Fertigstellungsprozentsatz.

## 5. Konsequenz für weitere Arbeit

Die erledigten A32-Forschungsrunden und B-011 werden nicht erneut gestartet.
Master-Zulassung und Prüfung der tatsächlichen neuen Reichweite bleiben eigene
Aufgaben. Unveränderte ältere Integrationspflichten werden weder gelöscht noch
als erledigt markiert. Eine neue große Produktion benötigt vorab:

- einen genau bezeichneten bisher offenen Bereich;
- eine nachweisbar zusätzliche geometrische Bedingung samt gültigen Voraussetzungen;
- einen begrenzten Test, der ihren Nutzen gegenüber dem bestehenden Modell prüft;
- eine Entscheidung zum Fortsetzen oder Stoppen mit festem Ressourcenbudget.

Die unabhängige Suche nach besseren echten Packungen bleibt erhalten. Ein
Fehlschlag dieser Suche schließt keine Packung aus. Fortschritt zum OPT wird
künftig weiter an verbesserter globaler Schranke, neu geschlossener vollständiger
Restklasse oder einer bewiesenen globalen Strukturbrücke gemessen; Hilfssätze,
Absicherung und Methodengrenzen werden getrennt ausgewiesen.
