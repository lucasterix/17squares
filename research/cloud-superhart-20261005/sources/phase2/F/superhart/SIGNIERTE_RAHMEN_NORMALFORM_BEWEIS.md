# Beide Neigungsvorzeichen der Rahmenquadrate

**BEWIESEN.** Die folgenden Erweiterungen sind notwendige Normalformen. Ihr
Geltungsbereich besteht aus den explizit geprüften Poseboxen, nicht aus ganzen
Wurzeln. Die übrigen geometrischen Voraussetzungen und universellen Abstände
der drei ursprünglichen Lemmas bleiben bestehen.

## Signierte Paarersetzung, `axis_pair_normalform_v3`

Es genügt jetzt `a,c∈[−1/100,1/100]`, `C_y≤3/5`. Der kritische Normalenkegel
ist `wx>0`, `wx/2≤wy≤2wx`. Ein negativer Blocknachbar mit
`t_B∈[−1/2,−1/4]` benutzt w=v_B; ein positiver mit `t_B∈[1/4,1/2]` w=u_B.
Die einzige mögliche ursprüngliche Trennachse muss jeweils −w von B nach A sein.
Die angegebenen Winkelintervalle sichern rational den Normalenkegel.

Setze `h_A=(ca+|sa|)/2`, `h_C=(cc+|sc|)/2`. Für den Eigentümer o der
horizontalen C,A-Trennachse ist

`A_x≥h_C+tan θ_o(K−A_y)+(1/2+h_rel)/cos θ_o`,

wobei K=h_C für o≥0 und K=3/5 für o≤0. Diese Abschätzung benutzt im zweiten
Fall ausdrücklich C_y≤3/5. Setze X_min auf die rechte Seite mit A_y=h_A.
Die Koeffizienten `wy−wx tan θ_o`, w·u_A und w·v_A sind im Normalenkegel
nichtnegativ. Der alte maximale Stützwert minus dem neuen beträgt daher mindestens

`wx F+wy G`,

`F=X_min+(ca−sa)/2−2`, `G=ca+(|sa|+sa)/2−1`.

Für a≥0 ist G≥0; es genügt `F+G/2=X_min+ca−5/2≥0`.
Für a≤0 ist G=ca−1≤0; es genügt
`F+2G=X_min+5ca/2−sa/2−4≥0`.

Beide Aussagen werden nach Multiplikation mit dem positiven Nenner
`D=2(1+a²)(1+c²)(1−o²)` polynomial geprüft. Vier Vorzeichenpaare, bei gleichen
Vorzeichen zusätzlich beide Betragsordnungen und beide Achseneigentümer, ergeben
zwölf Fälle. In jedem Fall werden s=min(|a|,|c|), d=||a|−|c|| verwendet,
bei verschiedenen Vorzeichen direkt |a|,|c|. Das überdeckende Rechteck
`[0,1/100]²` hat insgesamt 284 nichtnegative Bernstein-Koeffizienten.
Die vollständigen Polynome und Koeffizienten stehen in
`data/signed_axis_pair_dominance_constants.json`, SHA
`0bcad4fdb43d816db6c19d9533673f1aadb7184b7c204430ab066cfb391a7a24`.
Python und JS rekonstruieren alle zwölf Fälle unabhängig.

Damit gilt dieselbe maximale Stützdominanz und die gemeinsame Achsenersetzung
von C,A ist auch für beide kleinen Neigungsvorzeichen gültig.

## Signierte obere linke Ecke, `upper_left_corner_normalform_v2`

Für `t_C∈[−1/100,1/100]` genügt der Kegel `w=(wx,−k)`,
`wx>0`, `wx/2≤k≤2wx`. Die kritischen Nachbarn dürfen negative Parameter
`[−1/2,−1/4]` mit w=u_B oder positive `[1/4,1/2]` mit w=−v_B haben.
Die einzige mögliche Achse muss entsprechend −w von B zur Ecke sein.

Für t_C≥0 gilt der ursprüngliche Beweis. Für t_C≤0 liefern die Wände und
die maximierende südöstliche Ecke

`max_C w·x≥−kT+wx co+k(co−si)`.

Gegenüber `max_C′ w·x=−kT+wx+k` ist die Differenz mindestens
`wx[(co−1)+(co−si−1)/2]
 =wx |t_C|(1−3|t_C|)/(1+t_C²)≥0`.
Die übrigen Abstandsargumente sind identisch.

## Signierte rechte Wand, `right_wall_axis_normalform_v2`

Erlaubt sind `a∈[−1/100,1/100]`, kritische Nachbarn
`b∈[−21/50,−1/3]`, weiterhin nur −u_A oder v_B. Zusätzlich zur ursprünglichen
oberen Höhenreserve wird für die horizontale Achse `A_y−B_y≥0` verlangt.
Bei a≥0 gilt der ursprüngliche Beweis. Bei a≤0 ist h_A=(c_A−s_A)/2 und
der horizontal abgezogene Betrag minus 1 gleich

`(c_A+1/c_A)/2−1 +tan θ_A[−c_A/2+(c−k)/2−(A_y−B_y)]≥0`.

Der erste Summand ist nichtnegativ. Die eckige Klammer ist negativ, denn
c−k≤1/3, A_y−B_y≥0 und c_A>999/1000; tan θ_A≤0.
Für die Blockachse v_B ist der neue minimale Stützwert minus dem alten mindestens

`a/(1+a²) [c−2k−a(c+2k)]≥0`.

Es gelten `3c/4≤k≤4c/3`; somit ist für a≤0 die Klammer höchstens
`c[−1/2+(1+8/3)/100]<0`. Beide Achsen bleiben getrennt.
Die Endpunktpose ist wieder `(T−1/2,A_y,0)`.

## Erweiterter Bereich bis 17/100

**BEWIESEN.** Die Typen `axis_pair_normalform_v4`,
`upper_left_corner_normalform_v3` und `right_wall_axis_normalform_v3` ersetzen
in den drei signierten Definitionen die Grenze 1/100 durch 17/100.
Bei der Paarersetzung wird außerdem C_y≤4/5 statt C_y≤3/5 verlangt.
Alle übrigen Voraussetzungen, insbesondere die jeweiligen Normalkegel und
universellen Abstände, bleiben bestehen.

Bei der Paarersetzung sind die benötigten Steigungskoeffizienten weiterhin
positiv: |tan θ_o|≤3400/9711<1/2 und cos θ_A−2|sin θ_A|≥2911/10289>0.
Die zwölf Bernsteinpolynome werden mit den neuen Grenzen rekonstruiert; ihre
284 Koeffizienten sind nichtnegativ. Datei
`data/wide_signed_axis_pair_dominance_constants.json`, SHA-256
`e87097c0595ef1394c9dbbf36ee4a3448b4398634ae4f71da415df4089c56637`.
Beide unabhängigen Prüfer bestätigen sie und binden den neuen Konstantentyp
`signed_axis_pair_dominance_constants_v2` ausdrücklich an Normalform v4.

An der oberen linken Ecke gilt weiterhin cos θ−2|sin θ|>0 sowie
1−3|t|≥49/100>0. Die beiden Vorzeichenargumente oben gelten daher unverändert.

An der rechten Wand wird die Höhenreserve mit
cos_min=9711/10289 berechnet. Bei a≥0 ist die Blockstützklammer mindestens
c[1−(17/100)(1+8/3)]=113c/300>0. Bei a≤0 ist die entsprechende Klammer
höchstens c[−1/2+(17/100)(1+8/3)] zunächst eine zu grobe Schranke. Verwendet
man direkt r=k/c≥3/4, lautet sie
c[1+|a|−2r(1−|a|)]≤c[−1/2+(5/2)(17/100)]=−3c/40<0.
Dies berücksichtigt die Korrelation der zwei Terme und beweist die benötigte
Nichtnegativität auch im größeren Bereich. Die horizontale negative Klammer
ist höchstens −cos_min/2+1/6<0, weil die untere Höhendifferenz null bleibt.
Die Endpunktpose und freie Kompositionssemantik ändern sich nicht.
