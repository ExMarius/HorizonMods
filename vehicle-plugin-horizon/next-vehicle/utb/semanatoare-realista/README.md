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
față de 113 afișaje în primul prototip. În conversie, buncărul este aproximat
în trepte, iar discurile, anvelopele, arcurile și furtunurile sunt aproximate;
piesele curbate sunt unite pe grile de 0,2 și 0,3 unități Blockbench, respectiv
0,0125 și 0,01875 blocuri. Scrisul Horizon a fost eliminat. Inelul este o
piesă deschisă, formată din patru segmente și racordată la bară.

Testele reconstruiesc numeric cuburile exportate și verifică rotațiile roților
compactate, dar nu demonstrează fidelitatea suprafețelor curbe, cupla sau
randarea în Minecraft. 16 entități nu garantează performanță pe calculatoare
slabe, deoarece geometria conține încă 2.405 cuburi: sunt necesare măsurători
în client și testarea aspectului înainte de instalare. Nu folosi această ieșire
ca pack pe server.
