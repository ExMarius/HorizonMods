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

## Conversie experimentală

`node prototype_cuboids.cjs /cale/noua.bbmodel` produce o aproximare cu cuburi,
nu un model fidel sau pregătit de instalare. Auditul actual: 2.703 cuburi și
113 ItemDisplay-uri, față de 45 în modelul SUP instalat; cele două plăcuțe cu
text lipsesc. Buncărul este aproximat în trepte, iar discurile, anvelopele și
furtunurile sunt aproximate. Testul numeric validează reconstrucția cuburilor
convertite de exporter, nu fidelitatea față de suprafețele curbe sau randarea
în Minecraft. Nu folosi această ieșire ca pack pe server.
