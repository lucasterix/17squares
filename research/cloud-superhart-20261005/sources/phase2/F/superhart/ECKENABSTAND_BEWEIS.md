# Besetzte Ecken erzwingen neigungsabhängige Wandabstände

**BEWIESEN.** Dieser Satz gilt global für eine tatsächliche Packung und benötigt weder eine Referenzkonfiguration noch eine lokale Karte. Es gilt `D=4/5`, und die Zentren verschiedener Einheitsquadrate haben Abstand mindestens 1. Die stärkere notwendige Distanzschranke ist `H(α−β)=(1+|cos(α−β)|+|sin(α−β)|)/2` (Trennachsenlemma; siehe `GEOMETRIE_BEWEIS.md` und g10, OCT).

## 1. Einfacher winkelunabhängiger Abstand

Ist die linke untere Ecke besetzt, liegt das Zentrum eines ihrer Quadrate A in `[1/2,D]²`. Ein anderes Quadrat B am unteren Rand hat `y_B∈[1/2,D]`, `x_B≥D`. Für `x_B≤1453/1000` wäre

`|z_B−z_A|² ≤ (1453/1000−1/2)²+(D−1/2)² = 998209/1000000 < 1`.

Dies widerspricht den disjunkten Inkreisen. Folglich ist `x_B>1453/1000`. An jeder besetzten Ecke gilt der entsprechende Abstand entlang beider angrenzenden Wände. Insbesondere haben bei **vier** Eckquadraten alle Nicht-Eck-Rahmenquadrate ein D4-Bild mit

`x∈[1453/1000,T−1453/1000]`, `y∈[0,D]`.

Begründung der Vollständigkeit: Höchstens ein Quadrat kann einer Ecke angehören (Lemma B, oder dieselbe Inkreisdistanz). Vier Eckquadrate besetzen deshalb alle vier Ecken. Die Aussage bleibt wahr bei geschlossenen statt halboffenen Rahmenboxen; die Distanzrechnung ist streng.

## 2. Neigungsabhängige Verschärfung

Setze `ω(θ)=|cos θ|+|sin θ|` und `h(θ)=ω(θ)/2`. Ein in den Behälter passendes Quadrat am unteren Rand hat Zentrumshöhe mindestens `h(θ)`. Die Winkel dürfen beliebig signiert sein. Für B gilt der stärkere Abstand

`x_B ≥ R(θ_B) := 1/2 + sqrt(((1+ω(θ_B))/2)²−9/100)`.

Die gleiche Formel gilt am anderen Ende oder einer anderen Wand nach einer **gemeinsamen** Behältersymmetrie.

### Subadditivität

**Lemma:** `ω(a+b)−1 ≤ (ω(a)−1)+(ω(b)−1)` für alle reellen Winkel.

Beweis: Auf dem Winkelkreis modulo π/2 bezeichne `d(a)∈[0,π/4]` den Abstand von a zu 0. Die Dreiecksungleichung liefert `d(a+b)≤d(a)+d(b)`. Es gilt `ω(a)−1=g(d(a))`, `g(s)=cos s+sin s−1`; g ist nichtnegativ, wachsend und konkav auf `[0,π/4]` und `g(0)=0`. Bei `d(a)+d(b)≤π/4` liefert die Konkavität `g(d(a))+g(d(b))≥g(d(a)+d(b))`. Ist ihre Summe größer, liefert die Sekante von 0 nach π/4 bereits `g(d(a))+g(d(b))≥g(π/4)≥g(d(a+b))`. Damit gilt das Lemma auch über die Winkelknicke hinweg.

### Distanzrechnung

Schreibe `h(θ_A)=1/2+q`, `h(θ_B)=1/2+p`, wobei `0≤p,q≤(sqrt(2)−1)/2<21/100`. Sei `s=D−1/2=3/10`. Wegen der Wandbedingungen gelten

`x_A≥1/2+q`, `|y_B−y_A|≤s−min(p,q)`.

Aus dem Subadditivitätslemma folgt `H(θ_B−θ_A)≥max(1,1+p−q)`. Da `x_B≥D≥x_A`, liefert die notwendige Zentrumsdistanz

`x_B ≥ 1/2+q+sqrt(max(1,1+p−q)²−(s−min(p,q))²)`.

Diese Zahl ist mindestens `1/2+sqrt(K)`, `K=(1+p)²−s²`:

- Für `q≤p` ist der Radikand `K−2q(1+p−s)`. Die gewünschte Ungleichung folgt nach Quadrieren aus `q≤2(sqrt(K)−(1+p)+s)`. Nun ist `sqrt(K)≥1+p−1/10`, da `2(1+p)/10−1/100≥s²`; die rechte Seite ist deshalb mindestens `2/5`, während `q<21/100`. Beide zu quadrierenden Seiten sind positiv.
- Für `q≥p` genügt `p+sqrt(1−(s−p)²)≥sqrt(K)`. Nach Quadrieren reduziert sich dies für `p>0` auf `2s+2sqrt(1−(s−p)²)≥2+p`. Links ist die Zahl größer als `3/5+19/10=5/2`, rechts höchstens `221/100`. Für p=0 gilt Gleichheit. Wieder sind beide Seiten positiv.

Dies beweist die behauptete Formel für jede Stellung und jede Neigung des Eckquadrats. Insbesondere darf die Eckneigung im LP vollständig frei bleiben.

## 3. Zählung nahe unbesetzten Ecken

Die Funktion R liegt zwischen `1/2+sqrt(91/100)` und `167/100`. Für die obere Schranke genügt `sqrt(2)<283/200` und

`((1+sqrt(2))/2)²−9/100 < 13675/10000 < (117/100)²`.

Jeder einzelne physische Eckflügel `[D,167/100]×[1/2,D]` enthält höchstens ein Rahmenzentrum, denn seine quadrierte Diagonale ist

`(167/100−D)²+(D−1/2)²=8469/10000<1`.

Ein Nicht-Eck-Rahmenquadrat heißt **randnah**, wenn sein Abstand entlang seiner Wand von mindestens einem Wandende kleiner als `R(θ)` ist. Ein solcher Flügel kann nach §2 nur zu einer unbesetzten Ecke gehören. Ein Quadrat kann nicht beiden Wandenden randnah sein, weil `T>334/100` gilt. Bei c besetzten Ecken gibt es `2(4−c)` verfügbare physische Flügel, jeweils mit Kapazität 1.

Alle h Quadrate der bisherigen Hug-Klassen liegen ebenfalls in diesen Flügeln (`D≤x≤D+2/5=6/5<167/100`); an besetzten Ecken sind sie nach §1 unmöglich. Wegen der Kapazität werden insgesamt mindestens h verschiedene Flügel von ihnen verbraucht. Deshalb gilt für die bisherigen Mid-Quadrate

`# randnahe Mid-Quadrate ≤ 2(4−c)−h`.

Das gilt auch für die schwächere Definition „Abstand entlang der Wand kleiner als 1453/1000“. Eine Klassensemantik mit beliebigen individuellen D4-Bildern ändert diese **physische** Zählung nicht: Das Kriterium verwendet den Abstand zum nächsten Wandende und `ω(θ)`, beides invariant unter der entsprechenden Behältersymmetrie. Eine konkrete Links-/Rechtsaufteilung im kanonischen Bild darf beliebig gewählt werden; die Summe der beiden Kinderzahlen ist beschränkt.

## 4. Genau verwendete Profilverfeinerungen

**Vier Ecken.** Ein Mid-Kasten wird mit `[1453/1000,T−1453/1000]×[0,D]` geschnitten. Zählzahl und Winkelband bleiben unverändert. Dies ist eine bewiesene notwendige Verfeinerung, kein unbegründetes Weglassen eines Lagekomplements.

**Weniger Ecken.** Der ursprüngliche Mid-Kasten wird in linken Randkasten `[6/5,1453/1000]×[0,D]`, zentralen Kasten `[1453/1000,T−1453/1000]×[0,D]` und rechten Randkasten `[T−1453/1000,T−6/5]×[0,D]` zerlegt. Alle nichtnegativen Kinderzahlen mit derselben Gesamtsumme und `n_links+n_rechts≤2(4−c)−h` werden überdeckt. Auf einer gemeinsamen Grenze kann eine beliebige Zuordnung gewählt werden. Der Distanz- und Flügelbeweis bleibt streng und gilt auch dann.

**OFFEN:** Die neigungsabhängige zentrale Domäne `x≥R(θ)`, `T−x≥R(θ)` wird erst nach gesonderter Implementierung und Prüfung verwendet. Für ihre rationale Bandapproximation kann R über die beiden Endpunkte eines Halbwinkelbands nach unten eingeschlossen werden. Jede verwendete Wurzeluntergrenze muss rational durch Quadrieren bestätigt werden; ein Floatwert reicht nicht.

Ein LP-Gewinn durch diese Verfeinerungen bleibt **NUMERISCH**, bis Gewichte, Klassenminima, Verfeinerungssemantik und vollständige Kinderüberdeckung exakt geprüft sind.

## 5. Direkte rationale Trennachsen-Abstandstabellen

Die inzwischen geprüften Tabellen sind **VERIFIZIERT-EXAKT** und strenger als die Distanzformel. `occupied_corner_band_exclusion_v1` bedeutet: Für jedes Vorzeichen der beiden Winkel, jeden Eckmittelpunkt in `[h_A,D]²` und jeden Wandmittelpunkt mit `D≤x_B≤r`, `h_B≤y_B≤D` sind die beiden Quadratinneren überlappend. Daher ist neben einer besetzten Ecke `x_B>r` notwendig. Der Prüfer behauptet keine günstige Eckneigung.

**Reduktion auf zwei Winkel (BEWIESEN).** Schreibe `Δ=z_B−z_A`, dann `Δ_x≥0`, `Δ_x≤r−h_A` und `h_B−D≤Δ_y≤D−h_A`. Eine Trennachse mit `n_x≤0` kann nicht gelten: Ihr Projektionsmaximum ist höchstens `D−1/2=3/10`, während der notwendige Support H mindestens 1 ist. Unter den übrigen Achsen sind genau die vier Kandidaten u oder eine passende vorzeichenbehaftete v-Achse von A oder B zu prüfen. Für `n_x≥0` ist ihr Projektionsmaximum

`n_x(r−h_A)+|n_y|(D−h_A)` bei `n_y≥0`,

`n_x(r−h_A)+|n_y|(D−h_B)` bei `n_y≤0`.

Es genügt für jede dieser vier Achsen, auf dem ganzen Winkelrechteck eine streng negative obere Grenze von `Projektionsmaximum−H` zu finden. Falls `n_x=0`, ist auch dieser Kandidat bereits durch die obige Schranke unmöglich.

**Rationale Polynome (BEWIESEN).** In einem Winkelvorzeichenquadranten sind `t_A,t_B` die Halbwinkelparameter, `d_A=1+t_A²`, `d_B=1+t_B²`. Die numerischen Sinus-/Cosinus-Numeratoren lauten `(1−t²,2t)`; für die Breite verwendet man `1−t²+2|t|`. Die Vorzeichen sind im jeweiligen Quadranten fest. Für die Winkeldifferenz gilt exakt

`cos(θ_A−θ_B)=(C_A C_B+S_A S_B)/(d_A d_B)`,

`sin(θ_A−θ_B)=(S_A C_B−C_A S_B)/(d_A d_B)`.

Für **jedes** `ε∈{−1,1}` ist

`H≥(1+cos(θ_A−θ_B)+ε sin(θ_A−θ_B))/2`.

Die gewählte untere Supportform muss deshalb nicht mit dem tatsächlichen Vorzeichen der Winkeldifferenz übereinstimmen. Man multipliziert `Projektionsmaximum−unterer Support` mit `d_A² d_B²>0`; dies entfernt sämtliche Nenner und ergibt je Achse zwei rationale Polynome. Die vier Projektionsmaxima, die beiden Supportzeichen und die Polynome werden von beiden Prüfern unabhängig rekonstruiert.

**Bernstein-Einschluss (BEWIESEN).** Ein Winkelrechteck wird affin auf `[0,1]²` abgebildet. Ist das Polynom dort `Σ a_kl s^k t^l` mit Gradgrenzen m,n, so lauten seine Tensor-Bernstein-Koeffizienten

`b_ij=Σ_(k≤i,l≤j) a_kl binom(i,k) binom(j,l)/(binom(m,k) binom(n,l))`.

Das folgt aus der Monomidentität `s^k=Σ_(i≥k) binom(i,k)/binom(m,k) * binom(m,i)s^i(1−s)^(m−i)`. Alle Basisfaktoren sind nichtnegativ und ihre Summe ist 1. Daher ist das Polynom auf dem Rechteck höchstens der größte b_ij. Alle Transformationen und Koeffizienten sind rationale Rechnungen. Ein Blatt schließt, wenn für jede Achse eines der beiden Supportzeichen einen streng negativen Koeffizientenmaximalwert liefert.

Die vier Ausgangsrechtecke überdecken `t_A∈[−20711/50000,20711/50000]` und beide Vorzeichen des vorgeschriebenen Betragsbands von t_B. Die Winkelnormalform jeder tatsächlichen Quadratpose wird modulo π/2 in `[−π/4,π/4]` gewählt; ihr Halbwinkelbetrag ist höchstens `sqrt(2)−1<20711/50000`. Das rationale Padding macht die Prüfung nur stärker. Jede Baumteilung muss die beiden geschlossenen Kinderrechtecke lückenlos überdecken. Strenge Blattgrenzen schließen deshalb das ganze Band, einschließlich seiner Randwinkel.

Die geprüften Werte und Hashbindungen stehen in `data/corner_band_table.json`. Für die Kombination dieser Tabellen definiert man ρ(t) als das Maximum aller anwendbaren garantierten Radien. Es gilt `1499/1000≤ρ(t)≤851/500<171/100`. Daher hat jeder physische Eckflügel `[D,171/100]×[1/2,D]` Kapazität 1 (`9181/10000<1` für seine quadrierte Diagonale). Die Zählung aus §3 gilt unverändert für „Abstand entlang der Wand bis höchstens ρ(t)“; dort darf 167/100 durch 171/100 ersetzt werden. Die beiden Wandendflügel bleiben disjunkt, weil `T>342/100`.

Die neue **zentrale Mid-Domäne** hat für jedes Winkelband die Lagegrenzen `[ρ,T−ρ]×[0,D]`, die linke und rechte Randdomäne entsprechend `[6/5,ρ]×[0,D]` bzw. `[T−ρ,T−6/5]×[0,D]`. Alle Kinderzahlen mit Randzahl höchstens `2(4−c)−h` überdecken jede tatsächliche Packung. Ein gröberes Rechenintervall, das mehrere Tabellenbänder schneidet, muss für die Zentraldomäne deren **kleinsten** Radius und für eine Randdomäne deren **größten** Radius verwenden. Diese Überapproximation ist gültig; ihre Minima werden erst als exakt bestätigt, wenn auch die Ladungsprüfung der endlichen Domänenvereinigung vorliegt.

**Finite Domänenvereinigung (BEWIESEN).** Besitzt eine Klasse mehrere bewiesene Lage-/Winkelstücke, ist das Minimum ihrer gemeinsamen Ladung das Minimum über alle Stückminima. Jedes tatsächlich zugeordnete Quadrat gehört mindestens einem Stück an. Sein Zählmultiplikator wird daher genau einmal mit diesem Klassenminimum multipliziert. Die Stückzahlen werden nicht als unabhängige Quadratzahlen aufaddiert. Dieser Kompositionssatz ist die erforderliche Semantik eines späteren Ladungsblatts über solchen Domänen.
# Ergänzung: stark geneigte Wandquadrate

**BEWIESEN, mit VERIFIZIERT-EXAKTER Abstandsvoraussetzung.** Setze
`a=193/500`, `r=8529/5000` und `φ=2 arctan(a)` (etwa 42,21°).
Die vollständige vierblättrige Winkelüberdeckung
`data/corner_band_steep.json` beweist neben jeder besetzten Ecke den Abstand
`x>r` für `|tan(θ/2)|∈[a,√2−1]`. Beide unabhängigen Prüfer bestätigen ihn.

Ein **zentrales stark geneigtes Wandquadrat** sei ein Quadrat mit Zentrum
`x∈[r,T−r]`, Wandtiefe `y≤D` und kanonischem Neigungsbetrag mindestens φ.
An jeder physischen Wand gibt es höchstens eines dieser Quadrate.

Beweis: Die halbe achsenparallele Breite beträgt
`h(θ)=(cos|θ|+sin|θ|)/2` und wächst bis 45°. Für zwei solcher Quadrate gilt
somit `|Δx|≤X=T−2r` und `|Δy|≤Y=D−h(φ)`. Jede gerichtete Trennachse ist
eine Kante eines der beiden Quadrate. Die Beträge ihrer Komponenten sind
entweder `(cos ψ,sin ψ)` oder `(sin ψ,cos ψ)`, mit `φ≤ψ≤π/4`.
Für den ersten Typ wächst die Projektionsschranke nicht mit ψ:
die Ableitung von `X cos ψ+Y sin ψ` ist negativ, weil bereits
`X sin φ>Y cos φ` und tan ψ wächst. Also ist die Projektion höchstens
`U=X cos φ+Y sin φ<1`. Für den zweiten Typ genügt
`V=(707107/1000000)X+(cos φ)Y<1`, denn
`sin ψ≤1/√2<707107/1000000` und `cos ψ≤cos φ`.
Alle Konstanten und beide strengen Ungleichungen werden mit Brüchen geprüft
(`data/steep_capacity.json` und unabhängiger JS-Bericht).
Andererseits verlangt jede gültige Trennachse mindestens
`H=(1+|cos(θ₁−θ₂)|+|sin(θ₁−θ₂)|)/2≥1`. Keine der vollständigen acht
Trennachsenoptionen kann gelten. Das beweist die Kapazität 1.

**Globale Zählfolge.** Bei c besetzten Ecken und h Hug-Quadraten liegen
höchstens `e=2(4−c)−h` Mid-Quadrate außerhalb der zentralen Abschnitte.
Denn jeder solche Randabschnitt ist ein Eckflügel: An einer besetzten Ecke
ist er durch den geprüften Eckabstand verboten; jeder verbleibende Flügel
hat Kapazität 1 und h davon sind bereits durch Hug-Quadrate besetzt.
Damit ist die Zahl aller stark geneigten Mid-Quadrate höchstens `4+e`.
Für die fünf Testknoten ergibt das 5, 5, 4, 6 und 6. In den ersten vier
Knoten muss daher mindestens ein Mid-Quadrat Neigungsbetrag unter φ haben.
Der letzte Knoten erhält keine zusätzliche Gesamtzählbeschränkung.

**LP-Zeile mit eigenem Beweis.** Eine nichtnegative Zusatzladung η auf
stark geneigte Mid-Quadrate besitzt unter diesen Klassenhypothesen die
globale Kappe `(4+e)η`. Andere Klassen erhalten diese Zusatzladung nicht.
Ein Ladungsblatt darf diese Kappe zusätzlich zum bisherigen M verwenden,
sofern seine Klassenminima die Zusatzladung über vollständige Winkelketten
berücksichtigen. Winkelzellen, die die Grenze a überschreiten, müssen
geteilt werden oder erhalten für das Minimum die kleinere Zusatzladung 0.
Die reine numerische LP-Suche ist noch kein exakt geprüftes Ladungsblatt.
