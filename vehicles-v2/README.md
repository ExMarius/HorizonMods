# Vehicles v2 — system de obiecte custom (restart de la zero)

Rescriere completă a sistemului de vehicule: moduri-free, vanilla Paper 1.21.4 +
resource pack trimis automat clienților. Doar conceptele din pluginul vechi se păstrează;
codul este nou, generat deterministic.

## Decizii (12 decembrie 2026)
- **Vanilla Paper 1.21.4** — fără mod-uri pe client sau server.
- **Un ItemDisplay pentru caroserie + 4 pentru roți.** Zero spam, zero z-fighting by construction.
- **Geometrie 100% generată** de `tools/gen_sedan.py` (JSON vanilla: elements cuboide; parbriz +
  geam spate = elemente cu rotație 22.5° pe axa x, singurul pas permis în 1.21.4).
- **Atlas 512×512 generat procedural** (`tools/atlas.py`) — paint, glass, lamps, alloys, plăcuțe.
- **Scale reală:** 16 unități = 1 bloc; sedan 4.75 blocuri lung, ampatament 3.06, roți Ø0.65.
- **Pack:** `pack.mcmeta` pack_format 46; item definitions `items/*.json`; paper cu
  `item_model=horizonv2:v2_sedan_body` arată mașina în mână.
- **Teleportare cu `teleportDuration=1`** → client lerp fluid la 20 tps.
- Plugin nou în `plugin/` (Java 21, Paper API 1.21.4). V1 minimal: spawn + drive + pack auto-send.
  Fără persistență la restart (vehiculele sunt efemere; onDisable le curăță).

## Structură
- `tools/atlas.py` — painter procedural pentru atlas
- `tools/gen_sedan.py` — modelul (sursă unică de adevăr) + emit pack
- `tools/preview.py` — preview offscreen textured (painter's algorithm, rotații de elemente)
- `tools/make_pack_zip.py` — zip-ul pack-ului + sha1
- `pack/build/` — output (gitignored)
- `previews/` — randări din generator
- `plugin/` — pluginul Paper (v0.1)

## Build
```
cd tools
python3 gen_sedan.py          # atlas + models + items + pack.mcmeta
python3 make_pack_zip.py      # zip pentru server
../plugin/gradlew -p ../plugin assemble
```
CI: `.github/workflows/vehicles-v2-check.yml` (build + verificări pack, fără deploy).

## Status
- [x] Atlas sedan v0.1 (procedural, opac, fără magenta)
- [x] Model sedan: 29 elemente caroserie + 1 roată; rotații doar 22.5°×n pe x
- [x] Pack valid (pack_format 46), item definitions, zip + sha1
- [x] Plugin v0.1: /v2 give|spawn|despawn|pack|list, auto-send pack la join,
      fizica arcade (accel/frână/viraje), ancoră Interaction + Pig invizibil ca scaun
- [ ] Verificare in-game pe server de test (necesită deploy — cere aprobare)
- [ ] E90 ca parametri ai generatorului

## Note
- Roțile sunt cuboide cu alloy pe fețele ±x; rotația vizuală = `Transformation` locală
  (steer pe față + spin pe toate), axa lumii rămâne a ancorei.
- `/v2` trimite pack-ul doar dacă `resource-pack.url` e configurat în config.yml.
- Folosește `Player#getCurrentInput()` (Paper) pentru taste — fără pachete custom.
