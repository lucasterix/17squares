# BEWIESEN: Eckquadrate dürfen an mindestens einer Wand liegen

## Normalform

Unter den Profilvoraussetzungen von `ECK_BEGRADIGUNG_BEWEIS.md` darf man zusätzlich
fordern, dass jedes Eckquadrat mindestens eine seiner beiden Eckwände berührt.
Zuerst werden alle Neigungen über tan(|θ|/2)=9/50 wie dort bewiesen begradigt.
Für die übrigen Quadrate wird eine gemeinsame Bewegung ihres Zentrums um
−t(1,1) durchgeführt, bis min(x,y)=h(θ)=(cos θ+sin θ)/2 erreicht ist.
Nur dieses eine Quadrat bewegt sich. Die folgende Facettenrechnung beweist,
dass es dabei kein anderes Einheitsquadrat treffen kann.

Die Klassenanzahlen und alle übrigen Quadratstellungen bleiben erhalten.
Wie beim Begradigen muss die ursprüngliche Eckklasse die neue Stellung
enthalten. Für die fünf ursprünglichen Testprofile gilt dies; engere geteilte
Eckklassen sind damit nicht automatisch erfasst.

## Minkowski-Facetten und Eintrittsrichtung

Schreibe Q für den um sein Zentrum symmetrischen Quadratkörper mit Neigung
θ≥0 und R für einen anderen Körper mit Neigung φ∈[−π/4,π/4]. Beide haben
Seitenlänge eins. Ein Innenüberlappen liegt genau dann vor, wenn die
Zentrendifferenz d=z_R−z_Q im Inneren des Minkowski-Polygons K=Q+R liegt.
Die Bewegung von Q nach −(1,1) bewegt d nach +(1,1).

Eine Gerade in dieser Richtung kann von außerhalb nach innen nur über eine
Facette mit äußerer Normale n gelangen, für die n_x+n_y<0 gilt. Normalsumme
null lässt die betreffende Ungleichung unverändert; positive Summe entfernt
von der Facette. Dies gilt auch beim Eintritt über einen Polygonvertex:
mindestens eine seiner anliegenden aktiven Facetten müsste negative Summe
haben. Es reicht deshalb, sämtliche solchen Facetten im zulässigen
Zentrendifferenzgebiet auszuschließen.

Setze C=cos θ, S=sin θ, c=cos|φ|, s=sin|φ|, h_Q=(C+S)/2,
h_R=(c+s)/2. Während der Bewegung bleibt z_Q,x,z_Q,y≤4/5. Wegen
Behältereinschluss gilt deshalb d_x,d_y≥h_R−4/5≥−3/10.

Bei tan(θ/2)≤9/50 gilt C−S>1/2: Nach Multiplikation mit 1+u² reduziert sich
das auf 1−4u−3u²>0, dessen Minimum im ganzen Intervall am rechten Ende liegt
und dort 457/2500 beträgt. Ferner c≥1/√2>7/10 und h_Q,h_R≥1/2.

## Alle Facetten mit negativer Normalsumme

1. **Zwei negative Normalenkomponenten.** Ihre Projektion auf jede zulässige
Zentrendifferenz ist höchstens (3/10)(|n_x|+|n_y|)≤9/20. Die
Minkowski-Stützweite jeder Quadratnormalen beträgt mindestens eins. Eine solche
Facette kann also im zulässigen Gebiet nicht liegen.

2. **Q-Normale (S,−C), φ≥0 und φ≤θ.** Der maximale y-Wert auf der
Q-Stützfacette ist −(C−S)/2; der R-Stützpunkt hat y=−(c−s)/2. Daher ist auf
der Minkowski-Facette
d_y≤−(C−S+c−s)/2. Gegen die notwendige untere Schranke h_R−4/5 bleibt
höchstens 4/5−c−(C−S)/2≤−3/20.

3. **Q-Normale (S,−C), φ>θ oder φ<0.** Der maximale y-Wert des
R-Stützpunkts ist −h_R. Für φ<0 ist dabei θ+|φ|<π/2, so dass das Vorzeichen
des zweiten Skalarprodukts stimmt. Es folgt
d_y≤−(C−S)/2−h_R. Die Differenz zur zulässigen unteren Schranke ist
höchstens 4/5−2h_R−(C−S)/2≤−9/20.

4. **R-Normale (s,−c), φ≥0 und θ≤φ.** Das Maximum von y auf der
R-Stützfacette ist −(c−s)/2, der Q-Stützpunkt hat y=−(C−S)/2. Der Abstand
zur zulässigen Schranke ist wieder höchstens −3/20.

5. **R-Normale (s,−c), φ≥0 und θ>φ.** Der Q-Stützpunkt hat y=−h_Q.
Damit ist die Schrankenabweichung höchstens 4/5−c−h_Q≤−2/5.

6. **R-Normale (−c,s), φ<0.** Nun benutzt man x statt y. Das maximale x
der R-Stützfacette ist −(c−s)/2; der Q-Stützpunkt hat x=−h_Q, da
θ+|φ|<π/2. Die Abweichung ist ebenfalls höchstens −2/5.

Dies ist die vollständige Liste: Bei positiver kanonischer Neigung hat ein
Quadrat außer seiner Normalen mit zwei negativen Komponenten genau die
gemischte negative-Summen-Normale (sin θ,−cos θ); bei negativer Neigung ist
es (−cos|θ|,sin|θ|). Normalsumme null erfordert keinen Ausschluss.
Bei gleichen Neigungen kann der zweite Stützkörper ebenfalls eine Facette
haben; ihre maximalen Koordinaten sind genau die angegebenen Grenzwerte.

Alle möglichen Eintrittsfacetten sind somit strikt außerhalb des erlaubten
Zentrendifferenzgebiets. Die diagonale Bewegung erhält die Packung bis zum
Wandkontakt. Diagonalspiegelung behandelt negative Eckneigungen, D4 behandelt
die übrigen Ecken. Nacheinander angewendet bleiben sämtliche Eckquadrate in
der beschriebenen Normalform.

## Exakte Konstanten und Verwendung im LP

`data/corner_contact_constants.json` bindet den vorherigen exakten
Begradigungsbeweis und speichert alle fünf rationalen Koordinatenabweichungen.
Python und JS rekonstruieren sie unabhängig. Die algebraische Facettenherleitung
steht oben; der Konstanten-Replay allein ist keine eigenständige Prüfung des
Trennachsensatzes oder des kontinuierlichen Bewegungsarguments.

Für einen nativen Winkelteil [a,b]⊆[0,9/50] ist h monoton. Jede normalisierte
Eckstellung liegt somit in einer der zwei äußeren Boxen
[h(a),h(b)]×[0,4/5] oder [0,4/5]×[h(a),h(b)]. Beide werden bepreist und ihr
Minimum genommen. Das erhält die Winkel-/Lagekopplung. Ein späterer exakter
Blattprüfer muss beide vollständigen Stückketten und den vorgeschalteten
Normalisierungsschritt speichern; ein einzelner ungeänderter Standardkasten
würde diese Semantik nicht ausdrücken.
