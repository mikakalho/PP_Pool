// Laitetesti: avaa index.html:n läppärin, tabletin ja puhelimen kokoisena kolmella selainmoottorilla
// (Chromium = Chrome/Edge/Android, WebKit = Safari/iOS, Firefox) ja tarkistaa, että sivu toimii.
// Käyttö: npm test   (kuvakaappaukset: tests/shots/)
// Palauttaa virhekoodin 1, jos jokin tarkistus epäonnistuu.
const { chromium, webkit, firefox, devices } = require('playwright');
const path = require('path');
const fs = require('fs');

const file = path.resolve(__dirname, '..', 'index.html');
const url = require('url').pathToFileURL(file).href; // toimii Windowsissa ja Linuxissa (GitHub Actions)
const shots = path.join(__dirname, 'shots');
fs.mkdirSync(shots, { recursive: true });

const engines = { chromium, webkit, firefox };
const cases = [
  ['chromium', 'laptop-1366', { viewport: { width: 1366, height: 768 } }],
  ['firefox', 'laptop-1440-firefox', { viewport: { width: 1440, height: 900 } }],
  ['webkit', 'macbook-safari-1280', { viewport: { width: 1280, height: 800 } }],
  ['webkit', 'ipad-portrait', devices['iPad (gen 7)']],
  ['webkit', 'ipad-landscape', devices['iPad (gen 7) landscape']],
  ['chromium', 'android-tablet', devices['Galaxy Tab S4']],
  ['webkit', 'iphone-15', { ...devices['iPhone 15'], colorScheme: 'dark' }],
  ['webkit', 'iphone-se', devices['iPhone SE']],
  ['chromium', 'pixel-7', { ...devices['Pixel 7'], colorScheme: 'dark' }],
  ['chromium', 'android-360', { viewport: { width: 360, height: 760 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 }],
  ['chromium', 'side-pane-700', { viewport: { width: 700, height: 900 } }],
];

(async () => {
  let failures = 0;
  for (const [eng, name, opts] of cases) {
    const browser = await engines[eng].launch();
    const page = await (await browser.newContext({ ...opts })).newPage();
    const problems = [];
    page.on('pageerror', e => problems.push('JS-virhe: ' + e.message));
    page.on('console', m => { if (m.type() === 'error' && !/fonts\.g/.test(m.text())) problems.push('konsoli: ' + m.text()); });
    await page.goto(url, { waitUntil: 'networkidle' });
    await page.waitForTimeout(1200);

    const r = await page.evaluate(() => {
      const W = document.documentElement.clientWidth;
      const over = [];
      for (const el of document.querySelectorAll('body *')) {
        if (el.closest('.scroll,nav,svg')) continue;
        const b = el.getBoundingClientRect();
        if (b.width && (b.right > W + 1 || b.left < -1)) over.push(`${el.tagName}.${el.className}`);
      }
      const clipped = [...document.querySelectorAll('.num,.pct,.left span,.r,td.n')]
        .filter(e => e.scrollWidth > e.clientWidth + 1).map(e => e.textContent);
      const games = Object.values(D.players).reduce((a, p) => a + p.games_n, 0);
      const svgText = [...document.querySelectorAll('#cs text')].map(t => t.getBoundingClientRect())
        .filter(b => b.right > W + 1 || b.left < -1).length;
      return {
        W, scrollW: document.documentElement.scrollWidth, over: over.slice(0, 5), clipped: clipped.slice(0, 5),
        paths: document.querySelectorAll('#cs path').length, dots: document.querySelectorAll('.dots i').length, games,
        milestones: document.querySelectorAll('.mr').length, svgText,
        undef: /undefined|NaN|\[object/.test(document.body.innerText),
      };
    });
    if (r.scrollW > r.W) problems.push(`sivu leveämpi kuin näyttö (${r.scrollW} > ${r.W})`);
    // Kausi kaudelta: viisi viimeisintä kautta näkyvissä, nappi avaa koko uran
    const vis = () => page.evaluate(() => [...document.querySelectorAll('#seasons>.card')].filter(c => getComputedStyle(c).display !== 'none')
      .map(c => [[...c.querySelectorAll('.sr')].filter(r => getComputedStyle(r).display !== 'none').length, c.querySelectorAll('.sr').length]));
    const before = await vis();
    if (before.some(([v, n]) => v !== Math.min(5, n))) problems.push(`kaudet: näkyvissä ${JSON.stringify(before)}, odotettiin enintään 5`);
    if (await page.$('#seasons .older')) {
      await page.evaluate(() => { const b = [...document.querySelectorAll('#seasons .older')].find(b => b.offsetParent); b && b.click(); });
      const after = await vis();
      if (!after.some(([v, n]) => v === n && n > 5)) problems.push('kaudet: "Näytä aiemmat" ei avaa koko uraa');
    }
    // Seuraavat ottelut: kortti jokaiselle ennakolle, ja juhlistus näkyy vain kun on juhlittavaa
    const nx = await page.evaluate(() => ({ want: Object.keys(D.next || {}).length, got: document.querySelectorAll('#next .nx').length,
      hidden: document.getElementById('seuraavaksi').hidden, cele: !document.getElementById('cele').hidden, celeWant: (D.celebrate || []).length > 0 }));
    if (nx.got !== nx.want || nx.hidden !== (nx.want === 0)) problems.push(`ennakko: ${nx.got} korttia, odotettiin ${nx.want}`);
    if (nx.cele && !nx.celeWant) problems.push('juhlistus näkyy ilman merkkipaalua');
    // Teema seuraa laitteen tummaa/vaaleaa tilaa (Playwrightin oletus on vaalea)
    const dark = await page.evaluate(() => { const [r, g, b] = getComputedStyle(document.body).backgroundColor.match(/\d+/g).map(Number); return r + g + b < 384; });
    if (dark !== (opts.colorScheme === 'dark')) problems.push(`teema: ${dark ? 'tumma' : 'vaalea'}, odotettiin ${opts.colorScheme === 'dark' ? 'tumma' : 'vaalea'}`);
    if (r.over.length) problems.push('ylivuotavat elementit: ' + r.over.join(', '));
    if (r.clipped.length) problems.push('leikkautuvat luvut: ' + r.clipped.join(', '));
    if (r.paths < 4) problems.push('urakaavio puuttuu');
    if (r.svgText) problems.push(`${r.svgText} kaavion tekstiä näytön ulkopuolella`);
    if (r.dots !== r.games) problems.push(`pelipalloja ${r.dots}, pelejä ${r.games}`);
    if (!r.milestones) problems.push('merkkipaalut puuttuvat');
    if (r.undef) problems.push('sivulla tekstiä undefined/NaN');

    await page.screenshot({ path: path.join(shots, name + '.png') });

    // Vuorovaikutus: haku ja pelaajavalinta
    const firstOpp = await page.evaluate(() => D.players.kalho.most[0].name.split(' ')[0]);
    await page.fill('#q', firstOpp);
    if (!/–/.test(await page.textContent('#h2h'))) problems.push('vastustajahaku ei näytä tulosta');
    // Ääkkösetön haku: "a" sukunimen alussa löytää myös Ä-alkuiset, ja moni osuma antaa valintanapit
    await page.fill('#q', 'a');
    if (!(await page.$$('#h2h .pick')).length) problems.push('monen osuman valintanapit puuttuvat');
    else {
      await page.click('#h2h .pick');
      if (!/ vs /.test(await page.textContent('#h2h h3') || '')) problems.push('valintanappi ei näytä vastustajaa');
    }
    await page.fill('#q', 'zzzz');
    if (!/Ei pelejä/.test(await page.textContent('#h2h'))) problems.push('tyhjän haun viesti puuttuu');
    await page.click('#vt button[data-i="1"]');
    if (await page.getAttribute('#vt button[data-i="1"]', 'aria-pressed') !== 'true') problems.push('pelaajavalinta ei vaihdu');
    if (!(await page.evaluate(() => document.activeElement && document.activeElement.dataset.i === '1')) && eng !== 'webkit')
      problems.push('fokus katoaa pelaajavalinnassa');
    // Näytä kaikki -napit
    const hiddenBefore = await page.$$eval('#ms .mr[hidden]', e => e.length);
    if (hiddenBefore) {
      await page.click('#msmore');
      if (await page.$$eval('#ms .mr[hidden]', e => e.length)) problems.push('merkkipaalujen Näytä kaikki ei toimi');
    }
    if (await page.$('#mmore')) {
      await page.click('#mmore');
      if (await page.$$eval('#mtb tr[hidden]', e => e.length)) problems.push('maratontaulukon lisärivit eivät aukea');
    }

    // Kausi kaudelta / Hermot: puhelimella yksi pelaaja kerrallaan välilehdillä, isommalla kaikki rinnakkain
    const tabs = await page.evaluate(() => {
      const shown = id => [...document.querySelectorAll(`#${id}>.card`)].filter(c => getComputedStyle(c).display !== 'none').length;
      return { n: document.querySelectorAll('#seasons>.card').length, s: shown('seasons'), h: shown('nerves'),
        bar: getComputedStyle(document.getElementById('kt')).display !== 'none' };
    });
    const narrow = r.W <= 760;
    if (tabs.n > 1 && narrow && (tabs.s !== 1 || tabs.h !== 1 || !tabs.bar)) problems.push(`välilehdet: puhelimella näkyy ${tabs.s}/${tabs.h} korttia`);
    if (!narrow && (tabs.s !== tabs.n || tabs.bar)) problems.push(`välilehdet: isolla näytöllä näkyy ${tabs.s}/${tabs.n} korttia`);
    if (tabs.n > 1 && narrow) {
      await page.click('#kt button[data-i="1"]');
      const second = await page.evaluate(() => getComputedStyle(document.querySelectorAll('#seasons>.card')[1]).display !== 'none');
      if (!second) problems.push('välilehdet: toinen pelaaja ei tule näkyviin');
    }

    // Pelaajavalitsin: yhden pelaajan poisto vähentää pelipalloja; oma linkki ?p=<avain> näyttää vain hänet
    const keys = await page.evaluate(() => D.config.players.map(p => p.key));
    if (keys.length > 1) {
      const k = keys[keys.length - 1];
      await page.click(`#picker .pk[data-k="${k}"]`);
      if (eng !== 'webkit' && !(await page.evaluate(k => document.activeElement && document.activeElement.dataset.k === k, k)))
        problems.push('valitsin: fokus katoaa');
      if (/%2C/i.test(page.url())) problems.push('valitsin: linkissä %2C pilkun sijaan');
      const left = await page.evaluate(k => ({ dots: document.querySelectorAll('.dots i').length,
        want: D.config.default.filter(x => x !== k).reduce((a, x) => a + D.players[x].games_n, 0) }), k);
      if (left.dots !== left.want) problems.push(`valitsin: palloja ${left.dots}, odotettiin ${left.want}`);
      await page.goto(url + '?p=' + k, { waitUntil: 'load' });
      await page.waitForTimeout(400);
      const one = await page.evaluate(k => ({ dots: document.querySelectorAll('.dots i').length, want: D.players[k].games_n,
        h1: document.getElementById('h1').textContent, last: D.players[k].name.split(' ')[0] }), k);
      if (one.dots !== one.want) problems.push(`oma linkki: palloja ${one.dots}, odotettiin ${one.want}`);
      if (!one.h1.includes(one.last)) problems.push('oma linkki: otsikko ei koske pelaajaa');
    }

    console.log(`${problems.length ? 'VIRHE' : 'ok   '}  ${name.padEnd(20)} ${eng.padEnd(8)} ${r.W}px`);
    for (const p of problems) console.log('         - ' + p);
    failures += problems.length ? 1 : 0;
    await browser.close();
  }
  console.log(failures ? `\n${failures}/${cases.length} kokoonpanossa ongelmia.` : `\nKaikki ${cases.length} kokoonpanoa ok. Kuvat: tests/shots/`);
  process.exit(failures ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
