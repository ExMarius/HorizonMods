# VehicleUke → native — integrare Milestone 4 (flotă driveabilă)

**Status (2026-12-21):** VehicleUke v0.2.0 este **content-only**. În joc se încarcă, tab-ul
„VehicleUke” apare, itemele și rețetele sunt prezente — dar click-dreapta pe itemele vehiculelor
nu face nimic. Asta e așteptat: în Horizon, condusibilitatea vine din cod nativ (Rust), nu din
content. Acest document este planul complet pentru a face flota VehicleUke reală în joc.

## De ce așa

Faptele, verificate în acest repo:

- Itelemele `gokart:go_kart` (din `gokart-native/src/lib.rs`) sunt și ele template
  `minecraft:iron_ingot`; codul Rust înregistrează entitățile, spawnează la click-dreapta,
  aplică fizica, HUD-ul și garajul (`gokart-native/src/runtime.rs`, ~2.5k linii).
- Mod-ul `mods/vehicleuke/` nu are `[native]` în `horizon-registry.toml`/manifest — este un
  `.hmod` de content (iteme, modele, texturi, rețete, creative tab, lang EN/RO).
- Formatul de content nu are registru de blocuri/entități folosit în acest proiect
  (`data/*/horizon/`: doar `item/`, `recipe/`, `creative_tab/`; în `vehicle-plugin` a existat
  experimental `entity_type/` cuplat la un engine-mod separat — arhitectura curentă e nativă).

**Concluzie:** integrarea se face în `gokart-native` (sau într-un pachet nativ nou), nu în
`mods/vehicleuke/`.

## Cerințe (blocaje cunoscute, 2026-12-21)

- **Toolchain Rust (cargo/rustc): absent** din sandbox-ul Arena (verificat: `which cargo rustc` gol,
  `rustup show` gol). Compilarea/validarea se face pe mașina ta sau prin CI.
- **CI:** workflow-urile sunt arhivate în PR #2 — reactivarea se face doar cu acord explicit.
- **`uploads.github.com` blocat** din sandbox → asset-ul release-ului se atașează manual
  (2 clicuri pe pagina de editare a release-ului) sau dintr-un mediu cu acces.
- **Supercar / Brigadeiro:** excluse din VehicleUke (licență/modele OBJ). În `gokart-native` există
  încă înregistrarea `push_item("gokart:supercar", ...)` etc. — de tratat separat la curățare
  (această listă NU autorizează re-includerea lor în VehicleUke).

## Obiective

1. Aliasuri `vehicleuke:*` → entități/native din gokart-native (o singură tabelă item → entitate,
   nu match-uri dispersate).
2. Entități noi unde nu există contrapartidă: **UTB 650** (tractor, 194 cuburi model, `step_height`
   1.05, cuplu mare + viteză mică, rezervor mare), **remorca RM2** (40 el.) și **RM-5T** (191 el.,
   4 axe — verifică suportul de trailers al motorului; dacă nu există, documentează ca „remorcă
   tractată decorativă” sau amână).
3. **Logan Poliția**: decizează la implementare — fie entitate nouă pe șasiul `police_car`, fie
   reutilizare a entității existente cu mesh-ul/textura vehicleuke (namespace switch pe
   `MODEL_*` constants). Cel mai probabil: entitate nouă dacă runtime creează mesh-urile în cod.
4. Păstrează regresia: toate itemele `gokart:*` neschimbate ca comportament.
5. Release v0.3.0 + atașare `.hmod`/`.hnmod` din mediu cu acces la uploads.

## Pași practici (pe mașină cu Rust)

1. Inspecție rapidă:
   `grep -n "push_item\|ITEM_\|enum VehicleKind\|match self" gokart-native/src/*.rs`
2. În `lib.rs` `items()`: adaugă `push_item` pentru itesmele `vehicleuke:*` cu aceleași
   `max_stack_size`/`rarity` ca în mod (1 / uncommon-rare).
3. În `runtime.rs`: înlocuiește lookup-ul împrăștiat cu tabelă explicită, de ex.
   `static SPAWN_ALIASES: &[(&str, VehicleKind)] = &[("vehicleuke:go_kart", VehicleKind::GoKart), …];`
   și fă toate cititoarele de item-id să consulte alias-urile.
4. UTB 650: pornește de la `VehicleKind::OffRoader` ca template; cifează viteză/accel/combustibil
   separat; reutilizează modelul `vehicleuke:block/utb_650_body` (ajustezi constantele MODEL_*).
5. Build & verify:
   `cd gokart-native && cargo build --release` (plus pașii SDK-ului Horizon pentru pachetarea
   `.hnmod` — vezi `docs/modding/` din `horizon-rust/horizon`), apoi în joc:
   Creative → tab VehicleUke → click-dreapta fiecare item → spawn → conducere → alimentare.
6. `python3 tools/check_content.py mods/vehicleuke/content` → trebuie OK, 0 warnings.
   `python3 tools/vehicleuke_build.py` → determinist; sha curent de referință:
   `6a1b50cd8cf380e49bd190708a3bc579ca27c483f4a05e8e64655b965edf8743` (dacă content nu se schimbă,
   `.hmod` rămâne identic).
7. Actualizează: `mods/vehicleuke/README.md` (status), `horizon-registry.toml`, release notes.

## Checklist acceptanță

- [ ] Creative → „VehicleUke” → click-dreapta pe Go-Kart → spawn + conducere (steer, sări, frână de mână, girofar pe `[H]`, panou Garaj pe `[K]`).
- [ ] `vehicleuke:utb_650` spawn + se deplasează (lent, cuplu mare).
- [ ] Remorci: spawn sau explicit „amânare/Nesuportate” documentată în release notes.
- [ ] Regresie: `gokart:go_kart` etc. se comportă exact ca înainte.
- [ ] Validator content OK; build determinist; release v0.3.0 cu asset atașat.
