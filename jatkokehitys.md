# Jatkokehitys

Toisen Fable-tarkastuksen (11.12.2026) löydökset, joita ei vielä ole korjattu.
Ryhmät 1–4 (oikeellisuus, kieli, huumorin sävy, valitsin ja jakaminen) on korjattu.

## 5. Puhelin ja asettelu — tehty 11.12.2026
- Kausi kaudelta ja Hermot: isolla näytöllä pelaajat rinnakkain (3 saraketta läppärillä), puhelimella välilehdet.
- Cup-lohkot aukeavat itsestään vain ≥ 1100 px näytöllä.
- Tappiorenkaiden kontrasti parannettu (`--lo:#6f9c8a`), tunnuslaatikoiden tekstien rivitys tasattu.
- Vastustajat: jokaisen valitun pelaajan taulukot omalla otsikollaan; ilman JavaScriptiä ja tulosteessa näkyvät kaikki.
- Avatut lohkot säilyvät pelaajaa vaihdettaessa.
- Selaimelle kerrotaan tumma teema (`color-scheme`, `theme-color`).
- Ei muutettu: huumorilaatikon paikka (pelaajakortin tunnuslukujen alla) toimii nykyisellään.

## 6. Urakäyrä — tehty 11.12.2026
- Viiva katkeaa yli 300 päivän tauoissa, pitkät tauot merkitty sanalla "tauko".
- Muut seurattavat pelaajat näkyvät aina ohuina harmaina viivoina.
- Tasaväliset vuosimerkinnät (1, 2, 5 tai 10 vuoden välein).
- Kaavio korkeampi isolla näytöllä.

## 7. Kestävyys uusille pelaajille — tehty 11.12.2026
Testattu yhdeksällä pelaajalla (erillisessä kopiossa), joista kolme puuttuu maratontaulukosta.
- Maratontaulukosta puuttuva pelaaja ei enää kaada rakentamista; sivulla "Ei vielä maratontaulukossa" ja arvioitu sija.
- Tasasijojen tyhjät sijanumerot täydennetään.
- Pallovärit 1–15 (6, 7 ja 8 vaaleina), sama pallo kahdesti -> seuraava vapaa, 9 viivatyyppiä.
- Valitsin tiivistyy yli 4 pelaajalla, puhelimella pelkät sukunimet.
- Kaaviossa täyttö kahdelle ensimmäiselle, nimilaput eivät mene päällekkäin eivätkä yli reunojen.
- Otsikkoon mieluummin vähintään 50:n merkkipaalu; tunnuslukulaatikko näyttää yli 3 pelaajalla vain pisimmän putken.
- "Entiset Pahattaret" vain PP Pahatar -kausilta.
- Kaksikkotekstit vain valituille pareille.

- Lähdesivuston kirjoitusasut yhtenäistetään rakennusvaiheessa: pelaajanimien pienet alkukirjaimet automaattisesti,
  muut korjaukset `config.json`:n `korjaukset`-listassa (nyt "Theam Biljardiasennus" -> "The Biljardiasennus").

Kaikki tarkastuksen kohdat on tehty.

## Mahdollisia myöhemmin
- Lähes samannimiset pelaajat, jotka voivat olla sama henkilö kirjoitusvirheen takia (ei yhdistetty, koska ei voi varmistaa):
  Palomäki Esa / Vesa, Kettunen Jukka / Juska, Uusitalo Tiina / Tina, Saranko Jani / Joni. Jos joku tietää, lisää
  `korjaukset`-listaan.
- Vaalea teema puhelimen vaalealle tilalle (nyt sivu on aina tumma).
