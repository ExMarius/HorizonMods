> **Candidat experimental curent:** 14 afișaje, cu rotații aproximate; backup-ul modelului de 81 este în `assets/backup-81`. Nu este validat vizual. Detalii în `REVIZIE-TEST.md`.

> **Revizie curentă:** roțile sunt grupate în câte un afișaj, rezultând 81 ItemDisplay; celelalte cifre de mai jos descriu exporturi anterioare. Vezi `REVIZIE-TEST.md`.

# CL1000 primit în format Blockbench

Sursa este fișierul `.bbmodel` trimis de utilizator, păstrat local în `downloads/glb-imports/cb7869cfffcd6e70/model.bbmodel`; nu se înlocuiește și nu este inclus în Git. Are 453 mesh-uri cuboidale, 481 de grupuri, două texturi PNG încorporate și nu are animații declarate.

## Pregătire experimentală

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/convert_bbmodel.py downloads/glb-imports/cb7869cfffcd6e70/model.bbmodel downloads/combina-cl1000-bb-cuburi.bbmodel
# Requires numpy and scipy in a Python virtual environment.
.venv/bin/python vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/flatten_parts.py downloads/combina-cl1000-bb-cuburi.bbmodel downloads/combina-cl1000-piese.bbmodel
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/minecraft/build_parts.py downloads/combina-cl1000-piese.bbmodel --variant cereale --compact-wheels --output downloads/combina-cl1000-bb-piese.zip --manifest downloads/combina-cl1000-bb-piese-manifest.json
```

Primul pas reconstruiește cele 453 mesh-uri drept cuburi din aceleași vârfuri și texturi, păstrând grupurile și rotațiile din fișierul utilizatorului. Al doilea aplică transformările ierarhiei în fiecare cub, scalează lățimea totală la 4,8 blocuri (estimare) și le repartizează în grupuri de vehicul. Roțile, tubul, scaunul și rabatorul sunt identificate din numele grupurilor sursă; o parte a hederului este identificată spațial. Pivoții și împărțirea hederului sunt estimative, `intake_auger` conține piesa `BODY_212` selectată provizoriu, care trebuie confirmată vizual. Rezultă lungime totală aproximativă 8,50 blocuri și înălțime 3,72 blocuri; cerința de 4,8 blocuri se aplică lățimii totale, nu unei măsurători certificate a hederului.

Exportul experimental conține 97 părți ItemDisplay și 453 cuburi, nu este optimizat conform țintei anterioare de 250–300 elemente. Nu este un pack complet și nu trebuie instalat peste cel al serverului. Texturile, orientarea UV, transparența, ierarhia/pivoții și poziția jucătorului trebuie verificate în client. Rigul, controalele, recoltarea și buncărul sunt în lucru, dar vehiculul este acum înregistrat experimental ca `cl1000`, însă nu există funcționalitate activă pe server până la instalarea pachetului potrivit. Nu a fost efectuat niciun deploy pentru combină.

## Pregătirea unei copii a pack-ului serverului

După exportul de mai sus, `merge_resource_pack.py` adaugă modelele într-o **copie nouă** a unui pack 1.21.4 indicat explicit, verificând SHA-256 al bazei, coliziunile și referințele asset-urilor. Nu instalează și nu suprascrie intrările sau un output existent. Exemplu (înlocuiți căile și hash-ul cu cele reale):

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/merge_resource_pack.py <pack-server.zip> downloads/combina-cl1000-bb-piese.zip downloads/combina-cl1000-bb-piese-manifest.json <pack-nou.zip> --base-sha256 <sha256-pack-server>
```

Pack-ul rezultat este experimental, nu adaugă singur vehiculul în plugin și nu trebuie instalat până nu sunt gata rigul și verificările din Minecraft.

## Metadate pentru viitorul rig Paper

`generate_paper_parts.py` transformă manifestul de mai sus în `paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java`, cu cele 97 modele, grupuri, pivoți și rotații. Verifică versiunea, axele, grupurile și numărul pieselor. Aceste date sunt pregătitoare: clasa nu creează afișaje și nu înregistrează vehiculul. Pivoții și împărțirea rămân aproximative.

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/generate_paper_parts.py downloads/combina-cl1000-bb-piese-manifest.json vehicle-plugin-horizon/paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/Cl1000Parts.java
```

## Prezentare statică rapidă în joc

`build_showcase.py` construiește un ZIP cu resource pack-ul experimental al pieselor și un datapack care creează/șterge 97 `ItemDisplay` statice. Exemplul folosește pivoții și rotațiile exportate, fără rig, jucător pe scaun sau gameplay; nu a fost verificat în Minecraft. Afișajele persistă până la comanda de ștergere și au cost de entități. Verificați `CITESTE-MA.txt` în ZIP înainte de utilizare. Niciun pack sau datapack nu este instalat automat.

```sh
python3 vehicle-plugin-horizon/next-vehicle/combina-moderna/cl1000/build_showcase.py downloads/combina-cl1000-bb-piese.zip downloads/combina-cl1000-bb-piese-manifest.json downloads/CL1000-prezentare-minecraft-1.21.4.zip
```

`Cl1000Rig.java` pregătește randarea celor 97 de piese cu grupuri separate pentru roți, heder, rabator și tub. Este conectat la `LandVehicleRig` pentru definiția fizică experimentală `CL1000_DRAFT`, iar aceasta este înregistrată pentru `/vehicle spawn cl1000`. Nu este instalată sau validată în joc. Transformările sunt provizorii și trebuie compilate și verificate în client.

Exportul Paper aplică reglajul selectat de utilizator: ambele ansambluri de tije sunt legate de corp și rotite 13° pe X în jurul capetelor dinspre combină, fără alungire automată. Regenerați laolaltă pack-ul și `Cl1000Parts.java` după modificarea grupărilor. Corecția necesită verificare vizuală în Minecraft.

## Build experimental fără instalare

`assets/cl1000-cereale-parts.zip` și manifestul asociat sunt exportul de 97 părți din modelul furnizat, inclus pentru build reproductibil; originalul `.bbmodel` rămâne separat și nemodificat. Workflow-ul `paper-vehicles.yml` are opțiunea manuală `build_combine_candidate`, care compilează JAR-ul și combină acest export cu pack-ul lansat `horizon-offroader-46130203080`, verificat prin SHA-256, cu verificări automate țintite ale mecanismelor și metadatelor, fără deploy. Candidatul înregistrează vehiculul experimental, dar nu este validat în joc; înainte de instalare trebuie verificat că pack-ul efectiv al serverului corespunde bazei folosite.

Comenzile experimentale pentru șofer sunt `/vehicle combina heder`, `treierat`, `tub`, `descarca`, `buncar`. Descărcarea cere tubul complet deschis, buncăr nenul și remorcă aliniată. Scaunul folosește centrul și înălțimea superioară a pernei `Object_649`, calculate din model; necesită calibrare în Minecraft. Combina nu folosește boost sau wheelie. Încă nu a fost instalată și nu se susține că este complet funcțională până la verificarea vizuală și operațională în joc.
