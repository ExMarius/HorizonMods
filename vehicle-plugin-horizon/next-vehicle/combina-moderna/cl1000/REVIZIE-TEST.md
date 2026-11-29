# CL1000 — ajustare după feedbackul din Minecraft

Revizia precedentă la 1,45× a fost respinsă ca prea mare. Scara este acum 1,10× față de exportul de bază: dimensiuni calculate aproximativ 5,28 blocuri lățime totală, 4,09 înălțime și 9,35 lungime, înainte de a lua în calcul orice poziție articulată. Este cu circa 24% mai mică liniar decât versiunea 1,45×. Nu se certifică vizual înălțimea cabinei sau spațiul pentru jucător până la un test în client.

Roțile sunt îngustate cu 18% în direcția axului, fără a le micșora diametrul. Centrele sunt deplasate spre caroserie cu jumătate din lățimea eliminată pentru a menține aproximativ poziția feței interioare. Punctele, scaunul, zona de recoltare și gura tubului sunt scalate odată cu modelul. Centrul gurii la deschidere 90° este calculat la (5,1902, 2,8281, -1,1308) în coordonatele locale Paper.

A fost anulată simplificarea rabatorului: s-au restaurat toate cele 49 cuburi ale grupului original. Exportul are acum 453 cuburi și 97 ItemDisplay. Ierarhia de animație heder → rabator/melc și rotația X au rămas active. Acesta este un prim remediu pentru „cel din față”; nu dovedește în sine că defectul observat în Minecraft a dispărut. Componenta considerată melc rămâne provizorie. Păstrăm comenzile `/vehicle combina lucru` și `/vehicle combina tub`, inclusiv descărcarea automată.

Verificările automate țintite nu pot demonstra aspectul sau comportamentul în client, atingerea roților de corp, poziția jucătorului, funcționarea completă a hederului și transferul ori siguranța persistentei la crash.
