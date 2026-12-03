# CL1000 — ajustare după feedbackul din Minecraft

Revizia precedentă la 1,45× a fost respinsă ca prea mare. Scara este acum 1,10× față de exportul de bază: dimensiuni calculate aproximativ 5,28 blocuri lățime totală, 4,09 înălțime și 9,35 lungime, înainte de a lua în calcul orice poziție articulată. Este cu circa 24% mai mică liniar decât versiunea 1,45×. Nu se certifică vizual înălțimea cabinei sau spațiul pentru jucător până la un test în client.

Roțile sunt îngustate cu 18% în direcția axului, fără a le micșora diametrul. Centrele sunt deplasate spre caroserie cu jumătate din lățimea eliminată pentru a menține aproximativ poziția feței interioare. Punctele, scaunul, zona de recoltare și gura tubului sunt scalate odată cu modelul. Centrul gurii la deschidere 90° este calculat la (5,1902, 2,8281, -1,1308) în coordonatele locale Paper.

A fost anulată simplificarea rabatorului: s-au restaurat toate cele 49 cuburi ale grupului original. Exportul are acum 453 cuburi și 97 ItemDisplay. Ierarhia de animație heder → rabator/melc și rotația X au rămas active. Acesta este un prim remediu pentru „cel din față”; nu dovedește în sine că defectul observat în Minecraft a dispărut. Componenta considerată melc rămâne provizorie. Păstrăm comenzile `/vehicle combina lucru` și `/vehicle combina tub`, inclusiv descărcarea automată.

Verificările automate țintite nu pot demonstra aspectul sau comportamentul în client, atingerea roților de corp, poziția jucătorului, funcționarea completă a hederului și transferul ori siguranța persistentei la crash.

## Reglaj de deplasare și resurse

Scara și modelul ultimului candidat rămân neschimbate. Scaunul este coborât suplimentar 0,18 blocuri; durata interpolării ancorei porcului a fost aliniată cu cea a pieselor combinei (1 tick în loc de 3). Prin aceasta se urmărește reducerea decalajului vizual al șoferului în mers, fără a schimba scaunele celorlalte vehicule. Este necesară confirmarea în joc; interpolarea clientului și poziția picioarelor nu se pot certifica doar din calcule.

Fizica folosește virajul punții spate în loc să vireze fizic puntea față și viteza este plafonată la 4 blocuri/secundă. Optimizarea evită re-trimiterea transformărilor neschimbate și teleportările pieselor când ancora nu se mișcă. Numărul de afișaje rămâne 97 pentru a nu degrada modelul; nu există încă o măsurare de TPS, FPS sau trafic care să cuantifice economia. Comenzile și mecanismele de recoltare și transfer rămân aceleași.

## Reglaj ulterior: scaun, viraj, 50 km/h

Punctul scaunului a fost ridicat 0,14 blocuri față de revizia anterioară (acum 0,16 sub perna scalată); poziția efectivă trebuie verificată în client. Ancorele combinei și piesele folosesc aceeași actualizare fără interpolare, pentru a evita defazarea la viraj, cu compromis posibil de mișcare mai sacadată la 20 TPS. La viteză maximă unghiul punții spate scade progresiv spre 12°; la staționare are până la 30°. Limita de 50 km/h este calculată în funcție de factorul cosmetic al HUD-ului, cu respectarea plafonului global al serverului; nu se garantează că motorul poate atinge limita în orice condiții. Comportamentul vizual și viteza efectivă trebuie măsurate în joc.

## Optimizare roți și mișcare

Fiecare roată folosește un singur ItemDisplay în loc de cinci: rotațiile fixe ale cuburilor sunt păstrate ca rotații de element Minecraft, iar întregul ansamblu primește aceeași rotație de viraj și rulare. Numărul total scade de la 97 la 81 afișaje (−16, aproximativ 16,5%), fără eliminarea cuburilor sau a texturilor. Comparația automată locală a verificat fiecare colț și fețele/UV-urile tuturor celor 68 cuburi de roată față de exportul anterior; validarea finală de client rămâne necesară. Pentru a îmbunătăți fluiditatea față de varianta fără interpolare, scaunul și piesele au aceeași interpolare de un tick. Costul TPS/FPS efectiv nu a fost măsurat și pot exista în continuare decalaje sau glitch-uri de client.

## Încercare nouă de reducere a tremuratului în viraje

Piesele CL1000 sunt ancorate la centrul fizic al vehiculului cu yaw-ul entității setat la zero; yaw-ul este compus în quaternionul de transformare al fiecărei piese în loc să fie transmis prin rotația cuantizată a entității. În plus, semnul quaternionului rămâne continuu la trecerea prin ±180° și la rotații repetate. Testele verifică matematic poziția pivoturilor la diferite unghiuri și continuitatea semnelor. Această modificare crește numărul transformărilor trimise la virare, dar permite unghiuri mai precise; rigul rămâne la 81 afișaje și nu trimite transformări fixe în mers drept. Nu este măsurată performanța și nu există validare vizuală a fluidității sau a ancorei jucătorului în client.

## Tub automat și grâu vizibil în remorcă

Tubul nu mai are comandă: caută remorci agricole încărcate în același world în jurul poziției viitoarei guri extinse. Se deschide în limita de 4 blocuri de acea poziție și se închide după 4,8 blocuri, pentru a evita oscilația la limită. Transferul rămâne condiționat de deschidere ≥85°, buncăr nenul, benă sub tub, distanță orizontală de cel mult 2,2 și spațiu în inventar. Logica rulează și pe combina staționară fără șofer, cât timp vehiculul și remorca sunt încărcate. `/vehicle combina lucru` rămâne comanda hederului.

Pentru remorcile agricole, grâul și semințele sunt reprezentate printr-o singură masă galbenă care își modifică înălțimea după cantitatea reală din inventar (capacitate vizuală 27×64), nu prin zeci de iteme plutitoare. Celelalte tipuri de încărcătură păstrează reprezentarea existentă. Curgerea este o coloană îngustă de particule care pornește numai la transfer reușit. Nu se introduce un al doilea inventar sau o salvare separată pentru nivelul grafic. Poziția suprafeței, aspectul vizual, geometria tubului și persistarea la restart trebuie confirmate în Minecraft; o benă cu alte iteme amestecate poate avea suprapuneri vizuale.

## Heder automat și flux limitat la benă

Când șoferul este în combină, motorul funcționează, vehiculul este pe sol și buncărul are loc pentru cel puțin o recoltă, senzorul verifică o fâșie în fața hederului o dată la patru tickuri. Detectează numai grâu matur în chunk-uri deja încărcate; după trei verificări fără grâu ridică hederul. Recoltarea propriu-zisă are în continuare nevoie de deplasare înainte și respectă evenimentele de protecție. Nu mai e necesară comanda `lucru`; `/vehicle combina` afișează doar informații. Benzile de recoltare împart o singură listă de blocuri vizitate pe tick pentru a evita verificări și evenimente duplicate. Nu există benchmark de TPS.

Jetul folosește particule DUST aurii fără gravitația efectului FALLING_DUST, generate numai între gura tubului și suprafața de încărcare, dar nu mai jos de un bloc peste originea remorcii. Originea acesteia este o aproximație a nivelului solului; aspectul și durata particulelor rămân dependente de client. Piesele și scaunul au interpolare de două tickuri; la fiecare transformare se retrimite startul interpolării pentru a încerca reducerea sacadării în curbe. Este un compromis cu puțină întârziere vizuală și necesită test live: nu garantează eliminarea tuturor glitch-urilor.

## Restaurare după compactarea corpului

Revizia cu 70 afișaje a fost respinsă la testul în joc: unele piese apar deplasate și FPS-ul a rămas la 15 cu 13 combine. Gruparea respectivă este retrasă; se revine la exportul anterior cu 81 afișaje, inclusiv roțile compactate. Testele matematice anterioare nu au reprezentat fidel randarea reală a clientului Minecraft și nu constituie dovadă vizuală. Restaurarea necesită restart și verificare în client; nu este o optimizare FPS. Pentru un câștig semnificativ este necesară o soluție de randare sau un LOD nou, testat în joc; nu se promite un câștig din această restaurare.

## Verificarea planului FPS

Display-urile CL1000 aveau deja umbrele zero și nu trimiteau transformări dacă poziția/rotația calculată era identică; ele sunt totuși randate pe client când stau pe loc. Noua memorare a pozei evită și recalcularea celor 81 transformări pe server când nimic nu se schimbă. Nu se așteaptă un câștig mare de FPS de la această schimbare. Luminozitatea nu este forțată: ar modifica aspectul noaptea, iar aceasta nu elimină randarea fiecărui display.

Grupele axiale standard propuse au fost deja încercate în revizia de 70 și au fost retrase după raportul de piese deplasate. Exportul curent rămâne identic celui de 81. Un LOD bazat pe eliminarea a 69 de display-uri fără un model alternativ nu păstrează silueta; `view_range` singur nu asigură distanțe fixe în toate setările clientului și nu furnizează un model alternativ. Prin urmare LOD-ul și gruparea nu au fost aplicate în acest patch; este necesară o versiune simplificată verificată separat în client și un mecanism de selecție pe jucător.

## Vizibilitate parțială a detaliilor la distanță

Analiza manifestului exportat: 81 ItemDisplay; `body` 48, `header_assembly` 11, `reel` 5, `intake_auger` 1, `unloading_auger` 9, scaun 3 și roți 4. Cuburile cu rotație zero sunt deja grupate: caroseria are un afișaj cu 62 cuburi, hederul un afișaj cu 14. Nu pot fi unite într-unul singur fără a pierde mișcarea independentă a hederului. `intake_auger` în acest export conține un singur cub și un afișaj, nu 64 de cuburi: identificarea ca șnec este incertă. Nu a fost înlocuit; nu ar economisi afișaje și ar strica altă piesă.

Cele 21 de afișaje cu detalii selectate (19 grupe cu cuburi mici și două grupe de dinți ai hederului) primesc `view_range` 28/64. Clientul vanilla face culling per jucător, fără spawn/despawn nou sau buclă de scanare. Pragul efectiv depinde de setarea clientului privind distanța entităților și de scalarea Minecraft; nu este garantat exact 28 blocuri. De aproape modelul este identic. Roțile, hederul de bază, tubul, rabatorul și toate părțile structurale rămân cu distanța normală. În zona de distanță medie, cu setări standard, pot rămâne 60 afișaje ale modelului randate din 81; toate cele 81 entități există încă pe server. Fără măsurare live nu putem garanta lipsa golurilor, FPS, sau modul în care clientul tratează animațiile după reapariție. Nu atinge ținta sub 25; gruparea agresivă a rotațiilor a fost retrasă după regresia vizuală anterioară.

## Candidat experimental cu 14 afișaje

Exportul anterior cu 81 afișaje, manifestul și packul sunt păstrate în `assets/backup-81/` și în istoricul Git. Candidatul are: corp 5 (1 grup plus 4 cu rotații compuse păstrate exact), heder 1, rabator 1, șnec 1, tub 1, scaun 1 și roți 4 = **14 ItemDisplay** ale modelului. Există separat entitățile tehnice, inclusiv ancora scaunului. Cele 453 de cuburi sunt păstrate; distanțarea detaliilor din revizia precedentă a fost dezactivată pentru acest candidat.

Exporterul `build_approx_candidate.py` cere numpy/scipy; pornește exclusiv de la backup, grupează fiecare os, folosește permutări ale axelor cuburilor și o rotație nativă permisă. Păstrează centrele cuburilor și aproximă orientarea; remapează fețe/UV. Cele patru grupe compuse unde aproximația ar fi fost 22,5–45° rămân separate. Raportul `assets/approximate-candidate-report.json` estimează maxim 10° și 0,235 blocuri la un colț pentru corp și 7,5°/0,091 blocuri pentru heder; aceste cifre sunt matematice, nu garantează corectitudinea randării Minecraft. Rotirile elementelor, fețele/UV, iluminarea, transparența, pivoții, rabatorul, tubul, hederul, virajele și FPS trebuie testate în joc. Nu se promite nicio performanță sau fidelitate vizuală. Revert prin restaurarea ambelor fișiere din backup, regenerarea `Cl1000Parts.java`, revenirea testelor/generatorului/rendererului la revizia `52ef51f` și redeploy cu baseline-ul instalat actual.

## Restaurare după testul candidatului de 14 afișaje

Candidatul a fost respins în joc din cauza aspectului și a pieselor deplasate. Exportul cu 81 de afișaje este restaurat din backup. Candidatul de 14 și raportul rămân în Git pentru investigație, dar nu reprezintă modelul curent. Este adăugat un selector 3D în preview-ul existent: el salvează un plan cu UUID-uri ale cuburilor originale, fără să aplice automat modificări în Minecraft sau să garanteze că grupurile sunt compatibile cu un singur ItemDisplay.

## Modelul separat de utilizator — reasamblare fidelă

Fișierul `downloads/CL1000-nou-pe-bucati.bbmodel` conține 436 mesh-uri, separate în `fata` (124), `spate` (184), roți (4×17), tub (11) și rabator (49). Regruparea include copii redenumite, dar cele opt ID-uri de vârf ale fiecărui mesh corespund în mod unic originalului; toate coordonatele vârfurilor și fețele/UV sunt identice cu originalul. Cele 17 elemente absente sunt toate din `STEERINGWHEEL_56`.

`reassemble_user_groups.py` reconstituie o **copie** `downloads/CL1000-reasamblat-pe-bucati.bbmodel`, folosind apartenența la grupuri din fișierul utilizatorului, dar păstrând geometria, texturile și lanțul exact de transformări al fiecărui element din original; volanul lipsește doar din copia utilizatorului și este recuperat ca grupul separat `volan_restituit`. Asta anulează poziționările de explozie folosite pentru prezentare, fără să suprascrie fișierul utilizatorului. `assets/user-group-map.json` descrie corespondența dintre UUID-urile și numele noi și originale. Verificările rejectează orice schimbare de geometrie/UV, piesă nemapată, duplicare sau altă piesă lipsă; verifică integral lanțurile de transformări și 453 elemente. Copia nu este un export Minecraft și nu reduce implicit numărul ItemDisplay; fără conversie și teste în joc nu este instalată.

## Export pentru joc din modelul confirmat

`verify_user_game_export.py` convertește modelul reasamblat confirmat, aplică aceleași oase/pivoți, reglaje și scară ca versiunea existentă, restabilește ordinea pieselor după original și reconstruiește pack-ul. Verificarea locală cu numpy/scipy confirmă că pack-ul de piese generat este identic byte cu byte (`SHA-256 c7de36dbb36f3f6b83296541257e940000d91bccc43eec16c1f976cdff4ee098`) și `Cl1000Parts.java` este identic. Modelul confirmat este, prin urmare, aceeași geometrie de joc ca versiunea restaurată; grupurile Blockbench nu micșorează numărul de entități. Instalarea repune aceeași versiune de joc (81 afișaje pentru model), nu pretinde o îmbunătățire a FPS. Necesită restart; verificarea în client rămâne la utilizator.

## Restaurarea modelului complet și reducerea actualizărilor

LOD-ul cu un singur afișaj a fost retras la cererea utilizatorului, inclusiv logica per-jucător și proxy-ul. Cele 81 de modele sunt identice byte cu byte cu backup-ul. Vechiul culling parțial al detaliilor a fost eliminat, astfel încât modelul complet să rămână disponibil la distanța normală de urmărire a entităților.

Un CL1000 obișnuit are 81 ItemDisplay vizibile, 1 ItemDisplay gol folosit ca ancoră pentru scaun și 1 Interaction = **83 entități tehnice** în repaus, fără șofer. Cu șofer se adaugă un porc invizibil ca suport al pasagerului = **84**, fără a număra jucătorul, remorca sau entități/particule externe. Nu are 15–20 de hitbox-uri; există un singur Interaction. Scaunul și interacțiunea sunt păstrate pentru funcționare.

Părțile modelului evitau deja transformările identice; acum și hitbox-ul, ancora scaunului și rotația porcului evită actualizările identice pentru CL1000. Dacă lumina, starea scaunului sau un mecanism se schimbă, actualizările necesare pot fi în continuare trimise. Nu se susține un rezultat FPS: oprirea mesajelor nu împiedică clientul să randeze sau să țină evidența entităților existente. Privitul în jos nu demonstrează singur cauza exactă a FPS-ului. PacketEvents nu reduce prin sine numărul entităților pe care clientul le urmărește. Gruparea rotațiilor native a fost deja retrasă după deplasări constatate live, iar matricele transformărilor disponibile în același os au fost verificate: nu există alte perechi de rotații strict identice de grupat simplu. Nu se pretinde reducerea la 15 entități sau o conversie fără risc nevalidată în joc.

## Testul explicit cu 10 afișaje

La cererea utilizatorului, candidatul aproximativ cu 10 modele devine versiunea de test: corp, heder, rabator, melc, tub, patru roți și scaun/volan. Există în continuare o ancoră ItemDisplay goală și un Interaction: 12 entități tehnice fără șofer, 13 cu porcul suport. Nu există LOD. Piesele nu corespund exact celor nouă foldere: oasele animate sunt separate.

Exportul conține toate cele 453 de cuburi, dar orientările sunt aproximative (maxim 45° și 0,235 blocuri la un colț, după raport). Poate arăta greșit; UV, geometria, virajele și FPS nu sunt validate în Minecraft. Copia exactă a packului anterior se află în `assets/backup-81/`; metadata se poate regenera cu generatorul din manifestul backup. Întregul istoric de mai sus descrie reviziile trecute, nu modelul activ.

## Testul hibrid cu 35 ItemDisplay-uri

La cererea utilizatorului, se instalează candidatul `experimental-exact-hybrid`: rotirile incompatibile nu sunt aproximate, ci păstrate în afișaje separate. Rezultă 35 de afișaje ale modelului, plus ancora goală de scaun și un Interaction: 37 entități tehnice fără șofer, 38 cu porcul de scaun. Matematica rotațiilor testată nu validează Minecraft, texturile sau animațiile. Versiunea cu 10 și backupul cu 81 sunt păstrate; instalarea necesită restart manual.

## Corecție experimentală a rotației ItemDisplay

După raportul de piese plutitoare în testul de 35, candidatul este regenerat ținând cont de rotația de 180° a item display-ului din client, suplimentar rotației de compensare a rigului; acestea se anulează în calculul folosit pentru grupare. Roțile și grupurile incompatibile rămân neatinse față de backup; nu se rotunjesc unghiuri. Testul verifică toate colțurile celor 232 cuburi reunite conform modelului de transformări presupus și verifică identitatea modelelor rămase separate. Testul nu verifică UV, clientul Minecraft sau performanța; este o ipoteză de corecție, care necesită test vizual. Numărul rămâne 35 de afișaje vizibile.

## Actualizări staționare: remorci și modelele Horizon

Cache-ul compară separat poziția/rotația entității și transformarea afișajului pentru remorci, Horizon Go Kart și Horizon Off Roader. La poziție sau animație schimbată se actualizează valorile relevante; vibrația motorului Go Kart rămâne activă cât motorul funcționează. La remorci, încărcătura, nivelul de lichid/cereale, vizibilitatea, iluminarea și noile afișaje ale inventarului se procesează în continuare separat. Cache-ul afișajelor eliminate din inventar se curăță. Nu este modificat modelul combinei sau al celorlalte vehicule și nu se pretinde zero pachete ori câștig FPS fără măsurare; testul în joc al remorcilor, articulațiilor, pasagerilor și mecanismelor este necesar.

## Vopsirea CL1000 (test Minecraft necesar)

CL1000 păstrează cele 35 ItemDisplay și modelul implicit necolorat byte cu byte. Sistemul de spray existent trimite RGB-ul către toate piesele CL1000 și persistă în starea vehiculului; golirea vopselei revine la modelele originale. În varianta vopsită, pixelii roșii ai atlasului primesc nuanța aleasă, cu umbrele păstrate; sticla, cauciucurile, metalele și ceilalți pixeli rămân nevopsiți. Toate piesele primesc aceeași culoare; nu există selecție separată de culoare pentru fiecare componentă.

Modelele vopsite conțin un strat de bază și, doar pe fețele relevante, un strat Minecraft cu dye. Nu se creează entități suplimentare, dar modelul vopsit poate necesita geometrie/randare suplimentară față de cel nevopsit. Testele de mască și geometrie sunt offline: transparența, culorile, fețele/UV, FPS, spray și persistența trebuie verificate în Minecraft. Folosirea sprayului păstrează regulile existente de permisiune și cric.

## Reducere geometrie suplimentară pentru vopsea

Fețele al căror UV conține exclusiv pixeli roșii (inclusiv o margine conservatoare de un pixel) folosesc direct o singură față colorabilă. Fețele mixte rămân împărțite în două, pentru a păstra detaliile necolorate. Comparativ cu implementarea anterioară de vopsea, aceasta elimină 369 din 1.730 fețe suplimentare (~21%); rămân 1.361. Modelul nevopsit este identic și nu beneficiază de această reducere. Contorizarea este structurală, nu măsoară FPS sau numărul real de draw calls în Minecraft. Se păstrează 35 afișaje și culorile RGB, fără LOD ori modificări ale formei. Clientul trebuie testat pentru aspect, transparență, vopsire, persistență și performanță.

## Corecția piesei din fața hederului

Piesa exportată sub numele intern `intake_auger` este fixă față de heder: își păstrează poziția și orientarea inițială, urmând ridicarea/coborârea hederului, fără rotație proprie. Rabatorul și tubul de descărcare rămân animate ca înainte. Nu se modifică modelul, vopseaua, recoltatul sau numărul de afișaje; dispar actualizările de rotație ale acestei piese în timpul recoltării. Necesită verificare vizuală în joc.

## Grupare piesă fixă în heder: 34 afișaje

După eliminarea rotației proprii, cubul piesei din față urmează strict hederul. L-am inclus în modelul acestuia, păstrând orientarea de 45°, UV-urile și pivotul relativ; nu există rotunjire a unghiului. Celelalte 452 cuburi și animațiile lor nu se modifică. Sunt 34 afișaje vizibile în loc de 35, aceeași geometrie și culori, fără LOD. Testul compară colțurile cu varianta de 35 la poziții și orientări diferite ale hederului și verifică UV-urile și celelalte fișiere. Calculele presupun convenția Y180 folosită de exportul anterior; nu înlocuiesc verificarea în Minecraft. Backup-ul `assets/experimental-exact-hybrid` rămâne nemodificat pentru revenire. Nu se poate estima câștigul FPS fără măsurare.

## Grupare cu rotații relative exacte: 29 afișaje

Au fost reunite cinci perechi de afișaje aparținând aceluiași os, cu același pivot și diferențe de rotație reprezentabile nativ ca ±22,5° sau ±45°. În total zece cuburi au fost convertite fără rotunjirea unghiurilor, păstrând fețele și coordonatele UV; toate celelalte cuburi sunt nemodificate. Sunt 29 afișaje vizibile în loc de 34, cu același număr de cuburi (453), aceeași vopsea și aceleași animații. Nu se activează LOD. Testele compară toate colțurile și UV-urile cuburilor mutate la mai multe poziții ale hederului și orientări ale vehiculului; ele folosesc convenția de randare Y180 presupusă de exportul deja testat, deci nu înlocuiesc testul vizual în Minecraft. Varianta confirmată cu 34 de afișaje este păstrată în `assets/experimental-fixed-header`; FPS-ul trebuie măsurat.

## Grupări suplimentare cu sfert de tură exact: 26 afișaje

Trei afișaje co-mobile cu pivot comun sunt reunite cu părțile vecine, reducând numărul de la 29 la 26; cele 453 de cuburi rămân. O pereche folosește direct rotația nativă −22,5°. Pentru alte două, diferența de 67,5° se reprezintă exact ca o permutare de axe de 90° și rotație nativă −22,5°. Fețele și rotațiile UV sunt remapate fără aproximare conform convenției exportului anterior; 44 dintre cele 50 cuburi mutate sunt la heder. Testele compară colțurile, rotațiile și UV-urile, inclusiv cu hederul ridicat, dar randarea și texturile trebuie verificate în Minecraft. Varianta de 29 afișaje confirmată de utilizator rămâne în `assets/experimental-exact-pairs`. Nu se modifică mecanismele sau LOD și nu se estimează creșterea de FPS fără măsurare.

## Grupări suplimentare exacte: 22 afișaje

Patru afișaje au fost reunite cu părți care se mișcă rigid împreună: două prin compunerea exactă a rotațiilor cuburilor, două prin includerea unor piese fixe ale volanului în caroserie, cu păstrarea pivotului relativ. Nu a fost modificat scaunul jucătorului, rabatorul sau tubul. Sunt 22 afișaje vizibile și 453 de cuburi. Testele compară colțuri, pivoți și UV-uri, păstrează neatinse celelalte active și includ poziții ale hederului și orientări ale șasiului. În Minecraft trebuie verificate vizual, inclusiv textura și vopsirea; convenția de randare testată anterior este o ipoteză. Varianta confirmată cu 26 este disponibilă în `assets/experimental-quarter-turns`. Nu am identificat încă două grupări suplimentare exacte pentru a ajunge la 20 fără compromisuri de formă sau mișcare; nu se folosește LOD.

## Căutare suplimentară la 22 afișaje

`audit_exact_candidates.py` verifică fiecare pereche cu mișcare rigidă comună (inclusiv corp/volan), permițând toate cele 24 de permutări de axe care păstrează orientarea și rotațiile native pe X/Y/Z de 0, ±22,5 și ±45 de grade, inclusiv rotațiile deja aplicate cuburilor. La varianta cu 26 găsește cele patru grupări folosite; la varianta cu 22 nu mai găsește nicio grupare completă pereche orientată exact prin această metodă. Scanarea individuală a cuburilor către celelalte afișaje existente arată că doar 13 din 150 cuburi ale afișajului 0006 au orientări compatibile cu un alt afișaj; niciun afișaj nu are toate cuburile redistribuibile către celelalte existente. Scanarea verifică numai orientările: rezultate posibile ar necesita teste separate de pivoti, limite, UV, mișcare și client. Lipsa rezultatelor nu exclude alte metode sau redistribuirea cuburilor. Nu s-a schimbat modelul instalat.

Notă de compatibilitate: câmpul `transformation` pe submodele din item-definition a fost introdus în 26.1, nu este o soluție directă pentru serverul/clientul 1.21.4: https://www.minecraft.net/en-us/article/minecraft-java-edition-26-1.

## Verificare foldere utilizator: față și spate

După clarificare: hederul se ridică și coboară împreună, iar spatele rămâne fix față de caroserie. Reexportarea fără schimbarea sursei arată că folderul `fata` are 121 cuburi în `header_assembly` și unul în fostul `intake_auger` (între timp unit exact cu hederul), plus două capete de piston `Object_357`/`Object_359` prinse de corp, conform reglajului aprobat. Folderul `spate` are 181 cuburi în corp și trei în `seat_driver`; acestea nu au animație proprie. Volanul restituit are 17 cuburi în corp. Rabatorul (49) și tubul (11) rămân mobile, iar fiecare roată are 17 cuburi. Aceasta este maparea elementelor, nu o garanție că fiecare folder are un singur ItemDisplay.

Maparea a fost regenerată local prin pipeline-ul cu numpy/scipy; CI verifică fixture-ul și amprentele fișierelor de intrare, fără a rula conversia numerică. Codul de animație a fost extras într-o funcție testabilă, fără schimbarea formulelor; testele verifică părțile fixe și articulate și regresia pe formulele anterioare. Nu s-a modificat geometria sau numărul de afișaje. Testele offline și matematice nu înlocuiesc testul vizual în Minecraft.
