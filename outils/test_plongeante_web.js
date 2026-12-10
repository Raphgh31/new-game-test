// Attaque plongeante : gestes réalistes au clavier (bas un peu avant ou après le bouton, bas + estoc, appuis brefs),
// sur le site provisoire construit à la volée (outils/site.py). node outils/test_plongeante_web.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path'), os = require('os');
const D = fs.mkdtempSync(path.join(os.tmpdir(), 'site-'));
require('child_process').execFileSync('python3', [path.join(__dirname, 'site.py'), D]);
const types = { '.html': 'text/html', '.json': 'application/json', '.png': 'image/png' };
(async () => {
  const b = await chromium.launch();
  const essai = async (nom, geste) => {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    await p.route('http://site.test/**', r => { const f = path.join(D, new URL(r.request().url()).pathname);
      fs.existsSync(f) && fs.statSync(f).isFile() ? r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
    await p.goto('http://site.test/index.html?salle=grise'); await p.waitForTimeout(900);
    await p.evaluate(() => { window.__vu = new Set(); const f = () => { window.__vu.add(document.getElementById('nom').textContent.split(' · ')[0]); requestAnimationFrame(f); }; f(); });
    await geste(p);
    await p.waitForTimeout(400);
    const vu = await p.evaluate(() => [...window.__vu]);
    console.log((vu.includes('plongee') ? 'PLONGE  ' : 'rien    ') + nom + '   [' + vu.join(' ') + ']');
    await p.close();
  };
  const w = (p, ms) => p.waitForTimeout(ms);
  await essai('saut tenu, ↓ puis Espace (relâché entre)', async p => { await p.keyboard.down('Space'); await w(p, 300); await p.keyboard.up('Space'); await w(p, 60); await p.keyboard.down('ArrowDown'); await w(p, 40); await p.keyboard.press('Space'); await w(p, 60); await p.keyboard.up('ArrowDown'); });
  await essai('Espace puis ↓ 50 ms après', async p => { await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.down('Space'); await w(p, 50); await p.keyboard.down('ArrowDown'); await w(p, 80); await p.keyboard.up('Space'); await p.keyboard.up('ArrowDown'); });
  await essai('↓ + J en l\'air', async p => { await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.down('ArrowDown'); await w(p, 30); await p.keyboard.press('KeyJ'); await w(p, 60); await p.keyboard.up('ArrowDown'); });
  await essai('J puis ↓ 50 ms après', async p => { await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.press('KeyJ'); await w(p, 50); await p.keyboard.down('ArrowDown'); await w(p, 80); await p.keyboard.up('ArrowDown'); });
  await essai('↓ tenu dès le sol, saut, puis Espace', async p => { await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.press('Space'); await w(p, 60); await p.keyboard.up('ArrowDown'); });
  await essai('saut tenu, ↓ puis Espace en courant', async p => { await p.keyboard.down('ArrowRight'); await w(p, 300); await p.keyboard.press('Space'); await w(p, 250); await p.keyboard.down('ArrowDown'); await w(p, 40); await p.keyboard.press('Space'); await w(p, 60); await p.keyboard.up('ArrowDown'); await p.keyboard.up('ArrowRight'); });
  await essai('↓ tenu dès le sol + saut (sans 2e appui : saut normal attendu)', async p => { await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await w(p, 500); await p.keyboard.up('ArrowDown'); });
  await essai('J en l\'air sans ↓ (estoc aérien attendu)', async p => { await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.press('KeyJ'); await w(p, 300); });
  await essai('↓ en l\'air 300 ms après Espace (rien attendu)', async p => { await p.keyboard.press('Space'); await w(p, 150); await p.keyboard.press('Space'); await w(p, 300); await p.keyboard.down('ArrowDown'); await w(p, 100); await p.keyboard.up('ArrowDown'); });
  // le côté du piqué en diagonale (7 décembre) : devant lui, ou du côté de la flèche tenue
  for (const [nom, fleche] of [['devant lui (regarde à droite)', null], ['flèche gauche tenue', 'ArrowLeft']]) {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    await p.route('http://site.test/**', r => { const f = path.join(D, new URL(r.request().url()).pathname);
      fs.existsSync(f) && fs.statSync(f).isFile() ? r.fulfill({ status: 200, contentType: types[path.extname(f)] || 'text/plain', body: fs.readFileSync(f) }) : r.fulfill({ status: 404, body: '' }); });
    await p.goto('http://site.test/index.html?salle=grise'); await p.waitForTimeout(900);
    // saut tenu (un appui instantané donne désormais le saut court, comme dans Godot)
    await p.keyboard.down('Space'); await p.waitForTimeout(300); await p.keyboard.up('Space');
    const x0 = await p.evaluate(() => __jeu.corps.x);
    if (fleche) await p.keyboard.down(fleche);
    await p.keyboard.down('ArrowDown'); await p.keyboard.press('Space'); await p.waitForTimeout(60); await p.keyboard.up('ArrowDown');
    await p.waitForTimeout(450);
    const r = await p.evaluate(() => [__jeu.corps.x, __jeu.sep.sensPlonge, __jeu.sep.perche, __jeu.anim.sens]);
    if (fleche) await p.keyboard.up(fleche);
    console.log(`piqué ${nom} : vers ${r[1] > 0 ? '+1' : '-1'}, avance de ${Math.round(r[0] - x0)} px, image tournée ${r[3] > 0 ? '+1' : '-1'}, perché à ${Math.round(r[2])} px`);
    await p.close();
  }
  await b.close();
})();
