# VehicleUke — modul `vehicleuke`

Mod **100% al nostru** pentru Horizon (țintă: Nightly 2026-12-13, `7ec3f5b`+).
Grațis; susținere pe Patreon/Ko-fi.

> ⚠️ **Ce este și ce NU este (v0.2.0):** pachet **content-only** — iteme, texturi, modele, rețete, tab Creative.
> Itelemele vehiculelor sunt iteme de colecție/crafting: click-dreapta pe ele **nu spawn-ește și nu plasează nimic**.
> Condusibilitatea vine din cod nativ (Rust) — același motiv pentru care în `gokart_native` itemele
> `gokart:go_kart` sunt și ele `minecraft:iron_ingot` pe hârtie. Integrarea nativă pentru flota VehicleUke:
> vezi `docs/vehicleuke-native-integration.md` (Milestone 4).

- **Nume:** VehicleUke · **ID / namespace:** `vehicleuke`
- **Stil:** pixel art HD (texturi 64×64, fețe clare, umbre desenate)
- **Licență:** CC BY 4.0 pentru asset-uri (texturi, sunete), MIT pentru cod

## Vehicule (v0.2.0 „Flotă completă”)

| Vehicul | ID | Note |
|---|---|---|
| Go-Kart | `vehicleuke:go_kart` | HD 64×64, roundel „27” |
| Dacia Logan Poliția | `vehicleuke:logan_politie` | modelul propriu de 261 cuburi (cel folosit pe Falix), 16×16 |
| UTB 650 | `vehicleuke:utb_650` | HD 64×64 |
| Quad Bike / Utility ATV | `vehicleuke:quad_bike` / `atv` | |
| Off-Roader 4×4 | `vehicleuke:off_roader` | 197 cuburi |
| City SUV / Street Coupé / Muscle Car / Taxi | `vehicleuke:city_suv` / `street_coupe` / `muscle_car` / `taxi` | |
| Ambulanță RO / SMURD / Pompieri | `vehicleuke:ambulance` / `smurd` / `fire_truck` | |
| Remorcă mică RM2 / Remorcă RM-5T | `vehicleuke:remorca_mica` (40 el.) / `remorca_rm5t` (191 el., merge 4 rig-uri) | |
| Părți: 3 motoare, 3 roți, cheie, canistră | `vehicleuke:small_engine_*`, `standard/sports/racing_wheel`, `wrench`, `jerry_can` | |

Link art: `tools/vehicleuke_art.py` · palete: `tools/vehicleuke_paint.py` · flotă: `tools/vehicleuke_fleet.py`.
Excluse intenționat (modele OBJ/NeoForge, nu Horizon content): Supercar, Brigadeiro 1.8.

## Build & check

```bash
python3 tools/vehicleuke_build.py                      # regenerează tot + mods/vehicleuke/dist/vehicleuke.hmod + sha256
python3 tools/check_content.py mods/vehicleuke/content # validatorul local (OK: 57 files, 0 warnings)
```

Pipeline propriu (stdlib only): `tools/vehicleuke_art.py` (scriitor PNG propriu + font 3×5) →
`tools/vehicleuke_paint.py` (palete & painters: 35 texturi bloc 64×64, 3 icoane side-view, icon.png 512×512)
→ `tools/vehicleuke_build.py` (asamblează `content/`, remap namespace, UV ×4 pentru texturi 64×64, zip determinist).

Modelele bloc refolosesc **geometria noastră** din repo (go_kart_body 68 el., police_car_body 180 el.,
utb_650_body 194 el.) cu namespace `vehicleuke:` și texturi 100% noi. Logan-ul nu mai are roșu:
`#body→police_body` (alb cald), `#frame→police_frame` (grafit).

## Status

- [x] Nume/ID + licență aleasă (VehicleUke / `vehicleuke`)
- [x] Milestone 1: `.hmod` content-only cu 3 vehicule + Creative tab + rețete + lang EN/RO
- [x] **Test in-game** pe Nightly `7ec3f5b`+ (2026-12-21): mod-ul se încarcă, tab-ul „VehicleUke” apare, toate itemele/rețetele sunt prezente — dar **click-dreapta nu face nimic** (așteptat: content-only; vehiculele driveabile vin cu fizica nativă = Milestone 4)
- [ ] Milestone 2: finisaj (descrieri, eventual per-face textures), sunete motor
- [ ] Milestone 3: flotă completă (Logan taxi/SMURD, Gloria C12, Combina) + Patreon/Ko-fi
- [ ] Milestone 4: fizică nativă scrisă de la zero (`impl Hooks`) — proiect separat; plan complet în `docs/vehicleuke-native-integration.md` (necesită toolchain Rust + SDK Horizon; NU se poate compila din sandbox-ul Arena)

## Reguli

- Niciun asset/cod MrCrayfish sau alt autor; totul original în acest repo (`VEHICLE-PLUGIN-R41.md`).
- Nimic pe PR #2 / Falix fără acord explicit.
- `refs/` = doar referințe locale de design, nu se distribuie/compila.
