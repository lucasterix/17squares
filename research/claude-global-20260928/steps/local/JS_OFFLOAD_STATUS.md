# JS-Offload (steps/js_offload/README.md) – Stand Server

Gestartet 29.09.2026 19:12 UTC auf dem Hetzner-Server (32 vCPU), Code = Cloud-Branch 57a6b2c8 (`steps/local`), Eingaben = `steps/js_offload` desselben Stands.

- Zertifikate + JS-Eingaben mit `tbnb_certify.py … --partial --js` und `JS_RUN=0` gebaut (tbnb_3333: JS_SAMPLE=1; übrige: 0.25),
  danach `node verify_box.js <cert_js> <js_out>` parallel über 10 Kerne (identischer Aufruf wie in tbnb_certify.py), tbnb_3333 zuerst.
- 244 JS-Eingaben: tbnb_3333 50 (alle), Cloud-Familien und f10_c1..c4 (Momentaufnahme 19:05 UTC) je Stichprobe 0.25.
- Rückgabe: `js_results/cloud/<familie>/`, `js_results/local-results/<familie>/`, stündlich; Laufprotokoll `js_results/js_run.log`.

## Befund: Kompatibilitätsfehler aus Nachtrag 5 (tbnb_names)
`fname()` bildet IDs mit **mehr als 120 Zeichen** auf `prefix~sha256` ab. Knoten mit 121–255 Zeichen, die **vor** Nachtrag 5
gerechnet wurden, liegen aber unter ihrer vollen ID in `lib/`. Folge: `tbnb_certify.py` bricht mit FileNotFoundError ab
(beobachtet: `tbnb_f9_c4` aus js_offload, 8 Dateien; lokal f10_c4 219, f10_c2 2579, f10_c1 59), und `tbnb.py` überspringt
diese Vorfahren-Bibliotheken still (`os.path.exists(lib_path(lid))`).
Behelf in den Arbeitskopien: zusätzlicher Hardlink unter `fname(id).npy` (`link_long_libs.py`, rein additiv).
Vorschlag: `lib_path` mit Rückfall auf den vollen Namen, falls die gehashte Datei fehlt (tbnb.py und tbnb_certify.py),
oder einmalige Migration wie oben in allen Läufen. Die Cloud-eigene Zertifizierung von f9_c4 ist vermutlich ebenso betroffen.

## Stand 30.09.2026 ~00:45 MESZ und Vorgehen ab jetzt (Entscheidung des Nutzers)
- tbnb_3333 (Schritt 1): **50/50 JS-Ausgaben PASS**, gepusht in `js_results/cloud/tbnb_3333/` (laut STATUS 50/50 js_match).
- Gesamt bisher 180 JS-Ausgaben, alle PASS. Nach Nachtrag 13 (prune_subtree) wurden 47 noch ausstehende JS-Eingaben lokaler Familien
  verworfen, weil ihre Blätter nicht mehr existieren (f10_c1 45, f10_c4 2). Bereits gerechnete Ausgaben aus zurückgesetzten
  Teilbäumen liegen noch in `js_results/local-results/` und werden von der Cloud per Hash-Prüfung ohnehin verworfen.
- Die restlichen 17 gültigen Blätter laufen zu Ende; danach geht der Server auf 2 × 15 B&B-Worker.
- **JS-Nachrechnung für Schritt 2 pausiert (Variante a):** JS auf unfertigen Familien geht bei Prunes teilweise verloren. Sobald eine
  Familie fertig ist (0 offen, PASS-Bericht), wird ihre Stichprobe (JS_SAMPLE=0.25) gezielt auf dem Server nachgerechnet –
  bitte in CLOUD_DECISION melden, welche Familie fertig ist bzw. wann der aktuelle `js_offload`-Stand gerechnet werden soll.
