# Räumlich gebundenes Mehrpose-Ladungsblatt

**BEWIESEN:** Die siebzehn Slotgruppen und ihre endlichen Pose-Selektoren
haben die Bedeutung aus `MEHRPOSE_GRUPPENBLATT_BEWEIS.md`. Der dort bewiesene
Klassen-/Boxschnitt überdeckt die tatsächlichen Quadrate jeder Gruppe.
Hier wird die gemeinsame Gruppe durch eine Ladungssumme ausgeschlossen.

Eine rationale Box [x0,x1]×[y0,y1] mit signiertem Halbwinkelintervall [a,b]
wird für die D4-invariante Ladung durch folgende positive Stücke überdeckt:

- Wenn b>0: die unveränderte Lagebox mit Winkelintervall [max(a,0),b].
- Wenn a<0: die gespiegelte Lagebox [T−x1,T−x0]×[y0,y1] mit
  Winkelintervall [max(−b,0),−a].

Die Spiegelung ist nur die Auswertung eines einzelnen Ladungswertes.
D4-Invarianz der vollständigen Ladungsbahnen erhält diesen Wert. Es wird
keine gleichzeitige geometrische Faltung verschiedener Quadrate behauptet.
Die gemeinsamen Endpunkte mit Halbwinkel null sind durch die geschlossenen
Stücke mitüberdeckt. Degenerierte reine Nullwinkelboxen werden von diesem
ersten Zertifikatstyp zurückgewiesen; sie werden nicht ausgelassen.

Für jedes Stück prüft der gewöhnliche Ladungsprüfer eine vollständige
lückenlose rationale Intervallkette, einen strikt enthaltenen Kern,
eine äußere Eltern-Zentrumshülle und das Minimum der nichtnegativen
ganzzahligen Ladung. Die Gewichte und die Budgets aller Punkt-, Schwellen-
und Intersecting-Bahnen werden erneut geprüft. Für Slot i sei Γ_i das
Minimum der Stückminima. Jedes tatsächliche Quadrat in diesem Slot trägt
mindestens Γ_i. Wegen der disjunkten Quadratinneren und der bewiesenen
Regelbudgets ist die gesamte Ladung höchstens M. Daher widerspricht

Σ_(i=0)^16 Γ_i > M

einer Packung mit genau einem Quadrat je Slot.

Der Kompositionsprüfer leitet sämtliche Stückboxen und Winkelendpunkte
selbst aus dem rationalen Klassen-/Boxschnitt ab. Er akzeptiert weder
freies `coverage`-Prosa als Prämisse noch engere, nicht hergeleitete Stücke.
Der innere gewöhnliche Prüflauf ist ausdrücklich ein **Minima-Audit** mit
Nullprofil für die Stücke; erst der äußere Prüfer bildet die siebzehn
Gruppenminima und prüft die strikte Summe. Dies vermeidet die falsche
Addition beider alternativer Vorzeichenstücke als zwei Quadrate.

Die äußeren Mittelpunktboxen müssen wie beim geometrischen Gruppenblatt
Durchmesserquadrat <1 haben, und alle endlichen Pose-Selektoren sind
paarweise disjunkt. Damit besitzt jeder Slot Kapazität eins. Genau wie im
geometrischen Fall folgt die gültige Zählzeile über ihre Vereinigung:

Σ x_Pose ≤16.

**OFFEN:** Ein solcher Gruppenabschluss ersetzt weiterhin keine vollständige
globale Belegungsüberdeckung eines Testknotens. Zur Ganzknotenaussage sind
zusätzlich vollständige Poseüberdeckung und Belegungsausschluss erforderlich.

## Teilmuster mit freien Restklassen

**BEWIESEN:** Im Typ `charge_pose_pattern_exclusion_v1` werden bestimmte
Slots durch ihre vollständige ursprüngliche Klasse ersetzt. Für diese Slots
prüft die Ladungskomposition die kanonische Klassenbox über [0,20711/50000].
Die vollständigen D4-Klassenhypothesen stammen aus dem ursprünglichen
Klassenprofil; die Klassengesamtzahlen aller siebzehn Slots müssen unverändert
übereinstimmen. Identische Klassenstücke dürfen denselben geprüften
Minima-Eintrag benutzen, werden in der siebzehnfachen Summe jedoch mit der
tatsächlichen Anzahl ihrer Quadrate gezählt.

Nur die übrigen m festen Slotgruppen besitzen endliche Selektoren und müssen
Kapazität eins sowie deren paarweise Disjunktheit bestehen. Wenn sämtliche
m festen Gruppen belegt wären, blieben genau die angegebenen freien
Restklassenanzahlen übrig. Die Summe aus den m Gruppenminima und den
vollständigen Restklassenminima widerspräche wiederum dem Budget. Daher gilt

Σ_(Pose in den festen Gruppen) x_Pose ≤m−1.

Für die freien Restklassen wird keine örtliche Mittelpunktbox und keine
Kapazität eins behauptet. Ihre Pose-Selektoren müssen leer sein. Der Prüfer
leitet ihre Minima-Domänen ausdrücklich aus den kanonischen Ursprungsklassen
ab; ein versehentlich lokal gebliebenes Stück würde zurückgewiesen.
