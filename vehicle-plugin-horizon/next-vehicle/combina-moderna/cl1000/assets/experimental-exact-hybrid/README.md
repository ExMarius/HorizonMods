# Candidat hibrid, neinstalat

Generare: `build_ten_candidate.py --exact-only` (numpy/scipy). Pornind de la backup-81,
convertește și unește numai grupe cu rotație reprezentabilă exact matematic prin
permutare de axe și rotație nativă; grupele incompatibile rămân ItemDisplay
separate. Rezultatul are 35 ItemDisplay ale modelului și toate cele 453 cuburi.
Raportul este o verificare a matricei de rotație, nu a clientului Minecraft.

Nu este demonstrată fidelitatea în Minecraft: axele fețelor/UV, ordinea
transformărilor, pivoții, animațiile, virajele și FPS necesită verificare reală.
Un experiment anterior aparent exact a avut piese deplasate. Candidatul actual este destinat testării pe server cu metadata rig corespunzătoare.

Revizia curentă încearcă să corecteze rotația suplimentară de 180° a ItemDisplay din client, omisă în comparația precedentă. Testul de colțuri modelează această rotație și rotația de compensare a rigului, dar nu este o captură din client. UV/texturile, mecanismele și aspectul în joc trebuie validate live. Roțile folosesc exact asseturile backup de 81.
