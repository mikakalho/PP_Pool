# PPP-porukan pooltilastot

Yksi HTML-sivu (`index.html`) Pirkanmaan Pool-liigan tilastoista: Mika Kalho, Marko Lunden sekä joukkueet PPP 2, PP Pool Looneys ja PP Pahat (ent. PP Pahatar). Data haetaan sivustolta pirkanmaanpool.fi.

Julkaistu sivu: https://claude.ai/artifact/X7nty7D5qs7iNh52efSZ9L

## Päivitys

```bash
npm run update        # = scrape + build + laitetesti
```

Tämän jälkeen pyydä Claudea julkaisemaan `index.html` samaan artifact-linkkiin. Ennen julkaisua katso tilastojen muutokset komennolla `git diff data/`, ja commitoi lopuksi.

Komennot erikseen:

| Komento | Mitä tekee |
|---|---|
| `npm run scrape` | Hakee datan. Päättyneet kaudet tulevat välimuistista (`data/raw/`), kuluva kausi, haku ja maratontaulukko aina verkosta. `python scripts/scrape.py --refresh` hakee kaiken uudelleen. |
| `npm run build` | Laskee tilastot ja kirjoittaa `index.html`:n pohjasta `site/template.html`. Keskeytyy, jos kerätyt pelit eivät täsmää maratontaulukon summiin. Se tarkoittaa, että jäsennin on rikki. |
| `npm test` | Avaa sivun 11 laite- ja selainyhdistelmällä (Chrome/Android, Safari/iOS, Firefox; läppäri, tabletti, puhelin). Tarkistaa virheet, sivuttaisvierityksen, kaavion ja haun. Kuvakaappaukset tallentuvat kansioon `tests/shots/`. |

Ensimmäisellä kerralla: `npm install` (Playwright). Pythoniin ei tarvita lisäpaketteja.

## Rakenne

```
scripts/scrape.py     keräys: pelaaja- ja joukkuesivut, kaudet löytyvät hausta ja rankinglistoista
scripts/build.py      laskenta (merkkipaalut, putket, vastustajat, joukkueet) ja tarkistus
site/template.html    sivun ulkoasu ja piirto (data upotetaan kohtaan __DATA__)
data/*.json           kerätty data, gitissä (historia näkyy diffeistä)
tests/devices.js      laitetesti
```

## Seurattavien muuttaminen

- Pelaajat: `PLAYERS` molemmissa skripteissä. Nimi kirjoitetaan sivuston muodossa "Sukunimi Etunimi".
- Joukkueet: `TEAMS` tiedostossa `scrape.py` (joukkue → kaikki sen käyttämät nimet) ja `TEAMS` tiedostossa `build.py`.
- Sivun tekstit, jotka mainitsevat Kalhon ja Lundenin nimeltä, ovat tiedostossa `site/template.html`.

## Rajaukset

- Mukana vain runkosarja, kuten maratontaulukossakin. Cup-ottelut ja loppupelit eivät ole mukana.
- Verkkoarkisto alkaa kaudesta 2001–02, ja PPP 2:n joukkuesivut kaudesta 2003–04.
- Maratonsijoituksen "nyt"-arvio olettaa, että muiden pelaajien luvut ovat ennallaan maratontaulukon päivityksen jälkeen.
