# Studiu: semănătoare inspirată de seederul existent

Model nou, separat de SUP-ul instalat: buncăr deschis, două roți și șapte
unități de lucru inspirate de `trailer_seeder_body.json` și `seed_spiker.json`
din resursele jocului. Nu este o copie exactă și nici o replică la scară a unui
utilaj real. `python3 build_model.py` regenerează sursa Blockbench; `node
server.cjs` pornește preview-ul cu UTB. Este exclusiv un studiu vizual, nu
înlocuiește resursele sau pluginul instalat.

Pentru o eventuală integrare sunt necesare export și metadate noi, adaptarea
rig-ului și a coliziunii la noua geometrie, apoi testarea cuplei, a terenului,
plantării și a aspectului în client; simularea treptei nu dovedește fizica din joc.
