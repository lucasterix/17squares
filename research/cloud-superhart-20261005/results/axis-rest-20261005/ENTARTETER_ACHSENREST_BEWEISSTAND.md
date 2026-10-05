# Achsennaher Rest bei M = need: vorhandener Satz und verbleibende Lücke

## 1. Was die LP-Gleichheit aussagt

**BEWIESEN:** Der Ladungsausschluss benötigt den strikten Widerspruch
Σ n_k Γ_k > Budget, äquivalent zu M < need in der jeweiligen Normierung.
M = need ist kein Ausschluss. Selbst ein exakt optimaler Gleichheitswert
erzwingt keine gemeinsame geometrische Stellung der Quadrate: Die
Relaxation kann unterschiedliche Platzierungen und physische Wandbilder
fraktional kombinieren. Ein geometrischer Gleichheitsfall müsste gesondert
aus den jeweils verwendeten Ungleichungen und einer tatsächlichen Packung
hergeleitet werden. Aus einem gerundeten Float-Wert allein folgt zudem
keine exakt bewiesene Optimalitätsgleichheit.

Die Aussage, jede Neigungsteilung jedes entarteten Knotens lasse genau ein
achsennahes Kind übrig, ist ohne vollständige Knoten-/Teilungsliste ein
beobachteter Suchbefund, kein allgemeiner Satz über alle Teilungen.

## 2. Die vermutete Wandzählung existiert bereits

**BEWIESEN:** Bei vier verschiedenen Eck-/Hugankern in den definierten
Klassen gilt für jede tatsächliche Wand W

    m_W ≤ 2,

wobei m_W die Zahl der gewöhnlichen Mid-Quadrate an W ist. Der Satz gilt
für alle Neigungen. Seine vollständigen Voraussetzungen und der
Marker-/Abstandsbeweis stehen in `../../sources/phase2/F/superhart/MITTENKAPAZITAET_BEWEIS.md`; insbesondere
ist c+h=4 zwingend. Bei vier echten Eckquadraten folgt er auch direkt:
Fünf Zentren in Tiefe [1/2,4/5] brauchen entlang der Wand mehr als
4·19/20=19/5, verfügbar ist nur T−1<19/5. Also gibt es höchstens vier
Wandquadrate insgesamt, darunter die zwei Ecken.

**VERIFIZIERT-EXAKT:** Die rationalen Konstanten und vollständigen
Zähllisten bestehen die bestehenden Python- und JS-Prüfer:
`F/superhart/data/two_mid_per_wall_python_verify.json` und
`F/superhart/data/two_mid_per_wall_js_verify.json` im vorbereiteten Runtime.
Diese älteren Quittungen sind Such-/Herkunftsinformation; für eine erneute
Übernahme müssen ihre gebundenen Konstanten frisch geprüft werden.

Bei fünf Mid-Quadraten gibt es 16 Wandvektoren und drei gemeinsame
D4-Bahnen: (2,1,1,1), (2,2,1,0), (2,1,2,0). Bei sechs gibt es zehn
Vektoren; bei sieben vier. Ist der einzige Hug samt Chiralität fixiert,
darf keine Symmetrie eingesetzt werden, die diesen verschiebt oder
spiegelt. Dann bleiben insbesondere alle vier Vektoren mit sieben
Mid-Quadraten als vollständige sichere Fallliste erhalten.

## 3. Warum eine einfache zusätzliche Rahmenzählung nicht genügt

**BEWIESEN, explizite Rahmenbeispiele:** Sei T=4675530093604551/10^15.
Setze vier achsenparallele Eckquadrate mit Zentren
(1/2,1/2), (T−1/2,1/2), (T−1/2,T−1/2), (1/2,T−1/2).
An jeder Wand können zusätzlich zwei achsenparallele Mid-Quadrate mit
Tangentialzentren 3/2 und 5/2 und Normaltiefe 1/2 stehen. Jedes davon
erfüllt die Mid-Grenzen [6/5,T−6/5]×[0,4/5]. Alle Inneren sind disjunkt:
Gegenwände haben Abstand T−1>1; zwei Mittelpunkte derselben Wand
haben Tangentialabstand 1; bei benachbarten Wänden ist mindestens eine
Koordinatendifferenz mindestens 1; der Abstand zum entfernten Eckzentrum
ist T−3>1. Jede Teilmenge liefert ebenfalls eine gültige Rahmenpackung.

Für c=3,hugR=1 ersetze nur die untere rechte Ecke durch ein achsenparalleles
Hug-R-Quadrat mit Zentrum (T−1,1/2). Es liegt in der Hug-R-Klassenbox.
Die untere Mid-Reihe bleibt getrennt, denn T−1−5/2=T−7/2>1.
Zur rechten Mid-Reihe ist der Höhenabstand mindestens 1. Alle übrigen
Trennungen bleiben erhalten. Daher sind auch mit drei echten Ecken und
einem Hug-R sämtliche Wandzahlvektoren in {0,1,2}^4 geometrisch
realisierbar, wenn nur der Rahmen betrachtet wird, einschließlich aller
vier Vektoren mit sieben Mid-Quadraten.

**Reichweite:** Diese Beispiele besitzen nur den Rahmen, keine sechs
Innenquadrate. Sie sind keine 17er-Packungen, keine Gegenbeispiele und
keine Stellungen des konkret verengten Burns-Knotens. Sie zeigen, dass
eine strengere Zählung nicht allein aus den allgemeinen Eck-/Hug- und
Mid-Wandbedingungen folgen kann. Zusätzliche Klassenlage oder die
Wechselwirkung mit den Innenquadraten ist erforderlich.

**BEWIESEN, Relaxationsgrenze:** Der gleichmäßige fraktionale Vektor
(5/4,5/4,5/4,5/4) ist das Mittel der vier zyklischen Bilder von
(2,1,1,1). Jede lineare Ungleichung, die alle diese Rahmenvektoren
zulässt, lässt deshalb auch ihren Mittelwert zu. Die bloße Zeile m_W≤2
kann diese Mischung nicht entfernen. Nützlich sind eine vollständige
ganzzahlige physische Fallunterscheidung oder zusätzliche Kopplungen
an konkrete Lage-/Neigungsbedingungen der Innenquadrate.

## 4. Was konkret offen bleibt

**OFFEN:** Die verbleibenden zulässigen physischen Wand-/Klassenbelegungen
müssen vollständig ausgeschlossen werden. Dafür braucht es z. B. einen
bedingten Satz »diese Innenbelegung erlaubt an W höchstens ein Mid« oder
eine gemeinsame Trennachsen-/Abstandsungleichung. Die Hypothesen müssen
aus dem ganzen jeweiligen Knoten folgen oder vollständig verzweigt
werden. Eine lokale Burns-Tasche oder ein einzelner geschlossener
Wandzahlfall reicht für einen ganzen Knoten nicht aus.

**BEWIESEN, konkrete Zielimplikation für sieben Mid-Quadrate:** Würden die
sechs Innenquadrate unter den tatsächlichen Klassenhypothesen erzwingen,
dass zwei verschiedene Wände jeweils höchstens ein Mid-Quadrat tragen,
dann wäre Σ_W m_W≤1+1+2+2=6<7: unmittelbarer Widerspruch. Der Schluss
ist elementar bewiesen. **OFFEN** ist genau die hierfür benötigte
geometrische Zwei-Wand-Voraussetzung; die Rahmenbeispiele zeigen, dass
sie nicht ohne die Innenklassen behauptet werden darf.

Der beigefügte eingefrorene Quellenstand und die Ergänzung enthalten
keinen vollständig geschlossenen achsennahen Zielknoten. Spätere Meldungen
anderer Sitzungen werden ohne ihre konkret gebundenen Eingänge und frischen
Prüfprotokolle nicht als eigener Abschluss übernommen.

**VERIFIZIERT-EXAKT, Beispielkontrolle:**
`data/axis_frame_count_sharpness.json` enthält die expliziten Rahmen
für alle 16+10+4 Wandzahlvektoren mit fünf, sechs bzw. sieben Mid-Quadraten,
jeweils mit vier Ecken und mit drei Ecken plus Hug-R. Zusätzlich sind
beide maximalen Rahmen mit acht Mid-Quadraten enthalten. Unabhängige
Python-Fraction- und JS-BigInt-Prüfungen kontrollieren Wandinklusion,
Klassenbedingungen und sämtliche Paartrennungen. Das sind 62 positive
Beispiele, keine Ausschlussblätter. Die Ergänzung liefert keinen neuen Zielknoten- oder Wurzelabschluss.
Ein unabhängiger analytischer Audit dieses Autorenbeweises steht aus;
die beiden arithmetischen Replays ersetzen diesen Audit nicht.
