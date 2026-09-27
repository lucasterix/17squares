# Unabhängiger Review: physischer Stressfilter und gekoppelter Pilot

Stand:27.09.2026. Die mathematische Schnittstelle des physischen Filters ist sound im angegebenen NO_MIN-Scope. Der unabhängige Replay akzeptiert39 Boxen/78 Zertifikate; **0 von32 primären Boxen werden geschlossen**. Die656 entfernten Phantomzeilen sind eine nachgewiesene Präzisierung der notwendigen Kontaktkräfte, kein gemessener Fortschritt bei der Restdeckung. Alle sechs stationären Kontrollen bleiben offen; die lose axis4-Infrastrukturkontrolle schließt in beiden Armen.

## Mathematische Prüfung

Der vollständige frühe Vertrag steht in PHYSICAL_FILTER_CONTRACT.md. Das physische Stresstheorem benötigt die Existenz einer Darstellung e_L=Σρw mitρ≥0 an einem echten lokalen Seitenlängenminimierer. Es behauptet nicht, dass jede rohe SAT-Zeile physisch ist. Seine Lift-KKT-Argumentation erzwingt übereinstimmende Kontaktbaryzentren beider Körper; Segmentendpunkte und extreme Normalen ergeben Vertex–Kante-Generatoren, jeweils mit Vertex tatsächlich im anderen Quadrat. Beide geordneten Körperrichtungen sind nötig. Bei partieller edge–edge-Berührung können die zwei Endpunkte verschiedene Vertexbesitzer haben; bei vertex–vertex sind mehrere Extremalnormalen möglich. Deshalb sind gemischte SAT-Stücke desselben Paars zulässig.

Der implementierte Filter behält eine notwendige äußere Überdeckung. Eine Zeile darf verschwinden, wenn ein Vertex des ganzen äußeren Quadrats auf der falschen Seite liegt (Intervallobergrenze<0), die Kontaktgleichung0 ausschließt, oder eine Halbebenenprojektion des Kontaktvertex auf das andere Quadrat eine Untergrenze>1/2 hat. Alle Ungleichungen zum Verwerfen sind strikt. Eine bewiesen strikt getrennte Paarbox braucht keine Kontaktkräfte. Wände sind unverändert; rechte/obere Wandkoordinate hat L-Komponente1. Alle normalen Gleichheits-/Chartgrenzen bleiben enthalten. θ-Geschwindigkeiten werden verwendet; t=tan(θ/2) parametrisiert nur die Pose, nicht die Geschwindigkeitskomponente.

Ein rationaler Vektor mit v_L=−1 und rigoroser Untergrenze w·v≥0 für alle verbliebenen Generatoren widerspricht e_L=Σρw. Nichtstriktes≥0 genügt. Dies ist NO_MIN, weder EMPTY noch ein direkt zulässiger geometrischer Abstieg. Offene Zertifikate sind kein Beleg von Machbarkeit oder Stationarität.

## Code und unabhängige Messung

Der Producer-LP verwendet eine konservative Zerlegung der Richtungsvariablen in positive und negative Teile. FLOAT-Margen entscheiden nie die Annahme; sämtliche rationalisierten Kandidaten werden exakt geprüft. Die Quellen-/Boxbindung wurde geprüft; auf Reviewhinweis kam die explizite Prüfung des tatsächlich geladenen lokalen FAMILY-Hashes hinzu. Der Producer-eigene Checker teilt Geometriecode mit der Produktion und wird entsprechend nur als arithmetischer Replay bezeichnet.

`independent_physical.py` importiert weder Producer noch core noch vendor. Es implementiert rationale Intervalle, rationale trigonometrische Einschließungen, Wand-/Paargeometrie, physische Filter und Richtungsprüfung separat. INDEPENDENT_PHYSICAL.json: PASS,39 Boxen,78 Zertifikate,9.013844CPU-s/9.047106wall-s. Alle39 unabhängig erzeugten Alt-/Neu-Zeilenanzahlen und656 primären Verwerfungen stimmen mit PRODUCTION.json überein. Die vielen OPEN-Datensätze werden dabei nur hinsichtlich Bindung/Domäne akzeptiert; sie tragen keine mathematischen Abschlüsse.

INDEPENDENT_CONTROLS.json:12/12 PASS. Kontrollen umfassen echten partiellen Kantenkontakt mit beiden Besitzern, entfernten Phantomvertex, zwei vertex–vertex-Normalen, unveränderte Wände, positive L-Wandkomponente, exaktes Nullskalarprodukt, Ablehnung von−10^-20 und beide Winkelchartvorzeichen. Diese Tests sind Ergänzungen, kein Ersatz des mathematischen Vollständigkeitsarguments.

## Zusätzlicher Affine-Feldreview

Das ortsabhängige Feld δc_i=a_i+ω_i Jc_i, δθ_i=ω_i, δL=−1 ist sound. Am physischen Kontaktpunktp hat der Körper die Geschwindigkeit a_i+ω_i Jp. Daher lautet der Paarterm

n·(a_i−a_j)+(ω_i−ω_j)(p_x n_y−p_y n_x).

Es ist korrekt, die Differenzen vor der Intervallauswertung zusammenzufassen. Auch der Schnitt des Momentintervalls p×n mit c_b×n+[-1/2,1/2] ist sound: Am tatsächlichen endlichen B-Kantensegment liegt der tangentiale Hebelarm in diesem Bereich. Leerer Intervallschnitt darf den Generator verwerfen. Wandterm: inward-n·a_i+ω_i(p×n), zusätzlich−1 bei rechter/oberer Wand.

Das Feld darf vonq abhängen: Die notwendige Kegelidentität gilt am hypothetischen Minimierer punktweise und e_L·v(q)=−1 bleibt konstant. Integrabilität und direkter Abstieg werden nicht benötigt. Der externe Replay prüft die vollständige Freeze-/ID-/Boxzuordnung, da affine core.verify diese Bindung nicht selbst übernimmt.

INDEPENDENT_AFFINE.json: PASS,39/39,9.258292CPU-s/9.363213wall-s. Wieder0/32 primäre Abschlüsse. Auch dieser präzisere Ansatz liefert in der eingefrorenen Familie keinen Fortschritt bei der Restdeckung. Es folgt keine globale Kostenprognose.

## Konkret geprüfte Schnittstelle zum gekoppelten Geometrieversuch

Die bestehenden eingefrorenen Dateien wave1-20260927/master/vendor/cegar.py und check_proof.py unterstützen17 gemeinsame Mittelpunktspaare, freie Winkelintervalle und rationales L. Geeignet ist der direkte Aufruf Oracle(L,node_limit).solve(boxes,ivs), gefolgt bei INF von Checker.verify_proof auf denselben vollständigen17 Membern. Der Header muss n17, k6, L187/40, T0=4143/10000 und CW=1/10 binden. CW ist Teil des Tangenten-/Sehnen-Coverchecks. n wird für die eigentlichen LP-Dimensionen aus der vollständigen Memberliste bestimmt.

Cegar.run_cube darf für diesen Scope nicht unverändert verwendet werden: Es startet alle Winkel mit dem ganzen Intervall±T0. FAMILY.t und FAMILY.seed sind gespeicherte Teilgruppen-Zeugenwerte, keine Rootrestriktionen. Die vollständige Grobklasse verwendet FAMILY.box und das ganze Intervall zwischen den zugehörigen angle_edges. Labels werden in der Eingabereihenfolge gehalten, keine zusätzliche ungeprüfte D4-/Sortierreduktion.

Der registrierte kleine Versuch in joint-geometry/TASK.md ist sinnvoll begrenzt:32 unveränderte Filterboxen mit L jeweils an der rationalen Obergrenze sowie diese eine vollständige17er-Grobklasse bei187/40;512 innere Oraclenodes je Fall,300CPU-s Gesamtgrenze,1 Worker. INF zählt nur mit exakt akzeptiertem Proof. FEAS ist eine äußere Relaxation und UNK bleibt offen. Ein INF bei der L-Obergrenze schließt auch die kleinere L-Teilbox aus, weil dieselben Quadrate bei größerem Container zulässig bleiben. Es wird kein Vergleich von NO_MIN- und EMPTY-Laufzeiten als Speedup ausgegeben.

Eine gezielte historische Metadatensuche fand dieselbe Tilebelegung in N/n2-cegar-arch/out/p17_Burns_knuth_pb.json bei T4.645,602.47CPU-s, Knuth-Stichprobe und ganzen Winkeln. Historische E1-Datensätze verwenden eine andere Tilebelegung. In den untersuchten N2-/le6-Outputs wurde kein bereits abgeschlossenes identisches L4.675-/Winkelklassenexperiment gefunden. Das ist eine begrenzte Suchaussage, kein Beweis der Abwesenheit jedes älteren Laufs.

Entscheidendes Gate ist ein rigoroser vollständiger Abschluss dieser einen17er-Klasse oder eine explizite vollständige Teilüberdeckung mit allen Restboxen. Ein einzelner EMPTY-Fall zeigt, dass geteilte Posen eine von≤9-lokalen Unmöglichkeitsklauseln unerreichbare Zuweisung ausschließen können; er gibt noch keine globale Kostenschranke. Ein offener Grobfall rechtfertigt keine Hochrechnung und keinen automatischen Serverlauf. Ein eventueller Folgetest muss vorab eine kleine vollständige dyadische Partition derselben Klasse festlegen, alle Kinder einschließlich UNKNOWN speichern und Generator-, Solver-, Proof- und Replaykosten gemeinsam erfassen.

BUDGET_CERTIFIED bleibt false. Kein neuer globaler Bound wird aus dieser Welle abgeleitet. Originale und baseline blieben unverändert; alle eigenen Writes liegen im neuen review-Verzeichnis.
