# Változásnapló – Passermark

**English:** [CHANGELOG.md](CHANGELOG.md) · [Deutsch](CHANGELOG.de.md) · **Magyar** · [Français](CHANGELOG.fr.md) · [Español](CHANGELOG.es.md)

> Ez a változásnapló a **1.10.0-tól kezdve** tartalmazza magyarul. A teljes változástörténet:
> [CHANGELOG.md](CHANGELOG.md) (angolul) vagy [CHANGELOG.de.md](CHANGELOG.de.md) (németül).

## 1.21.7

- Visszaállítás a nyomtatási párbeszédben: sárga mező visszaállító szimbólummal áll közvetlenül a lépés-és-ismétlés fül alatt. Mindent visszaállít, a lépés-és-ismétlést is a 2. lépéssel együtt; csak a nyomtató marad. A Windowsos nyomtatási módszer is megmarad - nyomtatónként tárolódik, nem az egyes munkához tartozik.
- Terv- és plakát ablak: a korábbi „Standard" gomb most sárga, neve „Visszaállítás alapértékre"; az egyes tervek eltéréseit is eldobja; nyomtató, fájlok és mennyiségek maradnak.
- PostScript-jelzés Windows alatt: ha a „PostScript" van kiválasztva, a nyomtatási párbeszéd a háttérben egyszer lekérdezi az illesztőt. Ha az illesztő nem tud PostScriptet, a „Nyomtatási módszer" alatt jelzés áll, hogy raszterként kerül elküldésre; a nagy munkákra szóló figyelmeztetés ilyen nyomtatónál már nem kínál „küldés PostScripttel" lehetőséget.
- Több mérési pont a druck-vorschau.log-ban: a küldés részenként kerül rögzítésre - előkészítés, kitevés, mentés, szín, illesztő; a íváttekintés méri a teljes időt a kattintástól az ablakig, és azt, mennyi ideig tart az ablak felépítése az előnézeti képekkel; továbbá mérve: oldalformátumok, lépés-és-ismétlés, és a nyomtatóváltás.
- Javítva: a „Kalibrálás …" a terv- és plakát ablakban mindig szürkített volt - a gomb dokumentumablakot keresett szülőként, ami a tervablaknak nincs. Most egy nyitott dokumentumablakot vesz; ha nincs ismert anyag, a kalibrációs ablakot csak a nyomtatóval nyitja meg.
- A nyomtatási párbeszéd minden nyomtatásnál mutatja, alkalmazásra kerül-e a nyomtatási feltétel kalibrációja - „Ebben a nyomtatásban alkalmazva …" illetve „NINCS alkalmazva" az indokkal. A bővítmény naplója a nyomtatás után core-calibration bejegyzést ír a feltétellel és annak hatásával.
- Az „Automatikus" tekercsválasztásnál a kalibrációs doboz is mutat most valamit: ha minden tekercs ugyanazt az anyagot hordozza, annak kalibrációja áll ott; egyébként tanács. Anyag nélküli tekercs nem kap kalibrációt, és a doboz ezt is kiírja.
- Küldés megszakítása Windows alatt: amíg a Passermark a Windows-illesztőn át küld, egy folyamatjelző ablak Megszakítás gombbal marad nyitva, a terv- és plakát nyomtatásban is. Megszakításnál semmi nem kerül a Windows-várakozási sorába, a naplóban cancelled true áll.

## 1.21.6

- Teszttáblák: az ArgyllCMS készíti most a tesztcsíkokat, a választott mérőeszközhöz illően, például i1Pro, i1Pro3+ vagy ColorMunki. Gyors kb. 250 mező, teljes kb. 950, szürkeárnyalat 50 vagy 100. Papír A4, A3, Letter vagy saját tekercsméret szézség szor hossz; tartalom szürkéklinis, a három csatorna lefutásai és vörös, zöld, kék, valamint egyenletesen elosztott kevert színek, amelyeket az ArgyllCMS kiegészít. Az ablak megmutatja, hány csík jut oldalra.
- Mérés: „Csíkok mérése ..." terminálablakot nyit; az ArgyllCMS csíkról csíkra vezet, és jelzi a rosszul mért sort; utána az eredmény magától bekerül az ablakba. Csíkmód nélküli eszközökhöz van „mezőről mezőre". Egy megszakított mérés folytatható.
- A teszttábla a nyomtatási feltételhez tartozik: azzal együtt tárolódik, tehát mindenki ugyanazt a táblát méri; „új létrehozása” visszakérdez, majd törli a referenciát és a korrekciót.
- Nyomtatás: a nyomtatási párbeszéd a teszttáblánál rögzítetten eredeti méretre áll; a tervnyomtatáson át külön bejegyzés van. Javítva: a tervnyomtatáson át a tábla megkapta volna a korrekciót; ez most már meg van akadályozva.
- Javítva: a nyomtatási párbeszéd duplex-előnézete mindig a előlap formátumában rajzolta a hátlapot; a vegyes formátumok összenyomva álltak. A hátlap most saját formátumot kap, elő- és hátlap ugyanazon a mértéken egymás mellett vagy egymás alatt áll, és a nyomtatható terület laponként külön rajzolódik.
- Nyomtatási módszer nyomtatónként Windows alatt: a nyomtatási párbeszédben a nyomtató alatt áll az új „Nyomtatási módszer" sor; választható: a beállítások értéke, automatikus raszter, raszter JPEG-gel, PostScript, vektoros. Minden nyomtató megjegyzi a saját módszerét; a többihez továbbra is a Fájl → Beállítások értéke érvényes. Közvetlen nyomtatású nyomtató esetén a sor szürkített, mert a PDF ilyenkor illesztő nélkül megy az eszközhöz. A választás mindenhol érvényes, ahol a Passermark a Windows-illesztőn át nyomtat, a terv- és plakát nyomtatásban is.
- Figyelmeztetés nagy munkáknál: ha több mint kb. 1,5 GB raszteradat menne az illesztőhöz, a Passermark küldés előtt visszakérdez; ekkor PostScripttel küldhető (az adott nyomtatóhoz megjegyezve), raszterezés mégis, vagy megszakítás.
- Javítva: az „Igazítás" sor a nyomtatási párbeszéd villogására vezetett: szűk ablaknál a mezői oldalról oldalra és alá-fölé váltottak, és a párbeszéd körbe-körbe újraépítette az elrendezést - minden váltáskor újrarajzolódott az ablak és újraszámítódott az előnézet, nagy fájloknál egészen a „nem válaszol"-ig. A sor most rögzített minimális szélességet tart, a tanács szövege egyszerűen törik, a tárolási útvonal buboréksúgéban jelenik meg; ugyanígy a terv- és plakát nyomtatásban is. Az előnézet ráadásul csak akkor számít újra, ha valóban változik valami.
- Javítva: a nyomtatási párbeszéd kalibrációs ablaka modális párbeszédként a főablakhoz ragadt; GNOME-szerű ablakkezelők alatt ezért a főablak képernyőjének sarkába került, és mozgatáskor magával húzta a főablakot. Most ahhoz az ablakhoz tartozik, amelyből megnyitod, fölötte középen jelenik meg ugyanazon a képernyőn, önállóan mozgatható, és az adott ablakkal együtt záródik. Soha nem nő nagyobbra a képernyőnél; ha kevés a hely, a tartalom görgethető. A „Kalibrálva ekkor: …" sor a nyomtatási párbeszédben frissül, mihelyst mentesz a kalibrációs ablakban vagy bezárod.
- Anyag az eszköztől a kalibrációs ablakban: amint nyomtatót választasz, az ablak a háttérben lekérdezi, mi van betöltve; a „Leolvasás az eszközről" gomb újra lekérdezi. A plotterek tekercsei mediumukkal együtt szerepelnek az anyaglistában, a bővítményen át, egyébként IPP-n vagy SNMP-n; plottereknél az első tekercs előre van választva. RIP-pel rendelkező eszközök, mint a Fiery vagy a PRISMAsync, IPP-n jelentik, mi van a tálcákban - ez a lista alatt áll, az okkal, ha az eszköz nem jelent semmit. Az illesztő papírfajtái is a listában vannak, „Illesztő - …" alakban. A hozzárendelés a te választásod marad: a tervnyomtatás a tekercs anyagához rendeli a kalibrációt, a normál nyomtatási párbeszéd az illesztő papírfajtájához, és a tálca elnevezése nem mindig illeszkedik az illesztőbeli névhez.
- ArgyllCMS-mappa: a „3 · Mérés" alatt áll, honnan jön az ArgyllCMS, mellette az „ArgyllCMS-mappa ..." gomb. Ha a Passermark létrehozáskor vagy mérésnél nem találja, az üzenet azonnal „Mappa kiválasztása ..." lehetőséget kínál; választható a mappa maga vagy a benne lévő bin mappa, és a Passermark megjegyzi a választást. Ugyanez érvényes a papírmerésre.

## 1.21.5

- Nyomtatási feltételek: nyomtató + anyag + szín vagy szürkeárnyalat. Minden feltételhez a Passermark létrehoz egy fájlt, adminjog nélkül. Keresési sorrend: az adminisztrációból megadott mappában, új „Kalibrációk:" mező, például hálózati megosztás; a közös nyomtatási mappában a kalibrierung alatt; egyébként a felhasználónál, „csak neked elmentve" tanáccsal.
- „Igazítás" a nyomtatási párbeszédben és a terv-/plakát ablakban: fényerő, kontraszt, hőmérséklet erre az egy nyomtatásra; utána minden újra 0-ra áll.
- „Mentés erre az anyagra" az igazításból a nyomtatási feltétel finomkorrekciója lesz; ettől kezdve erre az anyagra történő minden nyomtatásnál érvényes, mindenki számára.
- Csak ott hat, ahol a Passermark maga raszterez: bővítmények nyomtatási útjai és a Windows raszteres módban. A többi úton a mező szürkített, alatta az okkal.
- A bővítmények átadhatják kalibrációjukat: calibrate-tal regisztrálni az api.add_route-nál, és az 1.21.5-ös verziót kérni az addon.json-ban; a mag az első anyagonkénti nyomtatásnál átveszi a tárolt értékeket; a bővítmény saját görbéje és beállítástáblája feleslegessé válik.
- A meglévő közös nyomtatási mappák tovább működnek; a közös mappa beállítását még egyszer lefuttatni, hogy a kalibrierung mappa létrejöjjön.

## 1.21.4

- Módosításnapló az eredmény-PDF-ben: a Passermark minden módosítása bejegyzésre kerül a PDF-be - színszabályok, levágás, CMYK, javítások, RGB megtartása, raszterezés, CutContour, kitevés és az összes többi eszköz, a programban, a parancssorban és a folyamatokban. Egy bejegyzés megmondja, mi történt, mikor és melyik verzióval; a beállítások közül csak az alaptól eltérők szerepelnek.
- A szabványos XMP-előzményekben tárolva: az Acrobat és más programok is megjelenítik, az InDesignból és más programokból származó bejegyzések megmaradnak. Megjelenítés a Tulajdonságok új „Módosítások" fülén és az inspectnél.
- Ha a fájl változatlan marad, nincs bejegyzés. A titkosított PDF-eket és a sérült XMP-jű PDF-eket békén hagyja; egy munka sosem hiúsul meg a napló miatt. Még nincs benne: a közvetlen ablakbeli szerkesztések - szöveg és objektumok, oldalak forgatása vagy törlése; ezek nem mennek munkákon át.
- Az oldalsáv külön ablakként kiemelhető: emlékszik a helyére újraindítás után is; ha a monitor ki van húzva, a főablak mellé kerül vissza. Saját ikonok a kiemeléshez és a rögzítéshez, a meglévők stílusában készítve.

## 1.21.3

- Szettek a bővítmények nyomtatási útjaihoz: egy út regisztrálhat szettekre az api.add_route-tal; a Passermark ekkor szettenként egyszer hívja, és a job.parts a nyomtatás minden tervét tartalmazza a PDF-jével, tekercsével, fektetésével, mennyiségével és címével. A job.copies a szettek számát adja meg, a job.collate, hogy szettenként rendezve történik-e; a másolatokat az eszköz készíti, ahogy a nyomtató-illesztőnél. Ha egy terv kétszer szerepel egy szettben, az oldala kétszer van abban a PDF-ben. A regisztráció nélküli utak továbbra is ívenként futnak, számukra semmi nem változik.
- Szürkeárnyalat a bővítmények nyomtatási útjaihoz: a szürke beállítással a Passermark szürke nyomtatásnál előre tiszta szürkébe alakít minden PDF-et, ahogy 1.21.2 óta LPR-nél, és ennek megfelelően jelöli a munkát; ha az átalakítás sikertelen, semmi nem megy ki. A beállítás nélkül minden úgy marad, mint eddig - a saját szürkéjüket maguk előállító utaknak nem kell hozzá Ghostscript.
- Kompatibilitás: az api.add_route mostantól ismeretlen beállításokat figyelmen kívül hagy; a későbbi bővítések így nem törnek meg meglévő bővítményeket. Aki az új beállításokat használja, kérje az 1.21.3-as verziót az addon.json-ban.

## 1.21.2

- Javítva: a szürkeárnyalatos nyomtatás az LPR és a 9100-es port közvetlen nyomtatási útjain az 1.20.3 óta nem hatott - a munka színben ment ki. Ezek az utak nem kérhetnek szürkeárnyalatot az eszköztől, csak az IPP tudja; az 1.20.2-ig a Passermark ezért előbb szürkébe raszterezett, és ez a lépés a terv és plakát átalakításával elveszett. Most a PDF küldés előtt tiszta szürkébe alakul; a vonalak és a szöveg vektorok maradnak, a tervek élesek maradnak.
- Ha az átalakítás nem elérhető, például Ghostscript nélkül, a munka üzenettel megszakad; soha nem megy ki színben.
- A színes nyomtatás ezeken az utakon változatlan; a Windows-illesztővel, IPP-vel és egy bővítmény nyomtatási útján a szürke már működött.
- A druck-direkt.log naplóban szürke munkáknál gray_pdf: true áll, és a bájtszám eltér a színes nyomástól - így ellenőrizhető azonnal az eszköznél, hogy hatott-e.
- «A végleges formátumra» formáknál a túltöltés most ott is túlér a vágóvonalon - vektorosan, tükrözve vagy nyújtva a végleges formátumon túl folytatva, mint a létrehozott levágásnál; az új „Túltöltés típusa” beállítás választ. A tükrözött a szél tartalmát fordítva hozza a túltöltésbe, a nyújtott széthúzza - szövegnél a szélen a nyújtott a helyes választás.
- A túltöltés mindig legalább a beállított értékkel túlér a vágóvonalon, és együtt nő a formával, ha az túlnyúlik a végleges formátumon; a fájlban lévő valódi levágás élvez elsőbbséget; rögzített túltöltési színnel egyenletes, ebben a színben lévő szegély keletkezik; az előnézet mutatja a túltöltést.
- Javítva: «a végleges formátumra» formáknál hiányzott a túltöltés, és a meglévő levágást még le is vágták. A motívum körül és a kontúr körül a túltöltés továbbra is a szomszédos képpontokból készül - ott a motívum legtöbbször fehér alapon ül, és a tükrözés csak fehéret húzna kifelé; ezért az új beállítás csak «a végleges formátumra» érhető el.

## 1.21.1

- Egy út a tekercsekhez: a tekercsek újraolvasása a terv és plakát ablakban, a tekercsek lekérdezése és a nyomtatás most ugyanazon a függvényen megy át, amely először a bővítményt kérdezi, majd mint korábban magát az eszközt. A tervablak és a nyomtatás ugyanazokat a tekercseket mutatja, a bővítménytől kapott összes adattal, például a négyzetméter-súlyjal; a tekercsek újraolvasása után a tekercsnél „az eszköztől (bővítmény)” áll, és a papírok azonnal a kalibrációban vannak.
- Javítva: a 1.21.0-ban a tekercsek újraolvasására és lekérdezésére szolgáló gombok megkerülték a bővítményt, és nélküle olvasták a tekercseket; a nyomtatás már megkérdezte a bővítményt.
- Javítva: a bővítmények beállításablaka túl keskeny volt, a tartalom most teljesen látszik.
- Új teszt, amely a gombokon át vezető utat vizsgálja.

## 1.21.0

- Bővítmények: egy-egy eszközre szabott megoldások, például saját nyomtatási út, tekercsek közvetlenül az eszköztől vagy papíronkénti kalibráció; nem részei a telepítésnek, csak ott települnek, ahol szükség van rájuk. Új "Bővítmények" fül jobbra a "Plakát" után, a terv és plakát menüből és az eszközök panelből is elérhető.
- Telepítés egy kattintással: az elérhető bővítmények a Passermark GitHub-tárházából jönnek, minden fájl az ellenőrzőösszegével kerül ellenőrzésre, token vagy fiók nem kell. A frissítések a program frissítéskeresésével együtt néződnek, új verziónként egyszer rákérdezve, kérésre bővítményenként automatikusan frissülnek; a beállítások megmaradnak.
- További források a Bővítmények -> "Források ..." alatt: más szállítók GitHub-tárházai, figyelmeztetéssel, hogy a bővítmények programkódot tartalmaznak; minden bővítmény csak abból a forrásból frissül, amelyből származik. Telepítés fájlból: bármilyen ZIP bővítménymappával és addon.jsonnal, egy ZIP-ben több bővítmény is; ha nincs mellette ellenőrzőösszeg-fájl, először egy figyelmeztetés jön.
- Az eltávolítás teljes: fájlok, beállítások, nyomtatási út választása és napló; a beállítások kérésre megőrizhetők. Bővítményenként van be/ki, beállítások és saját napló (addon-<id>.log); a hibás bővítmény a munkamenetre kikapcsol, a Passermark tovább fut.
- Terv és plakát: ha a választott nyomtatóhoz van bővítmény telepítve, az ablak jelvényt mutat a nyomtató mellett; ott választod a nyomtatási utat (a bővítményét vagy "ahogy beállítottad") és nyitod meg a bővítmény beállításait. Egy bővítmény adhatja az eszköz tekercseit és alapértékeket, például fektetést; a saját alapérteléked élvez elsőbbséget. Bővítmény nélkül minden úgy viselkedik, mint az 1.20.3-ban.
- Közvetlen nyomtatás: ha az eszköz elutasítja a tekercset, a papírtípust vagy a szürkeárnyalatos módot, a Passermark üzenettel megszakít; korábban a feladat így is elment, és elakadt az eszközön vagy színesen jött ki.
- Eszközök: új "terv és plakát" csoport a "nyomtatók tekercsei" és a "bővítmények" tétellel.
- Adminisztráció: új konfigurációs kulcs addons; enabled teljesen kikapcsolja a bővítményeket, online csak a GitHub-lekérdezést, user_sources szabja meg, hogy a felhasználók adhatnak-e meg saját forrást, sources minden felhasználónak előír forrásokat; az összes felhasználó bővítményei az adminisztrációs mappába, az addons/ alá tartoznak.
- Kisebb: az RGB-eszköz angolul mindenhol egységesen "Tidy up RGB".
- Fejlesztőknek: docs/addons.md (felépítés, addon.json, API 1 csatoló), docs/addon.schema.json (JSON-séma a szerkesztőknek), tools/build_addon.py (bővítmény ZIP-ként .sha256-tel) és tools/run_tests.sh (a bővítmények tesztjein is végigmegy); a telepítő és az AppImage mostantól a szabványos modulokat is tartalmazza, amelyeket a bővítmények használhatnak.
## 1.20.3

- Hiba bejelentése: a "Súgó" melletti bogár ikonon érhető el; névtelenül (naplók tisztítva, szerkeszthető előnézet) az issue.passwright.eu címre vagy az előre kitöltött GitHub-űrlapon; az adminisztrációban kikapcsolható.
- RGB a RIP-ekhez: új ellenőrzési pontok profiltalan RGB-re, szürke vagy fekete RGB-ként és gyanús profilokra; az "RGB gondozása" a "mindent javít" része, és most már eszközként is, új dokumentumot hozva létre.
- Eszköz "raszterezés ...": 150, 300 vagy 600 dpi, csak szürkeárnyalat és éles élek választható; új dokumentumot hoz létre, amely nyomtatás előtt megnézhető; parancssorból is.
- Nyomtatási út közvetlenül az eszközre (IPP, LPR vagy 9100-es port) csak különleges esetként a "nyomtatási út ..." gomb mögött.
- Gyorsabb ellenőrzés CAD-terveknél: a rétegek ellenőrzése csak a szükséges parancsokat olvassa.
- Javítva Windowson: a telepített adminisztrációban a mentés nem szakad meg többé, és a "hibanaplók kikapcsolva" kapcsoló most a druck-windows.log-ra is érvényes.
- Terv és plakát: változatlan, ahogy az 1.20.2-ben volt.
## 1.20.2

- Ellenőrzési profilok: az ellenőrzés profil szerint fut; a profil megadja, hogy egy-egy ellenőrzési pont hibaként, figyelmeztetésként, megjegyzésként vagy sehogy jelenik-e meg, határértékekkel (felbontás, legkisebb betű, vonalvastagság, levágás, festékfedés, PDF/X-verzió ...). Beépítve: standard, ofszet (a PDF/X-4 mintájára), GWG laposofszet (GWG2015), digitális nyomtatás, nagy formátum, képernyő; saját profilok a profilszerkesztőben, JSON importtal és exporttal, kiválasztva az ellenőrző panelen vagy a Dokumentum -> ellenőrzési profil menüben. A parancssor és a munkafolyamatok megadás nélkül mindig "standard" profillal ellenőriznek, így az eredmény visszavezethető marad.
- Új ellenőrzési pontok: a határérték feletti festékfedés (a területeket Ghostscript találja meg), túl régi PDF/X-verzió, Courier mint lehetséges helyettesítő betűtípus, saját felbontási határértékek vonalas grafikákhoz.
- Újraépített ellenőrző panel a szűk oldalsávnak: a leletek fajtánként csoportosítva áttekintést adnak, csak a hibás csoportok vannak kibontva; minden lelet oldalszámot, üzenetet és javítási hivatkozást mutat; a nézet legördülő listából választható; egy újabb kattintás a következő helyre ugrik.
- Ellenőrzési jelentés PDF-ben: elöl az összefoglaló, utána az érintett eredeti oldalak keretezett, számozott helyekkel; parancssorból is, inspect --report.
- Mindent javít: egy menetben javítja a rétegeket, a HDR-oldalakat, a betűtípusokat, az átvitteket, a spot színeket -> CMYK, az RGB -> CMYK átalakítást, a túlnyomást és a levágást, majd PDF/X-4-ként jelöli meg a fájlt; minden lépés előre kikapcsolható, utána látszik, mi marad kézi munkára; autofix feladatként is elérhető a munkafolyamatokban és a parancssorban.
- Terv és plakát: a megnyitott dokumentum átadható közvetlenül, akár szerkesztve is, a "Terv és plakát" gombbal vagy a menüből; a lista minden fájlját ellenőrzi, egy "ellenőrzés" oszlop mutatja az eredményt tervenként, hibánál Passermark rákérdez nyomtatás előtt; a színprofil, a szándék és a meghajtó színigazítása egyetlen nyomtatáshoz választható, kipróbálásra, és soha nem kerül mentésre.
- Nyomtatás: új kapcsoló "a meghajtó színigazításának kikapcsolása (csak ez a nyomtatás)", Windowson ICM-en, Linuxon a megfelelő meghajtóbeállításon keresztül; egy tervnyomtatás többé nem változtatja meg a színprofilt a későbbi normál nyomtatásokhoz.
- Javítva: a "betű kisebb, mint ..." most a legkisebb betű oldalát mutatja; ha egy oldalon már be lett jelentve egy túl durva kép, most a további, csak kicsit túl durva képek is jelzésre kerülnek ott.
## 1.20.1

- Oldalsáv kiemelése: a lap bal oldalán lévő gomb az oldalakat, ellenőrzést, színt, kimenet-előnézetet és szerkesztést saját ablakba viszi; a lap maga ezáltal szélesebb lesz. Egy második kattintás vagy az ablak bezárása visszadokkolja a sávot, ugyanazzal a füllel elöl.
- Az ablak mindig az éppen elöl lévő dokumentumot mutatja, és a dokumentumfülekkel együtt vált; az ellenőrzési eredmények, színbeállítások és miniatűrök megmaradnak. A méretet és a helyet a program befejezéséig megjegyzi, a gyorsbillentyűk pedig akkor is működnek, ha az oldalsáv ablaka van fókuszban.
## 1.20.0

- Túlnyomás-ellenőrzés és javítás: az ellenőrzés hibaként jelzi a fehérben túlnyomó objektumokat (nyomtatásban eltűnnek), figyelmeztetéssel a 12 pt-ig terjedő kis kihagyó fekete szövegre (regisztrációs hiba veszélye), mindkettő helymegjelöléssel; a „Túlnyomás javítása" (Ellenőrzés -> átlátszóság) pontosan ezeket a helyeket javítja, Ghostscript nélkül; a színpróba és a pipetta szimulálja a túlnyomást (alapértelmezés szerint bekapcsolva).
- Kimenet-előnézet (Szín -> kimenet-előnézet, Ctrl+Alt+Y): színleválasztások - minden nyomtatási és spot szín be- és kikapcsolható; festékfedés határértékkel - a felette lévő területek piros keretben, a maximumértékkel és az oldal felette lévő hányadosával; az egér alatt színkénti értékek és összegük.
- Színszabályok (Szín -> színszabályok): a kis szövegek és vékony vonalak RGB-, szürke vagy négy színes feketéje 100 % K lesz; a spot színek átnevezhetők, egyesíthetők („HKS 43 K" / „HKS43K") vagy CMYK-ba alakíthatók; a vágókontúrok egy néven egyesülnek (alapértelmezés CutContour), opcionálisan túlnyomással.
- Levágás létrehozása (Oldalak -> levágás létrehozása): a margók tükrözve vagy nyújtva (alapértelmezés 3 mm), minden vektor marad; a TrimBox és a BleedBox ezután helyesen áll, a meglévő levágás megmarad, csak a hiányzó egészül ki.
- Biztonsági távolság az ellenőrzésben: a vágástól 3 mm-nél közelebbi szöveg és logó figyelmeztetés, helymegjelöléssel; a „túl kevés levágás" tanács most a „levágás létrehozására" mutat.
- Levágás a nyomtatási párbeszédben: meglévő levágásnál egy tanács mutatja az oldalakat és a méretet, a „meglévő levágás használata" előre be van jelölve; a hiányzó levágás csak kérésre egészül ki („hiányzó levágás kiegészítése nyomtatáskor", alapértelmezés szerint ki, tükrözés vagy nyújtás); a vágójelek mindig a végformátumon ülnek.
- Parancssor: új feladatok színszabályok és levágás létrehozása, túlnyomás preflight-javításként, valamint a doc_bleed, bleed_fill és bleed_mode nyomtatási beállítások.
- Javítva: az összenyomott ablakok olyan magasak, amennyi a tartalmuknak kell; nincs összeomlás nyomtatáskor („_FitHeight"); a mező feliratai nem tűnnek el szűk ablakokban; a 0 mm-es levágás vágójelekkel és anélkül ugyanúgy viselkedik; a színpróba és a CMYK-előnézet Pillow 10.2-vel is működik (Ubuntu 24.04); a Ctrl+Alt+Y előre hozza a kimenet-előnézetet; két művelet neve belsőleg nem egyezik többé.
## 1.19.9

- Oldalkeretek beállítása (Oldalak menü): megjelenítési terület, levágás, végformátum és objektumkeret a lap szélétől mm-ben, az összes oldalra vagy a kijelölt oldalakra; „Levágás = végformátum + 3 mm“ egy kattintással.
- Keresés és csere (Ctrl+H): az eredeti betűtípusban cserél, figyelmeztetéssel, ha a beágyazott részbetűtípusból hiányzik karakter.
- Előtte/utána összehasonlítás: a mentett fájl a jelenlegi állapot mellett, a változások pirosan jelölve, százalékos értékkel.
- Beágyazott profillal rendelkező CMYK-képek PDF-ként nyílnak meg, a profil output intentként.
- Szűk ablakok: az oldalsávok és a jobb oldali beállító ablakok (nyomtatási párbeszéd, változó adatok, objektumok szétválasztása, CutContour …) szűkülnek levágás helyett, a címkék a mezők fölé kerülnek, a szövegek törnek, a gombok egyforma oszlopokba rendeződnek; az eszköztávolsáv a szimbólumokra szűkül.
- Javítva: a Ctrl-lal végzett mérés ismét a kép- és vektorélekhez simul, és a célkereszt az egér alatti oldalon jelenik meg; a színpróba a párbeszéd előzetes módosítása nélkül működik (főleg Windowson); nincs összeomlás bezáráskor futó színellenőrzés vagy javítás közben; a legutóbbi mappának csak másik fájl megnyitása számít.
## 1.19.8

- Fájl → Exportálás képként (Ctrl+Alt+E): az oldalak PNG, JPG vagy TIFF formátumban, oldalanként egy fájl vagy többoldalas TIFF; RGB, szürkeárnyalatos vagy CMYK nyomási profillal, PNG-nél átlátszó háttérrel. Parancssorból is (passermark-cli export), és munkafolyamat-lépésként.
- Az SVG rsvg-convert segítségével vektoros PDF-ként nyílik meg (mostantól az AppImage-ban is); az állapotsor megmondja, mivel nyílt meg, és figyelmeztetés jelenik meg, ha egyes részek rasztereződtek.
- Szín: a meglévő CMYK a fájl szeparálási profiljával (output intent) olvasódik be a Ghostscript alapértelmezett SWOP-ja helyett; a színelőnézet ugyanazzal a profillal mutatja az előtte-utána állapotot, és megmondja, melyik esetről van szó; a Fájl → Tulajdonságok alatt a kimeneti profil, a színterek és a beágyazott profilok láthatók.
- A fájl párbeszédablakok a legutóbb használt mappában nyílnak meg (újraindítás után is), az oldalrendezés újraindítést túléli, az állapotsor pedig a futó verziót mutatja („Aktuell: v1.19.8").
## 1.19.7

- A Passermark mostantól saját magát is frissíti: egy v… címke automatikusan elindítja a Linux- és a Windows-buildet, és mindkettő a fájlokat az ellenőrzőösszeggel együtt a release-hez csatolja. A kiegészített címke, pl. v1.19.8-test1, automatikusan előzetes kiadássá válik.
- A kiadási szöveg a változásnapló megfelelő ## 1.19.x szakaszából jön (angolul és németül); a frissítési párbeszéd pontosan ezt a szöveget mutatja.
- Ha egy telepítés nem tudja frissíteni magát, a párbeszéd megmondja az okát: a build még fut, vagy a Passermark forrásmappából fut.

## 1.19.6

- A Passermark mostantól táblázattal is lefordítható, kód érintése nélkül. A Fájl → Beállítások → Nyelv menüben a „Fordítási sablon exportálása …" kiírja az összes szöveget tartalmazó táblát (CSV vagy JSON); ha ki van választva nyelv, korábbi fordítása már benne van. A „Fordítás betöltése …" ellenőrzi a fájlt, és telepíti a felhasználónak; a hibás helyőrzőket, pl. {0}, az érintett szövegekkel együtt elutasítja.
- A betöltött fordítások JSON-ként tárolódnak, és sosem futtatnak kódot.
- Új CLI-parancsok: passermark-cli lang list, export, import, check, install, remove.

## 1.19.5

- A nézet oldalak átrendezése után, valamint egy és több oldal közötti váltáskor ugyanarra az oldalra és helyre tér vissza.
- A dokumentumáttekintés görgetősávja ismét mutatja a görgetésjelzőt, ahogy az oldalsávok (Eszközök, Előellenőrzés …) sávjai is.
- Jobb eszköztár: keskenyebbre húzáskor a szöveg előbb két sorba törik, csak ezután tűnnek el a fejlécek; a „?" eszköztippjében a cím és a magyarázat marad.
- Előellenőrzés, Szerkesztés és Színes panelek: a gombszövegek törik át a levágás helyett; a fülek több sorba futnak nyilak mögé rejtés helyett; a listák és táblázatok törik a szöveget. A fülekben a számok, pl. „Text (12)", továbbra is frissülnek.
## 1.19.4

- A Passermark mostantól saját betűtípusokat hoz magával: Inter a felülethez és JetBrains Mono a méretekhez és formátumokhoz. A megjelenés többé nem függ a gépre telepített betűtípusoktól.
## 1.19.3

### A főablak újratervezése
- Új megjelenés, választható saját címsorral: a fülek a keretben felül jobb oldalt, az eszközdoboz a lap területének bal alsó sarkában, nyíllal összecsukható, állapota újraindítás után is megmarad. Az eszközsáv csoportjai tippjeikkel magyarázzák magukat; a kattintás az üres kereten a mögötte lévő ablakra megy. Rendszerkerettel minden a régi marad.
- Frissítéskeresés a Súgó menüben („Nach Aktualisierungen suchen …“): a keresés alatt forog az ikon, és piros felkiáltójelet mutat, ha új verzió érhető el. Előzetes verziók csak a adminisztrációs beállítással jelennek meg. Új programikon.
## 1.18.19 – 1.18.37

### Új nézetek: kétoldalas és rács
- Kétoldalas nézet, mint egy nyitott könyv (az 1. oldal egyedül jobb oldalt, majd 2|3, 4|5 …), valamint 2, 3 vagy 4 oszlopos rács áttekintéshez.
- Választás a nagyítás melletti új gombbal és a Nézet → Oldalelrendezés menüben; Ctrl+4 egy oldal, Ctrl+5 folyamatos, Ctrl+6 kétoldalas, Ctrl+7 rács. A Ctrl+4 most kiválasztja az egyoldalas nézetet, nem pedig be-/kikapcsolja.
- A szélesség/oldalhoz igazítás az elrendezéshez alkalmazkodik; a rögzített nagyítás lapozás és váltás közben megmarad.
- Az egyoldalas nézetnek most a teljes dokumentumra érvényes görgetősávja van; húzva lapozható.

### Javítások
- Összeomlás szabad betűtípus letöltésekor.
- Dokumentum-ellenőrzés: a beágyazott objektumokban szereplő betűtípusok és átlátszóságok néha hiányoztak, futásonként eltérő eredménnyel; az ilyen leletek most ott jelennek meg, ahol korábban hiányoztak.
- Ugrás másik oldalra szerkesztéskor, ha az oldalszám-mező észrevétlenül fókuszt kapott.
- A rossz típusú adminisztrációs beállítás most érthető üzenetet ad programhiba helyett.
- A nem kezelt hibák megjegyzésként a naplóba kerülnek, a következő indításkor nem jelenik meg összeomlás-üzenet; ha a renderelési folyamat meghal, utolsó kimenete a naplóba kerül.
- A lapvézsgálat infósorában a „Fekvő"/„Álló" most a felület nyelvét követi.
- A nyomásszimuláció (soft proof) érzhetően simább szöveget jelenít meg.

### Belső
- Kódtisztítás: a hosszú függvények szétbontva, a megjegyzések és docstringek angolul, minden felületi szín egy témamodulban, az elkapott kivételek osztályozva, és a nézetmodul nézet- és főablak-részekre bontva. További viselkedésváltozás nincs.
## 1.18.18

### Saját ablak a terv- és poszternyomtatáshoz
- A terv- és a poszternyomtatás egyaránt saját ablakot nyit, minimalizálással/maximalizálással és saját bejegyzéssel a tálcán. Ha már nyitva van, egy második hívás csak előtérbe hozza. A program csak az utolsó ablak bezárásával ér véget.
- Nincs több átadás: a főablakban megnyitott dokumentum már nem kerül a terv- vagy poszternyomtatásba. Fájlok csak a „hozzáadás …” gombbal, bedobással vagy indításkor kerülnek be.
- A `passermark --plan [fájlok]` és a `--poster [fájlok]` csak azt az ablakot nyitja meg; ha a Passermark már fut, a fájlok a nyitott ablakba mennek. Windowson a telepítő két Start-menü-bejegyzést hoz létre, Linuxon két gyorsművelet van a programbejegyzésben; az AppImage automatikusan átveszi őket.
- Nyomtatás után az ablak nyitva marad ahelyett, hogy bezáródna: a lista ürül, a beállítások visszaállnak az alapértelmezésre, a nyomtatás az előzményekbe kerül. Az Esc már nem zárja be az ablakot, hogy egy teli lista véletlenül ne vesszen el.

### Termelési és minőségi nyomtatás
- Az ablakban új „Minőség” kapcsoló van. A terv termelési nyomtatással indul (az illesztő legalacsonyabb minőségi szintje), a poszter minőségi nyomtatással (a legmagasabb szint).
- Azonos kategóriájú, saját minőségű anyag élvez elsőbbséget, ahogy a kézzel beállított illesztőbeállítás is.
- A szintek a neveik szerint rendeződnek (vázlat/gyorstól a magas/legjobbig), dpi-értékek szerint vagy IPP-nél 3/4/5 alapján. Ha nem oszthatók be, az illesztő értéke marad.
- A minőségi beállítás most már a megjelenített nevéről is felismerhető, pl. „Nyomtatási minőség”; a `--dry-run` próbamenet megmutatja, kínál-e ilyet az illesztő.
- A CLI-nél és a munkafolyamatoknál a beállítás neve `quality_mode` (`production` vagy `quality`).
## 1.18.17

### Az utolsó nyomtatások előzményeje a Plan & Posterben
- Minden nyomtatás elmentődik: fájlok, mennyiségek, tájolás fájlonként, nyomtató és minden beállítás. A PDF-ek is mentődnek vele, tehát egy korábbi nyomtatás akkor is megnyílik, ha az eredeti eltűnt vagy elmozdult. Legfeljebb az utolsó 50 nyomtatás marad, a régebbiek maguktól kiesnek.
- Újranyitás: a párbeszédablakban az új „Előzmények” gombbal vagy a főmenüben a „Plan & Poster -> Legutóbbi nyomtatások” alatt. Az ablak aktuális listáját a korábbi nyomtatás váltja fel.
- „Előzmények tisztítása …” az ablakban és a menüben van; törlés előtt rákérdez, és megmutatja a darabszámot és a szükséges helyet.
- Nyomtatás után az ablak a megszokott módon visszaáll a te alapértelmezésedre. Ha azonban egy korábbi nyomtatást nyitsz meg, és nyomtatás nélkül zárod be, annak beállításait jegyzi meg utoljára használtként.

## 1.18.16

### Médiatípus a posztereknél
- Ha az eszköz jelzi a tekercshez tartozó médiumot, és nincs hozzá illeskedő médiatípus az illesztőben, a Passermark többé nem követel konkrétat. Az „Auto” vagy az illesztő alapértéke megy ki, soha többé nem a materiából származó médiatípus – az eszköz ilyenkor egyszerűen a kiválasztott tekercset veszi. (Betömi az 1.18.15-javítás rését azoknál az eszközöknél, amelyek olyan saját médiumneveket jelzenek, amilyenek az illesztőben nem fordulnak elő; egyes IPP-illesztők ilyen névvel jelzik a tekercset, és korábban az eszköz tovább várt egy be nem töltött médiumra.)

### A próbamenet megmutatja, mi megy az eszközhöz
- A `passermark-cli plan`/`poster ... --dry-run --json` most már munkánként mutatja az `options`-t (az illesztő összes értékét, pontosan úgy, ahogyan elküldenék) és a `roll_media`-t (amit az eszköz a tekercsről jelz). Eddig ez a próbamenetben nem látszott.
## 1.18.15

### Poszternyomtatás: a médiumnak egyeznie kell az eszközzel
- Ha az eszköz jelzi a betöltött tekercs médiumát, a munka most már pontosan azt követeli. Korábban a materiából származó médiatípus ment a munkával (import, kézzel) – ha nem egyezett az eszközön lévő névvel, az eszköz egy be nem töltött médiumra várt. A terveket ez nem érintette (anyag nélkül).

### Terv- és poszternyomtatás: nyomtatás után újra az alapértelmezés
- Nyomtatás után a következő megnyitáskor megint az alapértelmezett beállítások állnak ott; csak a nyomtató marad, ahogy volt. Bezárás nyomtatás nélkül a beállításokat megszokott módon megjegyzi.
- „Mentés alapértelmezettként” rögzíti a saját alapértelmezést – terv- és poszternyomtatásonként, az egyes tervek eltérése nélkül; a példányszám mindig 1.
- „Alapértelmezés” azonnal minden mezőt visszaállít rá.

## 1.18.14

### Színpipetta
- Új a „Szín” menüben, nyomógombként a nyomás-előkészítésben és a szerkesztésben, valamint Ctrl+Shift+C: egy kattintás az oldalon kis ablakot nyit.
- „Objektum”: szöveg, felület, kontúr, kép (pixelmérettel és ppi-vel) vagy papír.
- „A PDF-ben”: a szín pontosan úgy, ahogyan ott áll – CMYK összfedéssel, RGB hexakóddal, szürke, direkt szín névvel és színértékkel, képeknél a pixelérték.
- „Nyomtatásban”: C, M, Y és K százalékban plusz összfedés, az ablak tetején választható nyomtatási feltétellel számolva (mint a színellenőrzésnél). RGB-nél látszik, mennyi CMYK lesz belőle. A határérték feletti szám piros lesz.
- „Átvétel CMYK-ként” / „Átvétel RGB-ként”: a szín utána már be van írva a Szerkesztés -> „Szín …” alá. „Másolás” minden értéket szövegként a vágólapra tesz.
- Az Esc befejezi a pipettát; utána az ember visszakerül az előző módba.

### Mozgatás a szerkesztésben
- A szerkesztőablakban új „Mozgatás” szakasz van.
- „Illesztés”: a kijelölés élei és közepe húzás közben az oldal széléhez, a végső formátumhoz, az alávágáshoz, az oldal közepéhez, más objektumokhoz és a rácshoz illeszkednek; szaggatott segédvonal mutatja, hová. lenyomott Shifttel szabadon húzható.
- „Rács”: szélesség mm-ben, az oldal bal felső sarkától mérve; a 0 kikapcsolja a rácsot.
- A „vonalzók” a szerkesztő módban automatikusan bekapcsolódnak, és ott kikapcsolhatók.
- Az állapotsor húzás közben mutatja az eltolást, valamint a bal és a felső pozíciót mm-ben.
- „Lépésenként”: értéket beírni mm-ben, pt-ben vagy px-ben, majd a <- -> ^ v gombokkal vagy a nyilakkal mozgatni; a Shift a tízszeresét mozgat. Ez működik szövegre, objektumokra és rétegekre, fordított nézetnél is. A „px” itt 1/72 hüvelyk, tehát ugyanannyi, mint a pt.
## 1.18.13

### Objektumszerkesztés: nincs több szövegvesztés
- Az „Objektum törlése” és a „Skálázás/Mozgatás” eddig az egész oldalt újraírta – néhány PDF-nél közben szöveg veszett el. Mostantól csak a kiválasztott objektum változik az oldal tartalmában, a lap többi része érintetlen marad. Az eredmény képpontosan azonos a régi módszerrel, csak szövegvesztés nélkül.

### Perem nélküli nyomtatás
- A nyomtatási párbeszédablakban új sor áll a papírformátum alatt: „Margó: ☐ Nyomtatás perem nélkül”. Csak olyan eszközöknél jelenik meg, amelyek illesztőprogramja kínálja – mindegy, hogyan oldja meg az illesztő: saját papírvariánsként (Windowson is), saját illesztőbeállításként vagy PPD nélküli IPP-soroknál 0 margóval.
- Ha az illesztő kínál beállítást arra, meddig húzódjon át a kép a peremen, az közvetlenül mellette áll.
- Alávágással rendelkező PDF: a végformátum pontosan a lapon fekszik, a valódi alávágás átmeny a peremen; a bővítés ekkor a legkisebb fokozatra vehető. Alávágás nélkül az oldal egyszerűen kitölti az egész lapot.
- Perem nélküli variáns nélküli formátumok: a jelölőmező zárolt, tanáccsal. Egy perem nélküli formátumra váltva a perem nélküli bekapcsolva marad.
- Munkafolyamatokban: `borderless: true` a nyomtatási lépésben. A `passermark-cli caps NYOMTATÓ` a borderless alatt mutatja, mit kínál az eszközöd.

### Dokumentum-ellenőrzés
- A hajszálvonal-figyelmeztetés (0,1 mm-nél vékonyabb) visszakerült – 1.18.2 óta tévedésből hiányzott.
## 1.18.12

### Változó adatok: képmezők
- Új „+ Kép” gomb – a tartalom a képfájl elérési útja, leggyakrabban egy oszlopból, mint a `{{foto}}`. A megfelelő oszlopot (kép, foto, logó, fájl …) a mező létrehozásakor találja ki.
- Elérési utak: abszolút vagy a CSV mappájához relatív; a `\` úgy működik, mint a `/`, a kis- és nagybetű nem számít. Ha a kiterjesztés hiányzik, maga keres – `.png`, `.jpg`, `.tif`, `.pdf` és továbbiak.
- Formátumok: PNG, JPG, TIFF (CMYK is), BMP, GIF, WebP és PDF (első lap). A PDF-képek vektorosak maradnak, a JPG-k változatlanul kerülnek a PDF-be, az állóan tárolt mobilfotók helyre állnak, és a többször használt kép csak egyszer szerepel a PDF-ben.
- Illesztés: illesztés, kitöltés (a túllógó rész levágva) vagy torzítás; igazítás és forgatás mint a szövegmezőknél.
- Tartalékkép: akkor lép be, ha az oszlop üres, vagy a fájl hiányzik vagy hibás. Tartalék nélkül az üres mező üres marad.
- Az „Adatok ellenőrzése” a CSV-beli sorral jelzi: hiányzó és olvashatatlan képek (tartalék nélkül a létrehozás megszakad, tartalékkal csak figyelmeztetés), hol használt tartalékot, üres képmezők és túl alacsony felbontás – 150 ppi alatt nyomtatási méretben.
- Munkafolyamatokban és parancssorban: `kind: image`, a `fit` és `fallback` kiegészítéssel – lásd docs/cli-api.md.

### Fordítások
- Kiegészítve: két, az 1.18.10/11 óta hiányzó szöveg (a „nyomtató nem található” üzenet és a „Csak beágyazás” tanácsa).

## 1.18.11

### Nyomtatási anyagok: színútvonal, eredet és importálás
- Új „Szín” oszlop anyagonként három útvonallal: **Átalakítás** – a Passermark a profilba alakít, ez az alapértelmezés, mint eddig. **Csak beágyazás** – semmi sem alakul át; az anyag profilja, különben a nyomtatóé, kimeneti szándékként megy tovább, és az eszköz vagy a RIP alkalmazza. **Semmi** – a fájl változatlanul kerül ki.
- Minden anyag mutatja a forrást, a dátumot és az „ellenőrzött” jelölést: kézzel létrehozott, az eszköztől átvett vagy importált, az utolsó módosítás dátumával. Az átvett anyag ellenőrizetlen, amíg be nem pipálod – a listában ekkor ⚠ „ellenőrizetlen” áll, a párbeszédablak figyelmeztet.
- **„Átvétel az eszköztől”** a jelentett médiákat – betöltötteket és a katalógusból valódakat – anyagként hozza létre; utána nem szerepelnek kétszer a listában.
- **„Importálás …”** anyagokat vesz át CSV-ből (elválasztó: pontosvessző, vessző vagy tabulátor) vagy JSON-ből. Az oszlopokat a névről ismeri fel, pl. Név/Anyag, grammage/gsm, médiatípus, minőség és profil; az azonos neveket kihagyja.
- Parancssor: `passermark-cli materials list` és `materials import FÁJL [--printer NYOMTATÓ] [--dry-run]`.
- Javítva: a jegyzetek és a vágási értékek eddig elvesztek az anyag párbeszédablakban történő mentéskor.

## 1.18.10

### Kikapcsolható hibanaplók
- A Fájl → Beállításokban az új „Hibanaplók” csoport – alapértelmezetten bekapcsolva.
- Kikapcsolva: nincs naplófájl, nincs ablak váratlan hibáknál vagy összeomlás után, nincs akadozási lista. A következő indítástól érvényes.

### A változó adatok ellenőrzése
- A változó adatok ablakban új „Adatok ellenőrzése” gomb van. A „Létrehozás” előtt az ellenőrzés automatikusan fut, és leleteknél „Létrehozás mégis?”-t kérdez.
- Ellenőrzés: a szöveg túl hosszú vagy túl magas a mezőjéhez, a mező betűtípusával mérve; üres oszlopok; olyan helyőrzők, amelyek se oszlopként, se változóként nem léteznek; érvénytelen EAN-13 és tartalom nélküli kódok.
- Minden lelet a CSV-beli sorával együtt jelenik meg, pl. „3. sor · 1. mező: a szöveg túl hosszú: 95,5 mm széles, mező 50 mm”.
- Munkafolyamatban vagy parancssorban az eredmény figyelmeztetésként jelenik meg. Érvénytelen kódoknál most a teljes listával áll le, korábban csak az első hibával.

### Formátum az eszköz ellenében
- A dokumentum-ellenőrzés az oldalakat a alapnyomtató papírformátumaival hasonlítja össze. A lelet neve „Nyomtató”.
- Ha az illesztő egyedi formátumokat támogat, az csak figyelmeztetés. A tekercses eszközök jelzik, ha egy oldal minden tekercsnél szélesebb.
- Parancssorból: `passermark-cli inspect FÁJL.pdf --check --printer NYOMTATÓ`.

## 1.18.9

### Nyomtatási napló: rendelési változók
- Munkafolyamatból indított nyomtatásnál – terv- és poszternyomtatásnál is – a nyomtatási napló mostantól a „vars”-ot is rögzíti: order, item, qty, product és shop, ahogyan átadásra kerülnek.
- Csak ezt az öt értéket rögzíti, legfeljebb 120 karakteres, egyszerű szövegként. Az ügyfél neve, e-mail címe és a meta_… sosem kerül a naplóba.
- A printlog.csv két új oszlopot kapott: order és item. Meglévő CSV-nél csak a fejlécsor egészül ki; a régi sorok változatlanok maradnak.
- Munkafolyamat nélküli nyomtatás marad, mint eddig – ott nincs vars.
- Parancssor: a passermark-cli run az értékeket --var order=… --var item=… --var qty=… --var product=… alakban fogadja, opcionálisan --var shop=… is.

## 1.18.8

### Anyaglista: az eszköz média­katalógusa
- A tekercsek lekérdezésekor a Passermark most az eszköz teljes médiakatalógusát is kiolvassa (IPP media-col-database).
- Az anyaglistában a betöltött médiák „(eszköz)”, a többi létrehozott pedig „(eszköz, nincs betöltve)” jelöléssel szerepel – utánuk jönnek a saját anyagok.
- Nem betöltött média kiválasztásakor a Passermark annak médiatípusát küldi az illesztőnek. A párbeszédablak jelzi, hogy az eszközön létre van hozva, de nincs betöltve – töltse be a tekercset, vagy válasszon másikat.
- A `passermark-cli rolls NYOMTATÓ` a listát „Az eszközön létrehozva, nincs betöltve:” alatt mutatja – `--json`-nal `catalog`-ként.
- Korlátozás: a katalógus csak IPP-n érhető el. A csak SNMP-t beszélő eszközök kizárólag a betöltött tekercseket jelentik.

## 1.18.7

### Beállítások tervenként
- Ha egyes terveket vagy posztereket jelölt ki, a változtatások csak azokra érvényesek: anyag, tekercs, elhelyezés a tekercsen, forgatás, nyomtatási terület, margó, méretezés és túltöltősáv.
- Ha semmi vagy minden ki van jelölve, mindenre érvényesek. A beállítások fölött jelzi, ha csak a kijelölés érintett; a listában az eltérő tervek ✎ jelzéssel mutatják, mi más (pl. „✎ 200 % · matt poszterpapír 180 g”).
- A saját anyagú vagy saját tekercsű terv külön kerül elhelyezésre.
- Méretezés: százalékban, „rövidebb él … mm-re” vagy „hosszabb él … mm-re” – a másik él arányosan követi.

### Anyagok
- A betöltött tekercsek médiái most automatikusan szerepelnek a listában, „(eszköz)” jelöléssel; a saját anyagok kiegészítik őket.
- Az eszköztől származó anyag pontosan az adott médiumú tekercset választja ki.
- A „Médiatípus” kikerült a párbeszédablakból.

### Küldés
- „Egy munka, példányonként egy ív” az új alapértelmezés. Választható: példányonként saját munka vagy példányszám.

### Előnézet és próba
- A lista alatt minden nyomtatott ív kicsiben renderelve jelenik meg, mérettel, tekercsel és „×3 ✂” jelzéssel – többoldalas terveknél és posztereknél is.
- A próbafutásban a vágási sor most a szöveges kimenetben is szerepel.

### Parancssor és nyomtatási napló
- `--copies-mode sheets|jobs|count`; `scale_mode`/`scale_mm` a méretezéshez; `overrides` oldalszám szerint az egyes tervek eltéréseihez.
- A nyomtatási napló eltárolja az eltéréseket – az újranyomtatásnál helyénvalóak maradnak.

## 1.18.5

### Terv- és poszternyomtatás: automatikus vágás
- A terv- és poszternyomtatás a helyes beállítás ellenére nem történt automatikus vágással – a hiba javítva.

## 1.18.6

### A tekercsfelismerés javítva
- A tekercsfelismerés javult – az eszközből kiolvasott tekercseket a Passermark megbízhatóbban ismeri fel.

## 1.18.4

### Közös nyomtatási mappa
- Egyetlen megvalósítás a root-segédben (`passermark-admin shared-folder`): létrehozza a csoportot és a mappát, `root:passermark` 2775-tel és alapértelmezett ACL-lel állítja be, és felveszi a felhasználókat a csoportba. A szimbolikus linkeket biztonsági okból elutasítja.
- A beállítás három úton fut: install.sh (plusz az `acl` csomag, a telepítő felhasználó és a `passermark` szolgáltatásfiók), Felügyelet → Általános → „Közös nyomtatási mappa beállítása …” (jelszókérés, állapotjelzéssel, az AppImage-ben is működik), és `passermark-cli shared-folder [--user NAME] [--status]`.
- `acl` nélkül egy másik program által szigorú umaskkal létrehozott fájl megkapja ugyan a csoportot, de a csoport nem tudja írni – ezért van most `acl` az install.sh-ban.
- A Windows-setup a három almappát (`hotfolder`, `ausgabe`, `archiv`) hozza létre Módosítás joggal a felhasználóknak; a ProgramData többi részét az adminokra hagyja – ott vannak az admin-előírások, a színprofilok és a munkafolyamatok.
- A figyelőszolgáltatás `UMask=0007`-tel fut; a `serve --init --system` a példamappát a `/srv/passermark/hotfolder/beispiel` alatt hozza létre.
- A `serve --check` és a tervnyomtatás kimeneti mappái jelzik, ha egy mappa a `/home` alatt van; a mappaválasztó a közös bedobómappában indul.
- A kézikönyvnek (docs/cli-api.md) saját fejezete van erről.
- Tudatosan nincs benne: az AppImage első indulásakor a Passermark magától nem kérdezi meg a mappát – ez minden munkaállomáson bosszantó lenne. A beállítás a Felügyelet gombjával megy.

## 1.18.3

### Nyomtatási napló: kiküldött oldalak (out_pages)
- A Passermark most `out_pages`-t ír a naplóba: a példányonként elküldött oldalakat.
- Duplexnél és több példánynál ez adja az íveket – minden oldalkezelésnél.
- A régebbi naplóbejegyzésekben az érték hiányzik.
- A kézikönyv kiegészült.

## 1.18.2

### Preflight: oldalkeretek, levágás, védelem, PDF/X, űrlapmezők
- **Oldalkeretek:** a `UserUnit ≠ 1` hiba; a MediaBoxnál kisebb vagy azon kívül eső CropBox ugyanúgy (a ColorWave-eset); a látható területen kívülre eső vagy a BleedBoxnál nagyobb TrimBox; forgatott oldalak és vegyes formátumok tippként.
- **Levágás:** ha a tartalom a végformátum széléig ér, de az oldalon kevesebb mint 2 mm levágás van, jelzés jön. Az ellenőrzés durva előnézeti képen fut – levágás nélküli tervek tiszták maradnak, csak akkor jelez, ha a tartalom tényleg a szél ér.
- **Védelem:** a „nyomtatás tiltott” hiba; csak az alacsony felbontás figyelmeztetés.
- **PDF/X:** a fájl PDF/X-nek adja ki magát, de nincs hozzá output intentje; output intent beágyazott profil nélkül; TrimBox nélküli oldalak.
- **Űrlapmezők:** az ellenőrzés megmondja, hány nem nyomtatódik. A Passermark a saját nyomtatásnál az űrlapértékeket amúgy is kinyomtatja – csak akkor figyelmeztet, ha egy mező tényleg nem nyomtatódik; a NeedAppearances-tipp továbbadásra és bedobómappára szól.
- **Üres oldalak** jelzésre kerülnek.
- A vegyes formátum csak tipp, nem figyelmeztetés – planszetteknél a vegyes formátum normális.
- Az ellenőrzési jelentés most felsorolja az oldalkereteket és az első oldal levágását.
- **Munkafolyamatokhoz** két új ellenőrzési érték: `blank_pages` és `print_allowed`.

### Parancssor: plan
- A `passermark-cli plan` most ismeri: `--roll` (adagoló, név az eszközön vagy szélesség, pl. `--roll 914`), `--align center|left|right` és `--no-split`.

### Kézikönyv
- A kézikönyv (docs/cli-api.md) kiegészült németül és angolul: terv- és poszternyomtatás (rögzített tekercs, anyag név szerint, elhelyezés a tekercsen, munka példányonként, poszter-alapértelmezések), új fejezet az ellenőrzésről és két példa.

## 1.18.1

### Üzenet a tekercsek olvasásakor
- Az üzenet most saját sorban áll a nyomtatósáv alatt – nem a nyomtatóválasztás és a gombok között.
- Legfeljebb 3 sor magas, ami fölötte van, görgethető; a szöveg kijelölhető, Ctrl+C-vel másolható.
- Ugyanígy működik most a „Tekercsek …” ablak üzenete (5 sorig, az „Eszköz ellenőrzése” eredményével együtt) és a figyelmeztetések a „Folyóméter tekercsenként” alatt (4 sorig).

### Reszponzív
- A hosszú tekercs-, anyag- és nyomtatónevek nem szélesítik tovább a listákat: rövidítve jelennek meg, kinyitva a teljes szöveg látszik.
- Szűk helyen a beállítások egyik mezője a címkéje alá csúszik, ahelyett hogy átfedné a szomszédját.
- A folyómétereket és beállításokat tartalmazó jobb oszlop görgethető; a tervlista és a beállítások közötti elválasztó elmozdítható, egyik oldal sem csukódik össze teljesen.
- Az ablak 640 × 420-ig kicsinyíthető.

## 1.18.0

### „Plan & Poster” munkaterület
- Új munkaterület tervnyomtatáshoz és poszternyomtatáshoz – munkafolyamat-lépésként és a `passermark-cli plan` illetve `passermark-cli poster` paranccsal is. A `--dry-run` csak a folyóméter-számítást végzi el.

### Tekercsek kiolvasása az eszközből
- IPP-n, egyébként SNMP-n; az SNMP v2c-vel próbálkozik, és v1-re esik vissza. Az „other” típusú, szélességgel rendelkező adagolók tekercsnek számítanak, a community eszközenként állítható.
- A Rolandot külön kérdezi le; egyébként kézzel viszed fel a tekercseket.
- Windowson az eszközcím a kapcsolatból jön (IP-, TCP/IP- vagy WSD-port), vagy kézzel kerül beírásra.
- „Eszköz ellenőrzése” (probe) lekérdezi a portokat, az IPP-t és az SNMP-t, és mindent JSON-jelentésként ment el. Csak olvas, nem nyomtat.

### Nyomtatási terület
- Két szélső vonalnál a külsőre vágnak; különben a tartalom 5 mm-es margót kap – tervenként felülírható.

### Tekercsválasztás
- Automatikus: a legkeskenyebb megfelelő tekercs, a tervpapír grammage-e illetve anyaga szerint – az anyagot most már név alapján is.
- Rögzített: minden kiolvasott tekercs választható, bejegyzett anyag nélkül is.
- A tekercs médiatípusa átadódik a meghajtónak.
- Elhelyezés a tekercsen: középen vagy a szélén (balra illetve jobbra); a nyomtatott oldal mindig olyan széles, mint a tekercs. Tervnél a „szélén”, poszternél a „középen” az alapértelmezés.

### Példányok és folyóméter
- Rendezve vagy rendezetlenül, a lista vagy a tekercsszélesség szerint. Az „Egyenként levágás” az alapértelmezés: minden példány saját munka (1/3, 2/3 …).
- Folyóméter élőben tekercsenként, figyelmeztetés, ha a maradék hossz nem elég – és bekerül a nyomtatási naplóba.

### Tev-eszközök
- Skálázás, forgatás, túltöltősáv (tükrözött, üres vagy egyszínű), vágójelek, hajszálvonalak kiemelése, hajtási jelek DIN 824 szerint.

### Poszter-eszközök
- Egymás mellé a tekercsre opcionális, most alapból kikapcsolva.
- Ami szélesebb a tekercsnél, levágásra kerül, vagy átfedéssel sávokra bontható.
- Szegély, szemkarika-jelek, CutContour és passerjelölések print & cut-hoz a Rolandon.

### Anyagok a Plan & Posterhez
- Tervnyomtatás vagy minőségi nyomtatás; anyagonként grammage, médiatípus, minőség, tinta mennyisége és profil. Felhasználónként tárolva, az admin alapértelmezéseivel.

### Egyéb
- Bedobómappa-kimenet, pl. VersaWorkshoz.
- Közérthetőbb hibaüzenetek, ha az eszköz nem található.

## 1.17.1

### Egyesítés jobb kattintással (Windows)
- Az Explorer Passermarkonként külön folyamatot indít a kijelölt fájlokhoz (MultiSelectModel=Player). Futó példány nélkül közülük több egyszerre lett szerver, mert Windowson a `listen()` nem hibázik, ha már figyel valaki a néven – így minden folyamat csak a fájlok egy részét kapta meg. Harmadik–hatodik próbára azért sikerült, mert akkor már volt nyitott példány.
- Most indulási zár van (Windowson named mutex, egyébként `flock`), még a Qt betöltése előtt: pontosan egy folyamat lesz a fő példány, a többiek várnak, és átadják neki a fájljaikat.
- Ezen felül a Windowsos indítás a `listen()` előtt ellenőrzi, hogy fut-e már szerver. A fájlok gyűjtése csak akkor kezdődik, amikor már fut az eseményhurok.
- Linuxon 10 párhuzamosan indított folyamattal tesztelve: egy szerver, minden fájl benne. A Windowsos mutex-rész nincs tesztelve.

### Üres oldal beszúrása
- Az oldalpanel helyi menüjében és az Oldalak menüben: „Üres oldal beszúrása – a kijelölés elé” és „Üres oldal beszúrása – a kijelölés után” (Ctrl+Alt+I).
- Az új oldal átveszi a szomszédos oldal formátumát, forgatását és Trim/Bleed-dobozát. Minden nyelven lefordítva.

### Akadozás
- A görgetőkerék-védelem (combo-, spin- és slider-mezők) az app minden eseményén szűrőként futott – a lapok és ablakok nyitásakori 0,4–0,5 s szinte mindegyike ettől volt. Most e mezők `wheelEvent`-jét cserélik ki közvetlenül; induláskor a Passermark ellenőrzi, hogy működik-e, és különben a régi szűrőre esik vissza.
- A meghajtó párbeszédablaka (4–6 s) nem igazi akadás volt, hanem a nyitott Windows-párbeszéd; már nem kerül naplózásra.
- A nyomtatás alatti raszterezésnél (2–5,7 s) az ablak a sávok között is tovább rajzol – a nyomtatás ettől nem lesz gyorsabb.
- A `load_settings` csak akkor olvassa újra a fájlt, ha változott.
- Első ablak: a preflight csak akkor tölti be az urllib/SSL-t, amikor kell.
- Nem megtámadva (háttérszálba vagy -folyamatba való átépítést igényelne): a `get_page` a `page_doc_bleeds`-ben (1–1,5 s), a `paintEvent` és a preflight-elemzés hívása a szerkesztőpanelben.

### CLI: leállás, ha a konzol nem tudja a karaktert
- A leállási jelentések („→”, cp1252) még az 1.10.4-ből származtak – az `emit` már javítva volt. Most minden CLI-kimenet védett: a konzol által nem megjeleníthető karakterek helyettesítve lesznek, ahelyett hogy a program leállna.

## 1.17.0

### Szín menü
- Új **Szín** főmenü (a Dokumentum-manipuláció és a Nézet között) egy helyre gyűjti a színekhez valót: színellenőrzés, Softproof (Ctrl+Y, beállítása a megszokott módon Ctrl+Shift+Y), kimenet a nyomdának, CMYK-átalakítás, papírok és mérések, szabványprofilok letöltése és a rövid súgó „A színkezelés röviden”.
- A nyomtatás-előkészítő munkaterületen ugyanezek gombokként is elérhetők az eszközsorban.
- A Softproof átkerül a Nézet menüből a Szín menübe; a Ctrl+Y marad.
- Ha a méréshez hiányzik az ArgyllCMS (spotread), a Súgó menü telepítési segítséget mutató linket ad.

### Színellenőrzés (Ctrl+Shift+F)
- Oldalsáv, mint a preflight, csak a papírhoz: fent a nyomtatási feltételt választod (anyag vagy rendszerprofil), alatta látszik, mi van a dokumentumban – oldalanként az RGB-képek, az oldal legnagyobb festékmennyisége, a direkt színek és a meglévő output intent. A nyomtatási feltételhez látod a profilt illetve anyagot és a ΔE2000-t a papírfehérhez.
- A leletek közérthető szöveggel jelennek meg, mindegyikhez saját gomb: átalakítás, output intent beágyazása, újraszeparálás, papír mérése, megfelelő profilok letöltése vagy dokumentum-ellenőrzés. A lelőhelyek kattinthatók, mint a preflightben (◀ ▶, piros keret).
- Ellenőrzés: van-e RGB; a festékmennyiség a profil határértéke felett; hiányzó vagy a nyomtatási feltételhez nem illő output intent; direkt színek (csak figyelmeztetés).

### Kimenet a nyomdának
- Négy lépéses varázsló: nyomtatási feltétel kiválasztása (anyag vagy rendszerprofil), átalakítás a javaslat szerint, ellenőrzés (előtte és utána), mentés.
- Az ICC-profil mindig output intentként ágyazódik be.
- Ha RGB van a fájlban, a Passermark mindig rákérdez: átalakítás vagy profil küldése tovább? Nincs előre kiválasztott válasz.
- Opcionálisan a Passermark csomagot készít: `…_Druckerei.zip` a PDF-fel, a használt ICC-profilokkal és egy jelentéssel (nyomtatási feltétel, intent, papírfehér, figyelmeztetések).
- Az eredmény a Passermark szabályai szerint PDF/X-4-alkalmas: az RGB rendezve, az output intent a helyén, a festékmennyiség a határértéken belül. A fájl nem kap PDF/X-4 jelölést, és nem is kerül érvényesítésre.
- Tudatosan nincs benne: előtte/utána Softproof-összehasonlítás a varázslóban – az eredmény a „Megnyitás Passermarkban” gombbal nézhető meg.

### Parancssor: press
- A `passermark-cli press be.pdf ki.pdf` a nyomdai exportot a munkafolyamatokhoz és a figyelőkhöz is elvégzi: nyomtatási feltétel, átalakítás a javaslat szerint, az output intent mindig benne.
- Ha RGB van a fájlban és az `rgb` nincs beállítva, a munka leáll, nem találgat.
- A CLI-kézikönyvben saját fejezet szól a pressről.

### Papírok és mérések
- Saját anyagok adminjogok nélkül: a `~/.config/passermark/materials.json` fájlban vannak, és azonnal mentődnek. A felügyelet anyagai megmaradnak, mindkettő mindenhol látszik.
- A „Papír mérése …” gomb létrehozza a papírt, és rögtön elindítja a mérést. Az „Eszköz keresése” megtalálja az X-Rite eszközt ArgyllCMS-en (spotread) keresztül; ha hiányzik az ArgyllCMS, telepítési segítség jön (Linux-csomag, Windows-letöltés).
- Az eszköztippek elmagyarázzák a papírfehéret, a ΔE-t, az intentet és az output intentet.
- Az admin párbeszédablakában az üres anyaglista most elmagyarázza a négy lépést (papír létrehozása, papírfehér mérése, profil hozzárendelése, kiválasztás), ahelyett hogy kikapcsolva nem mondana semmit.
- Tudatosan továbbra sincs benne: saját profil készítése teszttábláról.

### Szabványprofilok
- A „Szabványprofilok letöltése” PSO Coated v3-at, PSO Uncoated v3-at (FOGRA52), FOGRA39/47-et, SC-B-t, GRACoL-t és SWOP-ot tölt le a registry.color.org-ról a saját ICC-mappádba.
- Nem kerülnek a programba: a Registry szerint az ECI-profilok csak az ECI engedélyével adhatók tovább – a használat és a beágyazás szabad.
- A profiljavaslatok a még nem telepített szabványprofilokat is mutatják; az „Átvétel” letölti és hozzárendeli őket.

## 1.16.5

### Munkafolyamatok: feltételek
- **„if” minden lépésen:** egy lépés csak akkor fut le, ha a feltétele teljesül.
- **Elágazások:** a `{"choose": [{"if": …, "steps": […]}, {"else": …}]}` pontosan azt az ágat futtatja, amelynek feltétele igaz.
- **„fail” és „stop”:** a fail elutasítja a fájlt (1-es kilépési kód, `rejected` hibakód), a stop hiba nélkül zárja le a munkafolyamatot. Mindkettő adhat üzenetet, `${pages}`, `${format}` stb. behelyettesítéssel.
- A `check` elgépeléseket is jelez egy feltételben, a pontos hely megadásával.
- Ellenőrizhető: lapszám, formátum, méretek, levágás, fájlméret, fájlnév, a preflight hibái és figyelmeztetései, RGB, direkt színek, hiányzó betűtípusok, átlátszóság, rétegek és `var.NAME`.

### serve: --init és elutasított fájlok
- A `passermark-cli serve --init` (vagy `--init --system`, mindenki számára) létrehoz egy `watch.json` sablont, egy példa munkafolyamatot és a `hotfolder/beispiel` mappát. A már meglévőket sosem írja felül.
- A figyelő az elutasított fájlokat (fail feltétel) a naplóval együtt a `failed/` mappába teszi.
- A linuxos telepítő és a Windows setup a telepítés után egyszer lefuttatja a `serve --init --system` parancsot, ha még nincs semmi.

### Haszonminták (step & repeat): 2. lépés közvetlen nyomtatásnál
- A második kezelés (2. lépés) most közvetlen nyomtatásnál, a nyomtatási párbeszédablakból is lefut – nem csak a `passermark-cli impose` parancsnál. A fél SRA3-ra rakott kilenc névjegy (2×) így is SRA3-ra kerül.

### Preflight: kattintható leletek
- Minden lelet szövegesen megnevezi a helyét („2. oldal – jobb alul, 40 × 20 mm”).
- Egy kattintás odébb ugrik, és piros kerettel jelöli a helyet; a ◀ ▶ gombokkal végigmehetsz a leleteken.

### Nyomtatási napló
- Felhasználónként bekapcsolható a beállításokban, vagy adminként kikényszeríthető (`print_log`: `force`, `dir`, `keep_days`).
- Minden munkához egy JSON íródik a pontos beállításokkal, mellé egy `printlog.csv`. Alapértelmezett mappa: `printlog`.
- A `passermark-cli reprint <log.json>` újranyomtatja a munkát. Ha az eredeti időközben megváltozott, figyelmeztet.

### Softproof
- A nézetben: Nézet → Softproof (Ctrl+Y), vagy az eszközsor gombjával. Beállítása Ctrl+Shift+Y; a változtatások azonnal hatnak, a beállítás megmarad.
- A nyomtatási feltétel egy anyag (nyomtatónként), a felügyelet egy profilja vagy egy rendszerbeli CMYK-profil. Ehhez intent és BPC.
- Válaszható: papírszín szimulálása, fekete nyomtatási szín szimulálása, az anyag mért papírfehérjének használata.
- Figyelmeztetés a színtartományra (a nem nyomtatható színek magenta lesznek) és a beállítható határérték feletti festékmennyiségre %-ban.
- CMYK-profil és Ghostscript esetén az oldal valódi szeparációval készül, mint a CMYK-átalakításnál: a meglévő CMYK marad, az RGB és a szürke átszámítódik. Ghostscript nélkül, vagy RGB-nyomtatóprofilnál a képernyőkép alapján közelít. Jobb alul mindig látszik, mi van éppen szimulálva.
### Anyagok
- Felügyelet → új „Anyagok” fül; mentése a profilokhoz hasonlóan adminjogokkal történik.
- Papíronként: név, grammage, felület, render intent, jegyzetek és a profil nyomtatónként (vagy minden nyomtatóra).
- A grammage és a felület a névből előre kitöltésre kerül, pl. „ungestrichen 120 g”.
- A papírfehér három úton: mérőeszközzel az ArgyllCMS-en (spotread) keresztül, kalibrálással és több, átlagolt méréssel – a szórás megjelenik; mérőfájlból (CGATS i1Profilerből vagy ArgyllCMS-ből, a szín nélküli mező kerül kiolvasásra); vagy kézzel, L*a*b*-ként.
- A profiljavaslatok ΔE2000 szerint rangsorolják a profilokat a papírfehérhez, azonos felület és nyomtató mellett, értékeléssel és indoklással. Az „Átvétel” hozzárendeli a profilt; a rendszerprofil ilyenkor egyből importálódik.
- Ha semmi sem illik jól, tipp jön, pl. FOGRA52 az eci.org-ról, vagy saját profil mérése.
- Egy profil törlésekor az anyagok automatikusan elvesztik ezt a hozzárendelést.
- Tudatosan nincs benne: profil készítése teszttábláról; anyagok a parancssorban (a nyomtatás továbbra is a felügyelet nyomtatóprofiljával történik).
- Az install.sh opcionálisan felveszi az argyll csomagot az apt-csomagok közé (különben Linuxon nincs mérőeszköz).
### Anyag a nyomtatási párbeszédablakban
- Anyag választásakor a profil és az intent beállításra kerül, és látszik a ΔE-érték a papírfehér és a profil között. A profil kézi megváltoztatásakor az anyag ismét kijelöletlenné válik.
### Anyag a CMYK-átalakításban
- Az anyag beállítja a célprofilt és az intentet. A módszer a fájl szerint javasolt: ha a fájl már ehhez a profilhoz készült, a CMYK marad; ha más profilra készült (pl. FOGRA39), minden újraszeparálódik, ezzel a forrásprofillal, ha telepítve van. A szín-előnézet a mért papírfehérjet használja.
## 1.15.1
### Haszonminták (step & repeat): forgatás
- Ha a rács egyik tájolásban sem fér teljesen az ívre, most az a tájolás nyer, amelyiken a legkisebb a túllógás. Csak ezután számít az „inkább forgatás nélkül”.
- Az álló tájolású adatok most forgatva kerülnek az ívre, pontosan úgy, mint a fekvő tájolásúak.
- Ugyanígy változott a 2. lépésben, és abban az esetben is, amikor egy haszonminta önmagában sem fér az ívre.
- Ha minden fér, marad a forgatás nélküli megoldás. A „Haszonminta forgatása: 0°” ill. „90°” továbbra is kényszeríti a forgatást.

### Papírformátumok
- A méretek most mindig először a nyomtatótól jönnek, ebben a sorrendben: `*PaperDimension`, különben `<</PageSize[b h]>>` a PPD-ből, különben a névből vagy a megjelenített szövegből (pl. „8K 270 x 390 mm”) – csak ezután a táblázatból.
- Egy formátumtáblázat (papersizes.py) három helyett. Újak benne: SRA4, SRA2, SRA0–1, az RA-sorozat, A7–A10, ISO-B, C0–C10. A korábbi értékek változatlanok maradtak.
- A PPD-ben pont helyett álló vessző is felismerésre kerül: a méretek így is átvehetők, és ez jelezve is van.
- Ha a nyomtatható terület hiányzik, a Passermark azokat a margókat veszi, amiket a nyomtató a többi formátumánál használ. Margó nélküli formátumoknál a teljes ív.
- A nyomtatási párbeszédablak figyelmeztetése megnevezi az okot, és kiírja a kész PPD-sorokat a helyes pt-értékekkel.
- Az IPP- és a Windows-nyomtatók a névre és a táblázatra esnek vissza, ha az illesztőprogram nem mond semmit, vagy 0 × 0-t jelent.
- A `caps --json` most megmutatja, melyik formátum honnan kapja a méreteit, és az esetleges PPD-hibákat.

### Mentés PDF-ként
- A „Mint a dokumentum” esetén nincs többé téves A4-es figyelmeztetés. Az SRA4 és az SRA2 mostantól szintén a listán van.

### Jól olvasható JSON-ok
- A presetek mostantól csak az alapértelkektől eltérőt mentik. Egy füzet-preset például csak ennyi: `{"handling": "booklet", "sheet": "A3"}`.
- A preset-sor menüjében ott a „Minden beállítás mentése” jelölőnégyzet. Az összes párbeszédablakra érvényes.
- A `passermark-cli tidy fájl.json` megrövidíti a meglévő preseteket és munkafolyamatokat. A `--print` csak mutatja; a `--full` újra teljesen kiír egy presetet.
- Két dolgot a tidy tudatosan nem rövidít meg: a `preset`-et tartalmazó munkafolyamat-lépéseket (ott egy alapérték szándékosan felülírhatja a presetet) és a `layout`-ot a nyomtatási lépésben (a hiányzó értékek ott az adminisztrációs beállításból jönnek, nem a program alapértékéből).

## 1.15.0
### Bedobómappák: passermark-cli serve (figyelő)
- A `passermark-cli serve` figyeli a mappákat, és minden fájlt átküld a hozzárendelt munkafolyamaton. A hozzárendelés a `watch.json`-ban áll (a `--config`-ból, különben a sajátból, különben az összes felhasználóéból).
- Feldolgozás után az eredmény az `output/`, az eredeti a `processed/` mappába kerül; hibánál az eredeti a `failed/`-ba kerül egy `.log` fájllal mellette. Ezek a beállítások mind állíthatók `""`-ra (az eredmény nem marad meg / az eredeti törlődik). Csak nyomtató munkafolyamat alapból nem őriz eredményt.
- Megbízható: egy fájl csak akkor kerül feldolgozásra, ha `settle` másodperce változatlan; félig bemásolt fájlokat (`.part`, `.tmp`) sosem nyúl. Minden fájl előbb a `.passermark/` mappába kerül – két figyelő ugyanazon a mappán sosem dolgozza fel ugyanazt a fájlt kétszer, és összeomlás után a bent ragadt fájlok a következő induláskor visszajönnek. Az eredmények sosem kerülnek vissza a bemeneti mappába, és sosem íródnak felül (`-1`, `-2` …).
- Opciók: `--check`, `--once` (1-es hibakód, ha egy fájl elbukik), `--json`, `--quiet`, `--log`.
- Szolgáltatásként: `linux/passermark-watch.service` saját, jog nélküli felhasználóval (a lépések a fájlban); Windowshoz `windows/watch-task.ps1`, amely rendszerindításkor hoz létre feladatot.

### Munkafolyamat-mappák: ablaeufe → workflows
- A mappa neve mostantól `workflows`; a régi `ablaeufe` mappa az első híváskor automatikusan átneveződik. Ha hiányoznak hozzá a jogok, a Passermark egyszerűen a régi mappát olvassa tovább.
- **Közös munkafolyamat-mappák:** új a felügyeletben, Általános → „További munkafolyamat-mappák”, pl. hálózati megosztás. Sorrend: saját → közös → mindenki; az első névvel bíró munkafolyamat érvényes. Ki tehet oda munkafolyamatot, azt a mappa jogai szabályozzák (pl. írási joggal bíró csoport) – adminjog ehhez senkinek sem kell. A `workflows --dirs` mutatja, melyik mappából (user / shared / system) jön egy munkafolyamat.

### Nyomtatási lépés
- **`"paper": "auto"`:** a „méret” oldalkezelésnél a nyomtatási lépés az oldalhoz illő papírt választja, brosúránál két oldalt egymás mellé (A5 → A4). Ha a nyomtatóon nincs illő papír, a hiba felsorolja a létező formátumokat; Nutzennél vagy poszternél világos hiba jön – ott meg kell adni a papírt. Üres `paper` a korábbi szerint működik (a nyomtató alappapírja).

### Egyúttal javítva
- A dokumentumon kívüli oldalmegadások (pl. `pages: "1-2"` egyoldalas PDF-nél) most „a 2. oldal nem létezik …” hibát adnak a „list index out of range” helyett.

## 1.14.2
### Fájl → Tulajdonságok … (Ctrl+D)
- Öt lap:
  - **Fájl:** név, mappa („Mappa megnyitása”, „Útvonal másolása”), méret, módosítva, állapot (mentve / módosítva / csak memóriában / átmeneti). Egyesített, átalakított vagy képekből létrehozott dokumentumoknál „Létrehozva innen:” áll a forrásfájlokkal; eredményeknél „Eredménye …”.
  - **Dokumentum:** PDF-verzió, cím, szerző, téma, kulcsszavak, létrehozva ezzel / PDF ezzel készült, létrehozva / módosítva; titkosítás módszerrel, engedélyezett és tiltott jogokkal; kimeneti profil (Output Intent), rétegek, űrlapmezők, kommentek és pecsétek, könyvjelzők, mellékletek, JavaScript, gyors webes nézet.
  - **Oldalak:** táblázat oldalanként formátummal, tájolással, forgatással, végformátummal és levágással, fölötte a formátumok áttekintése.
  - **Betűtípusok:** név, típus, beágyazott, részlet, oldalak. A be nem ágyazott betűtípusok sárgával kiemeltek.
  - **Ellenőrzés:** hibák, figyelmeztetések és megjegyzések oldalakkal.
- Az ablak azonnal megjelenik; a dokumentumadatokat az elemzőfolyamat olvassa ki, és röviddel utána érkeznek – a program nagy fájloknál sem fagy be. Módosított dokumentumoknál a jelenlegi állapot látszik, nem a lemezen lévő fájl. Az adatok ugyanazok, mint a `passermark-cli inspect`, amely most szintén leszállítja a kiegészítő dokumentumadatokat.

### Parancssor-útmutató (Súgó, német és angol)
- Új fejezetek a munkafolyamatokról (munkafolyamat-mappákkal), a nyomtatásról (finisherekkel), az `inspect`-ről és a külső programok felületéről; kiegészítve a parancsáttekintéssel, új tippekkel és a kilátások fejezetével (figyelő, tervezve az 1.15-höz).
- Minden példa valóban tesztként fut, a bemutatott munkafolyamat-JSON-okkal együtt; csak a nyomtatási példa ellenőrzött, és nem fut le, ha nincs nyomtató beállítva.
- Az útmutató jelenleg németül és angolul létezik; magyar, spanyol és francía továbbra is az angolt mutatja.

## 1.14.1
### Parancssor: nyomtatás
- **`print` lépés a munkafolyamatban:** nyomtató, papír, tálca, média, duplex (`none` | `long` | `short`), szín (`color` | `gray`), példányszám, rendezés és oldaltartomány – ezen felül a nyomtatási párbeszédpanel minden beállítása (Nutzen, brosúra, poszter stb.), a nyomtató admin színprofilja és a nyers illesztőprogram-beállítások közvetlenül. A `dry_run` nem küld semmit, csak mutatja, mit küldene.
- A nyomtatás ugyanazon az úton megy, mint a nyomtatási párbeszédpanelből: automatikus tálcaválasztással és a Windows-gyártói beállításokkal.
- Az értékek illesztőértékként, megjelenő névként vagy az abból egyértelműen kiderülő darabként adhatók; ha valami nem stimmel, a hibaüzenet felsorolja az összes lehetséges értéket.
- A PDF a nyomtatás után változatlan marad – utána tovább dolgozni, menteni vagy más beállításokkal újra nyomtatni. `output` nélkül csak nyomtat.
- **Új parancsok:** `printers` (nyomtatók állapottal és alapértelmezett nyomtatóval) és `caps <nyomtató>` (az illesztőprogram összes beállítása a választásokkal, papírformátumok és mely beállítás felelős a papírért, tálcáért, médiáért, duplexért, színért, kimeneti tálcáért és a finisherekért – tűzés, lyukasztás, hajtás, középtűzés, vágás, eltolás).
- Belsőleg: a nyomtatási munkamenet most Qt nélkül él a `pdfdruck/session.py`-ban, hogy a CLI használhassa; a program továbbra is a `gui/common.py`-on keresztül kapja.
- Tesztcsomag: a 30-as és 31-es munkafolyamat próbaütés (`dry_run`), és részt vesz a „minden teszt futtatásában”; a külön `ablaeufe-echt-drucken/` mappában két munkafolyamat van, amelyek ténylegesen nyomtatnak (automatikusan nem futnak).

## 1.14.0
### Parancssor: munkafolyamatok
- **Több feladat egymás után, verziózott JSON-fájlként** („munkafolyamat", formátumverzió 1): a lépések egymás után futnak, mindegyik az előző lépés eredményén dolgozik. A kimenet csak akkor íródik ki, ha minden sikerült.
- **Új parancsok:** `run` (munkafolyamat futtatása, több bemenettel is – a képek és Office-fájlok előbb átalakítva egyesülnek a PDF-ekkel), `check` (ellenőrzés futtatás nélkül, egyszerre az összes hibával), `schema` (a munkafolyamatfájl vagy egy feladat JSON-sémája), `inspect` (dokumentuminformációk: oldalak, formátumok, végformatum/levágás, előellenőrzési leletek – `--check`-kel), `version --json` (verzió, API- és formátumverzió, elérhető feladatok).
- **Változók** a kimeneti útvonalban: `${…}` a `--var`-ból; beépítve `${input}`, `${dir}`, `${stem}`, `${date}` és `${workflow_dir}`.
- **Az elírás hiba:** az ismeretlen beállítások és rossz típusok jelzése történik, semmi nem esik vissza némán egy alapértékre.
- **Külső programoknak:** stabil JSON-események (`start` → `step` → `progress` → `step_done` → `done`) és rögzített hibakódok (`usage`, `not_found`, `invalid`, `failed`, `cancelled`) lépéssel és feladattal; az API- és formátumverzió a `version --json` kimenetében. A felület a [docs/cli-api.md](docs/cli-api.md) fájlban van dokumentálva (angolul, német összefoglalóval) – a külső programok kötelező szerződése, minden README-ből hivatkozva.

## 1.13.2
### Nyomtatási párbeszédpanel: előnézet a háttérben
- **Várakozás nélküli előnézet:** a lap felépítése és rajzolása most a renderfolyamatban történik – az ablak nem vár rá többé. Egy nagy fájllal az előnézet 0,001 s-ot vesz igénybe a főablakban, korábban akár 6 s-os blokkolások helyett. Ha valami változik, miközben még tart a számítás, csak a legutolsó állapot kerül végigrajzolásra.
- A várakozás marad: az előnézet így is csak 2–5 s múlva készül el, mert maga az oldal megrajzolása ennyi ideig tart. Az ablak ez alatt is kezelhető marad.
- **Több példány (pl. step & repeat):** az oldal csak egyszer renderelődik, nem példányonként – kb. kétszer gyorsabb. A kép minimálisan eltér, mert raszterkép; csak nagyon finom mintázatoknál látszik enyhe moiré. A nyomtatás továbbra is az eredetiből történik.
- **Több példány nélkül** az előnézet pixelre azonos a korábbival (összehasonlítva: egyoldalas, 9 az 1-en, brosúra, nyomdai ívek és duplex).
- **Végformatum/levágás** most az oldaladatokból jön, az oldalak betöltése nélkül – az értékek ugyanazok, mint korábban.
- **Íváttekintés** szintén a háttérben számolódik.
- **Még mindig a főablakban:** a „Brosúra nyomdai ívekként” átváltása még kb. 0,9 s-ot vesz igénybe; a nyomdai ívek előállítása nem került ki.
- **Oldalnézet:** a nagy oldal képek zoomoláskor azonnal durván átméreteződnek, a tiszta kép a háttérben érkezik utána. Az oldal kép felső korlása változatlanul 16 megapixel.

### Egyesítés Windowson
- **Egy ablak:** ha egyszerre több fájl érkezik, mind ugyanabba az ablakba kerül. 12 egyidejűleg indított hívással tesztelve: 1 ablak, 12 fájl, név szerint rendezve.
- **Új gombok:** „Mappa hozzáadása …”, fel/le mozgatás és „Rendezés név szerint”. A fájlok be is húzhatók; az ablak mutatja, hány van bent.
- **Sok tervhez:** a legjobb a „Küldés → Passermark – egyesítés” – ez egyszerre adja át az összes fájlt, és első indításkor egyszer hozza létre. Alternatívaként a teljes mappa hozzáadása az ablakban.
- **Oldalsáv:** a kijelölt oldalak áthelyezhetők. A sárga sáv mutatja, hová kerülnek; a szélén az oldalsáv automatikusan továbbgörget.

## 1.13.1
### Sebességjavítás
- Kisebb sebességjavulások az új nézetben (renderelés).

## 1.13.0
### Gyorsabb nézet (renderelés-átvizsgálás)
- **Renderelés külön folyamatban:** az oldalokat egy háttérfolyamat rendereli (`passermark-cli render-server`); a felület sosem vár rá. Egyszerre mindig csak egy kérés van útban – gyors lapozásnál nem halmozódnak az elavult kérések. Ha a folyamat összeomlik, újraindul; ha egyáltalán nem indul (vagy a PDF jelszóval védett), a nézet a programon belül renderel, mint régen.
- **Egy oldal kép oldalanként:** minden oldal egyszer, kb. dupla nézetméretben renderelődik; az ez alatti zoomszintek és a miniatűrök csak átméretezéssel készülnek belőle. Egy oldal képei tehát egyszer bontódnak ki – zoomszintenként és miniatűrenként külön helyett.
- **Erős zoom csak a látható részt rendereli,** pixel pontosan elforgatott nézetben is. 400 %-nál az oldal röviden életlen, majd éles (korábban felnagyított és életlen maradt).
- **Ugyanarra a fájlba mentés Windowson is megy:** a fájl a memóriába olvasódik és lemezre szabadon marad.
- **Szerkesztő mód:** húzás közben az objektum félig átlátszóan fut vele; alkalmazás után a régi képek helyőrzőként maradnak és a háttérben megújulnak, először a szerkesztett oldal. Korábban minden elfehéredett, és az összes miniatűrt a főablakban renderelték újra.
- **Az automatikus ellenőrzés a változatlan fájlokat közvetlenül olvassa** – megnyitáskor elmarad az újmentés a főablakban.
- Hiba beszűkítése: `PASSERMARK_RENDER=local` beállítással minden úgy működik, mint előtte – így gyorsan kiderül, hogy az új renderfolyamat-e az ok.
- Ismert korlát: objektum elengedése szerkesztő módban nehéz oldalakon még kb. 1 s (a biztonsági ellenőrzés hasonlítja össze az oldalt előtte és utána). Több oldalon használt elem egy módosítással mindenhol változhat, ezért szerkesztés után az összes oldal a háttérben újra renderelődik, először a szerkesztett.

## 1.12.6
### Előellenőrzés (preflight) módosítások
- Kis módosítások a „Fájlméret csökkentése" (`shrink`) funkción és az előellenőrzéseken; fordítások kiegészítve; a CLI-kézikönyv (DE/EN) frissítve.

## 1.12.5
### Licencek
- A telepítő és az AppImage mostantól minden harmadik félre vonatkozó licencmegjegyzést tartalmaz (Python-csomagok, Qt LGPL-3.0, Ghostscript AGPL-3.0 forráshivatkozással, csomagolt rendszerkönyvtárak), megtekinthetők az új Súgó → Licencek menüben.
- README-k: új szakasz a harmadik felek licenceiről, a forráskód kérésre elérhető.
### Dokumentáció
- A CLI-kézikönyv (DE/EN) frissült a `shrink` és a `flatten_softmask` paranccsal.

## 1.12.4
### Fájlméret csökkentése (új)
- Elérhető a „Fájlméret" fülről vagy a Dokumentum → „Fájlméret csökkentése…" menüből, olyan fájloknál is, amelyek nincsenek túl nagyként megjelölve.
- Minden intézkedés külön be- és kikapcsolható:
  - **Veszteségmentes, alapértelmezetten bekapcsolva:** újraírás (a régi mentett verziókat eldobja), nem használt erőforrások eltávolítása, duplikátumok egyesítése (betűtípusok, képek, ICC-profilok), szerkesztési adatok és miniatűrök eltávolítása, képek veszteségmentes újrakomprimálása (a JPEG körüli ZIP-et is eltávolítja, ha kisebb lesz tőle).
  - **Alapértelmezetten kikapcsolva:** 16 → 8 bit, mellékletek eltávolítása, rejtett rétegek tartalmának eltávolítása.
  - **Opcionális lemintázás:** 300/240/150/100 dpi-re küszöbbel és JPEG-minőséggel, a legnagyobb elhelyezésnél mérve. A soft maszkok együtt skálázódnak.
- Az eredmény új ablakban nyílik meg, az eredet változatlan marad. Ha az eredmény nem kisebb, a fájl marad, ahogy van.
- CLI: `passermark-cli shrink in.pdf out.pdf [--set downsample=true --set target_dpi=150 …]`
- Példa: egy 34 MB-os fájl a 90-szer beágyazott, azonos CMYK-profillal 0,5 MB-ra csökkent, pixelre azonosan.

## 1.12.3
### Előellenőrzés (preflight)
- **Új fül „Fájlméret":** megmutatja, hová mennek a bájtok: képek, betűtípusok, színprofilok, Illustrator-/Photoshop-szerkesztési adatok, miniatűrök, mellékletek, oldaltartalom.
  - Felsorolja továbbá a régi mentett verziókat, a duplikátumokat és a legnagyobb képeket effektív dpi-jükkel.
  - Figyelmeztet a nagyon nagy fájlokra (A4-es felületenként több mint 20 MB) és a nagy duplikátumokra.

## 1.12.2
### Előellenőrzés (preflight)
- **Átlátszó átmenetek (soft mask a mintában):** felismerhetők és javíthatók. Néhány RIP/plotter fekete felültként nyomtatja őket, amely letakarja az alatta lévő képeket. Az új javítás „Átlátszó átmenetek képpé alakítása (300 dpi)" csak az érintett átmeneteket rendereli, az alatta lévőkkel együtt, fedő képként. A felül lévő szöveg és vektorok sértetlenek maradnak. Ghostscript nem szükséges.
- **HDR-fotók (gain map):** a mobilos HDR-fotó, amely mindkét képpel megnyitva volt, most felismerésre kerül az ellenőrzésben. Javítás: „HDR-segédlapok eltávolítása …", választható mérettel és opcionális gain-map-egyesítéssel.
- **Új fül „Képek és színek":**
  - Színtér kép és oldal szerint (RGB, CMYK, szürkeárnyalat, direkt színek), a pontos ICC-profilnévvel és a kimeneti színtérrel (output intent).
  - Effektív felbontás elhelyezésenként, többször használt vagy űrlapokon (XObjectek) belüli képeknél is.
  - Ajánlott legnagyobb méret 300 és 150 dpi-nél, valamint az oldalankénti maximális méretezés.
  - Figyelmeztetések alacsony felbontásnál, információk RGB-tartalomról és direkt színekről.

## 1.12.1
- **Szerkesztés: több objektum és sor egyszerre.** A „Méretezés / mozgatás …”, „Objektum törlése”,
  „Alkalmaz” (betűtípus és méret) és „Sor törlése” most az összes kiválasztott objektumra vagy
  sorra hat, nem csak egyre. Több sor kijelölésekor a szövegmező zárolva van – szöveget csak egy
  sornál lehet változtatni
- **Szerkesztés: szín módosítása.** Új „Szín …” gomb szövegsorokhoz és vektorobjektumokhoz,
  választhatóan CMYK (alapértelmezés, nyomdához) vagy RGB; vektoroknál a kitöltés és a körvonal
  külön-külön állítható. A 0/0/0/100 feketéje tiszta fekete marad. A szín közvetlenül az oldal
  tartalmában kerül beállításra – a kijelölésen kívül minden érintetlen marad, azok az objektumok
  is, amelyek csak örökölték a színüket
- **Szerkesztés: áttekintés.** A lapok darabszámot mutatnak („Szöveg (12)”, „Objektumok (40)”); az
  „Objektumok” lapon vektorokra vagy képekre szűrhető a lista, típusonkénti darabszámmal. Aktív
  szűrőnél az oldalra kattintás csak az adott típust jelöli ki
- **HDR telefonfotók (iPhone, Android) felismerése.** Az ilyen JPG-k a fotó mellett szürke
  fényerő-térképet tartalmaznak a HDR-kijelzőkhöz. Korábban ebből más méretű második lap lett –
  hibás színekkel a plotternél. Most nyitáskor figyelmeztetés jelenik meg; a „Javítás” egy lapot
  ad az változatlan fotóval, a méret választható (mint a kiegészítő kép, vagy ahogy a fotóban
  tárolva van). A fényerő-térképet szükség szerint be lehet számítani. Rákérdezés nélkül (parancssor,
  közvetlen nyomtatás) automatikus a javítás
- **Javítva: ív-szöveg betűmérete.** A módosítás után a lista továbbra is a régi méretet mutatta,
  és minden további módosítás újra nagyított (24 → 36 → 54 pt). Most a tényleges méret jelenik meg;
  a kevés betűt tartalmazó rövid ívek is körív-szövegként ismerődnek fel. A változtatás nélküli
  „Alkalmaz” érintetlenül hagyja az oldalt
- **Javítva: Z-sorrend.** A legfelső objektumon az „egy lépés előre” tévesen „az oldal szerkezete
  nem ismerhető fel” hibát jelzett – most egyszerűen minden marad, ahogy van
- **Javítva: szöveg egérrel húzása** néhány PDF-nél (pl. Chrome-ból) hibaüzenettel megszakadt
- Fordítások kiegészítve a haszon-elrendezéshez a nyomtatási párbeszédablakban (angol, magyar,
  spanyol, francia)

## 1.11.3
- **VDP-párbeszédablak felfrissítve.** A változó adatok ugyanúgy néznek ki, mint a nyomtatási
  párbeszédablak: négy számozott, összecsukható szakasz (mezők, adatok, számozás, kimenet),
  felül pedig egy összecsukott „Útmutató”. A mezőmagyarázatok most tooltipként élnek, és csak az
  új „Súgószövegek megjelenítése” kapcsolóval jelennek meg a mező alatt. Az elavult kimeneti
  útmutató most a nyomtatási párbeszédablak sorrendjére mutat (Haszonminták, „Minden haszonra a
  következő oldal”). A CollapsibleSection widget közösen a common.py-ban él.
- **Nyomtatási párbeszédpanel fülek nélkül.** A fenti módválasztó („Mit nyomtassunk?") egyetlen,
  folytonos oszlopban vezet végig a párbeszédpanelen: preset, mód, módpanel, skálázás („Hogyan
  az ívre?"), vágójel, papír/kimenet, finisher, színkezelés. A korábbi fül-navigáció megszűnt.
- **A Step & Repeat saját mód.** A „Nutzen" a többi mód mellett áll az választóban (egyedi ívek,
  több íven, füzet, poszter) – a többi módhoz hasonló magyarázó szöveggel. A régi jelölőnégyzetet a
  mód-gomb váltotta ki; a Nutzen-panel ott jelenik meg, ahol a többi módpanel.
- **„Hogyan az ívre?"** a skálázás és a tájolás most egy csoport: illesztés/eredeti méret/kicsinyítés/
  egyéni, forgatás, automatikus forgatás, középre igazítás, margók. A skálázásválasztás minden
  nyomtatási módban látható és hatásos: illesztés = mód-alapérték, eredeti méret/kicsinyítés/egyéni
  felülírja a mód skálázását – a módmezők (kachel-skálázás, Nutzen-mérték, poszter) megmaradnak.
- **Tükrözés és meghajtó-beállítások összecsukhatók.** Mindkét szakasz jól látható címmel megmarad,
  és csak szükség esetén nyitható ki – minden beállítás változatlanul.
- **Füzetkötés: „Standard" először.** A klasszikus gerinctűzés („minden ív egymásba, egyszeri
  behajtás") a „Standard" néven vezeti a kötésmód-listát – az „ív művenként" számláló csak a
  „Csoportos ívműveknél" jelenik meg, így nem sugallhat értelmetlen beállítást.
- **Egységes összecsukható szakaszok.** Az új oszlop minden blokkja – preset, módválasztó
  („Mit nyomtassunk?"), „Hogyan az íre?", vágójel, papír/kimenet, finisher, színkezelés, tükrözés,
  meghajtó – azonos méretű, összecsukható címsort kap. A mód-gombok egymás alatt állnak, így minden
  felirat olvasható maradt; a módpanel a látható mód méretére zsugorodik (nincs üres hely). A Nutzen
  módból bármikor más módra váltható.
- **Fordítások:** 26 új/kiegészített üzenet nyelvenként (EN/DE/ES/FR/HU); az ES/FR/HU/EN
  üzenetkatalógusokból hiányzó 1.11.1-sztringek utánapótlása. A régi presetek teljesen kompatibilisek
  maradnak (size/multiple/sr handling továbbra is betölt).

## 1.11.2
- **2. lépés: az ív újra montírozása.** Az elkészült 1. lépés ív másodszor is egy szabadon választott
  célformátumra kerül (eszközformátumok vagy saját méretek mm-ben) – sorról sorra, mindig középre, a
  tartalom változatlanul; az eredmény gombbal új dokumentumként adható ki (új lap), az előnézet az
  1. lépéshez hasonlóan mutatja, és a párbeszédablak ezután bezárul. Az 1. lépés elfordítása és tájolása
  a 2. lépésre is érvényes. Rács: 0 × 0 = automatikus (amennyi csak fér).
- **Meglévő vágójelölések használata.** Vágott formátumú (TrimBox) dokumentumoknál a haszonmintablokk
  külső oldalai a dokumentum valódi szélét mutatják – a meglévő vágójelölések láthatóak maradnak; a saját
  jelölések továbbra is jelölőnégyzettel kapcsolhatók be.
- **A rács pontos montírozása.** Egy definiált rács (pl. 3 × 3) az 1. és a 2. lépésben is pontos marad –
  ha nem fér az ívre, szimmetrikusan a szélén levágásra kerül figyelmeztetéssel, sosem szakad meg.
- **Margók nélkül tervezett célformátum:** pl. két A4-es ív az 1. lépésből tisztán fér egy A3-ra.
- Az 1. lépés nyomtatási útvonala és tájolása változatlan marad.

## 1.11.1
- **Egyedi formátumok: csak «Mentés PDF-ként».** A saját formátumok többé nem kerülnek elküldésre a nyomtatóknak –
  a Windows-illesztők és spoolerek gyakran nem fogadják el az egyedi méreteket (üres lapok, megszakítások);
  «Mentés PDF-ként» (★) esetén továbbra is teljesen használhatók
- **Vágás: két új mód.** „Szélek levágása”: a lap levágása mind a négy oldalon mm-ben, célformátum nélkül;
  „Fehér tér eltávolítása”: felismeri a látható tartalmat (JPEG-zajjal együtt), az új lapméret a tartalomkeret
  ± margóból adódik (negatív is lehet), a tartalom 1:1 marad (csak eltolva)

## 1.11.0
- **Változó adatok – ablakok (oldalcsoportok).** Több oldalas sablonoknál minden mező egy ablakhoz tartozik
  (pl. „elölapok (név), hátlapok (QR-kód)”); az ablakok létrehozhatók, átnevezhetők és eltávolíthatók –
  mezőik ekkor az első ablakba kerülnek. Oldalkiválasztás ablakonként: minden oldal, páratlan (elölapok),
  páros (hátlapok) vagy tartományok („1,3-5 vagy páratlan 1-50”); saját kiválasztás nélkül a „minden oldal”
  alapréteg érvényes. Rekord-elosztás „lapról lapra” (először az összes oldal az 1. rekorddal) vagy
  „oldalról oldalra” (először az 1. oldal az összes rekorddal); kijelzés „{0} rekord → {1} oldal”, figyelmeztetés
  „– {0} oldal ablak nélkül!”
- **VDP-előnézet:** vágott formátum zöld, vérzés piros; állítható belső keret (segédvonal) a kettő között
- **„aktuális / összesen” oldaljelző** az eszközsávban; oldalszám beírása és Enter – azonnali ugrás
- **Vonalzók, mérés és vágott-formátum-megjelenítés állandóan a fő eszközsávban** – minden munkaterületen
- **Vágott formátum és vérzés a fő nézetben:** belső határvonal (vágott formátum) zöld, vérzés diszkrét piros
  pontvonalként teljes piros felület helyett
- **Mérés illesztéssel:** Control lenyomva a célkereszt mágnesesen illeszkedik a vágó- és belső vonalakhoz
  (oldalszél, vágott formátum, vérzés), képszélekhez és vektorvonalakhoz – szövegre soha. Az előnézeti
  célkeresett addig tapad az élhez, amíg az egér határozottan el nem húzza; a Shift továbbra is
  vízszintes/függőleges/45°-ra zárol

## 1.10.7
- **CutContour: alapformák számítás nélkül.** Új elhelyezés „A végformára (számítás nélkül)”: téglalap,
  lekerekített téglalap, kör … közvetlenül a végformára kerülnek (TrimBox, egyébként az oldalra) – nincs
  renderelés, nincs motívumfelismerés, nincsenek munkafolyamatok, másodperc törtderekében. A távolság, a
  méret, az eltolás és az egérrel húzás a megszokott módon működik. Számítás csak „Kontúr” esetén vagy ha a
  forma a motívum köré illetve objektumonként kerül. Parancssor: `--set fit=trim`
- **Alapértelmezés a CutContourban:** téglalap a végformára (amíg nincsenek tárolt, egyéni utoljára használt
  beállítások)

## 1.10.6
- **Windows javítás: a CutContour 0 %-nál elakadt** (az 1.10.5 óta). A parancssori kimenet UTF-8-ra
  váltását visszavontuk; a „Lapok felosztása” javítás megmarad (az állapotüzenetek tisztán ASCII-ben)
- CutContour: nincs több hiba, ha az ablak bezárásakor még utolér egy előnézeti számítás
  („expected LP_struct_fpdf_document_t … NoneType”)

## 1.10.5
- **Windows javítás:** a „Lapok felosztása” (és minden olyan feladat, melynek üzenete olyan karaktert tartalmaz, mint az „→”) a
  `UnicodeEncodeError … cp1252` hibával megszakadt. A parancssor most maga állítja át a kimenetét UTF-8-ra, a
  felhasználói felület felé menő állapotüzenetek tisztán ASCII-ben
- `SECURITY.md`, `CONTRIBUTING.md` és a GitHub-sablonok hibajelentésekhez és javaslatokhoz a csomagban

## 1.10.4
- Kétnyelvű README: `README.md` (angol) és `README.de.md` (német), naprakészen (lapok felosztása, változó
  adatok, adatok rögzítése, a parancssor összes feladata), a projekt állapotára vonatkozó megjegyzéssel
- Példakonfiguráció `data/defaults.example.json` semleges nyomtatónevekkel

## 1.10.3
- **Lapok felosztása jobb egérgombbal:** lapok kijelölése az oldalsávban → jobb egérgomb → **Felosztás** →
  „Felezés függőlegesen” / „Felezés vízszintesen” – azonnal, csak a kijelölt lapokon, összehasonlító lap
  nélkül. A „Rács / további beállítások …” megnyitja a párbeszédablakot előre beállított kijelöléssel

## 1.10.2
- **Változó adatok – elő és hátlap:** új „Lapok rekordonként” (a 2. alatt): 2 = 1+2. lap → 1. rekord, 3+4 →
  2. rekord … – függetlenül attól, hogy a sablon 2 oldalas vagy már az összes kártyát tartalmazza (pl. 200 lap
  100 névjegykártyához). A „Csak ezeken a lapokon” mezők most ismerik a **páratlan** és **páros**
  lapokat, tartományokkal is kombinálva („páratlan 1-50”). 7. példa: névjegykárlya névvel elöl és QR-névjegykártyával hátul
- **További változók:** {{datum}}, {{zeit}}, {{jahr}}, {{monat}}, {{tag}}, {{wochentag}}, {{kw}},
  {{datum_iso}}, {{datum:FORMAT}}, {{seite}}, {{seiten}}, {{vorlagenseite}}, {{datensatz}},
  {{datensaetze}}, {{datei}}, {{zufall}}, {{zufall:N}}, {{code:N}}, {{uuid}}. A tartalom melletti **?**
  gomb mindegyiket megjeleníti példaértékkel, dupla kattintással beszúrható. Az azonos nevű CSV-oszlopok
  elsőbbséget élveznek
- Egy oszlopra duplán kattintva az változatlan {{nr}} **cseréje** történik, nem eléhelyezése
- **Lapok felosztása** (Lapok → Lapok felosztása …, Szerkesztés munkaterület): felezés függőlegesen/
  vízszintesen vagy rács, összes/jelenlegi/kijelölt lap vagy tartomány, csak terjedelmek, sorrend
  jobbról→balra; a vágási vonalak előnézetével. **Terjedelmek felosztása** egy kattintással a hibásan
  exportált füzetekhez. Veszteségmentes (a tartalom nem kerül másolásra vagy raszterezésre), a forgatott
  lapok úgy, ahogy látod őket; végformán belül van a felosztás, a levágás (Anschnitt) kívül marad.
  Parancssor: `split` feladat
- **Oldalsáv:** a miniatűrök együtt forognak a „Nézet forgatása balra/jobbra” funkcióval
- **Javítva: a kívülről megnyitás zárt ablakba került** (Windows, jobb egérgomb/dupla kattintás, miközben
  egy ablakban egy eszköz nyitva van) – most saját ablakba. Ok: a megnyitás az üres kezdőablakban láthatatlan
  üres fület hagyott hátra; most maga az üres ablak használatos. A zárt ablak eredményei is saját ablakban
  nyílnak meg

## 1.10.1
- **Saját CSV más oszlopnevekkel, közvetlenül:** Változó adatok → CSV megnyitása felismeri, mihez illik a
  táblázat („A táblázat illik: QR – névjegykárlya”), a **Illeszkedő mező létrehozása** létrehozza a QR-kódot
  ezzel a típussal. Az oszlopok automatikusan hozzárendelésre kerülnek – angol, magyar, spanyol, francia
  nevek és az **Outlook, Google és Thunderbird** kapcsolatexportjainak fejlécei is. A CSV változatlan marad
- **Oszlopok hozzárendelése …** a QR-mezőben típussal: oszlop választása adatonként, „üresen hagyás” vagy
  automatikus; a kész tartalom előnézetével. A típus alatt áll, mi honnan jön és mi hiányzik. A hozzárendelés
  a presetben tárolódik (`qr_map`) és a parancssoron is érvényes
- Adatok rögzítése: a idegen nevű CSV nem kap többé dupla oszlopokat; a fejléc mutatja a hozzárendelést
  („First Name → Vorname”). A `datencheck` szintén felismeri az idegen oszlopneveket
- Példamappa: `kontakte-outlook.csv` (így néz ki egy Outlook-export); az útmutató kiegészítve a „Saját CSV
  más oszlopnevekkel” résszel

## 1.10.0
- **Adatok rögzítése** (Változó adatok munkaterület, Dokumentummanipuláció menü vagy a Változó adatok
  párbeszédablakban a 2. alatt): az adattáblázat közvetlenül a Passermarkban hozható létre. Típusonként a
  megfelelő oszlopok – **QR-névjegykárlya (vCard), WLAN-hozzáférés, e-mail, webcím, hívás, SMS, időpont,
  helyszín**, szabad QR-szöveg, **Code 128**, **EAN-13**, szöveg saját oszlopokkal. Minden sor azonnali
  ellenőrzésen megy át (kötelező adatok, EAN-ellenőrző szám, umlautok a Code 128-ban, dátum …), jobbra a
  kiválasztott sor kész kódja. Beszúrás Excelből Ctrl+V-vel, sorok duplikálása, oszlop kitöltése
  számsorral (a sorokat is létrehozza), saját oszlopok. Mentés CSV-ként (UTF-8 BOM-mal, pontosvesszővel – az
  Excel helyesen olvassa az umlautokat)
- A **„Használat változó adatokban”** átveszi a táblázatot adatforrásként és létrehozza a megfelelő mezőt
- **QR-mező „QR-kód típusa”:** a tartalom beírt módon vagy a táblaoszlopokból összeállítva (vCard, WLAN,
  mailto, tel, SMS, időpont, geo). A CSV olvasható marad; a Passermark a kódtartalmat a létrehozáskor
  építi fel
- **Csendes zóna:** a QR-kód és a Code 128 most fehér szegéllyel rendelkezik a mezőben (kikapcsolható).
  Nélküle a más tartalomhoz közeli kódok rosszul olvashatók voltak. *Meglévő presetek: a QR-kód ettől kicsit
  kisebb lesz a mezőben*
- **A 13 számjegyű, hibás ellenőrző számú EAN-13 most hiba** (a helyes számmal az üzenetben) – korábban az
  utolsó számjegy csöndben cserélt
- Parancssor: `datenarten`, `datenvorlage <típus> [fájl.csv]`, `datencheck <fájl.csv> [típus]` (1-es
  visszatérési kód problémáknál); a presetben QR-mezőnként `qr_type`
- 5. (névjegykárlya kapcsolatlistából) és 6. (WLAN-hozzáférés) példa; a „Változó adatok” útmutató új
  „Adatok rögzítése” fejezettel, a CLI-útmutató kiegészítve
- A tesztek most valóban visszabeolvassák a létrehozott kódokat: QR és EAN-13 OpenCV-vel (ha telepítve), a
  Code 128 saját olvasóval, ellenőrző összeggel
- Javítva: a változó adatok az elosztás kiválasztása nélkül „rekordonként a teljes dokumentum másolatát”
  használták a „minden lapon a következő rekord” helyett







