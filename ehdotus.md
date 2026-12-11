# Ehdotus: "Pool-liigan maraton – PPP-porukan tilastot"

Yksi jaettava HTML-sivu Pirkanmaan Pool-liigan tilastoista. Seurattavina pelaajina ovat Mika Kalho ja Marko Lunden, seurattavina joukkueina PPP 2, PP Pool Looneys ja PP Pahat.

---

## 1. Mitä dataa on saatavilla

| Lähde | Sisältö | Kattavuus |
|---|---|---|
| Maratontaulukko | Pelaajien yhteissummat (kaudet, pelit, voitot, luovutusvoitot, häviöt, voitetut ja hävityt erät). 2 677 pelaajaa | 1990 – 31.7.2025 |
| Pelaajasivut (`pelaaja.cgi`) | Jokainen runkosarjapeli: päivä, vastustaja, koti/vieras, erät | 2001–02 → tänään |
| Joukkuesivut (`joukkue.cgi?tiedot=1`) | Joukkueotteluiden tulokset, erät ja jokainen yksittäinen peli | 2003–04 → tänään |
| Hakuindeksi (`haku.cgi`) | Pelaajan ja joukkueen kaudet | kaudet 2024–25 asti |

**Tarkistus:** Kalhon ja Lundenin kaudet 2001–2025 kerättiin peli kerrallaan, ja summat täsmäävät maratontaulukkoon:

- Kalho: 362 peliä, 214 voittoa, erät 1230–1075
- Lunden: 306 peliä, 186 voittoa, erät 1029–848

**Tärkeä havainto:** maratontaulukko päivitettiin viimeksi 31.7.2025. Sen jälkeen on pelattu kausi 2025–26 kokonaan ja kauden 2026–27 syksy. Sivu näyttää siksi **ajantasaiset luvut tähän päivään asti** (maratontaulukko + uudet pelit). Ilman niitä merkkipaalut olisivat väärin.

Keräysskripti on [scripts/scrape.py](scripts/scrape.py). Data tallentuu kansioon `data/`. Skriptin voi ajaa uudelleen milloin tahansa, jolloin sivu päivittyy.

---

## 2. Poimintoja datasta

### Merkkipaalut (tilanne 11.12.2026)

| Kuka | Nyt | Seuraava paalu | Puuttuu |
|---|---|---|---|
| **Lunden** | 196 voittoa | **200 voittoa** | **4** |
| **Lunden** | 1 090 voitettua erää | 1 100 erää | 10 |
| **PPP 2** | 498 ottelua (arkiston mukaan) | **500 ottelua** | **2** |
| Kalho | 380 peliä | 400 peliä | 20 |
| Kalho | 228 voittoa | 250 voittoa | 22 |
| Lunden | 324 peliä | 350 peliä | 26 |
| PPP 2 | 180 voitettua ottelua | 200 voittoa | 20 |
| Kalho | 1 304 voitettua erää | 1 400 erää | 96 (1 300 meni rikki tällä kaudella) |

Maratonsijoitus, jos muiden pelaajien summat pysyisivät ennallaan: Kalho nousisi voitoissa sijalta 38 noin sijalle 32 ja Lunden sijalta 58 noin sijalle 52. Sivulla tämä merkitään arvioksi, koska muidenkin lukuja on kertynyt kesän 2025 jälkeen.

### Voittoputket

- **Kalhon ennätys: 18 voittoa putkeen** (12.3.2019–13.2.2020).
- **Kalho tällä kaudella 7–0**, eli putki on käynnissä.
- Lundenin ennätys: 13 voittoa putkeen (3.5.2022–19.1.2023).
- **PPP 2: 25 ottelua ilman tappiota**, viimeinen niistä 25.3.2025.

### Vastustajat

- Kalho on kohdannut **276 eri vastustajaa** ja Lunden 243.
- Kalhon useimmin kohtaama vastustaja on **Tykkyläinen Reijo**: 6 peliä, joista 6 voittoa ja erät 24–7.
- Kalhon kiusankappale on **Kantola Marko**: 4 peliä, joista 0 voittoa.
- Lundenin useimmin kohtaama vastustaja on **Styrman Mikko**: 4 peliä, joista 1 voitto.
- PPP 2:n yleisimmät vastustajat ovat Pispalan Köö ja Pool Fiction, kumpaakin vastaan 15 ottelua.

### Muuta kiinnostavaa

- **Ratkaisuerät** (4–3, 5–4): Kalho on voittanut 41/78 ja Lunden 37/71.
- **Puhtaat nollapelit**: Kalho on voittanut 44 peliä vastustajan voittamatta yhtään erää, ja Lunden 34.
- **Kalhon nousu**: kaudet 2016–2020 voittoprosentit olivat 85 %, 89 %, 82 % ja 88 %. Kausi 2004–05 päättyi 0/9.
- **Kaksikko**: Kalho ja Lunden ovat pelanneet samassa PPP 2:n ottelussa 143 kertaa. PPP 2:n kaikkien aikojen pelatuimmat ovat Lunden (227 peliä) ja Kalho (212 peliä).
- **Pelimuoto vaihtui**: vanhemmilla kausilla pelattiin viiteen voitettuun erään, nykyään neljään. Tulokset 5–3 ja 4–2 näkyvät datassa.
- **PPP 2 mestaruussarjassa 2026–27**: 11 ottelua, 0 voittoa. Sarjataso on kova.
- **Looneysin ensimmäinen kausi**: 7 voittoa, 2 tasapeliä ja 2 tappiota. Joukkueessa pelaavat myös entiset Pahattaret Liedes ja Turunen.

---

## 3. Sivun rakenne

Ehdotan yhtä HTML-tiedostoa, jossa data on mukana. Se ei tarvitse palvelinta, joten sen voi lähettää viestinä tai linkkinä. Ehdotettu ulkoasu on "biljardipöytä": tumma veranvihreä tausta, pallojen värit korostusväreinä ja isot numerot.

1. **Etusivun yläosa:** iso otsikko ja kolme tärkeintä lukua (esim. "Lunden 4 voiton päässä 200:sta"), sekä tieto siitä, mihin päivään data ulottuu.
2. **Seuraavat merkkipaalut:** edistymispalkit pelaajittain ja joukkueittain, lähimmät paalut ensin.
3. **Pelaajakortit:** Kalho ja Lunden rinnakkain. Ura lyhyesti, joukkueet, voitto-%, koti- ja vierasottelut.
4. **Ura kausittain:** kaavio voittoprosentista kausittain molemmille pelaajille. Joukkueen vaihdot näkyvät kaaviossa.
5. **Putket:** pisimmät voitto- ja tappioputket sekä käynnissä oleva putki aikajanalla.
6. **Vastustajat:** useimmin kohdatut, parhaat ja vaikeimmat vastustajat, sekä haku: "miten olen pärjännyt X:ää vastaan?".
7. **Hermot:** ratkaisuerät, nollapelit ja tulosjakauma (4–0, 4–1 …).
8. **Joukkueet:**
   - PPP 2: historia sarjatasoittain, ennätykset ja pelatuimmat pelaajat.
   - Looneys: ensimmäinen kausi.
   - Pahat: tilastot jatkuvat PP Pahattaren ajalta.
9. **Maratonkonteksti:** maratontaulukon kärki ja seurattavien pelaajien sijat siinä.
10. **Alatunniste:** lähteet ja päivitysohje.

**Tekniikka:** yksi `index.html` (oma CSS, kaaviot inline-SVG:nä, ei ulkoisia kirjastoja) ja erillinen `build.py`, joka laskee tilastot datasta ja kirjoittaa ne sivulle. Päivitys: `python scripts/scrape.py && python scripts/build.py`.

---

## 4. Päätettävät asiat

1. **PP Pahat = PP Pahatar?** Oletin, että joukkue on vaihtanut nimeä kaudelle 2026–27, koska pelaajat ovat samoja. Yhdistetäänkö historiat?
2. **Jakaminen:** lähetetäänkö kavereille HTML-tiedosto vai julkaistaanko sivu linkkinä?
3. **Muut pelaajat:** lisätäänkö muutama joukkuekaveri, esim. Looneysin tai PPP 2:n pelaajia? Se onnistuu nopeasti.
4. **Cup-ottelut ja loppupelit:** ne puuttuvat maratontaulukosta. Tulevatko ne sivulle erikseen vai jätetäänkö pois?
5. **Puuttuvat PPP 2:n kaudet:** hakuarkistossa PPP 2:n kaudet alkavat 2003–04, ja kaudet 2021–23 puuttuvat (pelaajat olivat silloin PPP 4:ssä). Riittääkö tämä?
