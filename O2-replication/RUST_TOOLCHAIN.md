# Rust-Toolchain für den Prüfer S3.3 (Punkt 01, LOCAL-E1)

- Original: `rustc 1.98.1 (48a229cea 2026-09-01)`, `cargo 1.98.1`, Profil `release` (`opt-level = 3`, `debug = false`,
  siehe `items/01-local-e1/src/phase2/S3/s33-checker/rust/Cargo.toml`).
- Abhängigkeiten (reines Rust, keine GMP/FLINT/C-Bibliotheken): `num-bigint 0.4`, `num-integer 0.1`, `num-traits 0.2`,
  `serde_json 1`, `sha2 0.10`; die genauen Versionen und Prüfsummen stehen in `Cargo.lock`.
- Die Crates liegen vendored im Datenarchiv (`phase2/S3/s33-checker/cargo_home`, wie auf dem Mac). `build.sh` baut wie
  das Original mit `cargo build --release --offline` und `CARGO_HOME=cargo_home`. Scheitert das (etwa weil eine
  ältere oder neuere cargo-Version das Index-Format anders ablegt), baut es online mit `cargo build --release --locked`:
  gleiche Versionen, gleiche Prüfsummen aus `Cargo.lock`.
- Installation, falls nötig: `curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh` und danach
  `rustup toolchain install 1.98.1` (jede aktuelle stabile Version sollte genügen; bitte die tatsächlich benutzte
  Version melden, sie steht automatisch in `REPLICATION_RESULT.json`).
- Der Prüfer rechnet nur mit ganzen Zahlen (num-bigint) und eigener dyadischer Intervallarithmetik (2^-320,
  auswärts gerundet); er hängt nicht vom Rundungsmodus der FPU ab.
