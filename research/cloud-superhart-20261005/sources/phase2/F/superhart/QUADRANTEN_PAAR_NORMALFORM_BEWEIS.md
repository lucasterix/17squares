# Paarersetzung für den ganzen Nordostquadranten

**BEWIESEN.** `axis_pair_quadrant_normalform_v1` ist eine notwendige lokale
Normalform. Sie ersetzt gemeinsam ein unteres linkes Eckquadrat C und seinen
rechten Wandnachbarn A durch die achsenparallelen Quadrate mit Mittelpunkten
(1/2,1/2) und (3/2,1/2). Sie ist allein kein Ausschlussblatt.

## Exakte Voraussetzungen

Alle Einheitsquadrate liegen ohne innere Überschneidungen in [0,T]², T≥2.
Für ihre Halbwinkelparameter gelten |a|,|c|≤17/100 und für beide Mittelpunkte
A_y,C_y≤4/5. Als mögliche C,A-Trennachsen verbleiben ausschließlich u_C
von C nach A und −u_A von A nach C. Für jeden anderen Nachbarn B gilt:

* C′ ist über x oder y universell von der ganzen B-Posebox getrennt.
* A′ ist entweder ebenso universell getrennt, oder jede verbleibende ursprüngliche
  A,B-Trennoption hat, von A nach B orientiert, eine Normale w mit wx,wy≥0.

Die Normale darf zu A oder B gehören. Mehrere ursprüngliche Optionen dürfen
verbleiben. Ein u-Eigentümer muss einen nichtnegativen Parameter haben, ein
v-Eigentümer einen nichtpositiven; die gerichtete Normale muss +u bzw. +v sein.
Alle ausgeschlossenen Optionen werden mit rationalen Taylor-Obergrenzen geprüft.
Es gibt keine gemeinsame Blockneigung, vorgeschriebene Kontakte oder Referenzpose.

## Untere Schranke für A_x

Schreibe ca=(1−a²)/(1+a²), sa=2a/(1+a²), h_A=(ca+|sa|)/2 und analog für C.
Die Wände geben A_y≥h_A, C_x,C_y≥h_C. Für den Eigentümer o∈{a,c} der
verwendeten horizontalen Trennachse gilt

A_x≥h_C+tan θ_o(K−A_y)+(1/2+h_rel)/cos θ_o = X(A_y),

mit K=h_C für o≥0 und K=4/5 für o≤0 sowie
h_rel=(cos(θ_A−θ_C)+|sin(θ_A−θ_C)|)/2.
Dabei ist cos θ_o positiv. Die Wahl von K berücksichtigt das Vorzeichen der
Steigung; insbesondere wird C_y≤4/5 bei o≤0 verwendet.

## Drei Stützrichtungen genügen

Für w≥0 hat A′ den maximalen Stützwert 2wx+wy. Die alte Stützfunktion ist
in zwei benachbarten Normalkegeln linear. Bei a≥0 werden sie durch e_x,u_A,e_y
begrenzt; bei a≤0 durch e_x,v_A,e_y. In jedem Kegel maximiert dieselbe alte
Ecke. Jede Normale im Kegel ist eine nichtnegative Linearkombination seiner
beiden Randnormalen. Deshalb genügen die drei Randrichtungen für die Dominanz
max_A w·x≥2wx+wy im ganzen Nordostquadranten.

Für e_y gilt A_y+h_A≥2h_A≥1. Für e_x ist zu zeigen X(y_*)+h_A≥2;
hier y_*=4/5 für o≥0 und y_*=h_A für o≤0. Diese Wahl minimiert X auf
[h_A,4/5] und verwendet ausdrücklich die zusätzliche obere Schranke A_y≤4/5.

Bei a≥0 ist die dritte Differenz
ca(X(y_*)−2)+sa(y_*−1)+1/2.
Der Koeffizient von A_y ist sa−ca tan θ_o. Er ist negativ nur für den
Eigentümer C mit 0≤a<c. Genau dann wird y_*=4/5 gewählt; sonst h_A.
Bei a≤0 ist die dritte Differenz
−sa(X(h_A)−2)+ca(h_A−1)+1/2.
Der Koeffizient ca+sa tan θ_o ist positiv: |tan θ_o|≤3400/9711,
|sa|≤3400/10289 und ca≥9711/10289, also dominiert ca das Produkt strikt.
Daher wird hier stets h_A verwendet.

## Rationale Polynome und Bernsteinbeleg

Setze Da=1+a², Dc=1+c², Ca=1−a², Cc=1−c²,
Ha=Ca+2|a|, Hc=Cc+2|c|, ko=1−o², Do=1+o²,
D=2Da Dc ko. Ferner
rel=Ca Cc+4ac+2|a−c|(1+ac).
Dann ist N=D X(h_A) gleich

Hc Da ko + Kterm −2o Ha Dc +(Da Dc+rel)Do,

wobei Kterm=2o Hc Da für o≥0, sonst 4(4/5)o Da Dc.
Für X(4/5) wird N durch N_Y=N+2o Ha Dc−4(4/5)o Da Dc ersetzt.
Der e_x-Zähler ist N_*+Ha Dc ko−4Da Dc ko.
Der u_A-Zähler, mit Nenner Da D, ist

Ca N_*−4Ca Da Dc ko+2a Ha Dc ko−4a Da Dc ko+Da² Dc ko.

Im Fall y_*=4/5 wird zusätzlich 2a Ha Dc ko durch 4(4/5)a Da Dc ko ersetzt.
Der v_A-Zähler, ebenfalls mit Nenner Da D, lautet

−2aN+8a Da Dc ko+Ca Ha Dc ko−2Ca Da Dc ko+Da² Dc ko.

Vier Vorzeichenpaare, zwei Betragsordnungen bei gleichem Vorzeichen und zwei
Achseneigentümer ergeben zwölf Fälle mit je zwei Polynomen. Bei gleichem
Vorzeichen sind s=min(|a|,|c|), d=||a|−|c||, sonst s=|a|,d=|c|.
Das überdeckende Rechteck [0,17/100]² besitzt für diese 24 Polynome insgesamt
736 nichtnegative rationale Bernstein-Koeffizienten. Sein erweiterter Bereich
hat |a|,|c|≤34/100<1; alle angegebenen Nenner bleiben positiv.
Die vollständigen Belege stehen in
`data/axis_pair_quadrant_dominance_constants.json`, SHA-256
`6232bf7a5d9cec7c1849e82baa82dda3192e08fb4980a497cd6f7f5f351cc6fd`.
Python und JS bauen alle Polynome und Koeffizienten unabhängig neu auf.

## Erhaltung der Packung und Zertifikat

Für die tatsächlich benutzte ursprüngliche A,B-Trennnormale w≥0 gilt
min_B w·x≥max_A w·x≥max_A′ w·x. Diese Richtung trennt somit auch A′ und B,
selbst wenn sie zu einer alten Kante von A gehört. C′ wird durch den universellen
Abstand getrennt; C′ und A′ berühren sich nur bei x=1 und liegen im Behälter.
Alle übrigen Quadrate bleiben unverändert. Damit ist die Normalform bewiesen.

Das Zertifikat bindet Ausgangsbox, Konstanzenbeleg und vollständig rekonstruierte
Optionslisten mit SHA-256. Python und JS prüfen alle Voraussetzungen frisch.
Erst ein getrennt geprüfter leerer Endpunktkasten macht daraus ein Ausschlussblatt
über `normalform_poly_cover_v1`. Die Einbindung in die gewöhnlichen Bäume erfolgt
weiter durch vollständige D4-Kopienüberdeckung und exakten Baum-Replay.

Der frühere diagnostische Beleg ohne A_y-Obergrenze wird nicht als Zertifikat
verwendet: Bei positiver horizontaler Normale wäre X(h_A) keine gültige untere
Schranke des horizontalen Stützwerts. Der vorliegende Beleg ersetzt dort A_y
ausdrücklich durch 4/5 und ist ein neuer, eigenständig gebundener Konstantentyp.

## Vollständiger größerer Parameterbereich bis 2/5

**BEWIESEN / VERIFIZIERT-EXAKT.** `axis_pair_quadrant_normalform_v2` erlaubt
|a|,|c|≤2/5 bei denselben Höhenobergrenzen A_y,C_y≤4/5. Dieselben 24 Polynome
besitzen auch auf dem größeren s,d-Rechteck [0,2/5]² ausschließlich
nichtnegative Bernstein-Koeffizienten, insgesamt 736. Konstanzenbeleg
`data/large_axis_pair_quadrant_dominance_constants.json`, SHA-256
`a9626741eeaf4638855da4910c6d69156d80ff3e29e82c6007d21f295c4d1ed7`.
Die Typen v1 und v2 binden jeweils ausdrücklich ihren eigenen Konstantentyp.

Für die negative A-Neigung bleibt der Höhenkoeffizient positiv, denn
ca≥21/29, |sa|≤20/29 und |tan θ_o|≤20/21, also
ca+sa tan θ_o≥41/609>0. Die positive A-Neigung benutzt wie vorher die
Betragsordnung für die Wahl von h_A oder 4/5. Die eigentlichen Winkel bleiben
unter 45°; ihre Summe bleibt unter 90°, sodass die relative Kosinusformel positiv
ist. Auf dem überdeckenden Bernsteinrechteck sind gleiche Vorzeichen sogar
bis |a| oder |c|=4/5 erlaubt, aber die Nenner bleiben positiv. Nur die
polynomialen Aussagen werden dort benutzt, nicht die Höhenmonotonie des
physikalischen Bereichs. Damit gilt der gesamte Stützbeweis unverändert.

Der neue Typ benutzt zusätzlich den in `RAHMEN_QUADRANTEN_UND_WANDWINKEL_BEWEIS.md`
definierten quadratischen Optionstest. Wenn ein Eigentümer-Winkelintervall beide
Vorzeichen enthält, darf die falsche Winkelhälfte einer verbleibenden Achse
separat ausgeschlossen werden. Der Normalformbeleg speichert diesen vollständigen
Teilintervall-Optionsnachweis. Unter einer tatsächlichen ursprünglichen Trennoption
liegt deren Normale damit im Nordostquadranten. Es wird keine Normale pauschal
über ein ungeprüftes gemischtes Vorzeichenintervall als positiv angesehen.
