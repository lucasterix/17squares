# Eckquadranten, Wandwinkel und exakte Trennoptionen

## Obere linke Ecke im ganzen Südostquadranten

**BEWIESEN.** Sei C ein beliebiges Einheitsquadrat in [0,T]² mit
Halbwinkelparameter t∈[−1/2,1/2]. Es kann durch das achsenparallele C′ mit
Mittelpunkt (1/2,T−1/2) ersetzt werden, wenn jeder andere Nachbar entweder
universell von C′ getrennt ist oder jede verbleibende ursprüngliche Trennoption
von C nach B eine Normale im Südostquadranten wx≥0, wy≤0 besitzt.
Die Normale darf zu C oder B gehören; mehrere Optionen sind zulässig.
Der Zertifikatstyp ist `upper_left_corner_quadrant_normalform_v1`.

Schreibe c=cos θ>0, s=|sin θ|, h=(c+s)/2. Wände liefern C_x≥h und
C_y≤T−h. Für e_x gilt max_C x≥2h≥1 und für −e_y gilt
max_C(−y)≥−T+2h≥−T+1. Die einzige weitere Ecknormalenrichtung im
Südostquadranten ist w=(s,−c) bei θ≥0 oder w=(c,−s) bei θ≤0.
Für beide Richtungen beträgt der alte Quadratstützradius genau 1/2.
Gegenüber dem neuen südöstlichen Eckpunkt (1,T−1) bleibt mindestens

(c+s)h+1/2−(c+s) = (c+s−1)²/2 ≥0.

Wie im Paarlemma zerfällt der ganze Quadrant in zwei Normalkegel; in jedem ist
die alte Stützfunktion linear. Nichtnegative Kombinationen der Randnormalen
beweisen max_C w·x≥max_C′ w·x für alle Südostnormalen. Die tatsächlich
benutzte ursprüngliche Trennnormale erhält somit die Trennung. Universelle
Abstände decken die übrigen Paare ab. C′ liegt für T≥1 im Behälter.
Dies ist eine notwendige lokale Normalform, kein unabhängiger Ausschluss.

## Quadratischer Ausschluss einer gerichteten Trennoption

**BEWIESEN.** Eine Quadratnormale ist ein Einheitsvektor. Das eigene Quadrat
hat Stützradius 1/2, das andere mindestens 1/2: Für den relativen Winkel gilt
(|cos ψ|+|sin ψ|)/2≥1/2, weil die Summe der Quadrate eins ist. Eine Trennoption
verlangt daher n·(z_other−z_owner)≥1.

Für jede der vier Ecken (dx,dy) der äußeren Zentrendifferenzbox und t im
Eigentümer-Winkelintervall wird (1+t²)(n·delta−1) geprüft. Für n=σu ist dies

(σdx−1)+2σdy t−(σdx+1)t²,

für n=σv dagegen

(σdy−1)−2σdx t−(σdy+1)t².

Das Maximum eines quadratischen Polynoms auf einem rationalen Intervall liegt
an einem Endpunkt oder, bei negativem quadratischem Koeffizienten, am inneren
Scheitel −b/(2a). Alle Kandidaten und Werte sind rational. Sind sämtliche
vier Maxima strikt negativ, ist die Option über der ganzen Posebox unmöglich.
Die Beschränkung auf vier Ecken ist zulässig, weil der Ausdruck für festes t
linear in dx,dy ist. Der Nenner 1+t² ist strikt positiv.

`unit_projection_options.py` und `unit_projection_options.js` rekonstruieren
alle Koeffizienten, Scheitel und Maxima unabhängig. Wo dieses Argument nicht
schließt, bleibt der vorhandene vollständige rationale Taylor-Test verwendbar.
Der Nachweis ist exakt und benötigt keinen Float-Solver.

## Bedingte Quadrantenrichtung bei beiden Neigungsvorzeichen

**BEWIESEN.** Eine gerichtete +u-Normale gehört zum Nordostquadranten nur für
t≥0, zum Südostquadranten nur für t≤0. Eine +v-Normale gehört zum
Nordostquadranten nur für t≤0; −v gehört zum Südostquadranten nur für t≥0.
Der andere Komponentenfaktor 1−t² ist im erlaubten Bereich strikt positiv.

Enthält das Eigentümerintervall die falsche Winkelhälfte, rekonstruiert der
Prüfer die vollständige ursprüngliche Trennoption auf genau dieser Hälfte,
einschließlich t=0. Der quadratische oder rationale Taylor-Optionstest muss
die betreffende Option dort ausschließen. Deshalb kann eine tatsächlich
verwendete ursprüngliche Option nur auf der guten Hälfte gelten und hat dort
die erforderliche Quadrantennormale. Der Beleg speichert das eingeschränkte
Winkelintervall sowie sämtliche acht Optionen mit Ausschlussdaten. Der
verwendete Halbintevalltest ist hinreichend; ein nicht ausgeschlossener Fall
bleibt offen und wird nicht als Quadrantenhypothese angenommen.

## Notwendige Winkelbeschränkung durch Wände

**BEWIESEN.** `wall_angle_restriction_v1` beschränkt ausgewählte freie
Quadrat-Winkelintervalle auf [−e,e], 0<e<1/2, wenn der Wandeinschluss diese
Beschränkung erzwingt. Es verändert keine Stellung.

Für jedes enthaltene Quadrat gilt h(|t|)≤H, wobei H eine der vier äußeren
Schranken x_max, T−x_min, y_max, T−y_min ist. Im gesamten Bereich |t|≤1/2
gilt h(r)=(1−r²+2r)/(2(1+r²)). Die Differenz zum gewählten H hat positiven
Nenner und Zähler

q(r)=1−2H+2r−(1+2H)r².

Für H≥0 ist q konkav. Im verwendbaren Fall q(e)>0 und q(1/2)>0 liegt q
auf [e,1/2] oberhalb der positiven Endpunktsehne. Somit ist h(r)>H für
r≥e unmöglich und jede tatsächliche Packung liegt im engeren Winkelkasten.
H ist wegen Wandeinschluss nichtnegativ; der Prüfer muss H≥0 ausdrücklich
prüfen. Intervalle, die nach Einschränkung leer wären, werden nicht in eine
Normalform mit negativen Radien umgedeutet, sondern bleiben separat auszuschließen.

Python und JS rekonstruieren die gewählte Wand, H, beide q-Endpunkte sowie
den engeren Kasten. SHA-256 bindet Quelle und Endpunkt. Erst ein gesondert
geschlossener Endpunktbeleg liefert zusammen mit diesen notwendigen Schritten
einen Ausschluss. Die Typen sind in `normalform_poly_cover_v1` komponierbar.

### Exakte Unterteilung der falschen Winkelhälfte

**BEWIESEN.** Schließt der hinreichende Optionstest auf der ganzen falschen
Hälfte nicht, darf diese Hälfte bis zu vier Ebenen rational halbiert werden.
Der Beleg enthält die geordneten, lückenlos aneinander anschließenden geschlossenen
Teilintervalle und je einen vollständigen Optionstest, der die betreffende
Option ausschließt. Ihre Vereinigung ist die ganze falsche Hälfte; gemeinsame
Endpunkte werden in beiden Nachweisen erfasst. Damit gilt derselbe Ausschluss
auf der Vereinigung. Bei einem nicht ausgeschlossenen Teilintervall verwirft
der Konstruktor die Quadrantenhypothese. Python und JS rekonstruieren die
Unterteilung und alle Optionstests unabhängig. Bestehende Einintervallbelege
bleiben unverändert; diese Erweiterung wird nur bei unzureichendem erstem Test
benutzt. Es entstehen keine Zählkinder des Klassenprofils.
