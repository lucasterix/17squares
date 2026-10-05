# Vollständige Konfliktüberdeckung durch Bikliquen

**BEWIESEN – endliche kombinatorische und LP-Semantik.** Die geometrische
Gültigkeit des verwendeten Konfliktgraphen ist eine gesonderte Voraussetzung.
Der aktuelle Eingangsgraph ist NUMERISCH. Diese Aussage schließt für sich
keinen kontinuierlichen Packungsknoten aus.

Sei G ein einfacher ungerichteter Graph auf einer endlichen Menge V. Für eine
vollständige bipartite Teilstruktur U×W von G, U und W disjunkt, sind alle
Paarbedingungen x_u+x_w≤1, u∈U, w∈W, äquivalent zur Existenz einer **stetigen**
Hilfsvariablen b mit

    0≤b≤1,  x_u≤b für u∈U,  x_w≤1−b für w∈W,

sofern 0≤x_v≤1. Die zweite Form impliziert jede Paarbedingung durch Addition.
Umgekehrt setze b=max({x_u:u∈U}∪{0}). Jede Paarbedingung liefert
b≤1−x_w. Die Grenzen von b folgen aus denen der x_u. Insbesondere muss b
nicht ganzzahlig sein. Auch die projizierte LP-Zulässigkeitsmenge stimmt exakt
mit sämtlichen vertretenen Paarkanten überein. Zusätzliche Cliquenzeilen
können stärker sein und werden deshalb im vorhandenen Modell behalten.

## Vollständiger, deterministischer Überdeckungsbaum

Ordne die aktiven Variablen v_0,…,v_(N−1). Setze
A_i={j>i:{v_i,v_j}∈E(G)}. Damit hat jede ungerichtete Kante genau eine
Orientierung. Ein binärer Baum zerlegt [0,N) bis zu einzelnen Indizes. Für
einen Baumknoten mit Blattmenge I definiere C_I=∩_(i∈I) A_i. Der Wurzel gebe
den leeren Elternbereich. Der Knoten vertritt die Biklique

    {v_i:i∈I} × {v_j:j∈C_I\C_parent(I)}.

Ihre Seiten sind disjunkt: Für j∈I enthält A_j den Index j nicht. Jede
Crosskante gehört zu G, da der rechte Index in sämtlichen A_i der linken
Seite liegt. Entlang eines Wurzel-Blatt-Pfads wachsen die C_I monoton.
Die Differenzmengen zerlegen deshalb A_i disjunkt. Jede orientierte Kante
(i,j) wird genau einmal vertreten. Leere Differenzmengen dürfen entfallen.
Somit ist die Gesamtüberdeckung vollständig und die Identität
Σ_I |I|·|C_I\C_parent(I)|=|E(G)| gilt.

`tools/pose_biclique_cover.py` kontrolliert zusätzlich jede Crosskante,
rekonstruiert jede orientierte Nachbarzeile durch Ganzzahl-Bitmengen und
prüft deren Gleichheit einschließlich der Disjunktheit der Beiträge. Die
Datei enthält die beiden Seitenlisten aller Bikliquen, die aktive Variablen-
menge und die SHA-256-Bindung an Graph, Domänen und Modell. Die konkrete
Geometrie muss unabhängig davon exakt bestätigt werden, bevor der Graph
als Bestandteil eines Packungsausschlusses gelten kann.

## Voraussetzungen für Baum-Replay und Lean

Auch die rechte Seitenmenge jeder Biklique kann disjunkt in maximal
enthaltene Knoten derselben Mengenhierarchie zerlegt werden. Für jeden
inneren Hierarchieknoten I führe eine stetige Variable a_I∈[0,1] ein; für
ein Blatt {i} setze a_{ {i} }=x_i. Die Zeilen a_child≤a_parent implizieren
x_i≤a_I für alle i∈I. Für jeden vertretenen vollständigen Block I×J
verlange a_I+a_J≤1. Damit gelten alle Cross-Paarbedingungen. Umgekehrt
erfüllt a_I=max_(i∈I) x_i sämtliche Hierarchiezeilen; wenn alle
Cross-Paarbedingungen gelten, ist auch max_I x+max_J x≤1. Die projizierte
LP-Menge bleibt somit genau die der vollständigen Paarkanten. Diese
Hierarchie verwendet nur zweimal so viele Verbindungszeilen wie innere
Baumknoten und eine Zeile je vollständigem Block.

Für ganzzahlige Posevariablen dürfen auch die a_I binär verlangt werden.
Ergänzt man a_parent≤a_left+a_right, so stellen die drei Kind-Eltern-Zeilen
exakt das logische Oder dar. Jede ursprüngliche binäre Belegung hebt sich
durch a_I=max_(i∈I)x_i auf diese Form. Umgekehrt bleiben alle ursprünglichen
Konflikte notwendig. Die Ganzzahl-Zulässigkeitsmenge ist nach Projektion
unverändert. Auch die zusätzliche Oder-Obergrenze verändert bei stetigen
Variablen die projizierte Paar-LP-Menge nicht: Die Maximalwahl erfüllt sie.
Diese Variante dient der Suchreihenfolge in ganzen geometrischen Gruppen;
sie ist keine neue geometrische Kapazitätsannahme.

Ein notwendiges Posemodell benötigt eine vollständige äußere Überdeckung
aller erlaubten Quadratstellungen und einen bewiesenen Überlappungstest für
jede Konfliktkante. Der endliche Bikliquenreplay prüft danach lediglich
Inklusion und vollständige Kantenüberdeckung. Die Hilfsvariablen werden mit
obiger Maximalwahl eingeführt. Ein exakter Widerspruch im erweiterten Modell
ergibt einen Widerspruch im ursprünglichen Modell. Ein HiGHS-Status allein
ist NUMERISCH und kein solches Zertifikat.
