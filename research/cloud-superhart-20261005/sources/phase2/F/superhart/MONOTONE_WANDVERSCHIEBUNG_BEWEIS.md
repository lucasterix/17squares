# BEWIESEN: Wandverschiebung entlang vorhandener Trennachsen

Betrachte einen freien rationalen Kasten für n Einheitsquadrate im Behälter
[0,T]². Zwei bezeichnete Quadrate A und C haben Halbwinkel t_A,t_C in
[−1/100,1/100]. Alle anderen Halbwinkel liegen in [−1/2,1/2]. Für jedes
Quadrat bleiben Winkel und Form während der folgenden Bewegung unverändert.

In einer hypothetischen Packung setze φ=max(θ_A,θ_C). Da die Winkel hier
nahe null liegen, gilt t_φ=max(t_A,t_C), cos φ>0. Sei

    h_A=(|cos θ_A|+|sin θ_A|)/2,
    d=y_A−h_A≥0,
    z_A'=z_A+d(tan φ,−1).

Das Quadrat A berührt danach die Bodenwand. Es wird ausschließlich verschoben;
keine Neigung wird festgesetzt und keine Kontaktannahme wird vorausgesetzt.
Die Verschiebung eines Quadratmittelpunkts innerhalb des eigenen ursprünglichen
Klassenkastens ist nicht erforderlich: Der neue Kasten darf die berechnete
kleine horizontale Erweiterung enthalten.

## 1. Bewegungshülle und Behälter

Für |t|≤1/100 gilt 1/2≤h(t)≤1/2+|t|. Setze e=max(|t_A|,|t_C|) über beide
Anfangsintervalle. Dann

    |d tan φ|≤max(0,y_A^hi−1/2) · 2e/(1−e²)=s.

Die gesamte Bewegung liegt deshalb in der Zentrumhülle
[x_A^lo−s,x_A^hi+s]×[1/2,y_A^hi] bei unverändertem Winkelintervall. Der
Endpunkt liegt zusätzlich in y∈[1/2,1/2+max|t_A|]. Die beiden seitlichen
Wände bleiben frei, wenn die erweiterte x-Hülle in
[1/2+max|t_A|,T−1/2−max|t_A|] liegt. Die obere Wand bleibt frei, wenn
1/2+max|t_A|<T/2. Diese Voraussetzungen sind rational zu prüfen.

## 2. Nichtüberschneidung mit jedem anderen Quadrat

Für jeden Nachbarn B wird eine der folgenden vollständigen Begründungen geprüft.

* **Universeller Abstand der Bewegungshülle:** Für jede Quadratneigung ist
  der achsenparallele Halbausgriff h≤sqrt(2)/2<71/100 und hier außerdem
  h≤1/2+max|t|. Ein nichtnegativer x- oder y-Abstand der beiden Zentrumhüllen
  nach Abzug dieser Halbausgriffe trennt die Quadrate während der ganzen Bewegung.
* **Alle noch möglichen Trennachsen sind monoton:** Für die ursprüngliche
  Box werden alle acht gerichteten Trennachsen geprüft. Eine Achse darf nur
  entfernt werden, wenn mindestens eines ihrer notwendigen Eckpolynome eine
  strikt negative rationale Obergrenze besitzt. Für jede nicht entfernte
  Achse wird gezeigt, dass ihre Trennmarge während der Bewegung nicht abnimmt.

Für einen Einheitsnormalenvektor u(θ)=(cos θ,sin θ) bzw.
v(θ)=(−sin θ,cos θ) gelten

    u(θ)·(tan φ,−1)=sin(φ−θ)/cos φ,
    v(θ)·(tan φ,−1)=−cos(θ−φ)/cos φ.

Der Nenner ist positiv. In Halbwinkelvariablen sind die relevanten Zähler

    S=2(t_φ−t)(1+t t_φ),
    C=(1−t²)(1−t_φ²)+4t t_φ.

Ihre Vorzeichen werden durch vollständige rationale Intervallhüllen der
verschobenen Polynome geprüft. Ob das bewegte Quadrat Eigentümer der Achse
oder ihr gegenüberliegendes Quadrat ist, bestimmt das Vorzeichen der
Änderung; beide Prüfer rekonstruieren dies aus dem Achsenindex.

Für den bezeichneten Begleiter C ist zusätzlich die folgende abhängige
Schranke zulässig: Es bleiben ausschließlich horizontale u-Achsen mit
Änderungszähler +S übrig, deren Eigentümer A oder C ist. Dann t_φ≥t und
1+t t_φ>0, also S≥0. Dies benutzt die Definition φ=max(θ_A,θ_C), keine
unabhängige Intervallannahme über φ. Auch hier müssen sämtliche anderen
Achsen exakt ausgeschlossen werden.

In jeder ursprünglichen Packung besitzt jedes Paar mindestens eine gültige
Trennachse. Eine exakt ausgeschlossene Achse kann nicht diese Achse sein.
Jede verbliebene gültige Achse bleibt nach den genannten Rechnungen gültig.
Somit bleibt die Familie während der Bewegung und am Endpunkt eine Packung.

## 3. Zertifikatsdefinition und Schluss

`monotone_wall_push_v1` ist eine notwendige Normalform, **kein geschlossenes
Blatt**. Sie bindet den freien Ausgangskasten durch SHA-256, bezeichnet A,C
und speichert die Bewegungshülle, horizontale Erweiterung, sämtliche
Paarbegründungen und den notwendigen Endpunktkasten. Python und JS erzeugen
die Trennpolynome, Achsenverwerfungen, Ableitungszähler und Hüllen unabhängig
neu. Jede mögliche Achse muss behandelt sein.

`wall_push_poly_cover_v1` bindet diese Normalform und einen vollständig
geschlossenen freien Geometriebeleg für einen Kasten, der den gesamten
Endpunktkasten enthält. Eine Packung im Ausgangskasten ergäbe nach dem
obigen Lemma eine Packung im ausgeschlossenen Endpunktkasten: Widerspruch.
Damit ist der freie Ausgangskasten ausgeschlossen. Der Körper darf durch
eine gemeinsame D4-Isometrie übertragen und als Produktkarte verwendet werden.

Bei einer Acht-Quadrate-Unterpackung werden ausschließlich deren sieben
Nachbarn des bewegten Quadrats geprüft. Die neun ausgelassenen Quadrate
brauchen bei dieser Bewegung nicht erhalten zu bleiben: Bereits eine
hypothetische ursprüngliche Unterpackung würde die unmögliche neue
Unterpackung liefern. Ein ganzer Klassenknoten erfordert weiterhin die
vollständige exakte Überdeckung aller physischen Bildbelegungen und den
Baum-Replay; die Normalform allein behauptet keinen solchen Abschluss.
