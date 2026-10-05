# BEWIESEN: ganze Wandbesetzung als notwendige Restladung

Es gelten die bewiesene physische Zuordnung und Kapazität höchstens zwei
Mid-Quadrate pro Wand bei vier Eck-/Hugankern. Ein ganzes Mid-Inventar m
verteilt sich daher auf vier Werte n_w∈{0,1,2} mit Summe m. Bei Wert zwei
wählt die Packung ein Paar verschiedener, miteinander verträglicher Mid-Posen
derselben Wand. Bei Wahl einer externen Pose j müssen beide außerdem mit j
verträglich sein. Ist j selbst ein Mid-Quadrat, bleiben an seiner Wand höchstens
ein weiteres und insgesamt m−1 übrige Mid-Quadrate.

Sei d_v≥0 eine gültige Zusatzladung jeder Pose und B ihr globales Budget.
Für jede Wand nimmt man bei Besetzung null die Untergrenze null, bei eins
das kleinste kompatible d_v und bei zwei das kleinste d_v+d_u eines
kompatiblen Paares. Das Minimum über sämtliche vier Wandzählwerte mit richtiger
Gesamtzahl ist eine notwendige Untergrenze für die gesamte übrige Mid-Ladung.
Eine vollständige dynamische Programmierung über die vier Wände berechnet
dieses Minimum exakt als endliche Rechnung. Interwall-Konflikte dürfen dabei
weggelassen werden, weil das die Untergrenze nur schwächt.

Die übrigen Klassengruppen liefern zusätzliche notwendige Untergrenzen:
pro besetzter tatsächlicher Ecke ein Minimum, für Hug, Ring und Kern jeweils
die Summe der benötigten kleinsten verschiedenen kompatiblen Posewerte.
Diese Gruppen sind disjunkt; die gewählte Pose j wird aus ihrer Restgruppe
entfernt und ihre Zusatzladung separat gezählt. Innerhalb der Restgruppen
nicht beachtete Paarkonflikte schwächen die Aussage ebenfalls nur.

Übersteigt diese gesamte Untergrenze B, ist j unmöglich. Ohne fixierte Pose
liefert dieselbe Rechnung eine globale notwendige Untergrenze. Jede positive
Kombination mehrerer unabhängig gültiger Zusatzladungen darf ebenso verwendet
werden; ihr Budget wird mit denselben Faktoren kombiniert. Die Minima der
Kombination werden neu berechnet und nicht aus unabhängigen Optimallagen
zusammengefügt.

Die konkrete Rechnung arbeitet mit Float-Gewichtsfeldern und einem Float-
Konfliktgraphen und bleibt NUMERISCH. Ein exakter Abschluss benötigt rationale
Gewichte, unabhängige Stückminima und Konflikte sowie den vollständigen
endlichen Paar-/DP-Replay. Dies ist keine konstante Paarladung Γ=2.
