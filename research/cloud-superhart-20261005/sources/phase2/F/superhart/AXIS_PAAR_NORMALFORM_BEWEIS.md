# Gemeinsame Achsenersetzung eines Eck- und Wandquadrats

**BEWIESEN.** Das folgende Lemma ist eine notwendige lokale Normalform. Es
schließt allein weder sein Ausgangsfenster noch einen Klassenprofilknoten.
Alle Quadratwinkel bleiben unabhängig. Keine Burns-Kontakte werden vorausgesetzt.

## Voraussetzungen und Aussage

Einheitsquadrate liegen ohne innere Überschneidungen in `[0,T]²`, `T≥2`.
C ist ein Quadrat nahe der unteren linken Ecke; A sein rechter Wandnachbar.
Ihre Halbwinkelparameter sind `c,a∈[0,1/100]`. Als mögliche Trennachsen des
Paars C,A verbleiben ausschließlich `u_C` von C nach A und `−u_A` von A nach C.
Für jeden anderen Nachbarn B wird rational eines der folgenden Argumente geprüft:

1. Das neue Quadrat C′ mit Mittelpunkt `(1/2,1/2)` und Winkel 0 ist über x oder
   y universell von B getrennt.
2. Das neue Quadrat A′ mit Mittelpunkt `(3/2,1/2)` und Winkel 0 ist entweder
   ebenfalls universell von B getrennt, oder die einzige mögliche ursprüngliche
   Trennachse von A,B ist `−v_B` von B nach A und `t_B∈[−1/2,0]`.

Dann kann man C,A gleichzeitig durch C′,A′ ersetzen. Die resultierende Packung
liegt weiterhin im Behälter. Die übrigen Quadrate bleiben unverändert. C′ und A′
berühren sich an der Geraden x=1. Dieses Lemma wird auf eine Unterpackung
angewendet; die weggelassenen Quadrate müssen nach der Ersetzung nicht erhalten
bleiben. Existenz einer Gesamtpackung impliziert vorher Existenz ihrer Unterpackung.

## Analytischer Beweis der Stützdominanz

Schreibe `ca=(1−a²)/(1+a²)`, `sa=2a/(1+a²)` und entsprechend `cc,sc`.
Die Achsenprojektion eines kleinen positiv geneigten Quadrats hat Halblänge
`h_A=(ca+sa)/2`, bzw. `h_C=(cc+sc)/2`. Behältercontainment gibt
`A_y≥h_A`, `C_x,C_y≥h_C`.

Für eine der zwei möglichen horizontalen Trennachsen mit Eigentümer o∈{A,C}
ist die relative Halblänge

`h_rel=(cos(θ_A−θ_C)+|sin(θ_A−θ_C)|)/2`.

Die Trennung ergibt, da `cos θ_o>0` und `tan θ_o≥0`,

`A_x ≥ h_C + tan θ_o(h_C−A_y) + (1/2+h_rel)/cos θ_o`.

Setze `X_min=h_C+tan θ_o(h_C−h_A)+(1/2+h_rel)/cos θ_o`.
Sei `w=(wx,wy)` mit `wx≥0`, `wy≥wx/2`. Weil
`tan θ_o≤2(1/100)/(1−1/10000)<1/2`, darf im Ausdruck
`wx A_x+wy A_y` der Wert `A_y` durch `h_A` nach unten abgeschätzt werden.
Beide Skalarprodukte `w·u_A,w·v_A` sind nichtnegativ. Damit ist die rechte
obere Ecke eine maximierende Ecke und

`max_A w·x ≥ wx[X_min+(ca−sa)/2] + wy(ca+sa)`.

Für A′ gilt `max_A′ w·x=2wx+wy`. Die Differenz ist mindestens

`wx[ X_min+ca−5/2 ] + (wy−wx/2)(ca+sa−1)`.

Der zweite Summand ist nichtnegativ, denn
`ca+sa−1=2a(1−a)/(1+a²)≥0`. Die nächste exakte Bernsteinrechnung zeigt
`X_min+ca−5/2≥0`. Folglich gilt `max_A′ w·x≤max_A w·x`.

Für die nicht universell getrennten Nachbarn wählen wir `w=v_B`. Mit
`t_B∈[−1/2,0]` gilt `wx=−2t_B/(1+t_B²)≥0` und
`wy−wx/2=(1−t_B²+t_B)/(1+t_B²)≥0`, da der Zähler auf diesem Intervall
mindestens 1/4 ist. Die ursprüngliche Achse `−v_B` gibt
`min_B w·x≥max_A w·x≥max_A′ w·x`. Damit bleiben A′,B getrennt.

Die universellen Abstände schließen alle übrigen Paare einschließlich C′,B.
C′,A′ liegen für `T≥2` im Behälter. Das beweist die Aussage.

## Exakte Bernsteinrechnung

Es gibt vier Fälle: Eigentümer o=A oder C und a≥c oder a≤c. Setze
`s=min(a,c)`, `d=|a−c|`. Für die benötigten Parameter gilt `s,d∈[0,1/100]`.
Dieses Rechteck vergrößert den tatsächlichen Bereich; dort bleiben sogar
`a,c≤1/50`, also alle benutzten Nenner positiv.

Definiere `Da=1+a²`, `Dc=1+c²`, `Ca=1−a²`, `Cc=1−c²`,
`Ha=Ca+2a`, `Hc=Cc+2c`, `ko=1−o²`, `Do=1+o²` und

`rel=Ca Cc+4ac+2|a−c|(1+ac)`.

Nach Multiplikation mit dem positiven Nenner `D=2 Da Dc ko` wird
`X_min+ca−5/2` zum Polynom

`N=Hc Da ko+2o Hc Da−2o Ha Dc+(Da Dc+rel)Do+2Ca Dc ko−5Da Dc ko`.

Beide Prüfer bauen dieses Polynom unabhängig auf. Für jeden der vier Fälle
bilden sie sämtliche Bernstein-Koeffizienten auf dem Rechteck `[0,1/100]²`:

`b_ij=Σ_{p≤i,q≤j} N_pq e^(p+q) binom(i,p)/binom(m,p) binom(j,q)/binom(n,q)`.

Alle insgesamt 112 rationalen Koeffizienten sind nichtnegativ. Die
Bernstein-Basispolynome sind nichtnegativ und summieren sich zu 1; daher N≥0.
`data/axis_pair_dominance_constants.json` enthält die Rechnung, ohne numerische
Toleranzen oder externe Solver als Beweisvoraussetzung.

## Zertifikat und Formalisierung

`axis_pair_normalform_v1` bindet den freien Ausgangskasten und das
Konstantenzertifikat mit SHA-256. Beide Prüfer rekonstruieren unabhängig:
alle acht ursprünglichen Achsenoptionen, rationale Taylor-Obergrenzen zum
Ausschluss unmöglicher Optionen, alle universellen Abstände und den Endpunktkasten.
Die universelle Halblängenobergrenze ist `min(1/2+max|t|,71/100)`;
`71/100>sqrt(2)/2`, rational durch Quadrieren geprüft.

Dieser Typ bedeutet ausschließlich notwendige Normalform. Erst ein separat
vollständig geprüfter Ausschluss des Endpunktkastens erlaubt ein Ausschlussblatt
`axis_pair_poly_cover_v1`. Ein Lean-Beweis benötigt das obige Stützlemma,
die vier polynomialen Nichtnegativitätsbelege und die bereits verwendete
Separating-Axis-Semantik. Keine neue empirische Regel wird als gültig eingeführt.

## Variante mit positiv geneigtem Nachbarn

**BEWIESEN.** In `axis_pair_normalform_v2` darf ein kritischer Nachbar auch
`t_B∈[1/4,1/2]` haben, sofern seine einzige mögliche Trennachse `−u_B` von B
nach A ist. Dann ist w=u_B, wx=(1−t_B²)/(1+t_B²)>0,
wy=2t_B/(1+t_B²)≥wx/2, denn `t_B²+4t_B−1≥1/16>0` auf diesem Intervall.
Der bereits bewiesene Stützdominanzsatz gilt unverändert. Der Prüfer bindet
den jeweils verwendeten Normalenvektor und rekonstruiert seine einzige mögliche
Trennoption. Die alten v1-Belege und deren Geltungsbereiche bleiben unverändert.
