# Jatkokehitys

Toisen Fable-tarkastuksen (11.12.2026) löydökset, joita ei vielä ole korjattu.
Ryhmät 1–4 (oikeellisuus, kieli, huumorin sävy, valitsin ja jakaminen) on korjattu.

## 5. Puhelin ja asettelu
- Läppärillä Kausi kaudelta- ja Hermot-osiot kolmeen sarakkeeseen (`minmax(22em,1fr)`), jotta kolme pelaajakorttia mahtuu rinnakkain.
- Puhelimella Kausi kaudelta ja Hermot välilehdiksi (yksi pelaaja kerrallaan) tai kaudet `details`-lohkoihin. Kausipallot ovat nyt sivun pisin osa.
- Cupit-osion cup-pelit oletuksena kiinni; aukeavat itsestään vain ≥ 1100 px näytöllä. Nyt Cupit on iPadilla ~7 näytöllistä.
- Huumorilaatikon (quips) paikka korttien sisällä, tunnuslukulaatikoiden tekstien rivitys ja putkipallojen koko.
- Tappiorenkaiden kontrasti heikko: esim. `--lo:#6f9c8a`.
- Ilman JavaScriptiä Vastustajat-taulukoissa näkyy vain yhden pelaajan tiedot ilman nimeä: lisää pelaajan nimi otsikkoon ja kaikki pelaajat.
- Pelaajan vaihto sulkee avatut lohkot: säilytä `details`-tila uudelleenpiirrossa.

## 6. Urakäyrä
- Katkaise viiva yli 300 päivän tauoissa ja merkitse "tauko" (Astan 9 kauden tauko näkyy nyt vinona viivana).
- Piirrä muut seurattavat pelaajat ohuina harmaina viivoina (nyt esim. `?p=kalho` ei näytä Astaa ollenkaan).
- Tasaväliset x-akselin merkinnät.
- Korkeampi kaavio läppärillä: `.fig{min-height:clamp(300px,32vw,460px)}`.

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

Jäljellä (valinnainen): lähdesivuston kirjoitusasujen normalisointi (esim. "pirkka Korpisaari", "Theam Biljardiasennus").
