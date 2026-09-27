# Hilfslemma zum Geltungsbereich eingefrorener Kernrelaxationen

Datum: 27.09.2026. **Dies ist ein Hilfslemma zur Methodenreichweite, keine neue Schranke für s(17), kein Optimalitätsbeweis und kein allgemeines Unmöglichkeitsresultat für Counting-Methoden.** Es wird kein Neuheitsanspruch erhoben. Die Aussage ist eine elementare Stabilitätsbeobachtung über eine strikt gelockerte geometrische Zulässigkeitsmenge.

## Ergebnis und notwendige Präzisierung

Der vorgeschlagene Gedanke stimmt unter einer zusätzlichen Voraussetzung: Jedes volle Elternquadrat muss einzeln bei unveränderter Orientierung in einen etwas kleineren Container passen können. Für 17 Einheitsquadrate bei Bidwells U≈4.67553 ist diese Voraussetzung automatisch erfüllt, denn die achsenparallele Breite jedes beliebig gedrehten Einheitsquadrats beträgt höchstens √2.

Ohne diese Voraussetzung ist die allgemeine Aussage falsch. Ein einziges achsenparalleles Einheitsquadrat packt bei U=1, besitzt beliebig viele konzentrische strikt kleinere Kerne, aber kein volles Einheitsquadrat passt in einen quadratischen Container L<1, auch mit neuer Orientierung. Die verlangte Ein-Eltern-Zulässigkeit der Zentren ist dann unmöglich. Positive Kernreserve allein genügt also nicht.

## Saubere Formulierung

Sei C_U=[0,U]². Gegeben sei eine tatsächliche Packung endlicher Anzahl voller Elternquadrate

Q_i=c_i+P_i, i=1,…,n,

in C_U mit paarweise disjunkten Inneren. Die Quadrate P_i haben Mittelpunkt 0 und feste Orientierung; insbesondere darf jedes seine eigene Orientierung haben. Für Einheitsquadrate setze

h_i=(|cos θ_i|+|sin θ_i|)/2,  w_i=2h_i.

Dann ist Q_i⊂C_U genau dann, wenn beide Koordinaten von c_i im Intervall [h_i,U−h_i] liegen.

Für jedes i sei ein fester kompakter Kern K_i^0 mit Mittelpunkt 0 gegeben, der gemeinsam mit seinem Elternquadrat verschoben werden darf. Eine möglicherweise andere Orientierung des Kerns ist erlaubt. Es gebe η_i>0 mit

K_i^0 + η_i B₂ ⊂ P_i,

wobei B₂ die abgeschlossene euklidische Einheitskreisscheibe bezeichnet. Das ist eine gleichmäßige Insetreserve zu allen Elternrändern. Strikte Enthaltenheit eines kompakten Kerns im Elterninneren liefert eine solche positive Reserve. Nur ein Vergleich der Inradien ohne Kontrolle der relativen Lage/Orientierung würde sie nicht liefern.

Zusätzlich gelte die Einzel-Eltern-Slack-Bedingung

σ := U − max_i w_i > 0.

Setze η=min_i η_i und

δ₀ := min(σ, √2 η).

**Lemma.** Für jedes 0<δ<δ₀ und L=U−δ existieren Zentren c_i(δ), sodass

1. alle vollen Eltern c_i(δ)+P_i einzeln in C_L liegen;
2. alle verschobenen Kerne c_i(δ)+K_i^0 paarweise als abgeschlossene Mengen disjunkt sind;
3. jeder Kern weiterhin dieselbe relative Lage und dieselbe Insetreserve in seinem eigenen Elternquadrat hat.

Die Eltern dürfen dabei miteinander überlappen. Das Lemma behauptet ausdrücklich keine neue Packung voller Quadrate bei L.

## Beweis durch symmetrisches Clamping

Zunächst schrumpfen wir den Container konzentrisch zu

C'_L=[δ/2,U−δ/2]².

Sei J_i(δ)=[h_i+δ/2,U−h_i−δ/2]. Dieses Intervall ist nicht leer, weil δ<σ≤U−2h_i. Ersetze jede Koordinate von c_i durch ihre nächstgelegene Zahl in J_i(δ); das Ergebnis heiße c'_i. Wegen c_i∈[h_i,U−h_i]² ist jede Koordinatenverschiebung höchstens δ/2 groß. Für v_i=c'_i−c_i folgt

‖v_i‖₂ ≤ δ/√2 < η ≤ η_i.

Das volle verschobene Elternquadrat c'_i+P_i liegt nach Konstruktion in C'_L. Gleichzeitig liegt sein verschobener Kern weiterhin **im Inneren des alten Elternquadrats** Q_i: Für k∈K_i^0 ist k+v_i wegen ‖v_i‖<η_i im Inneren von K_i^0+η_iB₂ und damit im Inneren von P_i. Genauer enthält P_i um k+v_i eine Kreisscheibe mit Radius mindestens η_i−‖v_i‖>0.

Somit liegen die Mengen c'_i+K_i^0 in den paarweise disjunkten Inneren der ursprünglichen Packungsquadrate Q_i. Sie sind daher paarweise disjunkt. Zum Schluss verschieben wir **alle** neuen Eltern und Kerne gemeinsam um (−δ/2,−δ/2). Das überführt C'_L in C_L und erhält alle Disjunktheiten und relativen Lagen. Die resultierenden Zentren sind c_i(δ).

Damit sind alle drei Aussagen bewiesen. Die endgültigen Zentren bewegen sich je Koordinate um höchstens δ gegenüber den ursprünglichen Zentren; die wesentliche kleine Bewegung für die Disjunktheit ist die symmetrische Bewegung vor der gemeinsamen Translation.

## Alternative quantitative Reserve

Da K_i^0+η_iB₂ im jeweiligen alten Elternquadrat liegt, haben die alten Kerne einen gegenseitigen Abstand von mindestens η_i+η_j. Beim obigen Clamping ändern sich relative Verschiebungen in jeder Koordinate höchstens um δ, also euklidisch höchstens √2δ. Deshalb genügt für n≥2 auch

0<δ<min(σ, min_{i<j}(η_i+η_j)/√2).

Diese Paarreserve ist mindestens so gut wie die einfachere Schranke √2 min_i η_i. Beide Schranken sind nur hinreichend, nicht als scharf beansprucht. Für n=1 entfällt die Disjunktheitsbedingung vollständig; dort genügt δ<σ.

Bei einem quadratischen Elternkörper der Seite A und einem konzentrischen quadratischen Kern der Seite B mit relativer Drehung α ist die einheitliche Reserve zu den vier Elternkanten exakt

η = [A − B(|cos α|+|sin α|)]/2,

sofern die rechte Seite positiv ist. Für einen ganzen Winkelkatalog kann der maximale Support über das jeweilige Intervall eingesetzt werden. Ein Supportunterschied g ist damit eine **Seitenlängenreserve**; die entsprechende euklidische Randreserve beträgt g/2, nicht g.

## Konsequenz für eine exakt definierte Relaxationsklasse

Betrachte für L eine Relaxation, deren Zulässigkeitsbedingungen ausschließlich verlangen:

- individuelle Containment-Zulässigkeit der vollen Elternzentren und -orientierungen im Container C_L;
- die vorgegebenen Kerne relativ zu diesen Eltern;
- paarweise Disjunktheit dieser Kerne.

Weitere beliebige **gültige Folgerungen genau dieser Bedingungen** dürfen ergänzt werden, etwa Punktbudgets, gewichtete Schwellenbudgets, Gewinnerteilmengenbudgets oder eine beliebig starke vollständige Optimierung über diese Relaxation.

Das Lemma konstruiert für alle L∈(U−δ₀,U) eine zulässige Konfiguration dieser Relaxation. Also kann keine korrekte Ausschlussrechnung, die ausschließlich Konsequenzen dieser Bedingungen verwendet, für solche L einen Widerspruch liefern. Eine hypothetische Counting-Ungleichung muss auf den konstruierten disjunkten Kernen erfüllt sein. Stärkere Gewichte oder beliebig viele Features können keine tatsächlich vorhandene Relaxationslösung ausschließen.

Die Schlussfolgerung ist teilweise definitorisch: Eine erfüllbare Relaxation kann durch gültige Ungleichungen nicht als leer nachgewiesen werden. Der nicht bloß definitorische Schritt ist die quantitative Konstruktion einer **ganzen linksseitigen Nachbarschaft** erfüllbarer Relaxationen aus der strikten Insetreserve einer echten Packung.

Wichtig ist die Quantifizierung: Ein eingefrorenes Kernsystem, das am bekannten Packing U positive Reserve besitzt und dessen Kerne auch bei nahen kleineren Containern zugelassen bleiben, hat die beschriebene Lücke. Unterschiedliche Zertifikate mit jeweils anderen Kernen sind damit nicht ausgeschlossen. Eine über alle Packungen und Zertifikate uniforme positive Lücke wurde nicht bewiesen.

## Was ausdrücklich nicht folgt

1. **Kein generelles Hindernis für exakte Optimalität.** Adaptive Kerne können mit L→U ihre Reserve η(L)→0 verlieren. Dann kann δ₀ ebenfalls gegen null gehen; das Lemma liefert keine feste Sperrzone mehr.
2. **Keine Aussage gegen zusätzliche Elternrestriktionen.** Nutzt ein Beweis die Nichtüberlappung voller Eltern, Kontakte, Separationsachsen oder andere Bedingungen, welche die konstruierten überlappenden Eltern ausschließen, kann dieses Lemma nicht zur Entkräftung herangezogen werden. Mehrere feste Kerne pro Elternkörper entgehen dem Lemma dagegen nicht allein durch ihre Anzahl: Sind alle mit positiver gemeinsamer Reserve im Elterninneren und gemeinsam verschiebbar, funktioniert dieselbe Konstruktion für ihre Vereinigung.
3. **Nicht jede neue Featurefamilie ist automatisch erfasst.** Nur Regeln, deren Gültigkeit allein aus der ausdrücklich beschriebenen Relaxation folgt, fallen darunter. Nutzt ein Feature weitere Information über echte Packungen, muss seine Gültigkeitsgrundlage separat klassifiziert werden.
4. **Keine Aussage über n17-Rekorde oder tatsächliche Packungen unter U.** Die konstruierten Objekte sind disjunkte Kerne mit individuell zulässigen Eltern, keine disjunkten vollen Elternquadrate.
5. **Keine uniforme Schranke für alle positiven Reserven.** Ein endlicher eingefrorener Katalog hat bei erfüllten strikten Bedingungen eine positive Mindestreserve. Eine unendliche Familie kann positive Einzelreserven haben, deren Infimum null ist. Für die konkret endlich vielen Kerne einer gegebenen Packung genügt deren positives Minimum, sofern dieselben Kerne bei kleineren L zulässig bleiben.

## Vorsichtige Relevanz für E1/Bidwell und 4.66001

Falls E1 eine tatsächlich gültige 17-Quadrat-Packung bei U≈4.67553009360455 bezeichnet, ist σ≥U−√2>0 groß. Die maßgebliche quantitative Begrenzung im Lemma kommt dann gewöhnlich von den Kernreserven, nicht von Einzel-Eltern-Containment.

Das öffentliche 4.66001-Paket benutzt strikt innen liegende Kerne sowie globale Ladungsbudgets. Das hier geprüfte Lemma zeigt, warum man **aus einem unverändert strikt gelockerten Kernmodell allein keinen exakten Optimalitätsbeweis an einem erreichbaren Packingwert erwarten darf**, sofern seine Kernreserve dort positiv bleibt. Das ist eine Methodengrenze, keine Widerlegung des Pakets: 4.66001 liegt strikt unter Bidwells U und wird unabhängig durch ein eigenes endliches Zertifikat ausgeschlossen.

Die am Ziel 4.66001 gemessene Kernreserve darf außerdem nicht ungeprüft als Reserve bei U eingesetzt werden. In der Paketnormierung bleibt L=4.613 fest, während die Elternseite A=L/S vom getesteten Ziel S abhängt. Ändert sich S, muss geprüft werden, ob dieselben Kerne überhaupt noch strikt in die neuen Eltern passen. Für eine quantitative Anwendung am E1-Wert braucht man die tatsächlich dort gültigen Kerne und ihre Reserven; dieser Bericht berechnet keine solche E1-Sperrzonenbreite.

Eine plausible Weiterarbeit wäre deshalb entweder eine Folge angepasster Kerne mit kontrolliert verschwindender Reserve oder ein Beweis mit echter zusätzlicher Eltern-/Kontaktinformation. Das Lemma bewertet keine dieser Strategien als ausreichend und begründet keinen allgemeinen Abbruch der Counting-Forschung.
