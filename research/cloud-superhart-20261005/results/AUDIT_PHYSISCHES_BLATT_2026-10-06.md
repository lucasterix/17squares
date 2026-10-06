# Unabhängiges Audit: physisches Blatt f9_c4 r.0.5.3.0.1–.4 (06.10.2026, Cloud-Sitzung)

**Gegenstand.** Branch `solo/superhart-nachlieferung-20261005` @ 4a1a44185, Ordner
`research/cloud-superhart-20261005/solo-nachlieferung-20261005/`:
- `PHYSISCHES_BLATT_BEWEIS.md`;
- die Blattprüfer `files_new/…/tools/verify_physical_leaf.py` und `files_new/…/code/verify_physical_leaf.js`;
- die Profilprüfer `files_new/…/tools/verify_physical_profile.py` und `files_new/…/code/verify_physical.js`;
- die Erweiterung `patches/tools_tree_certify.py.diff`;
- die Daten `data/leaf_r.0.5.3.0.{1..4}/`, `data/physcert/full_chain.json` und `data/tree/`.

Diese Sitzung hat Blatt, Beweis und Prüfer nicht verfasst. Auftragsgemäß wurden die zwölf Wandfall-Zertifikate **nicht** neu
gerechnet. Die schweren Profilprüfer (Python ≈ 20 min, JS ≈ 90 min je Zertifikat) wurden ebenfalls nicht erneut
ausgeführt.

## 1. Beweis (gelesen gegen superhart PHYSISCHE_PROFILE_BEWEIS.md §1–§3)

| Schritt | Prüfung | Urteil |
|---|---|---|
| Skalierung L ≤ T → T | Zentren werden mit λ ≥ 1 gestreckt, die Quadrate bleiben Seite 1, Disjunktheit und Einschluss bleiben erhalten | korrekt |
| §2 Stücke | D4 = {ρ^k} ∪ {σρ^k}; das Stück g(Box) trägt das Vorzeichen von g, weil Drehungen die Orientierung mod 90° erhalten und Spiegelungen sie umkehren. Die Vereinigung ist D4-invariant | korrekt |
| §3 Ecken | Zentrum in [1/2, D]² wegen der Halbbreite ≥ 1/2; Zonendurchmesser 0,3·√2 < 1; vier Quadrate in vier Zonen | korrekt |
| §3 Mid-Wand | Abstand ≤ D zu genau einer Wand, ≥ 6/5 zu den Nachbarwänden; Wandzuordnung eindeutig. Genau zwei D4-Elemente bringen W nach unten; die Box ist σ-symmetrisch, also beide Vorzeichen | korrekt |
| §3 Wandkapazität | Tiefendifferenz ≤ 3/10. Längsabstand ≤ 19/20 gäbe Abstand² ≤ 397/400 < 1. Fünf Zentren bräuchten > 19/5 > T − 1. Beide Eckquadrate einer Wand liegen in ihrem Streifen ⇒ höchstens 2 Mids | korrekt |
| §3 Wandzahlen | 16 Vektoren: (2,1,1,1) ×4, benachbarte Zweien ×8, gegenüberliegende Zweien ×4; drei Bahnen der Diedergruppe des 4-Zyklus | korrekt (selbst nachgezählt) |
| §4 Ladung | Jedes Bild einer Regel ist für sich gültig. Punkt: jede Site liegt in höchstens einem Kern. Gewichtete Schwelle: Σ über Eltern ≤ Σa, also höchstens ⌊Σa/k⌋ Auslösungen. Schneidende Masken: zwei Gewinner bräuchten disjunkte Sitemengen. Keine dieser Begründungen braucht D4-Vollständigkeit | korrekt |

Kein Einwand gegen den Beweis. Hinweis zur Dokumentation: Die Eckzonen im Profil sind `[0, D]²` und deren Bilder, also
Obermengen von `[1/2, D]²`. Das ist zulässig, sollte im Text aber ausdrücklich als Obermenge stehen.

## 2. Prüfer (gelesen gegen den Beweis)

- **Profilprüfer Python/JS.**
  - Das Budget wird je Bild exakt neu berechnet: Punkt = Gewicht, Schwelle = Gewicht·⌊Σa/k⌋, Masken = Gewicht.
  - Γ ist das Minimum über alle Stücke und alle Kettenintervalle; für Vorzeichen −1 wird das Spiegelbild der Sites und
    der Box (x ↦ L − x) bei +θ ausgewertet.
  - Die Kette wird lückenlos geprüft, ebenso der Kern streng im Elternquadrat.
  - Die Bildreihenfolge ist für die Gültigkeit unerheblich, weil Budget und Ladung dieselbe Gewichtsliste benutzen.
  - Kleinigkeit: Python prüft `LNAT == base L` nicht ausdrücklich; JS verlangt L = 4613/1000.
- **Blattprüfer Python/JS.**
  - Geprüft werden die Struktur des Knotens (corner 4 in [0,D]², mid 5 mit genau der Box [6/5, T−6/5]×[0,D], sonst int…),
    die Vollständigkeit der Vertreter (16 Vektoren, je genau ein Vertreter) und das Profil P_c(N) als exakte Mehrmenge aus
    Stücken, Vorzeichen, Kettenbereich und Zahl.
  - Außerdem PASS beider Profilberichte, der SHA-256 der Zertifikatdatei und der PY/JS-Abgleich von Überschuss und Minima.
  - Die Vorzeichenmenge `signs = [1]` der Knotenklassen prüft erst `tree_certify` (`phys_ok`), nicht der Blattprüfer. Im
    Verbund ist das in Ordnung.
- **tree_certify (`phys_ok`).**
  - Knotenklassen gleich der Blattprüfung, Kette gleich der Baumkette, beide Blattberichte PASS mit denselben drei SHA-256.
  - `phys_ok` liest die Berichte, führt die Blattprüfer aber nicht selbst aus. Diese Lücke schließt dieses Audit für die
    vier Blätter durch eigene Ausführung (§3).

## 3. Eigene Ausführungen (diese Sitzung)

1. **Kette** `data/physcert/full_chain.json`: gleich `tbnb.G['full']` des eigenen Snapshot-Codes (2486 Intervalle,
   a_k = k/6000, Ende 20711/50000 > tan π/8). PASS.
2. **Bindung:** `node_classes.json` von r.0.5.3.0.1–.4 sind exakt gleich den Knotenklassen im eigenen eingefrorenen
   Snapshot (`sources/…/ft_f9_c4/state/tree_f9_c4_r.0.json`) und im gelieferten Baum. Die Teilung von r.0.5.3.0
   ([2,'t',1495], Kinder .0–.5) ist in beiden gleich. PASS.
3. **Blattprüfer neu ausgeführt**, Python und JS, alle vier Blätter: PASS. Überschüsse wie geliefert, z. B. .1: 11 062 982
   / 188 279 465 / 101 097 714.
4. **Mutationstests** (Blatt .1): Alle sieben Verfälschungen werden von beiden Blattprüfern abgewiesen:
   - Wandzahl vertauscht;
   - Vorzeichen eines Stücks umgedreht;
   - Kettenanfang verschoben;
   - Zahl verringert;
   - Eckklasse entfernt;
   - Mid-Box im Knoten verändert;
   - Eckzahl 3.
5. **Geometrische Stichprobe** (NUMERISCH, unabhängig vom Spiegeltrick, `audit/sample_sign.py`):
   - Die Kernladung wird direkt aus der Geometrie berechnet: Kern der Seite B bei Orientierung Vorzeichen·θ,
     Punkt- und Regelbilder mit ihren Bildgewichten.
   - Stichprobe: alle zwölf Zertifikate, alle Klassen und Stücke, 25–40 Stellungen je Stück.
   - Ergebnis: **0 Verletzungen** (Stichprobenminimum ≥ Γ, meist nur wenige Einheiten darüber).
   - Grenze: Die Gegenprobe mit falscher Semantik (−-Stück bei +θ) fiel ebenfalls nicht unter Γ. Die Gewichte sind fast
     spiegelsymmetrisch; die Stichprobe hat daher für die Vorzeichenfrage wenig Trennschärfe.

## 4. Urteil

- **Kein Fehler gefunden.** Der Beweis ist lückenlos.
- Die Prüfer prüfen, was der Beweis verlangt. Die vier Blätter bestehen die erneut ausgeführten Blattprüfer und alle
  Gegenproben.
- Nicht unabhängig wiederholt sind die zwölf schweren Profilprüfungen, auftragsgemäß. Für sie liegen zwei unabhängige
  Implementierungen (Python und JS) mit bitgleichen Minima vor, dazu die eigene Stichprobe.
- **Empfehlung:**
  1. Ein gezielter Mutationstest für die Vorzeichenbehandlung: stark asymmetrische Bildgewichte, bei denen die falsche
     Semantik PASS und die richtige FAIL ergäbe.
  2. `LNAT == base L` in Python ausdrücklich prüfen.
  3. Im Beweis die Eckzonen ausdrücklich als Obermengen bezeichnen.

Bewertung nach control/RESULT_REVIEW.md: **Verifikation** (Audit). Kein neuer Satz, keine geänderte Schranke. Das Audit
stützt die Annahme des Blatts; über die Aufnahme entscheidet der Master.
