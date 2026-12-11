# Suunnitelma: uusien pelaajien lisääminen sivulle

**Toteutettu 11.12.2026** (Asta Liedes lisätty): vaiheet 1, 3, 4, 5, 6 ja 7. Vaihetta 2 (arkistoa edeltävät pelit)
ei tarvittu, koska pelaajasivut ulottuvat kauteen 1995–96 asti ja Astan summat täsmäsivät. Ohje: README.md.

Tilanne 11.12.2026. Sivu on rakennettu kahdelle pelaajalle (Mika Kalho ja Marko Lunden). Tämä suunnitelma
kertoo, miten sivu muutetaan toimimaan millä tahansa pelaajamäärällä niin, että uuden pelaajan lisääminen
on jatkossa yksi rivi asetustiedostoon.

## 1. Tavoite

- Uusi pelaaja lisätään yhteen asetustiedostoon, ja seuraava viikkopäivitys tuo hänen tilastonsa sivulle.
- Jokainen kaveri saa oman linkin, joka avaa sivun hänen tilastoillaan, esim.
  `https://mikakalho.github.io/PP_Pool/?p=virtanen`.
- Sivu pysyy yhtenä tiedostona, toimii puhelimella ja säilyy luettavana, vaikka pelaajia olisi 10.

Rajaus: joukkueiden lisääminen on jo nyt helppoa (`TEAMS` molemmissa skripteissä). Sekin siirretään samaan
asetustiedostoon, mutta joukkueosion rakenne ei muutu.

## 2. Nykytila: mikä on sidottu kahteen pelaajaan

| Paikka | Mitä on kovakoodattu |
|---|---|
| `scripts/scrape.py` | `PLAYERS`-lista (helppo: lisäys toimii jo) |
| `scripts/build.py` | `PLAYERS`-lista; "Kalho + Lunden samassa ottelussa" -kaksikkotilasto nimillä |
| `site/template.html` | `P=[kalho, lunden]`, `K`/`L`-muuttujat, kaksi väriä (`--k`, `--l`), otsikot ja tekstit nimillä ("Kalho nousee sijalle…", "Ratkaisuerissä Kalho X %, Lunden Y %"), kahden napin pelaajavalinta, kaksi käyrää, korostusrivit taulukoissa (`me`/`me2`), Kalhon voittoputken kaavioteksti |
| `tests/devices.js` | olettaa pelaajat `kalho` ja `lunden` |

Datan keräys ja tarkistus toimivat jo mille tahansa pelaajalle. Työ on pääosin sivupohjassa.

## 3. Ratkaisu

### 3.1 Yksi asetustiedosto

Uusi tiedosto `config.json`, jota keräys, laskenta ja sivu lukevat:

```json
{
  "players": [
    {"name": "Kalho Mika",  "key": "kalho",  "ball": 1},
    {"name": "Lunden Marko","key": "lunden", "ball": 3},
    {"name": "Virtanen Ville","key": "virtanen", "ball": 2}
  ],
  "teams": [
    {"key": "ppp2",    "name": "PPP 2",           "aliases": ["PPP 2"]},
    {"key": "looneys", "name": "PP Pool Looneys", "aliases": ["PP Pool Looneys"]},
    {"key": "pahat",   "name": "PP Pahat",        "aliases": ["PP Pahatar", "PP Pahat"]}
  ],
  "default": ["kalho", "lunden"]
}
```

- `name` kirjoitetaan täsmälleen kuten liigan sivuilla (sukunimi ensin). Huom: samannimisiä on (esim. Lunden
  Mika ja Lunden Marko), joten nimen on oltava tarkka.
- `ball` = biljardipallon numero, josta väri tulee (ks. 3.4).
- `default` = pelaajat, jotka näytetään ilman `?p=`-parametria.

### 3.2 Pelaajavalitsin

Sivun yläosaan (navigaation alle) tulee rivi pelaajapalloja. Valinta ohjaa koko sivua:

- **Yksi tai kaksi valittuna** (oletus): sivu näyttää kuten nyt, eli kaksi korttia rinnakkain.
- **Yksi valittuna** (oma linkki `?p=virtanen`): kortit yhdelle pelaajalle, otsikko hänen merkkipaalustaan.
- Valinta tallentuu osoitteeseen (`?p=kalho,virtanen`), joten näkymän voi jakaa linkkinä.
- Enintään kaksi kerrallaan vertailuun. Kolme rinnakkaista korttia ei mahdu puhelimelle järkevästi.

### 3.3 Osiot yksi kerrallaan

| Osio | Muutos |
|---|---|
| Otsikko ja tunnusluvut | Otsikko valitaan valittujen pelaajien kiinnostavimmasta paalusta tai putkesta (nykyinen logiikka, mutta pelaajalistan yli). Tunnusluvut valituille. |
| Urakäyrä | Kaikki pelaajat ohuina harmaina viivoina, valitut omalla värillään ja paksuina. Nimilappu vain valituille, jotta oikea reuna ei täyty. Kaavion korostusteksti (pisin putki) valitun pelaajan mukaan. |
| Merkkipaalut | Kaikkien pelaajien paalut; suodatin "valitut / kaikki". Pallo kertoo kenen paalu. |
| Kausi kaudelta | Valittujen kortit (1–2). |
| Vastustajat | Nykyiset napit korvautuvat pelaajavalitsimella. Uusi lisä: "keskinäiset pelit", jos kaksi valittua pelaajaa on pelannut toisiaan vastaan. |
| Hermot | Valittujen kortit; otsikko "Ratkaisuerissä A X %, B Y %" valituista. |
| Joukkueet | Ennallaan. Korostusrivit kaikille seurattaville pelaajille heidän värillään. Kaksikkotilasto ("samassa ottelussa") lasketaan valituille kahdelle, jos he ovat pelanneet samassa joukkueessa. |
| Cupit | Valittujen pelaajien cup-kortit. |
| Maratontaulukko | Kärki ennallaan, alle kaikki seurattavat pelaajat korostettuna. Otsikko valitun pelaajan noususta. |

### 3.4 Värit: biljardipallot

Jokainen pelaaja saa biljardipallon värin. Värit valitaan niin, että ne erottuvat vihreällä pohjalla ja
toisistaan; vihreä (6) ja tummanpunainen (7) jätetään pois, koska ne katoavat pöytään.

| Pallo | Väri | Kenelle |
|---|---|---|
| 1 | keltainen `#f5c84c` | Kalho (nykyinen) |
| 3 | koralli `#ff8a6e` | Lunden (nykyinen) |
| 2 | sininen `#7fb2ff` | |
| 4 | violetti `#c7a2ff` | |
| 5 | oranssi `#ffad5c` | |
| 9 | valkoinen + keltainen raita (piirretään raitana) | |
| 10 | valkoinen + sininen raita | |

Raidalliset pallot (9–15) antavat lisää värejä yli viidelle pelaajalle; alle 10 pelaajalle värejä riittää. Värit tarkistetaan kontrastin ja
värisokeuden kannalta ennen käyttöönottoa (dataviz-ohjeen tarkistin).

### 3.5 Pelaajat, joiden ura alkaa ennen verkkoarkistoa

Verkkoarkisto alkaa kaudesta 2001–02, mutta maratontaulukko kattaa vuodet 1990–2025. Pitkän uran
pelaajalta osa peleistä puuttuu arkistosta, ja nykyinen tarkistus keskeyttäisi rakentamisen, koska summat
eivät täsmää.

Ratkaisu: laskenta erottaa "arkistoa edeltävän osuuden" = maratontaulukon summat miinus arkistosta kerätyt
pelit (pelit, voitot, erät, kaudet). Osuus lisätään uran kokonaislukuihin ja merkkipaaluihin, ja sivulla
mainitaan "lisäksi N peliä ennen vuotta 2001, joista ei ole pelikohtaisia tietoja". Putket, vastustajat
ja kausipallot lasketaan vain arkiston peleistä. Tarkistus muuttuu: osuus ei saa olla negatiivinen, ja
arkistoa edeltävien kausien määrän on täsmättävä.

### 3.6 Koko ja nopeus

Yksi pelaaja lisää dataa noin 25–35 kt (Kalho 32 kt, Lunden 27 kt) ja esirenderöityyn tiedostoon
suunnilleen saman verran. Kymmenellä pelaajalla sivu on noin 0,5–0,6 Mt, mikä on puhelimellekin kevyt.
Esirenderöinti tehdään oletusnäkymälle; muiden pelaajien näkymät piirtyvät selaimessa.

Keräys kestää ensimmäisellä kerralla noin 1–2 minuuttia uutta pelaajaa kohden (kausisivut), sen jälkeen
välimuisti hoitaa päättyneet kaudet.

## 4. Työvaiheet

| # | Vaihe | Arvio |
|---|---|---|
| 1 | `config.json`; scrape.py ja build.py lukevat sen. Kaksikkotilasto ja korostukset yleisiksi. | pieni |
| 2 | Arkistoa edeltävä osuus (3.5) ja uusi tarkistus | pieni–keskikokoinen |
| 3 | Sivupohja: `P`-lista ja värit datasta, `K`/`L`-viittaukset pois, tekstit pelaajalistan mukaan | keskikokoinen |
| 4 | Pelaajavalitsin ja `?p=`-linkit; urakäyrä monelle pelaajalle | keskikokoinen |
| 5 | Keskinäiset pelit (vastustajat-osio) | pieni |
| 6 | Testit: testidata 1, 2 ja 6 pelaajalla; valitsin, linkki, värit; 11 laitetta | pieni |
| 7 | README: "Uuden pelaajan lisääminen" -ohje | pieni |

Vaiheet 1–3 voi tehdä heti nykyisillä kahdella pelaajalla ilman, että sivu muuttuu näkyvästi; sen jälkeen
uuden pelaajan lisäys toimii jo, vaikka valitsinta ei vielä olisi. Arvio kokonaisuudesta: yksi työsessio.

## 5. Uuden pelaajan lisääminen valmiin muutoksen jälkeen

1. Lisää rivi `config.json`:iin (nimi täsmälleen kuten liigan sivulla, avain, pallo).
2. Aja `paivita.cmd` tai odota perjantain automaattista päivitystä (silloin: commit ja push riittää).
3. Lähetä kaverille oma linkki `https://mikakalho.github.io/PP_Pool/?p=<avain>`.

Jos nimeä ei löydy maratontaulukosta tai summat eivät täsmää, rakentaminen pysähtyy ja kertoo syyn;
mitään ei julkaista.

## 6. Avoimet kysymykset

1. Keitä pelaajia ollaan lisäämässä? *Vastattu osittain 11.12.2026: alle 10 pelaajaa, kaikki joukkueista PPP 2, PP Pool Looneys ja PP Pahat. Luvat ja kiinnostus kysytään ensin.*
2. Näytetäänkö oletuksena edelleen Kalho ja Lunden, vai valitaanko oletuspari toisin?
3. Saavatko kaikki seurattavat pelaajat oman merkkipaalunsa otsikkoon, vai pysyykö otsikko oletusparin?
4. Pitääkö joku pelaaja jättää pois julkiselta sivulta? *Luvat kysytään ennen lisäämistä.*
