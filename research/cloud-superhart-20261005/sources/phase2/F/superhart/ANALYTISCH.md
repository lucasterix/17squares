# Analytisch geometrische Fortsetzung

Auftrag vom 03.10.2026: ohne Server und ohne Rückfragen bis zu einer bewiesenen Lösung weiterarbeiten. Schreiben ausschließlich in `F/superhart/`; Quellen, Lean und Endspiel-Spuren nur lesen. Die erste Rechenbilanz ist mit allen 422 Übergabedateien unverändert unter `history/computational_20261003/` archiviert. Sie bleibt ein negatives G1-Ergebnis, kein Gesamtbeweis.

## 1. Auswertung der Endspiel-Beweise

Gelesene Primärquellen:

- `phase2/S1/s13-semi/tex/semi_e1.tex`, insbesondere Typvollständigkeit, Reduktion und Knotenlemma (§§2–3).
- `phase2/F2/sb2-cert/tex/semi_burns.tex`: Pocket-Karte, Satz für beliebige Unterpackungen mit mindestens acht Quadraten und Kartenüberdeckung.
- `phase2/F2/sb3-handover/deliver/SEMI_BURNS_FUER_CLOUD.md`: tatsächliche Reichweite, D4-Aufzählung, Komplementproblem und unabhängige Prüfer.
- `F/lean_prep/SCHNITTSTELLE_ENDSPIEL.md`: chirale Klassen und Skalierung. Ihre Aussagen werden als Kontext gelesen, nicht als Nutzerfreigaben behandelt.

**BEWIESEN in den gelesenen Quellen, modulo dort ausgewiesener exakter Rechnungen:** Lokalisierte Kerne lassen sich durch vollständige Trennachsen-Fälle und positive Kombinationen geometrischer Ungleichungen ausschließen. Das darf nicht als Einschlusssatz für breite Klassen ausgegeben werden. SEMI-E1 verlangt eine feste gemeinsame beschriftete Referenz; SEMI-Burns verlangt seine spezifischen acht Pocket-Posen. Seine freien Quadrate helfen beim lokalen Satz, nicht beim Nachweis, dass eine beliebige Packung in die Pocket-Karte gehört.

## 2. Konkreter neuer Nachweiskern

Als erste neue Methode wird eine rationale Variante des SEMI-E1-Knotenlemmas implementiert. Sie arbeitet direkt mit allgemeinen Quadrat-Posen und benötigt weder E1-Typannahmen noch Burns-Referenzhypothesen.

**Parameter.** Für jedes tatsächlich beschriftete Quadrat sind Zentrum `(x_i,y_i)` und Halbwinkelparameter `t_i` reelle Variablen in rationalen Intervallen. Es gelten exakt

`u(t) = ((1-t²)/(1+t²), 2t/(1+t²))`,

`v(t) = (-2t/(1+t²), (1-t²)/(1+t²))`.

Die vier Ecken sind `z_i + (σu_i+τv_i)/2`, σ,τ∈{−1,1}. Negative t sind erlaubt; die Körper sind nicht je Quadrat in eine gemeinsame Referenz gefaltet. Die Boxmitte muss keine gültige Packung sein. Dezimalwerte aus einem Suchlauf dienen ausschließlich zur Wahl einer **rational definierten** Testkarte.

**Wandzeilen.** Jede Ecke hat Koordinaten zwischen 0 und T. Multiplikation mit `1+t_i²>0` ergibt rationale Polynome, deren Nichtnegativität notwendig ist.

**Paarzeilen.** Für ein Paar gibt es acht gerichtete Optionen: eine der vier äußeren Normalen des ersten oder des zweiten Quadrats. In einer Option liegt jede der vier Ecken des anderen Quadrats auf oder außerhalb der betreffenden Randgeraden. Nach Multiplikation mit `(1+t_i²)(1+t_j²)>0` sind dies ebenfalls rationale Polynome. Die Vereinigung dieser acht Optionen enthält jede nicht überlappende Paarstellung. Der geometrische Beweis über das Minkowski-Differenzpolygon wird getrennt dokumentiert. Für einen Ausschluss darf eine beliebige Teilmenge von Paaren verwendet werden; das Weglassen anderer Paarbedingungen ist eine Relaxation.

**Exaktes Verwerfen einer Option.** Ist die obere Schranke mindestens einer ihrer vier notwendigen Polynome auf der ganzen Karte streng negativ, kann die Option keine Packung repräsentieren. Alle nicht verworfenen Optionen müssen erhalten bleiben. Es wird keine Trennachse allein deshalb gewählt, weil sie an der numerischen Referenz aktiv ist.

**Farkas/Taylor.** Für jedes verbleibende Optionswort werden die Wand- und Paarpolynome um die rationale Boxmitte entwickelt. Rationale Intervalle für die Hessianeinträge geben eine obere Schranke des Taylorrests. Ein nichtnegativer rationaler Multiplikatorvektor beweist den Widerspruch, wenn die obere Schranke der kombinierten Polynome auf der Box streng negativ ist. Das ist eine analytische Ungleichung; HiGHS sucht nur die Multiplikatoren. Ein eigener JS-Prüfer rekonstruiert Polynome, Ableitungen, Intervallgrenzen, Optionen und Fallüberdeckung aus der Definition.

**Bootstrap.** Wie beim SEMI-E1-Knotenlemma können Kombinationen zunächst kleinere Koordinatenradien erzwingen. Jede Verkleinerung braucht einen eigenen rationalen Nachweis für beide Vorzeichen. Erst danach wird die Abschlusskombination geprüft. Ein numerisch engeres Intervall wird niemals ohne Nachweis übernommen.

## 3. Reihenfolge der Bearbeitung

1. **Burns-Schatten r.2.4.3 und r.1.5:** lokale Archivdaten lesen, exakte Quellenhashes speichern, eine kleine kritische Unterpackung auswählen. Zunächst kleine rationale Karten vollständig ausschließen; danach Positions- und Winkelbreite vergrößern. Prüfen, ob die gleiche analytische Kombination mehrere Karten trägt.
2. **Familie 1:** analoge Karten um den geneigten Innenblock; Wandordnungen und gemeinsam benutzte Kontaktzeilen untersuchen. Als erste Vereinfachung nach einem kleinen Kern mit unabhängigen übrigen Quadraten suchen.
3. **Familie 2 und die übrigen Testkerne:** Zweige nach den tatsächlichen berührten Wänden unterscheiden. Keine gemeinsame D4-Orientierung aus der gebundenen Semantik ableiten.
4. **Globale Überdeckung:** erst nach einem lokalen Ausschluss die Außenregion behandeln. Kandidaten sind erzwungene Wandordnungen, exakte Paar-Nogoods zwischen physischen D4-Bildern und die Überschussfolgen des vorhandenen Ladungsbudgets. Zu zeigen ist eine vollständige Fallüberdeckung; ein Zensus bekannter Becken liefert sie nicht.
5. **Alle 14 Wurzeln:** neue Kern-/Komplementsätze auf ihre gesamten Klassenprofile binden. Jeder lokale Satz hat ausdrücklich seine Voraussetzungen. Die bisherigen Zertifikate übernehmen nur exakt passende Teilregionen.

## 4. Erfolgs- und Vertrauenskriterien

- NUMERISCH: Referenzwahl, Multiplikatorsuche und Laufzeitdiagnose.
- BEWIESEN: Geometriesätze, Polynomisierungsregel, Taylor-/Bootstrap-Lemma und Gültigkeit jeder Fallüberdeckung.
- VERIFIZIERT-EXAKT: alle Optionswörter und rationalen Abschlusskombinationen unabhängig geprüft; Dateibindung und mindestens zielgerichtete Negativkontrollen.
- OFFEN: ein ganzer Testknoten, solange sein Komplement oder eine Bildzuordnung offen ist. Ein lokaler Erfolg wird nicht zu G1 umbenannt.

Die Server werden nicht mehr angesprochen. Die vorhandene lokale `phase1/venv` enthält Sympy, python-flint, mpmath und HiGHS und wird ausschließlich lesend benutzt; alle Caches und Ausgaben liegen im eigenen Ordner. Kein Download oder Einrichten einer fremden Umgebung ist für den ersten analytischen Pilot erforderlich. HiGHS bekommt die explizite Grenze `threads=1`.

## 5. Aktueller Stand

**VERIFIZIERT-EXAKT:** Alle fünf lokalen Karten schließen, beide Schatten-Kerne bereits auf acht Quadraten. `GEOMETRIE_BEWEIS.md` enthält die vollständige analytische Gültigkeit; beide Replays liegen vor. Ganze Klassenknoten bleiben **OFFEN**.

**BEWIESEN / VERIFIZIERT-EXAKT:** Neue globale Eckabstands- und Flügelzähllemmas sind in `ECKENABSTAND_BEWEIS.md` ausgeschrieben; acht unabhängig geprüfte Winkelabstandstabellen verschärfen sie. Die erste LP-Verengung an Familie 1 liefert dennoch keinen Gewinn. Auch die fünf vollständigen Zentral-/Randzählpiloten mit bestehenden Gewichten bringen keinen Gewinn. Als begrenzte Kontrollmessung wird die stärkste winkelabhängige Zentraldomäne neu optimiert. Aus gültigen geometrischen Verfeinerungen allein wird kein Fortschritt in G1 abgeleitet.

Die breiten Slotkarten brauchen weiterhin vollständige Paarfallüberdeckung und Winkel-/Bildforcing. Ein erstes Options-Pool-Experiment bleibt offen. Der Gesamtauftrag ist aktiv; keine der 14 Wurzeln wird als geschlossen gemeldet.

## 6. Neue globale Konsistenz statt weiterer lokaler Fenster

Die stärkste winkelabhängige Eckdomäne bleibt im neu optimierten LP positiv. Eine globale Zählschranke für sehr stark geneigte Wandquadrate ist bewiesen und exakt geprüft, trifft aber die vorhandene Dualmischung nicht. Zwei globale, orientierte Posevereinigungen besitzen unabhängig exakt geprüfte Kapazität 1. Ihre Zusatzladungen schneiden zunächst den jeweiligen Dualzeugen ab; die vollständigen bzw. begrenzten Neuoptimierungen an Familie 1 und einem Burns-Schatten-Knoten kehren jedoch zur ursprünglichen positiven Lücke zurück. Auch eine wesentlich vergrößerte geprüfte Posevereinigung trifft den neuen Familie-1-Dualzeugen nicht. Diese konkreten Varianten werden nicht blind weitergerechnet.

Der nächste vollständige Pilot behandelt gemeinsame **physische Wandzahlprofile**. Vier besetzte Ecken und fünf Mid-Quadrate erlauben nach einem elementaren Inkreisbeweis nur 16 Wandzahlvektoren, entsprechend drei gemeinsamen D4-Fällen. Innenklassen bleiben als exakte chirale Vereinigungen ihrer acht Bilder erhalten. Die Regelgewichte werden bildweise freigegeben. Damit erzwingt jeder Fall eine ganze gemeinsame Rahmenverteilung; Winkel bleiben frei. Gesonderter Beweis: `PHYSISCHE_PROFILE_BEWEIS.md`.

Reihenfolge: (1) endliche Überdeckung unabhängig prüfen; (2) einen der drei Fälle mit begrenztem HiGHS-Pilot messen; (3) bei günstigen Minima alle drei bearbeiten und exakt prüfen; (4) erst dann die analoge Ecke-/Hug-Verteilung für Burns-Schatten vervollständigen. Ein Profil allein wird nicht als ganzer Testknoten gezählt. Ein positiver LP-Wert beschränkt die Aussage auf die tatsächlich benutzten Spalten. Ohne vollständige Klasse-/Bild-/Winkelprüfung entsteht kein Hauptbaumblatt.


## 7. Ankersättigung und stabile Gewichtswahl

Die exakt geprüfte Wandpotentialfamilie liefert einen globalen
Sättigungssatz: Jedes Eck- oder Hug-Quadrat trifft zwei der acht
virtuellen Eckmarkerregeln. Bei c+h=4 bleibt kein Markerbudget für
andere Quadrate. D4-invariante Posegebiete können deshalb aus jeder
Nicht-Ankerklasse entfernt werden. Der ausführliche Beweis steht in
`VIRTUELLE_ECKEN_BEWEIS.md`; rationale Konstanten und das zusätzliche
h+q-Faktorpolynom werden unabhängig geprüft. Zuerst werden die
bestehenden Gewichte auf der gesamten verengten Domäne ausgewertet;
erst bei entfernten positiven Dualzeilen oder einem Gewinn lohnt
Neuoptimierung. Der erste Burns-Fixgewichtspilot liefert noch keinen
Gewinn. Die drei weiteren anwendbaren Testknoten werden vollständig
bewertet. Der Knoten mit c+h=3 bleibt ausdrücklich aus dieser
Sättigungsfolgerung ausgenommen.

Im vollständig bildweisen physischen LP bleiben die ersten
Optimierungswerte unter der Ausschlussschwelle, aber die vollständigen
Minima bestehen noch nicht. Die Kosten wachsen auf der entarteten
Optimalfläche nahe der künstlichen Budgetgrenze 1200; dadurch
verstärken große neutrale Gewichte kleine Separationsfehler. Eine
zulässige zweite Optimierung kann die Ladungskosten minimieren,
während sie den gefundenen primären LP-Wert bis auf eine ausdrücklich
protokollierte kleine Toleranz erhält. Das ist keine neue Normierung
und kein geometrischer Satz: Es wählt nur andere nichtnegative
Gewichte. Ein Erfolg muss danach erneut über sämtliche Winkelketten
und physischen Stücke und schließlich exakt geprüft werden.

## 8. Vollständige Ladungslokalisierung und geometrische Zuordnung

Der nächste strukturelle Versuch benutzt das globale Restbudget eines
festen Ladungssystems. Jeder Kern muss unter Γ_k+δ liegen; auch die
Summe aller Überschüsse ist beschränkt. Der Beweis steht in
`LADUNGSLOKALISIERUNG_BEWEIS.md`. Zunächst werden sämtliche niedrigen
Anordnungsrechtecke je ausgewähltem Winkel numerisch erfasst, um Zahl
und Größe zu messen. Die ausgedünnte Kette ist nur ein Pilot. Bei
handhabbarem Umfang folgt die volle Kette mit rationalen Gewichten
und unabhängiger Prüfung. Erst danach werden physische D4-Posebilder,
exakte Konfliktkanten und Klassenanzahlen zu einer vollständigen
geometrischen Zuordnungsaufgabe kombiniert. Ein endlicher überprüfbarer
Ausschluss ist erforderlich; einzelne Referenzfenster genügen nicht.


## 9. Zwei Mid-Quadrate je Wand und gemeinsame Burns-Rahmen

Der globale neue Satz `MITTENKAPAZITAET_BEWEIS.md` reduziert bei vier
Eck-/Hugankern die Wandkapazität für gewöhnliche Mid-Quadrate auf zwei.
Er ist bereits unabhängig exakt geprüft. Bei c=3,h=1 kann eine gemeinsame
D4-Abbildung den einzigen Hug in sein positives kanonisches Bild bringen.
Die anderen drei Anker müssen dann die übrigen virtuellen Ecken besetzen.
Alle zehn Mid-Wandzahlen für m=6 werden behalten; wegen des fixierten Hugs
wird keine unbewiesene weitere D4-Reduktion vorgenommen. Zuerst wird ein
Burns-naher physischer Fall mit begrenzten Bildspalten geprüft. Nur bei
einem vollständig bestandenen Minimumtest folgen die übrigen Fälle und
ein eigenständiger rationaler Stück-/Wandzahlreplay. Die parallele
Kachellokalisierung benötigt Gruppenausschlüsse, da eine diskrete
Belegung alle Paar-Konfliktbedingungen erfüllt. Hier werden zunächst
nur geometrisch relevante Paarbedingungen der rationalen Karte benutzt;
weit entfernte Paare als zusätzliche Optionsverzweigungen verursachen
unnötige endliche Fallbäume und sind für einen notwendigen Ausschluss
nicht erforderlich.


## 10. Echte Kapazität zwei statt weiterer Einzelcliquen

Die globalen Sätze und breiten Gruppenkarten bleiben unter G1. Der nun
zulässige Level-2-Versuch sucht neigungsabhängige Posevereinigungen mit
Kapazität zwei und nichtbipartitem dreiecksfreien Komplementgraphen.
Das vermeidet eine bloße Umbenennung zweier Einzelcliquen. Die gültige
globale Vereinigungsladung und ihre D4-Kappe stehen getrennt in
`POSE_KAPAZITAET2_BEWEIS.md`. Positive endliche Dualpreise sind nur
Suchhinweise; danach müssen kontinuierliche Boxen, sämtliche benutzten
Kanten und Selbstpaare sowie die endliche Dreiecksprüfung unabhängig
rational bestehen. Erst eine vollständig separierte neue Ladung kann
G1 voranbringen; erst deren exakter Export erfüllt G2.


## 11. Algebraische Auslöschung vor der Fehlerschranke

Der einzelne exakt gültige Kapazität-2-Trigger besitzt einen positiven Quellenpreis, aber keinen LP-Gewinn nach Neuoptimierung. Deshalb folgt keine identische Wiederholung. Der neue analytische Versuch addiert Kontakt-, Wand- und bewiesene Kontextpolynome vor der Intervallschätzung. Eine konvexe Hilfsvariablen-LP-Suche berücksichtigt Auslöschung gleicher Monome. Der rationale Beweis steht in `POLYNOMSUMME_BEWEIS.md`; Python und JS bauen die Geometrie selbst auf. Zuerst Vergleich an der breiten Burns-Achtkarte, dann der vollen Siebzehnkarte. Eine kleine bereits geschlossene Karte kontrolliert die neue Zertifikatssemantik. Öffnet die breite Achtkarte weiter, kann dies an tatsächlich möglichen Unterpackungen liegen; die vollständige Siebzehnkarte bleibt deshalb separat zu prüfen. Erfolg gilt nur auf dem genannten Fenster. Erst seine vollständige weltweite Klassenüberdeckung würde G1 liefern.


## 12. Bewegliche Karten und bepreiste Bildgewichte

Die ersten gemeinsamen Monomschranken schließen das breite Fenster nicht. Ein eigener Box-Kontraktor gewinnt einseitige Koordinatengrenzen, verschiebt die Kartenmitte und relinearisiert die unveränderten globalen Polynome. Vollständige rationale Boxteilungen schließen verbleibende Fälle. Der Beweis und die neue Baumsemantik stehen in `KARTENKONTRAKTOR_BEWEIS.md`; positive und negative Kontrollen bestehen beide Replays. Der erste Lauf bleibt begrenzt offen; die nächste Suchstufe zählt nur echte Verzweigungen zur Verzweigungstiefe.

Am physischen Familie-1-Rahmenfall sind viele Einzelbilder der bestehenden gültigen Regeln positiv bepreist. Die erste Auswahl von 40 unterschiedlichen Support-Triggern senkt die gültige positive LP-Schranke nur wenig. Gleichzeitig wächst die Kostenkomponente entlang einer entarteten Optimalfläche auf 240, und die vollen Minima scheitern. Die nächste Stufe fügt weitere positiv bepreiste Bilder hinzu und minimiert nach jedem primären Solve die Ladungskosten bei primärem Wert bis +1/10000. Der primäre Dualzeuge bleibt separat; die zusätzliche Zeile wird vor allen Platzierungszeilen reserviert, und deren Dualindex wird ausdrücklich korrigiert. Die Wahl verändert keine geometrische Regel. Positiver primärer Wert, kleines Kostenobjekt oder ein einzelner physischer Fall ersetzen weder die vollständigen Minima noch die gesamte Rahmenfallüberdeckung.

## 13. Geometrische Kopplung vor weiterer Skalierung

Die neuen numerischen Befunde trennen zwei Ursachen: Ein bildweises LP erreicht im abgetasteten F1-Fall einen negativen Wert, aber seine vollständigen Winkelminima scheitern. In tiefen offenen Boxen der breiten Burns-Karte schließt dagegen der notwendige Test bei festen Winkeln. Deshalb werden nicht weitere identische Spaltenrunden oder Lage-Medianteilungen gestartet.

1. Der bewiesene Wandpotential-Paarabstand wird in einem gemeinsamen physischen Rahmenfall verwendet. Bei zwei Mid-Quadraten je Wand werden ihre tangentialen Zentren sortiert. Die beiden Domänen werden abhängig vom eigenen Winkel verengt. Die feste Gewichtsmessung zeigt einen kleinen tatsächlichen vollen Minimumgewinn. Ein begrenzter neuer Lauf separiert sämtliche Winkelintervalle dieser Rangdomänen. Erst der volle Überschuss entscheidet den physischen Fall; alle übrigen Fälle bleiben Teil der nötigen Überdeckung.
2. Die lokale notwendige Polynomsumme wird vor jedem Intervalltest gemeinsam gebildet. Zusätzliche rationale Quadrate affiner Formen sind überall nichtnegativ und dürfen zur Ausschlusssumme addiert werden. Eigenvektoren liefern nur Suchvorschläge. Der Pilot unterscheidet streng zwischen bereits durch die Monomsumme geschlossenen Boxen und einem zusätzlichen Gewinn durch Quadrate.
3. Als nächste analytische Stufe werden notwendige Kontakt-/Wandbedingungen mit den nichtnegativen aktuellen Boxfaktoren r_i±h_i multipliziert. Das liefert gültige Kopplungen erster und zweiter Ordnung. Die Suchauswahl benutzt aktive Kontaktbedingungen und zuerst Winkelvariablen. Für Produktausschlüsse werden sämtliche Multiplikatoren gemeinsam normiert; reine Produktzeugen wären sonst möglicherweise unbeschränkt. Ein Zeuge braucht die vollständige rationale Produktauswertung.
4. Bringt eine dieser Kopplungen breite lokale Ausschlüsse, werden nur die verbleibenden notwendigen Neigungszweige gezielt verengt. Angepasste Prüfer rekonstruieren sämtliche neuen Zeilen aus Rezepten; positive und negative Kontrollen gehen einer Übergabe voraus. Eine numerische Kartensuche wird erst nach beiden Replays als VERIFIZIERT-EXAKT dokumentiert.
5. Für einen ganzen Testknoten bleibt die globale Überdeckung zwingend: alle gemeinsamen Rahmen-/Wandzählfälle oder eine vollständige diskrete Klassen-Posezuordnung mit exakt geprüften Gruppenausschlüssen. Eine Zensuskarte, ein Hilfssatz oder ein einzelner physischer Fall wird nicht zu G1 aufgewertet. Erst nach mindestens drei ganzen numerischen Abschlüssen, davon ein Burns-Schatten, folgen Ganzknoten-G2 und G3.

Die Freigabe des Nutzers trägt die lokale Forschung ohne weitere Rückfragen. Es wird nur in `F/superhart/` gearbeitet; die ausgeschalteten Server und die fremden Rechner-/Lean-Sitzungen bleiben unberührt.

## 14. Vollständige Klassenhypothesen einer Kachelbelegung

Die breit gewählten Führerkacheln waren äußere geometrische Fenster. Ein Slot nahe einer Klassengrenze konnte darin erheblich außerhalb seiner tatsächlichen Klasse wandern. Daher wird jede Kachel rational mit **allen** D4-Bildern ihrer zugehörigen ursprünglichen Klasse geschnitten; eine äußere koordinatenweise Hülle behält die ganze Vereinigung. Klassenanzahlen und die ursprünglichen Kachelgrenzen werden vollständig geprüft. Die Hälfte der Breite dreier wichtigen Slotkoordinaten sinkt dadurch von ungefähr 0,0584 auf ungefähr 0,0091. Der Beweis steht in `KLASSEN_POSE_UEBERDECKUNG_BEWEIS.md`.

Die schon bewiesenen größeren Fenster des Produktbaums bleiben erhalten. Nur seine 65 Restzweige erhalten die Klassenhypothesen. Ein besonderer Knoten leitet die Schnittbox selbst ab oder prüft ihre exakte Leere. Das Urteil nennt die Klassenannahmen ausdrücklich; es ist weiterhin ein bedingter Ausschluss einer konkreten gemeinsamen Kachelbelegung. Zuerst werden beide Replays und positive/negative Kontrollen beendet. Dann folgt ein begrenzter gemeinsamer Produktpass auf den tatsächlich kleineren Restboxen. Nur wenn danach noch Fälle bleiben, werden Winkel gezielt verengt. Eine vollständige Klassen-Posezuordnung benötigt darüber hinaus globale Überdeckung und einen unabhängig geprüften endlichen Ausschluss aller verbleibenden Belegungen.

## 15. Vollständiges rationales Posegitter und innere Wandkapazität

Die erste vollständige rationale Niedrigladungsüberdeckung ist unabhängig geprüft: alle 622 Winkelintervalle je Klasse, 14840 Kacheln, jede ganzzahlige Mindestladung identisch in Python und JS. Der gespeicherte rohe Gruppenbaum mit 1126 geschlossenen Blättern verbietet eine vollständige Klassen-Kachelbelegung des Burns-Testknotens. Es fehlen weiterhin alle übrigen globalen Belegungen; G1 ist nicht erfüllt.

Der analytische Satz `WAND_INNENKAPAZITAET_BEWEIS.md` ergänzt die Markersättigung. Sämtliche Nichtanker in einem Streifen D∈[6/5,5/4] haben disjunkte Potentialintervalle innerhalb [s,T−s], deshalb Σ 2q_D≤T−2s. Bis Tiefe 24/25 sind höchstens zwei Nichtanker möglich; die rationale Untergrenze q_(24/25)>47/100 und die Widerspruchsreserve sind unabhängig exakt geprüft. Der Satz gilt auch für wandnahe Innenquadrate. Am bisherigen Level-1-Dualsupport hat er auf allen vier anwendbaren Tests negative Preise; keine identische Neuoptimierung wird daraus gestartet.

Die diskrete gemeinsame Belegung ist ebenfalls noch offen. Das dicht gestartete MIP löst seinen Wurzelknoten nicht rechtzeitig. Eine dünne kontinuierliche Belegung mit tatsächlich verletzten Cliquen ist viel schneller, bleibt aber fraktional möglich. Die vollständige Ein-Koordinaten-Nachbarschaft einer bekannten diskreten Burns-Belegung besitzt 767 Kandidaten. Diese erfüllen sämtliche gespeicherten Paarbedingungen und die neuen analytischen Zeilen; sie sind keine tatsächlichen Packungen.

Nächster geometrischer Pilot ist eine gemeinsame Gruppenbox für die 158 Nachbarn eines Kernquadrats, mit allen signierten Winkeln und den übrigen sechzehn Kacheln. Statt jedes Kind einzeln zu zertifizieren, soll ein exakter Kartenbaum eine äußere Vereinigung vieler diskreter Belegungen ausschließen. Klassen-/Kachelschnitt und geometrischer Replay bleiben getrennte, hashgebundene Bestandteile der logischen Komposition. Ein solcher Gruppenabschluss ist erst dann Ganzknoten-G1, wenn eine vollständige Überdeckung aller globalen Belegungen vorliegt.

## 16. Ladung als Abschluss breiter geometrischer Gruppen

Der 159er-Kerngruppenbaum bleibt nach 1200,266 CPU-s geometrisch offen (253/762). Die räumlich gebundene gemeinsame Ladung schließt dieselbe ganze Gruppe in 57,150 CPU-s NUMERISCH; Python bestätigt exakt +0,399999992 bei Skala 10^9. Neue Semantik: `MEHRPOSE_LADUNGSBLATT_BEWEIS.md`. Die alternative Vorzeichenfaltung dient nur der Ladungsauswertung. Globale Slotfreigabe und vollständige Belegungsüberdeckung bleiben ausstehend; G1 weiterhin 0/5.


## 17. Bewiesene geometrische Eck-Normalform

Die neue Ersatz- und Kontaktmethode steht vollständig in ECK_BEGRADIGUNG_BEWEIS.md und ECK_WANDKONTAKT_BEWEIS.md; Plan, Fünfknotenmessung und Gültigkeitsgrenzen in RESULT.md §49. Die Winkelreduktion ist beidseitig exakt geprüft. Der Wandkontaktsatz ist analytisch bewiesen, seine rationalen Konstanten sind unabhängig geprüft. Beide erhalten das Klassenprofil als Existenzaussage. Kein ganzer Testknoten ist damit geschlossen. Die weitere Achsenrotation scheitert im negativen Winkelzweig und wird nicht verwendet. Die zulässige Normalform wird im physisch gemeinsamen Posemodell untersucht; das ganze LP bleibt offen, der begrenzte Integer-Pilot läuft.
