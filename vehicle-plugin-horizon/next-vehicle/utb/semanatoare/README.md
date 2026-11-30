# Semănătoare Horizon — sursă experimentală

Model propriu Blockbench generat reproductibil cu `python3 build_model.py`.
Unități: 16/bloc; față spre -Z; lățime aproximativ 4,1 blocuri la roți, 21 brăzdare vizuale,
buncăr lung cu capace, inspirat de semănătorile românești SUP; nu este replică la scară. Șasiu, bară de remorcare, dozatoare, tuburi, roți și picior
separat. Este un prim model sursă, nu un resource pack sau un utilaj funcțional.
Brațele oblice au rotații arbitrare Blockbench: exportul vanilla exact trebuie
rezolvat, nu rotunjit; poziția cuplei, spațiul față de UTB și jocul la viraje
nu au fost încă verificate în Minecraft.

## Funcționare de proiectat
Semănătoarea veche `PaperTrailer` are logică de plantare existentă, dar nu se
poate reutiliza fără verificări: inventarul ei acceptă semințele din tag-ul
vechi, dar nu acceptă morcov/cartof; plantarea nu are verificare de mișcare,
șofer sau eveniment de protecție. Nu modifica această implementare în tăcere.
Noul utilaj trebuie să consume un item doar după plantarea permisă și să nu
încarce chunk-uri; testele trebuie să acopere inclusiv rotații, viteze,
inventar, permisiuni, anulări de evenimente și persistență. Grâu, sfeclă,
morcov și cartof cresc direct pe pământ arat; pepenele și dovleacul folosesc
tulpini și necesită o decizie separată de spațiere. Nu s-a instalat nimic.

Referință vizuală: https://utilajetractor.ro/utilaje-agricole-noi/semanatoare-universala-paioase-sup-29dk-11 . Cele 21 de brăzdare sunt detalii vizuale, nu 21 de rânduri Minecraft.

## Proba de cuplă și bloc (+1)
Modelul are o bară de tracțiune separată, articulată la cadrul orizontal.
`hitch.mjs` calculează în preview unghiul barei și poziția cadrului pentru ca
ochiul să rămână pe cârlig la diferențe verticale de ±1 bloc. Testul verifică
matematic poziția ochiului, dar nu simulează deplasarea pe teren sau coliziuni.
Nu este integrată în plugin; trebuie testate urcarea și coborârea reală,
virajele, blocajele, protecțiile și stările imposibile (cârlig în afara razei).
Nu se poate garanta contact pentru orice geometrie imposibilă fizic.

Exportul generic experimental conține 45 afișaje pentru 291 cuburi, inclusiv
câte 16 afișaje pe roată. `test_export.py` compară numeric toate colțurile
cuburilor și rotațiile cu geometria sursă; nu validează UV în joc, rig-ul,
animația ori vopsirea. Resursele exportate sunt în cache, neinstalate și nu
reprezintă un pack final.

## În lucru în plugin (neintegrat)
`SeederHitchKinematics` calculează poziția și unghiul barei articulate fără a
muta entități. `SeederPlantingRules` recunoaște grâu, sfeclă, morcov și cartof.
`SeederPlantingWork` este o operație experimentală neapelată încă: verifică
terenul, șoferul, chunk-ul și evenimentele înainte de consum; necesită teste cu
Paper și pluginurile de protecție. Niciuna dintre aceste clase nu modifică în
prezent comportamentul semănătorii vechi sau al serverului.

`build_candidate.py` produce într-un ZIP separat numai resursele candidate, cu
nume `semanatoare_sup_*`, fără suprascrierea pack-ului instalat. Testele verifică
referințele și reconstrucția numerică a cuburilor; modelul brut are încă 45 de
afișaje și nu a fost comparat cu randarea Minecraft.
`SeederWorkController` pregătește parcurgerea limitată a câmpului, dar este
neînregistrat: cupla reală, condiția de lucru, inventarul, oprirea și coliziunile
trebuie conectate și testate pe Paper înainte de a activa plantarea.

`SeederParts.java` este generat determinist din manifest, iar `SeederRig.java`
este un renderer experimental separat, neinstanțiat de `TrailerRig`. Testele
verifică sincronizarea metadatelor cu modelul și păstrează rotațiile exacte.
`merge_candidate.py` poate produce o copie verificată a unui pack de bază pe
baza SHA-256, refuzând conflictele și păstrând semănătoarea veche. Nu sunt
instrucțiuni de deploy. Rendererul și operațiile de teren necesită compilare
reală cu Paper și teste de integrare înainte de înregistrare/instalare.
