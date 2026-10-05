# Analytisches Projektionskriterium für die Burns-Tasche

**BEWIESEN.** Dieser Satz ist ein lokales geometrisches Kriterium. Er behauptet
keine vollständige Überdeckung von f11_c3 oder f10_c4.

Es sei T = 4675530093604551 / 10^15 und B = T + 1/100000.
Acht beliebig geneigte Einheitsquadrate seien in [0,L]² enthalten. Ihre
Zentren heißen z₃, z₁₄, z₁₁, z₁₀, z₄, z₉, z₁₃ und z₁₆. Für
b ∈ [0,π/2] seien c = cos b, s = sin b, u = (c,s), v = (−s,c),
a = (1+c+s)/2. Die Indizes bezeichnen acht verschiedene Quadrate.

## Satz

Falls nichtnegative Fehler e₁,e₆,e₇,e₈,e₉,e₁₀,e₁₁ existieren mit

    u·(z₁₄ − z₃) ≥ a − e₁,
    u·(z₁₁ − z₁₄) ≥ 1 − e₆,
    u·(z₁₀ − z₁₁) ≥ 1 − e₇,
    v·(z₁₀ − z₄) ≥ 1 − e₈,
    v·(z₄ − z₉) ≥ a − e₉,
    y₉ − y₁₃ ≥ 1 − e₁₀,
    y₁₆ − y₁₀ ≥ a − e₁₁,

und

    E := s(e₁+e₆+e₇) + c(e₈+e₉) + c² e₁₀ + e₁₁
         ≤ 7/200000,

dann ist L > T. Insbesondere genügt eⱼ ≤ 1/200000 für alle sieben Fehler.
Die Winkel der acht Quadrate müssen weder achsenparallel noch untereinander
gleich sein. Die Voraussetzungen sind die gerichteten Projektionsabstände.
Ihre Herleitung aus bloßer Nichtüberlappung bleibt eine separate Aufgabe.

## 1. Elimination der Zentren

Jedes enthaltene Einheitsquadrat hat x,y ∈ [1/2,L−1/2]: Seine Projektion
auf jede Containerachse hat Breite |cos θ|+|sin θ| ≥ 1.
Daher u·z₃ ≥ (c+s)/2. Die erste Kette ergibt

    u·z₁₀ ≥ (c+s)/2 + a + 2 − (e₁+e₆+e₇).

Aus y₁₃ ≥ 1/2 und der sechsten Bedingung folgt y₉ ≥ 3/2−e₁₀.
Mit x₉ ≤ L−1/2 folgt

    v·z₉ ≥ −s(L−1/2) + c(3/2−e₁₀).

Die zweite Kette liefert v·z₁₀ ≥ v·z₉ + a + 1 − e₈−e₉.
Die letzte Bedingung und y₁₆ ≤ L−1/2 ergeben y₁₀ ≤ L−1/2−a+e₁₁.
Setzt man diese drei Schranken in die Identität
y₁₀ = s(u·z₁₀) + c(v·z₁₀) ein und sammelt L, erhält man

    L(1+cs) ≥ 1 + 2c + 3s + 2cs + s² + 2c² − E.

Somit L ≥ h(b) − E/(1+cs), wobei

    h(b) = 1 + (sc+s²+3s+2c²+2c)/(1+cs).

## 2. Elementarer Positivitätsnachweis für alle Winkel

Mit t = tan(b/2) ∈ [0,1], C = 1−t², S = 2t, W = 1+t² und
K = W²+CS > 0 gilt h(b)−B = N(t)/K(t),

    N = (1−B)(W²+CS) + SC + S² + 3SW + 2C² + 2CW.

Schreibe A = B−1 und ξ = t−1/2. Exaktes Ausmultiplizieren ergibt

    N = a₀ + a₁ξ + ξ²(a₂ + 4ξ − Aξ²),
    a₀ = 5016536631613/16000000000000000,
    a₁ = −26620280813653/1000000000000000,
    a₂ = 8324459906395449/2000000000000000.

Die rationalen Vergleiche a₀ > 3/10000, |a₁| < 27/1000 und
a₂−2−A/4 > 6/5 sind unmittelbar durch ganzzahlige Multiplikation prüfbar.
Die konkave Funktion a₂+4ξ−Aξ² hat auf [−1/2,1/2] ihr Minimum an
einem Endpunkt; der kleinere ist −1/2. Deshalb

    N > (6/5)ξ² − (27/1000)|ξ| + 3/10000
      = (6/5)(|ξ|−9/800)² + 237/1600000
      ≥ 237/1600000.

Außerdem ist K ≤ 4, denn

    4−K = (1−t)(t³−t²+t+3) ≥ 0,

wobei t³−t²+t = t((t−1/2)²+3/4) ≥ 0. Es folgt rein analytisch

    h(b) > B + 237/6400000.

## 3. Robuster Schluss

Da 1+cs ≥ 1 und E ≥ 0, ist

    L ≥ h(b)−E/(1+cs) ≥ h(b)−E
      > T + 1/100000 + 237/6400000 − 7/200000
      = T + 77/6400000 > T.

Alle Abschätzungen gelten auf abgeschlossenen Winkelintervallen einschließlich
b=0 und b=π/2. Der Beweis braucht keinen LP-Solver, keine Intervallbibliothek,
keine Root-Isolation und keinen numerischen Wert von U. Er verwendet nur T.

## 4. Anwendung und Grenzen

Für eine gebundene Klasse muss zunächst die vollständige D4-Bildbelegung
feststehen oder überdeckt werden. Danach dürfen die sieben Abstände mit
vollständigen Trennrichtungsbeweisen nach unten abgeschätzt werden. Erst dann
ist das Kriterium ein gültiges Blatt. Der Satz ersetzt keine dieser
Voraussetzungen und schließt allein noch keine der offenen Wurzeln.

Der bekannte gemeinsame-Winkel-Taschensatz aus S4 ist ein Spezialfall mit
eⱼ=0. Neu ist hier der elementare Positivitätsbeweis und die explizite
projektionsbasierte robuste Form ohne Winkelannahmen an die Quadrate.
