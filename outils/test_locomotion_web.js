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
  await p.goto('http://site.test/index.html?salle=grise'); await p.waitForTimeout(900);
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
  await placer(930, 300, 0, 200);
  await p.keyboard.down('ArrowRight'); await w(500);
  let k = await c();
  verifier('glissade murale (pose dessinée)', k.etat === 'mur' && Math.abs(k.vy - 95) < 3 && k.nom === 'glissade_mur', `état ${k.etat} vy ${Math.round(k.vy)} anim ${k.nom} sens ${k.sens}`);
  verifier('en glissade, il regarde à l\'opposé du mur', k.sens === -1);
  await p.keyboard.down('Space'); await w(60);
  k = await c();
  verifier('saut mural : à l\'opposé, vers le haut', k.vx < -150 && k.vy < -250, `vx ${Math.round(k.vx)} vy ${Math.round(k.vy)} sens ${k.sens}`);
  await p.keyboard.up('Space'); await p.keyboard.up('ArrowRight'); await w(900);

  // un seul saut mural avant de retoucher le sol (7 décembre, retour de Raph) : jamais deux à la suite
  await placer(26, 496); await w(300);
  await p.evaluate(() => { window.__evts = []; const e = window.__jeu.evt, pousser = e.push.bind(e); e.push = (...x) => { window.__evts.push(...x.map(v => v[0])); return pousser(...x); }; });
  ymin = 999;
  await p.keyboard.down('ArrowLeft');
  for (let i = 0; i < 8; i++) { await p.keyboard.down('Space'); await w(300); await p.keyboard.up('Space'); await w(80); ymin = Math.min(ymin, (await c()).y); }
  await p.keyboard.up('ArrowLeft'); await w(1500);
  const ev = await p.evaluate(() => window.__evts);
  let suite = 0, pire = 0, n = 0;
  for (const e of ev) { if (e === 'saut_mural') { suite++; n++; pire = Math.max(pire, suite); } else if (e.startsWith('reception')) suite = 0; }
  verifier('un seul saut mural entre deux passages au sol', n >= 1 && pire === 1, `${n} saut(s), au plus ${pire} à la suite, monté de ${Math.round(496 - ymin)} px`);

  // endurance : au bout de 2,5 s de glissade, il lâche (les mains cèdent avant)
  await placer(930, 60, 0, 100);
  await p.keyboard.down('ArrowRight');
  let tMur = 0, cede = false;
  for (let i = 0; i < 160; i++) { await w(25); const k2 = await c(); if (k2.etat === 'mur') { tMur = i; if (k2.nom === 'glissade_cede') cede = true; } else if (tMur) break; }
  k = await c();
  verifier('il lâche le mur vers 2,5 s, les mains cèdent avant', tMur * 0.025 > 2.2 && tMur * 0.025 < 2.8 && cede && k.etat === 'air', `${(tMur * 0.025).toFixed(2)} s, cède ${cede}, état ${k.etat}`);
  await w(300); k = await c();
  verifier('après avoir lâché, pas de nouvelle glissade', k.etat !== 'mur', 'état ' + k.etat);
  await p.keyboard.up('ArrowRight'); await w(1500);

  // ruée au sol puis en l'air
  await p.evaluate(() => { const k = window.__jeu.corps; Object.assign(k, { x: 300, y: 496, vx: 0, vy: 0 }); window.__jeu.anim.sens = 1; });
  await w(500);
  const x0 = (await c()).x;
  await p.keyboard.down('KeyE'); await w(50);
  k = await c();
  verifier('ruée : départ immédiat (pose dessinée)', k.etat === 'ruee' && Math.abs(k.vx - 470) < 1 && k.nom === 'ruee', `état ${k.etat} vx ${Math.round(k.vx)} anim ${k.nom}`);
  await p.keyboard.up('KeyE'); await w(300);
  k = await c();
  verifier('ruée : distance lisible', k.etat === 'sol' && k.x - x0 > 65 && k.x - x0 < 110, Math.round(k.x - x0) + ' px');

  // chute rapide
  await w(400);
  await placer(400, 100);
  await p.keyboard.down('ArrowDown');
  let vmax = 0, lourde = false;
  for (let i = 0; i < 40; i++) { await w(25); const k3 = await c(); vmax = Math.max(vmax, k3.vy); if (k3.nom === 'reception_lourde') lourde = true; }
  await p.keyboard.up('ArrowDown'); await w(400);
  verifier('chute rapide jusqu\'à 700 px/s', Math.abs(vmax - 700) < 1, Math.round(vmax) + '');
  verifier('réception lourde : sa propre animation, pliée plus bas', lourde);

  // la plongeante est toujours là
  await placer(400, 300); await w(30);
  await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await w(80);
  k = await c();
  verifier('plongeante : bas + saut en l\'air', k.arme === 'estoc', `arme ${k.arme} anim ${k.nom}`);
  await p.keyboard.up('ArrowDown'); await w(1200);
  k = await c();
  verifier('pas de saut parasite après la plongeante', k.sol, `sol ${k.sol} vy ${Math.round(k.vy)}`);

  // accroupi (8 décembre) : bas tenu au sol ; la marche basse de droite (x 736 à 848, 32 px sous elle)
  await placer(500, 496); await w(300);
  await p.keyboard.down('ArrowDown'); await w(100);
  let k4 = await c();
  verifier('accroupi : bas tenu au sol', k4.accroupi && k4.nom === 'accroupi_entree', 'anim ' + k4.nom);
  await w(400); k4 = await c();
  verifier('accroupi : il respire (repos accroupi)', k4.nom === 'accroupi', k4.nom);
  await p.keyboard.down('ArrowRight'); await w(500); k4 = await c();
  verifier('marche accroupie à 72 px/s', Math.abs(k4.vx - 72) < 1 && k4.nom === 'accroupi_marche', `vx ${Math.round(k4.vx)} anim ${k4.nom}`);
  await p.keyboard.up('ArrowDown'); await p.keyboard.up('ArrowRight'); await w(300);
  await placer(690, 496); await w(200);
  await p.keyboard.down('ArrowRight'); await w(1000); k4 = await c();
  verifier('debout, il bute contre la marche basse', k4.x < 736, 'x ' + Math.round(k4.x));
  await p.keyboard.down('ArrowDown'); await w(1200); k4 = await c();
  verifier('accroupi, il passe dessous', k4.x > 760 && k4.accroupi, 'x ' + Math.round(k4.x));
  verifier('sous la marche, la pointe de la capuche est pliée', k4.nom === 'accroupi_marche_pli2', 'anim ' + k4.nom);
  await p.keyboard.up('ArrowRight'); await p.keyboard.up('ArrowDown'); await w(300); k4 = await c();
  verifier('sous la marche, il reste accroupi, la pointe pliée (bas lâché)', k4.accroupi && k4.nom === 'accroupi_pli2', 'anim ' + k4.nom);
  await p.keyboard.press('Space'); await w(200); k4 = await c();
  verifier('sous la marche, pas de saut', k4.sol && k4.accroupi, `vy ${Math.round(k4.vy)}`);
  await p.keyboard.down('ArrowRight');
  for (let i = 0; i < 160 && (await c()).accroupi; i++) await w(25);
  k4 = await c();
  verifier('sorti de dessous, il se relève seul', !k4.accroupi && k4.x > 848, 'x ' + Math.round(k4.x));
  verifier('… en jouant la sortie', ['accroupi_sortie', 'marche'].includes(k4.nom), k4.nom);
  await p.keyboard.up('ArrowRight'); await w(300);

  // largeur mobile
  const m = await b.newPage({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });
  m.on('pageerror', e => err.push(e.message));
  await m.route('http://site.test/**', r => { const f = path.join(D, new URL(r.request().url()).pathname);
    fs.existsSync(f) && fs.statSync(f).isFile() ? r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
  await m.goto('http://site.test/index.html?salle=grise'); await m.waitForTimeout(900);
  const deborde = await m.evaluate(() => document.documentElement.scrollWidth > innerWidth);
  verifier('mobile 390 px : rien ne déborde', !deborde);

  verifier('aucune erreur JavaScript', err.length === 0, err.join(' / '));
  console.log(echecs + ' échec(s)');
  await b.close();
  process.exit(echecs);
})();
