# Neue Schranken für den harten Kern – Arbeitsnotizen (F/schranke, ab 03.10.2026, 04:00)

Auftrag (03.10. ≈ 03:48): Server abgestellt; ohne Rückfragen an neuen Schranken arbeiten, bis eine Lösung da ist.
Rechner: nur der Mac (10 Kerne, 16 GB, stark fremdbelegt durch Lean-Läufe).  Evidenzstufen wie in RESULT.md.

## 1. Befund: warum das LP an den offenen Teilen nicht reicht

- **Verschmieren** (NUMERISCH, f10_c2 r.3.2, PR1, Lücke +0,043; `tools/frac_analyze.py`):
  - Die 7 Wandquadrate liegen im LP zur Hälfte achsparallel direkt an der Wand (y ≈ 0,5) und zur Hälfte um bis zu 45° gekippt mit Ecke an der Wand (y ≈ 0,7). Sie verteilen sich über die ganze Wandlänge.
  - Die Innenquadrate sind über das ganze Innere verteilt.
- **Lokale Platz-Schranken greifen nicht.** Etwa „höchstens K Quadrate schneiden einen Kreis“, „höchstens 4 Mittelpunkte in einem waagrechten Streifen“ oder „höchstens 1 Mittelpunkt in einer Scheibe vom Radius 1/2“:
  - Alle werden von einer gleichmäßig verschmierten Packung der Dichte 17/T² ≈ 0,78 erfüllt.
  - Die Scheiben-Schranke wird sogar von der Punkt-Site im selben Mittelpunkt beherrscht (Inkreis ⊂ Quadrat).
  - Die Unmöglichkeit bei T ist global.
- **Größenordnung:** Die globale Schranke von Kleddamag beweist 4,66001 ohne Fallunterscheidung. Zwischen 4,66001 und T = 4,6756 wächst die Fläche um 0,145 Einheitsquadrate. Die Lücken der harten Wurzelfälle (+0,06 … +0,19 in Einheiten der Normierungsklasse) haben dieselbe Größenordnung (VERMUTUNG: das LP ist im Kern eine Flächenschranke mit Randkorrekturen).
- **Was die Fallunterscheidung leistet** (VERIFIZIERT-EXAKT an Einzelknoten): Enge Neigungsbänder um eine Beinahe-Packung machen das LP scharf. Profilkinder schließen mit −0,008 … −0,16; die Kinder „alle Innenquadrate ≥ 36°“ an den Wurzeln schließen sofort.
  - Teile mit gemischten Neigungen kosten dagegen tiefe Bäume (Zählgitter, Ring- und Lageteilungen).

## 2. Richtung A – Knoten viel billiger machen (Struktur, keine neue Blattart)

Gemessen (03.10., Server): ein Start-LP kostet 4–30 CPU-min.
- Davon rund 25 % für eine reine Anzeigestatistik, inzwischen abgeschaltet.
- Prozessstart, Laden und Abbilden der Warmzeilen fallen bei jedem Knoten neu an.
- Die Iterationen des Schnittebenenverfahrens laufen lange aus (100–375).

Ideen, nach Aufwand geordnet:
1. **Geschwister im selben LP** (`tools/sib_batch.py`, Prototyp 03.10. 04:05):
   - Alle Kinder einer Zählteilung (Ring, Band, Gitter) haben dieselben Teilklassen. Also sind auch die Zeilen a(p)·w ≥ G_k gleich; nur die Zielkoeffizienten −n_k unterscheiden sich.
   - Ein Zeilenvorrat und eine warme Basis für alle n+1 Kinder.
   - Jedes Kind behält sein eigenes normierungsfreies Blattzertifikat (gewöhnliche Blätter).
2. **Alle Elternzeilen als Warmstart** (`--warm all`) statt nur der Stützzeilen: weniger Iterationen, größere LPs. Messung läuft.
3. **Verzweigung im Prozess:** Das LP-Objekt wandert den Baum hinab; Klassenänderungen werden als Spalten- und Zeilenänderungen eingespielt, die Basis bleibt warm.
4. **Prüfung bündeln:** Teilen Kinder dasselbe w und dieselben Klassenstücke, braucht die exakte Prüfung die Minima Γ_k nur einmal. Nur Σ n_k Γ_k > C ist je Kind zu prüfen (Prüfer-Cache; Änderung am Prüfablauf, nicht an der Blattart).

## 3. Richtung B – stärkere Schranken (neue Bahn- bzw. Blattart nötig)

- **Verschwendungs-Schranken.** Ein gekipptes Wandquadrat lässt Keile zwischen sich und der Wand, die kein anderes Quadrat erreichen kann. Ein Paar benachbarter Quadrate mit verschiedener Neigung lässt einen Keil zwischen sich.
  - Im Punkt-Site-LP sieht man das nicht. Ohne das Quadrat p wären diese Punkte für andere Lagen erreichbar; die Aussage ist bedingt, also von zweiter Ordnung.
  - Versuch einer Bahnart „Quadrat plus unerreichbarer Keil“: Die Gültigkeit verlangt R(p) ∩ R(q) = ∅ für je zwei überlappungsfreie Lagen. Bei benachbarten gekippten Wandquadraten können sich die Keile überschneiden. Eine eindeutige Zuordnung der Keilpunkte ist noch offen (Zuordnungsregel nur aus p selbst).
- **Stufe 2 (Paare):**
  - Variablen für Paare von Lagen mit Nichtüberlappung erzwingen „ist p hier, kann q nicht dort sein“.
  - Das ist teuer (Zeilen²) und bei gleichmäßigem Verschmieren ebenfalls schwach (Paarkorrelation ≈ Flächenargument).
- **Lemma „keine Zwischenneigungen“** (etwa kein Quadrat in [15°, 33°]): würde den Neigungsraum auf zwei schmale Bänder je Quadrat verkleinern.
  - Mit dem LP nicht direkt beweisbar: Knoten „ein Quadrat in [15°, 33°], Rest frei“ ändern das LP nicht (gemessen 02.10. 23:35: alle 8 solcher Knoten blieben bei +0,110).

## 3a. Neue Schranke „Wandschatten“ (ab 03.10., 05:00)

**Idee.** Liegt ein Quadrat p nahe an einer Wand, gibt es Punkte zwischen p und der Wand, die kein anderes Einheitsquadrat im Behälter erreichen kann, ohne p zu überlappen. Beispiele:
- die Keile unter einem gekippten Wandquadrat;
- ein Spalt unter 1 zwischen p und der Wand.

In jeder Packung sind diese Punkte leer. Das Punkt-LP sieht das nicht: Im fraktionalen Gemisch überdecken andere, p überlappende Lagen diese Punkte.

**Definitionen.** K = [0, L]².
- **Schatten:** Sch(p) = { s ∈ int K \ p : jedes Einheitsquadrat q ⊂ K mit s ∈ int q überlappt p (int q ∩ int p ≠ ∅) }.
- **Strahl-Schatten:** Jeder Site s bekommt eine feste Richtung d(s), die innere Normale der nächsten Wand (feste Reihenfolge bei Gleichstand). CSh(p) ist die Menge der s ∈ Sch(p), deren Strahl s + t·d(s) das Innere von p trifft und deren ganze offene Strecke bis zum Eintritt in p in Sch(p) liegt.

**Satz (BEWIESEN).** Für jede Packung (Inneres paarweise disjunkt) und jede Site s gilt Σ_i ( [s ∈ Kern(p_i)] + [s ∈ CSh(p_i)] ) ≤ 1.

*Beweis.*
- (a) Liegt s im Inneren eines p_i, so liegt s in keinem Sch(p_j) mit j ≠ i, denn p_i ist ein Einheitsquadrat, das s enthält und p_j nicht überlappt. Außerdem liegt s nicht in Sch(p_i), weil Schatten außerhalb von p_i liegen. Kerne liegen im Inneren.
- (b) Angenommen, s liegt in CSh(p) und CSh(p') für verschiedene p und p'. Beide Strahlen sind derselbe Strahl. Er tritt zuerst in eines der beiden Quadrate ein, etwa in p' (bei gleichem Eintritt überlappen sich p und p').
  - Direkt nach dem Eintritt liegen Punkte der Strecke von s nach p im Inneren von p'.
  - Nach Definition von CSh(p) lägen sie in Sch(p).
  - Das widerspricht (a), denn p' ist ein Einheitsquadrat, das p nicht überlappt.

**Folgerung.** Mit a'(p) = a(p) + Σ_{s ∈ CSh(p)} [Punkt-Bahn von s] gilt für jedes w ≥ 0 weiterhin Σ_i a'(p_i)·w ≤ Kosten(w). Die Regel-Bahnen bleiben unberührt. Das Blattkriterium Σ n_k Γ'_k > Kosten(w) mit Γ'_k ≤ min über die Klasse von a'(p)·w ist also gültig. Für die exakte Prüfung genügt jede untere Schranke von Γ'_k, zum Beispiel nur die Sites, die für alle Lagen einer Zelle sicher im Strahl-Schatten liegen.

**Größe** (NUMERISCH, `tools/shadow/shadow_area.py`, Wandquadrat in Wandmitte, Gitter 0,02, 90 Winkel; Bild `analysis/shadow_shapes.png`):

| Kippung | Schatten bei Wandkontakt | bei Abstand 0,05 | bei Abstand 0,10 |
|---|---:|---:|---:|
| 5° | 0,047 | 0,077 bzw. 0,106 bei 0,06 | 0,146 |
| 10° | 0,101 | 0,145 | 0,195 |
| 20° | 0,211 | 0,254 | 0,301 |
| 30° | 0,305 | – | 0,390 |
| 45° | 0,376 | 0,413 | 0,448 |

- Ein achsparalleles Quadrat mit Abstand g < 1 zur Wand beschattet den ganzen Streifen darunter, ohne die Enden: etwa g Flächeneinheiten.
- Im fraktionalen Gemisch von f10_c2 r.3.2 kommen Innenlagen mit Abstand 0,9995 zu zwei Wänden vor (Schatten ≈ 2 000 Sites, ≈ 1,6 Flächeneinheiten).

**Sch allein ist nicht disjunkt** (NUMERISCH, `tools/shadow/double_shadow.py`, `tmp/shadow/dbl_check.py`): Es gibt Taschen zwischen zwei Wandquadraten, in denen jedes Quadrat für sich den Punkt abschirmt. Beispiel: p = (1,370; 0,748; 52,2°), q = (2,597; 0,706; 71,9°), Punkt (1,975; 0,01); bei 3 600 Winkeln stabil. Die Strahlbedingung (CSh) ist also nötig.

**Numerik des Schattentests:**
- `tools/shadow/shadow_nb.py`: numba, etwa 30-mal schneller als numpy, Ergebnisse identisch.
- Ohne die kritischen Winkel 0° (wandparallel) und Kantenlage von p verfehlt die Abtastung schmale Fenster und überschätzt den Schatten um rund 25 %, vor allem bei Spalten knapp unter 1. Mit ihnen weichen 72 und 720 Winkel nur um 0,3 % ab.
- `tools/shadow/shadow_cert.py`: Prototyp der zertifizierten Prüfung. Stützhalbebenen von C × Winkelintervalle von q, je Paar ein 2D-Leertest per Clipping, adaptiv halbiert. Er bestätigt die numerischen Fälle; etwa 2 000 Boxen bzw. 10 ms je Region.

**Entscheidungstest** (NUMERISCH, Stand 05:54):

| Knoten | ohne Schatten | mit Strahl-Schatten, feste Zeilen | mit Strahl-Schatten nach Schnittebenen |
|---|---:|---:|---:|
| f10_c2 r.3.2 (j = 2, I0) | +0,039, nach 25 It. Stichproben-Separation +0,050 | −0,103 | schwache Separation −0,018 nach 17 It.; starke Separation −0,016 nach 5 It. (läuft) |
| f10_c2 r.3 (Wurzel, PR7) | +0,071 | – | schwache Separation +0,018 nach 3 It. (abgebrochen) |

- Den Hauptanteil der Schattenmasse tragen gekippte Innenquadrate (int.t1, 36–45°) mit Wandabstand 0,4–0,7, also mit Spalt unter 1.
- Danach folgen achsparallele Innenquadrate mit Spalt 0,999 und gekippte Wandquadrate.

**Offen:**
- Gewinn an weiteren Knoten (r.3.4 läuft).

#### Urteil 08:39: Die Schatten-Schranke trägt nicht (Separationsartefakt)

- **Mit exakter Separation keine Messbare Wirkung** (Bibliothek im Sweep):
  - f10_c2 r.3.2: +0,0457 statt +0,039, Wert nach 10 Iterationen.
  - Burns-Profil: −0,00775, identisch.
- **Ursache:** Die tragenden Lagen sitzen an Kontaktschwellen. Wenige Hundertstel daneben ist der Schatten weg, der Basiswert aber gleich. Die Stichproben-Separation des numerischen Laufs hat diese Nachbarlagen verfehlt; Störungen der Stützlagen liegen bis −0,048 je Quadrat unter G.
- **Grundsätzlich** gilt:
  - Die fraktionale Lösung mischt Alternativen am selben Ort, z. B. gekippt und bündig.
  - Der Schatten der einen Alternative wird von der anderen genau dort gedeckt, wo die erste fehlt. Die Summe bleibt ≤ 1.
  - Schranken erster Ordnung sehen nicht, ob zwei Lagen sich ausschließen oder gleichzeitig vorkommen. Dafür braucht es Information zweiter Ordnung.

## 3b. Exakter Weg für die Schatten-Schranke (Entwurf, 06:35; nach dem Urteil 08:39 nicht weiter verfolgt)

**Zertifikat für eine Box von Lagen** (`shadow_cert.certify_box`, Prototyp, Gleitkomma mit Sicherheitsrändern):
- q überlappt p nicht ⇔ eine Stützgerade von p trennt q und p.
- Je Richtung ψ der Stützgerade gilt min über die Box h_p(ψ) ≥ m(ψ) = c0·n_ψ − (Δu/2)|e_u·n_ψ| − (Δv/2)|e_v·n_ψ| + min_θ h_Q(θ, ψ).
- Alle Halbebenen jenseits von Stützgeraden der Box-Quadrate liegen also in {x·n_ψ ≥ m(ψ)}. Je (ψ-, φ-Intervall) bleibt ein 2D-Leertest.
- Große Boxen gehen: Spalt 0,5 mit Box 0,6 × 0,3; Spalt 0,8 mit 0,4 × 0,2. Etwa 10 ms je Box.
- Der frühere Kern-Ansatz (Schatten des Durchschnitts aller Box-Quadrate) war für große Boxen viel zu schwach.

**Bibliothek** (`shadow_lib.py`, Prototyp): Schattenboxen je (Site, Kippblock) im gedrehten Rahmen. Zertifiziert werden 85–93 % der numerischen Fläche, mit 40–190 Boxen je (Site, Kippung) und etwa 10 s Rechenzeit.

**Plan „eine Wand, verschiebungsinvariant“:**
- **Behälter:** Die Halbebene y ≥ 0 reicht, weil Sch_{y≥0}(p) ⊆ Sch_K(p) für jedes K ⊂ {y ≥ 0}. Die Bibliothek ist dann gültig für jede Familie, jedes T und jede Lage entlang der Wand; nahe Ecken ist sie vorsichtig.
- **Größe:** Je (Höhenklasse der Site, Kippblock) genügt eine Box-Liste, relativ zur x-Lage der Site.
- **Tabelle:** `wall_table.py` liefert y*(θ, Spalt, ξ) als Grundlage; die Rechnung läuft.

**Einbau:**
- (1) LP-Zeilen: a' mit Tabellen- bzw. Bibliotheksschatten.
- (2) Separation: Sweep mit den Schattenboxen als zusätzlichen Rechtecken, gewichtet mit w_s. Das gibt exakte Separation statt Stichproben.
- (3) Exakter Prüfer: `exact_box.geometry_box` bekommt dieselben Rechtecke, in exakten rationalen Koordinaten des Intervallrahmens, nach innen gerundet. Dazu kommt die einmalige exakte Prüfung der Bibliothek.
- Weitere Prüferänderungen sind nicht nötig; das Blattkriterium bleibt Σ n_k Γ'_k > Kosten.

**Verworfen: Schattenregeln mit Zeugenmengen** (Masken {s}, W_1 … W_r im Regelformat). Gültig wären sie über s ∈ CSh'(conv W). Für gekippte Innenquadrate bräuchte es aber sehr viele Zeugenmengen, und die Möbius-Terme wachsen mit 2^r.

**Befund 07:05: Eine Wand allein reicht nicht.**
- Die Wand-Bibliothek (Halbebene) liefert an den Stützlagen von f10_c2 r.3.2 keinen einzigen Schattentreffer. Der numerische Schatten im echten Behälter liefert Σ μ·Schatten = 0,32.
- Grund: Die tragenden Schatten sind Eck-Schatten gekippter Innenquadrate nahe einer Ecke, etwa (3,308; 3,337; 44°) mit Schattengewicht 0,42. In der Halbebene fehlt die zweite Wand, und Ausweichquadrate kommen von der Seite.
- Dazu kommen Spalt-1-Schatten achsparalleler Lagen. Sie hängen extrem an der Kippung (schon bei 0,5° ist der Schatten weg) und sind für das LP leicht zu umgehen, also unwichtig.

**Eck-Bibliothek** (`corner_table.py`, `corner_merge.py`, `shadow_sys2.py`; Rechnung läuft):
- Kanonische Lagen im Fundamentalbereich F = {c_y ≤ c_x ≤ L/2} der D4-Wirkung, im echten Behälter, Kippung [0°, 90°) in 0,5°-Schritten, Mittelpunktgitter 0,02.
- Je (Kippung, Site) Boxen; vorsichtig erodiert (4 Nachbarzellen und Nachbar-θ). Am Rand von F wird beschnitten, damit sich D4-Bilder nicht überlappen.
- Global gilt für eine Lage p mit g(p) ∈ F: s ∈ CSh(p) ⇔ g(s) ∈ CSh(g p).
- Probe θ = 44°: 739 Sites mit Boxen, im Mittel 63 Boxen je Site. Hochgerechnet sind das etwa 8 Mio. Boxen; vor der Zertifizierung muss das gröber werden.

**Schattenanteil der echten Verschwendung** (NUMERISCH, `tmp/shadow/waste_census.py`, Zensus-Konfigurationen bei Seite T, Gitter 0,01):

| Zensus | L − T | Verschwendung | davon Strahl-Schatten |
|---|---:|---:|---:|
| f10_c3 r.2.4.3 (Burns-nah) | 0,028 | 4,95 | 2,42 (49 %) |
| f9_c4 r.0.5.3.1 (Familie 1) | 0,086 | 5,12 | 2,41 (47 %) |
| f10_c2 r.4.4.3 | 0,102 | 5,16 | 2,04 (39 %) |
| f10_c3 r.0.5 | 0,076 | 5,07 | 2,62 (52 %) |

- In echten Beinahe-Packungen ist also etwa die Hälfte der Verschwendung Strahl-Schatten.
- Das LP gewinnt trotzdem nur 0,03–0,065, weil die fraktionale Lösung schattenfreie Lagen wählt: bündig an der Wand oder mit Spalt ≥ 1. Echte Packungen können das nicht, aus kombinatorischen Gründen.
  - Beispiel: Je Wand passen höchstens 4 bündige achsparallele Quadrate (L < 5). Der Rest des Wandstreifens muss gekippt, abgehoben oder leer sein, kostet also Schatten.
  - Fraktional sind dagegen 4,68 bündige Quadrate je Wand möglich.
- **Folge:** Ganzzahligkeitsregeln (Schwellenregeln entlang der Wand) und Schatten sollten zusammen deutlich mehr bringen als jedes allein. Die Wurzelrunden (rulecg) laufen im Baum mit Schatten.

**Besitz statt Kern (Verallgemeinerung, BEWIESEN):** Besitz(p) := Kern(p) ∪ CSh(p). In jeder Packung sind die Besitzmengen paarweise disjunkt; das ist genau der Satz in §3a.
- Kleddamags Regeln (Intersecting-Familien mit Budget 1, gewichtete Schwellen mit Budget ⌊Σa/k⌋) beruhen nur darauf, dass jede Site in höchstens einem Kern liegt. Sie bleiben deshalb gültig, wenn „Site im Kern“ überall durch „Site im Besitz“ ersetzt wird.
- Damit könnten auch die Regelspalten Schatten mitzählen. Im Sweep wäre der Feuerbereich einer Maske W dann ∩_{s∈W} (Kernbox(s) ∪ Schattenboxen(s)), was mehr Möbius-Terme ergibt. Das ist noch nicht umgesetzt.

**Idee „bedingte Schatten“** (für tiefe Knoten mit festgelegtem Rahmen; Gültigkeitsskizze wie bei CSh):
- Hat eine Klasse eine schmale Lagenmenge P_F mit nichtleerem Kern O_F, dann ist O_F in jeder Packung des Knotens belegt.
- Schatten bezüglich K \ O_F, ohne Punkte in ∪P_F, sind ebenfalls exklusiv.
- So ließen sich die Keile zwischen Rahmen- und Innenquadraten erfassen. Das sind die Hauptverluste in Burns-nahen Konfigurationen.
- Bei gebundenen (D4-) Klassen ist das nur sinnvoll, wenn die Hindernisse D4-invariant sind, etwa bei c4 mit allen Ecken.
- Danach der exakte Prüfweg: zertifizierte Schatten-Zugehörigkeit je Zelle über Stützgeraden. q vermeidet p genau dann, wenn eine Stützgerade von p die beiden trennt. Für jede Stützhalbebene H mit s ∈ H muss s in H ∩ K unüberdeckbar sein, und das ist ein 2D-Leertest je Winkelintervall von q.

## 4. Laufende Messungen (Mac)

- Warmstart an r.3.2.1 (beendet 05:10):
  - alle Elternzeilen: ausgeschlossen −0,0074, 188 Iterationen, 2 486 CPU-s;
  - nur Stützzeilen: −0,0074, 193 Iterationen, 2 205 CPU-s.
  - Kein Gewinn, Weg verworfen.
- Geschwister im selben LP (r.3.2): Je Kind etwa so teuer wie ein Einzel-LP (170–620 CPU-s), kein deutlicher Gewinn. Die letzten 2 Kinder laufen noch.

- `tmp/fbb/sib_r32.log`: Geschwister von f10_c2 r.3.2 in einem LP gegen die Einzel-LPs des Baums (3 211 CPU-s auf s17, unter Last).
- `tmp/fbb/warm_all.log` gegen `tmp/fbb/warm_support.log`: Kind r.3.2.1 mit allen bzw. nur den Stützzeilen der Eltern (im Baum 2 016 CPU-s).

## 5. Diagnose der Sättigung und billigere Runden (03.10., ab 08:50)

**Rundenverläufe der Wurzeln** (NUMERISCH, `tmp/rr_hist/root_rounds.txt`, alle archivierten PR-Runden):
- Von der Senkung auf festen Zeilen (M_first) bleibt nach der Neu-Separation nur etwa ein Drittel (Median 30–40 %, an allen Wurzeln gleich). Das LP weicht auf benachbarte Lagen aus.
- Die CPU je Runde wächst linear mit der Spaltenzahl (f10_c2 r.2: 676 s in PR1, 3 931 s in PR8), weil alle Spalten behalten werden, auch inaktive (PR8: 1 038 von 7 120 aktiv).
- Hochgerechnete Grenzwerte der Rundenfolgen (geometrisch, VERMUTUNG): f10_c2 r.2 etwa +0,02 … −0,01, f9_c3 r.1 etwa +0,06, f10_c3 r.2 etwa +0,17. Runden allein schließen die meisten Wurzeln nicht.
- Im PR8-Log liefern die ersten ~20 Iterationen ~90 % der Bewegung von M; die übrigen ~80 Iterationen kosten ~75 % der Zeit.

**Reichere lokale Regeln tragen nicht** (NUMERISCH, `tools/rule_probe.py`, f10_c2 r.2 PR8):
- Maximale Schnittfamilien auf 4/5/6 Sites (alle 12/81/2 646 Familien, exakt aufgezählt) fangen höchstens 1,062 / 1,063 / 1,071 Masse, 2-aus-3 schon 1,054.
- k-aus-n-Schwellen mit Budget ≥ 2: Masse/Budget höchstens 0,75, also keine Verletzung.
- Das Format würde solche Regeln tragen (Masken bis 6 Sites, gewichtete Schwellen; `rule_orbits`, `expand`), aber die Dualpackung bietet ihnen kaum Angriffsfläche.

**Ganzzahligkeit entlang von Geraden greift nicht** (NUMERISCH, `tools/line_probe.py`): Auf jeder Waagrechten bleiben in der Dualpackung ≥ 0,34 der Länge frei (Σ Sehnen ≤ 4,34 < T); höchstens 3,77 Quadrate haben eine Sehne ≥ 1 (ganzzahlige Grenze 4).

**Folgerung:** Die Restlücke ist kein lokaler Effekt (Cliquen, ungerade Kreise) und keine einfache Zählgrenze, sondern verteilt. Erste-Ordnung-Spalten nähern sich einem Grenzwert über 0; nötig ist Information aus Teilungen.

**Teilungen sind oft entartet** (NUMERISCH, `tools/split_study.py`, 302 archivierte Median-/Neigungs-Teilungen):
- Bei der Mehrzahl behält mindestens ein Kind genau die Elternlücke, z. B. f10_c3 r.1.6.0 (x-Teilung int.ring, n = 6): drei Kinder bei +0,046 wie der Elternknoten.
- Das schlechteste Kind gewinnt im Median 0,000 (x) bzw. 0,004 (Neigung).
- Deutung: Die optimale Dualfläche ist in der Teilungsrichtung breit; das LP verschiebt die fraktionale Anzahl ohne Kosten auf eine ganze Zahl.
- Prüfweg: `tools/face_range.py` bestimmt [min f, max f] der Teilmasse über der fast-optimalen Dualfläche. Enthält das Intervall keine ganze Zahl, werden alle Kinder geschnitten.

**Spaltenpool für Runden** (`tools/rulecg.py`, `RR_POOL=1`; Format, Export und Prüfer unverändert):
- Das LP enthält nur aktive Spalten und die neuen.
- Pool-Schließung nach dem ersten Lösen: alte Spalten mit negativen reduzierten Kosten unter der neuen Dualen werden nachgeladen. An f10_c2 r.2 (PR8 → PR9) kamen in 3 Durchgängen 423 + 114 + 26 hinzu. M_first ist damit identisch zum vollen System (7,016396), mit 2 037 statt 7 556 Spalten.
- Am Rundenende (ohne Ausschluss) dieselbe Prüfung, bei Bedarf Neustart mit allen Zeilen.
- Ohne Schließung war M_first um 0,0034 schlechter. Das deckt sich mit dem früheren Befund zu `NODE_PRUNE_BASE`: 2,5-mal schneller je Iteration, aber schwächer.
- Schnelle Kette (`tmp/rr_fast/run.sh`): Pool, `PURGE_MIN=4000`, `ROUND_FLAT=1e-3/5`. Der Vergleich mit der normalen Kette an f10_c2 r.2 läuft.

**Ausweichen um Splitterbreite** (NUMERISCH, `tools/evasion_probe.py`, f10_c2 r.2 PR8 → PR9f, 60 neue Punkt-Sites):
- Am neuen Site fällt die Tiefe von im Median 1,012 auf ≤ 1. Schon im Abstand 0,002 liegt sie bei 75 % der Sites wieder über 1 (Median 1,0035), im Abstand 0,01 bei 85 %.
- Das LP verschiebt die Überlappungs-Splitter also nur um etwa 0,002 neben den Site. Einzelne Punkt-Sites sind Nadelstiche in einem stetigen Tiefenfeld; das erklärt den Verlust von zwei Dritteln je Runde.
- Grobe Hochrechnung (verworfen): Splitter der Breite ε an allen Quadraten wirkten wie um ε verkleinerte Quadrate, ΔM ≈ 34·ε ≈ 0,07 bei ε = 0,002.
- **Gegenprobe** (NUMERISCH, `tools/excess_probe.py`, PR8): Der gesamte Überschuss ∫ max(0, Tiefe − 1) beträgt nur 0,0005 Flächeneinheiten. Die maximale Tiefe liegt bei 1,014. Tiefe > 1 gibt es auf 0,28 Flächeneinheiten, Tiefe > 1,01 nur auf 0,0007.
- Die Dualpackung ist also fast überall exakt tiefenzulässig. Die Lücke kommt nicht von Überlappung, sondern von echter fraktionaler Raumausnutzung (17,03 Flächeneinheiten Kernfläche bei Tiefe ≤ 1).
- Folgerung: Die Ausweich-Splitter kosten die Runden Zeit, tragen aber kaum Wert. Der Grenzwert erster Ordnung liegt vermutlich nahe am jetzigen Wert. Das passt zu den Hochrechnungen aus den Rundenfolgen.
- Gegenmaßnahme im Test: Bündel-Bepreisung (`PR_CLUSTER=1`, `pricing.cluster_points`). Zu jedem Maximum kommen bis zu 4 Nachbarpunkte im Abstand 0,002/0,004 hinzu, sofern ihre Tiefe > 1 ist. Der Pool hält das LP trotz mehr Spalten klein.

## 6. Spaltenbibliothek über alle Zustände (03.10., ab 10:40)

**Idee.** Alle Bäume und Runden haben zusammen über 11 000 Zustände erzeugt, jeder mit eigenen Punkt- und Regel-Spalten. Jede dieser Spalten ist für **jedes** LP gültig:
- Gültigkeit kommt nur aus der Disjunktheit der Kerne. Die Regelstruktur prüft `expand()` exakt; Klassen und Wurzel spielen keine Rolle.
- Alle Familien benutzen dieselbe Basis (`kopt.scaled_system(LF)`) und dasselbe native Gitter. Die Spalten lassen sich also ohne Umrechnung übertragen.

**Bisher ungenutzt.** Ein Knoten bekam nur die aktiven Spalten seines Vorfahren. Was tiefe Knoten (schmale Klassen, andere Dualpackungen) gefunden haben, kam nie an die Wurzel zurück.

**Umsetzung:**
- `tools/lib_build.py` sammelt die im Quellzustand aktiven Spalten, dedupliziert:
  - Punkt-Bahnen über die sortierte native Bildmenge;
  - Regeln über `rule_orbits.canon_key`.
- `rulecg.py` mit `RR_IMPORT=lib.pkl`:
  - geometrischer Vorfilter mit der D4-symmetrisierten Dualen: Tiefe bzw. Feuermasse > Budget·(1+λ), was rc < 0 entspricht;
  - danach die gewöhnliche rc-Prüfung auf den Stützzeilen;
  - je Runde höchstens `PR_NPTS_KEEP` Punkte und `PR_NRULES_KEEP` Regeln.
- Pool und Verdichtung (`RR_COMPACT`) halten das LP klein. Inaktive Spalten fallen weg und kommen über den Vorfilter zurück, wenn die Duale sie wieder braucht.

**Wirkung** (erstes LP auf festen Zeilen, f10_c2 r.3 ab PR7, Lücke +0,0708; NUMERISCH):

| Spalten | Lücke |
|---|---:|
| normale Bepreisung | +0,036 |
| + Spalten eines Nachbar-Wurzelzustands | −0,028 |
| + Familienbibliothek | −0,140 |

Nach der Neu-Separation bleiben in der ersten Runde ≈ −0,03 (laufend; RESULT 12:13).

**Deutung.** Der scheinbare Grenzwert erster Ordnung (§5) war ein Grenzwert der Bepreisung, nicht der Relaxation. Die lokale Bepreisung findet nur Maxima der aktuellen Dualpackung. Die Bibliothek enthält Spalten gegen viele verschiedene Dualpackungen aus allen Knoten; das LP kann ihnen nicht mehr durch kleine Verschiebungen ausweichen.

**Prüfweg unverändert.** Ein Ausschluss ist ein gewöhnliches Regel-Blatt (Basis-Präfix + Zusatz-Punkte + Zusatz-Regeln). Vor dem Export wird verdichtet (`tools/compact_state.py`), dann laufen Python- und JS-Prüfer (`tools/cert_root.sh`).

**Rundensteuerung mit Bibliothek** (`rulecg.py`, Stand 03.10. 19:30):
- `RR_POOL_SHRINK=1`: Nach dem ersten Lösen bleiben nur die Spalten mit w > 0 im LP (aus etwa 6 000 werden 400–700).
- `RR_REFRESH_IT=8`: Nach je 8 Iterationen werden die reduzierten Kosten aller Spalten der Runde unter der aktuellen Dualen berechnet.
  - Fehlende Spalten mit rc < −0,02 werden nachgeladen.
  - Spalten im LP mit w = 0 und rc > 0,3 fallen weg.
  - Beim Neuaufbau kommen nur Stützzeilen und fast bindende Zeilen (Schlupf < 0,05) mit; neue Zeilen bleiben.
  - Ohne diese Auffrischung überschätzte das LP M stark: das verkleinerte LP stieg auf 7,21, nach dem Nachladen von 2 213 Spalten lag M bei 6,99.
- **Ende einer Runde:**
  - flach über der Grenze → höchstens eine Auffrischung, dann Ende;
  - kleine Auffrischung (|ΔM| < 0,002) → bis zur vollen Konvergenz (Schrittweiten 16, 4, 1);
  - sonst Budget.
- Behobene Fehler (03.10. nachmittags):
  - Abschnitte ohne Übergang zur vollen Konvergenz liefen bis zum Budget im Kreis.
  - Ohne Zeilenfilter wuchs das LP über 12 000 Zeilen; danach Simplex-Zeitgrenze und IPM-Rückfall.

**Erster Wurzelschluss mit dieser Methode (03.10. 22:40, VERIFIZIERT-EXAKT):** f11_c2 r.2 in Runde PR11L, an der Wurzel ohne Teilung; Ketten-CPU 9,17 h (RESULT 22:55).

**Nachsteuerung ab 23:00** (nur neue Runden; laufende Prozesse behalten ihre Einstellungen):
- `CHECK_BELOW=0.003` (`code/capped_lp.py`, Standard 0,02 wie bisher): Die periodische Float-Prüfung (alle 5 It.) läuft schon ab M < need − 0,003. Bei Wurzeln, die bei −0,005 … −0,015 konvergieren, kann so der Ausschluss vor der langen Feinkonvergenz (Schrittweiten 4 und 1) erkannt werden. Die Prüfung verwirft billig über die Achtel-Intervalle.
- `ROUND_FLAT_MARGIN=0.002` statt 0,006: Runden, die flach knapp über der Grenze liegen (z. B. 7,001–7,005), enden nach einer Auffrischung, statt voll zu konvergieren. Ihr Wert hätte ohnehin nicht ausgeschlossen; die Duale reichen für die nächste Bepreisung.
- Eintragung automatisch: `tmp/rr_lib/autocert.sh` → `tools/cert_root.sh` → bei Python PASS + JS PASS + gleichem Überschuss `tools/root_close.sh` (`tools/root_tree.py` mit allen Runden-Logs des Wurzelfalls nach `tools/root_logs.py`, dann `tools/tree_certify.py`, UI-Export, Tabellen).

**Zeilen-Purge (04.10., 00:30–01:30, NUMERISCH):** Von den 13 295 Zeilen eines konvergierten Wurzel-LPs (f11_c2 r.2 PR11L) sind 2 692 straff; das LP nur aus ihnen hat dasselbe M und löst 5–25× schneller (`tools/lp_speed.py`). Relativer Schlupf der übrigen: 755 unter 10⁻⁴, 3 706 zwischen 10⁻⁴ und 10⁻³, 5 395 zwischen 10⁻³ und 10⁻², 436 darüber. Der alte Purge (2 %) löschte fast nichts. Neu in `run.sh`: `PURGE_SLACK=1e-4 PURGE_AGE=3 PURGE_MIN=3000 RR_ROW_SLACK=1e-4 RR_POOL_PASSES=0`, gelöscht wird nur in Schrittweite 16 (in den Feinstufen erzeugte die Rückkehr gelöschter Zeilen Restverletzungen, an denen der True-Check knapp scheiterte). Fehler dabei gefunden: `purge_old` kürzte `mu`/`rowval` nicht mit.

**Rundenende und Spaltenerhalt (04.10., 02:00–02:56, NUMERISCH):** Rundenendwerte nach Flach-Abbruch plus Auffrischung sind nur untere Schranken des konvergierten Werts der Spaltenmenge (f9_c3 r.1 PR13L: gemeldet +0,0080, konvergiert ≈ +0,029; `tools/converge_state.py`). Mit scharfem Zeilenfilter bei der Auffrischung gingen beim Verdichten Spalten mit w = 0, aber rc < 0 verloren (Rückschritt über drei Runden). Abhilfe: `RR_COMPACT_RC=0.05` (Spalten mit rc < 0,05 bleiben), Zeilenfilter der Auffrischung 0,05, `PURGE_AGE=6`. Import-Kappen adaptiv (Lücke > 0,01: 8 000/6 000), nach A/B an f9_c3 r.0.

**Große Importe (04.10., ab 02:56, NUMERISCH):** Bei Lücke > 0,01 importiert jede Runde bis zu 8 000 Punkt- und 6 000 Regel-Bahnen aus der globalen Bibliothek (sonst 3 000/2 000). Erste Runden damit: f10_c2 r.5 +0,119 → Flach-Wert +0,013, f9_c3 r.2 +0,100 → +0,035, f9_c4 r.0 +0,120 → +0,074 (je 0,7–1,3 CPU-h). Die Auffrischung holt seit 04:17 höchstens 3 000 Spalten je Schritt (`RR_REFRESH_MAXADD`), sonst wuchs das LP nach It. 8 auf 12 000 Spalten (70–280 s je Iteration).

**LP-Kosten (04.10., 09:42–10:15, NUMERISCH, `tools/lp_speed2.py` an f9_c3 r.0 PR13L, 4 200 Spalten, 3 486 Zeilen):** kaltes Lösen ≈ 104 s; Warmlösung nach +200 Zeilen 60–110 s mit 600–4 300 Simplexschritten, gleich für den Standard, Devex (`simplex_dual_edge_weight_strategy=1`) und den primalen Simplex (`simplex_strategy=4`). Das LP ist stark entartet; HiGHS-Optionen helfen nicht. Die Warmlösung ohne Kostenstörung (`LP_TUNE`) läuft 2–4 Mal je Runde in ihre 120-s-Grenze.
