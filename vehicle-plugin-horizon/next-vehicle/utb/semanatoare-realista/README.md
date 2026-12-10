# Concept 3D semănătoare inspirată SUP

Studiu vizual procedural Three.js, inspirat de utilaje SUP românești: buncăr
trapezoidal, capace, cadru, transmisii, 21 de tuburi, arcuri și discuri,
roți și bară articulată. Nu este replică la scară și nu este un model vanilla
sau Blockbench; cilindrii, suprafețele și tuburile nu se pot instala direct în
Minecraft. Exportul/conversia fidelă, integrarea cu pluginul, performanța și
verificarea vizuală în client rămân de făcut. Nu modifică SUP-ul instalat.

Preview: `node server.cjs` din acest director. Poziția cuplei și simularea
urcării sunt strict geometrice și nu dovedesc fizica pe server.
Referință vizuală: https://utilajetractor.ro/utilaje-agricole-noi/semanatoare-universala-paioase-sup-29dk-11

## Conversie experimentală și optimizare

`node prototype_cuboids.cjs /cale/noua.bbmodel` produce o aproximare cu cuburi,
nu un model fidel sau pregătit de instalare. Exportul generic, urmat de
`compact_wheels.py`, are în prezent **16 ItemDisplay-uri și 2.405 cuburi**,
față de 113 afișaje în primul prototip. Există și varianta `--low-display`:
**5 afișaje și 1.981 de cuburi** (cadru, bară, două roți și picior). În conversie, buncărul este aproximat
în trepte, iar discurile, anvelopele, arcurile și furtunurile sunt aproximate;
piesele curbate sunt unite pe grile de 0,2 și 0,3 unități Blockbench, respectiv
0,0125 și 0,01875 blocuri. Varianta cu 5 afișaje folosește grila de 0,3
unități și pentru barele oblice; tije foarte mici și discuri au o aproximare
mai simplă. Brațele barei au secțiune orizontală, fără răsucire. Scrisul Horizon a fost eliminat. Inelul este o
piesă deschisă, formată din patru segmente și racordată la bară.

Testele reconstruiesc numeric cuburile exportate și verifică rotațiile roților
compactate, dar nu demonstrează fidelitatea suprafețelor curbe, cupla sau
randarea în Minecraft. Nici 5 entități nu garantează performanță pe calculatoare
slabe, deoarece geometria conține încă 1.981 de cuburi: sunt necesare măsurători
în client și testarea aspectului înainte de instalare. Nu folosi această ieșire
ca pack pe server.

## Candidat de integrare

`build_candidate.py` produce cinci definiții de item compozite pentru noul rig;
fiecare submodel conține cel mult 256 de cuburi. `generate_metadata.py` le leagă
de `SeederRig`; `merge_candidate.py` adaugă resursele doar la un pack verificat
și refuză suprascrierea resurselor vechi. Modelul este legat în sursa pluginului,
a fost instalat pentru test (run 47102314995), fără repornire; randarea clientului nu este încă verificată.

Run-ul 47102314995 a compilat și a trecut testele țintite; pe serverul Paper
temporar a verificat cinci ItemDisplay-uri, cuplarea, plantarea, urcarea și
coborârea treptei, virajul și salvarea. Pe serverul de test este necesară o
repornire și încărcarea pack-ului; vizualul, îmbinările și FPS-ul trebuie
verificate în client. Protecțiile reale și toată fizica nu au fost validate.
