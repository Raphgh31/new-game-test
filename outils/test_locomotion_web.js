// Locomotion sur la page web (copie de heros.gd) : mêmes cas que outils/test_locomotion.gd, au clavier, dans
// Chromium, sur le site construit à la volée (outils/site.py). node outils/test_locomotion_web.js
// Écrit OK ou ÉCHEC par cas ; code de sortie = nombre d'échecs.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const D = fs.mkdtempSync(path.join(os.tmpdir(), 'site-'));
require('child_process').execFileSync('python3', [path.join(__dirname, 'site.py'), D]);
const types = { '.html': 'text/html', '.json': 'application/json', '.png': 'image/png' };
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  const err = [];
  p.on('pageerror', e => err.push(e.message));
  await p.route('http://site.test/**', r => { const f = path.join(D, new URL(r.request().url()).pathname);
    fs.existsSync(f) && fs.statSync(f).isFile() ? r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
  await p.goto('http://site.test/index.html'); await p.waitForTimeout(900);
  await p.click('#jeu');
  let echecs = 0;
  const w = ms => p.waitForTimeout(ms);
  const c = () => p.evaluate(() => { const { corps, anim, sep } = window.__jeu; return { ...corps, nom: anim.nom, sens: anim.sens, arme: sep.etat }; });
  const placer = (x, y, vx = 0, vy = 0) => p.evaluate(([x, y, vx, vy]) => { const k = window.__jeu.corps; Object.assign(k, { x, y, vx, vy, sol: false, etat: 'air', recharge: 0 }); }, [x, y, vx, vy]);
  const verifier = (quoi, ok, detail = '') => { console.log((ok ? 'OK     ' : 'ÉCHEC  ') + quoi.padEnd(56) + ' ' + detail); if (!ok) echecs++; };

  // saut entier : 93 px
  await placer(400, 496); await w(200);
  let ymin = 999;
  await p.keyboard.down('Space');
  for (let i = 0; i < 40; i++) { await w(25); ymin = Math.min(ymin, (await c()).y); }
  await p.keyboard.up('Space'); await w(600);
  verifier('saut entier : 93 px', Math.abs(496 - ymin - 93.5) < 2, (496 - ymin).toFixed(1) + ' px');

  // glissade murale (mur de droite), puis saut mural
  await placer(940, 300, 0, 200);
  await p.keyboard.down('ArrowRight'); await w(500);
  let k = await c();
  verifier('glissade murale', k.etat === 'mur' && Math.abs(k.vy - 95) < 3, `état ${k.etat} vy ${Math.round(k.vy)} anim ${k.nom} sens ${k.sens}`);
  verifier('en glissade, il regarde à l\'opposé du mur', k.sens === -1);
  await p.keyboard.down('Space'); await w(60);
  k = await c();
  verifier('saut mural : à l\'opposé, vers le haut', k.vx < -150 && k.vy < -250, `vx ${Math.round(k.vx)} vy ${Math.round(k.vy)} sens ${k.sens}`);
  await p.keyboard.up('Space'); await p.keyboard.up('ArrowRight'); await w(900);

  // grimper le mur de gauche
  await placer(12, 496); await w(300);
  ymin = 999;
  await p.keyboard.down('ArrowLeft');
  for (let i = 0; i < 12; i++) { await p.keyboard.down('Space'); await w(300); await p.keyboard.up('Space'); await w(80); ymin = Math.min(ymin, (await c()).y); }
  await p.keyboard.up('ArrowLeft'); await w(1500);
  verifier('un seul mur se grimpe en sauts muraux', 496 - ymin > 200, 'monté de ' + Math.round(496 - ymin) + ' px');

  // ruée au sol puis en l'air
  await p.evaluate(() => { const k = window.__jeu.corps; Object.assign(k, { x: 300, y: 496, vx: 0, vy: 0 }); window.__jeu.anim.sens = 1; });
  await w(500);
  const x0 = (await c()).x;
  await p.keyboard.down('KeyE'); await w(50);
  k = await c();
  verifier('ruée : départ immédiat', k.etat === 'ruee' && Math.abs(k.vx - 430) < 1, `état ${k.etat} vx ${Math.round(k.vx)}`);
  await p.keyboard.up('KeyE'); await w(300);
  k = await c();
  verifier('ruée : distance lisible', k.etat === 'sol' && k.x - x0 > 55 && k.x - x0 < 100, Math.round(k.x - x0) + ' px');

  // chute rapide
  await w(400);
  await placer(400, 100);
  await p.keyboard.down('ArrowDown');
  let vmax = 0;
  for (let i = 0; i < 40; i++) { await w(25); vmax = Math.max(vmax, (await c()).vy); }
  await p.keyboard.up('ArrowDown'); await w(400);
  verifier('chute rapide jusqu\'à 700 px/s', Math.abs(vmax - 700) < 1, Math.round(vmax) + '');

  // la plongeante est toujours là
  await placer(400, 300); await w(30);
  await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await w(80);
  k = await c();
  verifier('plongeante : bas + saut en l\'air', k.arme === 'estoc', `arme ${k.arme} anim ${k.nom}`);
  await p.keyboard.up('ArrowDown'); await w(1200);
  k = await c();
  verifier('pas de saut parasite après la plongeante', k.sol, `sol ${k.sol} vy ${Math.round(k.vy)}`);

  // largeur mobile
  const m = await b.newPage({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  m.on('pageerror', e => err.push(e.message));
  await m.route('http://site.test/**', r => { const f = path.join(D, new URL(r.request().url()).pathname);
    fs.existsSync(f) && fs.statSync(f).isFile() ? r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
  await m.goto('http://site.test/index.html'); await m.waitForTimeout(900);
  const deborde = await m.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  verifier('mobile 390 px : rien ne déborde', !deborde);

  verifier('aucune erreur JavaScript', err.length === 0, err.join(' / '));
  console.log(echecs + ' échec(s)');
  await b.close();
  process.exit(echecs);
})();
