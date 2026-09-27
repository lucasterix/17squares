# Unabhängiges mathematisches Audit des 17-Quadrate-Projekts

Stand: 27. September 2026. Auditor: unabhängiger Astra-Unterauftrag im aktuellen Audit. Die Originalprojekte wurden ausschließlich gelesen. Neue Rechnungen und Kopien liegen in `../experiments/math-audit/`. Dieses Audit ist eine mathematische Prüfung ausgewählter tragender Argumente mit gezielten frischen exakten Nachrechnungen, kein vollständiger Replay sämtlicher vorhandener Millionenblatt-Zertifikate.

## 1. Urteil

**Die Ausgangsaufgabe ist nicht gelöst. Es gibt erhebliche echte mathematische Substanz, insbesondere die exakte E1-Konstruktion und mittlerweile eine quantitative lokale bzw. semilokale Optimalität. Der fehlende Schritt ist ein universeller Ausschluss des übrigen Konfigurationsraums oder eine entsprechende Klassifikation aller möglichen globalen Minimierer.** Keine der gelesenen Dateien beweist diesen Schritt.

Die stärkste von mir in diesem Teil-Audit anhand der geerbten Dateien geprüfte universelle Schranke ist Kleddamags **s₁₇ > 4,640020**, mit der eigenständigen Solo-Nachrechnung S8. Ich habe die analytische Beweiskette gelesen, den globalen Datensatz und die Orientierungsabdeckung frisch geprüft, den bindenden Intervall-Sweep frisch ausgeführt und die vorhandenen vollständigen 2048 Intervallresultate abgeglichen. Ich habe nicht alle 2048 Sweeps erneut gerechnet. Das Master-Repo hat seinerseits nur **s₁₇ > 4,6198** zugelassen; es ist gegenüber dem Solo-Stand überholt.

**Aktualisierung durch den Hauptauditor:** Während dieses Audits wurde eine neu veröffentlichte Kleddamag-Schranke **s₁₇ > 4,66001 = 466001/100000** gemeldet. Der Hauptauditor prüft diese separat. Sie ist in diesem Bericht als *neue, separat zu prüfende Front* geführt, nicht als von diesem Unteraudit vollständig nachgerechnetes Ergebnis. Damit beträgt die geerbte geprüfte Lücke zu E1 etwa 0,03551009; nach Annahme der neuen Schranke noch etwa 0,01552009. Auch diese neue Zahl würde die exakte Bestimmung nicht leisten.

Die im alten Solo-Gesamtbericht vergebenen Erfolgswahrscheinlichkeiten sind subjektive Einschätzungen. Sie sind weder mathematische Resultate noch belastbare statistische Prognosen. Ich übernehme sie nicht.

## 2. Was die Ausgangsfrage tatsächlich verlangt

Quelle: [PROBLEM.tex](/Users/lucas/Documents/ChatGPT/maths/PROBLEM.tex).

Die Quadrate dürfen unabhängig beliebig gedreht werden. Verboten ist nur die Überschneidung ihrer **Inneren**; Randkontakt ist erlaubt. Gesucht sind gemeinsam:

1. ein exakt definiertes L*, einschließlich einer echten Packung bei L*;
2. die universelle Aussage, dass jede zulässige Packung L ≥ L* erfüllt;
3. die Entscheidung der separaten Vermutung L* = L_Bidwell;
4. die Formalisierung beider Seiten in Lean ohne unbewiesene problemspezifische Annahmen.

Eine echte Packung unter Bidwell würde die Vermutung widerlegen, aber noch nicht das Optimum bestimmen. Eine exakte lokale Optimalität von E1 erfüllt Punkt 2 nicht. Ein Satz für einen Kontakt-/Trenntyp, ein Winkelmuster oder ein endliches Beckenverzeichnis erfüllt Punkt 2 ebenfalls erst mit einer bewiesenen Vollständigkeitsreduktion.

## 3. Ergebnislandkarte mit sauberer Reichweite

| Gegenstand | Mathematischer Inhalt | Bewertung dieses Audits |
|---|---|---|
| Algebraische E1-Konstruktion | Echte Packung bei U = 4,675530093604550951634…; U algebraisch vom Grad 18 | Substanziell und frisch exakt bestätigt |
| Master EXT46198 | Universell s₁₇ > 23099/5000 = 4,6198 | Gültige übernommene globale Schranke; in diesem Audit analytische Aufnahme gelesen, kein vollständiger neuer Sweep |
| Solo S8 / Kleddamag v1.1.0 | Universell s₁₇ > 232001/50000 = 4,640020 | Analytische Kette geprüft; statische Geometrie und bindender Sweep frisch bestätigt; vorhandenes vollständiges Ledger abgeglichen |
| Neue externe Front 4,66001 | Universelle Untergrenze nach neuer Veröffentlichung | Separates Audit beim Hauptagenten; hier nicht als frisch vollständig geprüft ausgeben |
| LOCAL-E1 | In verankerter 13-Kernquadrate-Distanz δ ≤ 0,01 ist E1 lokal optimal und der Kern isoliert; quantitative Seitenzunahme | Beweiskette nachvollziehbar; zentrale exakte Bootstrap-Zertifikate frisch bestätigt; große SLOT-Zertifikate hier nicht vollständig neu gespielt |
| SEMI-E1 | Dasselbe bis δ ≤ 0,034 durch Typreduktion, SLOT/STRUT/SLIDE und lokale Bäume | Wesentliche Erweiterung; analytische Zusammensetzung gelesen und mit unabhängiger Review abgeglichen; nicht alle Bäume frisch wiederholt |
| Offener E1-Worttyp / le5a | Winkelabhängige Typausschlüsse bzw. Lokalisierung der Zentren aus bestimmten Winkelfenstern und 19 forcing cells | Echte lokale/typgebundene Zusatzinformation; keine universelle Typ-Erzwingung |
| FOUR-TILT | Bei L ≤ V = 11689/2500 mindestens vier unsigned tilts > 8727/100000 rad > 5° | Exakte geerbte Intervall-Ledger beider Wege vollständig abgeglichen; Zählreduktion direkt geprüft |
| Ketten-/Baum-Lemmas | Gültige notwendige Ungleichungen, teils scharf an E1 und anderen Becken | Hilfsmittel; Schärfe bei bekannten Becken liefert keine universelle Vollständigkeit |
| Kataloge / Suchläufe / KKT-Scouts | Gefundene Becken, numerische Hindernisse, Laufzeitschätzungen | Explorativ; keine Ausschlüsse unbesuchter Konfigurationen |
| Lean Square17 | 4,46 ≤ s₁₇ ≤ 4,67554 im korrekten freien Geometriemodell | Echter formaler Teilstand; weder exaktes algebraisches U noch Optimalität formalisiert |
| SOLUTION.tex | Exakte Konstruktion, ältere Untergrenze 4,5625, erste Ordnung und Strukturteilsätze | Historischer Zwischenbericht; ausdrücklich kein Optimalitätsbeweis |

## 4. Die Konstruktion ist keine bloße Dezimalbehauptung

[SOLUTION.tex](/Users/lucas/Documents/ChatGPT/maths/SOLUTION.tex:213) definiert

P_t(t) = t¹⁸ + 8t¹⁷ + 26t¹⁶ + 44t¹⁵ + 92t¹⁴ + 236t¹³ + 268t¹² + 60t¹¹ + 190t¹⁰ − 116t⁹ − 360t⁸ − 380t⁷ − 20t⁶ + 132t⁵ + 68t⁴ + 20t³ − 7t² − 4t − 2.

Die Zielwurzel t₀ liegt eindeutig in [3/8, 1/2], und

U = (t₀ + 1)(t₀ + 5)/(1 + 2t₀ − t₀²).

Alle Zentren und orthonormalen Rahmen liegen im Zahlkörper Q[t]/(P_t), mit festgelegter reeller Einbettung t ↦ t₀. Ein zweiter Halbwinkel w ist als konkretes Polynom in t gegeben. Das ist eine genaue algebraische Spezifikation, keine aus einem Dezimalwert abgeleitete Benennung.

Meine frische eigene Rechnung `audit_arithmetic.py` bestätigt:

- P_t irreduzibel von Grad 18, genau vier reelle Wurzeln, genau eine in [3/8,1/2];
- das in den Daten angegebene P_L irreduzibel von Grad 18, genau eine Wurzel in [4,6755,4,6756];
- P_L((t+1)(t+5)/(1+2t−t²)) = 0 modulo P_t nach Beseitigen des Nenners.

Zusätzlich wurde der kopierte A3-Prüfer `e1check.mjs` frisch ausgeführt, einschließlich exakter Feldarithmetik, rationaler Wurzelisolierung und Vorzeichenprüfung. Ergebnis: **558 Prüfungen, 0 Fehler, Exit 0**. Insbesondere prüft er alle 136 Quadratpaare mit einer tatsächlich vorhandenen Trennlinie, sämtliche Vertices gegen die Wände, die Einheitsrahmen, die algebraischen Identitäten und Negativkontrollen.

Er findet 22 echte Kontaktpaare, aber 30 Paare mit einer auf einer Stützlinie liegenden Ecke. Diese Zahlen sind verschieden: Eine Ecke kann auf der Verlängerung einer Kante liegen, ohne die endliche Kante zu berühren. Alte Gleichsetzungen dieser Zählungen wären sachlich falsch. Der Prüfer unterscheidet sie ausdrücklich. Vier kerninterne Paare mit engen Linien, aber ohne Kontakt werden korrekt nicht zu den 15 Kernkontaktpaaren gezählt.

Das ist eine valide obere Schranke s₁₇ ≤ U. Es folgt daraus keine untere Schranke.

## 5. Was die universellen Ladungsbeweise wirklich beweisen

### 5.1 Masterstand 4,6198

Quelle: [collective-charge-20260925/REPORT.md](/Users/lucas/Documents/ChatGPT/maths/17squares/research/master/collective-charge-20260925/REPORT.md).

Das Master-Repo dokumentiert einen vollständigen exact sweep über 7853 verschiedene Zeilen, Mindestladung 1.000.020.517, Gesamtbudget 16.998.427.356 und Überschuss 1.921.433. Die Zahl ist mit 17Γ − M konsistent. Die Aufnahme nennt getrennt die gemeinsame Gewichtedatei, geometrische Interpretation, unabhängige Arithmetik und Quellenattribution. Das ist gut: Zwei Programme mit denselben falschen Hypothesen wären noch kein analytischer Beweis.

Der eigene quantitative Zuwachs gegenüber 461300/99853 ist klein. Daraus folgt weder, dass das gesamte Projekt mathematisch wertlos ist, noch dass die allgemeine Ladungsmethode ausgeschöpft sei.

### 5.2 Solo S8: geerbte universelle Schranke 4,640020

Quelle: [S8/RESULT.md](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S8/s8-kleddamag/RESULT.md), insbesondere W1–W8; Code `src/cert_a.py`, `src/engine_a.py`, `src/pathb.py`.

Die analytische Kette ist nach meiner Prüfung korrekt:

1. Angenommene Packung bei T = 232001/50000 nach [0,4613/1000]² skalieren; Elternquadrate haben Seite A = 32950/33143.
2. Jede Orientierung bekommt einen **streng im offenen Elternquadrat** liegenden geschlossenen Kern. Die Halbwinkelintervalle überdecken den gesamten fundamentalen Winkelbereich; D4-Invarianz der Ladung erlaubt den Sektor [0,π/4].
3. Die Kerne sind als Teilmengen disjunkter Elterninneren **paarweise disjunkt einschließlich ihrer Ränder**. Deshalb wird jede Site höchstens einmal belegt. Das ist der entscheidende Umgang mit den zulässigen Randberührungen der ursprünglichen Quadrate.
4. Gewichtete Schwellenregeln besitzen das Budget floor(Σ Koeffizienten / Schwelle); Regeln mit paarweise schneidenden Gewinner-Teilmengen können höchstens einmal ausgelöst werden. Nichtnegative Gewichte liefern das gemeinsame Budget M.
5. Ein vollständiger geometrischer Sweep liefert eine Mindestladung Γ pro Kern über alle zulässigen Zentren und alle Winkelintervalle. Wegen Monotonie der Regeln haben Grenzen der Arrangementzellen keine kleinere Ladung als geeignete benachbarte offene Zellen; die Behandlung bloß generischer Zentren lässt also keine Grenzpackung aus.
6. 17Γ > M schließt die Packung aus. Die Konfigurationsmenge für beschränkte L ist kompakt, und die Zulässigkeitsbedingungen sind geschlossen (beispielsweise als endliche SAT-Disjunktion), daher ist das Infimum angenommen. Ausschluss bei T liefert deshalb das strikte s₁₇ > T.

Frische Checks dieses Audits:

- S8-Verifikator in eine eigene Ausgabekopie übernommen; keine Ausführung mit Schreibzugriff auf den Originalordner.
- Budget, Gewinner-Schnittbedingungen, D4, gesamte Intervallkette und strikte Kerngeometrie für alle 2048 Einträge neu geprüft.
- Bindendes Intervall 1207 vollständig neu gesweept: Γ = **998.727.933**, Exit 0.
- M = **16.978.369.232**, daher 17Γ − M = **5629**.
- Alle 2048 vorhandenen Primärzeilen sind genau einmal vorhanden; deren Minima und Zellzahlen stimmen mit den gespeicherten Autorenbelegen überein.

Beweisstatus differenziert: S8 enthält einen vollständigen eigenen Rechenweg A sowie einen zweiten eigenen Weg B für 64 ausgewählte Intervalle einschließlich der 16 kleinsten. Das ist eine vollständige unabhängige Erstimplementierung plus Teilabgleich einer zweiten; es sind **nicht zwei vollständig neu ausgeführte unabhängige 2048-Intervall-Replays**. Der S8-Text benennt diese Grenze selbst. Mein heutiger Replay ist wiederum statisch vollständig, arithmetisch ein gezielter Sweep; ich beanspruche keinen heutigen Vollsweep.

Die neuen stärkeren Ladungsregeln widerlegen die ältere pauschale Diagnose „Counting ist bei 4,62 gesättigt“. Ein Gegenzeugnis für feste Gewichte oder eine feste Menge zulässiger Regeln beschränkt nur diesen Designraum. Die geerbten Texte korrigieren das später auch selbst. Reine Punktgewichte, 2-aus-3-Regeln und allgemeine gewichtete Gewinnerfamilien sind unterschiedliche Beweisklassen.

## 6. LOCAL-E1: die zentrale echte lokale Leistung

Hauptquelle: [local_e1_v2.tex](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S3/s3-tex/local_e1_v2.tex:130). Ergänzend Phase1/A/a1b, a2, a3, a4b und a5.

### 6.1 Exakte Reichweite des Distanzbegriffs

Der Kern ist C = {0,1,3,5,6,7,8,10,11,12,14,15,16}. Verglichen werden nur diese 13 Quadrate, nicht alle 17. Die vier übrigen Quadrate 2,4,9,13 enthalten Slider-/Rattlerfreiheiten.

δ(P) ist das Minimum über eine **gemeinsame** D4-Symmetrie des Behälters und alle injektiven Kernlabelings der maximalen Abweichung in x, y und Winkel. Positionen werden in Längeneinheiten, Winkel in Radiant gemessen; Winkel werden modulo π/2 repräsentiert. Der Behälter wird nicht auf U reskaliert. Es handelt sich somit um eine verankerte Distanz in einem gemischten Koordinatennormraum, nicht um eine Hausdorffdistanz der vollständigen Packung.

„Isoliert“ bedeutet: Der 13-Quadrate-Kern ist bei L=U in der genannten Umgebung exakt fest. Die ganze Packung bleibt eine Familie, weil die übrigen vier Quadrate beweglich sind. Das wird im Manuskript durch die Definition der Gleichheitsfamilie ausdrücklich korrekt abgefangen. Die nur numerisch beschriebene vollständige Slider-/Rattlermenge wird für den Hauptsatz nicht benötigt.

### 6.2 Beweisreduktion, die wirklich geleistet wird

Die 13 Kernquadrate geben 39 reelle Variablen. Die Beweiskette lautet:

- SAT-Vollständigkeit und quantitative Abstände schließen in der lokalen Box nichtpassende Trennrichtungen aus.
- Die verbleibenden Trennmöglichkeiten werden in **128 rohen Zweigen** aufgeführt; 32 Klassen besitzen gleiche Gradienten erster Ordnung.
- SLOT-CONFINEMENT lokalisiert und benennt die vier Restquadrate. Dies ist wesentlich: Die 13er-Reduktion darf nicht einfach vier Quadrate weglassen und gleichzeitig ihre mechanischen Folgen voraussetzen.
- Zwei geometrische STRUT-Sätze und ein **Mittelpunkts-SHELF-Satz** ersetzen drei Restquadrate durch korrekte notwendige Kernungleichungen. Die ältere Version mit einzelnen Shelf-Vertices wurde verworfen und durch B′ ersetzt.
- Exakte positive Linearkombinationen, Intervall-Hesseabschätzungen und monotone Bootstrap-Iterationen beweisen, dass jeder nichttriviale mögliche Kernvektor eine positive Seitenzunahme braucht.

Ich habe den Bootstrap-Satz einschließlich der zweiseitigen Variante und den Schluss zu echten Packungen gelesen. Die Schlussrichtung ist korrekt: Aus einer angenommenen zulässigen Bewegung z mit δ = ||z||∞ und L−U ≤ εδ werden komponentenweise streng kleinere Grenzen |z_j| ≤ β_jδ, max β_j < 1, abgeleitet. Der Widerspruch betrifft jeden Punkt der Box, nicht lediglich ihre Eckpunkte. Die Multiplikatoren sind nichtnegativ; Gradientenfehler und Taylorreste werden in der sicheren Richtung abgeschätzt.

Die Zusammenfassung nach 32 Klassen setzt nicht gleiche zweite Ableitungen voraus: Die Hesseabschätzungen müssen über alle 128 Mitglieder der Klasse maximiert werden. Der betrachtete A3-Replay prüft gerade die Klassenbindung und verwendet solche Maxima.

### 6.3 Frische lokale Checks

| Rechnung in eigener Kopie | Ergebnis |
|---|---|
| `e1check.mjs` | 558 Checks, 0 Fehler, Exit 0 |
| `bootreplay.mjs bootstrap_eps0_1_d1_100.json` | 32/32 Klassen erfolgreich, 130 Checks, 0 Fehler; größtes β ≈ 2,93·10⁻¹⁰ |
| `bootreplay.mjs bootstrap_2s_eps6741_1000000_d1_125.json` | 32/32 Klassen erfolgreich, 130 Checks, 0 Fehler; größtes β ≈ 0,6748524274 |
| derselbe feste-Seite-Replay ohne `strut:8:3:16:1` | 0/32 Klassen erfolgreich, Exit 1 wie verlangt |

Daraus bestätigt sich der arithmetische Kern folgender geerbter Aussagen:

- δ ≤ 1/100 und L ≤ U erzwingt δ = 0;
- 0 < δ ≤ 1/125 erzwingt L−U > 0,006741 δ;
- das Manuskript besitzt zusätzlich den Satz L−U > 0,006 δ bis 1/100.

Die Zahl 0,006741 ist eine rationale zertifizierte Konstante knapp unter c/2. Sie darf nicht ohne Weiteres durch die exakte, etwas größere Zahl c/2 ersetzt werden. Das korrigierte Manuskript macht diesen Unterschied.

Die großen SLOT-Blattdateien habe ich heute nicht vollständig neu abgespielt. Ihre geerbten Mehrfachprüfungen sowie A5s analytische Kontrolle sind Evidenz; mein heutiger Bericht ist nicht deren vollständiger Ersatz. Ich fand in der gelesenen Hauptschlusskette keinen load-bearing Fehler.

## 7. SEMI-E1 und neue Winkel-Lokalisierung: Fortschritt mit einer klaren Grenze

Quelle: [semi_e1.tex](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/S1/s13-semi/tex/semi_e1.tex), [rv-semi-e1/RESULT.md](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/R/rv-semi-e1/RESULT.md).

SEMI-E1 erweitert den zertifizierten Kernradius zunächst auf 3/100, dann 17/500 = **0,034**. Vier Winkel werden verzweigt; die restlichen 35 Kernkoordinaten werden über notwendige Ungleichungen und Bootstrap eingegrenzt. Neue Alternativzweige, STRUT-4 und SLIDE-4 sind nötig, weil die einfache alte Trennrichtungsreduktion über ihre ursprüngliche Box hinaus nicht unverändert gilt.

Der unabhängige Review prüft ausdrücklich die Abhängigkeiten, 61 Checker-Reruns, geschlossene Überdeckung der Knotenboxen, das strenge innere Übergabekriterium und die Datentransfers bei 0,034. Er meldet keinen schweren analytischen Fehler. Er korrigiert aber zurecht die Formulierung „drei unabhängige Prüfer“: Ein Weg teilt Chart-/Zahlkörpercode mit dem Produzenten; verschiedene Sprachen sind nicht automatisch unabhängige mathematische Spezifikationen. Enge numerische Zertifikatsmargen sind kein Fehler, solange die tatsächlich verwendeten Hüllen bewiesen sind. Sie verbieten jedoch unkontrollierte Erweiterungen der Hüllen oder Fenster.

**Der Satz bleibt lokal in Positionen und Winkeln.** δ ≤ 0,034 entspricht einem Kernpositionsfenster ±0,034 pro Koordinate und Winkelabweichungen ±0,034 rad, also ungefähr 1,95°. Er sagt nichts über eine Packung mit passenden Winkeln, aber anders angeordneten Zentren.

Die neuere [le5a_localisation.tex](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/E/le5a-e1-angular/tex/le5a_localisation.tex) versucht genau diesen Engpass auf einem E1-Typ zu verkleinern. Ich habe ihren Festdual-Lokalisierungssatz und Bootstrap gelesen. Die Rechnung benutzt gültige notwendige lineare Zeilen, feste nichtnegative Dualgewichte, sichere Winkelableitungen und schrittweise Zentrenhüllen. Der Hauptauditor spielt die neueste Produktion separat nach.

Die mathematisch entscheidende Hypothese steht in Definition 1.1: **16 unterscheidbare Quadrate, die 19 offenen forcing cells des E1-Wortes erfüllen**, zusätzlich Hub-/Taschenwinkel und die Fenster für fünf relative Blockwinkel und neun Rahmendrehungen. Unter dieser Hypothese müssen die Zentren vorher nicht nahe E1 liegen: Ihre Lokalisierung ist eine echte neue Folgerung. Aber die 19 Zellen werden hier nicht aus beliebiger Zulässigkeit erzwungen.

Deshalb ist „E1-ähnliche Winkel implizieren SEMI-E1“ ohne die Wort-/Zellenhypothese nicht bewiesen. Auch der Hinweis, ein absolutes ε-Winkelfenster liege im relativen 2ε-Fenster, ersetzt die Zellenhypothese nicht. Die explizite Korollarformulierung behält diese Bedingung korrekt bei. Bei Weiterverwendung muss sie erhalten bleiben.

Offene Zellen verdienen besondere Aufmerksamkeit: Kontaktdegenerationen können auf deren Rand liegen. Ein geschlossener Winkelbaum deckt nicht automatisch fehlende Randlagen der räumlichen forcing cells. Das laufende Atlas-Audit `E/le4-atlas-exact/STATE.md` findet tatsächlich viele Varianten mit degenerierenden Zellen. Das ist ein konkreter Hinweis auf eine notwendige Randbehandlung, kein bloß abstraktes Bedenken. Eine solche Variante kann durch einen anderen Satz gedeckt sein; diese alternative Deckung muss aber explizit gezeigt werden.

## 8. Strukturteilsätze und Ketten: gültig bedeutet nicht global stark

### 8.1 FOUR-TILT ist ein echter Fernbereichssatz

Quelle: [g2-sixtilt-charge/RESULT.md](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase2/G/g2-sixtilt-charge/RESULT.md).

Die Zählreduktion ist elementar korrekt: Wenn bei einer behaupteten Packung mindestens 14 Quadrate kleine unsigned tilt ≤ α haben, liefert deren Ladung mindestens 14Γ_s + 3Γ_a. Ist dieser Wert größer als M, gibt es eine solche Packung nicht. Γ_s ≥ Γ_a ist dabei wesentlich und hier erfüllt.

Ich habe die gespeicherten Minima beider vollständigen 2048-Intervall-Wege zeilenweise verglichen und die konservative Halbwinkelabdeckung selbst neu gebildet. Für α = 8727/100000 rad ergeben sich 216 bedingte Intervalle,

Γ_s = 60.305.960.904, Γ_a = 52.094.525.520, M = 999.999.999.424,

14Γ_s + 3Γ_a − M = **567.029.792 > 0**.

Damit ist in diesem Scope mindestens viermal tilt > 5° ein echter Satz; die alte Masterklasse k=3 ist durch den Solo-Nachfolger geschlossen. **E1 hat sieben große Neigungen.** Daher schließt dieser Satz E1s relevante Winkelklasse nicht, und er beweist nicht die erhoffte allgemeine Sechs-Neigungen-Struktur.

### 8.2 Das Kettenlemma ist korrekt, seine Leistungsgrenze liegt in der Typ-Erzwingung

Quelle: [chain_lemma.tex](/Users/lucas/Documents/ChatGPT/maths/17squares-solo/phase1/B/b1-chain-lemma/chain_lemma.tex:242).

Die Potenziale a,b,p und ihre Gegenstücke sind induktiv korrekte untere Schranken an Zentrenprojektionen. Zulässige Ordnungslinks werden addiert, positive Richtungen kombiniert; am Ende folgt chain(P) ≤ L. Den Induktionsbeweis habe ich direkt geprüft.

Bemerkenswert und im Manuskript ehrlich benannt: Der Beweis nutzt **keine globale Nichtüberlappung**, sondern nur Behältereinschluss und die im Zertifikat verwendeten Ordnungsrelationen. Nichtüberlappung wird erst gebraucht, um aus einer beliebigen Packung hinreichend starke Relationen zu erzwingen. Ein Tool, das die Relationen aus bereits bekannten Zentren ausliest, kann deshalb an gefundenen Packungen brillant sein und als globaler Knotentest trotzdem nichts schließen.

Die E1/Burns-Kettenidentität ist nützlich für das Endspiel. Sie gibt ohne Winkel-/Taschenbeschränkung keine Untergrenze U. Ein scharfes Kettenzertifikat an jedem gefundenen Becken beweist insbesondere nicht, dass unbekannte Becken dieselbe Gestalt besitzen oder überhaupt ein solches Zertifikat haben.

Die Taschen-/Burns-/M2-/L3-/Cantrell-Sätze sind als **Wortsätze** zu lesen. „Offener Typ“ heißt eine Umgebung eines vorgegebenen geometrischen Trenntyps, nicht „beliebige Packung mit freien Drehungen“. Das ist keine versteckte Annahme in den sauber ausgeschriebenen Sätzen; versteckt würde sie erst beim Zusammenfassen zu einer universellen Behauptung.

### 8.3 Repräsentatives Masterlemma: gemeinsame Winkel statt Paarrelaxation

In [SHARED_ANGLE.tex](/Users/lucas/Documents/ChatGPT/maths/17squares/research/master/shared-angle-20260924/SHARED_ANGLE.tex:85) wird aus h_A(n_i) ≤ g_i und einer gemeinsamen kleinen Drehung α die notwendige Bedingung

2 Σ λ_i g_i ≥ W(1−ε²/2) − |B|ε

hergeleitet. Die Herleitung über eine feste Ecke und gemeinsame sin α ist korrekt; die Eliminierung der einen Sinusvariablen ist ein exakter Intervallschnitt. Der wesentliche Quantorenunterschied ist

∀ Paar ∃ passende Winkel für dieses Paar

gegenüber

∃ ein Winkel je Quadrat ∀ Paare gemeinsame Nichtüberlappung.

Das erste ist schwächer. Der 17-Quadrate-Relaxationszeuge dort ist deshalb **keine echte Packung**. Der Satz identifiziert eine reale Schwäche der paarweisen Relaxation; er löst nicht die globale Packungsaufgabe. Diese exemplarische Unterscheidung ist auch für die neueren Solverprogramme zentral.

## 9. Die universelle Lücke als präzise mathematische Aufgabe

Es reicht nicht, weitere bekannte Konkurrenztypen auszuschließen. Benötigt wird beispielsweise die folgende Aussage für eine fest spezifizierte endliche oder anderweitig vollständig behandelte Typfamilie T₁,…,T_m:

> Jede zulässige 17-Quadrate-Packung P mit L < U liegt entweder in δ(P) ≤ 17/500 oder – nach gemeinsamer D4-Symmetrie und zulässigem Relabeling – in einem T_j, für das L ≥ U bereits bewiesen ist.

Äquivalent kann man eine sichere Überdeckung aller noch möglichen Variablenboxen bei L < U liefern; jeder Knoten muss entweder eine gültige Ausschlussbegründung besitzen oder an einen bewiesenen lokalen Satz übergeben werden. Keine von mir gelesene Datei liefert eine solche lückenlose Überdeckung des Restbereichs. Eine kleine Untergrenze macht den Restbereich dünner in L, aber nicht automatisch einfach in den 51 Posevariablen.

**Eine schwächere ausreichende Alternative:** Weil das Optimum angenommen wird, genügt eine vollständige Strukturklassifikation aller möglichen *globalen Minimierer* mit L < U. Man muss nicht jede nichtoptimale Packung klassifizieren. Dafür müsste aber gezeigt werden, dass alle relevanten stationären/degenerierten Fälle tatsächlich erfasst sind. Numerisch gefundene KKT-Punkte liefern das nicht. Constraint-Qualification, Rattler, nichtisolierte Familien, alternative SAT-Zweige und Fritz-John-Fälle mit verschwindendem Zielfunktionsmultiplikator dürfen nicht pauschal ausgeschlossen werden.

Umgekehrt ist die Forderung „jede Packung bei U gehört zur E1-Familie“ **stärker als die gestellte Optimalität**: Es könnte mehrere nichtäquivalente globale Optima bei demselben U geben. Ein Strategieplan sollte diese Eindeutigkeitsbehauptung nicht unnötig zur Voraussetzung machen. Eine vollständige Ausschlussüberdeckung außerhalb E1 bei einem rationalen U_hi > U würde sogar eine solche stärkere geometrische Information enthalten.

Die offenen Pflichten lassen sich konkret benennen:

- Vollständigkeit des Kontakttyp-/Wortverzeichnisses, nicht nur der katalogisierten Becken;
- Verifikation räumlicher forcing cells oder volle alternative SAT-Disjunktion in jeder Restklasse;
- Randfälle der offenen Zellen und degenerierte Kontakte;
- gemeinsame Orientierungen/Positionen eines Quadrats in allen Paarbedingungen;
- Abdeckung beliebiger gemischter Winkelprofile, besonders ≥4 und insbesondere E1-nahe 7er-Großneigungsprofile;
- definierte Abbildung jeder Restbox in den exakten Scope eines Endspiels;
- geschlossene, nachprüfbare Bereichsüberdeckung einschließlich aller Schnitt- und Übergabegrenzen.

Blattzahlen, verifizierte Einzelzertifikate und exakte Atlaszugehörigkeit lösen diese Vollständigkeitspflichten nicht automatisch.

## 10. Lean und SOLUTION: beweisbar weniger als die Forschungsberichte

### 10.1 Das Modell entspricht tatsächlich der Aufgabe

[Geometry.lean](/Users/lucas/Documents/ChatGPT/maths/Square17/Geometry.lean:19) beschreibt ein Zentrum und einen beliebigen reellen Einheitsrahmen (c,s), (−s,c), ohne kleine-Winkel- oder Kontaktannahme. `Packing` verlangt vollständigen Behältereinschluss und paarweise disjunkte topologische Innere. `interior_body` verbindet die strikten lokalen Koordinaten mit dem topologischen Inneren. Das ist die richtige Geometrie.

[Scaling.lean](/Users/lucas/Documents/ChatGPT/maths/Square17/Scaling.lean:61) überführt geschlossene Treffpunktzertifikate durch Skalierung in einen Ausschluss strikt kleinerer Behälter. Ich habe die Schrittrichtung und den Umgang mit Randtreffern gelesen: Für k>1 werden Zentren bewegt, nicht die Einheitsseiten vergrößert, und anschließend liegen die zurückskalierten Treffpunkte streng im ursprünglichen Quadratinneren. Das vermeidet einen falschen direkten Schubfachschluss bei gemeinsamen Randpunkten.

### 10.2 Der konkrete formale Endsatz

[Bounds.lean](/Users/lucas/Documents/ChatGPT/maths/Square17/Bounds.lean:18) lautet sinngemäß:

(∀ L, Feasible 17 L → 223/50 ≤ L) ∧ Feasible 17 (233777/50000).

Das ist **4,46 ≤ s₁₇ ≤ 4,67554**. `Bidwell.lean` verwendet eine rational leicht aufgeweitete Konstruktion. Der Name bedeutet keinen Lean-Beweis der exakten algebraischen Zahl U. In den gelesenen Square17-Quellen fand ich keine `sorry`, `admit` oder problemspezifische `axiom`-Deklaration. Die vorhandenen historischen Axiomlogs nennen nur propext, Classical.choice, Quot.sound.

Dies ist ein guter formaler Teilstand, aber nicht die geforderte Formalisierung der exakten Konstruktion bei U, nicht die neuesten Ladungsschranken, nicht LOCAL-/SEMI-E1 und erst recht nicht die universelle Optimalität. Historische erfolgreiche Buildlogs sind keine frische heutige Kernelprüfung. Ich habe hier keinen Lake-Lauf gestartet; die lokale mathlib-Abhängigkeit war im geprüften Ort nicht vorhanden. Eine separate technische Buildprüfung kann diesen Status präzisieren.

### 10.3 SOLUTION.tex ist ein historischer Forschungsbericht

Der Abstract und die Schlusssektion sagen ausdrücklich, dass s₁₇ = U **nicht** bewiesen wird. Die dortige Untergrenze 4,5625 ist veraltet. Der positive Gleichgewichtsstress und das Fehlen einer infinitesimalen Verbesserung sind für sich genommen noch kein voller lokaler Satz; erst die späteren exakten Restabschätzungen/Bootstraps leisten diesen Schritt.

Die konditionale Methodengrenze in SOLUTION („wenn ν*(L₀) ≥ 17, dann kein entsprechendes Punktgewichtszertifikat jenseits L₀“) ist von dem nur teilweise nachgeprüften numerischen Wert bei 4,64 zu trennen. Auch diese konditionale Grenze betrifft reine Punktgewichte, nicht jede erweiterte Ladungsarchitektur. Die Datei ist deshalb weder ein aktueller Gesamtstand noch eine Lösung im Sinn des Dateinamens.

## 11. Gangbare und derzeit blockierte Wege

| Weg | Was für einen echten nächsten Fortschritt nötig ist | Urteil |
|---|---|---|
| Neue universelle Ladungsschranken | Vollständig zugelassene neue Gewichte/Regeln und universeller exakter Sweep | Gangbar für bessere Untergrenzen; die neue Front zeigt, dass frühere allgemeine Sättigungsdiagnosen zu stark waren. Ein Erreichen von U folgt daraus nicht. |
| Lokale/semilokale Theorie | Endspiel-Lücken schließen, Typdaten und Ränder vollständig binden, formale oder portable Prüfkette | Gangbar; bereits der stärkste eigene mathematische Ertrag. Radiusvergrößerung allein ist noch keine globale Strategie. |
| E1-Winkel → räumliche Lokalisierung | Gegenwärtige 19 forcing cells entweder universell erzwingen oder mit vollständigen Alternativen ersetzen | Sehr relevantes konkretes Ziel. le5a löst einen bedingten Teil, nicht die gesamte Reduktion. |
| Neuer universeller Struktur-/Klassensatz | Nachprüfbare geometrische Folgerung außerhalb des bisherigen Katalogs, mit kontrollierten Randfällen | Für einen knappen menschlichen Optimalbeweis entscheidend; derzeit offen. |
| Globaler B&B / SAT/PB mit lokalen Endspielen | Gesamtrootdomain, vollständige Trennalternativen, sichere Schnitte, messbarer Gewinn auf dem schwierigen Restbereich und vollständiger Abschluss | Prinzipiell möglich; bisherige Varianten schließen diesen Bereich nicht in demonstriert erreichbarem Umfang. |
| Endliche KKT-Aufzählung | Vollständigkeit inklusive degenerierter Fälle und globaler Auswahl, nicht nur positive Spannungen bekannter Becken | Derzeit kein ausgearbeiteter Vollbeweisweg. Ein Umbenennen des Problems in Gerüstsuche reduziert seine Schwierigkeit nicht automatisch. |
| Exakte Prüfung aller Katalogbecken | Feasibility, Typzugehörigkeit, Endspielsätze | Nützlich zur Qualitätssicherung und zum Finden von Lücken. Ohne Katalogvollständigkeit kein Optimalbeweis. |
| Unabhängige Suche nach L<U | Echter Kandidat mit anschließendem exakten SAT-/Wandzertifikat und Vergleich zur algebraischen U-Wurzel | Weiter sinnvoll, weil Bidwelloptimalität eine Vermutung bleibt. Fehlende Funde sind kein Ausschluss. |
| Lean-Abschluss | Exaktes U zuerst, dann Checker-Soundness bzw. analytische Sätze und am Ende universelle Deckung | Erstere Teilziele klar umsetzbar; Lean kann die fehlende globale mathematische Aussage nicht ersetzen. |

Die NO-GO-Befunde in GX/GLOBALPROGRAMM sind aussagekräftige Warnungen gegen das blinde Hochskalieren **der gemessenen Varianten**. Viele beruhen auf FLOAT-Schätzern und spezifischen Split-/Oracle-Regeln. Sie sind keine mathematische untere Komplexitätsschranke für alle möglichen Algorithmen und kein Beweis, dass mehr Rechenzeit oder ein neuer Schnitt niemals helfen könnte. Der neuere le6-Befund, dass der Tiefenboden teilweise aus widest-first plus Index-Tiebreak stammt, unterstreicht diese nötige Reichweitenpräzision.

Eine vernünftige nächste Projektentscheidung sollte an einer konkreten universellen Pflicht hängen: beispielsweise eine neue vollständig geschlossene Restklasse oder ein Beweis, dass sämtliche Packungen eines genau angegebenen Winkel-/Zentrumsbereichs in bereits zertifizierte Wörter fallen. Viele weitere lokale Zertifikate ohne diesen Bezug können valide sein und trotzdem den Engpass nicht bewegen.

## 12. Reproduktions- und Evidenzliste dieses Audits

Alle frischen Dateien: [experiments/math-audit](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/experiments/math-audit).

- `audit_arithmetic.py`, `audit_arithmetic.json`, `audit_arithmetic.log`: eigene exakte Polynomanalyse; vollständiger vorhandener S8-Ledgerabgleich; vollständiger FOUR-TILT-A/B-Ledgerabgleich und eigene Zählung des bedingten Winkelbereichs.
- `local-replay/e1check.log`, `local-replay/out/e1check.json`: frischer exakter E1-Replay.
- `local-replay/bootstrap_fixed.log`: frischer Bootstrap bei δ=1/100.
- `local-replay/bootstrap_growth.log`: frischer zweiseitiger Seitenzuwachs bei δ=1/125.
- `local-replay/bootstrap_negative.log`: absichtliche Entfernung der STRUT4-Zeile, erwartete Ablehnung.
- `s8-replay/binding_replay.log`: frische statische Zulassung aller 2048 Intervalle und neuer vollständiger Sweep von Intervall1207.
- `AUDIT_MANIFEST.json`: Fingerabdrücke der verwendeten Originale, übernommenen Prüfcodes und eigenen Ergebnisse.

Grenzen des Audits: Kein neuer vollständiger Replay der großen SLOT-/SEMI-/Wort-Bäume; kein heutiger Lean-Kernelbuild; keine durch diesen Unterauftrag eigenständig geprüfte Veröffentlichung der neuen 4,66001-Front. Diese Grenzen ändern nicht die zentrale logische Diagnose: **Der geerbte Bestand besitzt Konstruktion und echte lokale Beweise, aber keinen nachgewiesenen universellen Übergang vom gesamten Problemraum in diese Endspiele.**

## 13. Nachprüfung des neuen allgemeinen Kernreserve-Hilfslemmas

Auf zusätzlichen Auftrag des Hauptauditors wurde [STRICT_CORE_SCOPE_LEMMA.md](/Users/lucas/Documents/ChatGPT/maths/17squares-astra-20260927/research/STRICT_CORE_SCOPE_LEMMA.md) adversarial gelesen. **Urteil: angenommen in der ausdrücklich angegebenen Reichweite; kein tragender Fehler gefunden.** Es handelt sich um eine elementare Stabilitätsaussage über eine feste Kernrelaxation, nicht um eine neue Packungsschranke.

Die zusätzliche Annahme σ = U − max_i w_i > 0 ist notwendig: Ein einzelnes Einheitsquadrat bei U=1 widerlegt die Version mit bloßer positiver Kernreserve. Unter σ>0 ist das Koordinaten-Clamping in [h_i+δ/2,U−h_i−δ/2] wohldefiniert. Vor der abschließenden gemeinsamen Translation bewegt sich jeder Mittelpunkt euklidisch höchstens δ/√2. Für δ<√2 min_i η_i bleiben die verschobenen Kerne daher in den disjunkten **alten Elterninneren**. Anschließende gemeinsame Translation ändert ihre Disjunktheit nicht. Die endgültige Verschiebung gegenüber dem Original kann größer sein; der Text verwechselt diese beiden Bewegungen nicht.

Auch die alternative Paarreserve ist richtig: Um jeden Punkt von K_i liegt eine η_i-Kreisscheibe im Elternkörper. Solche Kreisscheiben verschiedener Eltern können keine überlappenden Inneren besitzen; daher beträgt der alte Kernabstand mindestens η_i+η_j. Die relativen Clampingbewegungen betragen höchstens √2δ. Das ergibt die angegebene hinreichende Schranke.

Der Relaxationsschluss ist sauber: Wenn eine Relaxation lediglich individuelle Eltern-Containment-Zulässigkeit und Disjunktheit der festen Kerne verlangt, ist ihre explizit konstruierte Lösung bei nahen kleineren L durch keine gültige Folgerung derselben Bedingungen ausschließbar. Zusätzliche volle Eltern-Nichtüberlappung, variable/adaptive Kerne oder Reserven, die am Grenzwert gegen null gehen, liegen außerhalb des Schlusses. Besonders richtig ist der Hinweis, dass eine Reserve bei dem Zertifikatsziel 4,66001 nicht ohne erneute Prüfung als Reserve derselben Kerne bei U verwendet werden darf.


## Abschlussnachtrag des Hauptauditors – 27.09.2026, 18:19 Berlin

Die separat laufende neue 4,66001-Prüfung ist jetzt vollständig abgeschlossen: beide Implementierungen decken alle 2168 Intervalle ab und stimmen bei jedem Minimum und jeder Zellzahl überein. Budget 17000402008, Mindestladung 1000026844, Überschuss 54340. Acht Negativkontrollen und das zusätzliche Analytikaudit sind ebenfalls bestanden. Maßgeblich ist `experiments/kleddamag-466001-full/theorem.json` im Astra-Arbeitsordner. Die frühere Pending-Formulierung dieses datierten Teilberichts ist damit für den integrierten Gesamtstand überholt. Urheberschaft Kleddamag; keine neue Lean-Formalisierung oder menschliche Peer Review.
