// Esirenderöinti: avaa index.html:n taustaselaimessa ja tallentaa sen valmiiksi piirrettynä.
// Näin luvut, taulukot ja kaavio näkyvät myös katselimissa, jotka eivät aja JavaScriptiä
// (esim. iPhonen WhatsApp-esikatselu). Selaimessa sivun skripti piirtää kaiken uudelleen,
// joten haku ja napit toimivat kuten ennenkin.
//
// Kirjoittaa:  index.html                          (esirenderöity, julkaistaan linkkiin)
//              jaettavat/pooltilastot-VVVV-KK-PP.html (päivätty kopio jaettavaksi tiedostona)
// Käyttö:     node scripts/prerender.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const root = path.resolve(__dirname, '..');
const file = path.join(root, 'index.html');
const WIDTH = 420; // puhelimen levyinen piirto: kaavio skaalautuu ylöspäin, ei leikkaudu

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: WIDTH, height: 900 } })).newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  // Sivun skripti piirtää kaiken; fontit eivät vaikuta tallennettavaan HTML:ään
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto(require('url').pathToFileURL(file).href, { waitUntil: 'load' });
  await page.waitForTimeout(1600); // merkkipaalujen palkit ehtivät täyteen leveyteen
  if (errors.length) throw new Error('JS-virhe esirenderöinnissä: ' + errors.join('; '));

  const asOf = await page.evaluate(() => {
    const cs = document.getElementById('cs');
    cs.setAttribute('viewBox', `0 0 ${cs.clientWidth} ${cs.clientHeight}`);
    cs.setAttribute('preserveAspectRatio', 'xMidYMid meet');
    document.querySelectorAll('details').forEach(d => d.open = true);
    document.querySelectorAll('.rail i').forEach(i => i.style.transition = 'none');
    document.documentElement.classList.add('nojs'); // skripti poistaa tämän heti alussa
    return D.scraped;
  });
  let html = await page.content();
  if (!/^<!DOCTYPE/i.test(html)) html = '<!DOCTYPE html>\n' + html;
  await browser.close();

  fs.writeFileSync(file, html);
  const outDir = path.join(root, 'jaettavat');
  fs.mkdirSync(outDir, { recursive: true });
  const copy = path.join(outDir, `pooltilastot-${asOf}.html`);
  fs.writeFileSync(copy, html);
  console.log(`esirenderöity index.html (${Math.round(html.length / 1024)} kt) ja kopio ${path.relative(root, copy)}`);
})().catch(e => { console.error(e.message || e); process.exit(1); });
