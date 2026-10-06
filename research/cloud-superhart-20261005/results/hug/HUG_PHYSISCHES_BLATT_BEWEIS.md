# Physisches Blatt mit genau einem Hug (c = 3): Wandzahl-Fälle eines gebundenen Knotens

Stand 06.10.2026, Cloud-Sitzung. Erweiterung von `PHYSISCHES_BLATT_BEWEIS.md` (solo-Nachlieferung, f9_c4, c = 4) auf die
Hug-Wurzeln f10_c3 r.1 (hugR) und r.2 (hugL). Grundlage sind superhart `PHYSISCHE_PROFILE_BEWEIS.md` §1–§3 und §5.

Abweichend von superhart §5 braucht diese Fassung **weder** die Markerregeln (`VIRTUELLE_ECKEN_BEWEIS.md`) **noch** die
Mittenkapazität (`MITTENKAPAZITAET_BEWEIS.md`) **noch** den Eckabstand R = 1499/1000. Alle Mid-Boxen sind die gebundene
Box selbst. Der Preis: An der Wand neben der leeren Ecke sind drei Mid-Quadrate zugelassen, und die Fallliste ist
entsprechend länger.

Bezeichnungen wie dort: `T = 4675530093604551/10¹⁵`, `D = 4/5`, `W6 = 6/5`. Eine Packung in `[0, L]²` mit `L ≤ T` wird
auf Seite T gebracht: Zentren gestreckt, Quadrate wieder Seite 1. Zentren verschiedener Quadrate haben Abstand ≥ 1.
Wände in zyklischer Reihenfolge B (unten), R (rechts), T (oben), L (links); Ecken BL, BR, TR, TL.

## 1. Voraussetzungen an den Knoten N

Der gebundene Knoten N besteht aus folgenden Klassen; jede Klasse hat die Vorzeichenmenge `signs = [1]`.
- **Eckklasse:** genau eine Klasse, deren Name mit `corner` beginnt. Zahl 3, Box ⊆ `[0, D]²`.
- **Hug-Klasse:** genau eine Klasse `hugL` oder `hugR` mit Zahl 1.
  - hugL: Box ⊆ `[4/5, 6/5] × [0, D]`.
  - hugR: Box ⊆ `[T−6/5, T−4/5] × [0, D]`.
- **Mid-Klassen:** eine oder mehrere Klassen, deren Name mit `mid` beginnt. Jede hat genau die Box
  `[6/5, T−6/5] × [0, D]`, eine beliebige Kette und eine Zahl `n_j`.
- **Innenklassen:** alle übrigen Klassen heißen `int…`, mit beliebigen Boxen und Ketten.

Die gebundene Aussage einer Klasse lautet: Jedes ihrer Quadrate hat ein D4-Bild mit Zentrum in der Box und mit
Orientierung θ ≥ 0 (modulo 90° in (−45°, 45°]), wobei `tan(θ/2)` in der Kette liegt.

## 2. Physische Stücke (BEWIESEN; wie PHYSISCHES_BLATT §2)

Die physische Posemenge einer Klasse ist die Vereinigung von acht Stücken: die vier gedrehten Boxen mit Vorzeichen + und
die vier gespiegelten mit Vorzeichen −. Diese Vereinigung ist unter jeder gemeinsamen Isometrie aus D4 invariant.

## 3. Rahmen, Ecken, Wände (BEWIESEN)

**(a) Rahmen durch den Hug.**
- Das Hug-Quadrat h hat ein g ∈ D4, sodass g(h) in der Hug-Box mit Vorzeichen + liegt.
- Wende g auf die ganze Packung an. Nach §2 bleibt sie eine Packung von N, und h liegt jetzt in der Hug-Box mit
  Vorzeichen +.
- Ab hier ist der Rahmen fest; es wird keine weitere Symmetrie benutzt.
- Die leere Ecke ist X = BL bei hugL und X = BR bei hugR.

**(b) Die drei Eckquadrate liegen in den drei Eckzonen außer X, je eines.**
- Jedes Eckquadrat liegt in einer Eckzone: Zentrum im Abstand ≤ D von zwei angrenzenden Wänden, wegen der Halbbreite ≥ 1/2
  also in `[1/2, D]²` bis auf D4.
- Eine Zone hat Durchmesser `(D − 1/2)·√2 < 1`, enthält also höchstens ein Zentrum.
- **Zone X ist frei von Eckquadraten.** Für hugL hat h ein Zentrum mit `x_h ∈ [4/5, 6/5]` und `y_h ∈ [1/2, D]`. Ein
  Eckquadrat in Zone BL hätte `x, y ∈ [1/2, D]`. Dann wäre `|Δx| ≤ 6/5 − 1/2 = 7/10` und `|Δy| ≤ 3/10`, also
  Abstand² ≤ 49/100 + 9/100 = 58/100 < 1. Widerspruch.
- hugR folgt ebenso mit `x_h ∈ [T−6/5, T−4/5]` an Zone BR.
- Drei Eckquadrate in drei verschiedenen Zonen außer X: Jede dieser drei Zonen enthält genau eines.

**(c) Wandzuordnung der Mid-Quadrate.**
- Ein Mid-Quadrat hat im physischen Rahmen ein Zentrum mit Abstand ≤ D zu genau einer Wand W. Zu den Nachbarwänden ist der
  Abstand ≥ 6/5 > D, zur Gegenwand ≥ T − D > D.
- Die D4-Elemente, die W auf B bringen, sind ρ und σρ (σ: x ↦ T − x). Die Box ist σ-symmetrisch. Das physische Stück für W
  ist daher die gedrehte Mid-Box mit beiden Vorzeichen.
- Das gilt für jede Mid-Klasse j getrennt: m_{j,W} sei die Zahl ihrer Quadrate an W, mit `Σ_W m_{j,W} = n_j`.

**(d) Wandkapazität (wie PHYSISCHES_BLATT §3).**
- Im geschlossenen Wandstreifen einer Wand (Zentrumstiefe in `[1/2, D]`) liegen höchstens vier Zentren. Grund: Zwei Zentren
  mit Längsabstand ≤ 19/20 hätten Abstand² ≤ 397/400 < 1. Fünf Zentren bräuchten also mehr als 19/5 > T − 1.
- In jedem Streifen liegen folgende Quadrate:
  - B: das Eckquadrat der anderen B-Ecke (BR bei hugL, BL bei hugR) und der Hug (`y_h ≤ D`). Also `Σ_j m_{j,B} ≤ 2`.
  - Die zweite Wand an X (L bei hugL, R bei hugR): nur ein Eckquadrat (TL bzw. TR). Also `Σ_j m_{j,W} ≤ 3`.
  - Die beiden übrigen Wände: je zwei Eckquadrate. Also `Σ_j m_{j,W} ≤ 2`.
- Kapazitätsvektor in Reihenfolge (B, R, T, L): hugL `(2, 2, 2, 3)`, hugR `(2, 3, 2, 2)`.

**(e) Fallliste.** Alle Matrizen `(m_{j,W})` aus nichtnegativen ganzen Zahlen mit Zeilensummen `n_j` und Spaltensummen
höchstens gleich der Kapazität. Bei einer Mid-Klasse mit n = 6 sind das 17 Fälle; bei mid.t0 = 5, mid.t1 = 1 sind es 58.
Es gibt keinen D4-Quotienten.

## 4. Das Profil P_m(N) und der Satz

Für eine Matrix m besteht P_m(N) aus folgenden physischen Klassen:
- je `int`-Klasse die acht Stücke aus §2 mit ihrer Zahl und Kette;
- drei Eckklassen mit Zahl 1: Zone `[0, D]²` und ihre Bilder an den drei Ecken außer X, beide Vorzeichen, Kette der
  Eckklasse;
- die Hug-Klasse mit Zahl 1: genau die Hug-Box von N, nur Vorzeichen +, Kette der Hug-Klasse;
- je Mid-Klasse j und Wand W mit `m_{j,W} > 0` eine Klasse mit Zahl `m_{j,W}`, gedrehter Mid-Box an W, beiden Vorzeichen und
  der Kette von j.

Die Eckzonen `[0, D]²` und ihre Bilder sind Obermengen der wirklichen Lage `[1/2, D]²`. Das ist zulässig.

**Satz.** Ist P_m(N) für **jede** Matrix m der Fallliste (§3e) durch ein physisches Profil-Zertifikat ausgeschlossen, das
die unveränderten Profilprüfer `tools/verify_physical_profile.py` (Python) und `code/verify_physical.js` (JS) bestanden
haben, dann enthält N keine Packung.

**Beweis.**
1. Nach (a) bringt eine gemeinsame Isometrie die Packung in den Rahmen mit dem Hug in seiner Box (Vorzeichen +).
2. Nach (b)–(d) besitzt sie eine Matrix m der Fallliste und erfüllt P_m(N):
   - jedes `int`-Quadrat liegt in einem seiner acht Stücke;
   - jedes Eckquadrat liegt in seiner Zone;
   - der Hug liegt in seiner Box;
   - jedes Mid-Quadrat der Klasse j liegt im Stück seiner Wand;
   - die Ketten bleiben unverändert.
3. Das Zertifikat zu m zeigt `Σ n_k Γ_k > Budget` mit Bildgewichten: Jedes Bild einer gültigen Regel ist für sich gültig
   (PHYSISCHES_BLATT §4). Widerspruch. ∎

## 5. Prüfwege

- Profilprüfer unverändert aus der solo-Nachlieferung, im Audit vom 06.10. geprüft (`results/AUDIT_PHYSISCHES_BLATT_2026-10-06.md`).
- Blattprüfer neu: `results/hug/verify_physical_hug_leaf.py` (Python) und `results/hug/verify_physical_hug_leaf.js` (JS).
  Sie prüfen die Struktur von N (§1), die Vollständigkeit der Fallliste (eigene Aufzählung gegen die Zertifikatsliste), das
  Profil P_m(N) jedes Zertifikats als exakte Mehrmenge, PASS beider Profilberichte, den SHA-256 und den PY/JS-Abgleich.
- **Status:** BEWIESEN nach eigener Prüfung dieser Sitzung. Ein unabhängiges Audit durch eine nicht beteiligte Sitzung steht
  aus. Bis dahin ist das Blatt eine Kandidaten-Blattart.
