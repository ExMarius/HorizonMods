# Propunere: recoltare și descărcare CL1000

Acesta este un plan, nu o funcție instalată. Preview-ul folosește texturi Minecraft pentru culturi și iteme, respectiv modelele tractorului și remorcilor din proiect; amplasarea lor este aproximativă. Capacitatea și cantitățile afișate nu sunt stabilite pentru server.

## Recoltare

- Hederul de cereale și rabatorul lucrează în fața combinei, în timp ce aceasta înaintează. Încep cu grâul Minecraft ajuns la maturitate; plantele imature rămân intacte.
- Grâul matur produce grâu (`WHEAT`) și semințe (`WHEAT_SEEDS`), în cantitățile cerute de utilizator: 2 grâu și 1 sămânță pentru fiecare bloc matur. Se colectează în buncăr pe tipuri distincte. Conform deciziei utilizatorului, nu se produc brazde, paie sau baloturi: grâul și semințele merg în buncăr, apoi în remorcă.
- Cu hederul ridicat la/peste −6° sau treieratul oprit, rabatorul și melcul se opresc imediat și recoltarea se oprește. Cu buncărul plin, combina nu distruge plantele a căror recoltă nu încape. Porumbul rămâne neimplementat.

## Transfer în remorcă, inclusiv în mers

- Tubul trebuie deschis spre exterior; tractorul poate trage o remorcă agricolă compatibilă în paralel, fără să fie decuplată. Conținutul intră în inventarul efectiv al remorcii, nu în obiecte fizice aruncate pe jos. În codul actual `TRACTOR_TRAILER` și `TRACTOR_TRAILER_MODERN` au inventar de 27 sloturi; alegerea exactă a remorcii RM-2 și a volumului benei trebuie legată de modelul din joc.
- La fiecare actualizare, transformăm poziția gurii tubului în coordonatele locale ale benei, ținând cont de poziția și yaw-ul actual al ambelor vehicule. Transferul este permis doar dacă gura este deasupra deschiderii benei, la o înălțime adecvată. Asta funcționează și când ambele se deplasează; dacă ies din aliniere, se oprește imediat.
- Transferul mută numai cantitatea care încape, scăzând exact ce s-a acceptat în inventarul remorcii. Se întrerupe la remorcă plină, buncăr gol, tub închis, remorcă dispărută/hibernată sau distanță nepotrivită. Datele buncărului trebuie persistate; transferul în memorie nu este o garanție de siguranță la crash, care necesită proiectare separată.
- Fluxul vizual de boabe/semințe este decorativ și este afișat numai cât transferul are loc; nu produce iteme Minecraft care pot fi culese sau duplicate. Poate folosi particule sau afișaje temporare limitate ca număr. Clientul vede să cadă în benă, în timp ce inventarul se actualizează pe server.

## Sisteme complementare

- Indicator de umplere și tipuri din buncăr; notificări la buncăr/remorcă plină sau tub nealiniat, fără spam.
- Mișcarea rabatorului, a roților și a tubului; sunete și particule limitate; feedback când hederul este ridicat. Fără logici pentru porumb până la o etapă ulterioară.
- Persistență pentru conținut și starea relevantă, restaurare după garare/restart; descărcarea activă se oprește la dispariția unui vehicul. Compatibilitate cu inventarele existente, fără un jurnal tranzacțional nou în această etapă.
- Folosim mecanismele de evenimente ale serverului pentru recoltare și păstrăm protecțiile suplimentare amânate. Nu încărcăm chunk-uri doar ca să căutăm remorci; căutarea și particulele se limitează la vehiculele apropiate și active.

## Ordinea de integrare

1. Model și rig: integrare în pack-ul existent fără suprascrierea celorlalte modele, afișare și poziția șoferului, apoi roți, heder, rabator și tub. Conversia actuală are 97 părți ItemDisplay, pivoți și UV nevalidate în client; se verifică în Minecraft înainte de a pretinde fidelitate sau performanță.
2. Comportament: înaintare, ridicare heder și oprire graduală, recoltare matură și buncăr persistent; fără recoltarea porumbului.
3. Descărcare: calculul poziției relative a gurii tubului pentru ambele remorci, transfer în inventarul lor existent inclusiv în mers, și efecte vizuale fără iteme reale duplicabile.
4. Verificare cu utilizatorul în Minecraft: modele, locul șoferului, animații, culturi, inventar, garare și restart. Acestea nu au fost încă implementate sau validate pentru combină.

## Progres implementare

`paper-plugin/.../vehicle/CombineHopper.java` conține contabilitatea inițială a grâului și semințelor și transferul limitat către inventarul existent al remorcii agricole. Nu este încă legat de un vehicul, recoltare, geometrie, comenzi sau persistență și nu constituie funcționalitate activă. Acceptarea unei recolte este integrală sau deloc și respinge iteme necunoscute/cu metadate; se scade din buncăr numai cantitatea acceptată de inventar. Persistența separată și crash-ul nu sunt tranzacționale. Capacitatea nu este stabilită.

`CombineHarvest.java` pregătește recoltarea pe traseul hederului: parcurgere limitată, doar chunk-uri încărcate, grâu matur și eveniment `BlockBreakEvent` cu anulare respectată. Recolta integrală trebuie să încapă înainte de schimbarea blocului, nu se generează iteme pe sol. Calea trebuie conectată la hederul real, condițiile de mers, driver și buncărul persistent; nu rulează încă. Poziția/latimea necesită calibrare în Minecraft; evenimentele altor pluginuri trebuie verificate în practică.

Buncărul are acum conversie explicită la și din liste de `ItemStack` compatibile cu formatul compartimentelor deja utilizat de `StoredVehicle`. Restaurarea respinge conținutul invalid sau peste capacitate, fără trunchiere intenționată; lipsa listei înseamnă buncăr gol pentru un vehicul nou. Aceste metode **nu sunt încă conectate** la `LandVehicle` sau `VehicleManager`, deci gararea și restartul nu salvează încă un buncăr CL1000. Capacitatea trebuie stabilită înainte de conectare; nu există garanție tranzacțională între fișierul vehiculelor și cel al remorcilor.

`CombineController` conectează provizoriu buncărul și recoltarea la ciclul unui `LandVehicle` cu id `cl1000`: hederul pornește ridicat, treieratul oprit, iar locul de recoltare și lățimea sunt estimate și necesită calibrare. `LandVehicle.storageContents/restoreStorage` folosesc cheia `cl1000_hopper` în structura existentă pentru garare/restart; capacitatea este 1.200 iteme cumulate. Definiția CL1000 este înregistrată experimental, comenzile și transferul sunt conectate în cod dar indisponibile până la instalarea pe server, iar persistența completă și recuperarea erorilor nu au fost verificate în joc.

Controalele pregătite pentru conducător sunt `/vehicle combina heder`, `treierat`, `tub`, `descarca` și `buncar`. Ele nu pot fi folosite în practică până la instalarea pluginului și a pack-ului; descărcarea nu este încă activată.

Descărcarea experimentală este acum conectată în `CombineController` la cele două inventare de remorcă existente: verifică pe fiecare tick gura tubului și interiorul benei în coordonatele remorcii, inclusiv în mers; mută până la 25 iteme/tick, numai cât încape și afișează particule, nu obiecte culese. `/vehicle combina descarca` pornește/oprește. Se oprește când tubul nu e deschis complet, șoferul sau energia lipsesc, remorca nu e aliniată/disponibilă/plină sau buncărul e gol. Poziția gurii și limitele sunt calculate din modelele proiectului și trebuie verificate/calibrate în Minecraft; vehiculul este înregistrat experimental, dar nu este instalat. Salvarea buncărului și remorcii în fișiere separate nu este tranzacțională la crash.

Siguranță: treieratul și descărcarea sunt dezactivate și când ciclul vehiculului iese devreme din cauza repausului, transportului sau cricului; nu repornesc automat la urcarea șoferului. Comenzile notifică atunci când lipsește motorul/combustibilul sau când se întrerupe descărcarea. Aceste mecanisme sunt nevalidate în client.

## Parametrii utilizatorului din ultima revizie

Heder -16..0°, mișcare 2,5°/tick; treierare doar peste -6°, cu oprire imediată a rotației sub prag; rabator -0,22 rad/tick, melc -0,35 rad/tick. Grâu matur: 2 grâu + 1 sămânță, limită 1.200 iteme. Banda de recoltare are lățimea 4,8 blocuri și adâncimea 3,4..4,2 blocuri în față; pragul de mișcare 0,02 este interpretat ca blocuri/tick, în direcția înainte. Tubul deschis folosește centrul gurii calculat din model și raza maximă de 1,8 blocuri plus verificarea că punctul este peste interiorul benei.

Coordonata fixă cerută inițial pentru gura tubului a fost înlocuită cu centrul feței de jos al piesei originale `Object_597`, rotit în jurul pivotului tubului exact ca rigul Paper. La 90°, acesta se află aproximativ la X=4,7183, Y=2,5710, Z=-1,0280 în axele locale ale vehiculului Paper; ~4,86 era limita exterioară a ansamblului, nu centrul gurii. Rămâne necesară verificarea în client a alinierii randării și a materialului. Piesa `BODY_212` a fost aleasă provizoriu ca melc; pivotul este centrul axului acesteia și rotația este pe X, dar forma și poziția cer confirmare în client. Perna `Object_649` furnizează poziția scaunului; pig carrier / poziția jucătorului necesită confirmare în client. Testele automate curente nu sunt integrare pe server real.
