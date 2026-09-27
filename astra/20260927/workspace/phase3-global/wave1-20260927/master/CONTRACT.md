# Mathematische Importschnittstelle

Das Ziel ist ausschließlich T=467/100. Ein Winkelparameter ist t=tan(theta/2), mit cos(theta)=(1−t²)/(1+t²) und sin(theta)=2t/(1+t²). Weil ein Quadrat unter 90°-Drehung invariant ist, genügt theta∈[-45°,45°]. T0=4143/10000 ist eine rationale Obergrenze für tan(22,5°): T0²+2T0−1>0. Die vier geschlossenen Intervalle des dritten Piloten überdecken [-T0,T0] exakt, mit gemeinsamem Rand. Sie sind keine vier gleichbreiten Winkelintervalle in Grad.

Tile t=x+6y hat die geschlossene Box [1/2+xw,1/2+(x+1)w]×[1/2+yw,1/2+(y+1)w], w=(467/100−1)/6=367/600. Es gilt 2w²<1. Verschiedene Einheitsquadrate enthalten disjunkte offene Kreise vom Radius1/2, deshalb ist ihr Mittelpunktabstand mindestens1; ein Tile enthält höchstens einen Mittelpunkt. Für einen vollständigen Master muss jedes Quadrat genau einem Tile zugeordnet werden, etwa mit deterministischen Regeln auf Grenzen. Erst danach werden die Tilebedingungen durch geschlossene Boxen relaxiert. Bloßes mehrfaches Zählen desselben Grenzmittelpunkts als mehrere besetzte Tiles ist unzulässig.

Literal ℓ=tile+36*klasse steht im Export für ein zugewiesenes Quadrat in genau dieser geschlossenen Tilebox und diesem geschlossenen Winkelintervall. Der Pilot behandelt stets verschiedene Tiles und verschiedene Quadrate. Ein geprüftes Zertifikat zu Literalen ℓ1,…,ℓr begründet ¬ℓ1∨…∨¬ℓr als Klausel im so definierten Master. Zusätzliche Quadrate können eine bereits unmögliche Teilkonfiguration nicht realisieren. Es werden weder Translationen, Spiegelungen, Intervalleinengungen noch andere T-Werte stillschweigend importiert.

Der Oracle verwendet äußere notwendige Paarbedingungen, ermittelt Float-Farkas-Multiplikatoren und produziert einen vollständigen Disjunktionsbaum. check_proof.py regeneriert die geometrischen Bedingungen und prüft mit Fraction:
- rationale Container-/Boxgrenzen;
- überdeckende Normalenfamilien, alle verbleibenden Disjunkte;
- ausgeschlossene Boxäste mit strikter Ungleichung;
- Farkas-Multiplikatoren ≥0 und strikt widersprechende rationale Summen.

Float-FEAS ist weder ein Packingzertifikat noch eine global mögliche Zelle; es bleibt OPEN. UNK bleibt OPEN. Float-INF wird nur nach exakter Prüfung CLOSED. Alle gespeicherten Trainingssupports bleiben vollständig erhalten, es wird keine gefährliche Supportverkürzung anhand von Multiplikatoren vorgenommen. Die im Bericht genannte 'effective_support' zählt lediglich im Proof erwähnte Quadratindices. Sie beweist weder Minimalität noch geometrische Realisierbarkeit aller echten Teilmengen.

Einheitskreis-Sanity: Für jedes Paar wird das Maximum der möglichen euklidischen Mittelpunktdistanz über beide Boxen exakt geprüft. Auf diesen vollständigen verschiedenen Tiles liegt sein Quadrat stets≥1. Damit wird kein hier verwendeter Konflikt allein durch diesen billigsten Paarvorfilter geschlossen. Der ursprüngliche Oracle führt darüber hinaus seine Box-/Paar-Disjunktionsprüfungen selbst aus. Ein separater kompletter Zwei-Quadrat-Test misst stärkere Paarkonflikte; FEAS dort belegt ausschließlich Feasibility der Relaxation.

Der Fraction-Prüfer ist eine kleine unabhängige Implementierung gegenüber dem Float-Oracle, aber kein formal im Beweisassistenten geprüfter Kernel. Die mathematische Korrektheit der geometrischen Überdeckungslemmata und der Python/Fraction-Ausführung gehört zur Vertrauensbasis. Es gibt keine externe Master-UNSAT-Behauptung. Die vollständige endliche Heldoutliste ist bewiesen überdeckt; viele dieser Zellen bleiben ausdrücklich offen. Globale Winkel-/Tilezustände außerhalb der lokalen Ecke und die Endpunktfrage bei U bleiben unentschieden.
