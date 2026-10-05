# Geometrische Kapazität orientierter Posevereinigungen

## 1. Aussage und Definition — BEWIESEN

Eine Posebox besitzt rationale Intervalle für `(p,q,t)`. Ihr Zentrum ist
entweder `(p,q)` oder `(p−q,p+q)`, ihre beiden Einheitskanten sind
`((1−t²),2t)/(1+t²)` und deren Vierteldrehung. Die zweite Zentrenabbildung
ist eine bloße rationale Koordinatenwahl, keine geometrische Zusatzannahme.
Sei A eine endliche Vereinigung solcher Poseboxen. Ein Einheitsquadrat
gehört zu A, wenn mindestens eine seiner um ganzzahlige Vielfache von
90° äquivalenten Winkelrepräsentationen in einer Box liegt.

Für jedes Boxpaar einschließlich eines Paars mit derselben Box werden
alle acht gerichteten Trennachsenoptionen ausgeschlossen. Dann enthält
jede tatsächliche Packung höchstens ein Quadrat aus A. Beweis: Zwei
verschiedene Quadrate aus A hätten zwei passende Boxen und
Winkelrepräsentationen. Der vollständige Paar-Ausschluss widerspricht
ihrer Nichtüberlappung. Auch Selbstpaare müssen deshalb geprüft werden.
Weder eine Referenz noch ein Ladungs-LP wird hierfür vorausgesetzt.

## 2. Rationaler Paar-Ausschluss — BEWIESEN

Setze `c(t)=(1−t²)/(1+t²)` und `s(t)=2t/(1+t²)`. Eine Kantenprojektion
auf die beiden Zentrumkoordinaten besitzt bei den erlaubten Matrizen
Koeffizienten `a c(t)+b s(t)`, mit a,b jeweils −1, 0 oder 1.
Für `|t|≤1001/1000` werden deren Bereiche durch rationale Endpunktwerte
und alle möglichen inneren Extremwerte eingeschlossen:

- Bei a=0 liegen die Sinus-Extrema bei t=±1.
- Bei b=0 liegt das Kosinus-Extremum bei t=0.
- Bei ab≠0 ist das einzige relevante innere Extremum
  `t=sign(ab)(√2−1)`; das zweite liegt außerhalb des erlaubten Bereichs.
  Sein Funktionswert ist `sign(a)√2`.

Dies folgt direkt durch Ableiten:
`d/dt(a c+b s)=2[b(1−t²)−2at]/(1+t²)²`.
`1414213/10⁶<√2<1414214/10⁶` wird durch Quadrieren bewiesen.
Wenn das Extremstellenintervall den t-Bereich schneidet, wird sein
Extremwert konservativ mit ±1414214/10⁶ eingeschlossen. Eine unnötig
einbezogene Extremstelle macht die Schranke lediglich schwächer.

Für Boxen i,j ist der Zentrenunterschied in jeder Koordinate durch
`[lo_j−hi_i,hi_j−lo_i]` eingeschlossen. Die größte Projektion ist somit
höchstens die Summe der beiden rationalen Intervallprodukt-Obergrenzen.
Dies wird für jede der vier gerichteten Kanten beider Besitzer geprüft.

Die Trennachsen-Schwelle ist
`H=(1+|cos(θ_i−θ_j)|+|sin(θ_i−θ_j)|)/2`.
Da `1+t_i t_j>0`, wächst der relative Halbwinkelparameter
`w=(t_i−t_j)/(1+t_i t_j)` mit t_i und fällt mit t_j. Sein exakter
Bereich folgt aus den zwei gegenläufigen Endpunktpaaren. Falls dieser
Bereich −1, 0 oder 1 enthält, genügt `H≥1`. Sonst besitzt
`|cos δ|+|sin δ|` auf dem entsprechenden Winkelabschnitt nur ein
inneres Maximum; sein Minimum liegt an einem Endpunkt. Beide Werte
sind rationale Funktionen von w. Damit entsteht eine rationale
Untergrenze H₀. Ist jede der acht Projektions-Obergrenzen streng
kleiner als H₀, kann keine Trennachse gelten.

## 3. Zertifikatssemantik und Prüfung

`pose_clique_union_capacity_v1` enthält die Zentrumsmatrix, die drei
Intervalle jeder Box, genau alle ungeordneten Boxpaare mit Selbstpaaren
sowie je Paar H₀ und acht Obergrenzen. Die Prüfer rekonstruieren alle
Funktionsbereiche und Produkte; fremde numerische Zeilen werden nicht
als Geometrie übernommen. Der Python-Prüfer benutzt Fraction, der
unabhängige JS-Prüfer BigInt-Brüche. Das Geometriezertifikat hat stets
`capacity=1` und `whole_test_node_closed=false`.

**VERIFIZIERT-EXAKT:** Zwei Vereinigungen am Familie-1-Dualzeugen besitzen
99 bzw. 161 Boxen und 4950 bzw. 13041 vollständig geprüfte Boxpaare.
`data/pose_clique_cells_2_diagonal_capacity.json` und
`data/pose_cells_2_full_capacity.json`; jeweils Python und JS PASS.
Die Quell-Dualmassen bleiben ausschließlich NUMERISCH.

## 4. Zulässige Zusatzladung und Sweep-Einbettung — BEWIESEN

Für die acht Isometrien g des Behälterquadrats gilt in jeder Packung
`Σ_Q Σ_g 1_A(gQ)≤8`. Eine Zusatzladung η≥0 auf dieser Bahn hat also
die Kappe 8η. Dass einzelne Bilder eventuell zusammenfallen, schadet
nicht: Jede der acht Summandenfamilien hat für sich Kapazität 1.

Für eine vollständige Winkelzelle `[a,b]` dürfen kleinere Trigger
verwendet werden. Man wählt eine äquivalente Winkelrepräsentation
eines Bildes g, deren gesamtes Halbwinkelintervall in einer Posebox
liegt. Ein beliebiges Rechteck in den Koordinaten des festen
Zellenmittelwinkels darf als Zentrumtrigger dienen, sofern seine
vier Ecken nach g und der rationalen Zentrumsmatrix in der Posebox
liegen. Die affine Abbildung erhält das Rechteck in ihrer konvexen
Hülle; jede seiner Zentren ist daher enthalten. Für jedes wirkliche
Quadrat aus dieser Winkelzelle ist ein solcher Trigger höchstens
`1_A(gQ)`. Seine Verwendung im Klassenminimum ist damit gültig.
Auch mehrere eingeschriebene Rechtecke werden pro Bild durch OR
verknüpft; sie werden nicht mehrfach geladen.

Die numerische Implementierung berechnet die Mittelpunktdrehung
rational aus dem Halbwinkelparameter, rundet Rechteckradien nach
innen und prüft die zwei affinen Intervallbedingungen exakt.
Quellposen können die Wahl zusätzlicher Rechteckmittelpunkte führen;
ihre geometrische Zugehörigkeit wird dabei erneut rational geprüft.
Ihre Packungseigenschaft wird nicht angenommen.

Eine Rechteckvereinigung lässt sich in Streifen mit disjunkten
Inneren zerlegen. Bei der numerischen Sweep-Suche wird dort die
Ladung summiert; die Platzierungszeile zählt pro Bild mit OR.
Auf einer gemeinsamen Grenze sind die ursprünglichen Trigger
geschlossen. Jeder am Grenzpunkt fehlende Trigger fehlt auch in
einer Umgebung. Da alle Gewichte nichtnegativ sind, ist die
Grenzpunktladung mindestens die Ladung hinreichend naher offener
Arrangementszellen. Das Minimum darf daher über deren Inneres
bestimmt werden. Ein abschließender exakter Ladungsprüfer muss
diese Rechtecksemantik und die vollständigen Winkelketten prüfen.
Ein solcher vollständiger neuer Ladungsprüfer ist noch OFFEN;
das reine Kapazitätszertifikat ersetzt ihn nicht.
