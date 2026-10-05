# Gemeinsame physische Wandzahlprofile

## 1. Geometrische Vollständigkeit — BEWIESEN

Es gelten T=4675530093604551/10¹⁵ und D=4/5. Jedes Einheitsquadrat
hat in jeder Koordinatenrichtung halbe Breite mindestens 1/2. Zentren
verschiedener Quadrate haben wegen ihrer disjunkten offenen Inkreise
Abstand mindestens 1.

**Geschlossene Wandkapazität 4.** In einem geschlossenen Wandstreifen
haben die Wandtiefen der Zentren Werte in [1/2,4/5]. Zwei Zentren mit
Horizontalabstand höchstens 19/20 hätten quadratischen Abstand
höchstens `(19/20)²+(3/10)²=397/400<1`. Also sind bei einer Sortierung
entlang der Wand alle Nachbarabstände streng größer als 19/20.
Fünf Zentren bräuchten horizontal mehr als 19/5=3,8, verfügbar ist
nur `T−1<19/5`. Somit gibt es höchstens vier Quadrate im Streifen.
Dieser Beweis deckt auch die Randtiefe genau D ab.

**Vier Eckquadrate.** Eine Eckzone hat Zentrumskoordinaten in
[1/2,D]² und Durchmesser kleiner als 1. Sie enthält deshalb höchstens
ein Quadrat. Vier zugewiesene Eckquadrate besetzen folglich jede der
vier Ecken genau einmal. Jede physische Wand besitzt damit zwei
zugewiesene Eckquadrate.

**Fünf Mid-Quadrate.** Ein zugewiesenes Mid-Quadrat gehört zu genau
einer physischen Wand: Sein Wandabstand ist höchstens D, sein Abstand
zu beiden angrenzenden Wänden mindestens 6/5>D. Nach der obigen
Wandkapazität liegen an jeder Wand höchstens zwei Mid-Quadrate.
Die vier nichtnegativen Wandzahlen summieren sich zu 5. Es gibt genau
16 solche Vektoren; unter den gemeinsamen D4-Isometrien der ganzen
Packung besitzen sie die drei Vertreter `(2,1,1,1)`, `(2,2,1,0)` und
`(2,1,2,0)` in zyklischer Wandreihenfolge B,R,T,L.

`data/physical_c4_mid5_wall_counts.json` enumeriert sämtliche Vektoren
und die vollständigen Bildmengen der drei Vertreter. Die endliche
Aufzählung bestätigt die vollständige Vereinigung. Ein eigenständiger
JS-Replay `tools/verify_physical_counts.js` bestätigt die vollständige
Aufzählung und die rationalen Wand-/Eckkonstanten; Bericht
`data/physical_c4_mid5_wall_counts_js_verify.json` bindet die Datei mit SHA-256.

Zusätzlich verengt der unabhängig geprüfte globale Eckabstand 1,499
die Mid-Zentren an jeder Wand auf den Zentralabschnitt
`[1499/1000,T−1499/1000]`; die Tiefe bleibt [0,D].

## 2. Gebundene Klassen werden zu physischen Stücken — BEWIESEN

Eine ursprüngliche Klasse fordert, dass irgendein D4-Bild ihres
Quadrats in der kanonischen Box und der positiven Winkelkette liegt.
Die physische Posemenge ist daher die Vereinigung der vier gedrehten
Boxen mit positivem Winkel und ihrer vier gespiegelten Boxen mit
negativem Winkel. Bei Vierteldrehungen bleibt die quadratische
Orientierung modulo 90° gleich; Spiegelungen ändern ihr Vorzeichen.
Diese Vereinigung ist D4-invariant. Eine gemeinsame Isometrie zum
Wandzahlvertreter erhält somit alle ursprünglichen Klassenzahlen.

Innenklassen, einschließlich asymmetrischer x-Teilstücke, behalten
genau diese acht physischen Stücke. Positive und negative Stücke
dürfen nicht ohne Begründung vertauscht werden. Eckquadrate werden
vier einzelnen physischen Eckklassen mit Zahl 1 zugewiesen; die
Mid-Klasse wird gemäß dem Wandzahlvertreter aufgeteilt. Die Intervalle
behalten die ursprünglichen Winkelketten. Dieses physische Profil
enthält jede Packung des ursprünglichen Knotens nach einer gemeinsamen
D4-Isometrie. Es enthält keine festgehaltenen Referenzwinkel.

## 3. Ungruppierte Ladungsgewichte — BEWIESEN

Jedes Bild jeder bewiesenen Punkt-/Regelbahn darf ein eigenes
nichtnegatives Gewicht tragen. Die Gültigkeit gilt bereits für jedes
Bild einzeln. Sein Beitrag zum Budget ist Gewicht mal bewiesenes
Regelbudget. Die Mindestladung wird über alle physischen Stücke der
jeweiligen Klasse mit den passenden Winkelvorzeichen genommen.
Wenn die gewichtete Summe dieser Klassenminima das Gesamtbudget
streng überschreitet, ist das ganze physische Profil ausgeschlossen.

Die numerische Suche in `tools/physical_frame_lp.py` verwendet hierfür
die vorhandenen Regelbilder, zunächst nur jene Bahnen mit positivem
Quellgewicht. Das ist eine Spaltenrestriktion und geometrisch zulässig.
Sie kann einen echten Ausschluss finden; ein positiver Wert beweist
jedoch keine prinzipielle Wirkungslosigkeit weiterer ungruppierter
Spalten. `--all-base` ergänzt alle Basisbahnen. Jeder spätere positive
Ausschluss braucht vollständige exakte Minima und einen unabhängigen
Prüfer. Bis dahin bleibt der Pilot ausschließlich NUMERISCH.

## 4. Reichweite

Die drei Profile würden gemeinsam den ganzen f9_c4-Testknoten
überdecken, wenn alle drei ausgeschlossen sind. Ein einzelnes
geschlossenes Profil genügt nicht. Die Methode ist eine gemeinsame
physische Bildzuordnung mit ganzen Wandzahlen; sie ist von den schon
wirkungslosen kanonischen Mid-x-Lageteilungen zu unterscheiden.
Die anderen vier Piloten verlangen eigene vollständige Wand-/Eck- und
Hug-Zuordnungen; deren Überdeckung ist noch OFFEN.


## 5. Genau ein Hug und drei echte Ecken — BEWIESEN

Bei c=3,h=1 trifft jeder der vier verschiedenen Anker die beiden Marker
seiner eindeutig bestimmten virtuellen Ecke. Zwei Anker derselben
virtuellen Ecke träfen dieselbe Kapazität-1-Regel und sind unmöglich.
Deshalb besetzen die vier Anker vier verschiedene virtuelle Ecken.
Eine gemeinsame D4-Isometrie bringt den einzigen Hug in sein positives
kanonisches Klassenbild: HugL an der linken unteren, HugR an der rechten
unteren Ecke. Die drei echten Ecken liegen dann je einmal an den anderen
drei physischen Ecken. Alle anderen Klassen behalten die vollständige
Vereinigung ihrer chiralen D4-Bilder unter dieser gemeinsamen Isometrie.

Der Satz `MITTENKAPAZITAET_BEWEIS.md` gibt maximal zwei Mid-Quadrate
je Wand. Bei sechs Mid-Quadraten werden **alle zehn** Wandzahlvektoren
behalten; es wird keine Symmetrie angenommen, die den fixierten Hug
verschiebt oder dessen Chiralität verändert. An einer echten Ecke ist
der bereits bewiesene Mid-Abstand R=1499/1000 zulässig. An der Hug-Ecke
folgt aus der gesättigten Markerregel der konservative Abstand
R_H=s+2/5. Dies definiert die geschlossenen physischen Mid-Boxen.
Der Hug selbst hat ausschließlich sein positives Winkelbild.
Jede tatsächliche Packung des ursprünglichen Knotens besitzt nach der
gemeinsamen Isometrie mindestens eines dieser zehn vollständigen Profile.
Ein einzelner ausgeschlossener Wandzahlfall genügt weiterhin nicht.
