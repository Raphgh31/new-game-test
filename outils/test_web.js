// Test de la page web de l'aperçu (apercu-jeu/web) dans Chromium : fichiers lus sur le disque, aucun serveur.
// node outils/test_web.js [dossier des captures, /tmp/verif par défaut]
// Vérifie les états (marche, course, saut, arrêts, demi-tour, regard), les erreurs JS et la largeur mobile (390 px).
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const RACINE = path.join(__dirname, '..', 'apercu-jeu');
const SORTIE = (process.argv[2] || '/tmp/verif') + '/'; fs.mkdirSync(SORTIE, { recursive: true });
const types = { '.html': 'text/html', '.json': 'application/json', '.png': 'image/png' };
async function ouvrir(b, opts) {
  const p = await b.newPage(opts);
  await p.route('http://apercu.test/**', r => {
    const f = path.join(RACINE, new URL(r.request().url()).pathname);
    if (fs.existsSync(f)) r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) });
    else r.fulfill({ status: 404, body: '' });
  });
  await p.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  return p;
}
(async () => {
  const b = await chromium.launch();
  const p = await ouvrir(b, { viewport: { width: 1440, height: 1000 } });
  const err = [];
  p.on('pageerror', e => err.push(e.message));
  await p.goto('http://apercu.test/web/index.html');
  await p.waitForTimeout(800);
  await p.click('#jeu');
  const etat = () => p.evaluate(() => ['nom', 'img', 'vit'].map(i => document.getElementById(i).textContent).join(' | '));
  const log = [];
  log.push('départ: ' + await etat());
  await p.keyboard.down('ArrowRight'); await p.waitForTimeout(600); log.push('marche: ' + await etat());
  await p.keyboard.down('Shift'); await p.waitForTimeout(700); log.push('course: ' + await etat());
  await p.screenshot({ path: SORTIE + 'web_course.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.keyboard.down('Space'); await p.waitForTimeout(120); log.push('saut: ' + await etat());
  await p.waitForTimeout(150); log.push('saut 2: ' + await etat());
  await p.keyboard.up('Space'); await p.waitForTimeout(500); log.push('après: ' + await etat());
  await p.keyboard.up('Shift'); await p.keyboard.up('ArrowRight'); await p.waitForTimeout(80); log.push('arrêt: ' + await etat());
  await p.waitForTimeout(800); log.push('repos: ' + await etat());
  await p.keyboard.down('ArrowLeft'); await p.waitForTimeout(400); await p.keyboard.down('Shift'); await p.waitForTimeout(500);
  await p.keyboard.up('ArrowLeft'); await p.keyboard.down('ArrowRight'); await p.waitForTimeout(40); log.push('demi-tour: ' + await etat());
  await p.keyboard.up('ArrowRight'); await p.keyboard.up('Shift');
  await p.waitForTimeout(600);
  log.push('repos: ' + await etat());
  await p.waitForTimeout(3100); log.push('après 3,1 s: ' + await etat());
  await p.screenshot({ path: SORTIE + 'web_regard.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.keyboard.down('ArrowRight'); await p.waitForTimeout(200); log.push('interrompu: ' + await etat());
  await p.keyboard.up('ArrowRight'); await p.waitForTimeout(60); log.push('arrêt marche: ' + await etat()); await p.waitForTimeout(600); log.push('de nouveau: ' + await etat());
  await p.keyboard.press('Digit8'); await p.waitForTimeout(200); log.push('vitrine 8: ' + await etat());
  // le Sépale : planage depuis le promontoire, demi-tour en vol, estoc, garde
  await p.keyboard.press('KeyL');                                   // lance-graines arrêté pendant l'essai
  await p.keyboard.press('KeyH'); await p.waitForTimeout(300);
  await p.keyboard.down('ArrowRight'); await p.keyboard.down('Space'); await p.waitForTimeout(120); await p.keyboard.up('Space');
  await p.waitForTimeout(330); await p.keyboard.down('KeyK'); await p.waitForTimeout(150); log.push('déploiement: ' + await etat());
  await p.waitForTimeout(900); log.push('planage: ' + await etat());
  await p.keyboard.press('KeyF');                                    // gros plan ×2
  await p.waitForTimeout(100);
  await p.screenshot({ path: SORTIE + 'web_planage.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.keyboard.up('ArrowRight'); await p.keyboard.down('ArrowLeft'); await p.waitForTimeout(90); log.push('demi-tour en vol: ' + await etat());
  await p.waitForTimeout(600); await p.keyboard.up('ArrowLeft'); await p.waitForTimeout(1600); log.push('longue descente: ' + await etat());
  await p.keyboard.up('KeyK'); await p.waitForTimeout(2500); log.push('au sol: ' + await etat());
  await p.keyboard.press('KeyJ'); await p.waitForTimeout(60); log.push('estoc: ' + await etat());
  await p.waitForTimeout(500); await p.keyboard.down('KeyK'); await p.waitForTimeout(200); log.push('garde: ' + await etat());
  await p.screenshot({ path: SORTIE + 'web_garde.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.keyboard.up('KeyK'); await p.waitForTimeout(300); log.push('rangé: ' + await etat());
  // l'enchaînement en deux coups (jab, balayage ; la fente du milieu retirée le 7 décembre), puis le souffle : un 3e appui juste après ne relance rien
  await p.waitForTimeout(400);
  // (6 décembre, nuit) on relève l'animation à chaque image : jamais de repos entre deux coups, puis le rangement
  await p.evaluate(() => { window.__suite = []; const f = () => { window.__suite.push(document.getElementById('nom').textContent.split(' · ')[0]); window.__raf = requestAnimationFrame(f); }; f(); });
  for (const n of ['1', '3']) { await p.keyboard.press('KeyJ'); await p.waitForTimeout(n === '3' ? 230 : 200); log.push('coup ' + n + ': ' + await etat()); }
  await p.screenshot({ path: SORTIE + 'web_balayage.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.waitForTimeout(420);
  const suite = await p.evaluate(() => { cancelAnimationFrame(window.__raf); return window.__suite.filter((x, i, a) => x !== a[i - 1]); });
  log.push('suite des animations: ' + suite.join(' > '));
  const i3 = suite.indexOf('balayage');
  log.push('repos entre deux coups: ' + (i3 > 0 && suite.slice(suite.indexOf('estoc 1'), i3).includes('repos') ? 'OUI (raté)' : 'non')); await p.keyboard.press('KeyJ'); await p.waitForTimeout(60); log.push('3e appui (souffle, pas de jab): ' + await etat());
  await p.waitForTimeout(700); await p.keyboard.press('KeyJ'); await p.waitForTimeout(60); log.push('après le souffle (jab): ' + await etat());
  // l'estoc aérien : un estoc pendant la montée du saut (il se ramasse, puis se déplie)
  await p.waitForTimeout(800);
  await p.keyboard.down('Space'); await p.waitForTimeout(60); await p.keyboard.press('KeyJ'); await p.waitForTimeout(110);
  log.push('estoc aérien: ' + await etat());
  await p.screenshot({ path: SORTIE + 'web_estoc_air.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.keyboard.up('Space');
  await p.waitForTimeout(250); await p.keyboard.press('KeyJ'); await p.waitForTimeout(60);
  log.push('estoc en redescente (aérien, plus de plongeante): ' + await etat());
  // l'attaque plongeante : en l'air, bas + saut (7 décembre)
  await p.waitForTimeout(800);
  await p.keyboard.down('Space'); await p.waitForTimeout(230); await p.keyboard.up('Space'); await p.waitForTimeout(80); log.push('redescente: ' + await etat());
  await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await p.keyboard.up('ArrowDown');   // en l'air : bas + saut
  await p.waitForTimeout(150); log.push('plongeante (en l\'air): ' + await etat());
  await p.waitForTimeout(250); log.push('plongeante (piqué / impact): ' + await etat());
  await p.screenshot({ path: SORTIE + 'web_plongee.png', clip: { x: 0, y: 0, width: 1440, height: 760 } });
  await p.waitForTimeout(800); log.push('après la plongeante: ' + await etat());
  console.log(log.join('\n')); console.log('erreurs', err);
  const m = await ouvrir(b, { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  await m.goto('http://apercu.test/web/index.html'); await m.waitForTimeout(800);
  await m.screenshot({ path: SORTIE + 'web_mobile.png' });
  console.log('largeur mobile', await m.evaluate(() => document.documentElement.scrollWidth));
  await b.close();
})();
