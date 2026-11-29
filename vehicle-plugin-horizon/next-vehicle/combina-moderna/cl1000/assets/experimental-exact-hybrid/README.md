# Candidat hibrid, neinstalat

Generare: `build_ten_candidate.py --exact-only` (numpy/scipy). Pornind de la backup-81,
convertește și unește numai grupe cu rotație reprezentabilă exact matematic prin
permutare de axe și rotație nativă; grupele incompatibile rămân ItemDisplay
separate. Rezultatul are 35 ItemDisplay ale modelului și toate cele 453 cuburi.
Raportul este o verificare a matricei de rotație, nu a clientului Minecraft.

Nu este demonstrată fidelitatea în Minecraft: axele fețelor/UV, ordinea
transformărilor, pivoții, animațiile, virajele și FPS necesită verificare reală.
Un experiment anterior aparent exact a avut piese deplasate. Acest ZIP nu este
instalat și nu trebuie folosit fără metadata rig corespunzătoare și teste.
