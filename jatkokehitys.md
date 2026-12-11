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

## 7. Kestävyys uusille pelaajille (tehtävä ennen seuraavan pelaajan lisäystä)
- **Pelaaja, joka ei ole maratontaulukossa (päivitetty 31.7.2025), kaataa rakentamisen (KeyError).** Joukkueiden nykyisistä pelaajista 8/23 puuttuu taulukosta (esim. Viivi Lam, Otto Ukkonen, Eveliina Hietanen). Ratkaisu: oletusrivi nollilla, tarkistus ohitetaan ja sivulla "Ei vielä maratontaulukossa".
- Pallovärit 6, 7, 8 (nyt samat), 14, 15 ja viivatyypit yli 9 pelaajalle.
- Valitsin yli 5 pelaajalla: kokoontaitettava, puhelimella pelkät sukunimet; kaaviossa korostus enintään 4 pelaajalle ja nimilappujen päällekkäisyyden esto.
- "Entiset Pahattaret" rajattava PP Pahatar -kausiin (nyt voi osua nykyisen PP Pahat -joukkueen miespelaajiin).
- Kaksikkotekstit (samassa ottelussa pelanneet) vain valituille pareille tai `details`-lohkoon; nyt Astan omassa näkymässä näkyvät myös Kalho ja Lunden.
- Valinnainen: lähdesivuston kirjoitusasujen normalisointi (esim. "pirkka Korpisaari", "Theam Biljardiasennus").
