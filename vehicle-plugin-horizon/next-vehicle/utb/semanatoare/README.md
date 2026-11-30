# Semănătoare Horizon — sursă experimentală

Model propriu Blockbench generat reproductibil cu `python3 build_model.py`.
Unități: 16/bloc; față spre -Z; lățime aproximativ 4,1 blocuri la roți, 21 brăzdare vizuale,
buncăr lung cu capace, inspirat de semănătorile românești SUP; nu este replică la scară. Șasiu, bară de remorcare, dozatoare, tuburi, roți și picior
separat. Modelul și integrarea sunt candidate experimentale, neinstalate. Brațele oblice
au rotații arbitrare Blockbench; exportul le reconstruiește numeric, dar poziția
cuplei, spațiul față de UTB și jocul la viraje nu au fost verificate în Minecraft.

## Funcționare și limitări
Semănătoarea veche `PaperTrailer` are logică de plantare existentă, dar nu se
poate reutiliza fără verificări: inventarul ei acceptă semințele din tag-ul
vechi, dar nu acceptă morcov/cartof; plantarea nu are verificare de mișcare,
șofer sau eveniment de protecție. Nu modifica această implementare în tăcere.
Noul utilaj urmărește să consume un item doar după plantarea permisă și să nu
încarce chunk-uri; comportamentul și protecțiile trebuie validate pe server. Grâu, sfeclă,
morcov și cartof cresc direct pe pământ arat; pepenele și dovleacul folosesc
tulpini și necesită o decizie separată de spațiere. Nu s-a instalat nimic.

Referință vizuală: https://utilajetractor.ro/utilaje-agricole-noi/semanatoare-universala-paioase-sup-29dk-11 . Cele 21 de brăzdare sunt detalii vizuale, nu 21 de rânduri Minecraft.

## Proba de cuplă și bloc (+1)
Modelul are o bară de tracțiune separată, articulată la cadrul orizontal.
`hitch.mjs` calculează în preview unghiul barei și poziția cadrului pentru ca
ochiul să rămână pe cârlig la diferențe verticale de ±1 bloc. Testul verifică
matematic poziția ochiului, dar nu simulează deplasarea pe teren sau coliziuni.
Este integrată în candidatul pluginului; trebuie testate urcarea și coborârea reală,
virajele, blocajele, protecțiile și stările imposibile (cârlig în afara razei).
Nu se poate garanta contact pentru orice geometrie imposibilă fizic.

Exportul generic experimental conține 45 afișaje pentru 291 cuburi, inclusiv
câte 16 afișaje pe roată. `test_export.py` compară numeric toate colțurile
cuburilor și rotațiile cu geometria sursă; nu validează UV în joc, rig-ul,
animația ori vopsirea. Resursele exportate sunt în cache, neinstalate și nu
reprezintă un pack final.

## Integrare candidată — neinstalată

Tipul separat `semanatoare_sup` este legat în sursa pluginului de `SeederRig`,
inventar, cuplă și plantare; tipul vechi `seeder` rămâne separat. `SeederWorkController`
lucrează numai la mers înainte, cu utilaj la sol, șofer cu permisiune și o cuplă
aliniată după coliziuni. Sunt suportate semințe de grâu/sfeclă, morcovi și cartofi
obișnuiți. API-urile de protecție sunt simulate prin evenimente Paper și trebuie
testate cu pluginurile de protecție efectiv instalate.

Compilarea și testele țintite au trecut în GitHub Actions (run 46482895589),
dar NU sunt teste de integrare pe un server Minecraft. Colliderul pătrat a fost
înlocuit cu sonde transversale scurte, aproximând o lățime de 4,1 și o adâncime
de 1,05 blocuri; rotația este verificată în pași de cel mult 5 grade, iar
plantarea este oprită când orientarea este blocată. Aceste sonde sunt o
aproximare, nu coliziune exactă pe fiecare piesă: cuplarea, treptele și virajele
necesită test real înainte de instalare. Suita completă a pluginului a raportat
6 eșecuri în run 46483215495; nu trebuie confundată cu testele țintite reușite.

`build_candidate.py` produce numai resursele candidate cu nume proprii;
`merge_candidate.py` verifică SHA-256 și refuză suprascrierea pack-ului existent.
Modelul brut are 45 de afișaje, nu a fost optimizat sau comparat cu Minecraft.
