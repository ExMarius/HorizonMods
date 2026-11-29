# CL1000 primit în format Blockbench

Sursa este fișierul `.bbmodel` trimis de utilizator, păstrat local în `downloads/glb-imports/cb7869cfffcd6e70/model.bbmodel`; nu se înlocuiește și nu este inclus în Git. Are 453 mesh-uri cuboidale, 481 de grupuri, două texturi PNG încorporate și nu are animații declarate.

## Pregătire experimentală

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/convert_bbmodel.py downloads/glb-imports/cb7869cfffcd6e70/model.bbmodel downloads/combina-cl1000-bb-cuburi.bbmodel
# Requires numpy and scipy in a Python virtual environment.
.venv/bin/python vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/flatten_parts.py downloads/combina-cl1000-bb-cuburi.bbmodel downloads/combina-cl1000-piese.bbmodel
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/minecraft/build_parts.py downloads/combina-cl1000-piese.bbmodel --variant cereale --output downloads/combina-cl1000-bb-piese.zip --manifest downloads/combina-cl1000-bb-piese-manifest.json
```

Primul pas reconstruiește cele 453 mesh-uri drept cuburi din aceleași vârfuri și texturi, păstrând grupurile și rotațiile din fișierul utilizatorului. Al doilea aplică transformările ierarhiei în fiecare cub, scalează lățimea totală la 4,8 blocuri (estimare) și le repartizează în grupuri de vehicul. Roțile, tubul, scaunul și rabatorul sunt identificate din numele grupurilor sursă; o parte a hederului este identificată spațial. Pivoții și împărțirea hederului sunt estimative, `intake_auger` este încă gol. Rezultă lungime totală aproximativă 8,50 blocuri și înălțime 3,72 blocuri; cerința de 4,8 blocuri se aplică lățimii totale, nu unei măsurători certificate a hederului.

Exportul experimental conține 96 părți ItemDisplay și 453 cuburi, nu este optimizat conform țintei anterioare de 250–300 elemente. Nu este un pack complet și nu trebuie instalat peste cel al serverului. Texturile, orientarea UV, transparența, ierarhia/pivoții și poziția jucătorului trebuie verificate în client. Nu sunt implementate în plugin rigul, animațiile, recoltarea, buncărul, descărcarea, transferul sau gararea acestui vehicul. Nu a fost efectuat niciun deploy pentru combină.

## Pregătirea unei copii a pack-ului serverului

După exportul de mai sus, `merge_resource_pack.py` adaugă modelele într-o **copie nouă** a unui pack 1.21.4 indicat explicit, verificând SHA-256 al bazei, coliziunile și referințele asset-urilor. Nu instalează și nu suprascrie intrările sau un output existent. Exemplu (înlocuiți căile și hash-ul cu cele reale):

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/merge_resource_pack.py <pack-server.zip> downloads/combina-cl1000-bb-piese.zip downloads/combina-cl1000-bb-piese-manifest.json <pack-nou.zip> --base-sha256 <sha256-pack-server>
```

Pack-ul rezultat este experimental, nu adaugă singur vehiculul în plugin și nu trebuie instalat până nu sunt gata rigul și verificările din Minecraft.

## Metadate pentru viitorul rig Paper

`generate_paper_parts.py` transformă manifestul de mai sus în `paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java`, cu cele 96 modele, grupuri, pivoți și rotații. Verifică versiunea, axele, grupurile și numărul pieselor. Aceste date sunt pregătitoare: clasa nu creează afișaje și nu înregistrează vehiculul. Pivoții și împărțirea rămân aproximative.

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/generate_paper_parts.py downloads/combina-cl1000-bb-piese-manifest.json vehicle-plugin-horizon/paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java
```

## Prezentare statică rapidă în joc

`build_showcase.py` construiește un ZIP cu resource pack-ul experimental al pieselor și un datapack care creează/șterge 96 `ItemDisplay` statice. Exemplul folosește pivoții și rotațiile exportate, fără rig, jucător pe scaun sau gameplay; nu a fost verificat în Minecraft. Afișajele persistă până la comanda de ștergere și au cost de entități. Verificați `CITESTE-MA.txt` în ZIP înainte de utilizare. Niciun pack sau datapack nu este instalat automat.

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/build_showcase.py downloads/combina-cl1000-bb-piese.zip downloads/combina-cl1000-bb-piese-manifest.json downloads/CL1000-prezentare-minecraft-1.21.4.zip
```

`Cl1000Rig.java` pregătește randarea celor 96 de piese cu grupuri separate pentru roți, heder, rabator și tub. Este conectat la `LandVehicleRig` pentru definiția fizică experimentală `CL1000_DRAFT`, însă aceasta este intenționat neînregistrată în catalog: nu există încă vehicul CL1000 accesibil, comenzi sau gameplay funcțional pe server. Transformările sunt provizorii și trebuie compilate și verificate în client.

Pentru a evita desfacerea tijelor la ridicare, convertorul grupează explicit și `BODY_176` / `BODY_177` cu hederul; restul tijelor au fost deja clasificate în acest grup. Toate se mișcă rigid împreună, nu telescopic. Regenerați întotdeauna laolaltă pack-ul și `Cl1000Parts.java` după modificarea grupărilor; nu combinați vechiul pack cu metadatele noi. Corecția necesită verificare vizuală în Minecraft.
