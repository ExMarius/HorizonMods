# CL1000: candidat izolat de 10 ItemDisplay-uri

Acesta este un experiment neinstalat, nu packul folosit de server. Se generează
cu `../../build_ten_candidate.py`, care citește doar backup-ul de 81 și scrie
în acest director. Test: `python test_ten_candidate.py` din directorul cl1000.
Nu înlocuiți asseturile live cu acest ZIP fără rig/metadata corespunzătoare și
verificare vizuală în Minecraft.

Păstrează 453 cuburi și câte un model pentru fiecare os al rigului curent:
caroserie, heder, rabator, melc de admisie, tub, patru roți și volan/scaun.
Aceste oase nu sunt o transcriere 1:1 a celor 9 foldere Blockbench: piese din
fata/spate au fost reclasificate în funcție de articulațiile din joc. Hederul
și melcul se mișcă independent, deci separarea lor păstrează animațiile.

Orientările incompatibile sunt aproximate la rotații vanilla. `report.json`
indică deviații maxime de 45° și 0,235 blocuri pentru caroserie. Testul
structural nu validează orientarea texturilor, pozițiile în joc, animațiile,
virajele sau FPS-ul; o încercare anterioară de compactare arăta deplasată.
