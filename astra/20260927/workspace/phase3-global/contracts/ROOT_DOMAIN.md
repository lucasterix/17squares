# Universeller Beweisvertrag – Entwurf zur unabhängigen Prüfung

Ziel ist s₁₇=U, wobei U die bereits exakt geprüfte E1-Konstruktion bezeichnet. Die Zahl 4,675530… ersetzt niemals ihre algebraische Definition. Sei b=466001/100000. Der bereits unabhängig nachgerechnete externe Satz s₁₇>b darf mit Herkunftsnachweis verwendet werden.

## Vollständige Startdomäne

17 beschriftete Quadrate mit Zentren pᵢ=(xᵢ,yᵢ)∈[0,U]², gemeinsamer Containerseite L∈[b,U] und Orientierungsparametern tᵢ∈[0,1]. Setze cᵢ=(1−tᵢ²)/(1+tᵢ²), sᵢ=2tᵢ/(1+tᵢ²), uᵢ=(cᵢ,sᵢ), vᵢ=(−sᵢ,cᵢ). Damit sind sämtliche Orientierungen modulo 90° erfasst, einschließlich redundanter Endpunkte. Keine bekannte Packung, Kontaktfolge oder Wandberührung wird vorausgesetzt.

Containment: (cᵢ+sᵢ)/2≤xᵢ,yᵢ≤L−(cᵢ+sᵢ)/2. Für jedes Paar i<j sei d=pⱼ−pᵢ. Das Paar ist genau dann innen-disjunkt, wenn für wenigstens eine Achse a∈{uᵢ,vᵢ,uⱼ,vⱼ}

|d·a| ≥ (|uᵢ·a|+|vᵢ·a|+|uⱼ·a|+|vⱼ·a|)/2.

Dies ist der Separationsachsensatz für konvexe Rechtecke; Gleichheit bedeutet zulässige Berührung. Alle Nenner 1+tᵢ² sind positiv. Vorzeichendisjunktionen und Multiplikation mit positiven Nennern liefern ein endliches semialgebraisches System. Das beweist prinzipielle Entscheidbarkeit, keine praktische Laufzeit. Algebraische U-Operationen benötigen das isolierende Intervall und die korrekte Wurzelwahl des bestehenden exakten Konstruktionstests.

## Akzeptierte Abschlüsse

Ein direkter globaler Zertifikatsbaum muss die gesamte Startdomäne decken. Jedes Blatt ist entweder unabhängig exakt als unmöglich geprüft oder liegt vollständig in der Domäne eines geprüften Endspiels, das für jede dort zulässige Packung L≥U beweist. Endspiele dürfen unterschiedliche Typen und kontinuierliche Familien zulassen. Eine E1-Katalogzuordnung ohne universell bewiesene Voraussetzungen genügt nicht.

Alternative: Ein bewiesener Reduktionssatz deckt sämtliche globalen Minimierer durch einen solchen Baum. Existenz eines Minimierers folgt aus Kompaktheit der zulässigen Parametermenge und Existenz der Konstruktion. In diesem Modus darf man einen Bereich nur durch einen zertifizierten Abstieg verwerfen, der jeden dort möglichen Minimierer ausschließt; eine numerische Bewegung eines einzelnen Beispiels genügt nicht. Auch Beweglichkeit bei konstantem L ist kein Abstieg der Zielfunktion.

## Kompositionspflichten

- Geschlossene Boxen mit gemeinsamer Schnittfläche: Split-Union muss Elternbox decken, auch an Winkel-, Kontakt-, Gleichheits- und Zellrändern.
- Symmetriequotienten nur mit explizitem Abbildungsbeweis; sonst beschriftete Startdomäne beibehalten.
- Jede gelernte Klausel nennt ihre gültige Domäne einschließlich L und vorausgesetzter Entscheidungen. Ein bei kleinerem L gültiger Ausschluss gilt nicht automatisch bei größerem L.
- Jeder Endspieltransfer beweist seine Positions-, Winkel-, Referenzpunkt- und Typvoraussetzungen. Aktuelle 19 strikte räumliche E1-Zellen lassen Randfälle offen.
- UNKNOWN, LIMIT, noclaim, numerisches UNSAT ohne prüfbaren Beleg und ungeprüfte Blätter bleiben offen. Offene Restdomänen werden gespeichert, niemals weggezählt.
- Keine Division durch eine möglicherweise verschwindende Kontaktgröße; degenerierte Fälle bleiben ausdrücklich in der Deckung.

## Warum der Endpunkt zählt

Eine Folge ausgeschlossener rationaler L<U ist ohne bewiesene Kofinalität kein Optimalitätsbeweis. Selbst mit Kofinalität ist eine endlose Berechnung kein endliches Zertifikat. Für den geplanten endlichen Beweis braucht es einen uniformen Satz, eine scharfe Ungleichung mit Gleichheitsanalyse oder vollständige endliche Deckung plus Endspiele. Der Start bei b spart den schon ausgeschlossenen Bereich; die verbleibende kurze L-Spanne ist kein Beleg für einen kleinen Suchbaum.

Geprüfte Voraussetzungen: externe b-Schranke in `../../experiments/kleddamag-466001-full/theorem.json`; Konstruktion und algebraische U-Prüfung mit Belegpfaden in `../../reports/UNABHAENGIGES_MATHE_AUDIT.md`. Dieser Vertrag ist eine logisch hinreichende Spezifikation, noch kein implementierter vollständiger Solver. Unabhängige Prüfung: ROOT_DOMAIN_REVIEW.md.
