# Caiet de lucru — BMW E90 Horizon și următoarele mașini

Acest document păstrează metoda și dimensiunile modelului construit de la zero în City Studio, după feedbackul utilizatorului. Este un **punct de plecare pentru un vehicul nou**, nu un șablon care trebuie copiat orbește: proporțiile, designul, numărul de locuri și scara se aleg pentru fiecare mașină.

## 1. Ce există și ce nu este încă verificat

- Modelul editabil: `horizon_bmw_e90_studiu.bbmodel`; generator: `build_bmw_e90.py`. Situația documentată aici: **474 elemente, 4 grupuri de roți și 5 locuri modelate** (reconstrucție recentă cu plafon arcuit și căptușeală unică; vezi secțiunea 6). Modelul este inspirat de BMW E90 sedan, nu o reproducere garantat fidelă.
- Este un studiu vizual, **nu este instalat** și nu este încă un vehicul funcțional. Nu s-a stabilit transformarea finală în Minecraft; dimensiunile, conversia mesh-urilor, UV-urile, virarea, randarea pe elevator, performanța și pozițiile jucătorilor necesită verificare în client.
- Cinci perne/spătare nu înseamnă automat cinci pasageri funcționali. În special, trei jucători pe bancheta din spate nu au fost testați; nu promite că încap înainte de calibrarea scaunelor și testul în joc.
- Utilizatorul a apreciat starea generală a mașinii; modificările de detaliu au continuat ulterior. Nu trata fiecare piesă sau întregul model drept aprobat definitiv fără confirmare.
- Originalul editabil este sursa; generarea suprascrie `.bbmodel`. Salvează o copie înainte de a lucra manual în Blockbench. Modelul folosește și mesh-uri, nu doar cuburi.

## 2. Axe, unități și proporții de referință

În **acest** model, X este lățimea, Y este înălțimea, Z este lungimea. Fața este spre **+Z**, spatele spre **−Z**. Centrul mașinii este X=0; șoferul stă la +X, adică pe stânga privind înainte. Atenție: numele geometrice `stânga`/`dreapta` de la unele piese corespund semnului lui X, nu neapărat stângii șoferului. Verifică poziția efectivă.

Valorile sunt în **unități de model Blockbench**, nu blocuri de joc. Preview-ul aplică provizoriu pe BMW scale diferite pe axe: X=1,14/16, Y≈1,375/16, Z≈1,493/16, pentru a compara lungimea și înălțimea cu referința de poliție. Centrele roților sunt mutate cu caroseria; roțile păstrează lățimea X=1,14/16, iar raza pe Y și Z este mărită uniform la 1,42/16 pentru a rămâne rotunde și a umple mai bine pasajele. Solul și plafonul au fost realiniate în preview. Sursa `.bbmodel` rămâne neschimbată: **aceste transformări nu stabilesc scara de conversie în joc**, iar forma, pasajele și roțile trebuie revalidate înainte de integrare. Nu confunda coordonatele sau originea acestui studiu cu alte modele/pluginuri.

| Reper | Dimensiune/poziție în model |
|---|---|
| Caroserie laterală principală | X −14 … +14; lățime 28, fără oglinzi |
| Oglinzi | până la X ±15,47; lățime totală aproximativ 30,94 |
| Caroserie longitudinală | aproximativ Z −26 … +26, fără a considera fiecare detaliu al barelor |
| Axe roți | Z −17 spate, +17 față; distanță între axe 34 |
| Centre roți | X ±11,95; Y 5,15 |
| Anvelopă | rază 5; grosime pe X 3,6; domeniu pe fiecare parte |X| 10,15 … 13,75 |
| Jantă / butuc / spițe | extremele rămân sub |X|=14 în poziția statică |
| Podea centrală șasiu | X −9,65 … +9,65; Y 3,4 … 5; Z −25 … +25 |
| Plafon (arcuit, roșu + căptușeală neagră) | X −13,2 … +13,2; fața roșie atinge ~23,0 la centru (x=0, z=−3) și ~21,4 la colțuri; Z −11 … +5,1 |

Caroseria are 28×1,14/16≈2,00 blocuri în preview, iar cu oglinzi aproximativ 2,20; acestea sunt dimensiuni provizorii. Compară și cu modelele existente, **după aplicarea transformărilor lor reale**, înainte de a fixa scara finală. Datele preview-ului sau lățimea colliderului nu demonstrează singure lățimea vizuală instalată.

## 3. Roți și trepte de pasaj

1. Fiecare roată este un grup separat, cu pivot propriu la centrul ei; anvelopă, jantă, butuc și zece spițe sunt în același grup. În preview sliderul rotește grupul, dar nu simulează virajul jocului.
2. Roțile inițiale aveau 2,5 unități grosime și păreau prea subțiri; au fost îngroșate la 3,6. Marginea interioară a rămas la |X|=10,15 ca să nu intre în peretele pasajului; extinderea a fost spre exterior, dar anvelopa rămâne la |X|≤13,75. Nu îngroșa spre interior fără a verifica podeaua și pereții.
3. Conturul aripii se formează din segmente roșii de **0,5 unități pe Z**, cu marginea inferioară calculată în jurul cercului roții (raza 5 plus 0,55 joc). Segmentele vecine identice pot fi comasate. Asta dă treptele rotunjite, în stil Minecraft, nu o deschidere dreptunghiulară.
4. Pe lângă roată, cuburile roșii ale aripii sunt prelungite spre interior până la |X|=10, fără a schimba conturul exterior. La capetele de jos există câte două prelungiri pe pasaj: pentru fiecare axă Zc, intervalele [Zc−6, Zc−5,5] și [Zc+5,5, Zc+6], Y 4 … 5,9, |X| 10 … 12,8. Patru pasaje = opt astfel de piese.
5. Peretele din spatele roții are |X|=10 … 10,08, Y 3,4 … 10,82 și Zc±6; fața spre roată este neagră. O legătură scurtă spre podea închide fantele. Atenție: numele `Prelungire roșie pasaj` este istoric; piesa folosește material întunecat, cu fața spre habitaclu tratată separat.
6. Treptele, rotunjirea și închiderea capetelor laterale au fost corectate și acceptate. Nu le schimba pentru retușuri de interior sau podea. Nu adăuga discuri/carenaje separate peste roți și nu coborî toată aripa într-un dreptunghi: soluțiile acestea au fost respinse.
7. Verifică ambele părți de aproape, din exterior și interior: nu lăsa bej să apară prin pasaj și nici o pată neagră pe treapta roșie. Nu introduce podeaua sau panourile în anvelopă.

**Spațiu longitudinal:** anvelopele statice au raza 5: cea spate ocupă Z −22 … −12, cea față Z +12 … +22. Între limitele anvelopelor sunt 24 unități; între limitele pereților interiori ai pasajelor (−11 și +11) sunt 22. Acestea sunt repere geometrice, nu dovadă a spațiului disponibil pentru corpul jucătorului. Conturul treptelor și consolele trebuie verificate separat.

## 4. Podea, dedesubt și elevator

- Podeaua mare existentă este `Podea șasiu`: X −9,65 … 9,65, Y 3,4 … 5, Z −25 … 25. **Nu o modifica** pentru a umple goluri laterale fără să ți se ceară.
- Pentru continuitate s-au adăugat trei bucăți pe fiecare parte, aceeași grosime și înălțime ca podeaua mare: Y 3,4 … 5, |X| 9,64 … 12,85; pe Z: spate −25 … −23,05, centru −10,95 … +10,95, față +23,05 … +25. Capetele din față și spate se aliniază cu Z=±25 ale podelei centrale. Între ele rămân decupaje pentru roți.
- Utilizatorul a cerut explicit continuarea podelei ca bucăți întrerupte, **nu un scut mare suplimentar**. O variantă cu scut peste îmbinări a fost respinsă și eliminată.
- Podeaua habitaclului: X ±10,05, Y 5 … 6, Z −13,5 … 9; aripile laterale ale podelei habitaclului merg până la |X|=12,7 numai pe Z −11,35 … 9. Podeaua zonei pedalelor: X ±12,7, Y 5 … 6, Z 8,95 … 11,35; peretele frontal închide sub bord.
- Inspectează de jos și din unghiuri oblice ca pe elevator: caută fante în linie și fețe coplanare care pâlpâie. Nu susține că nu există niciun gol doar dintr-o singură captură. Verifică din nou după conversie, pe elevator în joc.

## 5. Spațiul interior și locurile modelate

Pernele, spătarele, tetierele, consolele și ușile trebuie lucrate împreună, nu doar mărite pe o singură axă. Utilizatorul a insistat în special pe **lungimea șezutului în direcția față–spate**, pe loc pentru picioare și pe un interior îngrijit. Următoarele sunt coordonatele vizuale actuale, nu poziții Java:

| Piesă | X | Y | Z |
|---|---|---|---|
| Perne față, două | −10 … −2 și +2 … +10 | 5,8 … 7,9 | +0,4 … +5,6 (adâncime 5,2) |
| Spătare față | aceleași intervale X | 7,4 … 14 | −0,2 … +1,15 |
| Pernă spate mijloc | −4,08 … +4,08 | 5,8 … 7,9 | −11,49 … −5,29 (adâncime 6,2) |
| Perne spate laterale | −12,28 … −4,12 și +4,12 … +12,28 | 5,8 … 7,9 | −11 … −5,29; extensii mai înguste spre Z −11,49, până la |X|=10 |
| Spătare spate | trei poziții; cele laterale se retrag la |X|≤10 în dreptul prelungirii spre spate | 7,4 … 14 | între −11,49 și −10,38, cu retragere pentru pasaj |
| Bord | −12 … +12 | 9 … 12,9 | +8,2 … +9 |
| Consolă centrală | −1,12 … +1,12 | 6 … 8,05 | 0 … +11,35, sub bord până la peretele din față |

Centrele celor trei perne spate sunt X −8,2, 0, +8,2: la 1/16 ar fi aproximativ 0,5125 blocuri între centre (aproximativ 0,584 la scara provizorie 1,14/16 din preview), înainte de conversia finală. Bancheta este vizual lată, aproape dintr-o laterală în alta; nu confunda asta cu spațiul real pentru trei jucători. Între capătul din față al pernei spate (Z −5,29) și începutul pernei față (Z +0,4) sunt aproximativ 5,69 unități pe Z; spațiul pentru picioare este influențat și de spătare/consolă.

În spatele banchetei există o închidere neagră X ±10, Y 6 … 13,42, Z −12,2 … −11,5, cu poliță sus. Scopul este mascarea golului și a cuburilor roșii, fără bej vizibil din pasaj. Scaunele din spate sunt duse cât permite pasajul, cu porțiunea din spate retrasă, nu peste trepte. Bordul a fost mutat mai în față; volanul și coloana au fost scoase din model, urmând să fie adăugate separat în joc. Spătarele față au fost înălțate în raport cu referința provizorie a poliției; verifică intersecțiile și poziția pasagerilor în joc.

## 6. Uși, montanți, plafon și geamuri

- Fără geamuri; ramele și montanții rămân vizibili. Plafonul NU mai este drept: este o coajă arcuită (`E90 plafon arcuit`, mesh roșu, dublu-curbată cu `YN=22.27, CROWN=0.74, THICK=0.55, LO=0.85, ZC=-3.0`; fața superioară `shell_y(x,z)=22.27+0.74·(1−(x/13.2)²)−0.85·((z+3)/8.5)²`). Sub ea este lipită la 0,02 unități o singură căptușeală de plafon neagră (`E90 nou căptușeală plafon`, mesh `trim`, grosime 0,12, aceeași grilă Xs×Zs), care acoperă toată suprafața interioară — nu mai există lineri separate pe lângă rame/plafon.
- Vârfurile barelor/montanților se îngroapă în zona plafonului, astfel încât fiecare dispare în partea neagră/roșie, nu iese prin roșu: montant A și montant C au Y al vârfului **21,3** (capetele îngropate în coajă/căptușeală), `Montant central` are Y până la **22,15**, `stâlp posterior` până la **21,15**. Nu tăia capetele sub shell_top (golul rămas arată roșu între bară și căptușeală — respins vizual) și nici nu le lăsa să depășească coaja roșie.
- Bara din spate este păstrată; nu muta partea înclinată dincolo de banchetă fără cerere.
- Montanții centrali sunt simetrici: |X| 12,45 … 13,2, Z −0,975 … −0,325, Y 5,95 … 22,15. Centrul pe Z este −0,65, aliniat cu linia de separare a ușilor și imediat în spatele spătarului față. Se prelungesc până la podea.
- Panourile interioare ale ușilor acoperă aproape toată suprafața roșie: |X| 12,60 … 12,79, Y 6 … 13,8. Pe Z: față −0,32 … 9; spate −11 … −0,98. Rămâne spațiu pentru montant; panoul spate nu trece în zona pasajului. Inserțiile, cotierele și mânerele sunt pe fața spre interior; păstrează simetria și verifică să nu pătrundă prin aripi sau roți.
- Oglinzile laterale au carcase teșite scurtate pe lungime, montate la baza montanților parbrizului, ramă închisă și suprafață reflectorizantă; oglinda interioară este agățată de rama superioară a parbrizului. Consola ajunge la bord; cotiera rămâne între scaunele față, fără să treacă în spatele spătarelor și fără să acopere schimbătorul.
- Dacă utilizatorul cere repoziționarea detaliilor existente, nu le redesena inutil. Ajustările de dimensiune de mai sus au fost cerute explicit ulterior, pentru a ascunde roșul de pe interiorul ușilor.

## 7. Aspect, surse și decizii de design

- Sedan roșu inspirat de E90, nu break; folosește fotografii reale pentru proporții, dar adaptează detaliile la Minecraft și verifică din toate unghiurile. Exemplu de referință pentru interior: <https://www.dailyrevs.com/cars/2006-bmw-330i-e90>.
- Fața are două grile și câte două lumini deschise pe fundal întunecat, pe fiecare parte. Varianta cu faruri gri și lentile întunecate a fost respinsă. Nu considera că mai multe straturi decorative rezolvă automat o formă care nu place.
- Spatele a fost reconstruit cu stopuri, portbagaj și bară, fără emblema adăugată anterior. Piesele laterale ale stopurilor care depășeau caroseria au fost scoase. Numerele față și spate folosesc textura existentă `exports/dacia-logan-editor/assets/daciapolice/textures/item/logan_plate.png`, încorporată în model; este o textură pixelată existentă, nu un număr real lizibil inventat.
- Păstrează o versiune de lucru înainte de modificări majore și arată rezultatul din față, spate, lateral, de sus, interior și dedesubt. Dacă o parte e respinsă, refă forma cerută, nu schimba aleator restul.

## 8. Reproducere, preview și verificări

Din rădăcina repository-ului:

```sh
python3 vehicle-plugin-horizon/next-vehicle/city-studio/build_bmw_e90.py
python3 -m unittest discover -s vehicle-plugin-horizon/next-vehicle/city-studio -v
```

Generatorul citește textura plăcuței din `exports/dacia-logan-editor/.../logan_plate.png` și suprascrie modelul generat. Testele verifică, între altele, simetria, axele și unele intersecții, treptele, dimensiunile podelei, scaunele vizuale și luminile; **nu e un test complet de geometrie, estetică sau joc**. La ultima actualizare: **75 teste trec** (`unittest discover -p 'test_*.py'`). `test_bmw_e90.py:286` verifică vârful montantului central față de căptușeala plafonului (`≥21,7`), nu față de lineri care nu mai există.

Preview: `city-studio/server.cjs`, cu `three` instalat în `../vizualizator-glb/node_modules`. Rulează pe `0.0.0.0`; portul se alege cu `PORT`. Există un singur preview de lucru, iar modelul se actualizează prin SSE fără resetarea camerei. Preview-ul grupează temporar geometria pe materiale, aplică ajustarea provizorie de proporții descrisă la secțiunea 2 și randează doar la schimbări; nu modifică sursa Blockbench. Butonul de ascuns plafonul ascunde și grupul ramelor/montanților; nu interpreta acea vedere drept model fără montanți.

`tools/check_vehicle_model.py` și ghidul precedent sunt auxiliare: checkerul **ignoră mesh-urile**, deci nu validează complet acest model (roțile sunt mesh). Reperele Java cer o origine și scară explicit stabilite; nu copia automat coordonatele altui vehicul. Ghidul mai vechi folosește convenții și exemple diferite și nu înlocuiește acest caiet pentru E90.

## 9. Pași obligatorii pentru următoarea mașină

1. Alege cu utilizatorul modelul și fotografiile; stabilește proporțiile și o limită de lățime, cu comparații la vehiculele existente în aceeași scară.
2. Planifică roțile și pasajele înainte de podea și scaune; păstrează spațiul de viraj și testele de coliziune. Așază piesele separat și păstrează conturul acceptat.
3. Construiește caroseria, plafonul și ramele, apoi interiorul cu locurile cerute. Testează dimensiunile șezuturilor, spațiul dintre rânduri, ușile și închiderea din spate.
4. Arată un singur preview actualizat automat; verifică inclusiv pe dedesubt și întreabă înainte de a considera forma finală.
5. Numai după acceptarea modelului, proiectează conversia în piese compatibile, texturi și rig, scara reală și `Seat(...)` / roțile; apoi testează în Minecraft: pasageri, virare, goluri, elevator și FPS. Nu presupune că verificatorul sau preview-ul dovedește aceste lucruri.
6. Nu modifica vehicule existente necerute și nu reporni serverul automat: utilizatorul face restartul.


## 10. Starea la 2026-12-11 (reconstrucția plafonului)

- `bmw_e90_caroserie_noua.py` este sursa unică; `build_bmw_e90.py` rulează generatorul și suprascrie `.bbmodel`-ul. **Nu edita manual `.bbmodel`.**
- Elementele curente: **474** (344 cuburi + 130 mesh-uri). Sursa de referință pentru pipeline (`build_e90_candidate.py`) dă **154 mesh parts** și 3 cube parts; compilatorul de cuburi compilează/omite **130 mesh-uri**; `source_faces=1132`; optimizatorul de roți pornește de la 182 părți și rămâne cu 154. Candidatul rămâne **INCOMPLETE – NOT INSTALLABLE**, intenționat.
- Bucla de regenerare (din `next-vehicle/city-studio`): `python build_bmw_e90.py` → `build_e90_candidate.py <out-dir>` → `generate_groups.py` în `integrare-candidat/` și în `vehicle-plugin-horizon/paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/render/E90CandidateGroups.java` → `python -m unittest discover -s . -p 'test_*.py'`. Captura din rădăcina repo: `LD_LIBRARY_PATH=<chrome-libs> node .cache/galerie-test/final-e90.cjs`; caută `CITY_READY` în consolă.
- Important pentru teste: cifrele exacte (mesh parts, cuburi compilate/omise, source_faces, părți roți) se iau din `discover` după o schimbare structurală; nu le ghici — fă un bump semantic pe aserțiuni.
- A fost ștearsă duplicat-ul de bare de pe montantul A (lineri interioare negre + 4 mesh-uri `E90 nou căptușeală montant A …`): au rămas doar montanții A proprii.
- Barele/plafonul: prima încercare (vârfuri tăiate sub coajă) a lăsat gol roșu la îmbinări și a fost respinsă; soluția acceptată structural este căptușeala unică de plafon + vârfuri îngropate (vezi secțiunea 6).
- După raportul „barele intră prin plafon, din față” s-a constatat că marginea frontală a plafonului avea o fantă de 0,02 între coajă și căptușeală, care la distanța de preview se desface în „dinți” subpixeli de-a lungul muchiei roșii. Căptușeala este acum **îngropată 0,06 în coajă** (`HLg=-.06` în `bmw_e90_caroserie_noua.py`), fără fantă deloc; marginea rămâne un negru continuu sub roșu. Verificat prin capturi apropiate ale muchiei frontale: „dinții” au dispărut. Auditul triunghiular exact: vârfurile tuturor pieselor de la plafon sunt sub coaja roșie (cleranțe ≥ +0,05).
- **Confirmarea vizuală finală a utilizatorului încă lipsește**; tab-ul din browser poate ține o versiune veche — reîmprospătare cu Ctrl+Shift+R. Dacă mai vede ceva, cere captură de ecran cu unghiul exact.
- ~~Benzile de ramă de deasupra parbrizului și lunetei~~ **ȘTERSE** (utilizatorul: „încă asunt alea din spate și față curbate și urate” — 2026-12-11, a doua corecție): `E90 nou ramă parbriz sus` și `E90 nou ramă lunetă sus` (mesh-urile `trim` arcuite) au fost scoase complet din `bmw_e90_caroserie_noua.py`; oglinda interioară rămâne (nu e nici curbată, nici „față/spate”; suportul ei rămâne îngropat în căptușeala de plafon). Vezi mai jos fluxul istoric: (`E90 nou ramă parbriz sus` / `E90 nou ramă lunetă sus`, mesh-uri `trim` arcuite după coajă, para principiu `y_bot(x)=shell_y−(pow2·(x/13.1)²+depth0)`, mai adânci la colțuri, aproape plate în centru; prima variantă 1.7/.35/.55 era prea grea și a fost subțiată la 1.15/.30/.45). Ele maschează vârfurile montanților spre laturi din unghiurile joase; parbrizul rămâne deschis (fără geam, conform cererii).
- Suportul oglinzii interioare a fost prelungit până în banda de deasupra parbrizului (top 22.35) — nu mai atârnă deasupra plafonului; oglinda rămâne vizibilă în centru.
- Benzile de ramă au fost apoi **îngropate complet în coajă** (`y_top = shell_y(z_cel mai jos) − 0.02`): marginile întunecate care ieșeau peste plafon la vedere din lateral au dispărut.
- După raportul cu captura image-99.png (două bare verticale negre în deschiderea parbrizului, una groasă central-stânga, una mai subțire spre dreapta/spate): montanții au fost **șterși greșit** (`Montant central` + `E90 nou stâlp posterior`, ambele părți) — utilizatorul a corectat imediat: „ai facut pe dos in loc sa le reparo le ai sters pe cele care trtebuiau reparate”. Barele **au fost restaurate integral** (476 elemente, 75/75 teste), cu testele refăcute (`test_center_pillars_align_to_door_seams` restaurat semantic: stâlpul central încaleca rostul `E90 nou rost ușă … 1` la z=-1.35). La cererea „doar fa masina buna la loc!”, vârfurile barelor au fost tăiate ca să nu mai intre în plafon: `Montant central` top 22.15→**21.6**, `E90 nou stâlp posterior` top 21.15→**20.95** (ambele terminate exact la fața neagră a căptușelii, sub pragul interior al coajei — calculat din `shell_y`: montant central slab underside min 21.675 / headliner underside min 21.615; stâlp posterior 21.019 / 20.959). Benzile de ramă și oglinda rămân neatinse (utilizatorul: „nu alea stergele”).
- Oglinda de la șofer era „în capotă”: ansamblul oglinzi (velă + carcasă + sticlă, ambele părți) a fost ridicat cu **+0.28** (velă 13.82→14.10, carcasă 14.12/14.3→14.40/14.58, sticlă 14.28→14.56), montat pe nivelul liniei geamului (ramă bază geam 13.82–14.12), deasupra muchiei spate a capotei (~13.94–13.98 la acel x/z) — verificat numeric și în capturi (oglinda-dupa2 vs oglinda-inainte).
- Oglinda interioară încă „în plafon”: suportul oglinzii (`E90 nou suport oglindă interioară`) avea topul 22.35, DEASUPRA coajei (shell_top z≈4.8–5.1 ≈ 22.25–22.30) — vârful ieșea prin plafonul roșu pe linie din față. Tăiat la **21.62** (sub fața căptușelii, 21.64–21.69); sticla oglinzii rămâne 21.12–21.55, vizibilă sub căptușeală. Verificat în capturi (oglinda-int-dupa: muchia roșie/neagră continuă, oglinda atârnă dedesubt).
- Starea curentă (2026-12-11, după verificarea totală): **474 elemente** (barele restaurate cu vârfuri tăiate flush), 75/75 teste; pipeline candidate (154 mesh parts, 3 cuburi, source_faces 1132, cuburi meshes 130/omise 130, roți 182→154). `CITY_READY {"elements":474}`.
- PR #1 este deschis pe branch-ul `arena/fb5f91ff-horizonmods`; nu există cerere de commit/push, deci lucrul rămâne în working tree până când utilizatorul cere explicit.
