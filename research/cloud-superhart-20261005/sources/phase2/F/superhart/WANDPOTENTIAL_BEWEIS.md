# Neigungsabhängige eindimensionale Wandintervalle

## 1. Satz — BEWIESEN

Setze D=4/5. Für ein Einheitsquadrat mit kanonischem Neigungsbetrag
α∈[0,π/4] und t=tan(α/2) definiere

`h(α)=(cos α+sin α)/2`,

`q(α)=(1−sin α(D−h(α)))/(2 cos α)`

`      =(5−3t+20t²−13t³+5t⁴)/(10(1−t⁴))`.

Für beliebige zwei Quadrate in demselben geschlossenen Wandstreifen
mit Zentrumstiefe höchstens D gilt entlang der Wand

`|x_A−x_B| ≥ q(α_A)+q(α_B)`.

Folglich sind die offenen Intervalle `(x_i−q(α_i),x_i+q(α_i))`
paarweise disjunkt. Sie liegen im Behälterintervall [0,T], weil
`0<q(α)≤h(α)` gilt. Daher gilt für jede Untermenge der Wandquadrate

`Σ_i 2q(α_i) ≤ T`.

Dies ist eine globale geometrische notwendige Ungleichung. Sie verlangt
weder eine Referenzstellung noch ein festes gemeinsames Winkelband.
Sie behauptet noch keinen Ausschluss der 14 Wurzeln.

## 2. Vollständiger Trennachsenbeweis

Ordne die Neigungsbeträge α≥β, unabhängig von der Reihenfolge der Zentren.
Beide Halbbreiten sind mindestens 1/2; h wächst bis π/4. Somit gilt
`|Δy|≤Y=D−h(β)≤3/10`.

Bei gleichen Winkelvorzeichen ist der erforderliche Support
`H₀=(1+cos(α−β)+sin(α−β))/2`.
Bei entgegengesetzten Vorzeichen ist er mindestens H₀, denn

`ω(α+β)−ω(α−β)=2sin β(cos α−sin α)≥0`.

Hier liegen α+β in [0,π/2] und α−β in [0,π/4], so dass die geschriebenen
Sinus-/Cosinuswerte nichtnegativ sind. Vierteldrehungen ändern den
Quadratkörper nicht; dies deckt alle Winkelvorzeichen ab.

Setze X=q(α)+q(β). Die rationale Rechnung in §3 beweist für
γ=α und γ=β jeweils

`H₀ ≥ cos γ X+sin γ Y`.

Auch die andere Kantennormale kann nicht leichter trennen:
`cos γ≥sin γ` und `X>Y`, also

`cos γ X+sin γ Y ≥ sin γ X+cos γ Y`.

Falls `|Δx|<X`, sind sämtliche Trennachsen mit positiver
Horizontal­komponente streng unzulässig. Achsen mit nichtpositiver
Horizontal­komponente können nach einer gemeinsamen horizontalen
Spiegelung und Sortierung der Zentren höchstens Y≤3/10 projizieren,
während ihr Support mindestens 1 ist. Rein vertikale Achsen sind
ebenfalls unmöglich. Dies schließt sämtliche acht gerichteten Optionen
des Trennachsenlemmas aus. Also ist `|Δx|≥X` notwendig.

## 3. Rationale Identitäten und positive Bernsteinpolynome

Schreibe a=tan(α/2), b=tan(β/2), somit 0≤b≤a≤√2−1.
Setze `d_a=1+a²`, `d_b=1+b²`. Die beiden Differenzen aus §2 sind exakt

`G_a=(a−b)P_a(a,b)/(10 d_a²(1−b²)d_b)`,

`G_b=(a−b)P_b(a,b)/(10(1−a²)d_a d_b²)`.

Die Nenner sind positiv. Die vollständig gespeicherten Polynome P_a
und P_b haben Grad höchstens 3 in jeder Variable. Auf dem größeren
Rechteck `[0,20711/50000]²` sind ihre Bernsteinkoeffizienten sämtlich
positiv. Beide unabhängigen Prüfer rekonstruieren die ursprünglichen
rationalen Trigonometrieausdrücke, multiplizieren mit einem positiven
gemeinsamen Nenner und prüfen die Polynomidentitäten sowie sämtliche
Bernsteinkoeffizienten. Sie verwenden keine gerundeten Trigonometriewerte.
Das Padding erfüllt `(20711/50000)²+2(20711/50000)>1`.

Ferner gilt exakt

`h−q=t(13−30t+3t²)/(10(1−t⁴))≥0`.

Auch das quadratische Faktorpolynom ist auf dem Paddingintervall durch
positive Bernsteinkoeffizienten geprüft. Für q≥2/5 genügt mit
`H=20711/50000<6/13`

`N(t)−4(1−t⁴)=1−3t+20t²−13t³+9t⁴`

`                 ≥1−3t+14t²≥47/56>0`.

Damit gilt insbesondere X≥4/5>Y. Alle verwendeten Vergleichsannahmen
aus §2 sind begründet. Die echten Winkel bleiben ≤π/4; das Padding
dient ausschließlich der Polynompositivität, nicht einer falschen
Monotoniebehauptung jenseits π/4.

**VERIFIZIERT-EXAKT:** `data/wall_potential.json` und die hashgebundenen
Python-/JS-Berichte bestätigen diese algebraischen Rechnungen.
Such-/Prüfcode: `tools/wall_potential.py`,
`tools/verify_wall_potential.js`.

## 4. Endpunktverschärfung und Ladungsregeln — BEWIESEN

Für die entlang der Wand sortierten Quadrate folgt durch Summieren der
Nachbarabstände und die Behälterbedingungen

`Σ_i 2q(α_i)+(h−q)(α_erster)+(h−q)(α_letzter)≤T`.

Sind beide Ecken der Wand besetzt und alle zugewiesenen übrigen
Rahmenquadrate zwischen ihnen, sind die beiden Eckquadrate die
Endpunkte. Dann darf jeder Eckklasse die Zusatzladung h+q und jeder
anderen Rahmenklasse 2q zugeordnet werden, bei Gesamtkappe T für diese
physische Wand. Eine Eckklasse erhält diese Ladung an beiden
angrenzenden Wänden. Innenklassen können ungeladen bleiben: Der Beweis
gilt schon für die zugewiesene Rahmenuntermenge. Bei nicht besetzten
Ecken gilt die schwächere Kappe mit Ladung 2q für alle zugewiesenen
Quadrate der Wand.

Ebenso hat jedes feste s∈[0,T] die regelartige Kapazität 1:
`Tiefe≤D und |x−s|<q(α)`. Die strenge Intervallmitgliedschaft verhindert
Doppelzählungen bei berührenden Intervallen. Für einen Ladungssweep sind
vollständig eingeschlossene Winkel-/Lagezellen erforderlich; ein
numerischer Punkttrigger oder eine numerische Integralrechnung wäre
kein exaktes Hauptbaumzertifikat.

Für Lean genügen das vorhandene vollständige Trennachsenlemma,
rationale Trigonometrieidentitäten, zwei endliche positive
Bernsteinrechnungen und das elementare Intervallsummierungslemma.
Die Reichweite des gesamten Packungsbeweises bleibt OFFEN.


## 5. Konservative Winkelzellen und Punktereignis-Sweep — BEWIESEN

Für eine rationale Winkelzelle [a,b] wird der positive Zähler N des
Potentials in Bernsteinform ausgewertet. Sein kleinster Koeffizient ist
auf der Zelle eine untere Schranke; `10(1−a⁴)` ist eine obere Schranke
des positiven Nenners. Ihr Quotient, zusätzlich um 10⁻¹⁰ verkleinert,
ist daher streng kleiner als q jedes wirklichen Winkels dieser Zelle.
Ein geschlossener verkleinerter Trigger `|x−s|≤q_unten` liegt strikt im
offenen echten Intervalltrigger. Seine Ladung ist eine gültige untere
Approximation bei derselben globalen Punktkappe 1.

Die Grundladungen eines Winkelkerns sind an dessen Rand mindestens so
groß wie in den angrenzenden offenen Arrangementzellen. Dasselbe gilt
für die geschlossenen verkleinerten Punkttrigger. Man zerlegt eine
physische Box an sämtlichen aktiven x-/y-Punktereignissen und sweept
die Grundladung auf jedem geschlossenen Teilkasten mit der zusätzlichen
Ladung seiner offenen Zelle. An einer Grenze genügt einer der
angrenzenden Kastenwerte als untere Schranke; positiv geschlossene
Trigger können dort nicht eine zusätzliche Ladung verlieren. Dies ist
die Kompositionsbegründung für die numerische vollständige Separation.
Ein späterer exakter Prüfer muss außerdem die endlichen Winkelketten,
rationalen Ereignisse, Randzellen und Minima selbst rekonstruieren.

Die Punktwahl aus einem Dualzeugen hat keine geometrische Bedeutung:
Jeder rationale Punkt s∈[0,T] ist erlaubt. Das LP erhält nur Spalten mit
bewiesener Kappe. Die Dualbepreisung, Punktwahl und HiGHS-Suche sind
NUMERISCH, bis ein vollständiger unabhängiger Ladungsreplay vorliegt.


## 6. Tiefere Wandstreifen bis 5/4 — BEWIESEN

Der Satz gilt mit derselben Formel `q_D=(1−sin α(D−h))/(2cos α)`
für jede rationale oder reelle Streifentiefe D∈[4/5,5/4]. Es werden
alle Quadrate mit Zentrumstiefe höchstens D zugelassen, einschließlich
Innenquadraten. Ihre wirkliche Tiefe ist weiterhin mindestens h(α).

Die Polynomfaktorisierungen aus §3 bleiben erhalten. Schreibe
`K=(1+a²)(1+b²)(1+ab)>0`; dann gilt

`P_a(D)=P_a(4/5)−10(D−4/5)K`,

`P_b(D)=P_b(4/5)+10(D−4/5)K`.

Die beiden Endpunktpolynome bei D=5/4 besitzen ebenfalls durchgehend
positive Bernsteinkoeffizienten. Da jedes Polynom in D affin ist,
folgt die Positivität auf dem gesamten Parameterintervall aus den
beiden Endpunkten. Beide Prüfer kontrollieren die Endpunktidentitäten
selbst und binden zusätzlich die bereits unabhängig geprüfte Rechnung
bei D=4/5. Eine vollständige 16-Intervall-Zählung bestätigt
`q_(5/4)>2/5`; q_D nimmt mit D ab. Ferner gilt q_D≤q_(4/5)≤h.

Somit ist X=q_D(α)+q_D(β)>4/5, während
`Y=D−h(β)≤5/4−1/2=3/4`. Der Normalenvergleich aus §2 bleibt gültig,
und auch rein vertikale beziehungsweise rückwärts gerichtete Achsen
projizieren weniger als den erforderlichen Support 1. Dies beweist
Kapazität 1 für jeden Punkttrigger in jedem der tiefen Streifen.

**VERIFIZIERT-EXAKT:** `wall_potential_family.json` samt unabhängigen
Python-/JS-Berichten. Die 16 Intervalle prüfen eine Polynompositivität,
keine numerische Quadratstellung. Die Ladung darf allen passenden
Posen zugutekommen; eine feste Rahmenzuordnung ist nicht erforderlich.
Ein D4-Gewicht für einen Wandpunkt s und seinen reflektierten Punkt
T−s besitzt bei vier Wänden Kappe 8. Ganze Klassenknoten bleiben OFFEN.
