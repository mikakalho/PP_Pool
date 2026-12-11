# PPP-porukan pooltilastot

Yksi HTML-sivu (`index.html`) Pirkanmaan Pool-liigan tilastoista: Mika Kalho, Marko Lunden sekä joukkueet PPP 2, PP Pool Looneys ja PP Pahat (ent. PP Pahatar). Mukana runkosarja sekä liigacup ja 9-cup losers cupeineen. Data haetaan sivustolta pirkanmaanpool.fi.

Julkaistu sivu: https://claude.ai/artifact/X7nty7D5qs7iNh52efSZ9L

## Päivitys

Tuplaklikkaa **`paivita.cmd`** projektikansiossa, tai aja komentoriviltä:

```bash
npm run update        # = scrape + build + esirenderöinti + laitetesti
```

Tämän jälkeen pyydä Claudea julkaisemaan `index.html` samaan artifact-linkkiin. Ennen julkaisua katso tilastojen muutokset komennolla `git diff data/`, ja commitoi lopuksi.

Komennot erikseen:

| Komento | Mitä tekee |
|---|---|
| `npm run scrape` | Hakee datan. Päättyneet kaudet ja ratkenneet cupit tulevat välimuistista (`data/raw/*.final.html`); kuluva kausi, cup-sivut, haku ja maratontaulukko haetaan aina verkosta eikä niitä tallenneta, joten kauden päätyttyä sen sivut haetaan kerran uudelleen. `python scripts/scrape.py --refresh` hakee kaiken uudelleen. |
| `npm run build` | Laskee tilastot ja kirjoittaa `index.html`:n pohjasta `site/template.html`, ja esirenderöi sen (`scripts/prerender.js`): valmiiksi piirretty sivu näyttää sisällön myös ilman JavaScriptiä, esim. puhelimen WhatsApp-esikatselussa. Samalla syntyy päivätty kopio `jaettavat/pooltilastot-VVVV-KK-PP.html` tiedostona jaettavaksi. Keskeytyy, jos kerätyt pelit eivät täsmää maratontaulukon summiin. Se tarkoittaa, että jäsennin on rikki. Varoittaa, jos pelin tulos ei vastaa sarjatason voittorajaa (mestis ja 1. div viiteen, 2. ja 3. div neljään). |
| `npm test` | Avaa sivun 11 laite- ja selainyhdistelmällä (Chrome/Android, Safari/iOS, Firefox; läppäri, tabletti, puhelin). Tarkistaa virheet, sivuttaisvierityksen, kaavion ja haun. Kuvakaappaukset tallentuvat kansioon `tests/shots/`. |

Ensimmäisellä kerralla: `npm install` (Playwright). Pythoniin ei tarvita lisäpaketteja.

## Rakenne

```
scripts/scrape.py     keräys: pelaaja- ja joukkuesivut, liigacup; kaudet ja cup-vuodet löytyvät automaattisesti
scripts/build.py      laskenta (merkkipaalut, putket, vastustajat, joukkueet, cupit) ja tarkistus
scripts/prerender.js  esirenderöinti ja päivätty kopio kansioon jaettavat/ (ei gitissä)
site/template.html    sivun ulkoasu ja piirto (data upotetaan kohtaan __DATA__)
data/*.json           kerätty data, gitissä (historia näkyy diffeistä)
tests/devices.js      laitetesti
```

## Seurattavien muuttaminen

- Pelaajat: `PLAYERS` molemmissa skripteissä. Nimi kirjoitetaan sivuston muodossa "Sukunimi Etunimi".
- Joukkueet: `TEAMS` tiedostossa `scrape.py` (joukkue → kaikki sen käyttämät nimet) ja `TEAMS` tiedostossa `build.py`.
- Sivun tekstit, jotka mainitsevat Kalhon ja Lundenin nimeltä, ovat tiedostossa `site/template.html`.

## Rajaukset

- Pääosa tilastoista on runkosarjasta, kuten maratontaulukossakin. Liigacup ja losers cup ovat omassa osiossaan (liigacup vuodesta 2002, losers cup vuodesta 2017; 2021 ei pelattu). Loppupelit ja 9-cup eivät ole mukana.
- Cupissa ratkenneen ottelun loput pelit keskeytetään (K). Keskeytettyjä pelejä ei lasketa voitoiksi eikä tappioiksi.
- Verkkoarkisto alkaa kaudesta 2001–02, ja PPP 2:n joukkuesivut kaudesta 2003–04.
- Maratonsijoituksen "nyt"-arvio olettaa, että muiden pelaajien luvut ovat ennallaan maratontaulukon päivityksen jälkeen.

## Jakaminen tiedostona

Tiedosto on kopio sivusta keräyspäivän tiedoilla, eikä se päivity itsestään. Jokaisen päivityksen jälkeen
lähetetään uusi tiedosto kansiosta `jaettavat/`. Tiedoston nimessä ja sivun alatunnisteessa on päiväys, joten
vastaanottaja näkee, mikä versio on uusin.

Cupit: liigacup (tammikuu) ja 9-cup (syksy) sekä kummankin losers cup. Sivuston osoitteissa vuosi tarkoittaa
kauden päättymisvuotta: `9cup.shtml?vuosi=2027` on syksyn 2026 9-cup. Sivulla näytetään pelivuosi.

## GitHub ja viikoittainen päivitys

Repo: https://github.com/mikakalho/PP_Pool (julkinen). **Pysyvä linkki kavereille: https://mikakalho.github.io/PP_Pool/**
(GitHub Pages; `noindex`, ei näy hakukoneissa). `update.yml` julkaisee sivun joka ajolla, `pages.yml` kun `index.html` muuttuu omassa pushissa. `.github/workflows/update.yml` ajaa päivityksen
perjantaisin klo 12–13 (ja käsin: Actions → Päivitä tilastot → Run workflow): keräys, laskenta, esirenderöinti ja laitetesti.
Jos tuloksia tuli lisää, se commitoi datan ja `index.html`:n repoon ja julkaisee jaettavan tiedoston
Releases-sivulle (`pooltilastot-VVVV-KK-PP.html`). Jos testi epäonnistuu, mitään ei tallenneta ja GitHub
lähettää sähköpostin; testikuvat löytyvät ajon Artifacts-kohdasta.

Ennen omaa paikallista päivitystä: `git pull`, koska Action on voinut tallentaa uutta dataa.

## Seuraavat ottelut ja merkkipaalun juhlistus

- **Seuraavaksi**-osio: jokaisen seurattavan joukkueen seuraava runkosarjaottelu, vastustajan kausi ja viimeiset
  tulokset, aiemmat kohtaamiset sekä seurattavien saldot vastustajan pelaajia vastaan. Vastustajan sivu haetaan
  keräyksessä (`data/next.json`).
- **Merkkipaalu täyttyi!** -laatikko sivun yläreunassa: viimeisen 7 päivän aikana täyttyneet paalut (pelaajilla
  10, 20, 25, 50, 75, 100, 150 … pelattua peliä tai voittoa ja täydet sadat erävoitot; joukkueilla täydet 50
  ottelua tai voittoa ja täydet sadat pelivoitot). Ajanjakson voi muuttaa ympäristömuuttujalla `PP_JUHLA_PV`.

## Uuden pelaajan lisääminen

1. Lisää rivi `config.json`:n `players`-listaan: nimi täsmälleen kuten liigan sivuilla (sukunimi ensin), lyhyt
   `key` linkkiä varten ja `ball` = biljardipallon numero (värit: 1 keltainen, 2 sininen, 3 koralli, 4 violetti,
   5 oranssi, 6 minttu, 7 pinkki, 8 valkoinen, 9–15 vaaleat raitapallot; sama pallo kahdesti → seuraava vapaa). Lisää `key` myös `default`-listaan, jos pelaaja näytetään oletuksena.
2. Aja `paivita.cmd` (tai commit + push ja odota perjantain päivitystä).
3. Pelaajan oma linkki: `https://mikakalho.github.io/PP_Pool/?p=<key>`. Useampi: `?p=kalho,liedes`.

Lähdesivuston kirjoitusvirheet korjataan `config.json`:n `korjaukset`-listalla (vasemmalla nimi kuten liigan
sivuilla, oikealla oikea muoto). Pelaajanimien pienet alkukirjaimet korjautuvat automaattisesti.

Pelaaja, joka ei vielä ole maratontaulukossa (aloittanut taulukon päivityksen jälkeen), näkyy sivulla merkinnällä
"Ei vielä maratontaulukossa". Jos nimeä ei löydy tai summat eivät täsmää maratontaulukkoon, rakentaminen pysähtyy
eikä mitään julkaista.
