# Horizon Vehicles — mod de conținut (`.hmod`) pentru Horizon Nightly 2026-12-13

**Ce este:** `dist/gokart.hmod` — mod de conținut (API 0.2, `registries`) pentru **Horizon Nightly 2026-12-13 (`7ec3f5b`)**, launcher `0.2.110`. Corespunde build-ului marcat în `compatibility.json` doar pentru artefactul legacy; pentru Nightly-ul nou nu e nevoie de pin.

**Important (ce face și ce nu face):**

- ✅ Itemi reali înregistrați din fișiere (`data/gokart/horizon/item/*.json`, template `minecraft:iron_ingot`, stack size + raritate ca în varianta nativă): go-kart, quad, ATV, off-roader, ambulanță, SMURD, fire truck, street coupe, muscle car, supercar, city SUV, taxi, brigadeiro, poliție, 3 motoare, 3 jante, cheie, canistră.
- ✅ Tabul Creative **Horizon Vehicles** (icon `gokart:police_car`).
- ✅ 23 de rețete survival, modele 3D (`models/block/*.json`) + icoane 2D (`models/item/*.json`), texturi, sunete, localizări complete **ro_ro** și **en_us**.
- ❌ **Fără fizică de condus** (FiveM: accelerație, drifturi, sirenă cu [H], HUD, Garaj). Acelea cereau cod Rust nativ cu inject-uri (`horizon-mixin.toml`, `[[injection]]`) — **format refuzat de loader-ul nou** (`INJECT_REMOVED`). Pentru fizică pe Nightly trebuie un mod nativ reconstruit cu SDK-ul nou (`Mod SDK 7ec3f5b46c`) sau un mod wasm — nu e făcut încă.
- ❌ `/vehicle`, `/gokart` și comenzi nu există în varianta de conținut.

## Instalare (singleplayer)

1. Închide Horizon.
2. Copiază `dist/gokart.hmod` în `horizon-mods/` din folderul de joc Horizon (de ex. `horizon-mods/gokart.hmod`).
3. În `horizon-mods.txt` din același folder adaugă linia: `mod.gokart:true`
4. Pornește jocul; mod-ul apare în ecranul Mods și itemii în tabul **Horizon Vehicles**.

## Instalare (server dedicate / Falix)

Mod-ul e `side = "both"` și are conținut `registries`: **clientul trebuie să aibă același `gokart.hmod` ca serverul** (la join se compară versiunea; serverul îi spune clientului ce versiune așteaptă). Pe server: același `horizon-mods/gokart.hmod` + `mod.gokart:true` în `horizon-mods.txt`, apoi restart. **Nu** este redeploy-at automat de workfow-urile existente și nu trebuie folosit `tools/build.sh` pentru a înlocui artefactele de pe server fără acord explicit.

## Verificare locală (fără joc)

```sh
python3 tools/check_content.py   # regulile loader-ului nou (manifest, paths, items, creative tab, referințe)
python3 -m unittest discover -s tests
```

`tools/check_content.py` validează: manifestul (chei permise, `api = "0.2"`, id/namespace), căile (lowercase, fără device names Windows, fără executabile), declarațiile de itemi (template vanilla, stack 1–99, raritate, patch-uri de componente), tabul Creative (id-uri), model definitions (`assets/gokart/items/*.json` → modele existente), texturile și sunetele referențiate, rețetele (id-uri declarate sau vanilla) și acoperirea traducerilor. Trebuie să afișeze `OK: 288 files ... 0 warning(s)`.

## Rebuild

```sh
./tools/build.sh package   # generate assets + teste + check_content + dist/gokart.hmod + dist/gokart-content.hmod
```

Artefactul de instalat este **`dist/gokart.hmod`** (conține și `icon.png`). `dist/gokart-content.hmod` rămâne pentru calea legacy (înglobat în `.hnmod`).

## Ce rămâne nefăcut

- Portul fizicii — un **native mod** rescris pentru `7ec3f5b` (`impl Hooks` cu `#[mod_api::horizon_mod]`, pin `[native] horizon = "7ec3f5b..."`, vezi `docs/modding/src/how-to/native-mods/` la SDK-ul 7ec3f5b). Decide dacă vrei să-l facem și cum îl testăm (client local sau server de test).
- Iconurile de itemi sunt 2D (`item/generated`); modelele 3D sunt în `models/block/` și erau folosite prin cod nativ.
- Cele 6 ștergeri de arhive tracked în PR #2 (`tractor.zip`, `vehicle.rar`, 4 ZIP-uri din `exports/`) sunt **necomise** — decizia de a le comite pe ramura PR #2 sau de a le restaura îți aparține.
