# Neigungsabhängige Wandkapazität mit zwei Eckquadraten

**BEWIESEN.** Alle folgenden Grenzen sind rationale notwendige Bedingungen.
Das ist eine Vier-Quadrate-Regel, kein Ausschluss einer ganzen Wurzel.

Setze T=4675530093604551/10^15 und D=4/5. Vier Einheitsquadrate seien
in [0,L]² enthalten, L≤T. Ihre Zentren liegen im unteren Wandstreifen
y≤D. Zwei Endquadrate A,B liegen bei x_A≤D und x_B≥L−D;
ihre reduzierten Halbwinkelparameter erfüllen |t_A|,|t_B|≤1/100.
Zwei weitere Quadrate P,Q liegen dazwischen, mit
D<x_P≤x_Q<L−D und 2/5≤|t_P|,|t_Q|≤20711/50000.

**Satz:** Eine solche Viererbelegung ist unmöglich. Daher liegt zwischen
diesen beiden achsennahen Eckquadraten höchstens ein Wandquadrat aus
dem angegebenen hohen Neigungsband.

## Beweis

1. Jeder Mittelpunkt hat x,y∈[1/2,L−1/2]. Für die hohen Winkel ist
   h(t)=(1−t²+2|t|)/(2(1+t²))≥41/58. Die Funktion hat im positiven
   Band nur ein inneres Maximum; der kleinere Endwert ist h(2/5)=41/58.
   Daher |y_P−y_Q|≤D−41/58=27/290. Alle Komponenten ihrer beiden
   Seitenrichtungen sind betragsmäßig höchstens m=21/29: cos θ
   erreicht am linken Bandende diesen Wert, sin θ bleibt darunter.

2. Für zwei nicht überlappende Einheitsquadrate gibt es eine trennende
   Seitenrichtung eines der beiden Quadrate. Der notwendige Abstand in
   dieser Einheitsrichtung ist ρ=(1+|cos δ|+|sin δ|)/2≥1.
   Daher 1≤m((x_Q−x_P)+27/290). Folglich

       x_Q−x_P ≥ 29/21−27/290 = 7843/6090.

3. Für ein achsennahes und ein hoch geneigtes Quadrat ist der
   Halbwinkelbetrag ihrer relativen Orientierung in [1/3,1/2].
   Dies folgt aus t_rel=(t_high−t_frame)/(1+t_high t_frame):
   sein Betrag ist mindestens (2/5−1/100)/(1+(2/5)(1/100))=195/502>1/3
   und höchstens (20711/50000+1/100)/(1−(20711/50000)(1/100))<1/2.
   In diesem Intervall gilt |cos δ|+|sin δ|≥7/5, denn nach Multiplikation
   mit 5(1+t_rel²) ist dies die Ungleichung
   −2+10|t_rel|−12t_rel²≥0, deren Nullstellen 1/3 und 1/2 sind.
   Somit ρ≥6/5.

4. Im gesamten Wandstreifen ist |Δy|≤3/10. Die fast horizontale
   Seitenrichtung des Endquadrats hat |n_x|≤1 und |n_y|≤1/50.
   Eine Trennung in dieser Richtung verlangt
   Δx≥6/5−(1/50)(3/10)=597/500. Seine andere Richtung verlangt
   (1/50)Δx+3/10≥6/5 und damit eine noch größere Distanz.
   Für eine Seitenrichtung des hohen Quadrats gilt
   |n_x|,|n_y|≤21/29. Dann verlangt Trennung
   Δx≥(6/5)/(21/29)−3/10=19/14>597/500.
   Also sind insbesondere x_P−x_A und x_B−x_Q mindestens 597/500.

5. Addition und Containerbreite liefern den Widerspruch

       L−1 ≥ x_B−x_A
           ≥ 2(597/500)+7843/6090
           > T−1 ≥ L−1.

   Die letzte strikte Marge ist exakt
   194172994828441/609000000000000000 > 0.

Die Richtungsvorzeichen sind im Beweis beliebig; insbesondere gilt die
Regel bei gemischten positiven und negativen Neigungen. Eine gemeinsame
D4-Transformation überträgt sie auf jede Containerwand.

## Zertifikats- und Anwendungspflicht

Die vier Quadrate müssen verschieden sein. Ein neues Regelblatt oder
eine Zählzeile muss die beiden Endquadrate, ihre Winkelbänder, die
Wandzugehörigkeit und die strikte Reihenfolge aus den Klassen bzw.
ihren physischen D4-Bildern belegen. Ohne diesen Bindungsnachweis wird
die Regel nicht zum Ausschluss eines Knotens verwendet. Der Mac-Zensus
oder eine Beinahe-Packung genügt dazu nicht.
