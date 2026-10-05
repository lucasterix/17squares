# Nichtanker im verbreiterten Wandstreifen

## Inneres Wandbudget — BEWIESEN

Voraussetzung sind vier verschiedene Eck-/Huganker mit c+h=4, Eckzentren in Tiefe ≤4/5 und Hugzentren mit den kanonischen Koordinaten in [4/5,6/5]×[0,4/5]. Setze s=999999999/10^9. Für jedes D∈[6/5,5/4] gelten die bereits exakt geprüften Wandpotentiale q_D>2/5, h+q_D≥1 und die paarweise disjunkten offenen Wandintervalle. Der Ankersättigungsbeweis gilt auch bei diesem D: Alle vier Anker treffen jeweils die beiden zugehörigen Marker streng; jede der acht Markerregeln hat Kapazität eins. Kein Nichtanker trifft einen Marker.

Sei ein Nichtanker an der unteren Wand in Tiefe y≤D. Er vermeidet den Marker s, also |x−s|≥q_D. Der äußere Ast x≤s−q_D ist unmöglich: Dann ist an der linken Wand die Normaltiefe x<D, während die Tangentialkoordinate y die Ungleichungen s−y≤s−h<q_D und y−s≤D−s<2/5<q_D erfüllt. Er träfe deshalb streng den linken Marker s. Symmetrisch entfällt der äußere Ast am anderen Wandende. Es folgt

x−q_D≥s,  x+q_D≤T−s.

Alle offenen Potentialintervalle der Nichtanker dieses Wandstreifens liegen somit in [s,T−s] und sind paarweise disjunkt. Daher

Σ Nichtanker 2q_D(α) ≤ T−2s.

Das gilt für sämtliche Nichtanker, einschließlich wandnaher Innenquadrate. Eine mögliche Zählung eines Quadrates an mehreren Wänden schwächt keine der getrennten notwendigen Wandungleichungen. Als uniforme Folge sind höchstens drei Nichtanker im Streifen der Tiefe D möglich, denn vier Intervalle hätten zusammen Länge >16/5>T−2s.

## Höchstens zwei Nichtanker bis Tiefe 24/25 — BEWIESEN

Verwende die gesättigten Marker bei Tiefe 6/5. Für Nichtanker mit tatsächlicher Tiefe ≤24/25 gilt der zuvor bewiesene Ausschluss der äußeren Äste unverändert. Ihre Tangentialzentren liegen daher zwischen s+q_(6/5) und T−s−q_(6/5).

Eine neue rationale Potentialuntergrenze ist q_(24/25)(α)>47/100. Mit t=tan(α/2) und positivem Nenner 100(1−t^4) entspricht dies der Positivität

P(t)=3−46t+200t²−146t³+97t⁴.

Eine lückenlose rationale Bernsteinzerlegung über [0,20711/50000] prüft P>0. Angenommen, drei Nichtanker im Streifen seien nach ihrer Tangentialkoordinate sortiert. Die zwei Zwischenräume liefern eine Gesamtspanne >4·47/100=47/25. Die gesättigten Marker liefern dagegen eine Spanne <T−2s−4/5. Der exakte Zielwert erfüllt T<2s+47/25+4/5; Widerspruch.

Damit liegen höchstens **zwei Nichtanker je physischer Wand bis Zentrumstiefe 24/25**, ohne ein gemeinsames Neigungsband oder eine Referenzpackung vorauszusetzen. Der Satz erweitert die bisherige Mid-Kapazität auf Innenquadrate in einem breiteren Streifen.

## Anwendung und Reichweite

Für eine endliche Posebelegung erhält eine Variable einen Wandkoeffizienten nur, wenn ihre gesamte äußere Posebox im betreffenden Streifen liegt. Ein rationales Minimum des Potentials über das ganze signierte Winkelintervall liefert einen gültigen unteren Längenkoeffizienten. Entfallen zusätzliche Variablen, bleibt eine notwendige Relaxation. Die Kapazität zwei bis Tiefe 24/25 wird analog auf sicher enthaltene Nichtanker angewendet.

**OFFEN:** Wirkung dieser neuen Zeilen auf den vollständigen Ganzknotenausschluss. Die geometrische Gültigkeit allein erfüllt G1 nicht.
